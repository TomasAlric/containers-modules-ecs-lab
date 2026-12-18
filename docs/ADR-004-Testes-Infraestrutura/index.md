---
title: "ADR-004 — Testes de infraestrutura"
sidebar_label: "ADR-004 · Visão geral"
sidebar_position: 0
description: "Decisão sobre testes, certificação e adoção dos módulos Terraform de Containers Products."
---

# ADR-004 — Testes de infraestrutura

Referência pública do ECS Lab para testar e certificar módulos Terraform. As provas do laboratório abrangem contratos com mocks, recursos sintéticos e um ciclo de infraestrutura com cluster ECS vazio.

## Decisão

Os testes do produto permanecem no módulo, em `tests/**`. O módulo mantém código, entradas, saídas, consumidores de exemplo e invariantes. Workflows e adaptadores compartilhados cuidam da execução, da identidade da revisão e do transporte de evidências.

| Responsável | Escopo |
| --- | --- |
| Módulo | Contratos, cenários, recursos críticos, testes de regressão e critérios de aceite. |
| Componente reutilizável | Preparação da execução, identificação da candidata, agregação de evidências e guardas de release. |
| Mantenedores | Revisão de impacto, autorização das operações e decisão de publicação. |

Preparar um consumidor manualmente para cada mudança dificulta repetir a validação e associar o resultado à revisão entregue. O fluxo de referência fixa as revisões e mantém testes de configuração, upgrade e runtime como provas complementares.

## Jornada de referência

```mermaid
flowchart LR
  A["Mudança no módulo"] --> B["Código e testes em tests/**"]
  B --> C["Contratos locais e cenários aplicáveis"]
  C --> D["Pull request e revisão da candidata"]
  D --> E["Release PR acumulativo"]
  E --> F["Certificação da árvore final"]
  F --> G["Publicação autorizada"]
```

## Evolução

| Página | Finalidade |
| --- | --- |
| [V1 — Fundação e padronização](v1-fundacao-e-padronizacao/index.md) | Organizar contratos, execução, evidências e limpeza. |
| [V2 — Governança e validação contínua](v2-governanca-e-validacao-continua/index.md) | Rastrear BUILD e RUN, instalação, upgrade e release. |
| [V3 — Expansão e adoção](v3-expansao-e-adocao/index.md) | Integrar um módulo novo sem duplicar a orquestração. |
| [Teste da AMI Bottlerocket](teste-ami-bottlerocket/index.md) | Aplicar a separação entre cenário, evidência e decisão a uma campanha de AMI. |

A portabilidade depende dos pins, dos pré-requisitos de execução e das permissões do destino. A evidência de um cluster vazio cobre o contrato de infraestrutura observado. Workloads exigem cenários próprios.
