# Containers Products · leitura pelo PAT e preparação do C2.1

**17/12/2026 · PASS na integração técnica e na leitura de artefato. C2.1 aguarda autorização para certificar o RUN.** A única versão estável continua sendo v1.0.0. A main ficou em `1cf6b55a5e0925c1d45ca85266a12ec5ed24f1a9`, árvore `84688e6e6e7c863bc34a19759e4c3b7643784605`.

## Integração do #16 e prova hospedada de leitura

O squash do [PR #16](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/16) integrou o head autorizado `fef2dd34c37408700978d751725a991b1d962ab4` sobre `bc23d2e292dde4e4fa7db1872af2c9fee6d4658e`, com os três checks aprovados e sem bypass. A **main protegida**, o Environment `release` restrito à main e o caminho de publicação supervisionada foram conferidos. O squash técnico foi `chore: verify artifact access with the existing release identity`. A [reconciliação automática](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50085731808) terminou com sucesso. Nenhuma branch de release, Release PR ou tag nova apareceu.

O [run de identidade 50085788787](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50085788787), tentativa 1, comprovou assunção da role OIDC, identidade no GitHub e download do mesmo ZIP no preflight com `GITHUB_TOKEN` e no job protegido com o Fine-grained PAT do Secrets Manager. Ambas as leituras validaram o SHA-256 `fc18e0e323dc41a7149279daa930fa897680ad7a707034491187d0603b94134d`. O artefato JUnit `17129391582` de 2.505 bytes pertence ao [CI da main 50081066613](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081066613). O teste comprova que a credencial existente lê o ZIP. Nenhuma permissão de escrita foi concedida ou testada e o teste não envolveu publicação.

O diff preservou executor, consumidor, wrapper, configuração AWS e lockfile. O [Greenfield completo da v1.0.0](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081211836) segue como evidência do provisionamento, idempotência e cleanup automático do cluster vazio em us-east-1. A [falha de teardown anterior](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069833120) continua registrada com a respectiva recuperação. Nenhum ciclo ECS foi executado nesta etapa. [Registro do ciclo anterior](c2-ecs.md).

## C2.1 · RUN · PATCH v1.0.1

A candidata rejeita chaves de comprimento zero e preserva chaves só com espaços e valores vazios. Os oito contratos offline passaram no SHA atual. As duas negativas de chave vazia foram rejeitadas sem operações parciais no plano. A inspeção conferiu que o HCL esperado difere da main apenas pela validação estreita. A estável e a candidata foram verificadas por Git remoto em `init` e `validate`, com HCL, lockfile e upstream iguais. O Release Please mostrou **NONE** para o acumulado da main e **PATCH v1.0.1** para a previsão do RUN.

| Identidade | Valor |
|---|---|
| PR | [#7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7) |
| Base e política | `1cf6b55a5e0925c1d45ca85266a12ec5ed24f1a9` · `84688e6e6e7c863bc34a19759e4c3b7643784605` |
| Head | `71563778b9ab88aaa9b5c660f117cb09d97c4bb1` |
| Árvore | `0cc378a1617cf93a44d68a727389595005887b77` |
| Merge de teste | `06a24ce03ad29dc3fc45d6588ca13eb8ab11bf5b` |
| Estável | v1.0.0 · `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` |
| Ticket | `d9b32596b163f53193f7a6b23ed528b2724d7e9953dce8093cd2c96cd82fe45a` |
| Contratos | [50086130288](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50086130288) · tentativa 1 · seis XMLs e 19 casos conferidos |
| Artefato | `17131527503` · `sha256:15a64da3d4eba357a7b8f31f8947c92e57f1c75fa05dfc7ba79837597cbeefa0` |
| Matriz e legado | PASS · [50086130797](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50086130797) |
| Comentário | [ID 7762929711, mesma autoria e marcador](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) · a prova AWS anterior aparece invalidada |

**Escopo para autorização C2.1.** Despachar `candidate.yml` pela main para este head, árvore, base e ticket, no modo `standard` em us-east-1. Certificar Greenfield e Brownfield com o consumidor existente, peso 1, idempotência e teardown. Após resultado aprovado e autorização de merge, conferir a criação real do Release PR propondo v1.0.1. A tag e release v1.0.0 devem permanecer oficiais.

**C2.2.** O [BUILD #8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) permanece no head `218f3e4082f3b80f60462915cfa228fc6f93853b`. Sincronizar e recertificar somente após integrar o RUN, para evitar repetição de ciclos AWS. O BUILD deve atualizar a mesma proposta para v1.1.0 após integração autorizada. Certificação da árvore acumulada e publicação continuam separadas em C3 e C4.
