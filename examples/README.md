# Consumidor da primeira versão estável

Depois da publicação de v1.0.0, use o nome reservado do seu ambiente e um provider AWS compatível. O exemplo apenas documenta o contrato. Não execute em conta compartilhada. O nome ilustrativo não pertence à automação real do piloto.

```hcl
module "ecs" {
  source = "git::https://github.com/TomasAlric/containers-modules-ecs-lab.git?ref=v1.0.0"
  name   = "cp-ecs-lab-example"
}
```

A omissão de `include_spot` mantém FARGATE. Com `include_spot = true`, a associação inclui FARGATE_SPOT e a estratégia padrão continua em FARGATE. A certificação usa [o consumidor de referência constante](consumer/main.tf) e verifica o commit da tag antes da instalação.
