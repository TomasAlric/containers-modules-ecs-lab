# Isolated consumer constraint. Neither experiment changes the ECS wrapper.
variable "ceiling" {
  type    = number
  default = 4
}
variable "weight" {
  type    = number
  default = 1
  validation {
    condition     = var.weight <= var.ceiling
    error_message = "O peso excede o teto deste consumidor."
  }
}
