
mock_provider "aws" {
  override_during = plan
}

mock_provider "time" {
  override_during = plan
}

test {
  parallel = true
}

variables {
  name = "cp-ecs-lab-override"
}

run "one_provider" {
  command   = plan
  state_key = "one"
  override_module {
    target          = module.cluster
    override_during = plan
    outputs = {
      name = "cp-ecs-lab-override"
      arn  = "synthetic-cluster"
      cluster_capacity_providers = {
        lab = { capacity_providers = ["FARGATE"] }
      }
    }
  }
  assert {
    condition     = output.cluster_name == var.name && output.cluster_arn == "synthetic-cluster" && jsonencode(output.associated_providers) == jsonencode(["FARGATE"])
    error_message = "O wrapper deve devolver as saídas do submódulo."
  }
}

run "providers_in_order" {
  command   = plan
  state_key = "two"
  override_module {
    target          = module.cluster
    override_during = plan
    outputs = {
      name = "cp-ecs-lab-override"
      arn  = "synthetic-cluster"
      cluster_capacity_providers = {
        lab = { capacity_providers = ["FARGATE_SPOT", "FARGATE"] }
      }
    }
  }
  assert {
    condition     = jsonencode(output.associated_providers) == jsonencode(["FARGATE", "FARGATE_SPOT"])
    error_message = "O wrapper deve estabilizar a ordem exposta ao consumidor."
  }
}
