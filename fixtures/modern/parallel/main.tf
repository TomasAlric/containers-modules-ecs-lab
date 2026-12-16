terraform {
  required_version = "~> 1.17.0"
}

variable "lane" {
  type = string
}

resource "terraform_data" "lane" {
  input = var.lane
  provisioner "local-exec" {
    when        = destroy
    command     = "python3 clock_marker.py"
    environment = { LANE = self.input }
  }
}

resource "terraform_data" "child" {
  input = terraform_data.lane.id
}
