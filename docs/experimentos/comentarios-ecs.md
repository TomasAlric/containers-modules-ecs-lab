# Comparação visual do comentário

As duas colunas de evidência usam os mesmos heads. A primeira versão foi publicada pelo bot da main. A segunda foi renderizada em modo de leitura pelo [replay](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881) com os resultados das mesmas execuções. O ensaio usa cópias em memória e não edita os comentários reais. A última versão da apresentação continua em revisão no [PR #13](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/13).

| Pergunta do CODEOWNER | Main ao fim da certificação | Proposta |
|---|---|---|
| Mudança no contrato | Sim, por perfil revisado | Sim, por perfil revisado |
| Ajuste do consumidor | Sim | Sim |
| Recurso ou atributo afetado | Sim, no-op ou só output | Sim, inclui os objetos preservados |
| Quatro contagens de operações | Implícitas no upgrade, ausentes na instalação | Explícitas no upgrade, totais de instalação e limpeza separados |
| Cobertura e lacunas | Contratos, dois ciclos e ausência de workloads | Acrescenta limite do teste de peso real |
| Cleanup | Confirmação conjunta | Confirmação com contagem por ciclo |
| Próxima ação | Revisar lote | Revisar compatibilidade específica |
| Versões | Individual, main e com o PR | Mesmo conteúdo, repetição recolhida |

Contagem manual de campos explícitos, 7/8 e 8/8 para o caso certificado. Sem medição de satisfação. O recorte anterior de 5/6 tinha outra rubrica e antecedeu a prova AWS. A evidência de upgrade explica parte importante da melhoria. Se o job, a prova de execução ou o digest não estiverem disponíveis, a proposta não mostra sucesso. A leitura dos logs depende de formato e retenção. Não é uma autorização para publicar.

## RUN · [#7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711)

### Antes · publicado em 12:59:11 UTC

> ## Release & Certification
>
> **✅ Piloto AWS concluído. Revisar a inclusão no lote.**
>
> tags · rejeita chaves vazias ou só com espaços. Corrija essas chaves se existirem. O consumidor padrão não precisa de edição.
>
> Estável **v1.0.0** · PR **PATCH v1.0.1** · main **NONE**
> Previsão após este PR · PATCH v1.0.1
>
> Contratos · passou · 19 casos Terraform, AWS e Time simulados
> Upgrade · no-op confirmado, sem apply do plano vazio.
> Greenfield e Brownfield passaram. Sem substituição ou exclusão no upgrade. Identidade, idempotência e limpeza confirmadas.
> Workloads e disponibilidade não avaliados.
>
> [CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978574/attempts/1) · [AWS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49801104428)

### Depois · proposto com dados reais

## Release & Certification

**✅ Piloto AWS concluído. CODEOWNER · revisar compatibilidade das tags antes do lote.**

Tags · chaves vazias ou só com espaços passam a falhar. Corrija essas chaves. O consumidor testado não mudou.

Estável **v1.0.0** · PR **PATCH v1.0.1** · main **NONE**

Contratos · passou · 19 casos Terraform, AWS e Time simulados

**Upgrade** · no-op confirmado, sem apply do plano vazio.
0 criar · 0 atualizar · 0 substituir · 0 excluir. Cluster, associação e espera preservados.

Greenfield e baseline · 3 criações cada. Limpeza confirmada · 3 exclusões por ciclo.
API ECS, identidade e idempotência passaram. Peso real 1, sem teste de outros pesos na AWS.
Workloads e disponibilidade não avaliados.

<details><summary>Execuções, plano e revisão</summary>

[CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978574/attempts/1) · [AWS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49801104428)

- Job AWS · 325 s · serial Brownfield 40 → 40
- SHA256 do plano de upgrade · `d54f13774f0ea2a9cd29be900c0a3de87d0202c182849df781c27abff76f8724`
- Lockfile · `dfc5add5041f5e2883dd41a2cb52efed74e99ed67cee3213a1e08db28e9d54e3`
- Providers AWS 6.75.0 e Time 0.14.2
- Previsão com este PR · PATCH v1.0.1
- head `71d73daa3637a745ad475c140b7364b434f11df1`
- base `6b6a35936a6f219280b82f1c191eabde0761d523`
- observed `6b6a35936a6f219280b82f1c191eabde0761d523`
- merge `290849c426275bb2991e208f37c156d019aa701a`
- tree `788fdced337a7864e4b18bb4c8de68c45b8eae4d`
- stable `5d9fa99b081abb6dfd7cf392a699dd4da55b9835`
- policy `8f4a733b0f7d5c3c7195fb38cab69d0c4bb28c9b`
- metadata `651a77812e6ac944c6459053878581482dbb2e00960b884588d43330146bdb52`
- ticket `5ad0204a3f12dca0a072f7a7ecb5d185b415665fe3aa58900ee84b36f96a826e`
- JUnit 16974795653 · `sha256:452702bef5d5d1b330e286e7134f069a6cf7c6db8063e391e59aa559a2dce6ab`
- Terraform 1.17.3 · Release Please 17.6.0 · preview informativo

</details>

## BUILD · [#8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418)

### Antes · publicado em 13:05:18 UTC

> ## Release & Certification
>
> **✅ Piloto AWS concluído. Revisar a inclusão no lote.**
>
> fargate_weight · novo input opcional e output, padrão 1. O consumidor padrão mantém os inputs.
>
> Estável **v1.0.0** · PR **MINOR v1.1.0** · main **NONE**
> Previsão após este PR · MINOR v1.1.0
>
> Contratos · passou · 19 casos Terraform, AWS e Time simulados
> Upgrade · somente output fargate_weight = 1. Sem operações na infraestrutura.
> Greenfield e Brownfield passaram. Sem substituição ou exclusão no upgrade. Identidade, idempotência e limpeza confirmadas.
> Workloads e disponibilidade não avaliados.
>
> [CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154/attempts/1) · [AWS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49802230200)

### Depois · proposto com dados reais

## Release & Certification

**✅ Piloto AWS concluído. CODEOWNER · revisar o novo contrato antes do lote.**

`fargate_weight` · input opcional e novo output. O consumidor testado manteve o código e usou o padrão 1.

Estável **v1.0.0** · PR **MINOR v1.1.0** · main **NONE**

Contratos · passou · 19 casos Terraform, AWS e Time simulados

**Upgrade** · somente output `fargate_weight = 1`. Mesmo plano aplicado.
0 criar · 0 atualizar · 0 substituir · 0 excluir. Cluster, associação e espera preservados.

Greenfield e baseline · 3 criações cada. Limpeza confirmada · 3 exclusões por ciclo.
API ECS, identidade e idempotência passaram. Peso real 1, sem teste de outros pesos na AWS.
Workloads e disponibilidade não avaliados.

<details><summary>Execuções, plano e revisão</summary>

[CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154/attempts/1) · [AWS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49802230200)

- Job AWS · 311 s · serial Brownfield 46 → 47
- SHA256 do plano de upgrade · `39dae11b2c470d713492884d34c68a71070ad5a80f39b7343efe616006885a67`
- Lockfile · `dfc5add5041f5e2883dd41a2cb52efed74e99ed67cee3213a1e08db28e9d54e3`
- Providers AWS 6.75.0 e Time 0.14.2
- Previsão com este PR · MINOR v1.1.0
- head `35b0fb32fb29c93a8647e939ad3f40259d630e4a`
- base `6b6a35936a6f219280b82f1c191eabde0761d523`
- observed `6b6a35936a6f219280b82f1c191eabde0761d523`
- merge `bb6eadec3ec9fafaf1ff774cac23054aa72675c9`
- tree `a1558c1ca00407148d716635b8b9f9f05f92ef5e`
- stable `5d9fa99b081abb6dfd7cf392a699dd4da55b9835`
- policy `8f4a733b0f7d5c3c7195fb38cab69d0c4bb28c9b`
- metadata `5047adc66688302af1e22eeeb8683a06963d9e90b74ea683fecf74538debd0cf`
- ticket `66429eda259bcc45ac374bbf0c18a25d4a0b4615d0743b4913d7b906122d83e3`
- JUnit 16974443094 · `sha256:5ecccbfa454b8e545cc4683ee90dafc90dcbfec2353a82197edd9299f7af9459`
- Terraform 1.17.3 · Release Please 17.6.0 · preview informativo

</details>
