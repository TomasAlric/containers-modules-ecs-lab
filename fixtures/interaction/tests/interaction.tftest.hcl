run "increase_weight" {
  command = plan
  variables { weight = 2 }
}
run "reduce_ceiling" {
  command = plan
  variables { ceiling = 1 }
}
run "together" {
  command = plan
  variables {
    weight  = 2
    ceiling = 1
  }
  expect_failures = [var.weight]
}
