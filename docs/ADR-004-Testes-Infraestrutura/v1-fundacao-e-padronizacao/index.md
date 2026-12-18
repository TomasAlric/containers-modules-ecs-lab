---
title: "V1 — Fundação e padronização"
sidebar_label: "V1 — Fundação e padronização"
sidebar_position: 1
description: "Jornada sob demanda, testes dos módulos, infraestrutura efêmera, evidências e limpeza."
---

# V1 — Fundação e padronização

[Visão geral](../index.md) · [V2](../v2-governanca-e-validacao-continua/index.md) · [V3](../v3-expansao-e-adocao/index.md) · [Teste da AMI Bottlerocket](../teste-ami-bottlerocket/index.md)

## Jornada do desenvolvedor

1. Identifique a revisão e os contratos afetados. Atualize os casos e as asserções em `tests/**` do módulo.
2. Execute localmente as verificações aplicáveis com a CLI e as dependências declaradas. Para os contratos offline deste laboratório, use Terraform 1.17.3 e `bash scripts/contracts.sh`.
3. Quando o caso precisar de infraestrutura real, use o workflow efêmero autorizado para o produto. Confirme revisão, cenário, identidade, state e critérios de limpeza antes da execução.
4. Registre os resultados por cenário e verifique o inventário final. Classifique falhas de contrato, indisponibilidade do ambiente e limpeza inconclusiva separadamente.

O catálogo deve ligar cada cenário a inputs e outputs, comportamento esperado, etapa de execução e evidência exigida.

## Execução e responsabilidade

```mermaid
flowchart TD
  A["Revisão e cenário"] --> B["Conferir entradas e dependências"]
  B --> C["Provisionar quando o cenário exigir"]
  B --> D["Executar contratos offline quando aplicáveis"]
  C --> E["Contratos e runtime aplicável"]
  C -->|Falha parcial| F["Recuperação e limpeza autorizadas"]
  E --> F
  D --> G["Resultados e evidências"]
  F --> H["Verificar inventário final"]
  H --> G
```

| Trilha | Evidência |
| --- | --- |
| Contratos offline | Regras de entrada, defaults, outputs e negativos com recursos sintéticos ou providers simulados. |
| Infraestrutura real | Recursos criados, configuração e invariantes verificadas no ambiente selecionado. |
| Runtime | Comportamento observado com workload representativo. |
| Limpeza | Inventário final e indicação de recuperação, retenção autorizada ou resultado inconclusivo. |

Os testes pertencem ao módulo. O workflow compartilhado executa a interface aprovada, isola os cenários e coleta resultados. O executor do ambiente controla criação, destruição e recuperação.

## Versões, state e evidências

- A suíte moderna do laboratório usa Terraform 1.17.3 e JUnit verificado. Em Terraform 1.6.6, o wrapper ECS foi validado com `init` e `validate` e a descoberta dos testes modernos ficou isolada.
- Use backends, state e proteção contra concorrência compatíveis com a execução. O state temporário de Terraform Test e o state de provisionamento têm ciclos distintos.
- Confirme se os providers são simulados antes de classificar um teste como offline. `init -backend=false` afeta a inicialização do backend e, por si só, não impede chamadas de provider.
- Registre revisão, cenário, versão da CLI, tentativa, resultados obrigatórios e evidência de limpeza. Em JUnit, confira ausência de casos obrigatórios, duplicidades, erros e skips. Em falha parcial, confira escopo e titularidade antes de recuperar.

O primeiro setup pode baixar dependências públicas fixadas. Os contratos com mocks e a prova de ECS vazio sustentam escopos distintos. [Referência sintética hospedada](https://github.com/TomasAlric/containers-terraform-certification/actions/runs/50145852214) · [Ciclo do ECS Lab](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50108069082)
