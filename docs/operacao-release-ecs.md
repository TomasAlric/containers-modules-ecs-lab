
# Operação da certificação e release do laboratório

## Autorizações

| Checkpoint | Conferir antes de agir | Ação autorizável |
|---|---|---|
| C0 · infraestrutura administrativa | Identidade AWS pessoal, configuração do Environment, subject e simulação IAM | Acrescentar a cópia regional restrita à role ECS e criar a role isolada de leitura do secret. Verificar readback e executar a prova de identidade após C1 |
| C1 · integração técnica | Diff técnico, SHA, árvore, check `contracts` e testes adicionais offline | Squash do PR técnico na main protegida |
| C2 · lote funcional | SemVer, head, base, árvore, proposta, CI e estratégia de teste | Certificar conteúdo explicitamente aprovado em AWS, selecionar e integrar PRs funcionais. Reavaliar o segundo após avanço da base |
| C3 · proposta acumulada | Release PR real, árvore exata, histórico, manifesto, changelog e CI | Certificar Greenfield e Brownfield da combinação identificada |
| C4 · publicação | Certificação da mesma árvore, cleanup, SHA e versão revisados | Integrar o Release PR e despachar a publicação exata da revisão final |

## Identidade e isolamento

```mermaid
flowchart LR
  P["PR · main como base"] --> C["CI contratos · somente leitura · mocks"]
  C --> V["Preview confiável na main · GITHUB_TOKEN · comentário único"]
  D["Owner · despacho na main · head e ticket"] --> E["Role ECS · sessão curta"]
  E --> B["Bucket versionado em sa-east-1"]
  E --> X["ECS us-east-1 · um cluster vazio"]
  M["Main protegida · Environment release"] --> O["OIDC dedicado · sub exato + main"]
  O --> S["AWS Secrets Manager · um secret no Leste"]
  S --> G["Writer fixado · PAT apenas em memória"]
  D --> V
  G --> R["Reconciliação ou publicação autorizada"]
```

Terraform permanece 1.17.3 no CI e na certificação. A prova legada do wrapper 1.6.6 cobre `init` e `validate`. O wrapper conserva o mínimo declarado e os locks. A suíte moderna e o consumidor dinâmico têm requisitos próprios.

A role ECS mantém o backend em sa-east-1, incluindo a chave e a semântica do lock existentes. O cluster novo usa us-east-1. Como o backend é compartilhado no laboratório, serializar os jobs ECS e exigir state vazio e ausência de cluster ativo nas duas regiões antes de uma instalação nova. A recuperação deve usar a região original. Nunca force-unlock para viabilizar a rodada.

O Environment `release` restringe a implantação à main. O template OIDC imutável é o padrão do repositório. Com Environment, o subject passa a representar o ambiente. A trust dedicada também exige `ref` da main, audiência STS e os IDs imutáveis do repositório e do proprietário. Restringir ao workflow de release conferido. Observar as claims em memória em execução confiável e registrar somente sucesso/erro da comparação. [GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc) · [Mapeamento de claims no IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_iam-condition-keys.html).

A role de release tem `secretsmanager:GetSecretValue` somente no ARN exato identificado por `DescribeSecret`, em us-east-1. A chave gerenciada da AWS dispensa concessão adicional de KMS. A autorização IAM e a ativação do writer dependem de C0. O PAT permanece em `release-automation/github/release-please`, JSON `github_pat`. Evitar variáveis de repositório com dados de conta. O job recebe somente o identificador de conta já mascarado pelo laboratório. [GetSecretValue](https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html).

## Execução operacional

1. Pelo checkout confiável, comparar main, ruleset, Environment, última tag e inventário de state e ECS. Se o inventário divergir, recuperar antes de nova criação.
2. Após C0 e C1, executar o modo de identidade do release pela main. O teste confere a sessão OIDC e autenticação GitHub em modo de leitura. Veja as entradas de despacho no [guia do writer](release-supervisionada.md). Conferir a possibilidade de escrita no repositório autorizado e a validade do PAT. A API de identidade não enumera todas as concessões Fine-grained. Resposta 403 durante uma operação publicada precisa de diagnóstico.
3. Executar probe e Greenfield da estável pela main em us-east-1 e comprovar cleanup. Para conteúdo de um PR, usar `candidate.yml` com número, SHA, árvore e ticket atuais. Usar `standard` para RUN, e `nondefault` para BUILD apenas após autorização do peso adicional. O Brownfield mantém inputs. O peso 2 é validado em uma instalação separada. Conferir a tentativa, o artefato sanitizado, a aplicação do mesmo plano e a limpeza.
4. Integrar somente o PR funcional selecionado. A reconciliação prepara o Release PR, preservando a tag oficial. Após sincronizar o segundo, repetir leitura de base, CI, validação do consumidor e autorização dos dados novos. A combinação tem certificação própria.
5. A publicação é despacho específico após o squash autorizado do Release PR. Usar PR, head certificado, árvore, commit final, versão e run/attempt de certificação. O checkout testado é verificado pelo artefato da tentativa. Conferir árvore final, manifesto e changelog após publicação. Rodar consumo externo via tag em `ecs-live.yml` com modo `consume`, incluindo cleanup.
6. Para reprocessar publicação, refazer leitura dos objetos e usar despacho novo para a mesma versão certificada. Qualquer tag ou release existente deve corresponder ao mesmo commit. Ao detectar divergência, bloquear, manter os objetos e investigar. [CLI Release Please 17.6.0](https://github.com/googleapis/release-please/blob/v17.6.0/docs/cli.md).

## Falha da credencial e rotação

Tratar separadamente falha do OIDC, escopo IAM da role, segredo ausente, estrutura inválida e acesso negado pelo GitHub. Registrar somente a categoria do erro, workflow e tentativa. A fixture usa valores fictícios. O PAT real não é copiado para secrets do GitHub, arquivo, saída de step ou artefato. A etapa confiável lê `AWSCURRENT`, mascara de imediato e mantém o valor no processo que executa a operação. Nenhum fallback privilegiado.

Quando autorizado a rotacionar, o owner gera Fine-grained PAT exclusivo do repositório e concede Contents, Pull requests e Issues em leitura/escrita e Metadata em leitura. Substitui o valor `github_pat` na versão atual do segredo existente pelo console ou mecanismo pessoal já autorizado. Em seguida executa a prova de identidade pela main, reconcilia uma vez e confirma a proposta esperada antes de revogar o token anterior. Falha de autenticação suspende apenas propostas e publicação.

## Cleanup e recertificação

Quando cancelamento interrompe o runner, não inferir que o handler executou destroy. Consultar state e AWS, verificar propriedade, região, ausência de serviços, tasks e instâncias, e executar cleanup pela main na região comprovada. O resultado da limpeza depende de state vazio e API ECS. Seguir o [runbook ECS](recuperacao.md) em caso de falha de lock ou readback. Invalidar evidência anterior em nova base, novo head, metadados relevantes, dependências, nova estável ou nova política. O preview só exibe evidência da tentativa aplicável.
