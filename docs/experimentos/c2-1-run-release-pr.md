# Containers Products · RUN certificado e primeira proposta acumulativa

**17/12/2026 · C2.1 PASS. G41 PASS com Release PR real. C2.2 bloqueado para AWS até a correção do diretório do cenário de peso 2.** A release oficial continua v1.0.0.

## C2.1 · certificação real em us-east-1

O [PR #7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7) foi certificado no head `71563778b9ab88aaa9b5c660f117cb09d97c4bb1`, árvore `0cc378a1617cf93a44d68a727389595005887b77`, base `1cf6b55a5e0925c1d45ca85266a12ec5ed24f1a9`, política `84688e6e6e7c863bc34a19759e4c3b7643784605`, merge de teste `06a24ce03ad29dc3fc45d6588ca13eb8ab11bf5b` e ticket `d9b32596b163f53193f7a6b23ed528b2724d7e9953dce8093cd2c96cd82fe45a`. A revisão continua rejeitando chaves de tags de comprimento zero e preservando chaves com espaços. O [run de contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50086130288) de tentativa 1 tinha 19 casos aprovados em seis XMLs. O ZIP `17131527503` foi verificado pelo SHA-256 `sha256:15a64da3d4eba357a7b8f31f8947c92e57f1c75fa05dfc7ba79837597cbeefa0`.

A [certificação AWS hospedada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50087983052), tentativa 1 na main, usou Terraform 1.17.3, AWS 6.75.0 e Time 0.14.2. O artefato estruturado `17134155848` tem SHA-256 `sha256:94c4c80f5866076a9838e7b59b74d640cc373c4beed3cd6482ccb52e7d99a12d`. Ele foi baixado e validado contra a identidade autorizada e a tentativa atual de contratos.

| Etapa | Resultado |
|---|---|
| Greenfield | PASS em 127 s. Criação de três recursos, cluster vazio com FARGATE e peso 1, verificação da API, idempotência e cleanup |
| Brownfield | PASS em 152 s. A referência Git dinâmica mudou de v1.0.0 para o SHA candidato. HCL do consumidor, lockfile, inputs e backend ficaram iguais |
| Upgrade | **No-op**, com zero operações e nenhum output adicionado. Serial 59 → 59. Nenhum apply do plano vazio |
| Identidade | Lineage, ARN e três IDs preservados no Brownfield |
| Teardown | Dois ciclos confirmados. Os deletes planejados removeram apenas os três recursos efêmeros de cada ciclo |
| Inventário independente | Ambos os clusters `INACTIVE`, zero workloads e recursos gerenciados, lineage preservado. Serial 60, 60 versões de state, 494941 bytes de objetos históricos e nenhum lock ativo |

Quatro binários foram aplicados com o mesmo digest inspecionado. O run levou cerca de 323 s entre a criação e a conclusão do job, uma observação de uma execução. [Terraform apply com plano salvo](https://developer.hashicorp.com/terraform/cli/commands/apply#saved-plan-mode)

| Plano | Operações | SHA-256 |
|---|---|---|
| Greenfield · instalação | 3 criações | `7f140020775d1fbfbed2860abfcf9f83fe381f0707aab5b86bab5b5706f96ec9` |
| Greenfield · teardown | 3 deletes planejados | `ddd392a06875ad3050635a926ef55403618cc22e6d3deadefc779fea6285b020` |
| Brownfield · instalação estável | 3 criações | `ce67f60cb103ce80d5cba5779ec883dc3a090afcc33ec50b9cde0b6dc87320be` |
| Brownfield · upgrade | 0 operações | `6f007985228936a4d6cd87924f374e132a5c2d4c0193e756d967ed461d599c71` |
| Brownfield · teardown | 3 deletes planejados | `f6099768020f535ba78751c17ffd2e755c357e5d2e3a0c6991d59664b2573179` |

O [comentário gerenciado do #7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) exibiu ciclo AWS concluído e no-op antes do merge. Todas as condições do owner foram reconferidas. O squash ocorreu sem bypass, com main `dd5b528afeba5d683391c3b3bce120d01c936602`, árvore `0cc378a1617cf93a44d68a727389595005887b77` idêntica à certificada e pai `1cf6b55a5e0925c1d45ca85266a12ec5ed24f1a9`. O check `contracts` na nova main passou no [run 50089527619](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089527619).

## G41 · Release PR real

O [run automático 50089527433](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089527433) abriu [Release PR #17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17) para **v1.0.1**. Head `a8809eb968b82251f82b295b65d171fc51aae556`, árvore `3d78eadd192f193ab2c7c97ec9c3dcabab5362cf`, pai e base `dd5b528afeba5d683391c3b3bce120d01c936602`, autoria do owner e label `autorelease: pending`. A árvore, o título e o corpo foram reproduzidos com Release Please 17.6.0 do kit fixado. O diff efetivo contém somente o manifest com 1.0.1 e o changelog com RUN. BUILD e #9 ficaram fora da proposta. A leitura confirmou única tag v1.0.0, única release v1.0.0 e Latest v1.0.0. O PAT executou as escritas do fluxo de proposta com sucesso, sem ajuste de permissões.

## C2.2 · BUILD preparado e defeito descoberto antes da AWS

O [#8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) foi sincronizado após o RUN, com base `dd5b528afeba5d683391c3b3bce120d01c936602` e árvore de política `0cc378a1617cf93a44d68a727389595005887b77`.

| Identidade revisada nesta base | Valor |
|---|---|
| Head | `ef3308654f1df3d7ddc86cba33e9acb67e526144` |
| Árvore | `95a07a96d25972f8fe504bb571dc36827b61cbee` |
| Merge de teste | `5f38168bf250fcf03b2c83d2724c3c61f20a2914` |
| Ticket preliminar | `5282c21e57bfc7b4b7ab7a3cf4633b9ea7a7a0291dd91a51c3492b6d1dc59e62` |
| CI | [Contratos](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089980392) · [Matriz e legado](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089980397) |
| Artefato | `17133301956` · `sha256:bdf62298a3261d9a8fa0d776e4b0b8979cd57ea7d0dc5e78eeb839e34f90caa6` |
| Comentário no mesmo ID | [BUILD · MINOR v1.1.0 · acumulado da main PATCH v1.0.1](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) |

O diff em relação à main continua restrito a `main.tf`. Adiciona o input opcional, o peso variável na estratégia FARGATE e o output. Os nove casos offline passaram, inclusive peso 2 no plano simulado e consumidor anterior omitindo o input com default 1. O wrapper passou em init e validate no Terraform 1.6.6. O artefato de CI foi validado pelos 19 casos obrigatórios e pelo digest. A acumulação RUN + BUILD prevê **v1.1.0 em simulação**. O #17 ainda propõe v1.0.1.

A preparação do cenário `nondefault` revelou que o Terraform recebia o diretório padrão capturado na importação do executor. O consumidor com overlay de peso 2 era copiado para um workspace temporário separado. A regressão reproduziu a divergência de `cwd` offline. O [PR #18](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/18) corrige uma linha para encaminhar o diretório ativo e adiciona o teste de regressão. Head `ed45d2edd873ad2ffecbf261a3e42ab75931b97b`, árvore `b47b68dd49d722064b5e9a343094cf6b0c594d2a`, base `dd5b528afeba5d683391c3b3bce120d01c936602`. O teste passou após a correção. Terraform 1.17.3 também concluiu init e validate por Git remoto no diretório temporário e confirmou peso 2 no plano com mocks.

**Próximo checkpoint.** Autorizar o squash técnico do #18. Com a nova base protegida, regenerar a identidade do BUILD e solicitar C2.2 para Greenfield padrão, Brownfield com default 1 e Greenfield separado com peso 2 verificado na API ECS. A certificação AWS e o merge do BUILD permanecem pendentes. C3 e C4 seguem separados.

[Contexto da leitura pelo PAT e autorização C2.1](c2-1-run-ecs.md)
