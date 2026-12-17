variable "legacy" {
  type = string
}

variable "label" {
  type    = string
  default = "blue"
}

variable "limit" {
  type    = number
  default = 4
}
variable "weight" {
  type    = number
  default = 1
  validation {
    condition     = var.weight <= var.limit
    error_message = "Peso acima do teto."
  }
}

output "original" {
  value = "stable"
}

resource "terraform_data" "critical" {
  input = {
    label  = var.label
    weight = var.weight
  }
  triggers_replace = "first"
}
