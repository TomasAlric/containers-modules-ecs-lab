// Main-only Release Please controller. Dispatch "publish" is the C4 execution.
const { join } = require('node:path');
const { isDeepStrictEqual } = require('node:util');
const kit = file => require(join(process.env.KIT_ROOT, 'release', file + '.cjs'));
const { Context, contextAt, loadEvent, assertWriterContext, metadata, MANIFEST, SHA, requireThat } = kit('context');
const { resolveStableBaseline } = kit('baseline');
const { candidateRef, checkParents, forecast, sameRepoPr, strictHead } = kit('preview');
const { Snapshot, expectedTree, logger } = kit('engine');
const { reconcile } = kit('candidate');
const { publish } = kit('publication');
const { createCandidate } = kit('rc');
const { GitHub, Manifest } = require(join(process.env.KIT_ROOT, 'release/node_modules/release-please'));
const { readEvidence } = require('./evidence.cjs');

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
  if (input.operation !== 'publish') return { operation: input.operation };
  const number = name => {
    const value = Number(input[name]);
    requireThat(/^[1-9][0-9]*$/.test(input[name] || '') && Number.isSafeInteger(value), 'Missing approved coordinates');
    return value;
  };
  requireThat([input.approved_head, input.approved_tree, input.approved_merge].every(value => SHA.test(value || '')) &&
    typeof input.approved_tag === 'string' && input.approved_tag.length <= 40,
  'Publication requires the approved head, tree, squash merge and tag');
  return { operation: 'publish', number: number('pr'), head: input.approved_head, tree: input.approved_tree,
    merge: input.approved_merge, tag: input.approved_tag,
    run: number('certification_run'), attempt: number('certification_attempt') };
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

function assertMergedPr(ctx, pr, approved, tip) {
  requireThat(pr.number === approved.number && sameRepoPr(ctx, pr) &&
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
  requireThat(SHA.test(base), 'Expected a protected squash merge with exactly one parent');
  ctx.git('fetch', '--quiet', '--no-tags', 'origin', pr.head.sha);
  requireThat(ctx.git('rev-parse', 'FETCH_HEAD^{commit}') === approved.head &&
    ctx.git('rev-parse', 'FETCH_HEAD^{tree}') === approved.tree &&
    ctx.git('rev-parse', tip + '^{tree}') === approved.tree && strictHead(ctx, pr.head.sha, base),
  'Head or squash tree differs from the approval');
  const stable = resolveStableBaseline(ctx, base, { historical: true });
  const latest = ctx.repoApi('releases/latest');
  requireThat(latest.tag_name === stable.tag ||
    (latest.tag_name === approved.tag && latest.target_commitish === tip && latest.author?.id === OWNER),
  'Latest differs from the approved baseline and recovery release');
  const { pending } = await forecast(ctx, base, stable);
  requireThat(pending && approved.tag === pending.tag && expectedTree(ctx, base, pending.changes) === approved.tree &&
    pr.title === pending.proposal.title.toString() && (pr.body || '').trim() === pending.proposal.body.toString().trim(),
  'Merged tree or metadata differs from Release Please');
  requireThat(isDeepStrictEqual(ctx.jsonAt(tip, MANIFEST), { [ctx.config.package_path]: pending.version }),
    'Integrated manifest differs from the approved version');

  const evidence = selectEvidence(ctx, pr, { base, head: approved.head, tree: approved.tree, stable }, approved);
  requireThat(SHA.test(evidence.tested_merge), 'Invalid certified merge identity');
  ctx.git('fetch', '--quiet', '--no-tags', 'origin', evidence.tested_merge);
  requireThat(ctx.git('rev-parse', 'FETCH_HEAD^{commit}') === evidence.tested_merge &&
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
  requireThat(releases.length === 1 && release.tag.toString() === approved.tag && release.sha === tip &&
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
    const stable = resolveStableBaseline(ctx, tip);
    requireThat(ctx.repoApi('releases/latest').tag_name === stable.tag, 'Resolve publication recovery before reconciling');
    ({ pending } = await forecast(ctx, tip, stable));
  }
  if (!write) {
    console.log('Read-only release prerequisites verified.');
    return;
  }
  assertWriterContext(ctx);
  if (selection.operation === 'identity') {
    console.log('Release identity and repository access verified.');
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

module.exports = { authorizedRelease, assertMergedPr, assertRules, ensureReleaseLabels, options, main };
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
