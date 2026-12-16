# Recuperação operacional do laboratório ECS

O [workflow manual](../.github/workflows/ecs-live.yml) usa a main atual e o [executor](../scripts/certify.py). O backend é exclusivo do laboratório, em sa-east-1. Uma sessão de outro ambiente ou um state com identidade desconhecida interrompe o procedimento.

## Escolha pela situação observada

| Situação | O que pode ocorrer | Decisão |
|---|---|---|
| Exceção controlada | Python ainda pode reinicializar o consumidor e executar o bloco final. A falha de origem permanece no run | Conferir o erro, o plano de limpeza e o inventário. A [prova da primeira rodada](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49727974087) terminou vermelha e recuperou o ambiente |
| Cancelamento do job | O runner sinaliza o processo de entrada e pode encerrar a árvore antes da limpeza | Aguardar término, conferir lock e propriedade. Acionar recuperação independente somente com inventário conciliado |
| Perda abrupta do runner | O bloco final pode nunca executar. Pode haver recurso sem registro completo ou escrita parcial | NOT_EXECUTED. Tratar como incidente de reconciliação, sem inferir que a instalação ou destruição terminou |
| Falha de cleanup | Pode sobrar parte da associação, da espera ou do cluster. Os testes de recusa de estado divergente são SIMULATED | Preservar falha, revisar o último serial e os recursos restantes. Repetir a limpeza somente após resolver a causa. Nenhuma falha destrutiva deliberada em AWS |
| Lock residual | A chave atual de lock continua visível após término do processo | NOT_EXECUTED como falha induzida. Suspender novas operações e identificar o detentor com o owner. Não apagar a chave ou usar desbloqueio automático. Versões antigas com marcador de remoção atual são histórico |

O [cancelamento documentado do GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-cancellation) sinaliza primeiro a entrada da etapa e pode escalar até encerrar os subprocessos. O resultado do runner e o inventário AWS respondem a questões diferentes. Não use cancelamento como rotina de limpeza.

## Sequência de recuperação

1. Interrompa novos dispatches. Confira o número do run, a tentativa, a referência, a árvore, os jobs e a conclusão. Verifique se não há job ativo ou operação local usando a chave. Não altere a main enquanto recupera o mesmo cenário.
2. Confirme a identidade do operador, a conta autorizada por fonte independente, a role e a região. Verifique a última versão da chave de state, a presença atual de `.tflock` e os marcadores de remoção no S3. Não imprima credenciais, números de conta, o conteúdo do lock ou o state.
3. Concilie o state com a API. Compare nome, ARN, região, tags `ManagedBy` e `LabRun`, cluster, associação e espera. Confira o lineage do cenário. Valide que o cluster não possui serviços ativos, tasks pendentes ou em execução, nem instâncias registradas. Se a identidade estiver incerta, se faltar state para recurso ativo ou se houver workload, pare e peça reconciliação ao owner. Não importe recursos, restaure versão anterior nem apague objetos automaticamente.
4. Com o run encerrado, sem lock atual, propriedade confirmada e main revisada, acione a limpeza em um runner independente. O modo cleanup não exige que o modo probe retorne verde quando ainda há recursos. O probe exige ambiente disponível e recusará um inventário ocupado.

```bash
gh workflow run ecs-live.yml --ref main -f mode=cleanup
gh run list --workflow ecs-live.yml --limit 3
```

5. Confirme a sessão OIDC do novo job, o checkout verificado e, se houver recursos, o plano salvo exclusivamente de deleção do conjunto gerenciado. Compare o digest com a confirmação do apply. Confirme ausência de gerenciados, cluster INACTIVE ou MISSING e ausência de lock corrente. Registre o resultado da recuperação separado do run original. Se falhar, volte à reconciliação e não inicie nova instalação.
6. Preserve as versões de state, role, bucket, OIDC e role de serviço existentes. Não confunda o grupo de concorrência do Actions com o lock do Terraform. Um plano e seu apply são operações separadas no backend. A verificação do binário continua obrigatória.

## Primeira utilização

Com Terraform 1.17.3, `state pull` pode retornar um state v4 em memória, serial 0, lista de recursos vazia e lineage vazio antes de haver objeto. Nessa condição, `state list` pode terminar com saída 1. O inventário corrigido evita chamar list para a lista vazia. Erros de leitura, formato inesperado ou inventário não autorizado bloqueiam a execução. Não inicialize artificialmente o state operacional para testar essa condição. O ensaio desta rodada usou outra chave sem alterar permissões.

## Referência de recuperação testada

**PASS** na [recuperação independente](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49738095513). O novo job assumiu a role por OIDC, conferiu as identidades e aplicou exclusivamente a remoção dos três objetos. O SHA256 do plano aprovado e aplicado foi `2f065efac22ebd95013ec0d6245876af222ebdbfad00787d4a2c932024a8fb4c`. O serial 32 terminou vazio, sem lock ativo. A API ECS confirmou INACTIVE. A perda abrupta do runner ficou **NOT_EXECUTED**. O cancelamento cooperativo do Actions não reproduz uma falha física do host.

Os [resultados das duas tentativas](certificacao-ecs.md) separam a janela não confirmada do [cancelamento real](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/49737690079). Uma recuperação bem-sucedida não altera o estado cancelado da execução de origem.
