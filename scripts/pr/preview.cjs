// Presentation for an informational AWS pilot. This never issues a release certificate.
const {execFileSync} = require('node:child_process');
const path = require('node:path');
const kit = file => require(path.join(process.env.KIT_ROOT, 'release', file + '.cjs'));
const {contextAt, requireThat, metadata} = kit('context');
const {resolveStableBaseline} = kit('baseline');
const {forecast} = kit('preview');
const {buildCandidate} = kit('engine');
const {render, upsert} = kit('compact-comment');
const snapshot = number => JSON.parse(execFileSync('python3',
  ['-B','scripts/pr/review.py',String(number)],{encoding:'utf8'}));
const effect = {
  run: 'tags · rejeita chaves vazias ou só com espaços. Corrija essas chaves se existirem. O consumidor padrão não precisa de edição.',
  build: 'fargate_weight · novo input opcional e output, padrão 1. O consumidor padrão mantém os inputs.',
  docs: 'Só documentação. HCL do consumidor e do módulo inalterados.',
  stale: 'A base ou a proposta mudou. Atualize a branch e confira a nova execução.',
  unreviewed: 'Diferença fora dos perfis revisados. Revisar o contrato e os efeitos antes de liberar AWS.',
};
function aws(ctx, s) {
  const prefix = 'ECS pr-' + s.number + ' ';
  const list = ctx.repoApi('actions/workflows/candidate.yml/runs?event=workflow_dispatch&branch=main&per_page=100')
    .workflow_runs.filter(x => x.display_title.startsWith(prefix) && x.head_repository?.id === 1498701422 &&
      x.actor.id === 82914085 && x.event === 'workflow_dispatch' && x.head_branch === 'main')
    .sort((a,b)=>b.id-a.id);
  const r = list[0];
  if (!r) return {state:'absent'};
  if (r.display_title !== prefix+s.ticket || r.head_sha !== s.base || r.run_attempt !== 1)
    return {state:'invalid'};
  const result = {id:r.id, state:r.conclusion || 'pending'};
  if (result.state === 'success') {
    const jobs = ctx.repoApi('actions/runs/'+r.id+'/attempts/1/jobs').jobs;
    if (jobs.length !== 1 || jobs[0].name !== 'ecs' || jobs[0].conclusion !== 'success' ||
        !jobs[0].steps.some(x => x.name === 'Validar conta, plano, cluster e limpeza' && x.conclusion === 'success'))
      result.state = 'missing';
  }
  return result;
}
const status = {failure:'falhou',cancelled:'cancelado',pending:'em execução',missing:'sem evidência',
  incomplete:'evidência incompleta',stale:'invalidado',skipped:'ignorado',success:'passou'};
