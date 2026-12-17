// Main-only Release Please controller. Dispatch "publish" is the C4 execution.
const { join } = require('node:path');
const { isDeepStrictEqual } = require('node:util');
const kit = file => require(join(process.env.KIT_ROOT, 'release', file + '.cjs'));
const { Context, contextAt, loadEvent, assertWriterContext, metadata, MANIFEST, SHA, sha256, requireThat } = kit('context');
const { resolveStableBaseline } = kit('baseline');
const { candidateRef, checkParents, cliOutput, forecast, sameRepoPr, strictHead } = kit('preview');
const { Snapshot, expectedTree, logger } = kit('engine');
const { reconcile } = kit('candidate');
const { publish } = kit('publication');
const { createCandidate } = kit('rc');
const { GitHub, Manifest } = require(join(process.env.KIT_ROOT, 'release/node_modules/release-please'));
const { latestQualification, readEvidence } = require('./evidence.cjs');
const { inspectPublication, CertificationEvidenceError, PublicationDivergenceError } = kit('publication-state');

const REPO = 'TomasAlric/containers-modules-ecs-lab';
const REPO_ID = 1498701422;
const OWNER = 82914085;
const ENVIRONMENT = 'release';

function options(env, event) {
  requireThat(env.GITHUB_ACTIONS === 'true' && env.GITHUB_REPOSITORY === REPO &&
    Number(env.GITHUB_REPOSITORY_ID) === REPO_ID && env.GITHUB_REF === 'refs/heads/main' &&
    env.GITHUB_WORKFLOW_REF === REPO + '/.github/workflows/release-management.yml@refs/heads/main' &&
    env.PUBLICATION_ENVIRONMENT === ENVIRONMENT && env.RELEASE_ENABLED === 'true',
  'Release management requires the protected main workflow and release Environment');
  if (env.GITHUB_EVENT_NAME === 'push') return { operation: 'reconcile' };
  requireThat(env.GITHUB_EVENT_NAME === 'workflow_dispatch' && Number(env.GITHUB_ACTOR_ID) === OWNER &&
    env.GITHUB_RUN_ATTEMPT === '1', 'Use a fresh dispatch from the owner');
  const input = event.inputs || {};
  requireThat(['identity', 'reconcile', 'publish'].includes(input.operation), 'Unsupported release operation');
  const number = name => {
    const value = Number(input[name]);
    requireThat(/^[1-9][0-9]*$/.test(input[name] || '') && Number.isSafeInteger(value), 'Missing approved coordinates');
    return value;
  };
  if (input.probe_artifact_id) {
    requireThat(input.operation === 'identity', 'An artifact probe is only valid for identity');
    return { operation: 'identity', artifact: number('probe_artifact_id') };
  }
  if (input.operation !== 'publish') return { operation: input.operation };
  requireThat([input.approved_head, input.approved_tree, input.approved_merge].every(value => SHA.test(value || '')) &&
    typeof input.approved_tag === 'string' && input.approved_tag.length <= 40,
  'Publication requires the approved head, tree, squash merge and tag');
  return { operation: 'publish', number: number('pr'), head: input.approved_head, tree: input.approved_tree,
    merge: input.approved_merge, tag: input.approved_tag,
    run: number('certification_run'), attempt: number('certification_attempt') };
}

function probeArtifactRead(ctx, artifact) {
  const route = 'actions/artifacts/' + artifact;
  const value = ctx.repoApi(route);
  const job = value.workflow_run;
  const digest = value.digest;
  requireThat(value.id === artifact && value.expired === false &&
    Number.isSafeInteger(value.size_in_bytes) && value.size_in_bytes > 0 && value.size_in_bytes < 65536 &&
    /^sha256:[a-f0-9]{64}$/.test(digest) && Number.isSafeInteger(job?.id) && job.id > 0 &&
    job.repository_id === REPO_ID && job.head_repository_id === REPO_ID && job.head_branch === 'main' && SHA.test(job.head_sha),
  'Select an unexpired contracts artifact from the protected main');
  const run = ctx.repoApi('actions/runs/' + job.id);
  requireThat(run.id === job.id && run.workflow_id === ctx.config.ci.workflow_id && run.event === 'push' &&
    run.head_sha === job.head_sha && run.status === 'completed' && run.conclusion === 'success' &&
    Number.isSafeInteger(run.run_attempt) && run.run_attempt > 0 &&
    value.name === ctx.config.ci.artifact_prefix + '-' + job.id + '-' + run.run_attempt,
  'Select an artifact of a successful main contracts run');
  const bytes = ctx.repoApi(route + '/zip', { raw: true });
  requireThat(Buffer.isBuffer(bytes) && bytes.length > 0 && bytes.length < 65536 && 'sha256:' + sha256(bytes) === digest,
  'Artifact download did not match the expected digest');
  console.log('Release Actions artifact read verified.');
}

