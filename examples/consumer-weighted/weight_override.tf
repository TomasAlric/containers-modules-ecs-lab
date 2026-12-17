# Copiado apenas para a instalação isolada e autorizada na candidata.
# O módulo estável pode ainda não declarar este input.
variable "fargate_weight" {
  type = number
}
module "ecs" {
  fargate_weight = var.fargate_weight
}
