
'use strict';

const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {join} = require('node:path');
const {body, aws, unchanged} = require('./preview.cjs');
const {proofApplies} = require('./summary.cjs');
const kit = process.env.KIT_ROOT + '/release/';
const base = '6b6a35936a6f219280b82f1c191eabde0761d523';
const ctx = require(kit+'context.cjs').contextAt(base, {});
const stable = ctx.jsonAt(base,'.release/brownfield.json');

const h = n => String(n).repeat(40);
const d = n => String(n).repeat(64);
const s = {number:8, profile:'unreviewed', current:true, ci:{
  status:'success',id:1,attempt:1,artifact:2,digest:'sha256:'+d(9),
}, base, head:h(1), tree:h(2), merge:h(3), stable:stable.commit, policy:h(4), release_metadata:d(4), ticket:d(5)};
const zero = {create:0,update:0,replace:0,delete:0};
const summarized = (operations, outputs={}, attributes={}) => ({
  operations, outputs, attributes, applied:Object.values(operations).some(Boolean) || !!Object.keys(outputs).length,
  sha256:d(7), idempotent:true,
});
const proof = {schema:1,kind:'functional',pr:s.number,run:3,attempt:1,region:'us-east-1',metadata:s.release_metadata,
  ...Object.fromEntries(['head','tree','base','merge','stable','policy','ticket','ci'].map(k=>[k,s[k]])),
  tools:{terraform:'1.17.3',lock_sha256:d(6)},
  scenarios:{
    greenfield:{cleanup:true,create:summarized({...zero,create:3})},
    brownfield:{cleanup:true,create:summarized({...zero,create:3}),
      upgrade:summarized(zero,{display_name:'create'}),identity:{lineage:true,arn:true,ids:3},serial:[4,5]},
  }};
const live = {id:3,artifact:6,digest:'sha256:'+d(8),seconds:35,state:'success',proof};
const contract = {status:'observed',changes:[
  {kind:'variable',name:'label_suffix',fields:['added','optional']},
  {kind:'output',name:'display_name',fields:['added']},
]};
const mock = {
  stable:'v1.0.0',individual:{tag:'v1.1.0',increment:'MINOR'},
  combined:{tag:'v1.1.0',increment:'MINOR'},accumulated:{increment:'NONE'},
  breaking:{individual:[],accumulated:[]},
};

async function test() {
  for (const [type,tag] of [['fix','v1.0.1'],['feat','v1.1.0'],['docs',null],['chore',null],['feat!','v2.0.0']]) {
    const c = await require(kit+'engine.cjs').buildCandidate(ctx,base,stable,[
      {message:type+': test',files:['main.tf'],sha:base}]);
    assert.equal(c?.tag ?? null,tag);
  }
  const result = body(ctx,s,mock,live,contract);
  for (const expected of ['Ciclo AWS concluído','label_suffix','somente output · `display_name`',
    '0 criar · 0 atualizar · 0 substituir · 0 excluir','Cleanup · confirmado','MINOR v1.1.0','main **NONE**',
    '3/3 preservadas']) assert.ok(result.includes(expected), expected);
  for (const state of ['invalid','pending','failure','missing','skipped','cancelled','absent','incomplete']) {
    const rendered = body(ctx,s,null,{...live,state},contract);
    assert.ok(!rendered.includes('Ciclo AWS concluído') && !rendered.includes('0 criar'));
  }
  for (const status of ['stale','failure','missing','incomplete','skipped','cancelled']) {
    assert.ok(!body(ctx,{...s,ci:{status}},null,live).includes('Ciclo AWS concluído'));
  }
  for (const key of ['head','base','merge','tree','stable','policy','ticket']) {
    assert.equal(proofApplies({...proof,[key]:h(0)},s,live),false,key);
  }
  assert.ok(!proofApplies({...proof,metadata:d(0)},s,live));
  for (const mutate of [
    p=>p.scenarios.brownfield.cleanup=false,
    p=>p.scenarios.brownfield.upgrade.operations.replace=1,
    p=>p.scenarios.brownfield.upgrade.applied=false,
    p=>p.scenarios.brownfield.upgrade.outputs['bad\nattribute']='create',
    p=>p.scenarios.brownfield.identity.ids=2,
    p=>p.scenarios.brownfield.serial=[4,4],
  ]) {
    const altered = structuredClone(proof);
    mutate(altered);
    assert.equal(proofApplies(altered,s,live),false);
  }
  const rerun = {id:4, workflow_id:456182753, display_title:'ECS pr-8 '+s.ticket, head_repository:{id:1498701422},
    actor:{id:82914085}, event:'workflow_dispatch',head_branch:'main',head_sha:base,run_attempt:2,conclusion:'success'};
  const old = {...rerun,id:3,run_attempt:1,display_title:'ECS pr-8 previous'};
  const api = {repoApi:()=>({workflow_runs:[old,rerun]})};
  assert.equal(aws(api,s).state,'invalid');
  const bot = {user:{id:ctx.config.ci.comment_author_id},body:result};
  const current=(comments)=>unchanged({config:ctx.config,repoApi:()=>[comments]},s,result);
  assert.equal(current([bot]),true);
  assert.equal(current([{...bot,user:{id:1}}]),false);
  assert.equal(current([{...bot,body:result+' altered'}]),false);
  assert.throws(()=>current([bot,bot]),/Duplicate/);
  const realDelta=JSON.parse(execFileSync('python3', ['-B','scripts/pr/contract_delta.py',stable.commit,
    '35b0fb32fb29c93a8647e939ad3f40259d630e4a'], {encoding:'utf8'}));
  assert.equal(realDelta.status,'observed');
  assert.ok(body(ctx,s,mock,{state:'absent'},realDelta).includes('Input `fargate_weight` · adição, opcional · padrão 1'));
  console.log('Renderer · contrato inédito, metadados, evidência ausente/obsoleta e cleanup · PASS');
  execFileSync(process.execPath, [join(__dirname, 'test_preview_reconciliation.cjs')], {stdio:'inherit'});
}

test().catch(error=>{console.error(error.message); process.exitCode=1;});