function assertRules(ctx) {
  const rules = ctx.repoApi('rules/branches/' + ctx.branch);
  const types = rules.map(rule => rule.type);
  const ci = ctx.config.ci;
  requireThat(types.includes('deletion') && types.includes('non_fast_forward') &&
    rules.some(rule => rule.type === 'pull_request' &&
      isDeepStrictEqual(rule.parameters.allowed_merge_methods, ['squash']) &&
      rule.parameters.required_review_thread_resolution) &&
    rules.some(rule => rule.type === 'required_status_checks' && rule.parameters.strict_required_status_checks_policy &&
      rule.parameters.required_status_checks.some(check => check.context === ci.check && check.integration_id === ci.integration_id)),
  'Main protections differ from the reviewed rules');
}

function ensureReleaseLabels(ctx) {
  for (const [name, color] of [['autorelease: pending', 'ededed'], ['autorelease: tagged', '0e8a16']]) {
    const lookup = () => ctx.repoApi('labels/' + encodeURIComponent(name), { missing: true });
    if (!lookup()) {
      try {
        ctx.repoApi('labels', { method: 'POST', data: { name, color } });
      } catch (error) {
        // Recover if another legitimate writer created the same label.
        if (!lookup()) throw error;
      }
    }
    requireThat(lookup()?.name === name, 'Release label was not established');
  }
}

function requireMatching(condition, message) {
  if (!condition) throw new PublicationDivergenceError(message);
}

function assertMergedPr(ctx, pr, approved, tip) {
  requireMatching(pr.number === approved.number && sameRepoPr(ctx, pr) &&
    pr.head.repo.id === REPO_ID && pr.base.repo.id === REPO_ID &&
    pr.merged && pr.state === 'closed' && pr.merged_by?.id === OWNER && pr.user?.id === OWNER &&
    pr.head.ref === ctx.releaseBranch && pr.head.sha === approved.head &&
    pr.merge_commit_sha === approved.merge && tip === approved.merge,
  'Approved Release PR and current squash merge must match');
}

async function authorizedRelease(ctx, approved, tip, selectEvidence = readEvidence) {
  const pr = ctx.repoApi('pulls/' + approved.number);
  assertMergedPr(ctx, pr, approved, tip);
  const base = ctx.git('show', '-s', '--format=%P', tip);
  requireMatching(SHA.test(base), 'Expected a protected squash merge with exactly one parent');
  ctx.git('fetch', '--quiet', '--no-tags', 'origin', pr.head.sha);
  requireMatching(ctx.git('rev-parse', 'FETCH_HEAD^{commit}') === approved.head &&
    ctx.git('rev-parse', 'FETCH_HEAD^{tree}') === approved.tree &&
    ctx.git('rev-parse', tip + '^{tree}') === approved.tree && strictHead(ctx, pr.head.sha, base),
  'Head or squash tree differs from the approval');
  const stable = resolveStableBaseline(ctx, base, { historical: true });
  const latest = ctx.repoApi('releases/latest');
  requireMatching(latest.tag_name === stable.tag ||
    (latest.tag_name === approved.tag && latest.target_commitish === tip && latest.author?.id === OWNER),
  'Latest differs from the approved baseline and recovery release');
  const { pending } = await forecast(ctx, base, stable);
  requireMatching(pending && approved.tag === pending.tag && expectedTree(ctx, base, pending.changes) === approved.tree &&
    pr.title === pending.proposal.title.toString() && (pr.body || '').trim() === pending.proposal.body.toString().trim(),
  'Merged tree or metadata differs from Release Please');
  requireMatching(isDeepStrictEqual(ctx.jsonAt(tip, MANIFEST), { [ctx.config.package_path]: pending.version }),
    'Integrated manifest differs from the approved version');

  const evidence = selectEvidence(ctx, pr, { base, head: approved.head, tree: approved.tree, stable }, approved);
  requireMatching(SHA.test(evidence.tested_merge), 'Invalid certified merge identity');
  ctx.git('fetch', '--quiet', '--no-tags', 'origin', evidence.tested_merge);
  requireMatching(ctx.git('rev-parse', 'FETCH_HEAD^{commit}') === evidence.tested_merge &&
    checkParents(ctx, evidence.tested_merge, base, approved.head) &&
    ctx.git('rev-parse', evidence.tested_merge + '^{tree}') === approved.tree,
  'Git merge tested in AWS differs from the integrated release');
  const scm = new Snapshot(ctx, base, stable, []);
  // Recovery can run after the kit has removed the pending label. The readback
  // above determines eligibility and Release Please still computes the notes.
  scm.pullRequestIterator = async function* () {
    yield { sha: tip, number: pr.number, title: pr.title, body: pr.body || '',
      headBranchName: pr.head.ref, baseBranchName: pr.base.ref, labels: ['autorelease: pending'], files: [] };
  };
  const manifest = await Manifest.fromManifest(scm, ctx.branch, undefined, undefined, { logger });
  const releases = await manifest.buildReleases();
  const [release] = releases;
  requireMatching(releases.length === 1 && release.tag.toString() === approved.tag && release.sha === tip &&
    !release.draft && !release.prerelease && release.notes.trim() &&
    ctx.gitRaw(['show', tip + ':' + ctx.config.changelog_path]).includes(release.notes.trim()),
  'Release Please notes or tag differ from the integrated changelog');
  const ref = candidateRef(pending.tag, pr.number, approved.head, base, evidence.tested_merge);
  const candidate = { ref, commit: approved.head, tree: approved.tree, prerelease: false,
    source: 'git::' + ctx.url + '.git?ref=' + approved.head };
  const proof = {
    repository: ctx.repository, version: pending.version, tag: pending.tag, previous_stable_version: stable.version,
    stable, pull_request: pr.number, candidate_head: approved.head, certified_tree: approved.tree,
    merge_commit: tip, base, result: 'success', policy_version: ctx.config.policy_version,
    publisher_id: ctx.config.publisher.id, metadata_digest: metadata(pr), release_candidate: candidate,
    revisions: { kit: ctx.config.kit.revision, policy: ctx.git('rev-parse', base + '^{tree}') },
    ...evidence,
  };
  return { proof, name: release.name || pending.tag, notes: release.notes };
}

