const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { mkdtempSync, rmSync, writeFileSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { test } = require('node:test');
const { assertRules, authorizedRelease, ensureReleaseLabels, inspectRelease, options, probeArtifactRead } = require('./manage.cjs');
const { run, tokenFromResponse } = require('./secret.cjs');
const { contextAt, metadata, sha256 } = require(join(process.env.KIT_ROOT, 'release/context.cjs'));
const { reconcile } = require(join(process.env.KIT_ROOT, 'release/candidate.cjs'));
const { forecast } = require(join(process.env.KIT_ROOT, 'release/preview.cjs'));

const ID = 1498701422;
const OWNER = 82914085;
const install = '9fa28ba824d10920f7b5e6e5823e40343db25f18';
const stableRef = '5d9fa99b081abb6dfd7cf392a699dd4da55b9835';
const runRef = '71d73daa3637a745ad475c140b7364b434f11df1';
const buildRef = '35b0fb32fb29c93a8647e939ad3f40259d630e4a';
const repo = 'TomasAlric/containers-modules-ecs-lab';

test('secret failures cannot invoke the writer or use a fallback credential', () => {
  const fixture = 'github_pat_fixture0123456789abcdef';
  const stored = JSON.stringify(JSON.stringify({ github_pat: fixture }));
  assert.equal(tokenFromResponse(stored), fixture);
  for (const input of ['null', JSON.stringify('{}'), JSON.stringify(JSON.stringify({ github_pat: 'different' })),
    JSON.stringify(JSON.stringify({ github_pat: fixture + '\n::echo::on' }))]) {
    assert.throws(() => tokenFromResponse(input), /structure/);
  }
  for (const status of [1, 254, null]) {
    const calls = [];
    assert.throws(() => run((...args) => {
      calls.push(args);
      return { status, stdout: stored };
    }, { GH_TOKEN: 'fixture fallback' }, () => assert.fail('unexpected mask')), /Unable to read/);
    assert.equal(calls.length, 1);
  }
  const simulated = [];
  run((file, argv, options) => {
    simulated.push([file, argv, options]);
    if (file === 'aws') return { status: 0, stdout: stored };
    assert.equal(simulated.length, 3);
    assert.equal(options.env.GH_TOKEN, fixture);
    assert.equal(options.env.AWS_SESSION_TOKEN, undefined);
    assert.equal(options.env.ACTIONS_ID_TOKEN_REQUEST_TOKEN, undefined);
    assert.equal(argv.includes(fixture), false);
    return { status: 0, stdout: '' };
  }, { AWS_SESSION_TOKEN: 'fixture', ACTIONS_ID_TOKEN_REQUEST_TOKEN: 'fixture' },
  masked => simulated.push([masked]));
  assert.deepEqual(simulated[1], [fixture]);
});

test('only owner dispatch can request C4 while push only reconciles', () => {
  const env = {
    GITHUB_ACTIONS: 'true', RELEASE_ENABLED: 'true', GITHUB_REPOSITORY: repo,
    GITHUB_REPOSITORY_ID: String(ID), GITHUB_REF: 'refs/heads/main',
    GITHUB_WORKFLOW_REF: repo + '/.github/workflows/release-management.yml@refs/heads/main',
    PUBLICATION_ENVIRONMENT: 'release', GITHUB_ACTOR_ID: String(OWNER), GITHUB_RUN_ATTEMPT: '1',
  };
  const input = { inputs: { operation: 'publish' } };
  assert.deepEqual(options({ ...env, GITHUB_EVENT_NAME: 'push' }, input), { operation: 'reconcile' });
  const dispatch = { ...env, GITHUB_EVENT_NAME: 'workflow_dispatch' };
  assert.throws(() => options(dispatch, input), /approved head/);
  assert.deepEqual(options(dispatch, { inputs: { operation: 'identity', probe_artifact_id: '1234' } }),
    { operation: 'identity', artifact: 1234 });
  assert.throws(() => options(dispatch, { inputs: { operation: 'publish', probe_artifact_id: '1234' } }),
    /only valid for identity/);
  assert.throws(() => options(dispatch, { inputs: { operation: 'identity', probe_artifact_id: '../zip' } }),
    /Missing approved coordinates/);
  assert.throws(() => options({ ...dispatch, GITHUB_ACTOR_ID: '9999' }, input), /fresh dispatch/);
  assert.throws(() => options({ ...dispatch, GITHUB_RUN_ATTEMPT: '2' }, input), /fresh dispatch/);
  assert.throws(() => options({ ...dispatch, GITHUB_REF: 'refs/heads/topic' }, input), /protected main/);
  assert.throws(() => options({ ...env, GITHUB_EVENT_NAME: 'pull_request' }, input), /fresh dispatch/);
});

test('identity probes a main contracts ZIP using reads only and validates integrity', () => {
  const blob = Buffer.from('sanitized fixture archive');
  const run = { id: 20, workflow_id: 30, event: 'push', head_sha: 'a'.repeat(40),
    status: 'completed', conclusion: 'success', run_attempt: 1 };
  const artifact = { id: 10, name: 'ecs-contracts-20-1', size_in_bytes: blob.length, expired: false,
    digest: 'sha256:' + sha256(blob),
    workflow_run: { id: 20, repository_id: ID, head_repository_id: ID, head_branch: 'main', head_sha: run.head_sha } };
  const calls = [];
  let bytes = blob;
  const ctx = { config: { ci: { workflow_id: 30, artifact_prefix: 'ecs-contracts' } },
    repoApi(route, opts) {
      calls.push(route);
      assert.equal(opts?.method, undefined);
      if (route === 'actions/artifacts/10') return artifact;
      if (route === 'actions/runs/20') return run;
      assert.equal(route, 'actions/artifacts/10/zip');
      assert.deepEqual(opts, { raw: true });
      return bytes;
    } };
  probeArtifactRead(ctx, 10);
  assert.deepEqual(calls, ['actions/artifacts/10', 'actions/runs/20', 'actions/artifacts/10/zip']);
  bytes = Buffer.from('wrong bytes');
  assert.throws(() => probeArtifactRead(ctx, 10), /expected digest/);
  artifact.expired = true;
  assert.throws(() => probeArtifactRead(ctx, 10), /unexpired/);
  artifact.expired = false;
  artifact.workflow_run.head_branch = 'feature';
  assert.throws(() => probeArtifactRead(ctx, 10), /protected main/);
});

test('the writer initializes the two Release Please labels once', () => {
  const labels = new Map();
  let writes = 0;
  const ctx = { repoApi(endpoint, opts = {}) {
    if (endpoint === 'labels' && opts.method === 'POST') {
      assert.ok(!labels.has(opts.data.name));
      labels.set(opts.data.name, opts.data);
      writes++;
      return opts.data;
    }
    assert.ok(endpoint.startsWith('labels/') && opts.missing === true);
    return labels.get(decodeURIComponent(endpoint.slice('labels/'.length))) || null;
  } };
  ensureReleaseLabels(ctx);
  ensureReleaseLabels(ctx);
  assert.equal(writes, 2);
  assert.deepEqual([...labels.keys()], ['autorelease: pending', 'autorelease: tagged']);
});

test('one accumulating Release PR and exact C4 evidence gate', async () => {
  const original = process.cwd();
  const root = mkdtempSync(join(tmpdir(), 'ecs-local-release-fixture-'));
  const dir = join(root, 'module');
  const remote = join(root, 'origin.git');
  const run = (file, args, options = {}) => execFileSync(file, args, {
    ...options, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'],
  }).trim();
  try {
    run('git', ['init', '--bare', remote]);
    run('git', ['clone', '--shared', '--no-checkout', original, dir]);
    process.chdir(dir);
    const git = (...args) => run('git', args);
    git('remote', 'set-url', 'origin', remote);
    git('config', 'user.name', 'Fixture');
    git('config', 'user.email', 'fixture@example.invalid');
    const commit = (tree, message, ...parents) => git('commit-tree', tree, ...parents.flatMap(p => ['-p', p]), '-m', message);
    function withFile(parent, source) {
      git('read-tree', parent);
      const blob = git('rev-parse', source + ':main.tf');
      git('update-index', '--cacheinfo', '100644,' + blob + ',main.tf');
      return git('write-tree');
    }
    const stable = { commit: stableRef, version: '1.0.0', tag: 'v1.0.0', release_id: 484407490 };
    const published = { id: stable.release_id, tag_name: stable.tag, assets: [], draft: false, prerelease: false };
    git('push', 'origin', stableRef + ':refs/tags/v1.0.0', install + ':refs/heads/main');
    const ctx = contextAt(install, {});
    ctx.repositoryId = ID;
    let pr, creates = 0, writes = 0;
    const sameRepo = { id: ID, full_name: repo };
    const protectedRules = [
      { type: 'deletion' }, { type: 'non_fast_forward' },
      { type: 'pull_request', parameters: { allowed_merge_methods: ['squash'], required_review_thread_resolution: true } },
      { type: 'required_status_checks', parameters: { strict_required_status_checks_policy: true,
        required_status_checks: [{ context: 'contracts', integration_id: 15368 }] } },
    ];
    const head = () => git('ls-remote', '--refs', 'origin', 'refs/heads/' + ctx.releaseBranch).split('\t')[0];
    function makeZip(proof) {
      const jsonPath = join(root, 'record.json');
      writeFileSync(jsonPath, JSON.stringify(proof));
      const archive = join(root, 'record.zip');
      run('python3', ['-c',
        'import sys,zipfile\nwith zipfile.ZipFile(sys.argv[1],"w") as z: z.write(sys.argv[2],"ecs-evidence.json")',
        archive, jsonPath]);
      return execFileSync('cat', [archive]);
    }
    let approved, doc, archive, credRun, ciRun, ciArtifact;
    let invalidDigest = false;
    const candidateId = 456182753;
    ctx.repoApi = (path, opts = {}) => {
      if (path === 'rules/branches/main') return protectedRules;
      if (path === 'git/ref/tags/v1.0.0') return { object: { sha: stableRef, type: 'commit' } };
      if (path === 'git/ref/tags/v1.1.0' || path === 'releases/tags/v1.1.0') {
        assert.equal(opts.missing, true);
        return null;
      }
      if (path.startsWith('commits/') && path.endsWith('/pulls?per_page=100')) {
        return [pr?.merge_commit_sha && path.startsWith('commits/' + pr.merge_commit_sha + '/') ? [pr] : []];
      }
      if (path === 'releases/latest' || path === 'releases/tags/v1.0.0') return published;
      if (path.startsWith('pulls?state=open&base=main')) return pr?.state === 'open' ? [pr] : [];
      if (path === 'pulls' && opts.method === 'POST') {
        writes++;
        creates++;
        pr = { number: 20, title: opts.data.title, body: opts.data.body, state: 'open', user: { id: OWNER },
          head: { ref: ctx.releaseBranch, repo: sameRepo }, base: { ref: 'main', repo: sameRepo }, labels: [] };
        return pr;
      }
      if (path === 'pulls/20' && opts.method === 'PATCH') {
        writes++;
        Object.assign(pr, opts.data);
        return pr;
      }
      if (path === 'pulls/20') return pr;
      if (path === 'issues/20/labels' && opts.method === 'POST') {
        writes++;
        pr.labels = opts.data.labels.map(name => ({ name }));
        return pr.labels;
      }
      if (path === 'actions/workflows/candidate.yml') return { path: '.github/workflows/candidate.yml', id: candidateId };
      if (path.startsWith('actions/workflows/' + candidateId + '/runs?')) return [{ workflow_runs: credRun ? [credRun] : [] }];
      if (path.startsWith('actions/workflows/' + ctx.config.ci.workflow_id + '/runs?')) return [{ workflow_runs: [ciRun] }];
      if (path === 'actions/runs/55/attempts/1/jobs') return { jobs: [{ name: 'ecs', conclusion: 'success',
        completed_at: '2026-12-17T10:00:00Z' }] };
      if (/^actions\/runs\/44\/attempts\/[12]\/jobs$/.test(path)) return { jobs: [{ name: 'contracts', conclusion: 'success',
        steps: [{ name: 'Arquivar apenas os contratos JUnit validados', conclusion: 'success' }] }] };
      if (path === 'actions/runs/55/artifacts?per_page=100') return { artifacts: [{ id: 66, name: 'ecs-evidence-55-1',
        digest: 'sha256:' + (invalidDigest ? '0'.repeat(64) : sha256(archive)), size_in_bytes: archive.length }] };
      if (path === 'actions/runs/44/artifacts?per_page=100') return { artifacts: [ciArtifact] };
      if (path === 'actions/artifacts/66/zip') return archive;
      throw Error('Unexpected fixture API call ' + path);
    };
    assertRules(ctx);
    await reconcile(ctx, install);
    assert.equal(pr, undefined);
    const first = commit(withFile(install, runRef), 'fix: reject blank ECS tag keys', install);
    git('push', 'origin', first + ':refs/heads/main');
    await reconcile(ctx, first);
    const firstProposal = head();
    assert.match(pr.title, /1\.0\.1/);
    assert.equal(git('ls-remote', 'origin', '--tags').split('\n').length, 1);

    const combined = git('merge-tree', '--write-tree', runRef, buildRef);
    const second = commit(withFile(first, combined), 'feat: expose the Fargate strategy weight', first);
    git('push', 'origin', second + ':refs/heads/main');
    assert.equal((await inspectRelease(ctx, second)).state, 'published', 'feature merge only reconciles');
    await reconcile(ctx, second);
    assert.match(pr.title, /1\.1\.0/);
    assert.match(pr.body, /reject blank ECS tag keys/);
    assert.match(pr.body, /expose the Fargate strategy weight/);
    assert.equal(pr.body.includes('clarify Spot association'), false);
    assert.equal(creates, 1);
    assert.equal(git('merge-base', firstProposal, head()), firstProposal, 'proposal ref must advance without force');
    assert.equal(git('ls-remote', 'origin', '--tags').split('\n').length, 1);

    const pendingWrites = writes;
    await reconcile(ctx, second);
    assert.equal(writes, pendingWrites, 'unchanged proposal metadata must not be rewritten');
    const combinedHead = head();
    const tree = git('rev-parse', combinedHead + '^{tree}');
    const tested = commit(tree, 'GitHub merge test fixture', second, combinedHead);
    const tip = commit(tree, 'release squash fixture', second);
    git('push', 'origin', tested + ':refs/pull/20/merge');
    git('push', 'origin', tip + ':refs/heads/main');
    approved = { number: 20, head: combinedHead, tree, merge: tip, tag: 'v1.1.0', run: 55, attempt: 1 };
    Object.assign(pr, { state: 'closed', merged: true, merge_commit_sha: tip, merged_by: { id: OWNER } });
    pr.head.sha = combinedHead;
    ciArtifact = { id: 70, digest: 'sha256:' + '4'.repeat(64), name: 'ecs-contracts-44-1' };
    const successful = { run_attempt: 1, status: 'completed', conclusion: 'success',
      repository: sameRepo, head_repository: sameRepo, actor: { id: OWNER }, triggering_actor: { id: OWNER } };
    const ticket = '2'.repeat(64);
    credRun = { ...successful, head_sha: second, id: 55, workflow_id: candidateId, event: 'workflow_dispatch',
      path: '.github/workflows/candidate.yml', head_branch: 'main', display_title: 'ECS pr-20 ' + ticket };
    ciRun = { ...successful, head_sha: combinedHead, id: 44, workflow_id: ctx.config.ci.workflow_id,
      event: 'pull_request', path: '.github/workflows/contracts.yml', display_title: 'contracts pr-20 base-' + second };
    const plan = (create, outputs = {}) => ({
      idempotent: true, applied: Boolean(create || Object.keys(outputs).length), sha256: 'a'.repeat(64),
      operations: { create, update: 0, replace: 0, delete: 0 }, attributes: {}, outputs,
    });
    doc = { schema: 1, kind: 'release', pr: 20, head: combinedHead, base: second, tree, stable: stableRef,
      region: 'us-east-1', policy: git('rev-parse', second + '^{tree}'), run: 55, attempt: 1, ticket,
      metadata: metadata(pr), merge: tested, ci: { id: 44, attempt: 1, status: 'success', artifact: 70,
        digest: ciArtifact.digest },
      tools: { terraform: '1.17.3', aws: '6.75.0', time: '0.14.2',
        lock_sha256: sha256(ctx.gitRaw(['show', second + ':examples/consumer/.terraform.lock.hcl'])) },
      upstream: { commit: '9'.repeat(40), tree: '8'.repeat(40) },
      scenarios: {
        greenfield: { cleanup: true, create: plan(3) },
        brownfield: { cleanup: true, create: plan(3), upgrade: plan(0, { fargate_weight: 'create' }),
          serial: [46, 47], identity: { lineage: true, ids: 3, arn: true } },
      },
    };
    archive = makeZip(doc);
    const receipt = await authorizedRelease(ctx, approved, tip);
    assert.equal(receipt.proof.tested_merge, tested);
    assert.equal(receipt.proof.certified_tree, tree);
    assert.equal(receipt.proof.tag, 'v1.1.0');
    assert.match(receipt.notes, /expose the Fargate strategy weight/);
    const waiting = await inspectRelease(ctx, tip);
    assert.equal(waiting.state, 'awaiting-publication');
    assert.deepEqual(waiting.proposal, receipt, 'automatic handoff would use the identical C4 gate receipt');
    assert.equal(writes, pendingWrites, 'observer makes no GitHub writes');
    assert.equal(git('ls-remote', 'origin', '--tags').split('\n').length, 1, 'observer never creates a tag');
    const validRun = credRun;
    credRun = null;
    await assert.rejects(() => authorizedRelease(ctx, approved, tip));
    assert.equal((await inspectRelease(ctx, tip)).state, 'invalid-evidence');
    credRun = validRun;
    invalidDigest = true;
    assert.equal((await inspectRelease(ctx, tip)).state, 'invalid-evidence');
    invalidDigest = false;
    pr.body += '\nchanged';
    assert.equal((await inspectRelease(ctx, tip)).state, 'divergent');
    pr.body = pr.body.slice(0, -8);
    await assert.rejects(() => authorizedRelease(ctx, approved, second), /squash merge/);
    await assert.rejects(() => authorizedRelease(ctx, { ...approved, tree: second }, tip), /tree differs/);
    await assert.rejects(() => authorizedRelease(ctx, { ...approved, tag: 'v1.0.1' }, tip), /differs from Release Please/);
    pr.body += '\nchanged';
    await assert.rejects(() => authorizedRelease(ctx, approved, tip), /metadata differs/);
    pr.body = pr.body.slice(0, -8);
    await assert.rejects(() => authorizedRelease(ctx, { ...approved, run: 54 }, tip), /AWS attempt/);
    await assert.rejects(() => authorizedRelease(ctx, { ...approved, attempt: 2 }, tip), /AWS attempt/);
    credRun.conclusion = 'failure';
    await assert.rejects(() => authorizedRelease(ctx, approved, tip), /AWS attempt/);
    credRun.conclusion = 'success';
    invalidDigest = true;
    await assert.rejects(() => authorizedRelease(ctx, approved, tip), /SHA256/);
    invalidDigest = false;
    ciRun.run_attempt = 2;
    ciArtifact.name = 'ecs-contracts-44-2';
    await assert.rejects(() => authorizedRelease(ctx, approved, tip), /Different contracts attempt/);
    ciRun.run_attempt = 1;
    ciArtifact.name = 'ecs-contracts-44-1';
    doc.scenarios.brownfield.cleanup = false;
    archive = makeZip(doc);
    await assert.rejects(() => authorizedRelease(ctx, approved, tip), /Cleanup/);
    doc.scenarios.brownfield.cleanup = true;
    doc.scenarios.brownfield.upgrade.operations.replace = 1;
    archive = makeZip(doc);
    await assert.rejects(() => authorizedRelease(ctx, approved, tip), /Unexpected resource effect/);
    assert.equal(writes, pendingWrites);
    assert.equal(git('ls-remote', 'origin', '--tags').split('\n').length, 1, 'certification gate never writes a tag');

    const prep = commit(tree, 'fix: subsequent patch fixture', tip);
    const docs = commit(tree, 'docs: subsequent documentation fixture', tip);
    const nextStable = { version: '1.1.0', tag: 'v1.1.0', commit: tip };
    assert.equal((await forecast(ctx, prep, nextStable)).pending.tag, 'v1.1.1');
    assert.equal((await forecast(ctx, docs, nextStable)).pending, null);
  } finally {
    process.chdir(original);
    rmSync(root, { recursive: true, force: true });
  }
});
