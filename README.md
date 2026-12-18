# Containers Products · ECS Lab

Laboratório de certificação de um módulo ECS com Terraform 1.17.3. O wrapper usa o [submódulo público ECS Cluster 7.9.0](https://github.com/terraform-aws-modules/terraform-aws-ecs/tree/v7.9.0/modules/cluster).

O padrão é associar FARGATE. A opção `include_spot` acrescenta FARGATE_SPOT mantendo a estratégia padrão. O laboratório não executa tasks, serviços ou instâncias.

O wrapper gerencia as tags de propriedade e `Product = "Containers Products"`. Essas chaves prevalecem sobre valores da mesma chave no mapa do consumidor.

## Resultados e decisões

- [ADR-004 · Testes de infraestrutura — referência pública](docs/ADR-004-Testes-Infraestrutura/index.md)
- [Homologação integrada e checkpoints](Homologacao-Integrada-ECS.md)
- [Runbook de release e isolamento](docs/operacao-release-ecs.md)
- [Certificação AWS pré-merge, impacto de contratos e custo do preview](Certificacao-ECS-Infraestrutura.md)
- [Medição anterior à autorização das candidatas](https://github.com/TomasAlric/containers-modules-ecs-lab/blob/ffe3a91235287b75904d9d1110582cf8231e9176/Certificacao-Pre-Merge-ECS.md)
- [Homologação ECS, evidências e tempos](docs/certificacao-ecs.md)
- [Operação, interrupção e recuperação](docs/recuperacao.md)
- [Arquitetura e decisões da V2](docs/adocao.md)
- [Matriz Terraform 1.6 a 1.17](docs/terraform-1.17.md)
- [Proposta de proteção da main para o owner](docs/governanca.md)

A revisão operacional avaliada foi `006447af7583bbc0995f80a577dd77f9f6cdc797`. Uma mudança apenas documental também gera outro SHA. Para repetir o upgrade funcional, mantenha a baseline anterior à tag Product e confira o diff funcional até a main atual. A conclusão de um run não se transfere automaticamente a outro commit.

## Contratos locais

Com Terraform, Git e Python 3 disponíveis, execute na raiz do repositório.

```bash
bash scripts/contracts.sh
```

Use Terraform 1.17.3 para a suíte. O script isola o diretório pessoal e o ambiente dos subprocessos, roda testes Python, 11 contratos sintéticos, quatro cenários de Git local e quatro testes do wrapper com AWS e Time simulados. A inicialização requer acesso ao Registry e ao GitHub. Não forneça credenciais AWS para esses testes.

O verificador exige os seis XMLs JUnit desta tentativa, confere nomes e totais e rejeita falhas, duplicatas e casos pulados. O CI de contratos arquiva somente esses XMLs quando a suíte passa. Nos planos simulados, a lista de recursos deve conter apenas o cluster, a associação e a espera local. A estratégia é FARGATE com peso 1 e base 0 mesmo quando a associação inclui Spot. A verificação inclui as tags de propriedade e Container Insights desabilitado. Esses planos representam instalações simuladas. A atualização real e a limpeza pelo backend exigem validação separada.

O submódulo 7.9.0 instalado é conferido contra o commit `19e7a5dec5a2f5d052c7896654c9fd512e4ea0c8` e a árvore `0b5246ecc9d31b9129d1e5def9c1a8a6b2e29811`. Os locks incluem os pacotes assinados dos providers para Linux AMD64 e macOS ARM64. Uma mudança da versão exige revisar as referências e os checksums.

## Piloto AWS em sa-east-1

A execução real é manual e só funciona após revisão e integração dos workflows na `main`. Proteja a branch. A confiança OIDC se aplica a jobs dessa branch que possam solicitar um token. Revise mudanças dos workflows, scripts e módulos antes de integrar. Não configure Environment no job AWS sem rever o subject.

### Preparação no computador do owner

Use Python 3.9+, AWS CLI v2 com perfil pessoal autorizado e GitHub CLI autenticado com acesso ao repositório. A correção de permissões de publicação de workflows precisa ocorrer no GitHub, separadamente da AWS. O script abaixo exige o ID da conta pessoal obtido previamente de fonte confiável, por exemplo do console AWS. Faça a conferência local e não publique a saída do bootstrap.

```bash
export PERFIL=default
export CONTA_PESSOAL=SUBSTITUA_PELOS_12_DIGITOS
python3 scripts/bootstrap.py --profile "$PERFIL" --account "$CONTA_PESSOAL"
```

O comando acima lê STS, IAM, GitHub e a existência do bucket. A simulação não escreve. Aplique somente depois de conferir conta, trust, recursos e custos. O bootstrap exige o provedor OIDC do GitHub já configurado com audience sts.amazonaws.com e recusa a alteração de uma role divergente. O comando abaixo permite criar um bucket dedicado privado e versionado, além da service-linked role padrão do ECS, caso ainda não existam. Para recusar qualquer uma dessas criações, omita o respectivo parâmetro.

```bash
python3 scripts/bootstrap.py --profile "$PERFIL" --account "$CONTA_PESSOAL" --apply --create-bucket --create-ecs-slr
```

A role da pipeline é ContainersModulesEcsLab-1498701422. O setup registra no GitHub apenas o ID da conta e o nome do bucket como secrets LAB_AWS_ACCOUNT e LAB_STATE_BUCKET. Valores existentes são preservados. Não há upload de credenciais locais, alteração da role do watcher ou provisionamento do cluster no bootstrap. Verifique alterações parciais caso a preparação falhe.

### Execução manual

Execute na raiz do clone. Confira o resultado de cada run antes do próximo. Antes de criar a role, execute o modo `identity` para conferir o subject da main. Com a role configurada e a revisão de teste `a98b42ddcc1ca24c0f42fc121b295d4696aa4ca0` em `lab/oidc-denial`, o modo `denied` nessa branch exige AccessDenied do STS. Nenhum desses dois jobs faz checkout ou executa Terraform.

```bash
gh workflow run ecs-live.yml --ref main -f mode=probe
gh run list --workflow ecs-live.yml --limit 3
```

O probe autentica via OIDC, confere STS, inicializa o backend e verifica se o state e o nome do cluster estão livres. Na prova isolada com chave inédita, init e inventory retornaram sem criar versões. O state v4 vazio em memória veio com serial 0 e lineage ainda vazio. Erro de acesso deve interromper a leitura. A sequência entre dispatches é manual. Somente depois de um probe verde na mesma revisão aprovada, execute a certificação.

```bash
gh workflow run ecs-live.yml --ref main -f mode=lock
gh workflow run ecs-live.yml --ref main -f mode=greenfield
gh workflow run ecs-live.yml --ref main -f mode=certify
```

Execute um comando por vez. Em uma chave inédita, o Terraform pode retornar um inventário vazio sem persistir o state. Para comparar o objeto, a prova usa a versão e o ETag no S3, incluindo a ausência inicial da chave. O modo `lock` usa dois `plan -refresh-only` no Linux. Ele pausa o primeiro enquanto o lock existe, exige a recusa do segundo e retoma o primeiro no bloco final. Confere a saída do processo, a liberação normal e o state inalterado. O modo `greenfield` instala e limpa. O modo `certify` sem SHA recria uma baseline e altera somente o input Spot. Com SHA anterior, altera apenas o código e encerra após a verificação da tag de produto. Cada execução começa sem recursos gerenciados, com uma chave de backend reservada e serialização no Actions. Os registros do state persistem entre execuções.

O teste opcional `recovery` provoca um erro controlado após verificar a criação e tenta reinicializar e limpar no bloco final. A execução deve ficar vermelha. Verifique a limpeza separadamente pela API e pelo state. Evite novas criações se houver resíduos.

A certificação cria exclusivamente o cluster vazio cp-ecs-lab-1498701422, associa FARGATE, confere a API do ECS e a idempotência. Depois habilita a associação FARGATE_SPOT e confere novamente. Não há execução de workloads. Os planos são salvos e validados antes do apply. A atualização do input Spot exercita uma mudança na configuração. Nenhum desses cenários comprova agendamento.

A segunda revisão acrescentou apenas a tag fixa `Product = "Containers Products"` ao wrapper. Para repetir a prova com o mesmo contrato, informe em `baseline_sha` o SHA completo da primeira revisão da main, sem essa tag. O executor exige uma atualização in-place limitada à adição dessa tag, com os mesmos inputs e state. Um no-op, uma substituição ou uma mudança da associação nessa etapa bloqueiam a operação. A alteração de Spot tem plano separado. O processo compara lineage, ARN e IDs e confere a tag na API.

```bash
SHA_ANTERIOR=929b617610c5e26c48e528261be146e191dfdf71
gh workflow run ecs-live.yml --ref main -f mode=certify -f baseline_sha="$SHA_ANTERIOR"
```

### Limpeza e recuperação

Consulte o [guia de recuperação](docs/recuperacao.md) antes de agir. A limpeza no final tenta destruir os recursos gerenciados e verifica o inventário e a ausência ou inatividade do cluster. Caso o runner seja interrompido, verifique se a execução anterior terminou e use a mesma main revisada.

```bash
gh workflow run ecs-live.yml --ref main -f mode=cleanup
```

Em caso de falha, confira a execução, o lock e a última versão do state no bucket. Sem state correspondente, com identidade divergente ou com workloads existentes, a automação recusa a exclusão. Não force desbloqueio, remova state ou apague recursos sem reconciliar a propriedade. O ARN do ECS contém o nome do cluster e sozinho não demonstra continuidade. A política bloqueia substituições e o teste também compara o lineage.

O bucket, versões dos objetos, secrets, role da pipeline e eventual role de serviço permanecem após a certificação. Armazenamento, requests do S3 e outros serviços utilizados podem gerar cobrança. Revise retenção e descomissionamento quando encerrar o laboratório. A role da pipeline não pode apagar o objeto do state ou o bucket. Este fluxo não publica releases nem cria tags.
