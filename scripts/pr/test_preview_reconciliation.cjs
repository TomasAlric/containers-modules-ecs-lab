'use strict';

const assert = require('node:assert/strict');
const child = require('node:child_process');
const {mkdtempSync, readFileSync, rmSync, writeFileSync} = require('node:fs');
const {tmpdir} = require('node:os');
const {basename, join} = require('node:path');

const root = process.env.KIT_ROOT;
const {Context, contextAt} = require(join(root, 'release/context.cjs'));
const {render} = require(join(root, 'release/compact-comment.cjs'));
const base = '3f9653eea76fbe9a93aa262e04fd1257eabef53f';
const stable = {tag:'v1.1.0', version:'1.1.0', commit:'835f175c9cb25b853ba201ef8dc38c3756dfb2e7'};
const {config, repository} = contextAt(base, {});
const marker = render(null, null, 'PENDENTE').split('\n')[0];
const bot = {id:config.ci.comment_author_id};

const read = file => JSON.parse(readFileSync(file, 'utf8'));
const save = (file, fixture) => writeFileSync(file, JSON.stringify(fixture));

function installFixture(file) {
  const fixture = read(file);
  require('../release/manage.cjs').inspectRelease = async () => ({state:fixture.release, tag:stable.tag, stable});
  Context.prototype.api = () => assert.fail('Unexpected external GitHub API call');
  Context.prototype.repoApi = function(route, options = {}) {
    if (options.method) {
      const entry = fixture.prs.find(pr => route === 'issues/comments/' + pr.comments[0].id);
      assert.ok(entry && options.method === 'PATCH', 'Only the existing managed comments may be patched');
      fixture.attempts.push(entry.number);
      save(file, fixture);
      if (entry.number === fixture.failPr) throw Error('Injected PATCH failure');
      entry.comments[0].body = options.data.body;
      save(file, fixture);
      return;
    }
    if (route === 'commits/main') return {sha:base};
    if (route.startsWith('pulls?state=open&')) return [fixture.prs.map(({pr}) => pr)];
    if (route.startsWith('actions/workflows/candidate.yml/')) return {workflow_runs:fixture.runs};
    const entry = fixture.prs.find(pr => route === 'pulls/' + pr.number ||
      route === 'issues/' + pr.number + '/comments?per_page=100');
    assert.ok(entry, 'Unexpected read route: ' + route);
    return route.startsWith('pulls/') ? entry.pr : [entry.comments];
  };
  const original = child.execFileSync;
  child.execFileSync = (command, args, options) => {
    if (command === 'git') return original(command, args, options);
    assert.equal(command, 'python3');
    if (basename(args[1]) === 'contract_delta.py') return JSON.stringify({status:'observed', changes:[]});
    assert.equal(basename(args[1]), 'review.py');
    const entry = fixture.prs.find(pr => pr.number === Number(args[2]));
    assert.ok(entry, 'Unexpected PR snapshot request');
    return JSON.stringify(entry.snapshot);
  };
}

