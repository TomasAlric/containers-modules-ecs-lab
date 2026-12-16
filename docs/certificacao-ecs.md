# Containers Products · homologação ECS com Terraform 1.17.3

16 de dezembro de 2026 · Região sa-east-1 · [CI de contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/workflows/contracts.yml) · [Execuções manuais](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/workflows/ecs-live.yml)

**PASS** nos três ciclos principais de infraestrutura. O upgrade por versão mudou somente a tag Product com o mesmo consumidor, providers, backend e state. A alteração de configuração associou Spot sem mudar a estratégia padrão. **PARTIAL** na homologação integral do executor. A primeira leitura de uma chave inédita e o teste de contenção no Actions precisam das correções do PR 3 e de uma nova execução aprovada. A prova real de contenção ocorreu no S3 usando processos locais.

**Recomendação** · Adotar contratos, mocks, testes negativos e validação estrita do JUnit. Pilotar a referência constante para contratos compatíveis e o lock nativo com a recuperação supervisionada. Preservar o executor CLI, análise do plano binário, política, gates e publicação existentes. Próximos passos no [roteiro de adoção e arquitetura](adocao.md) e na [matriz Terraform](../fixtures/modern/GUIDE.md).

## Impacto para quem consome o módulo

O [comentário real no PR 2](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/2#issuecomment-7760542064) usa o resultado da tentativa concluída após o merge. Publicação pontual pelo GitHub CLI autorizado, com leitura de retorno para conferir conteúdo e unicidade. Nenhum writer foi adicionado ao workflow de PR. No CI anterior à integração, [impact.py](../scripts/impact.py) usou o diff literal reconhecido, os planos simulados e o JUnit. Para outros diffs, informa que é necessária análise. A publicação recorrente pelo mecanismo de comentário único do framework fica para a próxima rodada.

| Cenário | Impacto observado no plano | Evidência da API e do state |
|---|---|---|
| [Greenfield da primeira revisão](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726253840) · PASS | Criou um cluster, sua associação e uma espera do Time | ACTIVE, FARGATE, peso 1 e base 0, Insights desativado. Serial 3. Após limpeza, serial 4 vazio |
| [Brownfield por input](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726699968) · PASS | Instalação da baseline e um update em `capacity_providers`. Mesmo SHA, `include_spot` de false para true | FARGATE e FARGATE_SPOT associados. Estratégia FARGATE preservada. Seriais 6 → 7. Após limpeza, 8 vazio |
| [Brownfield por versão](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727485108) · PASS | Instalação da baseline e um update no cluster em `tags.Product`, refletido nas tags derivadas. Mudou apenas o SHA no consumidor | Product ausente → Containers Products. FARGATE sem Spot. Seriais 10 → 11. Após limpeza, 12 vazio |

Ambos os upgrades tiveram zero criações, substituições ou exclusões durante a transição. Em cada um, os três endereços e IDs, o ARN e o lineage foram comparados antes e depois. A API confirmou ausência de serviços, tasks pendentes e em execução e instâncias registradas. O plano independente posterior saiu com 0. O executor [certify.py](../scripts/certify.py) verificou a propriedade antes de destruir e confirmou inventário vazio e cluster INACTIVE. O mesmo nome pode resultar no mesmo ARN após uma recriação. A prova de continuidade inclui a decisão do plano, o state e a leitura AWS.

O consumidor exercitado não exigiu alteração de configuração. O wrapper passou a definir a tag Product após as tags do consumidor no merge de mapas. Um valor existente dessa chave será sobrescrito. A interface de inputs e outputs ficou inalterada. Sem validação de workloads, agendamento, disponibilidade de aplicações ou compatibilidade universal. **NOT_EXECUTED** para previsão de versão, publicação automática, release acumulativa e tags oficiais.

## Procedência e autorização

**PASS** para a implantação inicial. O destino público teve owner, ID 1498701422, default branch e commit inicial conferidos. Partimos do pacote revisado de 22 arquivos e preservamos as correções locais. A implantação incorporou guardas adicionais na análise de planos, escopo IAM, validação do checkout, limpeza, JUnit e resumo de impacto. O fluxo de CI não recebe credenciais AWS. As provas adicionais e este relatório estão em branch independente.

| Referência | Commit | Tree |
|---|---|---|
| main original | `c0238b6b716bb660397c13492e77660340d927ad` | `7e688e64e7f0f3849167ebdf49a6aa5169f59313` |
| [PR 1](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/1) · lab/ecs-terraform-117 | `afe61d32c8a7e88c0375a9fbc54ca143a6daf87e` | `09f8b66b211d6daf708a0bdbae25c2e60baa1343` |
| main · baseline | `929b617610c5e26c48e528261be146e191dfdf71` | `09f8b66b211d6daf708a0bdbae25c2e60baa1343` |
| lab/oidc-denial | `a98b42ddcc1ca24c0f42fc121b295d4696aa4ca0` | `dc8f7c146aa871f8f853c29e5869213be178148c` |
| lab/terraform-117-evidence · fixtures | `f0b8304e094faf81922d6228eddd05633af2f696` | `2292b37f73bfd07b6f5b0bf1cf3f93f4f02e5cbd` |
| [PR 2](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/2) · lab/product-tag | `aa3d30c386d9b05f357c00f86275539f570ac8ce` | `f94d39316d846af9e54ce886405d6a98d75e80d3` |
| main · segunda revisão | `e4f48c17c913caecf26e4c6fa43149347fe4a4f6` | `f94d39316d846af9e54ce886405d6a98d75e80d3` |
| [PR 3](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/3) · fix/s3-first-use-and-lock | `91db0c3cbdc5196cc606b83c5dafc6c997ff5720` | `e743b3ef2c35644e708d2da7ba48d683a3986528` |

Os PRs 1 e 2 foram integrados por squash com os checks verdes, correspondência dos heads, diff revisado e árvore resultante conferida. A segunda integração alterou somente uma linha de `main.tf`. O PR 3 está aberto para revisão, sem autorização de merge nesta rodada. O GitHub informou main sem proteção direta e nenhum ruleset. Essas configurações não foram alteradas. Não houve publicação de versões nem criação de tags no repositório. As tags de teste existem apenas em Git local temporário.

Foram consultadas as branches de [testes modernos do módulo](https://github.com/TomasAlric/abc-modules-ecs-cluster/tree/f6ddc288ab53a1162a9e694e0e009bdfc3781695) e [do framework](https://github.com/TomasAlric/terraform-module-release-please-poc/tree/c37620bd5ebe5491faa8dc05a27808fb13e5d472), além das de [evolução do módulo](https://github.com/TomasAlric/abc-modules-ecs-cluster/tree/5aba7431fd1f3a89a6a51bf966a1a0d116844804) e [do framework](https://github.com/TomasAlric/terraform-module-release-please-poc/tree/8a804bd3ac83b182ffa04fc38e35b5cb58dfbc39). Sem escritas nesses repositórios. As respectivas mains permaneceram em `7e2c444168a12fe3a18e28c1f24d67f2723828af` e `ff9f5a8092302751a35a130dddd0365eea36bcd0`, com últimas releases v6.3.1 e v7.2.1.

## Por que usar o consumidor constante

Um único [HCL](../examples/consumer/main.tf) e um lockfile atendem às duas revisões. Foram necessárias zero reescritas de HCL. O Terraform [resolve a variável constante no init](https://developer.hashicorp.com/terraform/language/modules/configuration). O executor verifica a origem Git fixa, a referência autorizada, commit, árvore e conteúdo instalado. A baseline e a candidata do laboratório são commits da main, sem equivalência com releases publicadas.

- Terraform 1.17.3, AWS 6.75.0, Time 0.14.2, submódulo ECS Cluster 7.9.0 fixo no commit `19e7a5dec5a2f5d052c7896654c9fd512e4ea0c8`, árvore `0b5246ecc9d31b9129d1e5def9c1a8a6b2e29811`.
- SHA256 do HCL `816e0806d520ea52391fda9c51861918e5b5879c1ccefe1a9329bf7eeba07e42`. SHA256 do lockfile `dfc5add5041f5e2883dd41a2cb52efed74e99ed67cee3213a1e08db28e9d54e3`.
- **PASS** em init comum com lock somente leitura e init -upgrade em cópias isoladas do consumidor remoto, da baseline à candidata. Em ambos os modos, validate, commits e árvores corretos e hashes inalterados. Uma cópia reutilizada com metadados do backend pediu autenticação mesmo com -backend=false. A comparação foi refeita em diretório limpo. O teste real usa somente o modo convencional.
- **PASS** em init e validate locais do wrapper isolado de ambas as revisões com Terraform 1.6.6, sem o consumidor ou os testes modernos e sem credenciais. Apply com essa versão ficou NOT_EXECUTED. Preserve o executor legado nas migrações com alteração de interface.

## Identidade e autorização AWS

**PASS** na conferência administrativa. O perfil pessoal foi selecionado por identidade STS e conferência independente com o ambiente pessoal existente. A região foi fixada em sa-east-1. Antes do bootstrap, o cluster, o bucket dedicado e a role da pipeline estavam ausentes. O provedor OIDC e a service-linked role do ECS já existiam e foram reutilizados. O bootstrap por AWS CLI criou o bucket com SSE-S3, bloqueio público integral, versionamento e identificação, a role `ContainersModulesEcsLab-1498701422` e a política inline `EcsLabOnly`. A repetição conferiu a configuração sem substituir os dois parâmetros mascarados de conta e bucket. Nenhuma chave permanente foi transferida.

- **PASS** no [subject observado na main](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723826436). A trust exata usa audience `sts.amazonaws.com` e subject `repo:TomasAlric@82914085/containers-modules-ecs-lab@1498701422:ref:refs/heads/main`.
- **FAIL** no [primeiro teste negativo](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723953715). A passagem de stdin à AWS CLI foi inconclusiva. **PASS** no [reteste direto contra STS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49724122575) com HTTP 403 e AccessDenied em lab/oidc-denial. Somente a branch auxiliar contém a correção desse modo. O job que pediu o token não executou checkout.
- A política [proposta e lida de volta](../scripts/bootstrap.py) limita a região e o ARN. Autoriza CreateCluster com tags de propriedade, DescribeClusters, ListTagsForResource, TagResource na criação ou com propriedade e solicitação da tag Product prevista, PutClusterCapacityProviders e DeleteCluster com as duas tags de propriedade. O executor restringe ainda os atributos e a estratégia. Não há IAM, RunTask, criação de serviços ou UntagResource na role.
- O S3 permite ListBucket no bucket exclusivo, GetObject e PutObject nas duas chaves exatas e DeleteObject somente no lock. O histórico do state fica preservado. Ver [controle de acesso ECS](https://docs.aws.amazon.com/service-authorization/latest/reference/list_ecs.html), [OIDC no Actions](https://docs.github.com/en/actions/reference/security/oidc) e [backend S3](https://developer.hashicorp.com/terraform/language/backend/s3).

## Testes sem provisionamento

**PASS** para fmt, validate, testes automatizados e inventário JUnit. Cada CI principal verifica 20 testes Python do executor, cinco do leitor JUnit, três do impacto e 19 casos Terraform em seis XMLs. Os casos Terraform se dividem em 11 locais, quatro cenários Git e quatro do wrapper com AWS e Time simulados. O executor confere o nome da suíte, classe, nomes dos testes, multiplicidade, contadores e ausência de falhas ou skips. Os arquivos baixados do Actions foram conferidos pelo SHA256 do ZIP e revalidados. A retenção configurada é de 14 dias.

| Experimento | Resultado | Alcance |
|---|---|---|
| Nome inválido, configuração de capacidade incompatível e peso inválido | SIMULATED | `expect_failures` e contratos dos planos simulados. Peso parametrizado na fixture sintética, fixo em 1 no wrapper |
| XML vazio, ausente, contagem divergente, duplicata, skip, erro e falha | PASS | Rejeitados pelo leitor de JUnit em testes Python |
| Plano incompleto, endereço estranho, drift, replacement, deleção, no-op funcional e HCL não reconhecido | SIMULATED | Rejeição ou indicação de impacto desconhecido. Nenhum plano destrutivo inválido foi aplicado |
| Main avançou ou arquivo de plano foi trocado | SIMULATED | O apply não foi chamado |
| Mudança de SHA sem mudança funcional | PASS | Init e validate remotos no head do PR 1 e no squash confirmaram a mesma árvore, HCL e lock. Plano sem mudança e state idêntico foram testados separadamente com terraform_data |
| SHA inexistente | PASS | Init remoto recusou o SHA nulo e voltou à baseline em diretório isolado. A fixture Git local também comprovou state inalterado e recuperação |
| Falha de init da candidata, identidade divergente, workload ou lineage alterado | SIMULATED | Testes Python verificam restauração da baseline ou bloqueio da limpeza insegura |
| [Funcionalidades adicionais](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49724598032) | PASS | GitHub e execução local. No Linux, teardown sobreposto por 0 ms no limite 1 e 500,12 ms no limite 2, uma amostra sintética |
| Terraform Policy | PARTIAL | Três testes isolados passaram. Engine com plan BLOCKED por entitlement. O erro de setup em JSON foi detectado apesar da saída 0 do Terraform |

A [matriz de adoção](../fixtures/modern/GUIDE.md) registra mínimos da CLI, decisões e limitações. Para reproduzir, use `bash scripts/contracts.sh` e, na branch de evidências, `python3 fixtures/modern/run.py`. A segunda suíte não integra o gate de publicação.

### Artefatos de contratos

| Run | Etapa | Artefato | SHA256 conferido |
|---|---|---|---|
| [49723653845](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723653845) | Push inicial | [16965052983](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723653845/artifacts/16965052983) | `64295b11c77ad1692228a3aa31ebf5dd8ad67c44e7dae1b79b9245fd15b3e986` |
| [49723666859](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723666859) | PR 1 | [16965396000](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723666859/artifacts/16965396000) | `e87b68d3f07cd9375284aefc01cda4ebb4e4df2927217e05c3c05b2b1e364910` |
| [49723810637](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723810637) | Baseline | [16964353944](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49723810637/artifacts/16964353944) | `2752a29001f227e3855467b299aa7ff74554f47e0d59b9f8491e4883cbee198f` |
| [49726845121](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726845121) | PR 2 | [16966801595](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726845121/artifacts/16966801595) | `02ad664e4f345a010dcbf8df82f5409d51e7e6b27af378484c851fe084ff16e9` |
| [49727341405](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727341405) | Segunda revisão | [16966533209](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727341405/artifacts/16966533209) | `372d4d9d0d88c3e94410790ee5b705835057ccf5cf02ef8ab120058d5052d45c` |
| [49727628480](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727628480) | PR 3 | [16967350405](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727628480/artifacts/16967350405) | `bd74b65f32d3ba72bfd896ffc276a3c3724c4caccd8f4f20c5f9acf57b7871d3` |

O PR 3 passou também na suíte ampliada de 32 testes Python, incluindo primeira leitura de state, comando com erro, formato inesperado e retomada do primeiro processo após uma falha na disputa. O teste real corrigido foi repetido contra S3 com a AWS CLI local. O GitHub Actions do PR só testa sem AWS. A execução da correção em CI com OIDC permanece BLOCKED até aprovação de novo merge e execução na main.

## Bootstrap do state, concorrência e recuperação

| Caso | Resultado | Evidência |
|---|---|---|
| Primeiro [probe](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49725431850) | FAIL | OIDC, STS e validação do checkout passaram. Uma chave inédita devolveu um state v4 vazio em memória no pull, mas list falhou por ausência do objeto. Reproduzido localmente. Nenhum cluster criado |
| [Probe após inicialização](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49725676678) | PASS | Backend e nome disponíveis. A chave já existia e tinha inventário vazio |
| [Probe concorrente](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49725798075) e [lock](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49725798559) | PASS para serialização | Ambos recebidos às 05:21:46 UTC. Os jobs ECS ocuparam 05:21:50–05:22:24 e 05:22:27–05:23:56. O segundo ficou pending enquanto o primeiro executava |
| Contenção no runner | FAIL | O console não produziu o lock esperado. O teste encerrou sem aprovar. A versão do objeto e o inventário de locks permaneceram inalterados |
| Contenção no mesmo S3 a partir do computador pessoal | PASS | Com dois processos de plan somente leitura, o lock foi observado, o concorrente terminou com saída 1 e `Error acquiring the state lock`. O primeiro retomou e saiu normalmente. Sem force-unlock, state intacto |

Para inicializar a chave reservada, confirmei a ausência de qualquer versão e do cluster. O próprio Terraform persistiu o state inicial ao aplicar um plano administrativo vazio, usando somente a configuração do backend e a restrição de versão do consumidor. Sem providers, módulos ou recursos. A saída do plano foi 0, sem mudanças, com SHA256 `049c31f670f7250e5499ce4f8dd1bde30b61fe24e85daead293e123918c70163`. O primeiro serial persistido foi 1. Essa operação não contou como instalação do wrapper. Todas as instalações posteriores utilizaram o consumidor Git original.

## Planos binários e preservação

Cada linha abaixo foi conferida contra a confirmação posterior ao apply no log da mesma tentativa. Para todas as fases, o executor gerou o JSON a partir do binário salvo e exigiu o mesmo SHA256 imediatamente antes e depois de aplicá-lo. O binário foi removido do diretório temporário. O inventário de permissões de plano em [certify.py](../scripts/certify.py) é específico para este piloto.

| Run | Fase | SHA256 do binário |
|---|---|---|
| [49726253840](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726253840) | create | `fc5852d919966267324e158df918b41ea6e1afee23329a7ae84d63a793b04653` |
| [49726253840](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726253840) | delete | `498c7c4f991c0c9f65ed8080a024d28301f7b7cf5d69bcbfa664ad84c6032876` |
| [49726699968](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726699968) | create | `ca55fd36ca640a6b02b2f9cf8ea2e3090c0df24fe377a02d20b8a5f0ee33ef01` |
| [49726699968](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726699968) | spot | `2d5143dbfa8df2e6cdd35772af13bc84570bfa1a3a1686f98316875dcbcd758a` |
| [49726699968](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726699968) | delete | `5505e4a0dfc17df76822623288fb0371c6cf3dc30d1fbb9661e594bdfc0c09c1` |
| [49727485108](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727485108) | create | `f8928ba76a291ffbbb023e1464dbd81bcd33739889153d49ab48ea0f01e0451d` |
| [49727485108](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727485108) | upgrade | `e60c59e0233b0286fe33e2ea9103ce5cba23674fe5c23de062c82eaf205a4335` |
| [49727485108](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727485108) | delete | `b3d4f1e0175971d4bca015894f4324ac77ef4c4237851ea1febd78cd2931239e` |
| [49727974087](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727974087) | create | `41e6c06ebad1048766f53234075a9c7da5ea0ffb436eeeb580f96a1e2b7bcb86` |
| [49727974087](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727974087) | delete | `733aad50036ff81d44698f0e1a019ccd7eb9b6d9e78c5b4ce492acbfa238824e` |

A comparação independente das versões no S3 confirmou a continuidade do lineage entre os cenários, com state vazio nas fronteiras. Os IDs coincidiram dentro de cada transição funcional. A espera do Time pertence ao Terraform. Não é uma segunda infraestrutura de computação. Nenhum relatório contém planos brutos ou state.

## Recuperação e inventário final

- **PASS** no [probe da segunda revisão](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727358528). A [interrupção controlada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727974087) teve conclusão **FAIL** intencional após criação, verificação da tag, leitura da API e idempotência no serial 14. **PASS** na recuperação pelo bloco final, que reinicializou o consumidor, verificou a propriedade, aplicou o plano de exclusão e confirmou state vazio no serial 15. Morte abrupta do runner ficou NOT_EXECUTED.
- **PASS** na [repetição de cleanup](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49728426027). Nenhum novo plano de destruição foi necessário. A API retornou INACTIVE e as contagens de serviços, tasks pendentes, tasks em execução e instâncias estavam zeradas. A releitura final confirmou serial 15 sem gerenciados, zero locks ativos e nenhuma outra chave no bucket. Nenhum cluster do piloto permaneceu ativo.
- A role da pipeline, a política inline, os dois parâmetros mascarados, o bucket privado e o histórico permanecem. O provedor OIDC e a service-linked role preexistentes foram preservados. O bucket continha 15 versões do state, 30 versões históricas do lock e 30 marcadores de remoção. As versões de objetos somaram 118.894 bytes, sem estimar overhead. Nenhuma versão foi removida manualmente.
- **PARTIAL** em custo. Foram medidos bytes e tempos. Faturamento efetivo não foi consultado. Há possíveis cobranças por [armazenamento e requisições S3](https://aws.amazon.com/s3/pricing/). Nenhuma task ou instância foi executada. Ver [preços de ECS](https://aws.amazon.com/ecs/pricing/). Não há estimativa de economia nem projeção de custo de um cluster com workloads.
- Os 20 runs foram conferidos. Os logs retornados pelo GitHub CLI não continham o número real da conta nem o nome real do bucket. Esse teste de igualdade não é uma auditoria exaustiva de conteúdo. O arquivo disponibilizado pelo CI de contratos contém somente os seis XMLs validados por execução.

### Duração observada

Intervalo entre criação e última atualização do run finalizado, incluindo fila e setup. Uma amostra por operação. O tempo do job ECS está entre parênteses. Não usar como benchmark de desempenho.

| Execução | Duração em segundos |
|---|---|
| Greenfield | 170 (143) |
| Brownfield configuração | 229 (204) |
| Brownfield versão | 201 (175) |
| Falha controlada | 190 (158) |
| Cleanup repetido | 42 (38) |

## Decisão de encerramento

O ciclo de vida real do cluster vazio foi demonstrado. A consolidação do executor em uma conta nova e a prova da contenção em runner hospedado permanecem **PARTIAL**. A decisão pendente é revisar e autorizar a integração do PR 3. Após aprovação, repetir probe e lock da main e revalidar o fluxo supervisionado. Não apagar o histórico do bucket para reproduzir a primeira leitura. O teste com nova chave requer isolamento e autorização próprios. A autorização desta rodada cobriu apenas dois merges.

Antes de habilitar publicação, revisar proteção da main, testes de compatibilidade do consumidor e identidade da árvore combinada. A decisão posterior de Release Please deve seguir o [roteiro V2](adocao.md), mantendo os gates e o plano binário.
