# Containers Products · encerramento da certificação ECS

16/12/2026 · sa-east-1 · Terraform 1.17.3 · [CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/workflows/contracts.yml) · [Workflow manual](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/workflows/ecs-live.yml)

**PASS WITH LIMITATIONS** · O PR 3 foi integrado. Passaram o CI, o probe, três disputas de lock na AWS via OIDC, a instalação limpa, os dois upgrades, a limpeza repetida e a recuperação independente após cancelamento real. Nenhum recurso efêmero do piloto ficou ativo. A leitura inicial de uma chave inédita foi demonstrada localmente com S3 real. O teste de perda abrupta do runner permanece fora da evidência. Não houve mudanças de IAM, regras ou publicação de versões.

## Escopo e revisões

O laboratório exercitou um cluster vazio por vez. A [prova anterior](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/2460bbacb9a5bf70d82ffc24140e4b8ee02d9c3d/docs/certificacao-ecs.md) contém os artefatos e diagnósticos da implantação, inclusive o primeiro probe e a tentativa com console. Este relatório incorpora a correção e a regressão na main. A branch histórica permanece inalterada.

| Referência | SHA do commit | Árvore |
|---|---|---|
| Baseline autorizada | `929b617610c5e26c48e528261be146e191dfdf71` | `09f8b66b211d6daf708a0bdbae25c2e60baa1343` |
| Main antes do squash | `e4f48c17c913caecf26e4c6fa43149347fe4a4f6` | `f94d39316d846af9e54ce886405d6a98d75e80d3` |
| [Head do PR 3](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/3) | `91db0c3cbdc5196cc606b83c5dafc6c997ff5720` | `e743b3ef2c35644e708d2da7ba48d683a3986528` |
| [Main testada](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/006447af7583bbc0995f80a577dd77f9f6cdc797) | `006447af7583bbc0995f80a577dd77f9f6cdc797` | `e743b3ef2c35644e708d2da7ba48d683a3986528` |

**PASS** na revisão do PR 3. Conferidos base, head, check, escopo e igualdade das árvores do head e do squash. Só mudaram README.md, scripts/certify.py e scripts/test_lab.py. Sem alterações em IAM, proteção, workflows ou módulo nesse PR. O commit desta documentação é posterior e deve ser distinguido da candidata testada na AWS.

### CI sem credenciais AWS

| Execução | Testes | Artefato | SHA256 do ZIP conferido |
|---|---|---|---|
| [PR 3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727628480) | 32 Python e 19 Terraform | [16967350405](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727628480/artifacts/16967350405) | `bd74b65f32d3ba72bfd896ffc276a3c3724c4caccd8f4f20c5f9acf57b7871d3` |
| [Main corrigida](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49734747466) | 32 Python e 19 Terraform | [16968833812](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49734747466/artifacts/16968833812) | `b9e71fc435ab34dd43b43b83472e1329d2740f4f547bd0541c4fa87b06dc7920` |

**PASS hospedado** para fmt, init, validate e contratos. Os ZIPs foram baixados e os seis XMLs JUnit revalidados por nome, multiplicidade e resultado. Os 19 casos Terraform incluem 11 contratos locais, quatro cenários de Git local e quatro do wrapper com AWS e Time simulados. Auditoria de conteúdo de planos inválidos, negativas de JUnit e falha da segunda disputa no teste Python são **SIMULATED**. A validação em AWS está separada na sequência. Nenhum state ou plano bruto foi anexado.

## Identidade dos consumidores e planos

