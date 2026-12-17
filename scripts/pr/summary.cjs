
'use strict';

const digest = /^[a-f0-9]{64}$/;
const label = /^[A-Za-z][A-Za-z0-9_-]{0,63}$/;
const pathName = /^[A-Za-z][A-Za-z0-9_.\[\]-]{0,160}$/;
const operations = ['create', 'update', 'replace', 'delete'];
const fields = {
  added: 'adição', removed: 'remoção', optional: 'opcional', required: 'obrigatório',
  description: 'descrição', type: 'tipo', default: 'padrão', validation: 'validação',
  nullable: 'aceitação de nulo', sensitive: 'sensibilidade', ephemeral: 'valor efêmero',
  deprecated: 'depreciação', value: 'valor', precondition: 'precondição', depends_on: 'dependências',
};

function contractSummary(data) {
  if (data?.status !== 'observed' || !Array.isArray(data.changes)) {
    return {lines: ['Contrato · comparação pendente de revisão.'], review: true};
  }
  if (!data.changes.length) return {
    lines: ['Contrato · nenhuma alteração nas declarações públicas comparadas.'], review: false,
  };
  const review = data.changes.some(row => row.fields.some(f =>
    !['added', 'optional', 'description', 'deprecated'].includes(f)));
  const lines = data.changes.slice(0, 8).map(row => {
    if (!label.test(row.name) || !['variable', 'output'].includes(row.kind) ||
        !row.fields.every(f => Object.hasOwn(fields, f))) throw new Error('Declaração inesperada');
    const defaults = typeof row.default === 'boolean' || Number.isSafeInteger(row.default) ? ' · padrão ' + row.default : '';
    return '- ' + (row.kind === 'variable' ? 'Input' : 'Output') + ' `' + row.name + '` · ' +
      row.fields.map(f => fields[f]).join(', ') + defaults;
  });
  if (data.changes.length > lines.length) lines.push('- Alterações adicionais · ' + (data.changes.length - lines.length));
  return {lines: ['**Contrato Terraform**', ...lines], review};
}

function integer(n) {
  return Number.isSafeInteger(n) && n >= 0;
}

function effect(p) {
  if (!p || !digest.test(p.sha256) || p.idempotent !== true ||
      !p.operations || Object.keys(p.operations).length !== operations.length ||
      !operations.every(x => integer(p.operations[x])) ||
      typeof p.outputs !== 'object' || p.outputs === null || Array.isArray(p.outputs) ||
      typeof p.attributes !== 'object' || p.attributes === null || Array.isArray(p.attributes)) return false;
  if (!Object.entries(p.outputs).every(([key, value]) =>
    label.test(key) && ['create', 'update', 'delete'].includes(value))) return false;
  if (!Object.entries(p.attributes).every(([key, value]) =>
    pathName.test(key) && Array.isArray(value) && value.every(a => pathName.test(a)))) return false;
  const changed = Object.values(p.operations).some(n => n > 0) || Object.keys(p.outputs).length > 0;
  return p.applied === changed && p.operations.replace === 0 && p.operations.delete === 0;
}

function sameCI(a, b) {
  return a?.status === 'success' && b.status === 'success' &&
    ['id', 'attempt', 'artifact', 'digest'].every(key => a[key] === b[key]);
}

function proofApplies(proof, s, live) {
  if (proof?.schema !== 1 || !['functional', 'release'].includes(proof.kind) ||
      proof.pr !== s.number || proof.run !== live.id || proof.attempt !== 1 || proof.metadata !== s.release_metadata || !s.release_metadata ||
      !['us-east-1', 'sa-east-1'].includes(proof.region) || !sameCI(proof.ci, s.ci) ||
      !['head', 'tree', 'base', 'merge', 'stable', 'policy', 'ticket'].every(k => s[k] && s[k] === proof[k])) {
    return false;
  }
  const gf = proof.scenarios?.greenfield;
  const bf = proof.scenarios?.brownfield;
  const extra = proof.scenarios?.nondefault;
  const identity = bf?.identity;
  return gf?.cleanup === true && bf?.cleanup === true &&
    effect(gf.create) && effect(bf.create) && effect(bf.upgrade) &&
    identity?.lineage === true && identity.arn === true && identity.ids === 3 &&
    Array.isArray(bf.serial) && bf.serial.length === 2 && bf.serial.every(integer) &&
    (bf.upgrade.applied ? bf.serial[0] < bf.serial[1] : bf.serial[0] === bf.serial[1]) &&
    (!extra || (extra.cleanup === true && effect(extra.create) && Number.isSafeInteger(extra.weight))) &&
    digest.test(proof.tools?.lock_sha256) && typeof proof.tools?.terraform === 'string' &&
    /^\d+\.\d+\.\d+$/.test(proof.tools.terraform);
}

function upgradeSummary(p) {
  const changes = Object.keys(p.outputs);
  const rendered = changes.slice(0, 6).map(name => '`' + name + '`').join(', ');
  const out = Object.values(p.operations).some(n => n > 0) ? 'operações em recursos' :
    changes.length ? 'somente output · ' + rendered : 'no-op confirmado';
  const names = Object.entries(p.attributes).flatMap(([address, attrs]) => attrs.map(k => address + ' · ' + k));
  return [
    '**Upgrade** · ' + out + (p.applied ? ' · mesmo plano aplicado.' : ' · sem apply.'),
    operations.map(k => p.operations[k] + ' ' + ({create: 'criar', update: 'atualizar', replace: 'substituir', delete: 'excluir'}[k])).join(' · '),
    ...names.slice(0, 6).map(name => '- `' + name + '`'),
  ];
}

module.exports = {contractSummary, proofApplies, upgradeSummary};
