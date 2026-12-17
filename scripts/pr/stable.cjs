// Read-only reuse of the reviewed Release Please kit for a later stable version.
'use strict';
const path = require('node:path');
const kit = path.join(process.env.KIT_ROOT, 'release');
const { contextAt, requireThat, SHA } = require(path.join(kit, 'context.cjs'));
const { resolveStableBaseline } = require(path.join(kit, 'baseline.cjs'));
const base = process.argv[2];
requireThat(SHA.test(base), 'Base inválida');
const ctx = contextAt(base);
const stable = resolveStableBaseline(ctx, base);
requireThat(ctx.repoApi('releases/latest')?.tag_name === stable.tag, 'Latest diverge da versão certificada');
console.log(JSON.stringify(stable));