function testCli() {
  const tmp = mkdtempSync(join(tmpdir(), 'ecs-preview-reconcile-'));
  const clone = join(tmp, 'lab');
  const file = join(tmp, 'fixture.json');
  const env = {PATH:process.env.PATH, HOME:tmp, GIT_CONFIG_NOSYSTEM:'1', GIT_CONFIG_GLOBAL:'/dev/null',
    GIT_TERMINAL_PROMPT:'0'};
  const git = (...argv) => child.execFileSync('git', argv, {cwd:clone, env, encoding:'utf8'}).trim();
  try {
    child.execFileSync('git', ['clone', '--quiet', '--shared', '--no-checkout', process.cwd(), clone], {env});
    git('remote', 'set-url', 'origin', config.github.server + '/' + repository + '.git');
    git('checkout', '--quiet', '--detach', base);
    const refs = git('for-each-ref', 'refs/tags');
    const makePr = (number, current) => {
      const head = current ? base : stable.commit;
      const repo = {full_name:repository};
      return {number, pr:{number, state:'open', title:'chore: technical fixture', body:'',
        base:{repo, ref:'main', sha:base}, head:{repo, ref:'technical-' + number, sha:head}},
        snapshot:{number, current, base, observed:base, head, stable:stable.commit, ticket:'fixture-' + number,
          profile:current ? 'unreviewed' : 'stale', ci:{status:current ? 'success' : 'stale'}},
        comments:[
          {id:number, user:bot, body:marker + '\nold preview'},
          {id:number + 100, user:{id:1}, body:marker + '\nmanual comment'},
          {id:number + 200, user:bot, body:'unrelated bot comment'},
        ]};
    };
    const fixture = {release:'published', prs:[makePr(11, true), makePr(12, false)], attempts:[],
      runs:[{id:9, display_title:'ECS pr-12 old-ticket', head_repository:{id:1498701422},
        actor:{id:config.publisher.id}, event:'workflow_dispatch', head_branch:'main',
        head_sha:stable.commit, workflow_id:456182753, run_attempt:1, conclusion:'success'}]};
    save(file, fixture);
    function run(expected) {
      const result = child.spawnSync(process.execPath, ['--require', __filename, join(__dirname, 'preview.cjs')], {
        cwd:clone, encoding:'utf8', timeout:20000,
        env:{...env, KIT_ROOT:root, ECS_PREVIEW_FIXTURE:file, GITHUB_ACTIONS:'true', GITHUB_REPOSITORY:repository,
          GITHUB_SERVER_URL:config.github.server, GITHUB_API_URL:config.github.api, GITHUB_GRAPHQL_URL:config.github.graphql,
          KIT_REPOSITORY:config.kit.repository, KIT_REVISION:config.kit.revision},
      });
      assert.ifError(result.error);
      assert.equal(result.status, expected, result.stdout + result.stderr);
      assert.equal(git('for-each-ref', 'refs/tags'), refs, 'The preview must preserve tag refs');
      return result;
    }

    const first = run(0);
    assert.match(first.stdout, /Release Please · main NONE/);
    const reconciled = read(file);
    assert.deepEqual(reconciled.attempts, [11, 12]);
    for (const [i, entry] of reconciled.prs.entries()) {
      assert.equal(entry.comments[0].id, entry.number);
      assert.deepEqual(entry.comments[0].user, bot);
      assert.ok(entry.comments[0].body.startsWith(marker + '\n'));
      assert.deepEqual(entry.comments.slice(1), fixture.prs[i].comments.slice(1));
    }
    assert.match(reconciled.prs[0].comments[0].body, /PR \*\*NONE\*\* · main \*\*NONE\*\*/);
    assert.match(reconciled.prs[1].comments[0].body, /Evidência invalidada/);
    assert.doesNotMatch(reconciled.prs[1].comments[0].body, /Ciclo AWS concluído|0 criar/);
    run(0);
    assert.deepEqual(read(file), reconciled, 'Replay must perform zero writes');

    for (const [release, exit] of [['awaiting-publication', 0], ['divergent', 1], ['recovery-required', 1]]) {
      const blocked = {...reconciled, release, attempts:[]};
      save(file, blocked);
      const {stdout, stderr} = run(exit);
      assert.ok((exit ? stderr : stdout).includes('Release Please · v1.1.0 · ' + release));
      assert.deepEqual(read(file), blocked, 'Non-published states must not write');
    }

    save(file, {...fixture, failPr:11});
    assert.match(run(1).stderr, /Falha ao reconciliar PR 11 Error/);
    assert.deepEqual(read(file).attempts, [11, 11, 11, 12], 'A genuine failure is reported after retry and the next PR is still evaluated');
    console.log('CLI do preview · NONE, múltiplos PRs, autoria, replay, evidência obsoleta, estados de publicação e falha real · PASS');
  } finally {
    rmSync(tmp, {recursive:true, force:true});
  }
}

if (require.main === module) testCli();
else installFixture(process.env.ECS_PREVIEW_FIXTURE);
