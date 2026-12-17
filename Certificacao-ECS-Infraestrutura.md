# Containers Products · certificação AWS pré-merge e análise de impacto

**16 de dezembro de 2026 · UTC · PASS na certificação individual de RUN e BUILD. PARTIAL na generalização operacional.** O piloto provou instalação e upgrade do consumidor de um cluster ECS vazio. Não houve teste de aplicação, tráfego, disponibilidade ou homologação de um ambiente compartilhado.

Veja o [relatório da rodada seguinte](Homologacao-Integrada-ECS.md) para a configuração atual do secret e os novos checkpoints.

## Para decidir em cinco minutos

| Pergunta | RUN · [PR #7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7) | BUILD · [PR #8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) |
|---|---|---|
| Contrato | Chaves de tag vazias ou só com espaços são rejeitadas | Input opcional e output `fargate_weight`, padrão 1 |
| Consumidor testado | Nenhuma edição. Procurar mapas com chaves em branco nos outros consumidores | Nenhuma edição. O valor foi omitido em toda a execução AWS |
| Efeito real da troca de versão | No-op, sem apply | Apenas output 1, com apply do plano inspecionado |
| Criar / atualizar / substituir / excluir no upgrade | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| Resultado | [AWS PASS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49801104428) · [comentário](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) | [AWS PASS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49802230200) · [comentário](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) |
| Previsão individual | PATCH v1.0.1, sujeita à revisão de compatibilidade | MINOR v1.1.0 |
| Decisão sugerida | Confirmar a classificação antes da seleção | Elegível para seleção com o valor padrão |

A única [release publicada](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.0.0) é **v1.0.0**. Main acumulada **NONE**. Lote hipotético RUN + BUILD **v1.1.0** conforme os títulos atuais. Não há Release PR. O comitê decide o lote. Manter [#9](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/9) como controle documental e [#12](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/12) como fotografia da rodada anterior. O [PR #13](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/13) contém a evolução técnica para revisão separada. Nenhum desses PRs foi integrado.

## Arquitetura e fronteiras

```mermaid
flowchart TD
  PR["PR · head, base e metadados"] --> CI["contracts · sem AWS · JUnit estrito"]
  PR --> O["Comparação HCL e consumidor antigo · offline"]
  O --> A["Análise de plano JSON e política por operação"]
  A --> H["Diagnóstico consultivo · sem poder de execução"]
  CI --> M["Main protegida · validar proposta, título, árvore e tentativa"]
  T["Owner autoriza head exato e ticket atual"] --> M
  M --> V{"Conteúdo previamente revisado?"}
  V -->|Não| R["Revisão obrigatória"]
  V -->|Sim| D["Dispatch na main · OIDC"]
  D --> G["Greenfield candidata → validação → limpeza"]
  G --> B["Brownfield estável → troca de SHA → plano → validação → limpeza"]
  CI --> C["Reconciliação pela main · comentário único"]
  B --> C
  K["Kit central · Release Please 17.6.0"] --> C
  C --> L["Seleção humana e futura certificação acumulada"]
```

**Operacional nesta base.** [Autorização](scripts/pr/review.py) e [perfis](.release/profiles.json) vinculam o blob revisado, o PR, merge de teste, head, base, stable, árvore de política, metadados, tentativa e artefato. O [workflow](.github/workflows/candidate.yml) é da main, com sessão temporária e despacho do owner. O [executor CLI](scripts/certify.py) manteve suas expectativas específicas e bloqueios de propriedade. O [CI](.github/workflows/contracts.yml) continua sem AWS. O único check obrigatório é `contracts`, integração 15368. A proteção exige PR atualizado, squash e resolução de conversas. Sem bypass.

**Experimental no #13.** O [consumidor](scripts/client.py) deixou de ignorar código sem perfil e passou a verificar a interface usada. O [comparador](scripts/experiments/assessment.py) separa declarações HCL, efeitos observados e política. O [adaptador ECS](scripts/experiments/ecs_upgrade.py) trata endereços e operações da fixture com controles específicos. O [leitor da revisão histórica](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/scripts/pr/observations.py) relaciona evidências de um job verificado e o [renderer](scripts/pr/preview.cjs) prepara a síntese. O ensaio não concede acesso à AWS e não produz certificado de publicação.

## Identidade e evidência

| Referência | Commit | Árvore |
|---|---|---|
| Estável | [`5d9fa99b081abb6dfd7cf392a699dd4da55b9835`](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/5d9fa99b081abb6dfd7cf392a699dd4da55b9835) | `41392933a240fb7c72053cf976d514626ba4124d` |
| Base e política | [`6b6a35936a6f219280b82f1c191eabde0761d523`](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/6b6a35936a6f219280b82f1c191eabde0761d523) | `8f4a733b0f7d5c3c7195fb38cab69d0c4bb28c9b` |
| RUN | [`71d73daa3637a745ad475c140b7364b434f11df1`](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/71d73daa3637a745ad475c140b7364b434f11df1) | `788fdced337a7864e4b18bb4c8de68c45b8eae4d` |
| BUILD | [`35b0fb32fb29c93a8647e939ad3f40259d630e4a`](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/35b0fb32fb29c93a8647e939ad3f40259d630e4a) | `a1558c1ca00407148d716635b8b9f9f05f92ef5e` |

Os merges de teste `290849c426275bb2991e208f37c156d019aa701a` e `bb6eadec3ec9fafaf1ff774cac23054aa72675c9` tinham a base e o head correspondentes como pais e árvore idêntica à de cada head. Cada diff mudou só `main.tf`. Os [contratos #7](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978574) e [#8](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154) passaram. Reabri os ZIPs da primeira tentativa, conferi o SHA256 e os 19 casos dos seis XMLs. [Identidades, tickets e digests dos artefatos](docs/experimentos/comentarios-ecs.md).

## Execução real na AWS

Duas execuções sequenciais em sa-east-1, ambas na tentativa 1. A primeira terminou às 12:58:22. O segundo despacho ocorreu às 12:59:05 após verificação independente de limpeza. Cada ciclo criou dois objetos gerenciados pelo provider AWS e uma espera local do provider Time. O opt-in de Spot permaneceu desligado. A API confirmou cluster ACTIVE vazio, somente FARGATE, base 0, peso 1, tags de propriedade, Product e Insights desativado.

| Fase e serial observado | #7 | #8 |
|---|---|---|
| Greenfield · instalação isolada da candidata | 3 criações, 37, idempotente | 3 criações, 43, idempotente |
| Limpeza Greenfield | 3 exclusões autorizadas, 38 vazio | 3 exclusões autorizadas, 44 vazio |
| Brownfield · instalação isolada da estável | 3 criações, 40, idempotente | 3 criações, 46, idempotente |
| Troca de SHA no mesmo consumidor | 40 → 40, IDs e lineage iguais | 46 → 47, IDs e lineage iguais |
| Efeito do plano | No-op, apply dispensado | Novo output do consumidor, sem mudança AWS |
| Verificação após upgrade | API e plano vazio | API, leitura do output 1 e plano vazio |
| Limpeza Brownfield | 3 exclusões autorizadas, 41 vazio | 3 exclusões autorizadas, 48 vazio |

O [consumidor](examples/consumer/main.tf) já continha o output observador com `try`. Durante cada upgrade só mudou a referência Git constante. A origem, o commit, o conteúdo e a árvore dos checkouts foram conferidos, incluindo o upstream 7.9.0. HCL, inputs de negócio, diretório, state, backend, Terraform 1.17.3, AWS 6.75.0, Time 0.14.2 e lockfile permaneceram iguais. A continuidade foi comprovada por lineage, ARN, inventário e três IDs. Não se infere continuidade entre clusters destruídos e recriados.

[Dez planos salvos e nove applies com digests conferidos](docs/experimentos/planos-ecs.csv). O digest do upgrade RUN foi `d54f13774f0ea2a9cd29be900c0a3de87d0202c182849df781c27abff76f8724`. O do BUILD foi `39dae11b2c470d713492884d34c68a71070ad5a80f39b7343efe616006885a67`, idêntico antes e depois do apply. Somente as limpezas destruíram objetos. Não foi necessário despacho de recuperação. Em interrupção, suspender novas execuções, reconciliar identidade, propriedade, inventário e workloads e seguir o [procedimento existente](docs/recuperacao.md).

## Contratos, compatibilidade e SemVer

Os [casos adicionais](scripts/experiments/boundaries.py) usam Terraform Test com AWS e Time simulados, mock de recurso e de `aws_partition` durante o plano. JUnit foi validado por identidade e contagem. A leitura do esquema real confirmou tags como mapa de strings e peso como número. Conferimos a estratégia na alteração planejada de `aws_ecs_cluster_capacity_providers`, além do output. [Matriz no Actions](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881/job/153443046113).

| Tags | Estável, mock | #7 e conjunta, mock |
|---|---|---|
| Omitidas, mapa vazio, válidas, valor vazio com chave válida | 4 aceitas | 4 aceitas |
| Chave vazia, só espaços, múltiplas com uma inválida | 3 aceitas | 3 rejeitadas por validação da variável |

O [teste estático do recurso com o provider real](scripts/experiments/unseen.py) aceitou 7/7 em `validate`. Isso não demonstra aceitação durante apply. A [API Tag do ECS](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Tag.html) exige chave com no mínimo um caractere, admite separadores no padrão e permite valor vazio. O provider [usa TagsSchema](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/internal/service/ecs/cluster.go) e o [esquema de tags](https://github.com/hashicorp/terraform-provider-aws/blob/v6.75.0/internal/tags/tags.go) não estabelece essa mesma regra de trim. Nenhum mapa inválido foi enviado à AWS.

**Parecer #7.** A chave de comprimento zero antecipa uma restrição documentada. Rejeitar chaves só com espaços é restrição sintática adicional. Não há prova de que um consumidor funcional usasse essas chaves. Manter a previsão atual de fix/PATCH para análise. Antes de integrá-la, confirmar o contrato suportado e o uso de chaves em branco. Se era uso válido e suportado, tratar como incompatibilidade conforme [SemVer](https://semver.org/spec/v2.0.0.html), reavaliar a declaração de quebra e recalcular pelo kit. Título preservado.

| Peso no #8 e na combinação | Resultado observado |
|---|---|
| Omitido, 1, 2, 1000 | Estratégia e output receberam 1, 1, 2, 1000 respectivamente |
| 0, −1, 1001, 1,5 | Rejeitados por `var.fargate_weight` antes de planejar a associação |
| 2 com Spot | FARGATE e FARGATE_SPOT associados, estratégia padrão apenas FARGATE, peso 2 |

**Parecer #8.** MINOR é coerente para a interface aditiva. A [API de estratégia](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_CapacityProviderStrategyItem.html) admite peso zero, porém esse provider não recebe tarefas quando o peso é zero. O wrapper adota 1 a 1000 para a estratégia única. Somente 1 foi usado na AWS. Um teste real com outro peso exige decisão futura. Em negativos, eventos verbose ainda mostraram cluster e espera independentes. O teste confere `expect_failures` e ausência de ações na associação, sem aproveitar planos parciais.

## Experimentos G14–G30

[Implementação](scripts/experiments/matrix.py) · [controles](scripts/experiments/test_assessment.py) · [execução](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881). PASS abaixo indica observação no ambiente descrito. O consumidor local fixo usa `terraform_data`, um state isolado e planos CLI reais. Os planos das mutações jamais são aplicados. Somente a baseline local é instalada e limpa. A política não recebe o ID do experimento nem o resultado esperado. A coluna de resultado inclui a camada de detecção.

| ID | Mudança e expectativa | Observação | Resultado | Alcance e limite |
|---|---|---|---|---|
| G14 | Input opcional sem efeito | AST detectou adição opcional, consumidor planejou no-op | PASS | Repetir com outros consumidores |
| G15 | Input obrigatório deve quebrar chamada | Terraform recusou argumento ausente | PASS | Contrato de chamada |
| G16 | Retirar argumento usado | Terraform recusou argumento sem suporte | PASS | Somente usos exercitados |
| G17 | Trocar default deve alterar plano | AST e update em `input.label` | PASS | Depende de omitir o input |
| G18 | Validação restringe valor antes aceito | AST e erro na variável no consumidor antigo | PASS | Sem prova de uso externo |
| G19 | Expor output sem operação no recurso | JSON mostrou criação só do output, confirmado também no #8 | PASS | Exige consumidor que observe a saída |
| G20 | Retirar saída usada | Acesso ao atributo recusado | PASS | Referência direta, sem fallback |
| G21 | Aplicar maiúsculas ao label | Update em `input.label`, sem mudança da interface | PASS | Update local, não operação ECS |
| G22 | Trocar gatilho de substituição | Uma substituição classificada e bloqueada | PASS | Sem aplicação |
| G23 | Remover recurso crítico | Uma exclusão bloqueada | PASS | Sem aplicação |
| G24 | Comentário interno no HCL | Plano sem mudança aplicável | PASS | Um consumidor |
| G25 | Default e output compõem | Isolados passaram. Juntos um update e um output | PASS | Fixture local |
| G26 | Peso 2 e teto 1 conflitam | Isolados passaram. Validação rejeitou o conjunto | PASS | Interação sintética |
| G27 | Documentação dispensa AWS | #9 classificado como docs, sem AWS. Contratos obrigatórios completos | PARTIAL | Sem redução do check de contratos |
| G28 | Timestamp desconhecido | `after_unknown` exigiu revisão | PASS | Não reduzir a zero uma operação desconhecida |
| G29 | Expressão inédita e interface ECS adicional | Update local identificado. Input opcional e output inéditos aceitos no mock do cliente antigo | PASS | Sem autorização AWS |
| G30 | Base avançou, ticket anterior inválido | Identidade diferente, novo plano local e simulação Git com a segunda proposta defasada | SIMULATED | Sem avanço real da main nesta rodada |

Zero divergências das expectativas cobertas na matriz local, inclusive as recusas intencionais e os controles isolados. Nenhuma taxa de falsos positivos ou negativos em produção foi estimada. Em G27 não foi reduzido o escopo do check obrigatório. O [controle real de base da rodada anterior](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745809265) complementa G30, sem equivaler à recertificação AWS de outra árvore.

**Manutenção.** Depois de [congelar a análise e o cliente](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/6b49d7601f373e928b2fb70c28770752fbac8c8c), [o desafio independente](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/4e38e27a92d199d25c53758d24288845be94b6b1) acrescentou em cópia temporária `label_suffix` opcional e `display_name`. Foram necessárias zero mudanças no executor, classificador e consumidor para avaliar esse caso. Foi escrito código de teste. A política de ECS simulada foi adicionada separadamente para classificar operações. O caminho AWS vigente ainda requer perfis revisados. Não há prova de manutenção zero para novos tipos ou efeitos.


## Comentários e tempo até a decisão

**PASS na atualização da main. PARTIAL na adoção do novo formato.** Um comentário gerenciado por PR, autor GitHub Actions, marcador `release-impact-certification-marker:v2`, IDs 7762929711 e 7762926418 preservados. Cada comentário passou por execução pendente e resultado final sem intervenção manual. As reconciliações seguintes do [#13](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/13) permitiram conferir a idempotência. O [antes e depois visual](docs/experimentos/comentarios-ecs.md) usa os mesmos casos, com os detalhes de identidade, plano, duração e evidência recolhidos na proposta.

O SRE viu o efeito do contrato, o consumidor, no-op ou output, os cenários, a limpeza, a ação e as versões. A proposta explicita as quatro contagens e separa instalação e destruição. Pela leitura dos campos, **7/8 → 8/8** respostas explícitas nos dois sucessos. Nenhum link adicional para ler a síntese proposta. Abrir CI e AWS para auditoria. Sem medição de utilidade percebida por um revisor independente. O texto novo foi executado em leitura com os jobs reais. Publicação da nova apresentação **NOT_EXECUTED**, pois depende de integração do #13 na main. Não houve edição manual com uma segunda identidade.

O renderer só mostra o resultado completo após conferir revisão, ticket, tentativa, job e passo esperados, checkouts, fases, seriais, aplicações e limpeza. A extração é limitada aos dois tipos de upgrade certificados e depende da retenção e do formato dos logs. Evidência incompleta não sustenta aprovação. O preview continua informativo. Os testes incluem resultado anterior, tentativa, ausência de evidência, falha, skip, cancelamento, duplicata e autoria. A mudança de base é tratada separadamente em G30.

### Custos reais desta janela

Todos os tempos estão em segundos. Runner significa soma de `completed_at − started_at` por job alocado. Parede é a diferença entre criação e conclusão do workflow. O comentário é datado pelo `updated_at` do objeto. O intervalo começa no despacho, pois os PRs já estavam abertos e os contratos já existiam.

| Proposta | AWS · UTC | Fila inicial / job / parede | Preview em andamento / final · job | Comentário concluído · UTC | Desde o despacho / após AWS |
|---|---|---|---|---|---|
| RUN | [12:52:52–12:58:22](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49801104428) | 5 / 325 / 330 | [52](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49801133826) / [43](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49802114184) | 12:59:11 | 379 / 49 |
| BUILD | [12:59:05–13:04:19](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49802230200) | 3 / 311 / 314 | [39](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49802256136) / [64](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803230109) | 13:05:18 | 373 / 59 |

- **Recorrente observado** em duas certificações e quatro reconciliações compartilhadas. Seis workflows, seis jobs, 636 + 198 = **834 s de runner**. Do primeiro despacho ao último comentário foram 746 s, até o fim do último preview 763 s. Inclui espera entre despachos e sobreposição de jobs. Sem nova tentativa. Duas autorizações de SHA, dois despachos e nenhuma edição de HCL, troca manual de state, transcrição de resultados ou intervenção de limpeza. O source dinâmico e a limpeza já existiam.
- **Custo fora da recorrência**, na abertura do #13. [Contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803961050) 32 s, [avaliação experimental](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881) 52 + 73 + 62 = 187 s, [preview inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803988668) 59 s e [final](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49804085165) 64 s. Total 342 s, seis jobs em quatro workflows. Este recorte não inclui atualizações posteriores do #13.
- Os quatro previews das candidatas consumiram 21 s no carregamento e instalação do kit, 161 s na reconciliação e 16 s no restante. Cada evento reavalia os PRs abertos. A fila até o segundo job de preview do #13 foi 34 s. Não se pode somar tempos de execuções sobrepostas como espera humana nem atribuir o custo compartilhado integralmente a cada PR.
- **Referência anterior** no [CSV original](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/execucoes.csv) e [protocolo](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/ganhos.md). Havia 55 tentativas em 54 runs, 33 jobs com runner e 1.110 s. Dos 35 previews, 4 falharam na inicialização, 13 foram cancelados e 6 pulados sem runner. Nos 12 com runner, três falhas consumiram 117 s e nove sucessos 331 s. Os 448 s (40,36%) misturam implantação, correções e testes deliberados. Por janela dos sucessos, 40 s na implantação, 97 s na primeira rodada dos PRs, 79 s em ajustes e base, 115 s em sincronização, edição e conclusão tardia. Agrupamento temporal, sem inferir causalidade por PR. O denominador difere desta rodada.

### Replay controlado do preview

[Programa](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/6b49d7601f373e928b2fb70c28770752fbac8c8c/scripts/experiments/replay.cjs) · [medidas, horários e hashes](docs/experimentos/preview-ecs.csv) · [full no Actions](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881/job/153443045231) · [fast no Actions](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881/job/153443046066).

Mesmos dois PRs, três eventos em sequência (atual, duplicado, tardio), kit, base, renderer novo e dados remotos reais. Escritas redirecionadas à memória. Em `full` há uma segunda coleta de identidade antes de cada upsert. Em `fast`, a cada encontro ainda se calculam a proposta, previsão e evidência atuais. Se autor, marcador único e corpo inteiro já coincidem, encerra-se sem escrita nem segunda coleta. Qualquer mudança mantém a segunda leitura e o upsert protegido. Não se reutiliza uma aprovação. O benchmark isola essa otimização, sem comparar diretamente duas versões implantadas.

| Métrica em segundos | full | fast | Delta fast − full |
|---|---|---|---|
| Mac · replay, mediana [mín., máx.] | 86,402 [85,598, 87,542] | 63,686 [62,444, 65,158] | −22,716 |
| Mac · primeiro resultado | 14,964 [14,718, 15,863] | 15,769 [15,446, 15,842] | +0,805 |
| Mac · primeira síntese dos dois | 27,793 [27,693, 29,414] | 28,875 [28,529, 29,805] | +1,082 |
| Actions · runner / parede até fim do job | 73 / 75 | 62 / 64 | −11 / −11 |
| Actions · replay | 60,323 | 51,779 | −8,544 |
| Actions · primeiro resultado | 11,770 | 13,411 | +1,641 |
| Actions · primeira síntese dos dois | 21,598 | 24,837 | +3,239 |

Mac com três pares sequenciais, ordem AB, BA, AB. Excluído o primeiro par por sobreposição e preservado no CSV. Actions com um par paralelo em um workflow compartilhado, um job por modo e 2 s de fila inicial cada. Inclui instalação de 4 s e 2 s nos jobs. Os tempos do programa até o primeiro diagnóstico e até a síntese partem do início do replay e terminam em memória. Não medem a visibilidade na interface.

Em cada modo, duas escritas simuladas, zero escritas reais, uma entrada de [head antigo](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745113166/attempts/2) identificada e ignorada pelo ensaio, zero divergências nos hashes e nenhum uso incorreto observado. Não houve injeção de um resultado antigo no GitHub. O modo rápido evitou 4 de 6 segundas coletas. Não reduziu jobs, workflows nem escritas. A queda na mediana local do replay foi de 26,29%. **Não observamos antecipação do primeiro resultado**. O ganho hospedado de duração total é indicativo.

Manter reconciliação global serializada e gatilhos de início, término, mudança de base e edição relevante. Cancelar um writer em curso ou ignorar um término pode deixar o PR desatualizado. O histórico da versão continua sendo lido pelo kit. Se a base histórica crescer, medir a leitura e avaliar memoização apenas dentro da mesma revisão. Cache de pacotes com chave por lockfile permanece em avaliação. Não se justificou persistir dados de autorização nem introduzir armazenamento adicional nesta amostra.

## Adoção e ADR-004 V2

| Decisão | Capacidade | Ganho e limite |
|---|---|---|
| ADOPT | Contratos do consumidor anterior sem filtro por blob, mocks AWS e Time, `mock_resource`, `mock_data`, `override_during = plan`, `expect_failures` e JUnit estrito | Demonstrado em fixture, incluindo falhas anteriores ao apply. O mock de partição é uma sonda de teste |
| ADOPT | Separar contrato, mudança de output e mudança de infraestrutura. Distinguir instalação, upgrade e destruição | Demonstrado nos jobs reais e na leitura dos planos. Evita chamar um novo output de update do ECS |
| ADOPT | Manter source dinâmico para o consumidor compatível do laboratório | Demonstrado. O ganho incremental de edição nesta rodada foi zero. Não aumentar a versão mínima do módulo |
| KEEP LEGACY | CLI, plano salvo, digest, leitura da API, state contínuo, isolamento de execuções e recuperação | Demonstrado. Manter aprovação do conteúdo e confirmação do mesmo binário. Não substituir por um apply separado do Terraform Test |
| EVALUATE | Análise de HCL e classificação reutilizável, resumo ampliado e segunda coleta condicional | Ganho de diagnóstico demonstrado offline, desempenho indicativo e usabilidade não medida. Homologar com mais módulos e revisores |
| EVALUATE | Generalização da execução credenciada e certificação acumulativa | A árvore conjunta passou nos mocks. Falta autorização da árvore exata, política integrada e prova real após avanço da base |
| DEFERRED | Peso real diferente de 1, gate obrigatório de certificação e publicação automática | Escopo futuro. Não foram necessários à prova atual |
| NOT APPLICABLE | Inferir disponibilidade ou impacto em workloads a partir de cluster vazio | Sem dados de execução de aplicação |

**Regressão e recursos utilizados.** A suíte original local passou com 37 testes Python, os 19 casos Terraform arquivados, mais três de interação e o consumidor adicional. Inclui execução paralela da fixture local e regressões de Product e Spot. O experimento acrescentou sete testes Python, planos locais, 39 casos JUnit das revisões (7 + 7 + 9 + 16), verificações do cliente, sete validações estáticas e o desafio inédito. As 39 execuções incluem repetições intencionais entre revisões. Não somar com os 19 contratos como se fossem casos únicos. Testes negativos com dependências parciais exigiram verificar os nós efetivamente planejados. O ID simulado da associação foi fixado para permitir a asserção do consumidor no plano.

Usamos `python-hcl2` para comparar declarações públicas, valores padrão, tipos, condições e saídas sem executar expressões. JSON de configuração, overrides e arquivos indiretos requerem análise à parte. O [formato de plano](https://developer.hashicorp.com/terraform/internals/json-format) forneceu as ações reais em `terraform show -json`. O esquema do provider ajudou a verificar os tipos. Não se deduziu replacement pelo tipo do campo. Planos incompletos, drift, operações desconhecidas, importações e efeitos indeterminados levam a revisão ou bloqueio. Os testes do adaptador ECS com Product, Spot, no-op e output novo são **SIMULATED**. Versões anteriores do Terraform, state_key e outras funcionalidades fora desses cenários não foram reavaliadas. [Matriz anterior](docs/terraform-1.17.md).

**Proposta de integração.** Levar para o [kit fixado](https://github.com/TomasAlric/terraform-module-release-please-poc/tree/8a804bd3ac83b182ffa04fc38e35b5cb58dfbc39/kit) apenas a comparação de declarações, a leitura normalizada de operações, o contrato de evidência e o componente visual, após estabilizar a interface. Manter no módulo os exemplos de consumidores, as invariantes de propriedade e os validadores de recursos. Reutilizar previsão, baseline, controle de tentativa e upsert da central. As expectativas Product e Spot permanecem regressões específicas. Identidade da proposta e revisão do conteúdo executável continuam independentes da classificação funcional. Uma política nova deve ser versionada na base confiável e revisada antes de receber autoridade. Não executar analisadores de PR no writer.

Para um piloto compartilhado, validar contratos usados de fato, dependências autorizadas, contingência de falha e os testes de execução disponíveis no ambiente. O ambiente responde por isolar escritas, manter o state do consumidor durante o upgrade e permitir recuperação. Exigir evidência de invalidação em todos os caminhos e acompanhar a carga de manutenção antes de tornar outro check obrigatório. Em caso de regressão, voltar ao renderer e consumidor anteriores pelo fluxo de PR, mantendo o executor supervisionado e a publicação independentes da apresentação.

## Release acumulada e decisões pendentes

**SIMULATED.** O [ensaio Git](scripts/experiments/sequence.cjs) criou objetos locais sem mover refs. O motor de versão foi Release Please 17.6.0 da central. A [execução hospedada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881/job/153443045231) confirmou a sequência. O cliente da árvore combinada foi executado com providers simulados, sem cadastrar expectativa por blob. A classificação de autorização permaneceu `unreviewed`, verificada em teste negativo.

| Etapa | Efeito |
|---|---|
| Hoje | v1.0.0 publicada, main sem novo incremento, sem Release PR |
| RUN selecionado primeiro, se fix for confirmado | Acumulado simulado v1.0.1. O antigo BUILD deixa de incluir a base |
| BUILD sincronizado | Individual MINOR. Com RUN, previsão v1.1.0 |
| Ambos integrados na simulação | Árvore funcional `c23d133c1c499ddd494fd65444d85d2627118354`, apenas `main.tf` difere da base |
| Proposta de versão simulada | Árvore `2519f70aac36fbd3141b6e9dfa1988ee90f97f33`, alterações em `.release-please-manifest.json` e `CHANGELOG.md`. O exemplo permaneceu fixado em v1.0.0 |

**Roteiro para a próxima rodada**

1. O owner decide a classificação de RUN, a seleção e a ordem do lote. Se a restrição de tags ainda estiver em análise, considerar apenas BUILD. A integração do #13, do #12 ou de qualquer outro PR também muda a base e exige reavaliação.
2. Integrar a primeira mudança aprovada. Invalidar a proposta antiga da segunda, atualizar previsão, sincronizar, conferir novo head, base, árvore, dependências, metadados e CI. Obter decisão explícita para o novo conteúdo AWS, emitir ticket atual e recertificar antes da segunda integração.
3. Habilitar em rodada própria o fluxo de criação ou atualização de um único Release PR a partir do histórico integrado. Confirmar o tratamento do exemplo fixado. O owner deve cadastrar o Fine-grained PAT em [Settings → Environments → release](https://github.com/TomasAlric/containers-modules-ecs-lab/settings/environments) como Environment secret `RELEASE_PLEASE_TOKEN`, ausente na consulta por nome. Manter acesso restrito à main. O preview atual funciona sem esse secret.
4. Revisar a árvore resultante completa, inclusive os arquivos atualizados pela automação. Autorizar essa identidade separadamente, executar contratos e certificar Greenfield e Brownfield da candidata acumulada contra a estável. Invalidar em qualquer alteração relevante. **BLOCKED** para AWS da composição nesta rodada.
5. Submeter resultados ao comitê. Após decisão específica, integrar o Release PR, publicar pelo Release Please e verificar tag, commit, árvore e instalação por consumidor Git externo. Release PR, publicação e consumo da nova versão **NOT_EXECUTED**.

## Reprodução sem AWS

Usar clone com histórico completo, objetos das revisões citadas e do [controle documental](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/8c95278ef48c38374f143aec65d16d239001f372). Preparar Python em ambiente virtual, Git com `merge-tree --write-tree`, Terraform 1.17.3 e acesso às fontes públicas dos módulos e providers. Os comandos abaixo são para a branch do [PR técnico](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/13), sem credenciais AWS.

```bash
python3 -m pip install -r scripts/experiments/requirements.txt
bash scripts/contracts.sh
python3 -B scripts/experiments/test_assessment.py
python3 -B scripts/experiments/matrix.py
python3 -B scripts/experiments/boundaries.py
python3 -B scripts/experiments/unseen.py
```

O [workflow de leitura da rodada anterior](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/.github/workflows/evaluation.yml) mostra a instalação do kit e a execução de `sequence.cjs`, `test_preview.cjs` e `replay.cjs` nas modalidades full e fast a partir de um worktree da base. O replay também requer Node, npm, gh com leitura e a mesma situação remota. Se a main, as propostas ou a retenção mudarem, a reprodução histórica exata pode falhar. Na sincronização do PR roda a matriz, sem repetir o benchmark. Para demonstrar o resultado em cinco minutos, abrir os dois comentários, comparar os seriais e digests, verificar G26 e G29 e encerrar pela tabela de versão. A duração dessa demonstração é uma sugestão.

## Inventário e encerramento

**PASS no cleanup.** Na leitura independente após os dois ciclos de cada proposta, a última versão do state tinha serial 48 e **zero recursos gerenciados**. O cluster apareceu INACTIVE, sem serviços, tasks pendentes ou em execução ou instâncias registradas. Nenhum lock ativo. Permaneceram o bucket com histórico (48 versões de state, 395.442 bytes no conjunto de versões de objetos consultado), role, provedor OIDC e service-linked role preexistentes. Sem alteração de IAM, proteções, tags, releases, repositórios de referência ou recursos compartilhados. Não houve teste de contenção. Custos de armazenamento, requisições e execução não foram apurados no faturamento.

**Decisão geral · PARTIAL.** A lacuna de certificação individual do [relatório anterior](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/Certificacao-Pre-Merge-ECS.md) foi encerrada na base autorizada. A generalização consultiva já lê mudanças inéditas. Permanecem pendentes a homologação do novo comentário na main, a avaliação de compatibilidade das tags e a certificação da composição efetiva. A rodada não autoriza outros SHAs, publicação nem extrapolação para workloads.
