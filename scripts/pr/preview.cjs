
'use strict';

// Read trusted workflow metadata and summaries. Release gates live outside this renderer.
const {execFileSync} = require('node:child_process');
const path = require('node:path');
const {contractSummary, proofApplies, upgradeSummary} = require('./summary.cjs');
const kit = file => require(path.join(process.env.KIT_ROOT, 'release', file + '.cjs'));
const {Context, contextAt, requireThat, metadata} = kit('context');
const {inspectRelease} = require('../release/manage.cjs');
const {forecast} = kit('preview');
const {buildCandidate} = kit('engine');
const {render, upsert} = kit('compact-comment');

function json(script, args, timeout, env=process.env) {
  return JSON.parse(execFileSync('python3', ['-B', path.join(__dirname, script), ...args.map(String)], {
    encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'], timeout, env,
    maxBuffer: 256 * 1024,
  }));
}

const snapshot = number => json('review.py', [number], 90000);
function declarations(s) {
  if (!s.current) return {status: 'review'};
  try {
    return json('contract_delta.py', [s.stable, s.tree], 6000, {
      PATH: process.env.PATH, LANG: 'C.UTF-8', GIT_CONFIG_NOSYSTEM: '1',
    });
  } catch {
    return {status: 'review'};
  }
}

function aws(ctx, s) {
  const prefix = 'ECS pr-' + s.number + ' ';
  const list = ctx.repoApi('actions/workflows/candidate.yml/runs?event=workflow_dispatch&branch=main&per_page=100')
    .workflow_runs.filter(x => x.display_title.startsWith(prefix) && x.head_repository?.id === 1498701422 &&
      x.actor?.id === 82914085 && x.event === 'workflow_dispatch' && x.head_branch === 'main')
    .sort((a,b)=>b.id-a.id);
  const r = list[0];
  if (!r) return {state:'absent'};
  if (r.workflow_id !== 456182753 || r.display_title !== prefix+s.ticket || r.head_sha !== s.base || r.run_attempt !== 1)
    return {state:'invalid'};
  const result = {id:r.id, state:r.conclusion || 'pending'};
  if (result.state !== 'success') return result;
  const jobs = ctx.repoApi('actions/runs/'+r.id+'/attempts/1/jobs').jobs;
  if (jobs.length !== 1 || jobs[0].name !== 'ecs' || jobs[0].conclusion !== 'success' ||
      !jobs[0].steps.some(x => x.name === 'Validar conta, plano, cluster e limpeza' && x.conclusion === 'success')) {
    return {...result, state:'missing'};
  }
  const seconds=(Date.parse(jobs[0].completed_at)-Date.parse(jobs[0].started_at))/1000;
  const files = ctx.repoApi('actions/runs/'+r.id+'/artifacts').artifacts.filter(a =>
    a.name === 'ecs-evidence-'+r.id+'-1' && !a.expired &&
    Number.isSafeInteger(a.id) && a.size_in_bytes <= 65536 && /^sha256:[a-f0-9]{64}$/.test(a.digest));
  if (!Number.isFinite(seconds) || seconds < 0 || files.length !== 1) return {...result, state:'missing'};
  return {...result, job:jobs[0].id, seconds, artifact:files[0].id, digest:files[0].digest};
}

function observe(live, s) {
  if (live.state !== 'success') return live;
  try {
    const proof = json('evidence.py', [live.artifact, live.digest], 22000);
    if (proofApplies(proof, s, live)) return {...live, proof};
  } catch {
    // The Actions conclusion alone is insufficient for the summary.
  }
  return {...live, state:'incomplete'};
}

const status = {failure:'falhou', cancelled:'cancelado', pending:'em execução', missing:'sem evidência',
  incomplete:'evidência incompleta', stale:'invalidado', skipped:'ignorado', success:'passou'};