A [comparação das revisões](https://github.com/TomasAlric/containers-modules-ecs-lab/compare/929b617610c5e26c48e528261be146e191dfdf71...006447af7583bbc0995f80a577dd77f9f6cdc797) confirmou que, nos arquivos Terraform, a única mudança foi a tag Product do wrapper. A candidata acumulou também a documentação e o executor corrigido. A referência `const = true` selecionou os dois commits sem geração de HCL. A instalação Git confirmou origem, commit, árvore e diretório sem modificações de cada checkout.

- HCL do [consumidor](../examples/consumer/main.tf) com SHA256 `816e0806d520ea52391fda9c51861918e5b5879c1ccefe1a9329bf7eeba07e42`.
- SHA256 do lockfile `dfc5add5041f5e2883dd41a2cb52efed74e99ed67cee3213a1e08db28e9d54e3`. Providers AWS 6.75.0 e Time 0.14.2. Submódulo ECS Cluster 7.9.0 no commit `19e7a5dec5a2f5d052c7896654c9fd512e4ea0c8`, árvore `0b5246ecc9d31b9129d1e5def9c1a8a6b2e29811`.
- Mesmo diretório lógico, backend, state, versões e inputs de negócio durante o upgrade por versão. Na atualização de configuração apenas o input Spot mudou. Em cada ciclo, a instalação de baseline foi criada para o teste.
- O [executor](../scripts/certify.py) verificou as mudanças permitidas no JSON do plano salvo e a integridade do binário antes e depois do apply. Um no-op de versão não satisfaz o contrato da tag Product. Os planos de remoção são etapas de limpeza, fora das contagens de upgrade.

| Cenário | Run hospedado | Mudança medida | Seriais | Resultado |
|---|---|---|---|---|
| Greenfield | [49735345670](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735345670) | 3 criações. FARGATE com Product | 17 e 18 vazio | PASS |
| Brownfield por configuração | [49735827238](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238) | Um update na associação de capacidade. Incluiu FARGATE_SPOT | 20 → 21 e 22 vazio | PASS |
| Brownfield por versão | [49736446604](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) | Um update do cluster em tags.Product, de ausente para Containers Products | 24 → 25 e 26 vazio | PASS |
| Cleanup idempotente | [49737000136](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49737000136) | Sem objetos a destruir ou mudança de state | 26 vazio | PASS |

Nas duas transições, zero criações, substituições e exclusões inesperadas. O ARN, o lineage e três IDs foram comparados dentro de cada cenário. O nome do cluster é reutilizado entre cenários independentes. O ARN isolado não comprova continuidade. As consultas ECS confirmaram ACTIVE, propriedade, estratégia padrão, Insights desativado e zero workloads. Cada instalação e transição aprovada foi seguida por plano idempotente. A conferência independente das versões no S3 mostrou a mesma linhagem desde o serial 15, com inventário vazio nas fronteiras. O job de limpeza só remove objetos gerenciados com identidade verificada.

### Planos aprovados e aplicados

Os oito planos dos três ciclos estão identificados pelos digests comparados com os registros de apply de cada tentativa. A operação spot é o teste de configuração. A operação upgrade altera a versão.

| Run | Fase | SHA256 |
|---|---|---|
| [49735345670](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735345670) | create | `6105725fa4365e560ede18f53cdb2e0322b85293cac43c69076678b94aa1da56` |
| [49735345670](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735345670) | delete | `5604a56acdf07c534616f9ed6bc9a5d85bbfd044dd7a98180abfa6d183d7ec15` |
| [49735827238](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238) | create | `3ad727fc3936bf1ebac2209ca2ee3d26edb5ce7216dc5c1bc10d10f6c146b6f3` |
| [49735827238](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238) | spot | `fdc05a8c94219cbc0f001a737c61f8b72de2e3164b8235722ec042b5127bbdc6` |
| [49735827238](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238) | delete | `7d3622f1bc8614880aa8c6a2d4c0163c84f221b993af270e086544a3d0eb41fd` |
| [49736446604](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) | create | `3cdee1f0c768b6fbcb04339820035419f6f688880ac6d64ec1e16cd7ab03603b` |
| [49736446604](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) | upgrade | `79aa9b294c4c345ba8ead5d4f79b47c708101a0f2ba0272439d67b4623b763c5` |
| [49736446604](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) | delete | `618d284605bf00e9d48fecb3061a9d861122129c1a49e1227d52616b5ef3c7d9` |

## OIDC e backend

[Probe](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49734839425) **PASS** na main corrigida, com STS, conta e role conferidas em sa-east-1, checkout validado, state disponível e cluster inativo. A mesma verificação de identidade foi exigida em cada job ECS. Os jobs pulados fora de seu modo de execução não são evidência de autenticação. A [recusa de outra branch pelo STS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49724122575) é evidência histórica, sem repetição nesta rodada.

### Três disputas reais no Actions

| Tentativa independente | Total s | Job ECS s | Lock no S3 em UTC | Versões de lock / marcadores acumulados | Resultado |
|---|---:|---:|---|---|---|
| [49734949390](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49734949390) | 42 | 38 | 06:27:37 → 06:27:43 | 31 / 31 | PASS |
| [49735071948](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735071948) | 51 | 45 | 06:28:33 → 06:28:41 | 32 / 32 | PASS |
| [49735208115](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735208115) | 44 | 40 | 06:29:29 → 06:29:35 | 33 / 33 | PASS |

Foram três dispatches consecutivos da mesma revisão em runners Linux. Em cada job, [lock_probe](../scripts/certify.py) iniciou um plano refresh-only, confirmou o objeto de lock, enviou SIGSTOP, reconfirmou o lock, iniciou outro plano sem espera e exigiu saída 1 com `Error acquiring the state lock`. O bloco final enviou SIGCONT e exigiu término normal do primeiro plano. O runner confirmou ausência de lock, igualdade exata de VersionId e ETag e zero gerenciados. Não foi usado force-unlock.

O histórico do S3 foi verificado também por leitura independente antes da sequência e depois de cada run. Foram mantidas as mesmas 15 versões de state, mesmo VersionId e ETag atuais, sem novo state ou marcador de state. Cada disputa acrescentou uma versão de lock e um marcador de remoção. Os horários da tabela têm precisão de segundos. O grupo de concorrência do Actions evita dois workflows ativos usando o mesmo cluster. A disputa ocorreu entre dois processos no mesmo job.

**PASS** em 3 de 3, sem falha intermitente observada. A pausa prolonga um lock já detectado. Se o primeiro plano terminar antes da observação, a prova falhará sem atestar contenção. Três amostras não permitem estimar confiabilidade em outros runners.

### Primeira leitura de uma chave inédita

**PASS local com S3 real. NOT_EXECUTED via OIDC.** A role permanece limitada às chaves operacionais de state e lock. Foi usada uma chave temporária distinta no mesmo bucket, apenas com a configuração de backend e a versão do Terraform. A listagem de versões e HEAD confirmaram ausência de objeto, histórico, marcadores e lock antes e depois da prova.

O init isolado durou 0,21 s. Terraform 1.17.3 devolveu state v4 em memória com serial 0, recursos vazios e lineage não preenchido. A hipótese inicial de que haveria lineage já nessa etapa foi corrigida na verificação local. O comando list isolado saiu com 1 por state inexistente. O inventory corrigido retornou vazio em duas leituras, sem criar objeto. Com o perfil indisponível no subprocesso, o erro se propagou. Não se fabricou uma recusa IAM nem se alterou a política. O histórico e as identidades do objeto operacional permaneceram intactos durante esse ensaio. As versões posteriores vêm das instalações e limpezas autorizadas.

## Interrupção e recuperação independente

A [primeira tentativa](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49737244916) não comprovou o cancelamento. A janela segura não foi confirmada pelo observador. O workflow terminou a instalação e a limpeza normalmente no serial 29. A repetição usou observação mais frequente do histórico de lock do backend e reconfirmação de ausência de lock corrente. Nos dois casos o alvo era uma execução exclusiva da revisão corrigida, sem workload.

O GitHub registrou o [segundo Greenfield](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49737690079) como **cancelled**. O pedido normal de cancelamento foi feito depois do apply persistido, após conferir o run, state completo, propriedade, ausência de workloads e liberação do lock. Não se induziu perda abrupta do runner. A entrega do sinal é assíncrona. O log chegou a registrar a idempotência antes da parada. O job não confirmou a destruição. Nova consulta após o término confirmou três objetos, serial 31, cluster ACTIVE e nenhum lock atual. Essa interrupção não vale como certificação aprovada.

O SHA256 do apply de criação desse run foi `eb6e8fc84e8206019ddea6f724d835fe477254dabb54a07a17953bb1bfe275ce`. A operação de recuperação requer nova sessão e nova avaliação de propriedade. O [guia de recuperação](recuperacao.md) descreve os limites para cancelamento, perda do runner, falha de cleanup e lock residual.

**PASS** na [recuperação independente](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49738095513). O novo job assumiu a role por OIDC, conferiu as identidades e aplicou exclusivamente a remoção dos três objetos. O SHA256 do plano aprovado e aplicado foi `2f065efac22ebd95013ec0d6245876af222ebdbfad00787d4a2c932024a8fb4c`. O serial 32 terminou vazio, sem lock ativo. A API ECS confirmou INACTIVE. A perda abrupta do runner ficou **NOT_EXECUTED**. O cancelamento cooperativo do Actions não reproduz uma falha física do host.

## Duração observada

Segundos por execução. O total vem de criação até atualização final do run e inclui espera. Offline e ECS usam início e fim dos jobs. As demais colunas são intervalos aproximados entre mensagens do log da mesma tentativa. Cada comparação tem uma amostra por cenário e os tempos internos se sobrepõem. Não somar as colunas.

- **Init** vai da confirmação de STS ao primeiro checkout validado. Inclui instalação, validação e conferência Git.
- **Criar** vai do primeiro plano aprovado à confirmação do apply. Inclui reconferência da main, execução do provider e suas esperas.
- **Conferir** vai desse apply à validação da API, do state e do plano idempotente. O log não separa o instante exato de convergência da API.
- **Upgrade** vai da primeira validação à segunda, incluindo nova inicialização, plano e validações. **Aplicar Δ** e **Conferir Δ** são partes desse intervalo.
- **Limpar** vai da última validação do cenário à confirmação da limpeza. Em cleanup independente parte da confirmação de STS. O travessão indica fase inexistente.

| Execução | Total | Offline | ECS | Init | Criar | Conferir | Upgrade | Aplicar Δ | Conferir Δ | Limpar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Greenfield inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726253840) | 170 | 22 | 143 | 13,1 | 48,9 | 13,4 | — | — | — | 43,9 |
| [Greenfield corrigido](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735345670) | 177 | 22 | 148 | 11,8 | 50,3 | 14,1 | — | — | — | 42,4 |
| [Configuração inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49726699968) | 229 | 18 | 204 | 13,5 | 51,1 | 15,7 | 48,9 | 18,4 | 15,6 | 48,3 |
| [Configuração corrigida](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238) | 240 | 28 | 204 | 13,7 | 51,3 | 15,7 | 49,9 | 18,6 | 15,7 | 47,1 |
| [Versão inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727485108) | 201 | 19 | 175 | 11,8 | 49,6 | 13,2 | 32,9 | 6,2 | 13,2 | 43,1 |
| [Versão corrigida](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) | 216 | 27 | 181 | 11,7 | 50,2 | 14 | 34,1 | 6,4 | 13,9 | 42,3 |
| [Cleanup inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49728426027) | 42 | — | 38 | 12,5 | — | — | — | — | — | 24,2 |
| [Cleanup corrigido](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49737000136) | 34 | — | 29 | 12,5 | — | — | — | — | — | 19,8 |

