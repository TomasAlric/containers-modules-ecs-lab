variable "old_label" {
  type       = string
  default    = ""
  deprecated = "Use label instead."
}

output "old_label" {
  type       = string
  value      = var.old_label
  deprecated = "Read label instead."
}
