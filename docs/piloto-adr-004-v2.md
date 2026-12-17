
# ADR-004 V2 · piloto de certificação do consumidor

V1 oferece execução sob demanda. V2 adiciona evidência ao PR e ao comitê. V3 amplia o padrão para outros módulos depois do piloto.

| Classificação | Decisão |
|---|---|
| ADOPT | Contratos no PR sem credencial de produção. Mocks de recursos e data sources, negativos e inventário estrito de JUnit. Revisão humana da seleção e da publicação. |
| ADOPT no laboratório | Consumidor dinâmico compatível com referência imutável. Separar instalações, upgrades, efeito apenas de output e cleanup. |
| EVALUATE | Pilotar HCL estruturado, comentário único, cenários paralelos independentes e source dinâmico em consumidores representativos. |
| EVALUATE | Certificar a árvore efetiva do Release PR com contexto, credenciais e mecanismos corporativos existentes. |
| KEEP LEGACY | CLI, aprovação do plano binário, mesma identidade de state, política de operações e recuperação. Manter manual a decisão de publicação. |
| DEFERRED | Gate obrigatório adicional, outros ambientes, Terraform Policy e rollout generalizado. |
| NOT APPLICABLE | Prova de operação de workloads por meio de um cluster ECS vazio. |

Em módulo brownfield, começar pelo histórico das tags, contratos usados, PRs concorrentes, política de plano e processo de recuperação. Medir edição de HCL, diagnósticos antecipados, runner, chamados manuais e recertificações. O ambiente fornece identidade, isolamento do state e limpeza. A ADR não adota um backend específico.

**Estratégia A · main e Release PR**. Cada PR escolhido entra pela revisão existente e o Release Please acumula os commits integrados. A main pode conter código aguardando publicação. Consumidores por tag continuam na sua versão. A exclusão de uma mudança ocorre no momento da seleção antes do merge. Uma correção urgente com mudanças em espera na main pode exigir política de integração ou manutenção própria.

**Estratégia B · pré-release**. Concentrar provisoriamente a seleção em outra branch quando a main precisa conter apenas conteúdo publicado. Aumenta sincronizações e árvores a certificar. Esta rodada usa a estratégia A e evita branch permanente de pré-release.

## Prompt único para Devin

> Atue no módulo brownfield indicado pelo owner. Leia o diretório local e confira commits, tags, consumidores, regras de branch, CODEOWNERS, workflows e aprovações ativas. Inspecione os workflows reutilizáveis e as integrações já adotadas para infraestrutura de teste, provisionamento efêmero e limpeza, IAM e backend, avaliação de planos, confiança operacional e compliance. Use os nomes e IDs fornecidos no contexto privado do piloto. Faça uma proposta incremental em PR. Utilize Terraform 1.17.3 no CI moderno se a cadeia de ferramentas já homologada permitir. Preserve o mínimo dos consumidores existentes. Use HCL consumidor estável com source imutável, contratos e mocks sem sessão cloud. Depois de autorização específica, certifique instalação, upgrade da última versão liberada, plano binário exato, identidade, idempotência e limpeza na infraestrutura de teste existente. Respeite o CODEOWNERS corporativo e o comitê. Comece em preview. Deixe o comentário determinístico com contrato, impacto do plano, casos executados e ação seguinte. Diferencie a previsão de SemVer da seleção humana. Reaproveite o Release Please e as regras existentes. Qualifique a árvore efetiva do Release PR antes da publicação autorizada. Valide um consumidor pela tag oficial. Não copie IAM, backend, contas, endereços, permissões ou credenciais deste laboratório. Entregue evidências sanitizadas, baseline equivalente, critérios de rollback e limitações. Solicite decisão apenas quando exigida por credencial, autorização de conteúdo, merge ou publicação.
