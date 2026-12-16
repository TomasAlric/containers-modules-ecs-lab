# Containers Products · decisões para a V2

## Escopo da V2

O [relatório do piloto](certificacao-ecs.md) traz os runs, a comparação de planos e os limites das medições. Consulte a [matriz de funcionalidades](terraform-1.17.md), o [guia de recuperação](recuperacao.md) e a [proposta de ruleset](governanca.md). O fluxo abaixo cobre a execução concedida ao laboratório. A governança e a publicação permanecem decisões separadas.

## Limite da prova

A suíte do PR testa contratos sem sessão AWS. O workflow manual usa uma revisão da `main` e assume uma role restrita a essa referência. O piloto mede o ciclo de vida de um cluster vazio. Agendamento, capacidade disponível, aplicações, disponibilidade, EKS e custo de operação em produção permanecem sem validação. O teste de integração depois do merge tampouco certifica antecipadamente um Feature PR.

```mermaid
flowchart TD
  PR[Feature PR] --> M[CI sem credenciais AWS]
  M --> J[JUnit e impacto simulado]
  J --> V[Revisão e integração]
  V --> D[Dispatch manual da main]
  D --> C[Contratos isolados]
  C --> O[OIDC e STS]
  O --> S[State S3 e lock nativo]
  S --> I[Init do SHA e validação do checkout]
  I --> P[Plano salvo e análise do JSON]
  P -->|permitido| A[Conferir SHA256 e aplicar binário]
  A --> Q[API ECS, identidades e novo plano]
  Q -->|Day 2 após a baseline| I
  P -->|bloqueado| R[Reconciliar propriedade e state]
  Q -->|fim ou falha| R
  R -->|propriedade confirmada e vazio| F[Plano de destruição, apply e inventário]
  R -->|divergência| H[Intervenção do owner]
  A -. interrupção do runner .-> X[Verificar término do job e ausência de lock]
  X -->|sem lock e state recuperável| Y[Dispatch cleanup independente]
  X -->|lock residual ou dúvida| H
  Y --> R
```

## Seleção do consumidor

- O wrapper mantém o piso de Terraform 1.6.6. Use 1.17.3 para a suíte e para [o consumidor](../examples/consumer/main.tf). Separe os diretórios do consumidor, fixtures e state de outras versões.
- Greenfield instala o SHA exato da candidata sem infraestrutura remanescente. Brownfield começa do zero, instala a baseline, valida a API e a idempotência e só então troca a referência no mesmo diretório e state. A baseline dessa etapa serve unicamente ao upgrade.
- Use `const = true` somente quando endereço do módulo, inputs e contratos permitem reaproveitar o consumidor. Resolva SHA completo por fonte confiável. A URL é fixa. No laboratório, a baseline deve pertencer ao histórico direto da main e a candidata corresponde ao SHA do dispatch. Em releases, use a stable oficial resolvida pelo executor existente. Um commit ancestral isolado não comprova publicação.
- A cada troca, rode `init -lockfile=readonly` e confira a origem, versão, commit, árvore, diretório e limpeza do checkout de ambos os módulos. Mantenha `init -upgrade` fora da certificação habitual. Esse modo permite reavaliar dependências e deve ser comparado em diretório isolado.
- Para contratos que mudem, modele uma migração explícita com o consumidor legado. Falha de init, referência divergente ou plano rejeitado encerra a tentativa. Não mude silenciosamente de candidato, de state ou de executor. Se necessário, retome o último checkout conferido para a limpeza.
- O executor analisa o JSON convertido do plano binário, confere o digest antes e depois do apply e recusa drift, ações adiadas, substituições, operações inesperadas e no-op no upgrade funcional. O gate do laboratório reconhece somente as transições previstas. Preserve a política de certificação existente e o apply do mesmo binário no fluxo oficial. `state_key` é útil em testes auxiliares. Um novo apply nativo pode replanejar.

## Operação e recuperação

