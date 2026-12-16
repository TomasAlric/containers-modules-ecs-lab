terraform {
  required_version = "~> 1.17.0"
  required_providers {
    http   = { source = "hashicorp/http", version = "3.5.0" }
    random = { source = "hashicorp/random", version = "3.7.2" }
  }
}

module "legacy" {
  source    = "./legacy"
  old_label = "legacy"
}

output "label" {
  type  = string
  value = module.legacy.old_label
}

data "http" "description" {
  url = "https://example.invalid/mock-only"
}

ephemeral "random_password" "temporary" {
  length = 12
  lifecycle {
    postcondition {
      condition     = self.result == "fixture-only"
      error_message = "The ephemeral value did not come from the test double."
    }
  }
}

resource "terraform_data" "marker" {
  input = data.http.description.response_body
}
