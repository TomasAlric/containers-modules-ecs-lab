---
title: "ADR-004 V2 — Governança e validação contínua"
sidebar_label: "V2 · Governança e validação contínua"
sidebar_position: 2
description: "Jornada BUILD e RUN, certificação de upgrade e release, governança e análise consultiva."
---

# V2 — Governança, inteligência e validação contínua

[Visão geral](../index.md) · [V1](../v1-fundacao-e-padronizacao/index.md) · [V3](../v3-expansao-e-adocao/index.md) · [Teste da AMI Bottlerocket](../teste-ami-bottlerocket/index.md)

## BUILD e RUN

| Jornada | Contratos no módulo |
| --- | --- |
| BUILD | Adicione a funcionalidade e cubra o consumidor anterior sem o novo input, o opt-in e a rejeição de valores inválidos. |
| RUN | Reproduza o defeito com um teste focado. Entregue a correção junto da regressão e execute os contratos anteriores. |
| Mudança documental | Confira exemplos, links e a previsão de versão de acordo com a configuração do módulo. |

No ensaio sintético, o BUILD alterou três arquivos e o RUN alterou dois, com zero edições na central. Foram 22 testes por alteração e 25 na composição nas duas versões ensaiadas, 1.17.3 e 1.6.6. Esses números medem o cenário sintético, sem estimativa de esforço humano ou cobertura de workloads.

A mudança fica pronta para revisão quando os casos obrigatórios passam, a compatibilidade afetada foi avaliada, a evidência pertence à revisão e a política de impacto e limpeza foi atendida. O workflow manual pode explorar cenários. Os checks do PR tratam a candidata e sua tentativa como a unidade de avaliação.

## Greenfield e Brownfield

- **Greenfield.** Instale a candidata em ambiente limpo, valide defaults, contratos e runtime exigido e comprove o descarte.
- **Brownfield.** Instale e verifique a baseline estável. No mesmo consumidor e state, planeje a candidata, aplique o plano autorizado quando houver mudança e confirme identidades críticas, idempotência e limpeza.
- **Origem.** Use uma referência imutável conhecida no `init`, preserve o endereço do módulo e confira a revisão carregada. A escolha entre consumidor com origem parametrizada e configuração convencional depende da versão da CLI e da compatibilidade do cenário.
- **Impacto.** Diferencie criação, atualização, substituição, exclusão, efeito apenas em outputs e no-op. Operações fora da política bloqueiam o gate.

```mermaid
flowchart TD
  A["Fixar baseline e candidata"] --> B["Instalar candidata em ambiente limpo"]
  A --> C["Verificar baseline instalada"]
  C --> D["Planejar a candidata no mesmo state"]
  D --> E{"Impacto permitido?"}
  E -->|Sim| F["Aplicar plano autorizado e verificar identidade"]
  E -->|Não| G["Registrar a causa e limpar"]
  B --> H["Verificar contratos e limpeza"]
  F --> H
  G --> I["Vincular resultado à tentativa"]
  H --> I
```

## Release Engineering e governança

1. Release Please calcula a previsão pelo manifesto e pelas mensagens convencionais. Separe a mudança individual, o acumulado na branch e a proposta combinada.
2. O Release PR reúne as mudanças acumuladas desde a release estável. Certifique a árvore combinada e reexecute a matriz afetada quando a candidata, base ou política mudar.
3. A publicação supervisionada exige a evidência da árvore integrada, a matriz aplicável e autorização explícita. A candidata imutável antecede a tag estável.
4. Use o changelog e as Release Notes para entender o conteúdo da proposta. Associe baseline, revisão, execução e certificado à evidência, sem expor plano ou state.
5. Um hotfix no alvo com funcionalidades já integradas também pode carregar o acumulado. Uma linha isolada exige governança e certificação próprias.

O gate determinístico valida origem de checks, artefatos, tentativa e resultados obrigatórios. Revisão humana autoriza as decisões de impacto e release. Análises consultivas podem sugerir cenários e lacunas com base em fatos sanitizados. A evidência vem da execução do teste, com seu escopo explícito.

A central demonstrou a recusa de evidência obsoleta. O laboratório demonstrou uma release acumulada supervisionada e consumo por tags em ECS vazio. [CI da central](https://github.com/TomasAlric/containers-terraform-certification/actions/runs/50145852214) · [Release do ECS Lab](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.1.0) · [Consumo por tag](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50108069082)