function body(ctx,s,view,live) {
  const ci = s.ci;
  const eligible = ['run','build'].includes(s.profile) && s.current && !s.draft;
  const passed = eligible && ci.status === 'success' && live.state === 'success';
  let action;
  if (!s.current) action = '⚠️ Evidência invalidada. Revalidar a proposta atual.';
  else if (ci.status === 'failure') action = '❌ Contratos falharam. Corrija o primeiro erro no CI.';
  else if (ci.status !== 'success') action = '⏳ Conferir contratos · ' + (status[ci.status] || 'sem confirmação');
  else if (s.profile === 'docs') action = '📄 Revisar documentação. AWS não aplicável.';
  else if (!eligible) action = '⚠️ Revisão de escopo pendente. AWS bloqueada.';
  else if (live.state === 'invalid') action = '⚠️ AWS invalidada. Revisar e autorizar novamente.';
  else if (passed) action = '✅ Piloto AWS concluído. Revisar a inclusão no lote.';
  else if (live.state === 'absent') action = '⏳ Owner · revisar e autorizar o SHA para AWS.';
  else if (live.state === 'pending') action = '⏳ Aguardar certificação na AWS.';
  else action = '⚠️ AWS · '+(status[live.state]||'sem confirmação')+'. Conferir execução e inventário.';
  const version = x => x.increment === 'NONE' ? 'NONE' : x.increment + ' ' + x.tag;
  const headings = render(ctx,null,'PENDENTE').split('\n').slice(0,2);
  const lines = [...headings,'', '**'+action+'**', '',effect[s.profile]];
  if (view && s.current) {
    lines.push('', 'Estável **'+view.stable+'** · PR **'+version(view.individual)+'** · main **'+version(view.accumulated)+'**',
      'Previsão após este PR · '+version(view.combined));
    if (view.breaking.individual.length || view.breaking.accumulated.length)
      lines.push('⚠️ Quebra declarada. Revisar migração.');
  } else lines.push('Previsão indisponível para a revisão atual.');
  lines.push('', 'Contratos · '+(status[ci.status]||'sem confirmação') +
    (ci.status === 'success' ? ' · 19 casos Terraform, AWS e Time simulados' : ''));
  if (passed) {
    lines.push(s.profile === 'build' ? 'Upgrade · somente output fargate_weight = 1. Sem operações na infraestrutura.' :
      'Upgrade · no-op confirmado, sem apply do plano vazio.',
      'Greenfield e Brownfield passaram. Sem substituição ou exclusão no upgrade. Identidade, idempotência e limpeza confirmadas.');
  } else if (s.profile === 'docs') {
    lines.push('Sem plano AWS. Greenfield, Brownfield e limpeza não se aplicam.');
  } else {
    lines.push('Greenfield e Brownfield sem confirmação atual. Operações, substituições e exclusões sem prova de plano.');
    lines.push(live.state === 'absent' ? 'Sem provisionamento nesta tentativa. Limpeza não executada.' : 'Limpeza sem confirmação para esta revisão.');
  }
  lines.push('Workloads e disponibilidade não avaliados.');
  const links=[];
  if (ci.id) links.push('[CI]('+ctx.url+'/actions/runs/'+ci.id+'/attempts/'+ci.attempt+')');
  if (live.id) links.push('[AWS]('+ctx.url+'/actions/runs/'+live.id+')');
  if (links.length) lines.push('',links.join(' · '));
  lines.push('', '<details><summary>Revisão, autorização e evidência</summary>', '');
  for (const key of ['head','base','merge','tree','stable','policy','metadata','ticket'])
    if (s[key]) lines.push('- '+key+' `'+s[key]+'`');
  if (ci.artifact) lines.push('- JUnit '+ci.artifact+' · `'+ci.digest+'`');
  lines.push('- Terraform 1.17.3 · Release Please 17.6.0 · preview informativo', '', '</details>');
  return lines.join('\n');
}
async function preview(ctx,number) {
  const s = snapshot(number);
  const pr = ctx.repoApi('pulls/'+number);
  const stable = resolveStableBaseline(ctx,s.base);
  requireThat(pr.head.sha === s.head && pr.base.sha === s.base && stable.commit === s.stable,'Revisão mudou');
  const v = s.current ? (await forecast(ctx,s.base,stable,pr)).view : null;
  if (v) v.stable=stable.tag;
  const live=aws(ctx,s);
  const result=body(ctx,s,v,live);
  const current=snapshot(number);
  const finalPr=ctx.repoApi('pulls/'+number);
  requireThat(current.ticket === s.ticket && metadata(finalPr)===metadata(pr) &&
    finalPr.head.sha===s.head && finalPr.base.sha===s.base && finalPr.state==='open' &&
    JSON.stringify(aws(ctx,current))===JSON.stringify(live),'Reconciliar novamente');
  upsert(ctx,finalPr,result);
  console.log('PR',number,s.profile,s.ci.status,live.state,v?.individual.increment,v?.accumulated.increment);
}
async function main() {
  const base=execFileSync('git',['rev-parse','HEAD'],{encoding:'utf8'}).trim();
  const ctx=contextAt(base);
  requireThat(ctx.config.mode==='preview' && ctx.repoApi('commits/main').sha===base,'Modo ou base inválido');
  const stable=resolveStableBaseline(ctx,base);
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
      try { await preview(ctx,pr.number); break; }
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
module.exports={body,aws};