function body(ctx, s, view, live, contract={status:'review'}) {
  const ci = s.ci;
  const docs = s.profile === 'docs';
  const passed = !docs && s.current && !s.draft && ci.status === 'success' &&
    live.state === 'success' && proofApplies(live.proof, s, live);
  const {lines: details, review} = contractSummary(contract);
  let action;
  if (!s.current) action = '⚠️ Evidência invalidada. Revalidar a proposta atual.';
  else if (ci.status === 'failure') action = '❌ Contratos falharam. Corrija o primeiro erro no CI.';
  else if (ci.status !== 'success') action = '⏳ Conferir contratos · ' + (status[ci.status] || 'sem confirmação');
  else if (docs) action = '📄 Revisar documentação. AWS não aplicável.';
  else if (s.draft) action = '⏳ Concluir revisão do rascunho.';
  else if (live.state === 'invalid') action = '⚠️ AWS invalidada. Revisar a nova proposta e autorizar novamente.';
  else if (passed) action = review ? '⚠️ Ciclo AWS concluído. Revisar a compatibilidade do contrato antes da seleção.'
    : '✅ Ciclo AWS concluído. Revisar a cobertura e decidir a seleção ou publicação.';
  else if (live.state === 'absent') action = '⏳ Owner · revisar o conteúdo e autorizar o SHA quando AWS for aplicável.';
  else if (live.state === 'pending') action = '⏳ Aguardar certificação na AWS.';
  else action = '⚠️ AWS · '+(status[live.state]||'sem confirmação')+'. Conferir execução e inventário.';
  const version = x => x.increment === 'NONE' ? 'NONE' : x.increment + ' ' + x.tag;
  const headings = render(ctx,null,'PENDENTE').split('\n').slice(0,2);
  const lines = [...headings, '', '**'+action+'**', ''];
  if (view && s.current) {
    lines.push('Estável **'+view.stable+'** · PR **'+version(view.individual)+'** · main **'+version(view.accumulated)+'**');
    if (view.combined.tag !== view.individual.tag) lines.push('Com o PR · '+version(view.combined));
    if (view.breaking.individual.length || view.breaking.accumulated.length)
      lines.push('⚠️ Quebra declarada. Revisar migração.');
  } else lines.push('Previsão indisponível para a revisão atual.');
  lines.push('', ...details);
  if (!docs && review) lines.push('Compatibilidade · conferir alterações com os consumidores afetados.');
  if (passed) lines.push('Consumidor exercitado · configuração Brownfield preservada.');
  lines.push('', 'Contratos · '+(status[ci.status]||'sem confirmação') +
    (ci.status === 'success' ? ' · JUnit obrigatório verificado no CI sem AWS' : ''));

  const proof = live.proof;
  if (passed) {
    const {greenfield, brownfield, nondefault} = proof.scenarios;
    lines.push(
      'Greenfield e Brownfield · passaram em '+proof.region+'. Identidades 3/3 preservadas.',
      ...upgradeSummary(brownfield.upgrade),
      'Cleanup · confirmado para os ciclos executados.',
      nondefault ? 'Greenfield adicional · estratégia conferida com peso '+nondefault.weight+'.'
        : 'Cobertura · consumidor padrão. Não há cenário adicional de peso nesta execução.');
  } else if (docs) {
    lines.push('Sem plano AWS. Greenfield, Brownfield e limpeza não se aplicam.');
  } else {
    lines.push('Greenfield, Brownfield e operações AWS · sem evidência atual completa.',
      live.state === 'absent' ? 'Cleanup · sem execução atual.' : 'Cleanup · sem confirmação para esta revisão.');
  }
  lines.push('Cobertura de runtime · cluster vazio, sem prova de workloads.');

  const links=[];
  if (ci.id) links.push('[CI]('+ctx.url+'/actions/runs/'+ci.id+'/attempts/'+ci.attempt+')');
  if (live.id) links.push('[AWS]('+ctx.url+'/actions/runs/'+live.id+')');
  if (links.length) lines.push('', links.join(' · '));
  lines.push('', '<details><summary>Identidade, plano e revisão</summary>', '');
  if (passed) lines.push(
    '- Job AWS · '+live.seconds+' s · serial Brownfield '+proof.scenarios.brownfield.serial.join(' → '),
    '- SHA256 do plano de upgrade · `'+proof.scenarios.brownfield.upgrade.sha256+'`',
    '- Lockfile · `'+proof.tools.lock_sha256+'`',
    '- Terraform '+proof.tools.terraform,
    '- Evidência AWS '+live.artifact+' · `'+live.digest+'`');
  if (view && s.current) lines.push('- Previsão com este PR · '+version(view.combined));
  for (const key of ['head','base','observed','merge','tree','stable','policy','metadata','ticket'])
    if (s[key]) lines.push('- '+key+' `'+s[key]+'`');
  if (ci.artifact) lines.push('- JUnit '+ci.artifact+' · `'+ci.digest+'`');
  lines.push('- Release Please 17.6.0 · comentário informativo', '', '</details>');
  return lines.join('\n');
}

