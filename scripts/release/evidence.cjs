// Read only evidence produced by the protected qualification workflow.
const { execFileSync } = require('node:child_process');
const { join } = require('node:path');
const { SHA, DIGEST, metadata, sha256 } = require(join(process.env.KIT_ROOT, 'release/context.cjs'));

const { CertificationEvidenceError } = require(join(process.env.KIT_ROOT, 'release/publication-state.cjs'));

function requireThat(condition, message) {
  if (!condition) throw new CertificationEvidenceError(message);
}

const WORKFLOW = '.github/workflows/candidate.yml';
const counts = ['create', 'update', 'replace', 'delete'];
const id = value => Number.isSafeInteger(value) && value > 0;

function records(ctx, workflow, event, head) {
  const path = 'actions/workflows/' + workflow + '/runs?event=' + event + '&head_sha=' + head + '&per_page=100';
  return ctx.repoApi(path, { paginate: true }).flatMap(page => page.workflow_runs);
}

function successful(run, ctx, workflow, event, head) {
  return run && run.workflow_id === workflow && run.event === event &&
    run.repository?.id === ctx.repositoryId && run.head_repository?.id === ctx.repositoryId &&
    run.head_sha === head && run.status === 'completed' && run.conclusion === 'success';
}

function artifact(ctx, run, name) {
  const assets = ctx.repoApi('actions/runs/' + run + '/artifacts?per_page=100').artifacts;
  const matching = assets.filter(asset => asset.name === name);
  requireThat(matching.length === 1, 'Expected exactly one artifact for this attempt');
  const asset = matching[0];
  requireThat(id(asset.id) && !asset.expired && /^sha256:[a-f0-9]{64}$/.test(asset.digest),
    'Artifact is expired or has no SHA256');
  return asset;
}

function latestContracts(ctx, number, head, base) {
  const { workflow_id: workflow, path, artifact_prefix: prefix, check } = ctx.config.ci;
  const run = records(ctx, workflow, 'pull_request', head)
    .filter(row => row.display_title.startsWith('contracts pr-' + number + ' base-'))
    .sort((a, b) => b.id - a.id)[0];
  requireThat(successful(run, ctx, workflow, 'pull_request', head) && run.path.split('@')[0] === path &&
    run.display_title === 'contracts pr-' + number + ' base-' + base && id(run.run_attempt),
  'Latest contracts are missing, stale or unsuccessful');
  const { jobs } = ctx.repoApi('actions/runs/' + run.id + '/attempts/' + run.run_attempt + '/jobs');
  requireThat(jobs.length === 1 && jobs[0].name === check && jobs[0].conclusion === 'success' &&
    jobs[0].steps.some(step => step.name === 'Arquivar apenas os contratos JUnit validados' && step.conclusion === 'success'),
  'Required contracts job has no successful JUnit verification');
  const asset = artifact(ctx, run.id, prefix + '-' + run.id + '-' + run.run_attempt);
  return { id: run.id, attempt: run.run_attempt, status: 'success', artifact: asset.id, digest: asset.digest };
}

function validateEffect(effect, installing) {
  requireThat(effect && effect.idempotent === true && DIGEST.test(effect.sha256 || '') &&
    typeof effect.applied === 'boolean', 'Incomplete saved-plan evidence');
  const operations = effect.operations || {};
  requireThat(Object.keys(operations).length === counts.length &&
    counts.every(name => Number.isSafeInteger(operations[name]) && operations[name] >= 0),
  'Invalid resource operation counts');
  requireThat(operations.replace === 0 && operations.delete === 0 &&
    (installing ? operations.create === 3 && operations.update === 0 : operations.create === 0),
  'Unexpected resource effect');
  const outputs = effect.outputs;
  requireThat(outputs && typeof outputs === 'object' && !Array.isArray(outputs) &&
    Object.values(outputs).every(action => ['create', 'update'].includes(action)), 'Unsupported output operation');
  requireThat(effect.applied === (installing || operations.update > 0 || Object.keys(outputs).length > 0),
    'Saved plan/apply evidence conflicts with the effects');
  return { operations, outputs_changed: Object.keys(outputs).length,
    applied: effect.applied, sha256: effect.sha256, idempotent: true };
}

