# ADR-004 V2 · decisões propostas para revisão

**Objetivo.** Dar ao mantenedor um diagnóstico verificável antes de integrar a alteração e manter a seleção do lote sob responsabilidade humana. O ensaio usou um cluster vazio na baseline. Não há homologação de aplicações, de outros módulos ou de um ambiente corporativo.

| Decisão | Evidência de ganho | Orientação |
|---|---|---|
| ADOPT · contratos offline | Demonstrado. O PR com peso alterado foi bloqueado. Os testes recusam XML vazio, caso ausente e skip. | Preservar mocks, expectativas negativas e JUnit estrito. Exigir o check em documentação também enquanto o ruleset for uniforme. |
| ADOPT · comentário de PR | Demonstrado no escopo dos perfis. Cinco respostas verificáveis em seis no BUILD. | Usar previsão do kit fixado e um comentário do bot. Separar mudança do contrato, operações provadas, cobertura e pendências. Para HCL desconhecido explicitar revisão necessária. |
| EVALUATE · source dinâmico | Demonstrada uma reescrita a menos. Diferença de tempo apenas indicativa. | Usar em consumidor de testes compatível com 1.17.3. Preservar 1.6.6 no wrapper e o executor anterior quando inputs, interfaces ou versões exigirem migração. |
| EVALUATE · certificação supervisionada | Não medido no ciclo pré-merge real. | Validar ambos os heads após autorização. A revisão exata de blobs é adequada para o piloto. Não escalar uma lista de hashes e mensagens por feature como produto. |
| KEEP LEGACY · aplicação e decisão | Não observada vantagem em trocar o executor CLI. | Manter plano salvo, política de impacto, digest, apply do mesmo binário, checagem direta, continuidade e recuperação. Não aplicar um no-op. |
| BLOCKED · publicação acumulativa | Não medida. Não há lote selecionado ou Release PR. | Restringir o escritor ao ambiente autorizado. Acompanhar o piloto antes de ativar publicação. |

## Fluxo a pilotar

1. **PR.** Rodar testes sem sessão de infraestrutura. Revisar inputs, outputs, dependências, ações e configurações. Associar head, base, metadados, stable, merge e árvore à tentativa. Invalidar após mudança. A previsão usa o título e o corpo, o acumulado usa o histórico integrado.
2. **Certificação.** A partir da main confiável, obter autorização vinculada à revisão exata. Greenfield instala a candidata em ambiente livre. Brownfield prepara a estável oficial, valida e muda só a referência, preservando diretório, inputs, HCL, providers, lockfile e state. Exigir identidade dos recursos, API, idempotência e limpeza. O ambiente fornece isolamento, exclusão mútua e recuperação.
3. **Comitê.** Escolher as mudanças, integrar as selecionadas após revisão e recertificar as afetadas por avanço da base. Conferir proposta acumulada do Release Please, conteúdo de changelog e exemplos. Certificar de novo a árvore conjunta, colher as aprovações aplicáveis e reservar ao owner a integração do Release PR. O preview não publica nem emite certificado operacional.
4. **Adoção.** Em um módulo brownfield, pilotar com as ferramentas de testes, políticas e ambiente efêmero já disponíveis. Medir revisão com participante independente, custo de atualização dos perfis e espera por autorização. Antes de tornar a certificação obrigatória, testar PR de release real, falha e cancelamento do escritor, exatidão do check e recuperação independente.
5. **Simplificação e retorno.** Eliminar transcrição de versão e duplicação do summary apenas depois de cobrir diffs desconhecidos. Medir se vale reconciliar só o PR afetado em eventos individuais e todos apenas no avanço da base. Para retornar, reverter por PR técnico o preview e o despacho supervisionado, mantendo contratos, autorização da main e a operação anterior. Não remover histórico ou proteções.

[Resultados](../../Certificacao-Pre-Merge-ECS.md) · [governança](../governanca.md) · [recuperação](../recuperacao.md)
