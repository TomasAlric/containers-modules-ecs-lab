test {
  parallel = true
}
run "a" {
  command   = apply
  state_key = "a"
  variables { lane = "a" }
}
run "b" {
  command   = apply
  state_key = "b"
  variables { lane = "b" }
}
