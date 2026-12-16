module "hashicorp/dir/template" "current" {
  meta = {
    source  = "hashicorp/dir/template"
    version = "1.0.2"
  }
  attrs = {}
}

module "hashicorp/dir/template" "older" {
  expect_failure = true
  meta = {
    source  = "hashicorp/dir/template"
    version = "1.0.1"
  }
  attrs = {}
}

module "hashicorp/dir/template" "missing" {
  expect_failure = true
  meta = {
    source  = "hashicorp/dir/template"
    version = null
  }
  attrs = {}
}
