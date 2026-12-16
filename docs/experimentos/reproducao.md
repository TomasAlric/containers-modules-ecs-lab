# Como conferir o piloto

[Resultado](../../Certificacao-Pre-Merge-ECS.md) · [protocolo](ganhos.md) · [execuções](execucoes.csv). Observações em 16/12/2026 UTC. Os links de comentário são vivos. Os horários e tentativas abaixo fixam o recorte.

## Identidade

O controle inicial foi `3a3f9251c99367f56ef812df137b9bd47769a8c1`, árvore `d74e97a46658cf37e824638f1abde19a76ca2638`. A referência central na main era `ff9f5a8092302751a35a130dddd0365eea36bcd0`. Usamos o [kit fixo de evolução](https://github.com/TomasAlric/terraform-module-release-please-poc/tree/8a804bd3ac83b182ffa04fc38e35b5cb58dfbc39/kit/release) e consultamos o [módulo de adoção](https://github.com/TomasAlric/abc-modules-ecs-cluster/tree/7e2c444168a12fe3a18e28c1f24d67f2723828af) sem escrita em ambos. A [configuração instalada](../../.release/installation.json) seleciona preview. As seções de changelog e o incremento pertencem à estratégia Terraform do Release Please 17.6.0. Testes, identidade dos candidatos, autorização e apresentação são funções do laboratório.

| Squash | Finalidade | Main | Árvore |
|---|---|---|---|
| [#5](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/5) | Baseline e protocolo | `5d9fa99b081abb6dfd7cf392a699dd4da55b9835` | `41392933a240fb7c72053cf976d514626ba4124d` |
| [#6](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/6) | Piloto e preview | `51a441f3ad4090c9d36c2398e18a1aca3b0b4f64` | `f7560a8a4b64622875b44f8955cbe7ef3e4a1772` |
| [#10](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/10) | Sinal de metadados | `b47e6b2c8cdc762b27ca9efa04a259af870e6af3` | `e4e1afd8b72949a09d45b7f8817fcd4ba30bce51` |
| [#11](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/11) | Invalidação de base | `6b6a35936a6f219280b82f1c191eabde0761d523` | `8f4a733b0f7d5c3c7195fb38cab69d0c4bb28c9b` |

O [CI da main](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745843204) passou. A [release 484407490](https://github.com/TomasAlric/containers-modules-ecs-lab/releases/tag/v1.0.0) veio do squash #5 após [probe](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742921159) e [Greenfield](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49743027048). A tag foi resolvida pelo Git e instalada pelo Terraform no commit e árvore da linha #5. O wrapper, versões e lock de raiz permanecem idênticos nessa estável e na linha #11. O Environment release está limitado à main. O secret de publicação estava ausente na consulta e o preview é independente dele. Não houve tag de RC. A revisão candidata é o SHA completo. A política corresponde à árvore da linha #11.

| PR e comentário | Head | Árvore do head | Contratos, tentativa 1 | Arquivo dos seis JUnit e digest conferido |
|---|---|---|---|---|
| [#7](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/7#issuecomment-7762929711) | `71d73daa3637a745ad475c140b7364b434f11df1` | `788fdced337a7864e4b18bb4c8de68c45b8eae4d` | [49745978574](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978574) | [16974795653](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978574/artifacts/16974795653) · `sha256:452702bef5d5d1b330e286e7134f069a6cf7c6db8063e391e59aa559a2dce6ab` |
| [#8](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) | `35b0fb32fb29c93a8647e939ad3f40259d630e4a` | `a1558c1ca00407148d716635b8b9f9f05f92ef5e` | [49745980154](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154) | [16974443094](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745980154/artifacts/16974443094) · `sha256:5ecccbfa454b8e545cc4683ee90dafc90dcbfec2353a82197edd9299f7af9459` |
| [#9](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/9#issuecomment-7762941243) | `8c95278ef48c38374f143aec65d16d239001f372` | `c611a30a6de3036593e10991c5bfa38c70c80f77` | [49745978072](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978072) | [16974606451](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745978072/artifacts/16974606451) · `sha256:6d62e384b0533a9837365cb3ea168542c2f58921830ab0c03af8624b03574137` |

Propostas do GitHub observadas em RUN `290849c426275bb2991e208f37c156d019aa701a` e BUILD `bb6eadec3ec9fafaf1ff774cac23054aa72675c9`. Cada uma tinha os pais main e head nessa ordem e a mesma árvore do head. O arquivo JUnit tem retenção de 14 dias. O job valida antes do upload. Foi feita conferência independente do ZIP, digest e inventário para os três heads. O preflight automático confere a tentativa do job e metadados do artefato. Não reabre o ZIP nem emite certificado de publicação.

## Desempenho e intervenções

| Evento | Origem | Gatilho + fila até início | Job | Até conclusão do run | Primeiro diagnóstico útil |
|---|---|---|---|---|---|
| [#5 peso alterado](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742595650) | 07:18:51 | 4 + 3 s | 24 s | 32 s | Erro de estratégia em 30,3 s |
| [#5 correção](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49742736023) | 07:19:48 | 3 + 3 s | 29 s | 36 s | Contrato verde, sem efeito de upgrade |
| [#7 abertura](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745101984) | 07:35:13 | 4 + 3 s | 33 s | 40 s | Comentário às 07:35:40, 27 s |
| [#8 abertura](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745113166/attempts/1) | 07:35:17 | 4 + 2 s | 29 s | 36 s | Comentário às 07:35:30, 13 s |
| [#9 abertura](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745123961) | 07:35:22 | 3 + 3 s | 33 s | 40 s | Comentário às 07:36:12, 50 s |

Segundos desde o evento até o fim do run incluem finalização. O GitHub publicou a síntese com CI final às 07:36:32, 07:36:22 e 07:36:12 respectivamente, após 79, 65 e 50 s. Um preview em andamento pode atender vários PRs. No head sincronizado, os runs de contratos criados às 07:41:06 terminaram às 07:41:40, 07:41:42 e 07:41:30. No #7 e #8 a autorização ficou visível às 07:42:07 e 07:42:00. É uma solicitação. Nenhum tempo humano foi cronometrado.

O CSV mede desde a primeira mutação até o [último reconciliador do ensaio](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746236456) às 07:43:36. Exclui a entrega documental posterior. Cada linha traz o SHA associado ao evento. Para o reconciliador consultar também a base carregada e o comentário. Em rerun, `utc` é o início da tentativa. `first` é o primeiro job com runner atribuído e passos, em branco se nenhum. Parede por tentativa é fim menos início. Apenas jobs alocados contam em `runner_s`. Cancelamentos na fila sem runner têm zero.

- 55 tentativas de 54 runs, 33 jobs alocados e 1.110 s de runner. Janela de 1.481 s com desenvolvimento e espera incluídos. 28 sucessos, 4 falhas, 4 falhas de inicialização, 13 cancelamentos e 6 skips. Os 35 eventos de preview consumiram 448 s de runner. Nenhum skip equivale a aprovação.
- Implantação inicial até a baseline, 5 runs, 6 jobs e 263 s de runner. O Greenfield isolado durou 163 s de parede e 154 s de runner. Primeiro e último marcos observáveis de estado vazio às 07:22:33 e 07:24:23. ACTIVE registrado às 07:23:43. O tempo ativo exato não é amostrado. Limite superior observado de aproximadamente 1,84 min para o ciclo nessa janela. Cobrança não consultada.
- Implantação técnica adicional, seis jobs de contratos dos PRs #6, #10, #11 e respectivas mains, 185 s no total. O custo de preview é compartilhado. Evitar somá-lo duas vezes. Na janela após sincronização, desde 07:41:06 até 07:43:36, 18 tentativas, 9 jobs, 234 s de runner e 150 s de parede. Inclui 86 s de contratos correntes, 27 s de repetição deliberada do head anterior, 6 s de sinais e 115 s de preview. Não é uma previsão por PR.
- Por cenário concluído de contratos houve zero dispatch, autorização AWS, publicação e limpeza manual. O controle de peso exigiu uma investigação e um push de correção. O avanço da base motivou três sincronizações e três recertificações de contratos. Uma repetição antiga foi provocada para testar descarte. Houve duas correções técnicas do reconciliador e uma correção local de providers. Perfis RUN e BUILD foram previstos juntos, sem alteração posterior no executor para acomodar a segunda feature. Isso não mede custo de generalização a um terceiro perfil.
- No Greenfield da baseline houve um dispatch e uma publicação explícita, além do probe separado. A certificação anterior de main exigia um dispatch por cenário e nenhuma edição de HCL para trocar versões. O caminho novo prevê revisão do diff e uma autorização por SHA, com um dispatch por candidato cobrindo os dois cenários. Não há comparação humana concluída. Permanecem análise de falhas, seleção, revisão e decisão de publicação. Não houve intervenção de recuperação da AWS no ensaio.

## Antes e depois no mesmo BUILD

Head `59c8667dbb1fa01e9888ca4dd2340f927a78d41a`. A apresentação anterior foi reproduzida localmente com [impact.py](../../scripts/impact.py) inalterado e contratos desse head. Segue o trecho do Job Summary.

> ### Impacto para o consumidor
>
> Impacto contratual desconhecido. Revisar a diferença do HCL com a base.
>
> **SIMULATED** · 4 contratos do wrapper. Cada instalação simulada prevê três criações (cluster, associação e espera). Padrão FARGATE. O opt-in associa FARGATE_SPOT e mantém a estratégia.
>
> Upgrade real, substituições, continuidade, cleanup AWS e versão futura ainda sem evidência neste CI.

Área visível do [comentário real](https://github.com/TomasAlric/containers-modules-ecs-lab/pull/8#issuecomment-7762926418) capturada às 07:36:22.

> ## Release & Certification
>
> **⏳ Owner · revisar e autorizar o SHA para AWS.**
>
> fargate_weight · novo input opcional e output, padrão 1. O consumidor padrão mantém os inputs.
>
> Estável **v1.0.0** · PR **MINOR v1.1.0** · main **NONE**
> Previsão após este PR · MINOR v1.1.0
>
> Contratos · passou · 19 casos Terraform, AWS e Time simulados
> Greenfield e Brownfield sem confirmação atual. Operações, substituições e exclusões sem prova de plano.
> Sem provisionamento nesta tentativa. Limpeza não executada.
> Workloads e disponibilidade não avaliados.
>
> [CI](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745113166/attempts/1)

A contagem usa respostas completas. No summary a cobertura de mocks está clara. Ele pede revisão do HCL sem informar o que fazer para obter a certificação. No comentário há contrato, edição necessária, cobertura, situação da limpeza com próxima ação e previsão. Falta a operação efetiva do upgrade. Um clique leva ao CI. Nenhum link substitui o plano ausente. Utilidade percebida não medida.

## Falhas e retestes

- Na montagem, o kit recusou a matriz com campo de cleanup incompatível e a lista de arquivos incompleta. Cleanup continua obrigatório no código. O exemplo e versions.tf constam da lista revisada. O teste local do consumidor adicional inicialmente tentou configurar o provider AWS sem sessão. A declaração explícita dos providers na raiz e dos mocks no run corrigiu isso. Foram repetidas as suítes limpas.
- [O evento inicial](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745101667) falhou antes do job. O comportamento é compatível com a [política pública do GitHub](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target). O PR #10 removeu esse gatilho. [O sinal sem permissões](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746053102) passou.
- [A base defasada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745518755) bloqueava autorização e atualização. O PR #11 comparou a main consultada com a base observada. O [reconciliador](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745809265) carregou a main corrente e invalidou as três propostas. O mesmo ID do bot permaneceu em cada PR.
- No head documental, a edição às 07:41:32 alterou o título para fix e o corpo. O [preview](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746044745) registrou PATCH às 07:41:53. A volta a docs às 07:42:31 restaurou NONE às 07:42:40. A [tentativa antiga](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49745113166/attempts/2) de BUILD terminou às 07:42:45. O [resultado posterior](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49746236456) manteve o run do head atual e o comentário #7762926418 sem nova escrita. A prova cobre contratos e apresentação. Não houve aprovação AWS a invalidar.

## Reprodução sem credenciais AWS

Use uma cópia limpa de cada revisão e Terraform 1.17.3. O script de contratos restringe o ambiente por processo. Os testes do consumidor conhecido comparam uma chamada sem o argumento novo. O output de observação foi adicionado uma vez ao consumidor de teste antes das duas trocas. Ele não é exigido dos consumidores existentes.

```bash
bash scripts/contracts.sh
python3 -B scripts/test_candidate.py
python3 -B scripts/test_junit.py
python3 -B docs/experimentos/pares.py -plugin-dir="$PWD/.terraform/providers"
```

Para repetir exatamente os pares, usar o consumidor do commit #5 e o script da linha #6. O primeiro ensaio literal foi corrigido porque mesmo uma constante sem uso precisava de valor no init. O script fornece o SHA inicial nos dois caminhos. O fixture local não usa backend remoto. Para o wrapper com 1.6.6, em outra cópia isolada, usar somente `terraform init -backend=false -lockfile=readonly` e `terraform validate`. Ambos passaram em RUN e BUILD. O teste integral usa 1.17.3.

Para o preview, no checkout confiável da main com GitHub CLI de leitura, carregar o kit de [installation.json](../../.release/installation.json) em diretório temporário. O modo batch relê os PRs ainda abertos e a base remota. Uma mudança posterior de identidade altera o resultado.

```bash
set -eu
work=$(mktemp -d)
rev=8a804bd3ac83b182ffa04fc38e35b5cb58dfbc39
git init -q "$work/source"
git -C "$work/source" fetch --depth=1 https://github.com/TomasAlric/terraform-module-release-please-poc.git "$rev"
test "$(git -C "$work/source" rev-parse FETCH_HEAD)" = "$rev"
git -C "$work/source" archive FETCH_HEAD kit/release | tar -x -C "$work"
export KIT_ROOT="$work/kit"
npm ci --prefix "$KIT_ROOT/release" --ignore-scripts --no-fund --no-audit
node scripts/pr/test_preview.cjs
node scripts/pr/preview.cjs --batch 7 8
```

Foram conferidos fix, feat, docs, chore e feat com quebra, além do descarte de conclusão anterior. Resultado do lote simulado `v1.1.0`. O Git produziu a árvore local `c23d133c1c499ddd494fd65444d85d2627118354` com `git merge-tree --write-tree 71d73daa3637a745ad475c140b7364b434f11df1 35b0fb32fb29c93a8647e939ad3f40259d630e4a`. Em uma cópia exportada por git archive, passaram 37 testes Python, os 19 testes principais e os três de interação. O consumidor adicional avisou que a combinação não possui perfil. O executor recusa AWS nesse caso. Nenhum merge ou autorização dessa árvore está implícito.

### Contratos adicionais locais

O trecho abaixo foi executado em diretório de testes separado após init, com ambiente limpo, por `terraform test -test-directory=profile-check`. Guardar como `profile-check/inputs.tftest.hcl`. Executar os dois primeiros runs no #7, os quatro últimos no #8 e todos na cópia conjunta. Os resultados foram 2/2, 4/4 e 6/6, respectivamente. Estes casos extras não pertencem ao artefato obrigatório de Actions.

```hcl
mock_provider "aws" {}
mock_provider "time" {}
variables { name = "cp-ecs-lab-mock" }
run "blank" {
  command = plan
  variables { tags = { "  " = "value" } }
  expect_failures = [var.tags]
}
run "valid" {
  command = plan
  variables { tags = { Team = "example" } }
}
run "weight_zero" {
  command = plan
  variables { fargate_weight = 0 }
  expect_failures = [var.fargate_weight]
}
run "fraction" {
  command = plan
  variables { fargate_weight = 1.5 }
  expect_failures = [var.fargate_weight]
}
run "above" {
  command = plan
  variables { fargate_weight = 1001 }
  expect_failures = [var.fargate_weight]
}
run "max" {
  command = plan
  variables { fargate_weight = 1000 }
  assert {
    condition     = output.fargate_weight == 1000
    error_message = "Peso divergente."
  }
}
```

### Semântica do plano local

Usar Bash com `PYTHONPATH="$PWD/scripts"` exportado na raiz confiável e um ambiente sem sessão AWS. O exemplo é inteiramente local e temporário. A variável alterna a exposição de um output para isolar a semântica do binário. Não é prova de upgrade por Git. O no-op devolveu applyable falso, o output retornou create e applyable verdadeiro. O plano pós-apply foi vazio e não restaram recursos locais.

```bash
set -euo pipefail
dir=$(mktemp -d)
cd "$dir"
trap 'rm -rf "$dir"' EXIT
cat > main.tf <<'TF'
resource "terraform_data" "control" {
  input = 1
}
variable "show_weight" {
  type = bool
  default = false
}
output "fargate_weight" {
  value = var.show_weight ? 1 : null
}
TF
terraform init -input=false >/dev/null
terraform apply -auto-approve >/dev/null
for phase in noop output; do
  if [ "$phase" = output ]; then export TF_VAR_show_weight=true; fi
  terraform plan -out=p >/dev/null
  sha=$(shasum -a 256 p|cut -d' ' -f1)
  terraform show -json p | python3 -B -c 'import json,sys,certify as c
p = json.load(sys.stdin)
c.complete_plan(p,sys.argv[1])
c.compatible_outputs(p,sys.argv[1])
assert all(r["change"]["actions"]==["no-op"] for r in p["resource_changes"])
print(sys.argv[1],"applyable",p["applyable"],"output",p["output_changes"]["fargate_weight"]["actions"])' "$phase"
  if [ "$phase" = output ]; then
    test "$sha" = "$(shasum -a 256 p|cut -d' ' -f1)"
    terraform apply p >/dev/null
    test "$(terraform output -json fargate_weight)" = 1
    echo "digest $sha"
  fi
done
terraform plan -detailed-exitcode >/dev/null
terraform destroy -auto-approve >/dev/null
test -z "$(terraform state list)"
```
