mock_provider "aws" {
  override_during = plan
  mock_resource "aws_ecs_cluster" {
    defaults = {
      arn    = "arn:aws:ecs:sa-east-1:123456789012:cluster/cp-ecs-lab-mock"
      id     = "arn:aws:ecs:sa-east-1:123456789012:cluster/cp-ecs-lab-mock"
      region = "sa-east-1"
    }
  }
  mock_resource "aws_ecs_cluster_capacity_providers" {
    defaults = {
      id     = "cp-ecs-lab-mock"
      region = "sa-east-1"
    }
  }
}
mock_provider "time" {
  override_during = plan
}
variables {
  name = "cp-ecs-lab-mock"
}

run "baseline" {
  command = plan
  assert {
    condition     = output.cluster_name == var.name && endswith(output.cluster_arn, var.name)
    error_message = "A identidade devolvida pelo módulo upstream diverge do consumidor."
  }
  assert {
    condition     = jsonencode(output.associated_providers) == jsonencode(["FARGATE"])
    error_message = "O contrato padrão é FARGATE sem Spot."
  }
}
run "spot_opt_in" {
  command = plan
  variables { include_spot = true }
  assert {
    condition     = jsonencode(output.associated_providers) == jsonencode(["FARGATE", "FARGATE_SPOT"])
    error_message = "O opt-in deve manter FARGATE e associar FARGATE_SPOT."
  }
}
run "invalid_name" {
  command = plan
  variables { name = "example" }
  expect_failures = [var.name]
}
run "apply_and_read_mock" {
  command = apply
  assert {
    condition     = output.cluster_name == "cp-ecs-lab-mock" && length(output.associated_providers) == 1
    error_message = "Inconsistência no apply simulado."
  }
}
