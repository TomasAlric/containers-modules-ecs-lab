# Containers Products · execução de C0 e C1

**17 de dezembro de 2026 · PARTIAL.** C0 e C1 foram aplicados e verificados. A instalação real da estável em us-east-1 passou até a idempotência. O teardown do workflow falhou antes de aplicar o destroy. A recuperação independente limpou o ambiente. O reteste da automação aguarda a integração do [PR técnico #15](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/15).

## Alterações autorizadas e leitura de retorno

| Etapa | Resultado observado |
|---|---|
| C0.1 · role ECS | Os oito statements originais e a trust foram preservados. Foram adicionados cinco statements para as seis ações ECS já homologadas, limitadas ao cluster do laboratório em us-east-1 e às mesmas condições de propriedade. A política S3 e o backend em sa-east-1 foram preservados. |
| C0.2 · leitura do PAT | Role dedicada, permissão `GetSecretValue` sobre o secret exato e região us-east-1. A trust restringe o subject imutável do Environment, a audiência STS, a ref da main, o Environment, os IDs imutáveis e o workflow `ECS Release Please`. Sem permissão IAM, ECS ou S3 na nova role. O secret existente usa KMS gerenciado pela AWS. |
| Simulador IAM | 21 cenários e 89 decisões esperadas. Operações ECS no cluster autorizado nas duas regiões e leitura única para release. Foram negados outros clusters, região cruzada, tags de propriedade divergentes, acesso ao PAT pela role ECS e operações de escrita no secret. |
| C1 · squash | [#14](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/14) integrado sem bypass. Main `a8a677e7c50a27de0970db55bf51930d6b1e0c04`, árvore `96867f44f7a914d870c243c63aa411a1f3ff8d1e`, pai `6b6a35936a6f219280b82f1c191eabde0761d523`. Ruleset ainda ativo, check obrigatório `contracts`, integração 15368, zero bypass. O [#13](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/13) foi sucedido pelo #14 e ficou sem merge separado. |
| Release Please | `ECS_RELEASE_ENABLED=true` após C0 e C1. A identidade validou OIDC, recuperação do PAT em memória no workflow protegido e identidade GitHub. Depois, a reconciliação ativa da revisão técnica concluiu sem criar branch ou PR de release. Única tag e Latest `v1.0.0`, commit `5d9fa99b081abb6dfd7cf392a699dd4da55b9835`. |

[CI da main](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069416648) · [Identidade do Release Please](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069644583) · [Reconciliação ativa](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069838651) · [Probe ECS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069649307).

O bootstrap antigo contém a comparação da política anterior de oito statements. Preservar o planejamento e readback explícitos de C0 nesta rodada. Uma atualização futura do bootstrap deve declarar os 13 statements atuais e manter a comparação estrita.

## Greenfield de v1.0.0 · execução e recuperação

1. O [run hospedado 50069833120](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069833120) verificou STS e role, checkout remoto da tag, commit e árvore, configuração e providers fixos. Encontrou state vazio e nenhum cluster ativo nas duas regiões.
2. O executor inspecionou três criações permitidas, de cluster ECS, associação de capacity providers e espera local. Aplicou o mesmo binário, SHA-256 `5746776db026846f2d43cb7436b6db8b1a91b49ba676c5e82702a3af0202e848`. A API confirmou cluster vazio, estratégia FARGATE base 0 peso 1, Spot desabilitado. O plano de idempotência retornou vazio e o serial observado foi 50.
3. O teardown foi bloqueado antes de aplicar. No grafo de destruição, `var.wrapper_sha` e `module.ecs.var.name` estavam `unknown` e sem instâncias avaliadas. As validações de conta e região estavam em `pass`. A execução no Actions terminou **FAIL**, apesar do provisioning e da idempotência aprovados. [Formato da representação dos checks](https://developer.hashicorp.com/terraform/internals/json-format#checks-representation).
4. No perfil pessoal autorizado, a recuperação confirmou o ARN, as tags, a ausência de workloads, o lineage, os três IDs e o state antes de analisar o plano. Após verificar somente três deletes autorizados e os checks citados, aplicou o mesmo binário de recuperação, SHA-256 `0d8ffa54e9698dd7e6db1785304712925f8e02198f8730cfa789271fd22b5368`. O plano não foi arquivado.
5. O readback confirmou os dois clusters `INACTIVE`, zero serviços, tasks e instâncias, state vazio com o mesmo lineage no serial 51, ausência de lock e 51 versões de state. O inventário histórico consultado somou 420.274 bytes. Nenhuma versão anterior foi apagada. Sem faturamento apurado.
6. O [PR #15](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/15) cobre apenas `scripts/certify.py` e `scripts/test_lab.py`. Head `2e4027b8f69be9ca366c4e4207dccc4970990e6f`, árvore `dcbb9d7106e60b8331b07fa250b4be761447231a`. A correção distingue checks de variável omitidos em destroy de checks reprovados ou desconhecidos em outros escopos. Mantém validação da origem e da identidade, estado, região, inventário e digest. A fixture local reproduziu a representação também para os inputs de #7 e #8.

| Observação de duração | Valor |
|---|---|
| Greenfield hospedado até a falha | 149 s de parede. 29 s de job offline e 112 s de job ECS |
| Apply de criação no Actions | Cerca de 46 s entre o digest do plano e a confirmação do apply |
| Feedback BUILD na revisão atual | 74 s desde o início do CI até atualização do comentário com contratos aprovados |
| Feedback RUN na revisão atual | 77 s desde o início do CI até atualização do comentário com contratos aprovados |
| Recuperação | Uma intervenção local, nenhuma execução funcional nova. Tempo humano não medido |

As amostras em regiões e revisões diferentes são observacionais. Nenhuma estimativa de cobrança ou ganho financeiro foi extraída.

## C2 · propostas verificadas na main atual

Base `a8a677e7c50a27de0970db55bf51930d6b1e0c04`, estável v1.0.0, política `96867f44f7a914d870c243c63aa411a1f3ff8d1e`. Os títulos Conventional Commit permanecem iguais. O corpo do #7 foi ajustado para a semântica revisada. Os checks abaixo pertencem aos heads e tentativas atuais.

| Proposta | Identidade | Evidência | Escopo AWS a autorizar |
|---|---|---|---|
| RUN · PATCH previsto | Head `8b45a78a6160a8968736fabb2cafa571d3127297`, árvore `697fa90715ec7e7b08dd29eac0388e8fefeb2db4`, merge de teste `1e53f9867ba9049c9d47cd54faf369cf8d4530f7` | [Contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069936854), [matriz](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069936744), [comentário](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711). Oito casos adicionais aceitaram espaços e valores vazios permitidos e rejeitaram chaves de comprimento zero | `standard`. Greenfield e Brownfield em us-east-1, peso 1, ausência de alterações para o consumidor anterior esperada e sujeita ao plano. Cleanup por ciclo |
| BUILD · MINOR previsto | Head `2a045f19ba0dec027236246a719aa36603091c80`, árvore `30daeebd5938ad0cf1dd197f3721a11c9b6e5140`, merge de teste `4e8c66d800456933f4a474a9498a483f1fbfce7f` | [Contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069764855), [matriz](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069764869), [comentário](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418). Nove casos adicionais, consumidor sem novo input e peso 2 encaminhado ao recurso sob mock | `nondefault`. Greenfield e Brownfield padrão com peso 1, output aditivo esperado e sujeito ao plano. Greenfield separado com peso 2, verificação na API, idempotência e cleanup |

O consumidor fixo instalou por Git remoto a v1.0.0 e os dois heads acima no mesmo diretório isolado, alternando só a referência. Commits, árvores, upstream e lockfile conferidos em `init` e `validate` sem backend e sem sessão AWS. A árvore de composição provisória `687c51cd4a6a20faac437e77a29a126080245b32` passou em 17 contratos adicionais e no cliente anterior offline. A previsão do lote permanece v1.1.0, dependente da seleção e compatibilidade aprovadas. #9 e #12 ficam fora do lote proposto.

Os dois comentários reais conservaram o marcador, o autor e seus IDs. Cada um já exibe o novo contrato, a previsão e a invalidação da certificação AWS anterior. As operações, identidade e cleanup das candidatas só serão preenchidos após nova prova aplicável.

**Ordem recomendada.** Integrar o #15 sob nova autorização técnica e retestar o Greenfield da estável com cleanup pelo próprio workflow. Em seguida sincronizar as candidatas com a nova base, regenerar os tickets e apresentar C2. Para o lote sequencial, certificar e integrar primeiro RUN, conferir proposta PATCH sem tag nova e recertificar BUILD na base resultante antes de integrar. Nenhuma certificação AWS das candidatas acima foi executada nesta etapa.

## G31–G55 · atualização do checkpoint

| ID | Estado observado |
|---|---|
| G31 | PASS · OIDC, Secrets Manager e identidade GitHub no run de identidade |
| G32 | PASS no laboratório · workflows offline sem PAT, roles separadas e escopo simulado com as políticas efetivas |
| G33 | SIMULATED · falhas de credencial e bloqueio sem fallback nas fixtures do #14 |
| G34 | PARTIAL · criação e idempotência reais em us-east-1, teardown hospedado FAIL, recuperação local AWS PASS |
| G35 | PARTIAL · decisão pela variante estreita, contrato e CI PASS, C2 pendente |
| G36 | PARTIAL · nove casos e peso 2 mock, autorização e API AWS pendentes |
| G37 | PASS no offline · classificador e renderer aprovados para mudança inédita, sem autoridade AWS |
| G38 | PASS · CI, mocks, negativos e JUnit; init e validate em 1.6.6 |
| G39 | PARTIAL · origem e lock conferidos localmente, Greenfield real por tag; Brownfield novo pendente |
| G40 | PARTIAL · comentários reais atualizados no mesmo ID e com invalidação. Resultados completos das novas candidatas e do Release PR pendentes |
| G41–G43 | BLOCKED na execução real · proposta ativa técnica NONE. Composição e atualização acumulativa seguem simuladas |
| G44 | PASS para as revisões atuais · avanço da base e mudança dos heads invalidaram a evidência histórica |
| G45 | SIMULATED · combinação negativa, replacement e ausência de prova rejeitados nos testes |
| G46–G49 | BLOCKED · release real depende de C2, C3, C4 e consumo externo |
| G50–G51 | SIMULATED · recuperação idempotente e próximo PATCH/docs-only no #14 |
| G52 | PARTIAL · há tempos do Greenfield e de feedback. Jornada completa e esforço humano pendentes |
| G53 | PASS · recuperação e inventário final confirmados nas duas regiões |
| G54 | PASS · [ADR-004 V2, piloto e prompt](../piloto-adr-004-v2.md) |
| G55 | PARTIAL · dossiê controlado, ambiente limpo e única versão estável preservada. Publicação acumulativa pendente |

### Ponto de atenção para C4

O acesso do PAT ao GitHub foi confirmado pelo teste de identidade, sem validar todos os escopos de operação. O writer revalida o ZIP do run certificado, e esse endpoint exige `Actions: read` para Fine-grained PAT. Se faltar essa permissão, o gate pode bloquear antes de tag e release. Avaliar leitura pelo `GITHUB_TOKEN` restrito, com o mesmo digest e as mesmas verificações, antes do C4. A publicação por despacho aceita pelo owner está preservada nesta etapa. [Requisitos oficiais do endpoint](https://docs.github.com/en/rest/actions/artifacts#download-an-artifact).
