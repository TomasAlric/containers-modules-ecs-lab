# Proteção da main e revisão antes do merge

**Ativa em 16/12/2026.** A [regra 29671319](https://github.com/TomasAlric/containers-modules-ecs-lab/rules/29671319) foi lida após a implantação. O [PR 5](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/5) ficou bloqueado pelo [peso divergente](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742595650) e foi integrado somente depois da [correção](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742736023).

## Check e escopo

O [check do PR 3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727628480/job/153185855843) retornou `name=contracts`, `app.slug=github-actions` e `app.id=15368`. O workflow se chama **ECS contracts**. O identificador de integração é o da aplicação GitHub Actions, distinto dos IDs da execução e do job. O contexto deve permanecer único no repositório. A origem por aplicação não diferencia workflows da mesma aplicação que usem o mesmo nome de job.

A configuração aplicada segue os [campos da API de rulesets](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset) e as [regras de branch disponíveis](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

```json
{
  "name": "Main · contratos ECS",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {
    "ref_name": {
      "include": [
        "refs/heads/main"
      ],
      "exclude": []
    }
  },
  "rules": [
    {
      "type": "deletion"
    },
    {
      "type": "non_fast_forward"
    },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 0,
        "require_code_owner_review": false,
        "dismiss_stale_reviews_on_push": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": true,
        "allowed_merge_methods": [
          "squash"
        ]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "required_status_checks": [
          {
            "context": "contracts",
            "integration_id": 15368
          }
        ],
        "strict_required_status_checks_policy": true,
        "do_not_enforce_on_create": false
      }
    }
  ]
}
```

## Escolhas para o laboratório

- Exigir PR, conversas resolvidas e branch atualizada com a main. Bloquear exclusão e force push. Não incluir bypass. Afastar da lista obrigatória o workflow manual com OIDC, o teste negativo de identidade e as provas opcionais.
- Permitir squash e zero aprovações formais enquanto houver um único mantenedor. Essa escolha permite que o autor integre seu próprio PR verde. Com um segundo revisor habilitado, avaliar aprovação independente, CODEOWNERS e invalidação das aprovações obsoletas. Não levar a exceção de mantenedor único para um ambiente com governança própria.
- Verificar a cada mudança do CI se o job `contracts` continua rodando em todo PR para main, inclusive documentação e futuros PRs automatizados. Um check ausente bloqueia integração. Um contexto com nome idêntico ou um job pulado pode reduzir a garantia. Revisar manualmente alterações dos próprios checks. Não ativar merge queue sem suporte ao evento correspondente.
- A trust só admite a audiência do STS e o subject imutável da main. Ela não restringe o token a um workflow específico. Revisar alterações de `.github/workflows/`, `scripts/`, módulos e lockfiles antes do merge. Manter PRs sem AWS, `id-token: write` apenas nos jobs autorizados e revalidação do SHA da main antes de obter sessão e aplicar. Ver [OIDC do GitHub](https://docs.github.com/en/actions/reference/security/oidc).
- Antes de ativar o escritor do Release Please, comprovar que o mecanismo de abertura e atualização de PRs escolhido dispara o check obrigatório. Atualizar a branch quando a base avançar, recertificar a árvore acumulada e manter a decisão de publicação separada. As regras aqui se aplicam somente à branch. Publicação e proteção de tags exigem sua própria revisão.

## Separação das permissões

O trabalho de PR usa mocks sem AWS. Uma edição de metadados gera um sinal sem checkout nem permissões. O [reconciliador](../.github/workflows/preview.yml) na main lê os PRs abertos novamente e usa o kit fixado para atualizar o comentário do bot. A [política de eventos públicos](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target) foi preservada. Nenhum dado do evento serve como instrução ou autorização.

Para o piloto, revisar a diferença completa, o contrato, módulos remotos, providers, lockfiles e efeitos antes de autorizar o head completo. Só o owner inicia [ECS candidate](../.github/workflows/candidate.yml) na main com número, head e ticket atuais do comentário. O [preflight](../scripts/pr/review.py) recusa divergências entre stable, head, base, pais e árvore do merge, perfil, metadados e tentativa de contratos. Cada perfil confere o blob exato do único arquivo permitido. A lista de perfis delimita o escopo e não concede aprovação. Refazer a revisão após mudanças. Em falha, conferir o inventário e seguir o [guia de recuperação](recuperacao.md).

O piloto permanece informativo. Antes de exigir outro check, demonstrar associação e invalidação também na proposta de release combinada, definir quais caminhos dispensam AWS, testar reexecução e falha do publicador e homologar o controle de evidência independente. Apenas `contracts` é obrigatório. O ambiente `release` aceita a main e não participa do preview. Não há publicação automática.
