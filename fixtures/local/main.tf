terraform {
  required_version = ">= 1.17.0, < 1.18.0"
}

variable "maintenance_window" {
  type    = string
  default = "sun:03:00-sun:04:00"
  validation {
    condition     = can(regex("^(mon|tue|wed|thu|fri|sat|sun):([01][0-9]|2[0-3]):[0-5][0-9]-(mon|tue|wed|thu|fri|sat|sun):([01][0-9]|2[0-3]):[0-5][0-9]$", var.maintenance_window))
    error_message = "Informe dias minúsculos e horas UTC válidas de 00:00 até 23:59."
  }
}

variable "include_spot" {
  type    = bool
  default = false
}
variable "spot_weight" {
  type    = number
  default = 0
  validation {
    condition     = var.spot_weight >= 0 && var.spot_weight <= 1000 && floor(var.spot_weight) == var.spot_weight && (var.include_spot || var.spot_weight == 0)
    error_message = "O peso deve ser inteiro de 0 a 1000. Sem Spot, o peso é zero."
  }
}
resource "terraform_data" "cluster" {
  input = {
    window = var.maintenance_window
    spot   = var.include_spot
    weight = var.spot_weight
  }
  lifecycle {
    prevent_destroy = true
  }
}
output "cluster_id" {
  value = terraform_data.cluster.id
  type  = string
}
output "window" {
  value = terraform_data.cluster.input.window
  type  = string
}
