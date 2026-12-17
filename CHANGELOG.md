# Changelog

## [1.1.0](https://github.com/TomasAlric/containers-modules-ecs-lab/compare/v1.0.0...v1.1.0) (2026-12-17)


### Correções

* reject blank ECS tag keys ([dd5b528](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/dd5b528afeba5d683391c3b3bce120d01c936602))


### Funcionalidades

* expose the Fargate strategy weight ([6710569](https://github.com/TomasAlric/containers-modules-ecs-lab/commit/6710569246ab37721207a239a5e5e5a8a490ff95))

## 1.0.0 (2026-12-16)

Primeira referência estável do laboratório. O módulo cria um cluster ECS vazio, associa FARGATE, expõe a associação opcional de FARGATE_SPOT e mantém as tags de propriedade e produto. Não inicia workloads. A [configuração de exemplo](examples/README.md) conserva os padrões do consumidor.
