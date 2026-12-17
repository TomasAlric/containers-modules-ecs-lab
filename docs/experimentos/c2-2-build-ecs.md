# Containers Products · Preparação do C2.2

## Integração técnica e proposta aberta

O [PR #18](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/18) entrou por squash protegido após os três checks aprovados. A revisão `ed45d2edd873ad2ffecbf261a3e42ab75931b97b` partiu de `dd5b528afeba5d683391c3b3bce120d01c936602`. A main avançou para `d752b8331eaff162b5d773f4c21142bc95714464`, com a árvore aprovada `b47b68dd49d722064b5e9a343094cf6b0c594d2a`. O diff contém somente `scripts/certify.py` e `scripts/test_candidate.py`. A correção usa o diretório Terraform temporário na validação do cenário de peso 2. O ruleset continuou ativo, com o check `contracts` obrigatório e sem bypass.

A [reconciliação automática](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50094913719) atualizou o [mesmo Release PR #17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17). O manifest e o changelog continuam propondo `v1.0.1` com RUN, sem BUILD nem incremento pela correção técnica. Head `6106f927dfbea9dfe8366ca36749df6d26c2cda1`, árvore `93dc3edb2354fa46d3e7afbc2d245db0de91d5ac`. A [v1.0.0](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.0.0) permanece como única tag estável, única release e Latest.

O merge de teste de #17 incorpora a main atual, mas, na conferência desta rodada, a API do PR e o [run de contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50095027223) ainda registravam a base anterior. Antes de C3, a evidência da proposta acumulada precisa concordar com a revisão atual segundo o gate vigente.

## Revisão BUILD pronta para autorização

| Identidade | Valor |
|---|---|
| PR | [#8 · feat: expose the Fargate strategy weight](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) |
| Head | `be44a8999b37b5047db62fdbfe1bc5a199c10154` |
| Base | `d752b8331eaff162b5d773f4c21142bc95714464` |
| Árvore da política | `b47b68dd49d722064b5e9a343094cf6b0c594d2a` |
| Árvore candidata e do merge de teste | `0f7bee38818699abd95e154653bf1acb2365e160` |
| Merge de teste | `c10f736258964fae43787d8185ffbf073c0452be` |
| Ticket | `33f372a9bdcecdbb51a7a3a8ea235cef10fd82f8bfc157543d2ad4a7489aa73d` |
| Origem oficial | `v1.0.0` em `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` |

O diff contra a main contém somente `main.tf`. A comparação do contrato identifica o input opcional `fargate_weight` com padrão 1 e o output correspondente. A comparação contra `v1.0.0` inclui também a validação de tags do RUN já integrado. O [comentário gerenciado](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) manteve o ID, mostra o ticket atualizado e sinaliza que a evidência AWS anterior perdeu validade. Release Please 17.6.0 confirmou MINOR para o BUILD. A estimativa do lote, `v1.1.0`, continua simulada enquanto #8 estiver aberto.

| Verificação | Resultado | Evidência |
|---|---|---|
| Terraform 1.17.3 · contratos | PASS · 19 casos em seis relatórios JUnit, incluindo quatro consumidores Git dinâmicos | [CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50095013661/attempts/1) · artefato `17136820243`, SHA-256 `44af1c72b42b7ecfe4d0a1dad2ffa532f28c4ed34dd05d762edd927241cadce4` |
| Terraform 1.6.6 · wrapper | PASS · init e validate | [legacy-validation](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50095013527/job/154451132734) |
| Peso Fargate e consumidor anterior | PASS · 9 casos com mocks, incluindo quatro negativos; consumidor anterior aprovado sem novo input | [matrix](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50095013527/job/154451132393) e repetição local na revisão candidata |
| Executor e JUnit | PASS · 25 testes do laboratório, 14 da candidata e 5 do JUnit | Execução local na revisão candidata |
| Workspace temporário · peso 2 | PASS offline · execução de `weighted_cycle` com `init`, `validate` e Terraform Test no mesmo diretório. Plano simulado mostrava FARGATE com base 0 e peso 2 | Checkout Git da revisão candidata, providers simulados e backend desativado |
| Certificação AWS da revisão acima | BLOCKED · decisão C2.2 do owner | [Workflow candidate](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/workflows/candidate.yml) |

## Próximo ciclo autorizado pelo owner

Executar o cenário `nondefault` em `us-east-1` pela main protegida, usando um cluster vazio por vez.

1. Greenfield com o padrão e confirmação de peso 1.
2. Brownfield de `v1.0.0` com o consumidor e os inputs preservados. A expectativa é adicionar o output `fargate_weight=1`, com zero criação, atualização, substituição ou exclusão de recursos no plano de upgrade. Validar origem Git, state, lineage e identidades. Aplicar o mesmo plano binário aprovado quando aplicável.
3. Greenfield separado com peso 2, confirmação direta pela API ECS, seguida de idempotência e teardown automático.

O squash fica condicionado à aprovação da certificação AWS, à integridade da revisão acima, à preservação das identidades, à ausência de operações inesperadas e ao cleanup confirmado. Certificação da árvore acumulada e publicação continuam sujeitas às decisões C3 e C4.
