module_policy "*" "reviewed_version" {
  enforcement_level = "mandatory"

  enforce {
    condition     = meta.version == "1.0.2"
    error_message = "Use the reviewed module version."
  }
}
