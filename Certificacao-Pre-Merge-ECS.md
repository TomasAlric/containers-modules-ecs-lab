# Containers Products · certificação pré-merge ECS

**PARTIAL · corte de 16/12/2026 às 07:44 UTC.** O comentário já informa como o contrato mudou e qual versão o Release Please prevê. A decisão sobre o upgrade real dos PRs permanece aberta. [Protocolo prévio](docs/experimentos/ganhos.md) · [dados de Actions](docs/experimentos/execucoes.csv) · [reprodução](docs/experimentos/reproducao.md) · [decisões V2](docs/experimentos/decisoes-v2.md).

## Para o comitê

- A [estável v1.0.0](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.0.0) é a única publicação. Acumulado integrado **NONE**.
- [RUN #7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7) prevê **PATCH v1.0.1**. Verificar consumidores que passam chaves de tag em branco antes de selecionar.
- [BUILD #8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) prevê **MINOR v1.1.0**. O consumidor antigo omite o novo peso e o mock devolveu 1.
- Recomendo avaliar o lote RUN + BUILD se os dois passarem na AWS e a restrição de tags for aceita. Sem dependência de código entre eles. A previsão simulada é **v1.1.0**.
- Excluir o [controle documental #9](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/9) da decisão funcional. Manter as mutações fora da main.
- A árvore conjunta foi exercitada localmente. Não há Release PR. A seleção, a revisão da proposta efetiva e a decisão de lançar continuam humanas.
- Nenhum PR funcional foi integrado. A autorização de AWS para cada head exato permanece pendente.

## Ganho e custo observados

| Medida | Antes | Depois | Delta e limite |
|---|---|---|---|
| Arquivos HCL reescritos por upgrade local, 3 pares | 1 literal | 0 dinâmico | −1 arquivo. Uma referência mudou nos dois caminhos |
| Preparação, init e validate em s, mín. / mediana / máx. | 4,237 / 4,457 / 5,272 | 4,090 / 4,218 / 5,166 | Medianas −0,239 s. Amostra pequena, ordem alternada, sem apply |
| HCL por mudança de versão no laboratório | 0 | 0 | 0. O executor já usava source dinâmico |
| Respostas verificáveis, mesma revisão BUILD, 1 par | 1/6 no summary | 5/6 no PR | +4. As operações reais de upgrade continuam desconhecidas |
| Cliques até a síntese de impacto a partir do PR | 1 até a execução vinculada | 0 no comentário | −1 caminho mínimo. Não mede satisfação nem tempo humano |
| Job de contratos, s | [29](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742736023) no controle corrigido | [33](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745101984) RUN, [29](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745113166/attempts/1) BUILD, [33](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745123961) docs | +4, 0, +4. Três PRs distintos, sem inferência causal |
| Tempo até contratos, s desde edição/abertura | 36 no controle corrigido | 40, 36, 40 | +4, 0, +4. A espera de AWS permanece em aberto |
| Primeiro efeito legível de BUILD | Summary anterior sem diagnóstico do contrato | 13 s após abrir | Sem delta temporal comparável. Um comentário por PR nos três casos |
| Provisionamento pré-merge de head funcional | Ausente | 0 executados | Sem evidência de economia ou de continuidade real nessas revisões |

A comparação local reproduz edição literal em cópia isolada do mesmo consumidor. [Amostras](docs/experimentos/pares.csv). A jornada externa com edição de exemplos, changelog, revisão e lançamento manual segue qualitativa. A duração [histórica de 216 s](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) inclui um Brownfield da main. Não existe amostra equivalente de duas fases pré-merge. Não há medição de revisão humana, espera pelo comitê ou faturamento.

## Matriz dos experimentos

| ID | Resultado | Local | Actions | AWS |
|---|---|---|---|---|
| G01 | PARTIAL | 3 pares com origem, commit, árvore e locks iguais | [Histórico](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604) | Product in-place, três IDs e lineage no histórico. Ausente replay literal real |
| G02 | PARTIAL | Consumidor sem novos inputs passa, peso 1 | [BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154) | No-op de infraestrutura pendente |
| G03 | PARTIAL | Output novo no mock. Plano somente de output aplicado em terraform_data | [Contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154) | Plano ECS pendente |
| G04 | PASS | Regressão Spot passa | [Histórico](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238) | Apenas associação, FARGATE preservado, serial 20 → 21, cleanup |
| G05 | PASS | Política de estratégia do mock | [Peso 2 bloqueado](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742595650) e [corrigido](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742736023) | Sem apply |
| G06 | SIMULATED | Replacement rejeitado por check_plan | [Testes de política](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745843204) | Sem plano destrutivo aplicado |
| G07 | PASS | JUnit sem suíte, caso ausente e skip rejeitados | [Testes de inventário](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745843204) | Não se aplica |
| G08 | PASS | docs prevê NONE | [Mesmo comentário](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/9#issuecomment-7762941243), main NONE | Não se aplica a docs |
| G09 | PASS | Previsões independentes e lote simulado | [RUN](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) e [BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418), mesmos IDs após avanço da base | Não se aplica ao preview |
| G10 | PASS | Base antiga recusada | [Invalidação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745809265), [edição](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746044745), [atrasado](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745113166/attempts/2) e [releitura](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746236456) | Nenhum sucesso AWS usado como controle |
| G11 | SIMULATED | [Dois controles e combinação inválida](fixtures/interaction/tests/interaction.tftest.hcl) | [expect_failures](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745843204) | Regra sintética, distinta do lote real |
| G12 | BLOCKED | Revisão dos blobs e identidade da proposta | Contratos verdes, despacho condicionado ao owner | NOT_EXECUTED nos heads dos PRs |
| G13 | PASS | Kit calculou v1.1.0 para o lote simulado | [Acumulado real NONE](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746236456) | Certificação do Release PR futura |

## Interpretação

Cinco mutações pré-merge de controle foram detectadas em cinco introduzidas. Peso alterado na estratégia padrão caiu no plano mock, replacement na política de plano e os três desvios de JUnit no inventário. Só o primeiro produziu um PR realmente bloqueado. Os outros quatro são negativos automatizados. G11 mede a interação à parte. Os três PRs válidos passaram em contratos antes e após sincronização, 0/6 falsos bloqueios nesse check. Houve falhas reais do reconciliador durante a implantação. O fluxo antigo **já** barrava o peso e desvios de JUnit. A cobertura adicional demonstra a interação sintética e a rejeição de operações também nos novos perfis. Não se mediu redução de incidentes.

O [Greenfield da baseline](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49743027048) passou com OIDC, API, idempotência e limpeza. No último inventário, cluster INACTIVE, zero workloads, zero gerenciados e serial 35. Permanecem bucket e histórico, role da pipeline, provedor de identidade e role de serviço existentes. Nenhuma alteração administrativa na AWS. A rodada não mediu disponibilidade nem custo financeiro.

## Demonstração em cinco minutos

1. **0–1 min** · Abrir [BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418), ler impacto, pendência e previsão.
2. **1–2 min** · Comparar [RUN](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) e [controle](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/9#issuecomment-7762941243). Distinguir efeito individual e main.
3. **2–3 min** · Mostrar [falha](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742595650) e [recuperação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742736023) sem remover a proteção.
4. **3–4 min** · Confrontar [base invalidada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745809265) com [estado reconciliado](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746236456).
5. **4–5 min** · Consultar a [simulação reproduzível](docs/experimentos/reproducao.md) e decidir os próximos testes. Sem despacho AWS na demonstração.
