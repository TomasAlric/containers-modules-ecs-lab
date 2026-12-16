test {
  parallel = true
}

run "valid_midnight" {
  command = plan
  variables { maintenance_window = "thu:23:59-fri:00:00" }
  assert {
    condition     = output.window == "thu:23:59-fri:00:00"
    error_message = "A janela precisa ser propagada."
  }
}
run "invalid_start_hour" {
  command = plan
  variables { maintenance_window = "thu:29:00-fri:00:00" }
  expect_failures = [var.maintenance_window]
}
run "invalid_end_hour" {
  command = plan
  variables { maintenance_window = "thu:23:59-fri:24:01" }
  expect_failures = [var.maintenance_window]
}
run "invalid_minute" {
  command = plan
  variables { maintenance_window = "thu:23:60-fri:00:00" }
  expect_failures = [var.maintenance_window]
}
run "invalid_day" {
  command = plan
  variables { maintenance_window = "Thu:02:00-thu:03:00" }
  expect_failures = [var.maintenance_window]
}
run "weight_requires_spot" {
  command = plan
  variables { spot_weight = 1 }
  expect_failures = [var.spot_weight]
}
run "weight_upper_bound" {
  command = plan
  variables {
    include_spot = true
    spot_weight  = 1001
  }
  expect_failures = [var.spot_weight]
}
run "weight_max_valid" {
  command = plan
  variables {
    include_spot = true
    spot_weight  = 1000
  }
  assert {
    condition     = terraform_data.cluster.input.weight == 1000
    error_message = "O peso válido deve ser preservado."
  }
}
run "baseline" {
  command   = apply
  state_key = "baseline"
}
run "isolated" {
  command   = apply
  state_key = "different"
}
run "upgrade" {
  command   = apply
  state_key = "baseline"
  variables { include_spot = true }
  assert {
    condition     = output.cluster_id == run.baseline.cluster_id && output.cluster_id != run.isolated.cluster_id && terraform_data.cluster.output.spot
    error_message = "A atualização deve preservar a identidade sem misturar os estados."
  }
}