1. Confirme a conta pessoal por referência independente, via STS e região. Revise as permissões em [bootstrap.py](../scripts/bootstrap.py), a ausência de colisões e o subject emitido. Nunca registre a conta ou o token em logs públicos. O GitHub deve armazenar somente os dois parâmetros mascarados. As sessões AWS são temporárias.
2. Siga o [roteiro de execução](../README.md). Após o primeiro versionamento, observe a [janela recomendada pelo S3](https://docs.aws.amazon.com/AmazonS3/latest/API/API_PutBucketVersioning.html) antes das escritas. Confira o probe da mesma revisão. O teste negativo de STS usa a implementação da [branch de recusa](https://github.com/TomasAlric/containers-modules-ecs-lab/tree/a98b42ddcc1ca24c0f42fc121b295d4696aa4ca0), sem checkout. O envio por stdin da versão inicial foi inconclusivo. Não substitua a recusa de STS por um job pulado.
3. Enquanto existir execução ativa, aguarde. O grupo de concorrência do Actions limita os dispatches. O [lock do backend](https://developer.hashicorp.com/terraform/language/backend/s3) protege as operações Terraform. Nenhum deles garante uma fila ilimitada ou bloqueio contínuo entre plan e apply.
4. Em uma falha, preserve a conclusão da tentativa. Consulte a execução, o lock, a versão corrente e a API ECS. Para cada recurso gerenciado, confirme endereço, identidade e propriedade. Confira nome, ARN, tags e ausência de serviços, tasks e instâncias. Com propriedade demonstrada e sem outra execução, use o modo `cleanup` na revisão aprovada. Reconfirme inventário vazio e lock ausente. Não force unlock, apague versões, importe automaticamente ou destrua recursos alheios em caso de divergência.
5. Se o runner morrer antes de executar a limpeza, o bloco final pode não rodar. Trate esse cenário como recuperação assistida. Antes de reabrir o piloto, reconcilie objetos sem state ou com tags ausentes. Mantenha role, provedor OIDC, service-linked role, bucket e histórico.

## Recomendações para a decisão de arquitetura

- **ADOPT** no PR para fmt, validate, mocks e inventário JUnit por tentativa. Preservar o check determinístico. A sessão de infraestrutura continua separada do código de PR.
- **EVALUATE** no piloto supervisionado para referência dinâmica, lock nativo e recuperação. Usar backend exclusivo e uma única execução por ambiente. Distinguir disputa entre processos de serialização de workflows. Monitorar o intervalo entre o primeiro lock e a pausa do processo antes de aumentar a concorrência.
- **KEEP LEGACY** para análise do plano salvo, políticas de aprovação, limpeza e autorização de releases. Verificar que o mesmo artefato analisado foi aplicado. Revalidar árvore e tentativa a cada avanço da base.
- **DEFERRED** para enforcement via Terraform Policy. A habilitação da integração permanece pendente. Nenhuma IA é necessária ao gate.

## Próxima rodada de releases

1. O owner deve avaliar proteção da main e aprovação de CODEOWNERS para os workflows, executor e dependências. A trust restringe o repositório e a referência. Outros jobs autorizados a solicitar token na mesma main também satisfazem o subject. Não execute conteúdo de PR no job privilegiado.
2. Leve o adaptador compatível, a validação de JUnit e o resumo à central reutilizável. Mantenha no módulo a lista de contratos, inputs, identidades críticas, cenários, allowlist de plano e leituras da API. Reuse as rotinas existentes de infraestrutura efêmera, limpeza e aprovação. Faça um piloto supervisionado em um módulo brownfield e mantenha a seleção do consumidor legado como rollback.
3. Preserve Conventional Commits e o cálculo de Release Preview pelo Release Please. Diferencie impacto individual, acumulado e NONE. A previsão do PR é provisória. Crie uma candidata imutável por conteúdo e certifique a árvore combinada do Release PR. Mudanças de base, título, corpo ou candidata invalidam as evidências afetadas. Exija nova tentativa correspondente, inclusive após uma correção urgente.
4. Separe o job que publica metadados do job que executa código. Use o renderer e o marcador existentes, verifique autoria, identidade do PR, head, base, árvore, tentativa e artefatos autenticados. Atualize o mesmo comentário e apresente bloqueios e dados faltantes. O resumo de mocks é uma indicação preliminar. Um check ausente, cancelado ou pulado não autoriza publicação.
5. Após os gates, obtenha a revisão de CODEOWNERS e a decisão do comitê para a árvore acumulada. Somente então habilite o fluxo existente de publicação de versão, changelog e release notes em rodada própria. Sem previsão calculada, omita o número de versão. A apresentação do comentário e qualquer revisão consultiva ficam fora do gate.

### Instrução de implantação supervisionada

> Inspecione os repositórios e permissões efetivamente autorizados. Confirme versões, branches, contratos, consumidores, interfaces de certificação e política vigentes. Proponha um diff mínimo para adicionar o adaptador de referência constante como opt-in e o resumo determinístico à automação existente. Preserve o executor padrão, a política, os checks, o state e a limpeza. Valide contratos sem credenciais e compare o plano e a identidade no piloto previamente autorizado. Interrompa a etapa afetada diante de escopo, custo ou autorização divergente. Entregue PR revisável com resultados por tentativa, limites, recuperação e rollback. Sem habilitar publicação ou novos serviços de IA.
