variable "name" {
  description = "Nome exclusivo da execução, com prefixo reservado ao laboratório."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^cp-ecs-lab-[a-z0-9-]{3,40}$", var.name))
    error_message = "Use cp-ecs-lab- seguido de 3 a 40 caracteres minúsculos, números ou hífens."
  }
}

variable "include_spot" {
  type     = bool
  default  = false
  nullable = false
}

variable "tags" {
  type     = map(string)
  default  = {}
  nullable = false
  validation {
    condition     = alltrue([for key in keys(var.tags) : length(key) > 0])
    error_message = "A chave da tag não pode ser vazia."
  }
}

variable "fargate_weight" {
  description = "Peso inteiro da estratégia padrão FARGATE."
  type        = number
  nullable    = false
  default     = 1
  validation {
    condition     = var.fargate_weight >= 1 && var.fargate_weight <= 1000 && floor(var.fargate_weight) == var.fargate_weight
    error_message = "O peso deve ser um inteiro entre 1 e 1000."
  }
}

locals {
  providers = var.include_spot ? ["FARGATE", "FARGATE_SPOT"] : ["FARGATE"]
}

module "cluster" {
  source  = "terraform-aws-modules/ecs/aws//modules/cluster"
  version = "7.9.0"

  name                             = var.name
  configuration                    = null
  setting                          = [{ name = "containerInsights", value = "disabled" }]
  create_cloudwatch_log_group      = false
  create_task_exec_iam_role        = false
  create_task_exec_policy          = false
  create_infrastructure_iam_role   = false
  create_node_iam_instance_profile = false
  create_security_group            = false
  cluster_capacity_providers       = local.providers
  default_capacity_provider_strategy = {
    FARGATE = { weight = var.fargate_weight, base = 0 }
  }
  tags = merge(var.tags, { ManagedBy = "ContainersProductsLab", LabRun = var.name, Product = "Containers Products" })
}

output "cluster_name" {
  value = module.cluster.name
}

output "cluster_arn" {
  value = module.cluster.arn
}

output "associated_providers" {
  value = sort(flatten([for item in values(module.cluster.cluster_capacity_providers) : tolist(item.capacity_providers)]))
}

output "fargate_weight" {
  description = "Peso configurado para FARGATE."
  value       = var.fargate_weight
}
