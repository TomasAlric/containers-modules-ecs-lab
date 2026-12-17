// Simulate the selected order using Git objects only. Do not update branches or tags.
const assert = require('node:assert/strict');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const kit=path.join(process.env.KIT_ROOT,'release');
const {contextAt} = require(path.join(kit,'context.cjs'));
const {forecast} = require(path.join(kit,'preview.cjs'));
const {expectedTree} = require(path.join(kit,'engine.cjs'));
const base='6b6a35936a6f219280b82f1c191eabde0761d523';
const run='71d73daa3637a745ad475c140b7364b434f11df1';
const build='35b0fb32fb29c93a8647e939ad3f40259d630e4a';
const git=(...args)=>execFileSync('git',args,{encoding:'utf8',env:{...process.env,
  GIT_AUTHOR_NAME:'Containers Products', GIT_COMMITTER_NAME:'Containers Products',
  GIT_AUTHOR_EMAIL:'preview@example.invalid', GIT_COMMITTER_EMAIL:'preview@example.invalid',
  GIT_AUTHOR_DATE:'2026-12-16T12:00:00Z', GIT_COMMITTER_DATE:'2026-12-16T12:00:00Z'}}).trim();
async function main() {
  const ctx=contextAt(base, {});
  const stable=ctx.jsonAt(base,'.release/brownfield.json');
  assert.equal(git('rev-parse',stable.tag+'^{commit}'),stable.commit);
  assert.equal(git('rev-parse',stable.commit+'^{tree}'),stable.tree);
  const runTitle=git('show','-s','--format=%s',run+'^1');
  const buildTitle=git('show','-s','--format=%s',build+'^1');
  assert.equal(runTitle,'fix: reject blank ECS tag keys');
  assert.equal(buildTitle,'feat: expose the Fargate strategy weight');
  const first=git('commit-tree',run+'^{tree}','-p',base,'-m',runTitle);
  assert.notEqual(git('merge-base',first,build),first);
  const tree=git('merge-tree','--write-tree',first,build);
  assert.equal(tree,git('merge-tree','--write-tree',run,build));
  const sync=git('commit-tree',tree,'-p',build,'-p',first,'-m','chore: update simulated base');
  assert.equal(git('merge-base',first,sync),first);
  const second=git('commit-tree',tree,'-p',first,'-m',buildTitle);
  const before=await forecast(ctx,base,stable);
  const advanced=await forecast(ctx,first,stable,{title:buildTitle,body:'',head:{ref:'simulation',sha:sync}});
  const after=await forecast(ctx,second,stable);
  assert.equal(before.pending,null);
  assert.equal(advanced.pending.tag,'v1.0.1');
  assert.equal(advanced.view.individual.tag,'v1.1.0');
  assert.equal(advanced.view.combined.tag,after.pending.tag);
  const proposal=expectedTree(ctx,second,after.pending.changes);
  console.log('SIMULATED',JSON.stringify({afterRun:advanced.pending.tag,oldBuildInvalid:true,
    afterBuild:after.pending.tag,featureTree:tree,releaseTree:proposal,
    changedFiles:git('diff','--name-only',tree,proposal).split('\n'),
    exampleStillPinned:git('show',proposal+':examples/README.md').includes('?ref=v1.0.0')}));
}
main().catch(e=>{console.error(e.message);process.exitCode=1;});
