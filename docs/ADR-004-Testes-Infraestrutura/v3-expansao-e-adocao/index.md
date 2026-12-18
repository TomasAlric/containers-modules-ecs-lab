---
title: "V3 — Expansão e adoção"
sidebar_label: "V3 — Expansão e adoção"
sidebar_position: 3
description: "Adoção da fundação compartilhada com critérios verificáveis por produto."
---

# V3 — Expansão e adoção

[Visão geral](../index.md) · [V1](../v1-fundacao-e-padronizacao/index.md) · [V2](../v2-governanca-e-validacao-continua/index.md) · [Teste da AMI Bottlerocket](../teste-ami-bottlerocket/index.md)

Um módulo novo adere ao padrão conectando seus próprios testes ao reusable. A central mantém os mecanismos compartilhados. O módulo conserva as decisões de cobertura e o executor que conhece o produto.

## Contrato de adoção

| Parte | Responsabilidade |
| --- | --- |
| Central | Workflow ou kit fixado em revisão aprovada, schema de evidência, agregação, recertificação e recuperação de publicação. |
| Módulo | Caller, adapter ou executor, dependências, baseline, matriz, recursos críticos e casos em `tests/**`. |
| Mantenedores | Seleção de consumidores, critérios de aceite, permissões do ambiente, recuperação e evolução do pin. |

```mermaid
flowchart LR
  A["Reusable fixado por revisão"] --> B["Adapter do módulo"]
  C["Código e tests/**"] --> B
  B --> D["Contratos e cenários do produto"]
  D --> E["Relatório por revisão e tentativa"]
  E --> F["Gate e revisão"]
```

## Primeira avaliação

1. Confira responsabilidades, contrato do reusable e versões na [central de referência](https://github.com/TomasAlric/containers-terraform-certification/blob/a52ced224fd958eb352626ed42af4313c945d36e/README.md).
2. Leia o [consumidor ECS](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/3f9653eea76fbe9a93aa262e04fd1257eabef53f/README.md). Confirme pin, versão mínima e contratos locais em clone isolado.
3. Prepare testes de default, valores alternativos, entradas inválidas e regressões do novo módulo. Conecte o executor e confira se a requisição e a evidência mantêm a mesma candidata.
4. Antes de habilitar uma release, revise quais arquivos entram na proposta funcional. Teste preview e invalidação e preserve as regras do gate. [Instalação e política](https://github.com/TomasAlric/containers-terraform-certification/blob/a52ced224fd958eb352626ed42af4313c945d36e/docs/adoption/install.md)
5. Comprove identidade, idempotência, recuperação, cleanup e runtime quando exigido. Mantenha a matriz e o aceite por produto.

A adoção mínima do laboratório exercitou um módulo `terraform_data`, um teste e um executor próprios, com os exports compartilhados intactos. Esse resultado cobre o contrato do adapter. A homologação do produto depende de seu ambiente, seus consumidores e seus cenários. [Contrato de integração](https://github.com/TomasAlric/containers-terraform-certification/blob/a52ced224fd958eb352626ed42af4313c945d36e/docs/adoption/module-integration.md)
