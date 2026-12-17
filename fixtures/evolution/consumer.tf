module "subject" {
  source = "./subject"
  legacy = "kept"
}

output "original" {
  value = module.subject.original
}
output "additional" {
  value = try(module.subject.additional, null)
}
