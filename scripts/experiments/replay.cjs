// Compare the same renderer with double validation always vs only before a change.
// GH access is read-only. The central upsert writes into this process only.
const {execFileSync} = require('node:child_process');
const {performance} = require('node:perf_hooks');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {preview} = require('../pr/preview.cjs');
const kit = path.join(process.env.KIT_ROOT,'release');
const {contextAt} = require(path.join(kit,'context.cjs'));
const {resolveStableBaseline} = require(path.join(kit,'baseline.cjs'));
const {forecast} = require(path.join(kit,'preview.cjs'));
const git = (...args) => execFileSync('git',args,{encoding:'utf8'}).trim();
const base = '6b6a35936a6f219280b82f1c191eabde0761d523';
const heads = {7:'71d73daa3637a745ad475c140b7364b434f11df1',8:'35b0fb32fb29c93a8647e939ad3f40259d630e4a'};

async function main() {
  const mode = process.argv[2];
  assert.ok(['full','fast'].includes(mode));
  assert.equal(git('rev-parse','HEAD'),base);
  const ctx=contextAt(base);
  const remote=ctx.repoApi.bind(ctx);
  const comments=new Map();
  let writes=0, skips=0, discarded=0, first, consolidated;
  const seen=[];
  // Do not send any comment or arbitrary data to GitHub, even in local runs.
  ctx.repoApi = (endpoint, options={})=>{
    const read=/^issues\/(7|8)\/comments\?per_page=100$/.exec(endpoint);
    if(read && !options.method) {
      const row=comments.get(Number(read[1]));
      return [row?[row]:[]];
    }
    if(options.method) {
      const put=/^issues\/(7|8)\/comments$/.exec(endpoint);
      assert.ok(put && options.method==='POST');
      const n=Number(put[1]);
      assert.ok(!comments.has(n));
      const {body}=options.data;
      assert.ok(body.includes(heads[n]) && body.includes('Piloto AWS concluído'));
      assert.ok(body.includes(n===7?'no-op confirmado':'somente output'));
      comments.set(n,{id:n,user:{id:ctx.config.ci.comment_author_id},body});
      if(process.env.EXAMPLE_DIR) fs.writeFileSync(path.join(process.env.EXAMPLE_DIR,'pr-'+n+'.md'),body+'\n');
      ++writes;
      return;
    }
    return remote(endpoint,options);
  };
  const t=performance.now();
  const elapsed=()=>Math.round(performance.now()-t);
  const events = ['current','duplicate','late'];
  for (const event of events) {
    assert.equal(remote('commits/main').sha,base);
    if(event==='late') {
      const old = remote('actions/runs/49745113166/attempts/2');
      assert.equal(old.head_sha,'59c8667dbb1fa01e9888ca4dd2340f927a78d41a');
      assert.notEqual(old.head_sha,heads[8]);
      ++discarded;
    }
    const stable=resolveStableBaseline(ctx,base);
    await forecast(ctx,base,stable);
    for(const n of [7,8]) {
      const state=await preview(ctx,n,stable,mode==='fast');
      if(state==='unchanged') ++skips;
      const current=comments.get(n);
      assert.ok(current.body.includes(heads[n]));
      if(!first) first=elapsed();
      if(!consolidated && comments.size===2) consolidated=elapsed();
      seen.push(crypto.createHash('sha256').update(current.body).digest('hex'));
    }
  }
  assert.deepEqual(seen.slice(0,2),seen.slice(2,4));
  assert.deepEqual(seen.slice(0,2),seen.slice(4));
  assert.equal(writes,2);
  assert.equal(skips,mode==='fast'?4:0);
  console.log('MEASURE',JSON.stringify({mode,events:events.length,proposals:2,ms:elapsed(),
    first_ms:first,consolidated_ms:consolidated,github_writes:0,shadow_writes:writes,skips,
    old_input_ignored:discarded,body_sha256:seen.slice(0,2)}));
}
main().catch(error=>{console.error('Replay failed',error.name,error.code||'',error.stack.split('\n')
  .filter(s=>s.includes('replay.cjs:') || s.includes('preview.cjs:')).slice(0,3));process.exitCode=1;});
