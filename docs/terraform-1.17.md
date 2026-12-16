# Terraform 1.6 a 1.17 · decisões para módulos compartilhados

Fontes oficiais consultadas em 16/12/2026. Os mínimos da tabela indicam a primeira versão estável da linguagem ou da CLI que oferece cada capacidade. A prova adicional usa exclusivamente Terraform 1.17.3. Manter a versão mínima do wrapper separada da ferramenta de teste.

| Capacidade | Mínimo e estabilidade | Decisão | Evidência e limite |
| --- | --- | --- | --- |
| Terraform Test e negativos com `expect_failures` | [1.6 GA](https://github.com/hashicorp/terraform/blob/v1.6.6/CHANGELOG.md) | ADOPT | Contratos locais de janela, pesos e nome. Uma falha esperada deve apontar para a validação correta. |
| Mock de provider, resource e data source | [1.7](https://github.com/hashicorp/terraform/blob/v1.7.5/CHANGELOG.md) | ADOPT | Simular AWS e Time no wrapper. O teste adicional usa HTTP simulado e função dentro do mock, recurso [1.15](https://github.com/hashicorp/terraform/blob/v1.15.9/CHANGELOG.md). |
| `override_module` | [1.7](https://github.com/hashicorp/terraform/blob/v1.7.5/CHANGELOG.md) | ADOPT | Contrato isolado do chamador e execução com filho real em casos distintos. O override oculta a implementação do filho. |
| Validação entre variáveis | [1.9](https://github.com/hashicorp/terraform/blob/v1.9.8/CHANGELOG.md) | EVALUATE | A fixture local trata peso e opt-in. Em módulos com mínimo 1.6.6, manter preconditions compatíveis. |
| Lock nativo do backend S3 | [1.10 inicial](https://github.com/hashicorp/terraform/blob/v1.10.5/CHANGELOG.md), [1.11 GA](https://github.com/hashicorp/terraform/blob/v1.11.4/CHANGELOG.md) | EVALUATE | PASS no laboratório com três disputas consecutivas via OIDC e S3 real. ADOPT no laboratório. EVALUATE para backends compartilhados com clientes antigos, tratamento de lock residual e rotas de recuperação próprias. |
| JUnit e `override_during = plan` | [1.11 GA](https://github.com/hashicorp/terraform/blob/v1.11.4/CHANGELOG.md) | ADOPT | Confirmar casos obrigatórios e rejeitar falhas ou skips. Fixar valores computados que precisam permanecer estáveis no apply de mock. |
| `state_key` | [1.11](https://github.com/hashicorp/terraform/blob/v1.11.4/CHANGELOG.md) | EVALUATE | A fixture local demonstra isolamento e continuidade. Para o upgrade oficial manter o executor CLI e [apply do mesmo plano salvo](https://developer.hashicorp.com/terraform/cli/commands/apply), decisão KEEP LEGACY. |
| Runs paralelos | [1.12](https://github.com/hashicorp/terraform/blob/v1.12.2/CHANGELOG.md), [controle de runs em 1.13](https://github.com/hashicorp/terraform/blob/v1.13.0/internal/command/arguments/test.go) | EVALUATE | `-run-parallelism` limita runs. `-parallelism` controla operações dentro de plan/apply. Estados compartilhados e dependências limitam concorrência. |
| Teardown paralelo | [1.13](https://github.com/hashicorp/terraform/blob/v1.13.5/CHANGELOG.md) | EVALUATE | Duas janelas de destruição medidas em states locais independentes. Preservar serialização no cluster único. |
| Outputs tipados e depreciação de inputs e outputs | [1.15](https://github.com/hashicorp/terraform/blob/v1.15.9/CHANGELOG.md) | EVALUATE | Passagem de input antigo e leitura do output antigo geraram avisos. As interfaces seguiram funcionais. Isolar essa sintaxe de consumidores antigos. |
| Source Git dinâmico | [1.15](https://github.com/hashicorp/terraform/blob/v1.15.9/CHANGELOG.md), [suporte em módulo sob teste em 1.16.1](https://github.com/hashicorp/terraform/blob/v1.16.7/CHANGELOG.md) | EVALUATE | PASS em atualização funcional no ECS, com HCL e lockfile idênticos. Fixar a origem e confirmar commit, árvore e conteúdo antes do plano. Pilotar somente com contratos compatíveis. |
| Version dinâmico do Registry | [1.15](https://developer.hashicorp.com/terraform/language/modules/configuration) | EVALUATE | `version = var.revision` resolve uma versão exata no init. Usar somente com Registry. Preservar o pin do submódulo ECS no fluxo operacional. |
| Grafo Mermaid | [1.16](https://github.com/hashicorp/terraform/blob/v1.16.7/CHANGELOG.md) | ADOPT | Visualizar dependências no summary. A aresta não informa duração, disponibilidade ou ordem efetiva dos eventos. |
| Terraform Policy | [1.17 GA](https://github.com/hashicorp/terraform/blob/v1.17.3/CHANGELOG.md) | DEFERRED | Validação local independente das políticas funcionou. Faltou autorização do engine para o plan. |
| Mock de recursos ephemeral | [1.17](https://github.com/hashicorp/terraform/blob/v1.17.3/CHANGELOG.md) | NOT APPLICABLE no wrapper atual | O provider [Random 3.7.2](https://registry.terraform.io/providers/hashicorp/random/3.7.2/docs/ephemeral-resources/password) expõe schema compatível. O teste usa valores fictícios. |

## Aplicação no módulo compartilhado

O [relatório ECS](certificacao-ecs.md) separa o resultado hospedado do teste local com chave inédita. A decisão EVALUATE refere-se à adoção em outros ambientes. Conservar a exigência mínima do wrapper em 1.6.6. A prova anterior validou o HCL isolado nessa versão. O consumidor com referência constante, os testes modernos e o backend com lock exigem ferramentas apropriadas. Para um state compartilhado, verificar compatibilidade de todos os clientes antes de alterar o mecanismo de lock. Preservar o plano binário como base do gate e tratar divergências de contrato via migração explícita.

## Reprodução independente

As [fixtures isoladas](https://github.com/TomasAlric/containers-modules-ecs-lab/tree/2460bbacb9a5bf70d82ffc24140e4b8ee02d9c3d/fixtures/modern) permanecem na branch de evidências. Use um checkout desse commit em diretório separado. Na raiz desse checkout, com Terraform 1.17.3, Git, Python 3.9+ e acesso aos downloads públicos, execute `python3 fixtures/modern/run.py`. As provas usam cópias temporárias, sem credenciais, backend remoto ou workloads. O único comando de destruição local executa o marcador de tempo em Python na fixture descartável. Os testes de contrato usam os providers HTTP e Random simulados. O módulo [hashicorp/dir/template](https://registry.terraform.io/modules/hashicorp/dir/template/1.0.2) serve ao ensaio de instalação.

Resultados locais em macOS ARM64, saída 0.

- **PASS** nos dois casos de contrato. A mutação do valor ephemeral no diretório temporário provocou falha da postcondition, saída 1 e skip do caso seguinte, como esperado.
- **PASS** na medição de teardown. Com limite 1, as janelas registraram 0 ms de sobreposição. Com limite 2, registraram 504,49 ms em uma amostra com espera sintética de 0,5 s. O teste é sensível à carga do sistema. A medição não estima ganho na nuvem.
- **PASS** no init convencional com dois valores de `revision` no mesmo diretório. A versão 1.0.1 apontou para `ce3c74ac28c2c2e1d2dd855e2ab69f01b61d5d2f` e 1.0.2 para `556bd64989e7099fabb90c6b883b5d4d92da3ae8`. O teste valida as árvores fixadas em [run.py](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/2460bbacb9a5bf70d82ffc24140e4b8ee02d9c3d/fixtures/modern/run.py). Esse caso examina instalação, sem apply do módulo.
- **PASS** na verificação da aresta gerada por `terraform graph -format=mermaid`.

```mermaid
flowchart LR
  terraform_data.child["terraform_data.child"]
  terraform_data.lane["terraform_data.lane"]
  terraform_data.child --> terraform_data.lane
```

## Engine de política

Opcionalmente disponibilize [tfpolicy 0.5.0](https://releases.hashicorp.com/tfpolicy/0.5.0/) e [tfpolicy-plugin 0.5.0](https://releases.hashicorp.com/tfpolicy-plugin/0.5.0/) verificados com SHA256SUMS no PATH. Execute `python3 fixtures/modern/run.py --policy`. O ambiente isolado exclui autenticação e não solicita uma sessão.

**PASS** no `tfpolicy validate` e nos três [testes de metadados simulados](https://developer.hashicorp.com/terraform/policy/reference/test/module) da [política](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/2460bbacb9a5bf70d82ffc24140e4b8ee02d9c3d/fixtures/modern/registry/policies/version.policy.hcl). A versão atual foi aceita e a antiga e a ausente foram rejeitadas. O caso nulo não comprova tratamento de valor ainda desconhecido pelo Terraform.

**BLOCKED** na integração com `terraform plan -policies`. Sem plugin, faltou o executável. Com plugin, o plano vazio retornou 0 com diagnóstico JSON `SetupErrorResult` por falta de entitlement. O script detectou o erro e saiu com 2. Uma avaliação ausente impede inferir aprovação. Rever a habilitação antes de testar enforcement. Esta prova não deve autorizar apply nem substituir a análise do plano.