As quatro execuções comparáveis somaram **642 s antes e 667 s nesta rodada**. O total cresceu 25 s. Entre as duas medições de configuração, o job ECS continuou em 204 s, enquanto o offline passou de 18 para 28 s. Não há base amostral para atribuir a diferença às correções. Os cenários anteriores partiam de revisões diferentes. Os resultados não estimam desempenho de aplicações ou de clusters com workloads.

### Total da rodada operacional

Entre 06:25:42 e 06:49:47 UTC houve **12 execuções na revisão corrigida**, 11 sucessos e o cancelamento intencional. Do início do CI ao fim da recuperação decorreram 24 min 05 s. Somadas, as execuções consumiram 20 min 44 s de duração reportada, sem equivalência com minutos faturados. A contagem não inclui o CI posterior de documentação. A rodada anterior teve 20 runs com escopo diferente.

O CI da main levou 29 s, dos quais 25 s no job contracts. O probe levou 35 s, incluindo 31 s no job ECS. As durações dos três locks estão na seção de backend.

| Ensaio adicional | Total s | Offline s | ECS s | Observação |
|---|---:|---:|---:|---|
| Janela de cancelamento não confirmada | 160 | 24 | 129 | Init 11,3 s. Criar 48,2 s. Conferir 11,9 s. Limpar 38,5 s |
| Execução cancelada | 147 | 27 | 106 | Init 11,7 s. Criar 50,1 s. Conferir 13,9 s. Limpeza separada |
| Recuperação independente | 69 | — | 64 | Init 12,4 s. De STS à limpeza confirmada, 50,3 s. Apply de exclusão, 17,6 s |

