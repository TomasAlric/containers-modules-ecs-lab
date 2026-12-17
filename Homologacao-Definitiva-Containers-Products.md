# Containers Products · Homologação definitiva da v1.1.0

**17 de dezembro de 2026 · PASS no escopo do laboratório.** O laboratório exercitou certificação Terraform pré-merge, uma única proposta acumulativa, publicação protegida e consumo de tags oficiais. O escopo real de infraestrutura foi um cluster ECS vazio por vez em `us-east-1`. O piloto corporativo ainda precisa comprovar as integrações existentes, recuperação no ambiente de destino, runtime e comportamento sob uma carga representativa.

A [v1.1.0 publicada](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.1.0) é Latest. A `v1.0.0` permanece íntegra e a `v1.0.1` existiu somente como proposta. A publicação e o consumo externo têm evidências separadas.

## Jornada homologada

```mermaid
flowchart TD
    RUN["PR #7 · RUN · PATCH"] --> CI["Contratos e certificação individual"]
    BUILD["PR #8 · BUILD · MINOR"] --> CI
    CI --> R["C2.1 · squash protegido do RUN"]
    R --> RP1["Release PR #17 propõe v1.0.1"]
    RP1 --> B["C2.2 · revisão do BUILD na nova base e squash protegido"]
    B --> RP2["Mesmo #17 propõe v1.1.0"]
    RP2 --> C3["C3 · certificação AWS da árvore acumulada"]
    C3 --> C4["Owner autoriza C4"]
    C4 --> M["Squash protegido do Release PR"]
    M --> G["Dispatch supervisionado revalida árvore e prova"]
    G --> P["Release e tag oficial v1.1.0"]
    P --> X["Consumidor externo por tags · Greenfield e Brownfield"]
    X --> F["Idempotência, teardown e inventário final"]
```

