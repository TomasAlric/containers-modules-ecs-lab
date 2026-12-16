"""Extra opt-in consumer plans with both providers mocked. Run after wrapper init."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from check_junit import validate, SUITES


def check():
    policy = json.loads(Path(".release/profiles.json").read_text())
    blob = subprocess.check_output(["git", "hash-object", "main.tf"], text=True).strip()
    known = {policy["baseline"]: "baseline", **{k:v["profile"] for k,v in policy["approved"].items()}}
    if blob not in known:
        print("Consumidor adicional sem perfil para este HCL. AWS requer revisão.")
        return
    profile = known[blob]
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "subject").mkdir()
        for path in Path(".").glob("*.tf"):
            shutil.copyfile(path, root / "subject" / path.name)
        shutil.copyfile(".terraform.lock.hcl", root / ".terraform.lock.hcl")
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
output "fargate_weight" {
  value = try(module.ecs.fargate_weight, null)
}
''')
        (root / "tests").mkdir()
        expected = "1" if profile == "build" else "null"
        (root / "tests/client.tftest.hcl").write_text('''mock_provider "aws" {}
mock_provider "time" {}
run "unchanged_inputs" {
  command   = plan
  providers = { aws = aws, time = time }
  assert {
    condition     = output.fargate_weight == EXPECTED
    error_message = "Contrato de output incompatível."
  }
}
'''.replace("EXPECTED", expected))
        subprocess.run(["terraform", "init", "-backend=false", "-input=false", "-lockfile=readonly",
                        "-plugin-dir=" + str(Path(".terraform/providers").resolve())],
                       cwd=root, check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["terraform", "test", "-no-color", "-junit-xml=test.xml"], cwd=root, check=True)
        SUITES["client"] = ("tests/client.tftest.hcl", "unchanged_inputs")
        validate("client", root / "test.xml")
        print("Consumidor sem novos inputs ·", profile, "· fargate_weight =", expected)


if __name__ == "__main__":
    check()