function unchanged(ctx,pr,result) {
  const marker=render(ctx,null,'PENDENTE').split('\n')[0];
  const comments=ctx.repoApi('issues/'+pr.number+'/comments?per_page=100',{paginate:true}).flat()
    .filter(c=>c.user?.id===ctx.config.ci.comment_author_id && c.body?.startsWith(marker));
  requireThat(comments.length<=1,'Duplicate managed comment');
  return comments[0]?.body===result;
}

async function preview(ctx,number,stable) {
  const s = snapshot(number);
  const pr = ctx.repoApi('pulls/'+number);
  requireThat(pr.head.sha === s.head && pr.base.sha === s.observed && stable.commit === s.stable,'Revisão mudou');
  const v = s.current ? (await forecast(ctx,s.base,stable,pr)).view : null;
  if (v) v.stable=stable.tag;
  const live=aws(ctx,s);
  const result=body(ctx,s,v,observe(live,s),declarations(s));
  if (unchanged(ctx,pr,result)) return 'unchanged';
  const current=snapshot(number);
  const finalPr=ctx.repoApi('pulls/'+number);
  requireThat(current.ticket === s.ticket && metadata(finalPr)===metadata(pr) &&
    finalPr.head.sha===s.head && finalPr.base.sha===s.observed && finalPr.state==='open' &&
    JSON.stringify(aws(ctx,current))===JSON.stringify(live),'Reconciliar novamente');
  upsert(ctx,finalPr,result);
  console.log('PR',number,s.profile,s.ci.status,live.state,v?.individual.increment,v?.accumulated.increment);
}

async function main() {
  const base=execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
  const installation=contextAt(base);
  requireThat(installation.config.mode==='preview' && installation.repoApi('commits/main').sha===base,'Modo ou base inválido');
  const ctx=new Context({ ...installation.config, merge_actor_ids: [installation.config.publisher.id] });
  ctx.repositoryId=1498701422;
  const status=await inspectRelease(ctx,base);
  if (status.state !== 'published') {
    const message='Release Please · '+status.tag+' · '+status.state;
    if (status.state === 'awaiting-publication') console.log(message);
    else {
      console.error(message);
      process.exitCode=1;
    }
    return;
  }
  const {stable}=status;
  const history=await forecast(ctx,base,stable);
  console.log('Release Please · main', history.pending?.tag || 'NONE');
  const prs=ctx.repoApi('pulls?state=open&base=main&per_page=100',{paginate:true}).flat()
    .filter(pr=>pr.head.repo?.full_name===ctx.repository);
  if (process.argv.includes('--batch')) {
    const selected=process.argv.slice(3).map(Number);
    const changes=selected.map(n=>{
      const pr=prs.find(p=>p.number===n);
      requireThat(pr && snapshot(n).current,'PR não elegível');
      return {sha:pr.head.sha,message:pr.title+'\n\n'+(pr.body||''),
        files:ctx.gitRaw(['diff','--name-only','-z',base,pr.head.sha]).split('\0').filter(Boolean)};
    });
    const batch=await buildCandidate(ctx,base,stable,[...changes,...history.history]);
    console.log('SIMULATED',selected,batch?.tag || 'NONE');
    return;
  }
  requireThat(process.env.GITHUB_ACTIONS==='true','Escrita somente em workflow confiável');
  for (const pr of prs) {
    for(let attempt=1;attempt<=3;attempt++) {
      try { await preview(ctx,pr.number,stable); break; }
      catch(error) {
        if (attempt===3) {
          console.error('Falha ao reconciliar PR',pr.number,error.name);
          process.exitCode=1;
        } else await new Promise(resolve=>setTimeout(resolve,2000));
      }
    }
  }
}
if(require.main===module) main().catch(()=>{console.error('Falha no preview da base');process.exitCode=1;});
module.exports={body,aws,observe,preview,unchanged};
