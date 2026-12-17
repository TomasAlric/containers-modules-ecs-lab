
# Containers Products · homologação integrada ECS

**17 de dezembro de 2026 · checkpoint técnico**

O laboratório prepara a passagem de preview para Release PR acumulativo. A nova revisão separa a autorização de execução AWS, a inspeção do contrato, a política do plano e o writer. Os resultados de cluster vazio servem à certificação de infraestrutura. A compatibilidade de workloads e a adoção corporativa precisam de provas próprias.

## Para o comitê

- A estável oficial é v1.0.0. Main sem novo incremento publicado.
- #7 RUN rejeita chaves vazias e só com espaços. A alternativa preserva espaços e rejeita chaves de comprimento zero.
- #8 BUILD acrescenta input opcional e output. O consumidor anterior mantém o padrão 1.
- O lote hipotético RUN + BUILD prevê v1.1.0 se a classificação PATCH for ratificada.
- A integração técnica, a seleção, a certificação acumulada e a publicação passam por decisões separadas.
- A simulação não moveu tags nem alterou o inventário da AWS.
- Dossiê e comandos no guia de operação. Demonstração abaixo.

## Âncoras e escopo

| Objeto | Commit, árvore ou evidência |
|---|---|
| Main inicial | `6b6a35936a6f219280b82f1c191eabde0761d523` · `8f4a733b0f7d5c3c7195fb38cab69d0c4bb28c9b` |
| Estável v1.0.0 | `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` · `41392933a240fb7c72053cf976d514626ba4124d` |
| RUN #7 | `71d73daa3637a745ad475c140b7364b434f11df1` · `788fdced337a7864e4b18bb4c8de68c45b8eae4d` |
| BUILD #8 | `35b0fb32fb29c93a8647e939ad3f40259d630e4a` · `a1558c1ca00407148d716635b8b9f9f05f92ef5e` |
| #13 original | `9fa28ba824d10920f7b5e6e5823e40343db25f18` · `3295873fbe9f8551dee83d1aed98e3f4f03c0366` |
| Kit release | `8a804bd3ac83b182ffa04fc38e35b5cb58dfbc39` · Release Please 17.6.0 |
| Referências revisadas · somente leitura | Framework main `ff9f5a8092302751a35a130dddd0365eea36bcd0`, testes modernos `c37620bd5ebe5491faa8dc05a27808fb13e5d472`. Módulo ECS main `7e2c444168a12fe3a18e28c1f24d67f2723828af`, evolução `5aba7431fd1f3a89a6a51bf966a1a0d116844804`, testes modernos `f6ddc288ab53a1162a9e694e0e009bdfc3781695`. |