function verifyDocument(ctx, proof, pr, expected, run, ci) {
  const { base, head, tree, stable } = expected;
  requireThat(proof.schema === 1 && proof.kind === 'release' && proof.pr === pr.number &&
    proof.head === head && proof.base === base && proof.tree === tree && proof.stable === stable.commit &&
    proof.region === 'us-east-1' && proof.policy === ctx.git('rev-parse', base + '^{tree}') &&
    proof.run === run.id && proof.attempt === run.run_attempt &&
    DIGEST.test(proof.ticket || '') && run.display_title === 'ECS pr-' + pr.number + ' ' + proof.ticket &&
    proof.metadata === metadata(pr), 'Evidence differs from the current release proposal');
  requireThat(SHA.test(proof.merge || '') && (expected.tested === undefined || proof.merge === expected.tested),
    'Evidence does not identify the attested merge');
  requireThat(Object.keys(ci).every(key => proof.ci?.[key] === ci[key]), 'Different contracts attempt');
  const lock = 'examples/consumer/.terraform.lock.hcl';
  requireThat(proof.tools?.terraform === ctx.config.certification.terraform_version &&
    proof.tools.aws === '6.75.0' && proof.tools.time === '0.14.2' &&
    proof.tools.lock_sha256 === sha256(ctx.gitRaw(['show', base + ':' + lock])) &&
    proof.tools.lock_sha256 === sha256(ctx.gitRaw(['show', head + ':' + lock])) &&
    SHA.test(proof.upstream?.commit || '') && SHA.test(proof.upstream?.tree || ''), 'Evidence uses a different toolchain');
  const { greenfield, brownfield } = proof.scenarios || {};
  requireThat(greenfield?.cleanup === true && brownfield?.cleanup === true, 'Cleanup was not confirmed in both cycles');
  requireThat(brownfield.identity?.lineage === true && brownfield.identity.ids === 3 &&
    brownfield.identity.arn === true, 'Upgrade resource identity was not preserved');
  const installed = validateEffect(brownfield.create, true);
  const upgrade = validateEffect(brownfield.upgrade, false);
  const serial = brownfield.serial;
  requireThat(Array.isArray(serial) && serial.length === 2 && serial.every(id) &&
    (upgrade.applied ? serial[1] > serial[0] : serial[1] === serial[0]), 'Unexpected state serial evolution');
  return {
    greenfield: { create: validateEffect(greenfield.create, true), cleanup: true },
    brownfield: { create: installed, upgrade, cleanup: true, lineage: true, ids: 3, arn: true, serial },
  };
}

function latestQualification(ctx, pr, base) {
  const workflow = ctx.repoApi('actions/workflows/candidate.yml');
  requireThat(workflow.path === WORKFLOW && id(workflow.id), 'Unrecognized candidate workflow');
  const run = records(ctx, workflow.id, 'workflow_dispatch', base)
    .filter(row => row.display_title.startsWith('ECS pr-' + pr.number + ' '))
    .sort((a, b) => b.id - a.id)[0];
  return { workflow, run };
}

function readEvidence(ctx, pr, expected, selected) {
  const { workflow, run } = latestQualification(ctx, pr, expected.base);
  requireThat(successful(run, ctx, workflow.id, 'workflow_dispatch', expected.base) &&
    run.id === selected.run && run.run_attempt === selected.attempt && run.run_attempt === 1 &&
    run.head_branch === ctx.branch && run.path.split('@')[0] === WORKFLOW &&
    run.actor.id === ctx.config.publisher.id && run.triggering_actor.id === ctx.config.publisher.id,
  'AWS attempt is missing, delayed, failed or untrusted');
  const { jobs } = ctx.repoApi('actions/runs/' + run.id + '/attempts/' + run.run_attempt + '/jobs');
  requireThat(jobs.length === 1 && jobs[0].name === 'ecs' && jobs[0].conclusion === 'success',
    'Required AWS job is missing or unsuccessful');
  const asset = artifact(ctx, run.id, 'ecs-evidence-' + run.id + '-' + run.run_attempt);
  requireThat(asset.size_in_bytes > 0 && asset.size_in_bytes < 64 * 1024, 'Evidence artifact is out of bounds');
  const zip = ctx.repoApi('actions/artifacts/' + asset.id + '/zip', { raw: true });
  requireThat(Buffer.isBuffer(zip) && zip.length < 64 * 1024 && 'sha256:' + sha256(zip) === asset.digest,
    'Evidence artifact SHA256 differs');
  let proof;
  try {
    proof = JSON.parse(execFileSync('python3', ['-B', join(__dirname, 'read-evidence-zip.py')], {
      input: zip, encoding: 'utf8', timeout: 5000, maxBuffer: 128 * 1024, stdio: ['pipe', 'pipe', 'ignore'],
    }));
  } catch (error) {
    if (error instanceof SyntaxError || error.status === 1) {
      throw new CertificationEvidenceError('Invalid certification document');
    }
    throw error;
  }
  const ci = latestContracts(ctx, pr.number, expected.head, expected.base);
  const scenarios = verifyDocument(ctx, proof, pr, expected, run, ci);
  const timestamp = jobs[0].completed_at;
  requireThat(Number.isSafeInteger(Date.parse(timestamp) / 1000), 'Invalid certification timestamp');
  return {
    tested_merge: proof.merge,
    certified_at: timestamp,
    certification: { workflow: workflow.id, run: run.id, attempt: run.run_attempt, artifact: asset.id,
      digest: asset.digest, contracts: ci, region: proof.region, tools: proof.tools, upstream: proof.upstream, scenarios },
  };
}

module.exports = { latestQualification, readEvidence, verifyDocument };
