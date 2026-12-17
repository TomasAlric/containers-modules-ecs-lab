"""Independent challenge after freezing assessment and client at commit 6b49d76."""
import json
from pathlib import Path
import shutil
import tempfile

from assessment import contract, compare
from boundaries import TAG_CASES, ROOT, client, git, require, terraform, STABLE


def validate_tags(work, providers):
    # Provider static validation without planning against a real AWS endpoint.
    for name in ("versions.tf", ".terraform.lock.hcl"):
        shutil.copyfile(ROOT / name, work / name)
    terraform(work,"init","-backend=false","-input=false","-lockfile=readonly","-plugin-dir="+str(providers))
    for label,tags in TAG_CASES.items():
        resource = {"name":"cp-ecs-lab-static"}
        if tags is not None:
            resource["tags"] = tags
        (work / "case.tf.json").write_text(json.dumps({"resource":{"aws_ecs_cluster":{"example":resource}}}))
        result = json.loads(terraform(work,"validate","-json"))
        require(result["valid"],"Provider validate: "+label)
        print("Provider static validate only",label,"valid")


def challenge(work, providers):
    for filename in ("versions.tf","main.tf",".terraform.lock.hcl"):
        (work / filename).write_text(git("show",STABLE+":"+filename)+"\n")
    before = contract(work)
    (work / "additive.tf").write_text('''variable "label_suffix" {
  type    = string
  default = "example"
}
output "display_name" {
  value = join("-", [var.name, var.label_suffix])
}
''')
    change = compare(before,contract(work))
    require(change=={"variable.label_suffix":["added","optional"],"output.display_name":["added"]},"classification")
    client.check(work, providers)
    print("G29 ECS mock · old consumer accepted",change)


if __name__=="__main__":
    providers = ROOT / ".terraform/providers"
    with tempfile.TemporaryDirectory() as t:
        home = Path(t)
        for case, run in [("provider",validate_tags),("challenge",challenge)]:
            root = home / case
            root.mkdir()
            run(root, providers)
