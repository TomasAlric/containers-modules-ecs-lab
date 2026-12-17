# Estabilização após o squash de uma release

## Incidente observado

No squash do #17 às 16:56:24 UTC, o manifest mudou para `1.1.0`. O [ECS Preview 50107269652](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107269652) e o [ECS Release Please 50107270087](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107270087) começaram antes da publicação às 16:57:37 UTC. Ambos consultaram o resolvedor estrito de baseline com o manifest atualizado. O writer registrou falha na leitura de `git/ref/tags/v1.1.0` no preflight, antes de OIDC ou PAT. O preview registrou a falha genérica antes de calcular e gravar comentários. O [dispatch C4](https://github.com/TomasAlric/containers-modules-ecs-lab/actions/runs/50107344074) passou depois dessa janela.

## Correção em revisão

O preview e o preflight agora consultam o observador exportado na central. Essa leitura verifica a identidade do merge, a prova C3 existente e a versão anterior quando o manifest aponta para uma publicação em preparação. O preview registra `awaiting-publication` e espera. O preflight libera OIDC e leitura do PAT apenas com saída afirmativa para um caminho autorizado. A publicação parcial compatível é sinalizada para recuperação pelo dispatch protegido. Divergência, evidência ausente ou inválida e falhas de acesso continuam encerrando a operação com erro. A receita de tag anotada é única e o writer mantém a mesma verificação.

Uma conclusão bem-sucedida do dispatch de publicação confiável na main volta a acionar o preview. O preview ainda valida tag, Latest e certificado antes de retomar. Merges funcionais continuam apenas reconciliando a proposta. O caminho de publicação supervisionada mantém os parâmetros e validações C4.

## Avaliação do fluxo futuro

```mermaid
flowchart TD
  F["Merge de feature na branch protegida"] --> R["Reconciliar a proposta acumulada"]
  R --> C["Certificar a árvore do Release PR"]
  C --> M["Comitê autoriza o squash protegido"]
  M --> S["Ler manifest, refs e evidência"]
  S --> W["Espera certificada"]
  S --> E["Falhar em evidência inválida ou divergente"]
  S --> P["Sinalizar recuperação quando artefatos parciais coincidem"]
  W --> D["Hoje: dispatch do owner valida a mesma prova"]
  D --> PUB["Writer idempotente publica a versão"]
  PUB --> V["Preview lê e verifica o baseline"]
```

A fixture do laboratório reconstrói o Release PR acumulado e confirma que o detector pós-merge entrega o mesmo artefato lógico do autorizador C4. A fixture central cobre os estados e a suite de recuperação executa o writer contra Git e API locais, inclusive com falhas parciais injetadas. Para publicação automática futura, a menor mudança é conectar o resultado verificado de C4 do evento protegido ao mesmo writer, sob ativação revisada do módulo. Essa conexão não foi ativada no laboratório. Nenhum teste AWS anterior precisou ser repetido nesta rodada.

## Dependência da central

O laboratório fixa a central Containers Products em `a52ced224fd958eb352626ed42af4313c945d36e` para preview, certificação e publicação supervisionada. O carregador confere o commit remoto antes de importar o kit. A instalação limpa passou na matriz hospedada da central. [Evidências da central](https://github.com/TomasAlric/containers-terraform-certification/blob/a52ced224fd958eb352626ed42af4313c945d36e/docs/certification-evidence.md)
