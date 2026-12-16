mock_provider "http" {
  override_during = plan
  mock_data "http" {
    defaults = { response_body = upper("synthetic") }
  }
}

mock_provider "random" {
  mock_ephemeral "random_password" {
    defaults = { result = "fixture-only" }
  }
}

run "real_child" {
  command = plan
  assert {
    condition     = output.label == "legacy" && terraform_data.marker.input == "SYNTHETIC"
    error_message = "Expected the old interface and the mocked response."
  }
}

run "isolated_child" {
  command = apply
  override_module {
    target  = module.legacy
    outputs = { old_label = "stand-in" }
  }
  assert {
    condition     = output.label == "stand-in" && terraform_data.marker.output == "SYNTHETIC"
    error_message = "Child override or mocked response missing."
  }
}
