---
title: "Teste da AMI Bottlerocket"
sidebar_label: "Teste da AMI Bottlerocket"
sidebar_position: 4
description: "Campanha de certificação de novas AMIs Bottlerocket sobre a fundação da V1."
---

# Teste da AMI Bottlerocket

[Visão geral](../index.md) · [V1](../v1-fundacao-e-padronizacao/index.md) · [V2](../v2-governanca-e-validacao-continua/index.md) · [V3](../v3-expansao-e-adocao/index.md)

Uma campanha de certificação de AMI pode aplicar a separação entre cenário, execução, evidência e decisão da V1. Esta página descreve um modelo conceitual. O objeto avaliado é a imagem do sistema em uma matriz de alvos. A certificação Brownfield da V2 avalia a revisão de um módulo Terraform frente à sua baseline estável.

## Ciclo de referência

1. Selecione a versão candidata nas [releases públicas do Bottlerocket](https://github.com/bottlerocket-os/bottlerocket/releases) e fixe a matriz aplicável.
2. Em cada alvo autorizado, confira a identidade da imagem efetivamente usada, execute os contratos e os testes de runtime previstos e comprove a limpeza.
3. Consolide resultados da mesma versão, matriz e tentativa. Registre falhas, ausências e divergências antes da decisão.
4. Encaminhe a adoção da imagem para revisão e autorização. Mantenha a versão anterior disponível conforme a política de distribuição.

```mermaid
flowchart TD
  A["Fixar versão da imagem e matriz"] --> B["Executar cenários de cada alvo"]
  B --> C["Identidade da AMI, contratos, runtime e limpeza"]
  C --> D{"Evidência completa por alvo?"}
  D -->|Sim| E["Encaminhar decisão de adoção"]
  D -->|Não| F["Registrar falha e revisar recuperação"]
```

A evidência vale para as combinações efetivamente executadas. Mudança de versão, alvo ou cenário deve ser avaliada pela política aplicável antes de reaproveitar resultados.
