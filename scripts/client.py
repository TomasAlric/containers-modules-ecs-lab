"""Existing consumer plans with both providers mocked. Run after wrapper init."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from check_junit import validate, SUITES


def check(source=Path("."), providers=Path(".terraform/providers")):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, AWS_EC2_METADATA_DISABLED="true",
                   CHECKPOINT_DISABLE="1", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1")
        (root / "subject").mkdir()
        for path in [*source.glob("*.tf"), *source.glob("*.tf.json")]:
            shutil.copyfile(path, root / "subject" / path.name)
        shutil.copyfile(source / ".terraform.lock.hcl", root / ".terraform.lock.hcl")
        (root / "main.tf").write_text('''terraform {
  required_providers {
    aws  = { source = "hashicorp/aws", version = "6.75.0" }
    time = { source = "hashicorp/time", version = "0.14.2" }
  }
}
module "ecs" {
  source = "./subject"
  name   = "cp-ecs-lab-example"
}
output "old_consumer" {
  value = {
    name      = module.ecs.cluster_name
    arn       = module.ecs.cluster_arn
    providers = module.ecs.associated_providers
  }
}
output "weight_declared" {
  value = contains(keys(module.ecs), "fargate_weight")
}
output "fargate_weight" {
  value = try(module.ecs.fargate_weight, null)
}
''')
        (root / "tests").mkdir()
        (root / "tests/client.tftest.hcl").write_text('''mock_provider "aws" {
  override_during = plan
  mock_resource "aws_ecs_cluster_capacity_providers" {
    defaults = { id = "cp-ecs-lab-example" }
  }
}
mock_provider "time" { override_during = plan }
run "unchanged_inputs" {
  command   = plan
  providers = { aws = aws, time = time }
  assert {
    condition     = output.old_consumer.name == "cp-ecs-lab-example" && jsonencode(output.old_consumer.providers) == jsonencode(["FARGATE"])
    error_message = "Consumidor anterior incompatível."
  }
  assert {
    condition     = output.weight_declared ? output.fargate_weight == 1 : output.fargate_weight == null
    error_message = "Contrato de output incompatível."
  }
}
''')
        subprocess.run(["terraform", "init", "-backend=false", "-input=false", "-lockfile=readonly",
                        "-plugin-dir=" + str(providers.resolve())],
                       cwd=root, env=env, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["terraform", "test", "-no-color", "-junit-xml=test.xml"], cwd=root, env=env, check=True)
        SUITES["client"] = ("tests/client.tftest.hcl", "unchanged_inputs")
        validate("client", root / "test.xml")
        print("Consumidor anterior verificado sem novos inputs, com providers simulados")


if __name__ == "__main__":
    check()
