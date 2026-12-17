# Containers Products · reteste do teardown e prontidão C2

**17/12/2026 · Greenfield PASS na AWS e no Actions. C2 pronto para decisão sobre a revisão exata. Leitura pelo PAT de release ainda pendente.**

O [#15](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/15) entrou por squash em `bc23d2e292dde4e4fa7db1872af2c9fee6d4658e`, árvore `dcbb9d7106e60b8331b07fa250b4be761447231a`, pai `a8a677e7c50a27de0970db55bf51930d6b1e0c04`. O head autorizado era `2e4027b8f69be9ca366c4e4207dccc4970990e6f`. Os três checks passaram. O diff se limitou ao executor e à cobertura de regressão da guarda do destroy. O ruleset da main, o check `contracts` e a ausência de bypass foram reconferidos. A reconciliação automática posterior terminou sem Release PR ou versão nova. A única tag e Latest permanece v1.0.0. [Contratos da main](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081066613) · [Reconciliação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081066968).

## G34 e G53 · ciclo hospedado completo

[Greenfield 50081211836, tentativa 1](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081211836) em us-east-1, pela main, com IAM e backend existentes. A instalação por Git conferiu a tag oficial v1.0.0, commit `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` e árvore `41392933a240fb7c72053cf976d514626ba4124d`. Foram conferidos os providers, o lockfile e a revisão fixada do módulo upstream.

| Etapa | Resultado |
|---|---|
| Preflight | STS, role esperada, dois clusters inativos e state vazio |
| Criação | Cluster vazio, associação FARGATE e espera local, três recursos gerenciados |
| Idempotência | ECS ACTIVE, estratégia FARGATE base 0 peso 1, Spot desligado, plano sem alterações, serial 53 |
| Teardown | Três deletes permitidos, detectados no plano salvo e aplicados pelo próprio workflow |
| Cleanup | State vazio e API ECS INACTIVE. Nenhuma intervenção de recuperação ou destruição local |
| Leitura independente | us-east-1 e sa-east-1 INACTIVE, zero workloads e recursos no state, nenhuma versão ativa de lock, serial 54 e lineage preservado |

O SHA-256 do binário de criação foi `f82b20114a13e4fae20a1c6f888a5ee50191d6d74e9e0930d3f033f981d10409`, igual antes e após o apply. O binário de destruição foi `9e275245e86768c4d75d84ce2d9e875e7932214db75337ab3e337ebf39113f2f`, também conferido antes e após. O ciclo completo consumiu 188 s de parede, com 33 s no job offline e 142 s no job ECS. O apply desde a emissão do digest de criação levou cerca de 47 s e o de destruição cerca de 16 s. O inventário histórico consultado contém 54 versões de state e 444.819 bytes de objetos. A execução anterior [50069833120](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069833120) permanece registrada como falha de teardown com recuperação local.

## G31 e G32 · credencial e download

O [run de identidade](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069644583) anterior comprovou OIDC, recuperação do PAT pelo workflow protegido e identidade GitHub. O modo atual não baixa artefatos. O GET anônimo do ZIP JUnit `17129391582` retornou HTTP 401. O mesmo download por outra credencial, a da CLI local, confirmou 2.505 bytes e digest `sha256:fc18e0e323dc41a7149279daa930fa897680ad7a707034491187d0603b94134d`. Esse controle verifica a disponibilidade do artefato. A permissão específica do PAT permanece **NOT_EXECUTED**.

O [PR técnico #16](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/16) prepara a verificação no próprio modo `identity`, que encerra após ler o artefato. O preflight valida origem, run, retenção e digest com o token de leitura. O passo protegido repete o GET com o PAT em memória. O segredo e o escopo IAM permanecem iguais. O probe requer squash separado do head `fef2dd34c37408700978d751725a991b1d962ab4`, árvore `84688e6e6e7c863bc34a19759e4c3b7643784605`, sobre a mesma main do #15. Os [checks do #16](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/16/checks) e as fixtures recusaram arquivo expirado, branch alheia e bytes divergentes.

Se o teste com o PAT falhar enquanto o preflight confirma o arquivo, conferir o PAT Fine-grained existente nas configurações da conta. Se faltar a permissão de repositório Actions, usar **Read-only** para o repositório do laboratório e repetir o teste. Uma leitura bem-sucedida comprova acesso de leitura. A tela de permissões informa o nível configurado. [Requisito do endpoint do GitHub](https://docs.github.com/en/rest/actions/artifacts#download-an-artifact).

## C2 · revisão exata atual

Main `bc23d2e292dde4e4fa7db1872af2c9fee6d4658e`, árvore de política `dcbb9d7106e60b8331b07fa250b4be761447231a`. Estável v1.0.0. Bônus de cobertura na combinação local e comentários reais atualizados. Autorização AWS dos novos heads continua pendente.

| Campo | RUN · #7 | BUILD · #8 |
|---|---|---|
| Head | `81112a3941b7dff88e27c24f7817b9c5452dfdf2` | `218f3e4082f3b80f60462915cfa228fc6f93853b` |
| Árvore | `d873f47ae91015939682bf203551d848d9495b3d` | `389388f4a72620e6fa3753a8929b852b1e1b270b` |
| Merge de teste | `693a8e038940a719ff12fa1959a12864301c0f71` | `9c4ee68ad2452b8c286b469a0808eeaf18b575be` |
| Ticket verificado | `11c95e72edc905dfb87e92b28827fb7536a86333372f6dae92244ef898f34655` | `e8d9fe6c53f98ed9c3442ad56d442de5d335e92277bb50f07ba95f3e88b2cc6e` |
| Contratos hospedados | [50082448118](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50082448118) · 19 JUnit em seis XMLs | [50082157710](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50082157710) · 19 JUnit em seis XMLs |
| Artefato | `17130995608` · `sha256:3cab2943e3c43652429c315af8a0a59a085be504e5b5af8e9e9fe1e628637c88` | `17128809991` · `sha256:6daa4001518eec02618226cb7ca5cc8430436c2ae016c5abf23d23d18a7820c6` |
| Matriz e Terraform 1.6.6 | [PASS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50082448103) | [PASS](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50082157600) |
| Conteúdo funcional | Rejeitar chave de comprimento zero e aceitar chave só com espaços. Oito contratos offline passaram no SHA atual | Input e output aditivos, default 1 e consumidor anterior. Nove contratos offline passaram, incluindo peso 2 com validação do recurso planejado |
| Escopo AWS proposto | `standard` em us-east-1. Greenfield, Brownfield no consumidor anterior, idempotência e cleanup | `nondefault` em us-east-1. Greenfield e Brownfield com default 1 e Greenfield separado para confirmar peso 2 na API ECS |
| Comentário no mesmo ID | [PATCH v1.0.1](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) · AWS anterior invalidada | [MINOR v1.1.0](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) · AWS anterior invalidada |

A árvore conjunta local `ad7a41abb350bc5645b09f00419feb9478326571` passou em 17 contratos adicionais e no consumidor anterior com mocks. O preview na main retornou NONE para o acumulado integrado e v1.1.0 para a simulação do lote. A matriz real da release segue pendente de C3.

Recomendação. Integrar e validar #16 primeiro, se autorizado, e regenerar as identidades C2 após a nova base. Para seguir com a base atual, autorizar a certificação do RUN no head acima e squash apenas com PASS e cleanup. Após o RUN, verificar a proposta PATCH mantendo v1.0.0 publicada. Sincronizar e reautorizar BUILD na base resultante. Certificar a acumulação separadamente e publicar só mediante C4.

**G34 e G53 ficam PASS** com o ciclo hospedado e o inventário. **G35, G36, G39 e G40 ficam PARTIAL** até a certificação de revisões atuais. **G41 a G49** permanecem bloqueados para execução real pelos checkpoints funcionais e de publicação. Os demais critérios e o histórico ficam no [registro de C0 e C1](c0-c1-ecs.md).