A main protege `contracts` da integração 15368, exige branch atualizada, squash e conversas resolvidas. O ruleset tem zero atores de bypass. Ambiente `release` limitado à main. [Histórico #13](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/13) · [Evidências anteriores](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/Certificacao-ECS-Infraestrutura.md).

## Jornada

```mermaid
flowchart TD
  I["Issue · bug, fix, enhancement ou documentation"] --> P["PR funcional"]
  P --> T["Contratos, compatibilidade e análise"]
  T --> A["Owner autoriza candidata · C2"]
  A --> C["Greenfield e Brownfield · apply do mesmo plano · cleanup"]
  C --> M["Selecionar e integrar na main protegida"]
  M --> R["Release Please reconcilia um Release PR"]
  R --> V["Autorizar e certificar a árvore acumulada · C3"]
  V --> D["Comitê e merge autorizado · C4"]
  D --> S["Publicar e instalar/atualizar pela tag"]
  M --> U["Invalidar revisão que ficou para trás"]
  U --> T
```

O primeiro CI em Terraform 1.6.6 descobriu a suíte moderna durante o init e recusou o bloco `mock_provider`. O reteste isola a descoberta de testes e valida o wrapper com a configuração e o lock originais. A matriz também passou a usar o mesmo loader do writer, que fornece o repositório e a revisão exigidos pelo kit no runner hospedado. [PR técnico e checks](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/14/checks) · [Tentativa inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50045081348).

## Contrato e comentário

**RUN.** A [API de tags](https://docs.aws.amazon.com/AmazonECS/latest/APIReference/API_Tag.html) define comprimento mínimo de 1 e aceita separadores Unicode no padrão. A versão anterior aceitou em mock as chaves vazias e só com espaços. O candidato atual rejeita ambas. Não foi comprovada execução AWS de um consumidor com chaves só com espaços. Em análise para C2, a opção mais estreita rejeita apenas `length(key) == 0`. A [fixture](scripts/experiments/tag_boundary.py) verificou oito casos e o plano válido encaminhou as chaves preservadas. Recomendar fix/PATCH para a variante estreita após novos checks e autorização. Manter o candidato atual exige ratificar a restrição e classificar eventual quebra conforme a compatibilidade prometida. O SHA e o título do #7 continuam sujeitos à decisão do owner.

**BUILD.** O contrato é aditivo. Nove casos simulados verificaram inclusive limites, peso 2 e configuração Spot. A certificação histórica AWS mediu default 1 e inclusão apenas do output. Há caminho separado para Greenfield com peso 2 após autorização. O mesmo HCL e os mesmos inputs são preservados no Brownfield padrão.

A comparação usa arquivos normais de árvores Git imutáveis como dados, com limites de tamanho e tempo. O renderer recebe nomes e atributos de mudanças, contagens, resultado do consumidor, ciclo e cleanup. Efeitos de plano ficam pendentes se faltar prova estruturada autenticada da tentativa atual. O parser antigo de logs permanece reproduzível pela revisão histórica. A prova de inéditos do #13 e a prova atual de renderer não cadastram perfis de resultado. Executar um conteúdo com sessão AWS continua exigindo escopo, head, árvore, CI e ticket. Tipos novos de operação ou mudanças fora da política exigem revisão.

| Superfície | RUN · antes, base anterior | Preparação atual |
|---|---|---|
| Contrato | Regra textual específica de tags | Input `tags` · validação. Ação de revisão quando a mudança é restritiva |
| BUILD | Frase específica do peso | Input opcional com padrão 1 e output identificados pelo HCL |
| Efeito e cleanup | Evidências históricas dos dois runs | Contagens e cenário exibidos apenas com artefato compatível, cleanup separado |
| Versão | PR, main e previsão combinada | Mesma fonte SemVer, distingue revisão atual e acumulado |
| Cliques | Síntese na conversa, 1 clique para cada execução | Síntese na conversa, links CI/AWS quando disponíveis |

[Comentário RUN](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) · [Comentário BUILD](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418). A nova apresentação depende da integração e de nova evidência da base aplicável.

## Medição

O [protocolo anterior](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/ganhos.md) fixa denominadores. Usar o mesmo par funcional e os mesmos locks em avaliações locais. Onde houver uma única execução real, tratar duração como observação. Separar custos de implantação da recorrência.

| Pergunta | Evidência medida | Limite |
|---|---|---|
| Edição pelo SRE | G01 anterior reduziu de um arquivo HCL reescrito para zero por troca. Uma referência mudou em ambos, em três pares alternados | Esta rodada herda source dinâmico e não se atribui o ganho novamente |
| Preparação, init e validate | Controle literal min/mediana/máx. 4,237/4,457/5,272 s. Dinâmico 4,090/4,218/5,166 s, N=3 por modo | Mac e sem apply. Comparação reproduzível com pares brutos |
| Reconciliação | Replay Mac de 86,402 s para 63,686 s de mediana; Actions de 73 s para 62 s de runner | Menor duração total. A primeira síntese hospedada passou de 21,598 s a 24,837 s |
| Certificação | 330 s RUN e 314 s BUILD. Quatro previews e duas certificações usaram 834 s de runner no recorte anterior | Observações em sa-east-1. Nenhum delta regional inferido |
| Duplicação | Zero revisões no executor/classificador/consumidor para a feature inédita congelada. A análise de contrato e política rejeitam recusa parcial, substituição, exclusão e efeito desconhecido | Requer cobertura por família de consumidor. Alterações fora da política não recebem aprovação |
| Lote | A simulação evita publicação intermediária entre v1.0.1 e v1.1.0 | Após cada merge real medir número de atualizações e recertificações |
| Esforço humano | O fluxo existente registra autorização, seleção e despacho. A proposta automatiza reconciliação, síntese do plano e preparo de publicação | Tempo humano, experiência independente e faturamento continuam sem medição |

[Dados brutos do source dinâmico](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/docs/experimentos/pares.csv) · [Dados brutos do replay](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/docs/experimentos/preview-ecs.csv).

## Aceite G31–G55

| ID | Status | Ambiente e condição de encerramento |
|---|---|---|
| G31 | PARTIAL | DescribeSecret e configuração confirmados. Leitura PAT e assunção OIDC do Environment dependem de C0/C1 |
| G32 | PARTIAL | Contratos e análise offline usam leitura GitHub, sem role ou PAT. IAM negou acesso à role ECS no simulador |
| G33 | SIMULATED | Falhas de segredo e identidade em fixtures, sem alterar a credencial real |
| G34 | BLOCKED | Inventário preservado. Greenfield estável em us-east-1 depende da autorização regional e do workflow integrado |
| G35 | PARTIAL | Alternativa estreita passou localmente. Classificação e novo conteúdo dependem de C2 |
| G36 | PARTIAL | Defaults e estratégia em mocks. AWS histórico default 1. Peso 2 em us-east-1 depende de C2 |
| G37 | PASS | Contrato, renderer e política offline, inclusive dados inéditos e autorização independente |
| G38 | PASS | Terraform 1.17.3, contratos, mock AWS/Time, negativos, override em estados de teste independentes, JUnit. Wrapper 1.6.6 init/validate |
| G39 | PARTIAL | Prova AWS no histórico inicial de duas candidatas, sem recertificação na nova região |
| G40 | PARTIAL | Comentários originais reais mantidos. Novo renderer examinado em fixture sem writer na main |
| G41 | BLOCKED | Primeiro merge exige C1, C2 e credencial C0 |
| G42 | BLOCKED | Segundo merge revalidado. Simulação passa de PATCH a MINOR |
| G43 | SIMULATED | Árvore e manifesto do lote testados offline. Changelog real depende do Release PR |
| G44 | PARTIAL | Testes do renderer e tickets rejeitam evidência de outra base, head, metadados ou tentativa. Mudança operacional ainda pendente |
| G45 | SIMULATED | Combinação negativa offline, operação crítica e ausência de evidência bloqueadas nos testes |
| G46 | BLOCKED | Árvore acumulada real e autorização C3 pendentes |
| G47 | NOT_EXECUTED | Sem Release PR efetivo certificado |
| G48 | BLOCKED | Depende da autorização C4 e verificações do merge e da árvore |
| G49 | BLOCKED | Exige publicação real e execução autorizada do consumidor externo |
| G50 | SIMULATED | Recuperação idempotente em fixture. Readback com publicação real pendente |
| G51 | SIMULATED | PATCH e docs-only pelo Release Please, sem próxima publicação |
| G52 | PARTIAL | Pares equivalentes históricos e runner anterior registrados. Medição nova regional e jornada do comitê pendentes |
| G53 | PASS | Inventário atual somente leitura, zero resíduo ativo nas duas regiões. Repetir ao fim do próximo ciclo |
| G54 | PASS | Guia de operação, recomendação ADR-004 e prompt de piloto |
| G55 | PARTIAL | PR e comandos reproduzíveis. Fechar o dossiê após observação da publicação e consume |

A regressão G01–G30 reaproveita [as provas anteriores](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/9fa28ba824d10920f7b5e6e5823e40343db25f18/Certificacao-ECS-Infraestrutura.md). As verificações da nova revisão ficam no CI offline. A certificação real não é transferida para outra base.

## Inventário AWS

| Área | Leitura de 17/12 |
|---|---|
| sa-east-1 | Cluster INACTIVE, zero cargas, serviços e instâncias. Bucket existente com versionamento, criptografia e bloqueio público confirmados |
| us-east-1 | Cluster não encontrado. Secret preexistente ativo, uma versão atual, chave AWS gerenciada |
| Backend operacional | Serial 48, zero recursos e outputs, nenhuma versão de lock ativa. Identidade da versão preservada na leitura |
| IAM | Role ECS atual com trust exata da main e ações ECS autorizadas apenas em sa-east-1. Nova extensão e role de release sujeitas a C0 |
| Custos potenciais | Histórico e requisições S3, uso do Secrets Manager e tempo de runner. Nenhum valor de faturamento observado |

[Operação, autenticação, publicação e recuperação](docs/operacao-release-ecs.md) · [ADR-004 V2 e piloto](docs/piloto-adr-004-v2.md).

## Demonstração em cinco minutos

1. No GitHub, abrir os comentários #7 e #8 e conferir as revisões certificadas em sa-east-1.
2. Comparar o contrato #7 com a variante de comprimento zero no resultado do CI. Mostrar default e peso 2 no mock do #8.
3. Abrir os checks do PR técnico e demonstrar que evidência ausente ou obsoleta não produz um resultado AWS aprovado. Mostrar o output inédito com renderer e classificador congelados.
4. Mostrar a simulação do lote, o contraste entre v1.0.0 oficial e v1.1.0 previsto e os checkpoints necessários para preparar o Release PR real.
