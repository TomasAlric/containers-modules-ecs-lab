terraform {
  required_version = ">= 1.17.0, < 1.18.0"
}

variable "repo" {
  type  = string
  const = true
}
variable "ref" {
  type  = string
  const = true
}
module "subject" {
  source = "git::${var.repo}?ref=${var.ref}"
}
output "identity" {
  value = module.subject.id
}
output "phase" {
  value = module.subject.phase
}
