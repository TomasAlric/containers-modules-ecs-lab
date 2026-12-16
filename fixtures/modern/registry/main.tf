terraform {
  required_version = "~> 1.17.0"
}
variable "revision" {
  type  = string
  const = true
}
module "files" {
  source   = "hashicorp/dir/template"
  version  = var.revision
  base_dir = "${path.module}/content"
}
