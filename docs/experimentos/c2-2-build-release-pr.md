# Containers Products · C2.2 concluído e preparação de C3

## Certificação AWS e integração do BUILD

O [PR #8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) passou nos três cenários de certificação em `us-east-1`. A [execução 50096768626, tentativa 1](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50096768626/attempts/1), usou Terraform 1.17.3, AWS Provider 6.75.0 e Time 0.14.2. O artefato `17136548311` foi conferido pelo SHA-256 `3c5b8164f237bea4c7da05ba191209c562ace36ade776874d616702552ace0bd`.

| Cenário | Resultado | Tempo medido |
|---|---|---:|
| Greenfield padrão | PASS · FARGATE com peso 1 pela API ECS | 134 s |
| Brownfield de `v1.0.0` | PASS · consumidor anterior e peso 1 preservados. Somente o output `fargate_weight` foi criado. Zero create/update/replace/delete no upgrade | 170 s |
| Greenfield separado | PASS · FARGATE com peso 2 pela API ECS | 132 s |

No Brownfield, o mesmo plano binário analisado produziu o output. ARN, lineage e três IDs foram preservados. O serial passou de 65 para 66. Idempotência e teardown automático foram confirmados nos três cenários. A leitura independente após o run encontrou os clusters `INACTIVE` nas duas regiões, sem workloads, sem lock ativo e com zero recursos gerenciados no state (serial 70). Foram contabilizadas 70 versões do state e 582.303 bytes de objetos versionados sob o prefixo consultado. O job AWS durou 475 s. A prova usa um cluster vazio.

O [comentário #7762926418](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) foi atualizado pelo workflow. O squash protegido de #8 aconteceu em 2026-12-17 às 16:17:33 UTC. Head autorizado `be44a8999b37b5047db62fdbfe1bc5a199c10154`, base `d752b8331eaff162b5d773f4c21142bc95714464`, merge de teste `c10f736258964fae43787d8185ffbf073c0452be`. A main avançou para `6710569246ab37721207a239a5e5e5a8a490ff95`. A árvore `0f7bee38818699abd95e154653bf1acb2365e160` é idêntica à árvore certificada, com alteração apenas em `main.tf`.

## Release acumulativa

A [reconciliação 50098909947](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50098909947) atualizou o mesmo [Release PR #17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17) de `v1.0.1` para `v1.1.0`. A proposta modifica o manifest e o changelog. O changelog contém RUN, squash `dd5b528afeba5d683391c3b3bce120d01c936602`, e BUILD, squash `6710569246ab37721207a239a5e5e5a8a490ff95`. Os PRs #9 e #12 ficaram fora. `v1.0.0` permanece como única tag, única release e Latest. Nenhuma versão intermediária foi publicada.

A reconciliação gerou o head `45f099f5cc617d5238eaac3d40f3bf3b87e7da86` sobre a main integrada. A API do GitHub ainda apontava para o SHA anterior da base e o [run 50099014501](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099014501) registrou aquela base. O endpoint nativo de atualização da branch indicou que a main já estava presente. Reafirmar `base=main` corrigiu a API. Como o check anterior permaneceu vinculado ao evento antigo, um fast-forward manteve o PR aberto, preservou exatamente a árvore Release Please e gerou um novo evento de contratos. A main, título, descrição e labels foram preservados. O resultado de CI antigo foi descartado para C3.

## C3 · Revisão acumulada para autorização

| Identidade | Valor |
|---|---|
| Release PR | [#17 · v1.1.0](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17) |
| Base observada e protegida | `6710569246ab37721207a239a5e5e5a8a490ff95` |
| Árvore da política | `0f7bee38818699abd95e154653bf1acb2365e160` |
| Head | `66392aefb955bb7d7ca0f85c90b674c3922ba13b` |
| Árvore Release Please | `13640ea59ef1ec4fbf4bb66866810e0e85f266d6` |
| Merge de teste | `242377d7268218c5a47cb1fc3e5d35b17c00e72a` |
| Ticket | `c356cef57f7d6be21ebd8094df91c46e3985fb74db3fd79c8657882fd496d0bf` |
| Origem oficial | `v1.0.0` em `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` |

O merge de teste tem os pais base e head acima e a mesma árvore da proposta. A [nova tentativa de contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491534/attempts/1) verifica o head e a base atuais. O ZIP `17135549549` contém 19 casos JUnit validados, com SHA-256 `c0b80567d9dbd7977dc47aa2da9de6dfe3b0c2feea71029ee06843fd101705e1`. A [avaliação offline](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491412) passou em `legacy-validation` e `matrix`. O [comentário do Release PR](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17#issuecomment-7811119369) mostra o mesmo ticket e a certificação AWS pendente.

Após autorização de C3, o workflow confiável `candidate.yml` pela main pode executar o cenário `standard` em `us-east-1`: Greenfield da proposta e Brownfield a partir de `v1.0.0`. A expectativa a verificar é zero operações de infraestrutura no upgrade e criação do output `fargate_weight`. O ciclo usa o consumidor anterior, confirma identidades e idempotência e exige teardown e cleanup. Merge do #17 e publicação exigem C4 separado.
