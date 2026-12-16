# Proteção da main para decisão do owner

**PROPOSTA · NOT_EXECUTED.** Em 16/12/2026 as consultas retornaram `protected=false` na main, lista de rulesets vazia e nenhuma regra efetiva para a referência. A consulta dos checks obrigatórios também veio vazia. A conferência manual dos checks precedeu o squash. Nenhuma proteção foi aplicada, removida ou contornada.

## Check e escopo

O [check do PR 3](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727628480/job/153185855843) retornou `name=contracts`, `app.slug=github-actions` e `app.id=15368`. O workflow se chama **ECS contracts**. O identificador de integração é o da aplicação GitHub Actions, distinto dos IDs da execução e do job. O contexto deve permanecer único no repositório. A origem por aplicação não diferencia workflows da mesma aplicação que usem o mesmo nome de job.

A proposta abaixo representa o estado pretendido **se aprovado**. O campo `active` faz parte do exemplo para revisão. Nenhuma chamada de criação foi feita. O formato segue os [campos da API de rulesets](https://docs.github.com/en/rest/repos/rules#create-a-repository-ruleset) e as [regras de branch disponíveis](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets).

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
- Antes da ativação, verificar se o job `contracts` continua rodando em todo PR para main, inclusive documentação e futuros PRs automatizados. Um check ausente bloqueia integração. Um contexto com nome idêntico ou um job pulado pode reduzir a garantia. Revisar manualmente alterações dos próprios checks. Não ativar merge queue sem suporte ao evento correspondente.
- A trust só admite a audiência do STS e o subject imutável da main. Ela não restringe o token a um workflow específico. Revisar alterações de `.github/workflows/`, `scripts/`, módulos e lockfiles antes do merge. Manter PRs sem AWS, `id-token: write` apenas nos jobs autorizados e revalidação do SHA da main antes de obter sessão e aplicar. Ver [OIDC do GitHub](https://docs.github.com/en/actions/reference/security/oidc).
- Antes de adotar Release Please, comprovar que o mecanismo de abertura e atualização de PRs escolhido dispara o check obrigatório. Atualizar a branch quando a base avançar, recertificar a árvore acumulada e manter a decisão de publicação separada. As regras aqui se aplicam somente à branch. Publicação e proteção de tags exigem sua própria revisão.

Após eventual aprovação, validar em PR descartável que um check reprovado ou uma base desatualizada impede o merge. Reconsultar as regras efetivas. Não testar exclusão nem force push na main.
