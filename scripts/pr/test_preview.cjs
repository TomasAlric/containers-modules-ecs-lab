// Run from a clean trusted checkout with KIT_ROOT pointing at the pinned kit.
const assert = require('node:assert/strict');
const kit = process.env.KIT_ROOT + '/release/';
const {body, aws} = require('./preview.cjs');
const base = require('child_process').execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
const ctx = require(kit+'context.cjs').contextAt(base);
const stable = require(kit+'baseline.cjs').resolveStableBaseline(ctx,base);
async function test() {
  for(const [type,tag] of [['fix','v1.0.1'],['feat','v1.1.0'],['docs',null],['chore',null],['feat!','v2.0.0']]) {
    const c = await require(kit+'engine.cjs').buildCandidate(ctx,base,stable,[
      {message:type+': test',files:['main.tf'],sha:base}]);
    assert.equal(c?.tag ?? null,tag);
    console.log(type,tag||'NONE');
  }
  const s = {number:8, profile:'build',current:true,ci:{status:'success'},ticket:'new',base};
  for (const state of ['invalid','pending','failure','missing','skipped','cancelled','absent','success']) {
    const out=body(ctx,s,null,{state});
    assert.equal(out.includes('Piloto AWS concluído'),state==='success');
    assert.equal(out.includes('somente output'),state==='success');
    assert.ok(out.startsWith('<!-- release-impact-certification-marker:v2 -->'));
  }
  for (const status of ['stale','failure','missing','incomplete','skipped','cancelled']) {
    assert.ok(!body(ctx,{...s,ci:{status}},null,{state:'success'}).includes('Piloto AWS concluído'));
  }
  const run = {id:4,display_title:'ECS pr-8 new',head_repository:{id:1498701422},actor:{id:82914085},
    event:'workflow_dispatch',head_branch:'main',head_sha:base,run_attempt:1,conclusion:'success'};
  const old={...run,id:3};
  const fake = {repoApi:()=>({workflow_runs:[old,run]})};
  run.display_title='ECS pr-8 old';
  assert.equal(aws(fake,s).state,'invalid');
  console.log('Renderer e descarte de conclusão anterior · PASS');
}
test().catch(error=>{console.error(error.message); process.exitCode=1;});
