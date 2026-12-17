# Release Please com seleção e publicação supervisionadas

## Proposta e publicação

Release Please 17.6.0 determina a versão, os arquivos de release e as notas a partir do manifest e dos commits no primeiro pai da main. O kit compartilhado está fixado em `8a804bd3ac83b182ffa04fc38e35b5cb58dfbc39`. A reconciliação atualiza o mesmo PR com commits que preservam o histórico da branch de release. A política de publicação reutiliza a recuperação idempotente do kit. [Documentação do manifest na versão 17.6.0](https://github.com/googleapis/release-please/blob/v17.6.0/docs/manifest-releaser.md).

O ciclo recomendado integra os PRs selecionados na main, permite acumular duas ou mais mudanças em um único Release PR e pede uma nova avaliação da árvore combinada. Código integrado pode estar na main antes de chegar aos consumidores de tags. Para adiar uma mudança, deixe o PR funcional fora da main. Se a main precisar conter exclusivamente código lançado, uma branch de preparação com controles equivalentes pode separar integração de publicação. Um hotfix isolado após integrar outras features pede decisão de manutenção antes de avançar. [Controle de publicação](../scripts/release/manage.cjs).

```mermaid
flowchart LR
  A[PR funcional com contratos e certificação autorizada] --> B[Owner seleciona e integra]
  B --> C[Push atualiza um Release PR com Release Please]
  C --> D[Owner autoriza a árvore de release para certificação]
  D --> E[Contratos e certificação AWS com cleanup]
  E --> F[Comitê decide e owner integra o Release PR]
  F --> G[Owner despacha publicação com a revisão exata]
  G --> H[Tag e release com certificado]
  H --> I[Consumidor externo verifica e usa a tag]
```

```mermaid
flowchart LR
  PR[PR e CI sem credenciais AWS] --> J[JUnit e plano de teste]
  Q[Dispatch de certificação protegido] --> E[OIDC ECS na região de destino]
  E --> F[Artefato sanitizado e vinculado à tentativa]
  W[Workflow da main no Environment release] --> P[Preflight com token de leitura]
  F --> P
  J --> P
  P --> O[OIDC da role de publicação]
  O --> S[GetSecretValue de AWSCURRENT]
  S --> R[Processo filho com PAT em memória]
  R --> H[Release Please e GitHub]
```

## Ativação, diagnóstico e recuperação

1. Após C0 e C1, confirmar a role dedicada e o Environment `release` com a main protegida antes de ativar `ECS_RELEASE_ENABLED=true`. Despachar `operation=identity` na main. O teste confirma OIDC, a conta esperada e a identidade do PAT perante o GitHub. A API de identidade e a permissão geral de push não enumeram todas as permissões do Fine-grained PAT. A primeira reconciliação operacional comprova as permissões de PR, ref e labels usadas de fato. [Workflow](../.github/workflows/release-management.yml).
2. Push na main reconcilia a proposta. Para repetir, use um novo dispatch `operation=reconcile` da main. O controle compara a baseline oficial com Latest e pausa a reconciliação se a publicação anterior ficou incompleta.
3. Autorizar a certificação da árvore acumulada no C3. Se head, base, metadata, controles, estável ou tentativa de CI divergem, reavaliar e obter a autorização da nova proposta. Registrar run, tentativa, contratos e limpeza. O gate também rejeita prova AWS que teve tentativa mais recente com outro resultado.
4. Após C4, o owner faz squash no Release PR autorizado e despacha `operation=publish` com `pr`, `approved_head`, `approved_tree`, `approved_merge`, `approved_tag`, `certification_run` e `certification_attempt`. O preflight ainda usa o token padrão de leitura. O workflow confirma origem, commit, metadata, árvore, manifesto, notas, execução AWS, plano, limpeza e os contratos mais recentes. Um novo teste de JUnit exige recertificação se alterar a tentativa vinculada. [Gate de evidência](../scripts/release/evidence.cjs).
5. A automação registra uma tag leve para a referência candidata da certificação e publica a tag estável anotada, a GitHub Release e o certificado do kit. Em falha parcial, repetir por novo dispatch com as mesmas coordenadas após confirmar que o squash segue como tip da main e a evidência continua válida. A rotina verifica a tag, release e certificado existentes. Se a main avançou ou os metadados divergem, parar e reconciliar com o owner. Preservar referências já criadas.
6. Em falha de credencial, inspecionar a conclusão do preflight, a assunção da role e o erro sanitizado do writer. Conferir `AWSCURRENT`, estado da conta de publicação, validade do PAT e acesso ao repositório. Rotação cabe ao owner no Secrets Manager, com uma versão válida contendo `github_pat`. Reexecutar `operation=identity` após a rotação e confirmar pelo receipt do job. [API GetSecretValue e permissões exigidas para KMS](https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html).
7. A limpeza de infraestrutura é verificada antes da publicação. Investigar falhas pelo [runbook de recuperação ECS](recuperacao.md).

O job privilegiado carrega scripts da main e o kit fixado antes de resolver credenciais. O PAT vem do Secrets Manager de us-east-1, com leitura direta por nome e sem fallback. O runner mascara o token, e o processo de publicação o recebe apenas por variável de ambiente. Bash, argv, logs, artefatos e outputs ficam sem o valor. O componente GitHub usa uma role distinta da infraestrutura. [Como GitHub Actions forma o subject OIDC quando há Environment](https://docs.github.com/en/actions/reference/security/oidc).

## Reprodução isolada

Com o kit fixado já instalado, executar `KIT_ROOT=/caminho/para/kit node --test scripts/release/test-management.cjs`. A fixture usa branch e tags em um Git remoto bare temporário e respostas de API simuladas. Exercita ausência de proposta técnica, PATCH, atualização da mesma proposta para MINOR, CHANGELOG e manifest, exclusão do PR aberto, tentativa obsoleta, evidência inválida, contenção de replacement e delete, erro de credencial, cleanup e próximo ciclo. Para a recuperação do writer central, executar `node /caminho/para/kit/release/tests/recovery.cjs`. A fixture central injeta falha antes e depois da tag, falha ao enviar o certificado e alteração de metadados. [Teste do controlador](../scripts/release/test-management.cjs).


### Verificação de leitura de artefatos

Em uma execução autorizada de `operation=identity`, forneça o ID de um ZIP JUnit de contratos bem-sucedidos da main, ainda dentro da retenção, em `probe_artifact_id`. O preflight verifica o arquivo com o token de leitura do job. O passo protegido repete o GET com o PAT do Secrets Manager e exige que o ZIP tenha o digest publicado pelo GitHub. O modo de identidade encerra após essa leitura. [Permissões exigidas pelo GitHub](https://docs.github.com/en/rest/actions/artifacts#download-an-artifact).

Se o preflight passar e a leitura do PAT falhar, o owner pode conferir o Fine-grained PAT existente nas configurações do GitHub. Caso falte a permissão de repositório Actions, selecionar Read-only e repetir o teste. Preserve as demais permissões, o escopo do repositório e o secret. A leitura bem-sucedida comprova acesso ao artefato e a tela do PAT confirma o nível configurado.