// This observer shares the writer's proof checks, but never selects the publish operation.
async function inspectRelease(ctx, tip) {
  return inspectPublication(ctx, tip, async ({ pr, base, merge, tree, tag }) => {
    assertRules(ctx);
    const { run } = latestQualification(ctx, pr, base);
    if (!run) throw new CertificationEvidenceError('Missing release qualification');
    return authorizedRelease(ctx, { number: pr.number, head: pr.head.sha, tree, merge, tag,
      run: run.id, attempt: run.run_attempt }, tip);
  });
}

async function main(write) {
  const env = process.env;
  const selection = options(env, loadEvent(env));
  const preview = contextAt(env.GITHUB_SHA, env);
  requireThat(preview.repository === REPO && preview.config.publisher.id === OWNER && preview.config.mode === 'preview',
    'Unexpected Release Please installation');
  const ctx = new Context({ ...preview.config, mode: 'active', merge_actor_ids: [OWNER] }, env);
  ctx.repositoryId = REPO_ID;
  const tip = ctx.fetchBranch();
  requireThat(tip === env.GITHUB_SHA && ctx.git('rev-parse', 'HEAD') === tip, 'Use a run from the current protected main');
  assertRules(ctx);
  const proposal = selection.operation === 'publish' ? await authorizedRelease(ctx, selection, tip) : null;
  let pending = null;
  if (selection.operation === 'reconcile') {
    const status = await inspectRelease(ctx, tip);
    if (status.state === 'awaiting-publication') {
      console.log('Release Please · ' + status.tag + ' · ' + status.state);
      return;
    }
    requireThat(status.state === 'published', 'Release Please · ' + status.tag + ' · ' + status.state);
    ({ pending } = await forecast(ctx, tip, status.stable));
  }
  if (!write) {
    if (selection.artifact) probeArtifactRead(ctx, selection.artifact);
    cliOutput({ writer_allowed: true });
    console.log('Read-only release prerequisites verified.');
    return;
  }
  assertWriterContext(ctx);
  if (selection.operation === 'identity') {
    console.log('Release identity and repository access verified.');
    if (selection.artifact) {
      try {
        probeArtifactRead(ctx, selection.artifact);
      } catch {
        console.error('Release Actions artifact read probe failed.');
        process.exitCode = 1;
      }
    }
    return;
  }
  if (!proposal) {
    if (pending) ensureReleaseLabels(ctx);
    await reconcile(ctx, tip);
    return;
  }
  const { proof } = proposal;
  requireThat(ctx.fetchBranch() === tip &&
    metadata(ctx.repoApi('pulls/' + proof.pull_request)) === proof.metadata_digest,
  'Main or proposal metadata changed during publication');
  const [owner, repo] = ctx.repository.split('/');
  const github = await GitHub.create({ owner, repo, token: ctx.token, apiUrl: ctx.config.github.api,
    graphqlUrl: ctx.config.github.graphql, logger });
  ensureReleaseLabels(ctx);
  createCandidate(ctx, { repository: ctx.repository, pr_number: proof.pull_request, candidate: proof.release_candidate,
    forecast: { combined: { tag: proof.tag } }, head: proof.candidate_head, base: proof.base,
    tested: proof.tested_merge, tree: proof.certified_tree });
  await publish(ctx, github, proposal);
  requireThat(resolveStableBaseline(ctx, tip).commit === tip && ctx.repoApi('releases/latest').tag_name === proof.tag,
    'Latest and the verified manifest must agree after publishing');
}

module.exports = { authorizedRelease, assertMergedPr, assertRules, ensureReleaseLabels, inspectRelease, options, main, probeArtifactRead };
if (require.main === module) main(process.argv[2] === 'write').catch(error => {
  // User or server-controlled messages can include credentials or private data.
  // Only print messages from the read-only process, which has no PAT.
  if (process.argv[2] === 'preflight' && typeof error.message === 'string' &&
      !(/Command failed|Unexpected token|JSON input|Unexpected end/.test(error.message))) {
    console.error(error.message.split('\n')[0]);
  } else {
    console.error('Release management did not complete. Check approval, PAT identity, repository access and recovery status.');
  }
  process.exitCode = 1;
});