## Inventário administrativo e custos

A conta pessoal foi confirmada por STS e conferência com o bootstrap existente. A role `ContainersModulesEcsLab-1498701422` e a política inline `EcsLabOnly` foram comparadas ao [bootstrap](../scripts/bootstrap.py). A trust admite `sts.amazonaws.com` e apenas o subject da main com IDs imutáveis do owner e do repositório. Nenhuma política gerenciada adicional foi encontrada. O executor não pode administrar IAM ou excluir o objeto do state.

Permanecem bucket dedicado versionado, criptografia SSE-S3, quatro bloqueios de acesso público, identificação de propriedade e dois parâmetros mascarados no GitHub. O provedor OIDC compartilhado, a role de serviço do ECS e a role do watcher preexistentes foram preservados. Acesso ao bucket pela role operacional segue limitado à listagem e às chaves específicas, com exclusão apenas do lock.

Os bytes informados são a soma dos tamanhos das versões de objetos listadas, sem overhead ou projeção de faturamento. Podem persistir cobranças de [armazenamento e requisições S3](https://aws.amazon.com/s3/pricing/). [Preços de ECS](https://aws.amazon.com/ecs/pricing/) dependem dos recursos utilizados. Não houve execução de tasks ou instâncias. Valor faturado **NOT_EXECUTED**. Nenhum acesso adicional a Billing ou Cost Explorer foi solicitado.

### Inventário S3 e ECS após o último cleanup

| Indicador | Antes | Após |
|---|---:|---:|
| Versões de state | 15 | 32 |
| Versões históricas de lock | 30 | 64 |
| Marcadores de remoção de lock | 30 | 64 |
| Volume das versões em bytes | 118.894 | 261.921 |
| Locks ativos | 0 | 0 |
| Recursos gerenciados no state atual | 0 | 0 |

A conferência do histórico confirmou os mesmos pares VersionId e ETag das 15 versões originais do state. São 245.123 bytes das versões do state e 16.798 bytes dos locks históricos. Nenhum objeto da prova de chave inédita permaneceu. O cluster está INACTIVE, sem serviços, instâncias ou tasks. Não houve criação de rede, EC2, serviços ou outros ambientes.

## Decisão de adoção

1. **ADOPT** para o check de contratos, mocks, testes negativos e verificação de JUnit. Usar o lock nativo neste laboratório com a versão e os controles testados.
2. **EVALUATE** para referência constante em consumidores compatíveis, lock e recuperação em backends compartilhados. Validar as versões dos clientes, as rotas de recuperação e a supervisão em piloto brownfield antes de adoção corporativa. O laboratório não avaliou disponibilidade de aplicações, escala ou compatibilidade geral de EKS e ECS.
3. **KEEP LEGACY** para o executor CLI, análise e aplicação do binário aprovado, governança, migrações explícitas e política de certificação. Não usar um apply nativo que possa replanejar como substituto dessa garantia.
4. A próxima rodada deve avaliar a [proposta de governança](governanca.md) e a certificação da árvore combinada de Release Please, com invalidação por mudança da base e atualização do comentário. Sem habilitação de release, tag ou serviço de IA nesta fase.

Consultar também a [arquitetura e decisões da V2](adocao.md), a [matriz de compatibilidade](terraform-1.17.md) e o [guia de recuperação](recuperacao.md).
