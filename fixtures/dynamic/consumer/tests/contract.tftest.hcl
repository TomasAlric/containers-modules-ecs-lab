run "candidate_source" {
  command = plan
  assert {
    condition     = output.phase == "candidate"
    error_message = "Esperava a revisão candidata resolvida no init."
  }
}
