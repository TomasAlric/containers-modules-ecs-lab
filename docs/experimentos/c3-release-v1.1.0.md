# Containers Products · C3 da release v1.1.0

## Resultado acumulado

**PASS em us-east-1.** O [Release PR #17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17) propõe `v1.1.0` com as mudanças de RUN e BUILD. O RUN rejeita chaves de tags com comprimento zero e preserva chaves compostas apenas por espaços. O BUILD acrescenta o input opcional `fargate_weight`, com padrão `1`, e o output correspondente. Os contratos da revisão acumulada verificaram as duas mudanças e o consumidor anterior.

| Cenário | Criar | Atualizar | Substituir | Excluir | Efeito | Tempo |
|---|---:|---:|---:|---:|---|---:|
| Greenfield da candidata | 3 | 0 | 0 | 0 | Cluster vazio em `ACTIVE`, FARGATE peso `1` | 119 s |
| Brownfield de `v1.0.0` à candidata, apenas o plano de upgrade | 0 | 0 | 0 | 0 | Criação do output `fargate_weight = 1` pelo mesmo plano salvo | 149 s no ciclo completo |

As três criações no Greenfield correspondem ao cluster, à associação de capacidade e à espera gerenciada pelo Terraform. O ciclo Brownfield instalou primeiro a versão estável, manteve o HCL, os inputs e o lockfile do consumidor, e trocou a referência Git pela candidata. O upgrade manteve ARN, lineage e três IDs. O serial avançou de 75 para 76. A API ECS confirmou FARGATE com peso `1` antes e depois. Os dois cenários passaram em idempotência e teardown. Os logs ligam os cinco applies aos respectivos planos binários, incluindo os dois teardowns.

A consulta independente após os cenários encontrou os clusters `INACTIVE` em `us-east-1` e `sa-east-1`, state vazio no serial 77 e nenhum lock ativo. A prova cobre o cluster vazio no cenário padrão.

O [comentário determinístico do #17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17#issuecomment-7811119369) preservou o ID. O resumo mostra versão, contrato, consumidor exercitado, contagem de operações, output e cleanup. Hashes e detalhes ficam recolhidos. O aviso de compatibilidade chama atenção para a validação de tags, cuja alteração está descrita no changelog e foi exercitada nos contratos. A próxima decisão é C4.

## Tempo medido e evidência

O tempo de parede é a diferença entre criação e conclusão da execução. O tempo de runner soma a duração de cada job concluído, inclusive os jobs em paralelo.

| Execução | Tempo de parede | Tempo de runner |
|---|---:|---:|
| [Contratos da revisão atual](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491534/attempts/1) | 33 s | 30 s |
| [Avaliação offline](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491412) | 121 s | 140 s |
| [Certificação AWS C3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50102481605/attempts/1) | 310 s | 299 s |
| [Atualização do comentário](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50103611562) | 47 s | 40 s |

O ZIP de contratos `17135549549` contém 19 casos JUnit e passou na verificação de SHA-256 `c0b80567d9dbd7977dc47aa2da9de6dfe3b0c2feea71029ee06843fd101705e1`. O ZIP AWS `17138891868` pertence à tentativa 1 do run `50102481605`, com SHA-256 `51f629a104eb11424055e3e52473a83d58fbe91c6ea354173eb22570ea2f03c2`. O leitor de publicação da main validou digests, tentativa, contratos e vínculo com a árvore. O plano binário aplicado no upgrade tem SHA-256 `1c558e4aa996bda18adfdd943cd69b02ea257118b0a28745eefa1ec537f7ab1e`.

## Identidades para decisão C4

| Identidade | Valor |
|---|---|
| Base | `6710569246ab37721207a239a5e5e5a8a490ff95` |
| Head | `66392aefb955bb7d7ca0f85c90b674c3922ba13b` |
| Árvore certificada | `13640ea59ef1ec4fbf4bb66866810e0e85f266d6` |
| Merge de teste | `242377d7268218c5a47cb1fc3e5d35b17c00e72a` |
| Ticket | `c356cef57f7d6be21ebd8094df91c46e3985fb74db3fd79c8657882fd496d0bf` |
| Estável de origem | `v1.0.0` em `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` |

O #17 permanece aberto, com `contracts`, `legacy-validation` e `matrix` aprovados. `v1.0.0` permanece como única release e única tag estável. A decisão C4 deve autorizar o squash protegido da revisão acima, o dispatch de publicação supervisionada para `v1.1.0` e o consumo externo pela tag em Greenfield e Brownfield. O dispatch está condicionado à árvore da main após o squash corresponder à certificada e ao gate aceitar a mesma evidência C3.