| Marco | Resultado e referência |
| --- | --- |
| Abertura dos PRs funcionais | [#7 RUN](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7) às 07:35:13 UTC e [#8 BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8) às 07:35:17 UTC de 16/12. Revisões sincronizadas e então certificadas em sequência sobre a base efetivamente integrada. |
| C2.1 · RUN | Rejeição de chave de tag com comprimento zero, preservando as compostas só por espaços. Greenfield e Brownfield passaram. O upgrade foi no-op sem apply artificial. Squash `dd5b528afeba5d683391c3b3bce120d01c936602` às 15:32:09 UTC de 17/12. [Certificação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50087983052) · [Detalhes](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/docs/experimentos/c2-1-run-release-pr.md) |
| Primeira proposta | Release Please 17.6.0 abriu o [#17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17) às 15:32:35 UTC, propondo `v1.0.1`. `v1.0.0` continuou oficial. [Reconciliação PATCH](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089527433) |
| C2.2 · BUILD | Input opcional `fargate_weight` com padrão 1 e output correspondente. O cliente anterior omitiu o input e o upgrade adicionou apenas o output. A API confirmou peso 2 em Greenfield separado, com teardown. Squash `6710569246ab37721207a239a5e5e5a8a490ff95` às 16:17:33 UTC. [Certificação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50096768626) |
| Proposta acumulada | Mesmo #17 passou a `v1.1.0`. Changelog e manifest incluíram RUN e BUILD. #9 e #12 permaneceram fora do lote. [Reconciliação MINOR](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50098909947) |
| C3 · Árvore acumulada | Greenfield 119 s e Brownfield 149 s, ambos com idempotência e cleanup. Upgrade com zero operações de infraestrutura, somente output `fargate_weight = 1`. Mesmo plano binário, lineage, ARN e três IDs. [Certificação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50102481605) · [Comentário atualizado](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17#issuecomment-7811119369) |
| C4 · Squash e publicação | Squash protegido às 16:56:24 UTC. Release publicada às 16:57:37 UTC após dispatch autorizado. Notas iguais ao changelog de RUN e BUILD. [Release](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.1.0) · [Publicação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107344074) |

Os comentários de [RUN](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711), [BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) e [Release PR](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17#issuecomment-7811119369) mostram os efeitos e os limites da tentativa corrente. Os dois ciclos individuais complementam a certificação acumulada da árvore separada.

## C4 · Publicação e consumo externo

| Referência | Valor conferido |
| --- | --- |
| Base C3 | `6710569246ab37721207a239a5e5e5a8a490ff95` |
| Head certificado | `66392aefb955bb7d7ca0f85c90b674c3922ba13b` |
| Merge de teste | `242377d7268218c5a47cb1fc3e5d35b17c00e72a` |
| Ticket C3 | `c356cef57f7d6be21ebd8094df91c46e3985fb74db3fd79c8657882fd496d0bf` |
| Árvore certificada e publicada | `13640ea59ef1ec4fbf4bb66866810e0e85f266d6` |
| Commit do squash e alvo da tag | `835f175c9cb25b853ba201ef8dc38c3756dfb2e7` |
| Objeto da tag anotada | `8baf1b4e5ef70de1e8d55fb3b098503a0d8e1eca` |
| Release `v1.1.0` e certificado | Release ID `486720898`, certificado asset ID `896833001`, SHA-256 `e889e40301c28ddba6b85f79b459fed569b5d49000e23a713212dcceb6a84592` |
| Evidência C3 vinculada | Run `50102481605`, tentativa `1`, artefato `17138891868`, SHA-256 `51f629a104eb11424055e3e52473a83d58fbe91c6ea354173eb22570ea2f03c2` |
| Referência técnica de candidata | `v1.1.0-rc.pr17.66392aefb955.b6710569246ab.m242377d72682` aponta para o head certificado e ficou sem GitHub Release própria |
| Release anterior preservada | `v1.0.0`, release ID `484407490`, commit `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` |

O manifesto publicado contém `1.1.0`. A verificação independente refez o digest que vincula certificado, título e notas à tag anotada. Uma nova execução com as mesmas coordenadas e autorização validou a idempotência do writer. Permaneceram idênticos o ID e a data de publicação, as notas, a tag oficial, a referência de candidata, o certificado e seu digest. Permaneceram duas releases oficiais e nenhuma proposta de release aberta. [Reexecução de publicação](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107738274)

### Consumo das tags e inventário final

**PASS na AWS em `us-east-1`.** O [workflow de consumo 50108069082, tentativa 1](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50108069082/attempts/1), executou no squash publicado. O consumidor de exemplo usou a origem Git remota e as refs oficiais. A instalação limpa resolveu `v1.1.0`. O upgrade instalou `v1.0.0` e trocou a referência para `v1.1.0`, com HCL, inputs e lockfile preservados. O executor conferiu cada tag remota, commit e árvore instalados. No teardown, usou o commit já verificado para aquela versão.

| Cenário | Resultado | Operações do plano |
| --- | --- | --- |
| Greenfield `v1.1.0` | Cluster vazio ACTIVE, FARGATE base 0, peso 1, convergência e cleanup | 3 criações de objetos gerenciados, zero atualização, substituição ou exclusão no plano de instalação |
| Brownfield `v1.0.0` → `v1.1.0` | Padrão 1 antes e depois. ARN, lineage e três IDs preservados. Serial 82 → 83 | Criação apenas do output `fargate_weight`. Zero criações, atualizações, substituições ou exclusões de recursos no upgrade |

A análise e o apply do upgrade usaram o mesmo binário com SHA-256 `20d7f4b25e199a19f5137e6e8731e3be570ae77c9b48eac0c0683735b5425e47`. Os logs vinculam cinco planos e applies, incluindo os dois teardowns. A prova do consumo está nos logs da tentativa hospedada e nas verificações do checkout e da API. O certificado anexado à release comprova C3, a execução anterior sobre a árvore acumulada.

O inventário independente depois da execução confirmou `INACTIVE` em `us-east-1` e `sa-east-1`, zero workloads e recursos gerenciados, mesmo lineage, serial 84 e nenhum lock ativo. O prefixo consultado continha 84 versões de state e 706.125 bytes de objetos versionados. Bucket de state, identidades de certificação e release e configuração de credenciais existentes foram preservados. Uma conferência após o consumo encontrou as mesmas releases, tags, certificado e digests da publicação.

## Duração no GitHub Actions

Tempo de parede é criação até conclusão. Tempo de runner soma a duração de cada job executado, incluindo jobs paralelos. A tabela cobre a sequência principal e as verificações associadas. Os cenários têm escopos distintos e a soma do runner mede uso do pipeline, sem conversão em custo financeiro ou tempo humano.

| Execução | Parede | Runner |
| --- | ---: | ---: |
| [Greenfield da estável após a correção](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081211836) | 188 s | 175 s |
| [Identidade e leitura do artefato](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50085788787) | 31 s | 17 s |
| [C2.1 · RUN](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50087983052) | 323 s | 319 s |
| [Reconciliação PATCH](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089527433) | 28 s | 23 s |
| [C2.2 · BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50096768626) | 481 s | 475 s |
| [Reconciliação MINOR](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50098909947) | 26 s | 21 s |
| [Contratos C3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491534) | 33 s | 30 s |
| [Matriz offline C3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491412) | 121 s | 140 s |
| [C3 · Árvore acumulada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50102481605) | 310 s | 299 s |
| [Comentário C3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50103611562) | 47 s | 40 s |
| [Reconciliação automática pós-squash bloqueada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107270087) | 25 s | 19 s |
| [C4 · Publicação supervisionada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107344074) | 60 s | 48 s |
| [Replay idempotente](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107738274) | 37 s | 27 s |
| [Consumo externo real pelas tags](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50108069082) | 344 s | 333 s (23 offline, 310 AWS) |

## Falhas observadas e correções

| Ocorrência | Correção e evidência |
| --- | --- |
| Terraform 1.6.6 descobriu testes modernos durante init e rejeitou `mock_provider`. | A validação legada passou a isolar a descoberta de testes e preservou configuração e lock do wrapper. [Tentativa inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50045081348) · [Matriz C3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491412) |
| Teardown do primeiro Greenfield regional bloqueou em checks de variável não avaliados no destroy. | A recuperação independente esvaziou o ambiente. [#15](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/15) distinguiu a ausência de avaliação em escopo permitido das falhas reais, mantendo identidade, região, allowlist e digest. [Falha original](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069833120) · [Reteste](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081211836) |
| O cenário de peso 2 apontava o Terraform para o diretório padrão. | [#18](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/18) passou a usar o workspace temporário ativo. A regressão offline e o [Greenfield real de peso 2](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50096768626) confirmaram o encaminhamento correto. |
| No Release PR, a API do GitHub e o primeiro run de contratos ficaram com a base anterior. | Reafirmar a base e avançar a branch com a mesma árvore preservou as notas e o PR. O gate aceitou os novos contratos sobre a base efetiva. [Evidência descartada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099014501) · [CI válido](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491534) |
| A reconciliação automática pós-squash terminou com falha no preflight, pois o manifest já indicava `1.1.0` e a tag ainda não existia. | A barreira impediu publicação no push. O dispatch C4 autorizado publicou após verificar a árvore e a evidência. O replay verificou os objetos existentes. A apresentação dessa espera como status explícito fica para melhoria futura, com a guarda intacta. [Preflight](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107270087) · [Dispatch](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107344074) |

## Executor tradicional e consumidor dinâmico

| Aspecto | Source literal no consumidor | Source dinâmico homologado |
| --- | --- | --- |
| Troca da revisão | Edita o HCL que contém a ref Git | Troca apenas a variável constante que resolve a ref Git |
| Compatibilidade | Caminho legado aplicável aos consumidores e às ferramentas antigas já suportadas | Depende do Terraform no consumidor de teste. O wrapper conserva sua validação legada independente |
| Controles de aplicação | O executor continua responsável por plano salvo e aprovação | O mesmo executor conserva validação de origem e checkout, identidade, digest, apply, idempotência e cleanup |
| Limites | Exige cuidado ao distinguir alterações acidentais de HCL do upgrade | Adequado para o upgrade em que HCL e contrato permanecem válidos. Mudança de contrato ou migração exige tratamento próprio |
| Evidência comparativa | Três pares de preparação, init e validate | Três pares com zero reescrita de HCL. Os ciclos reais do laboratório já usavam source dinâmico |

O controle comparável mediu **1 → 0 reescrita de HCL por troca de referência**. A continuidade do state e o apply do plano binário pertencem ao executor. A prova AWS mostra a compatibilidade no consumidor ensaiado e no perímetro ECS vazio. [Protocolo e amostras](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/ganhos.md)

## Terraform moderno e source dinâmico

A avaliação inicial em dois repositórios sintéticos verificou os binários oficiais de Terraform 1.6.6 e 1.17.3. Os contratos passaram em ambas as versões, com 18/18 no módulo ECS e 19/19 no framework. As fixtures de mock do AWS Provider 6.64.0 executaram plan, apply e teardown sem tráfego IP. Detectaram três mutações de IMDSv2, EBS e Spot. A validação do JUnit conferiu os casos aprovados e a presença de `failure`, `error` e `skipped`. A extensão posterior no laboratório exercitou AWS e Time simulados, 19 casos JUnit obrigatórios em seis XMLs e init/validate do wrapper com Terraform 1.6.6. A descoberta automática da suíte de testes moderna bloqueou o primeiro init em 1.6.6. O check legado passou após limitar a descoberta de testes. [Fixtures ECS][modern-mock] · [Matriz do laboratório][tf-matrix] · [Checks da revisão C3][c3-contracts] · [Avaliação offline C3][c3-offline]

| Prova de source dinâmico | Revisões e cenário | Resultado |
| --- | --- | --- |
| Controle sintético | ECS `afb280745bc423bc07b5032e0f936b983d430fe3` → `7e2c444168a12fe3a18e28c1f24d67f2723828af`, arquivos Terraform iguais | Troca exclusiva da ref em no-op e recuperação de SHA inválido. As duas atualizações após mudar capacidade pertencem ao controle de inputs. [Run][framework-first] |
| Mudança funcional sintética | ECS `1c1b16f8d3a75f46632a154a2abda26022aa6b1e` → `65cf32dc21790f16a023fcfdf5f31845f2aa39c2`. Somente `ecs_ref` mudou, com capacidade desejada 2 e demais inputs fixos | Uma atualização in-place de `terraform_data.node_group`. A janela de manutenção passou de ausente ao default `sun:03:00-sun:04:00`. Mesmos cinco endereços e IDs e mesmo lineage. Apply do plano aprovado, idempotência e cleanup passaram. O executor Day 0/Day 2 confirmou o mesmo efeito no cenário padrão em 1.6.6 e 1.17.3. [Diff][functional-diff] · [Run][framework-functional] |
| Mudança funcional no laboratório AWS | Laboratório `929b617610c5e26c48e528261be146e191dfdf71` → `006447af7583bbc0995f80a577dd77f9f6cdc797`. Só mudou a ref, com código consumidor, inputs, lockfile e backend iguais | Um update in-place da tag de produto do cluster, três IDs e lineage preservados, serial 24 → 25 e cleanup no serial 26. A API confirmou a nova tag. O plano salvo inspecionado e aplicado tem SHA-256 `79aa9b294c4c345ba8ead5d4f79b47c708101a0f2ba0272439d67b4623b763c5`. [Run][live-version] · [Registro][live-version-doc] |
| Regressões dos PRs e acumulado | #7, #8 e Release PR #17 em C2/C3, com a origem oficial `v1.0.0` e consumidor anterior | #7 produziu no-op. #8 e #17 adicionaram somente o output `fargate_weight = 1`, com zero operações de recursos no upgrade. O peso 2 foi verificado separadamente pela API no Greenfield de #8. [C2.1][c21] · [C2.2][c22] · [C3][c3] |

Os Tree SHAs instalados na prova funcional sintética foram `887d931123bcdd1975991240d53a9df9fab61e8b` e `d0d061ea6408b2f65564937ff20658af8f7e8fcc`. No run hospedado, o SHA-256 do binário aprovado e aplicado foi `1218cf87d57bf763873031d67cbac71ad958c03414eaee78096514deaa7baaee`. O JSON inspecionado teve SHA-256 `3ad09a34b29b715ea8b94e73d54415059b8de814780dfa2ae418e911c545f7e6`. O executor do laboratório e o cenário sintético verificam a origem, o checkout e a continuidade do state. Os estados de cada execução são independentes. [Run funcional e artefatos][framework-functional] · [Implementação reutilizável][dynamic-example]

A variável constante para source dinâmico exige Terraform 1.15 ou superior no consumidor de teste. O laboratório preserva a compatibilidade 1.6.6 do wrapper e executa o consumidor dinâmico em 1.17.3. A fixture de validação cruzada passou em 1.17.3 e encontrou a incompatibilidade de sintaxe em 1.6.6. A precondition equivalente passou em ambas. Nos testes com State Key houve dez runs aprovados, dois erros intencionais e dois skips. O apply parcial manteve a limpeza de seis objetos. No contraexemplo, um apply com novo valor executou efeito diferente do plan anterior. Backend por run e retenção permaneceram fora das capacidades estáveis verificadas. [State Key][state-key-example] · [Run][framework-first] · [Mínimos e limites][tf-matrix]

## Medições comparáveis

Os números abaixo usam três denominadores separados. Tempo de runner soma jobs efetivamente executados. Tempo de parede mede o intervalo real do run. Fila, espera pelo owner, revisão humana e faturamento exigem medições próprias.

| Comparação | Base | Experimento | Escopo da medida |
| --- | --- | --- | --- |
| Reescrita de HCL por troca de módulo | Source literal, 1 arquivo | Source dinâmico, 0 arquivos | Três pares alternados, uma referência efetivamente mudou nos dois modos. O laboratório já usava source dinâmico e o ganho incremental nesse fluxo foi zero. [Amostras][source-pairs] |
| Preparação, init e validate do novo SHA | Literal, 4,237 / 4,457 / 5,272 s | Dinâmico, 4,090 / 4,218 / 5,166 s | Mínimo, mediana e máximo por modo, N=3, mesmas versões e locks, sem apply comparável. Diferença entre medianas de 0,239 s. [Protocolo][measurement-protocol] |
| Replay do preview em macOS | Full, mediana 86,402 s | Fast, mediana 63,686 s | Três pares incluídos, dois PRs com três eventos cada, escritas em memória. A primeira síntese passou de 27,793 s para 28,875 s. [Dados][preview-samples] |
| Replay do preview no Actions | Full, 73 s de runner, síntese em 21,598 s | Fast, 62 s de runner, síntese em 24,837 s | Um par hospedado, primeira síntese medida em memória. A queda de 11 s no runner tem alcance indicativo. [Runs][preview-run] |
| Qualidade da síntese do PR | 7/8 respostas explícitas | 8/8 respostas explícitas | Mesmos dois sucessos certificados na rodada anterior, rubrica de oito campos. A contagem anterior de 1/6 → 5/6 foi pré-AWS, com outra rubrica. [Comparação editorial][comment-assessment] |
| Custo observado do piloto anterior | 325 s RUN e 311 s BUILD nos jobs AWS | 834 s de runner com dois jobs AWS e quatro reconciliações | Janela anterior em sa-east-1, 746 s do primeiro despacho ao último comentário. C2/C3 em us-east-1 incluem perfis e eventos distintos. [Tempos históricos][impact-matrix] |
| Defeitos antes do merge | Cinco mutações de controle introduzidas | Cinco detectadas, uma em PR real | Peso indevido caiu no plano mock. Replacement e três desvios JUnit foram negativos automatizados. Seis verificações de PR válidos passaram no check observado. Sem amostra para estimar falhas em produção. [Matriz original][premerge-matrix] |

### Paralelismo do Terraform Test

Cada linha representa cinco amostras por ambiente, com oito runs independentes simulando espera de I/O local. Os tempos são medianas em segundos e o RSS em KiB é a mediana do pico do processo de teste. O paralelismo da amostra é de runs. O parâmetro de operações dentro do grafo de plan/apply é outro controle.

| Terraform / runs | Init local | Teste local | RSS local | Init Actions | Teste Actions | RSS Actions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.6.6 / 1 | 0,027 | 3,058 | 58.704 | 0,031 | 2,949 | 61.752 |
| 1.17.3 / 1 | 0,028 | 3,030 | 75.520 | 0,032 | 2,934 | 84.816 |
| 1.17.3 / 2 | 0,030 | 1,530 | 76.688 | 0,032 | 1,499 | 87.248 |
| 1.17.3 / 4 | 0,027 | 0,781 | 78.544 | 0,032 | 0,779 | 90.444 |
| 1.17.3 / 8 | 0,032 | 0,408 | 82.272 | 0,033 | 0,430 | 90.384 |

De 1 a 8 runs em 1.17.3, a fixture foi 7,42× mais rápida em macOS e 6,82× no Actions. O RSS mediano aumentou 8,9% e 6,6%. Na suíte de contrato ECS original, sempre sequencial, a mediana local foi de 0,093 s em 1.6.6 e 0,083 s em 1.17.3. A latência de API, disputa de lock, caching de provider, tempos de deploy e cargas reais seguem sem estimativa a partir desse benchmark. O cluster único do laboratório segue serializado entre ciclos e preserva os controles de exclusão mútua. [Benchmark e artefatos][modern-run] · [Protocolo de medição][measurement-protocol]

## Matriz consolidada de aceite

**PASS** indica prova no ambiente detalhado. **SIMULATED** identifica uma prova de controle executada com dados ou ambientes simulados. **PARTIAL** mantém explícito o componente em aberto. G48 e G49 usam evidências distintas do writer C4 e do workflow de consumo posterior.

### G01–G13 · consumidor e pré-merge

| ID | Estado | Evidência e alcance |
| --- | --- | --- |
| G01 | PARTIAL | Três pares iguais, ganho de reescrita medido e atualização real por source dinâmico com continuidade. O braço literal comparável cobre preparação/init/validate, sem apply AWS pareado. [Pares][source-pairs] · [Upgrade][live-version] |
| G02 | PASS | Consumidor anterior omitiu o input aditivo e manteve peso 1. Brownfield de #8 teve zero operações de recursos. [C2.2][c22] |
| G03 | PASS | Output novo, somente alteração de output e aplicação do plano salvo. [C2.2][c22] |
| G04 | PASS | Spot adicionado à associação, FARGATE preservado, serial 20 → 21 e cleanup. [Brownfield][live-spot] |
| G05 | PASS | Estratégia padrão inválida bloqueou o PR de controle e a revisão corrigida passou. [Falha][weight-block] · [Correção][weight-fix] |
| G06 | SIMULATED | Replacement bloqueado pela política do plano. [Testes][premerge-controls] |
| G07 | PASS | Inventário JUnit rejeitou suíte ausente, caso ausente e skip. [Testes][premerge-controls] |
| G08 | PASS | PR documental manteve SemVer NONE e comentário único. [Controle][docs-pr] |
| G09 | PASS | Prévia individual PATCH e MINOR separada da previsão do lote. As reconciliações atualizaram os comentários. [#7][run-comment] · [#8][build-comment] |
| G10 | PASS | Avanço da base invalidou evidência e tentativa atrasada. [Controle hospedado][base-invalidation] |
| G11 | SIMULATED | Duas variantes válidas isoladas e combinação inválida reconhecida pelo contrato negativo. [Testes][premerge-controls] |
| G12 | PASS | Candidatas #7 e #8 certificadas na AWS em C2 sob os tickets atuais. [C2.1][c21] · [C2.2][c22] |
| G13 | PASS | A previsão acumulada evoluiu para v1.1.0 no Release PR real após o segundo merge. A árvore foi certificada em C3. [Transição][c22] · [C3][c3] |

### G14–G30 · matriz HCL, plano e política

Os planos das mutações usam a fixture local e permanecem sem apply. A prova original registra a camada que detectou cada caso e as exceções de aplicação real. [Matriz versionada][impact-matrix] · [Workflow de avaliação][preview-run]

| ID | Estado | Evidência e alcance |
| --- | --- | --- |
| G14 | PASS | Input opcional aditivo, consumidor anterior planejou no-op. |
| G15 | PASS | Input obrigatório ausente foi rejeitado pelo Terraform. |
| G16 | PASS | Remoção de input usado rejeitou o antigo argumento. |
| G17 | PASS | Novo default produziu update em `input.label` com input omitido. |
| G18 | PASS | Restrição adicional rejeitou o valor anterior do consumidor de teste. |
| G19 | PASS | Novo output sem operação de recurso no JSON, também observado no [Brownfield real de #8][c22]. |
| G20 | PASS | Remoção de saída usada interrompeu o acesso direto do consumidor. |
| G21 | PASS | Mudança da expressão do label produziu update local com a mesma interface. |
| G22 | PASS | Alteração do gatilho classificou e bloqueou uma substituição planejada. |
| G23 | PASS | Exclusão planejada de recurso crítico foi bloqueada. |
| G24 | PASS | Comentário em HCL produziu plano sem operações. |
| G25 | PASS | Default e output passaram isolados e juntos produziram um update e um output. |
| G26 | PASS | Peso 2 e teto 1 passaram isolados. A combinação sintética foi rejeitada. |
| G27 | PARTIAL | PR docs-only dispensou AWS e executou o check obrigatório de contratos completo. |
| G28 | PASS | Valor `after_unknown` acionou revisão. |
| G29 | PASS | Expressão inédita produziu update local. Mock aceitou input opcional e output inéditos no consumidor anterior. |
| G30 | SIMULATED | Matriz original mudou a identidade em Git e invalidou o ticket antigo. O [controle hospedado anterior][base-invalidation] e G44 corroboram o comportamento ao avançar a base. |

### G31–G55 · jornada integrada

| ID | Estado | Evidência e alcance |
| --- | --- | --- |
| G31 | PASS | Identidade OIDC e acesso ao secret existente verificados. A credencial de release e o token do workflow leram o mesmo ZIP e conferiram o digest no ambiente hospedado. [Identidade][pat-read] |
| G32 | PASS | Jobs offline com leitura GitHub. Separação das roles e escopo analisados com as políticas efetivas em 21 cenários e 89 decisões. [C0/C1][c01] |
| G33 | SIMULATED | Controles negativos de identidade e falha de credencial sem fallback. [Aceite técnico][integrated-matrix] |
| G34 | PASS | Greenfield da estável completou instalação, idempotência e teardown hospedado após correção da guarda. A falha original e a recuperação ficaram registradas. [Reteste][greenfield-current] · [Falha original][greenfield-failed] |
| G35 | PASS | C2.1 confirmou a variante estreita de tags, com chave de comprimento zero rejeitada, espaços preservados e Brownfield padrão sem alterações. [C2.1][c21] |
| G36 | PASS | C2.2 verificou default 1 no consumidor anterior, output aditivo e peso 2 na API em Greenfield separado. [C2.2][c22] |
| G37 | PASS | Classificador e renderer trataram alteração inédita e regras de plano offline. A autorização de AWS é independente. [Matriz integrada][integrated-matrix] |
| G38 | PASS | Terraform 1.17.3, mocks AWS/Time, negativos, override e inventário JUnit. Wrapper 1.6.6 passou em init/validate isolado. [CI][c3-contracts] · [Avaliação offline][c3-offline] |
| G39 | PASS | Origem e lock verificados. Greenfield por tag da estável e Brownfields por SHA preservaram configuração, identidade e lineage nas revisões aplicáveis. [Greenfield][greenfield-current] · [C2.1][c21] · [C2.2][c22] · [C3][c3] |
| G40 | PASS | Comentários gerenciados conservaram os IDs em #7, #8 e #17 e passaram a apresentar o resultado autenticado da revisão atual. [#7][run-comment] · [#8][build-comment] · [#17][release-comment] |
| G41 | PASS | Após o merge de #7, Release Please criou o #17 propondo v1.0.1. A publicação oficial seguiu em v1.0.0 nesse checkpoint. [Reconciliação][patch-proposal] |
| G42 | PASS | #8 foi revalidado sobre a nova base e integrado. A mesma proposta #17 evoluiu para v1.1.0 sem release intermediária. [Reconciliação][minor-proposal] |
| G43 | PASS | Manifesto e changelog refletiram somente as mudanças selecionadas. O run C3 certificou a árvore acumulada observada. [Registro][c22-doc] · [C3][c3] |
| G44 | PASS | Mudanças de base e head invalidaram a evidência anterior. O check capturado com base antiga foi descartado e substituído pelo evento da base atual. [Registro][c22-doc] · [CI atual][c3-contracts] |
| G45 | SIMULATED | Combinação inválida, operações críticas e evidência ausente barradas pelos testes offline. [Aceite técnico][integrated-matrix] |
| G46 | PASS | Árvore efetiva do Release PR certificada em C3, com head, base, tentativa e artefatos vinculados. [C3][c3] |
| G47 | PASS | O #17 permaneceu aberto e certificado entre C3 e a decisão específica de C4. `v1.0.0` permaneceu Latest até o dispatch autorizado. [C3][c3] · [#17](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17) |
| G48 | PASS | Squash autorizado com árvore igual à C3. Writer supervisionado publicou exclusivamente `v1.1.0` e vinculou a certificação. [C4](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107344074) · [Release](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.1.0) |
| G49 | PASS | AWS Greenfield e Brownfield com as tags oficiais, preservação de identidade e cleanup. [Consumo](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50108069082) |
| G50 | PASS | Fixture de recuperação e replay hospedado da mesma publicação. Mesmos IDs, tags, certificado e digests, sem duplicações. [Aceite técnico][integrated-matrix] · [Replay](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107738274) |
| G51 | SIMULATED | Próximo PATCH e docs-only exercitados pelo Release Please em fixture. [Aceite técnico][integrated-matrix] |
| G52 | PARTIAL | Benchmarks e observações de runner registrados. Espera pelo owner, trabalho humano, satisfação de revisor independente e faturamento permanecem sem medição. [Protocolo][measurement-protocol] |
| G53 | PASS | Inventários independentes depois de C3 e do consumo C4 confirmaram os clusters inativos nas duas regiões, state vazio e lock ausente. [C3 versionado][c3-doc] · [Teardown](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50108069082/job/154497726003) |
| G54 | PASS | Proposta V2, critérios de piloto, evidências e reprodução estão versionados. [Guia de adoção][pilot-guide] |
| G55 | PASS | Dossiê, tentativa e artefatos rastreáveis. Publicação somente da versão autorizada, sem mudança administrativa em C4. Inventário final sem resíduo ativo. [C3 versionado][c3-doc] · [Certificado publicado](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.1.0) |

## Decisões e proposta de evolução V2

| Decisão | Capacidade | Condição de adoção |
| --- | --- | --- |
| **ADOPT** | Mock Providers, Mock Resources e Data Sources | Isolar as configurações de provider e fixar versões. Usar valores compatíveis com o schema. Separar o timing de plan e apply quando necessário. |
| **ADOPT** | Testes negativos e JUnit nativo | Conferir caso e diagnóstico esperados. O gate de contratos verifica inventário, resultados e presença de todos os casos obrigatórios. |
| **ADOPT** | Modelagem das evidências e aprovação humana | Separar instalação, atualização de recursos, mudanças só de output e destruição. Exibir efeito, cobertura e próxima ação no comentário, com trilha de execução vinculada à revisão. |
| **EVALUATE** | Source dinâmico em consumidores representativos | Prova funcional aprovada. Pilotar com os consumidores e ferramentas HCL da organização. Preservar a versão mínima do módulo separada da CLI de teste. |
| **EVALUATE** | Paralelismo, validação entre variáveis e State Key auxiliar | Usar suites representativas para capacidade de runner, memória e dependências. Usar preconditions nos consumidores 1.6.6. Limitar State Key a sequências auxiliares onde identidade e teardown são observáveis. |
| **EVALUATE** | Classificação HCL, resumo determinístico, gate acumulativo e locking em outros ambientes | O piloto demonstra o fluxo no laboratório. Reusar identidade, ferramentas, regras, backend e autorização do ambiente de destino. Validar falhas de acesso, cancelamento, lock e recuperação no contexto desse ambiente. |
| **KEEP LEGACY** | Day 0/Day 2, política v4, executor CLI, aprovação e apply do mesmo binário, state e cleanup | Preservar verificações de origem, lineage, identidade, idempotência, locking e recuperação. Um apply novo em Terraform Test tem semântica distinta do apply do binário inspecionado. |
| **DEFERRED** | Enforcement de Terraform Policy, gate adicional obrigatório, publicação autônoma e rollout geral | Os testes locais da política passaram. O plugin reportou falta de entitlement no plan e o script tratou a avaliação ausente como bloqueio. O piloto mantém publicação supervisionada. |
| **NOT APPLICABLE** | Disponibilidade, desempenho ou comportamento de workloads | O ciclo real usou cluster vazio. São necessárias aplicações e tráfego representativos para medir esses itens. |

A V2 fixa a CLI moderna em um ambiente controlado, preserva o mínimo dos consumidores e adota evidência estrita dos contratos. O PR apresenta contrato, impacto, cobertura e próxima decisão. O executor confiável vincula o plano aprovado à árvore e à tentativa, preserva state e aplica o próprio binário validado. O owner mantém decisões explícitas para seleção, autorização de certificação e publicação. Expandir após um piloto brownfield representativo com um caso de mudança funcional, um caso de não convergência e recuperação independente. [Guia de piloto][pilot-guide] · [Matriz de Terraform][tf-matrix]

## Próximo passo corporativo

1. **Centralizar contratos e evidências.** Pilotar reusable workflows para Terraform 1.17 com versão fixa. Testar separadamente as versões suportadas pelos consumidores. Aplicar mocks, negativos, inventário JUnit e apresentação determinística. Manter execução de PR, identidade de certificação e writer de release em contextos separados.
2. **Pilotar Greenfield e Brownfield.** Usar source dinâmico quando HCL e contrato puderem ser preservados. Seguir o executor existente para migrações que exijam mudança de configuração. Reusar backend, locking, state, identidade, autorização, limpeza e retenção aprovados no ambiente. O lock nativo S3 do laboratório permanece um detalhe da implementação local.
3. **Demonstrar runtime e recuperação no piloto.** Integrar as esteiras e controles corporativos existentes, validar workloads representativos quando autorizados, exercitar falhas e confirmar a recuperação independente com os responsáveis. A validação de ECS vazio cobre controle e lifecycle do cluster no laboratório.
4. **Certificar PR individual e árvore acumulada.** Adotar o comentário com efeitos e evidências para revisão de CODEOWNERS conforme regra do repositório. Release Please prepara a proposta acumulada após merges funcionais, e o comitê decide quando publicar. Revalidar a árvore na transição para o writer.
5. **Preservar a distinção de publicação.** O laboratório comprovou merge autorizado seguido de dispatch supervisionado. A publicação automática depois do merge é uma etapa futura. Sua adoção depende de comportamento equivalente das guardas, da recuperação e da aprovação corporativa.

[modern-mock]: https://github.com/TomasAlric/abc-modules-ecs-cluster/tree/38219374666597aa309f949b3c6b493dd6bdc90e/experiments/modern-testing
[tf-matrix]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/docs/terraform-1.17.md
[modern-run]: https://github.com/TomasAlric/abc-modules-ecs-cluster/actions/runs/49531194995
[framework-first]: https://github.com/TomasAlric/terraform-module-release-please-poc/actions/runs/49530500919
[framework-functional]: https://github.com/TomasAlric/terraform-module-release-please-poc/actions/runs/49534531253
[functional-diff]: https://github.com/TomasAlric/abc-modules-ecs-cluster/compare/1c1b16f8d3a75f46632a154a2abda26022aa6b1e...65cf32dc21790f16a023fcfdf5f31845f2aa39c2
[dynamic-example]: https://github.com/TomasAlric/terraform-module-release-please-poc/tree/22e0387f7f93f841b15a8e0e9fd9b5ba8bd0888f/experiments/dynamic-source
[state-key-example]: https://github.com/TomasAlric/terraform-module-release-please-poc/tree/8cb264536f61efbaa8be73a34b1922eda43ee14a/validation/modern-testing/state-key
[live-version]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49736446604
[live-version-doc]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/3a3f9251c99367f56ef812df137b9bd47769a8c1/docs/certificacao-ecs.md
[live-spot]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49735827238
[source-pairs]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/pares.csv
[measurement-protocol]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/ganhos.md
[preview-samples]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/docs/experimentos/preview-ecs.csv
[preview-run]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49803960881
[comment-assessment]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/docs/experimentos/comentarios-ecs.md
[premerge-matrix]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/Certificacao-Pre-Merge-ECS.md
[impact-matrix]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/Certificacao-ECS-Infraestrutura.md
[integrated-matrix]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/Homologacao-Integrada-ECS.md
[premerge-controls]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745843204
[weight-block]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742595650
[weight-fix]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742736023
[docs-pr]: https://github.com/TomasAlric/containers-modules-ecs-lab/pull/9#issuecomment-7762941243
[base-invalidation]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745809265
[run-comment]: https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711
[build-comment]: https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418
[release-comment]: https://github.com/TomasAlric/containers-modules-ecs-lab/pull/17#issuecomment-7811119369
[patch-proposal]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50089527433
[minor-proposal]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50098909947
[c01]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/docs/experimentos/c0-c1-ecs.md
[pat-read]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50085788787
[greenfield-current]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50081211836
[greenfield-failed]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50069833120
[c21]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50087983052
[c22]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50096768626
[c22-doc]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/docs/experimentos/c2-2-build-release-pr.md
[c3]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50102481605
[c3-contracts]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491534
[c3-offline]: https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50099491412
[c3-doc]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/docs/experimentos/c3-release-v1.1.0.md
[pilot-guide]: https://github.com/TomasAlric/containers-modules-ecs-lab/blob/df4f5b3379a791a2e54df1c40bc91f7d332439d6/docs/piloto-adr-004-v2.md
