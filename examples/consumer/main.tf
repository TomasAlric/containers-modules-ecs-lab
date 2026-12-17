terraform {
  backend "s3" {
    region               = "sa-east-1"
    key                  = "ecs-lab/1498701422/terraform.tfstate"
    workspace_key_prefix = "ecs-lab/1498701422/workspaces"
    use_lockfile         = true
    encrypt              = true
  }
  required_version = "~> 1.17.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "6.75.0"
    }
    time = {
      source  = "hashicorp/time"
      version = "0.14.2"
    }
  }
}

variable "wrapper_sha" {
  type  = string
  const = true
  validation {
    condition     = can(regex("^([a-f0-9]{40}|v[0-9]+[.][0-9]+[.][0-9]+)$", var.wrapper_sha))
    error_message = "Use o SHA completo ou a tag de release oficial que o executor conferiu."
  }
}
variable "name" {
  type = string
}
variable "lab_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.lab_account_id))
    error_message = "Forneça o ID da conta autorizada em tempo de execução."
  }
}

variable "region" {
  type    = string
  default = "us-east-1"
  validation {
    condition     = contains(["us-east-1", "sa-east-1"], var.region)
    error_message = "Use a região padrão ou a região histórica de recuperação."
  }
}

provider "aws" {
  region              = var.region
  allowed_account_ids = [var.lab_account_id]
}
variable "include_spot" {
  type    = bool
  default = false
}
module "ecs" {
  include_spot = var.include_spot
  source       = "git::https://github.com/TomasAlric/containers-modules-ecs-lab.git?ref=${var.wrapper_sha}"
  name         = var.name
}
output "cluster_arn" {
  value = module.ecs.cluster_arn
}
output "associated_providers" {
  value = module.ecs.associated_providers
}

# Older module versions do not export the weight.
output "fargate_weight" {
  value = try(module.ecs.fargate_weight, null)
}
