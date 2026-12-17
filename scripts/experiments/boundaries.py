"""Real Git revisions, simulated AWS and Time. No remote state, identity or cloud calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import check_junit
import check_mock_plan as mock
import certify
import client

STABLE = "5d9fa99b081abb6dfd7cf392a699dd4da55b9835"
RUN = "71d73daa3637a745ad475c140b7364b434f11df1"
BUILD = "35b0fb32fb29c93a8647e939ad3f40259d630e4a"
BASE = "6b6a35936a6f219280b82f1c191eabde0761d523"
TAG_CASES = {"omit": None, "empty_map": {}, "valid": {"Example": "lab"}, "empty_key": {"": "x"},
             "spaces": {"   ": "x"}, "empty_value": {"Example": ""}, "mixed": {"Example": "ok", " ": "x"}}
WEIGHTS = {"default_weight": None, "one": 1, "two": 2, "max_weight": 1000, "zero": 0, "negative": -1,
           "above": 1001, "fraction": 1.5, "spot_two": 2}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def terraform(root, *args):
    env = dict(PATH=os.environ["PATH"], HOME=str(root.parent), AWS_EC2_METADATA_DISABLED="true",
               TF_IN_AUTOMATION="1", CHECKPOINT_DISABLE="1", GIT_TERMINAL_PROMPT="0", GIT_CONFIG_NOSYSTEM="1")
    return subprocess.check_output(["terraform", *args], cwd=root, env=env, text=True)


def cases(tags, weight, restrict):
    if tags:
        for key, value in TAG_CASES.items():
            negative = restrict and key in {"empty_key", "spaces", "mixed"}
            yield key, ({} if value is None else {"tags": value}), "tags" if negative else None
    if weight:
        for key, value in WEIGHTS.items():
            args = {} if value is None else {"fargate_weight": value}
            if key == "spot_two":
                args["include_spot"] = True
            negative = key in {"zero", "negative", "above", "fraction"}
            yield key, args, "fargate_weight" if negative else None


def suite(rows):
    # Use HCL literal assignments, including quoted map keys. Never parse HCL as text.
    result = ['''mock_provider "aws" {
  override_during = plan
  mock_resource "aws_ecs_cluster" { defaults = { region = "sa-east-1" } }
  mock_data "aws_partition" { defaults = { partition = "aws" } }
}
mock_provider "time" { override_during = plan }
variables { name = "cp-ecs-lab-mock" }
''']
    for key, (args, fail) in rows.items():
        result += [f'run "{key}" {{', '  command = plan', '  providers = { aws = aws, time = time }']
        if args:
            result += ["  variables {"] + [f"    {k} = {json.dumps(v)}" for k,v in args.items()] + ["  }"]
        if fail:
            result += ["  expect_failures = [var." + fail + "]"]
        else:
            result += ['  assert {', '    condition = data.aws_partition.test.partition == "aws"',
                       '    error_message = "Partição mock inesperada."', '  }']
        result.append('}')
    return "\n".join(result)


def test_revision(tmp, label, rev, rows, source=None):
    work = tmp / label
    (work / "tests").mkdir(parents=True)
    for file in ("main.tf", "versions.tf", ".terraform.lock.hcl"):
        (work / file).write_bytes(subprocess.check_output(["git","show",rev+":"+file],cwd=ROOT))
    if source is not None:
        (work / "main.tf").write_bytes(source)
    # Test-only data source, independent of the wrapper. Both providers are mocked.
    (work / "probe.tf").write_text('data "aws_partition" "test" {}\n')
    (work / "tests/cases.tftest.hcl").write_text(suite(rows))
    plugins = Path(os.environ.get("ECS_PROVIDER_DIR",ROOT/".terraform/providers")).resolve()
    terraform(work, "init", "-backend=false", "-input=false", "-lockfile=readonly", "-plugin-dir="+str(plugins))
    certify.verify_upstream(work, "cluster")
    if label in {"stable","joint"}:
        # Unmodified business inputs, including on a tree with no credentialed profile.
        (work / "probe.tf").unlink()
        client.check(work, plugins)
        (work / "probe.tf").write_text('data "aws_partition" "test" {}\n')
    if label == "build":
        schemas = json.loads(terraform(work,"providers","schema","-json"))["provider_schemas"]
        aws = schemas[mock.REGISTRY+"aws"]["resource_schemas"]
        require(aws["aws_ecs_cluster"]["block"]["attributes"]["tags"]["type"] == ["map","string"], "tags schema")
        strategy = aws["aws_ecs_cluster_capacity_providers"]["block"]["block_types"]["default_capacity_provider_strategy"]
        require(strategy["block"]["attributes"]["weight"]["type"]=="number", "weight schema")
        print("Provider schema · tags map(string), weight number")
    try:
        stream = terraform(work, "test", "-json", "-verbose", "-junit-xml=cases.xml")
    except subprocess.CalledProcessError as error:
        for line in error.output.splitlines():
            evt = json.loads(line)
            if "diagnostic" in evt:
                print(label,evt.get("@testrun"),evt["diagnostic"]["summary"])
        raise
    check_junit.SUITES["cases"] = ("tests/cases.tftest.hcl", " ".join(rows))
    check_junit.validate("cases", work / "cases.xml")
    plans = set()
    for line in stream.splitlines():
        event = json.loads(line)
        if event["type"] != "test_plan":
            continue
        key = event["@testrun"]
        args, fail = rows[key]
        plan = event["test_plan"]
        if fail:
            # A failed variable can still leave partial, independent graph nodes in verbose events.
            # Reject any action on a dependent resource. Never use partial plans as evidence of success.
            allowed = {mock.CLUSTER, mock.WAIT} if fail == "fargate_weight" else set()
            require(all(r["address"] in allowed and r["change"]["actions"] == ["create"]
                        for r in plan.get("resource_changes", [])), "unexpected partial plan")
            print("negative", key, "partial nodes", len(plan.get("resource_changes", [])))
            continue
        require(key not in plans and set(plan["provider_schemas"]) == {mock.REGISTRY+"aws",mock.REGISTRY+"time"}, "provider inventory")
        plans.add(key)
        resources = {}
        for r in plan["resource_changes"]:
            require(r["mode"] == "managed" and r["change"]["actions"] == ["create"], "operation")
            require(r["address"] not in resources, "duplicate")
            resources[r["address"]] = r["change"]["after"]
        require(set(resources)=={mock.CLUSTER,mock.CAPACITY,mock.WAIT}, "inventory")
        expected = {**args.get("tags",{}),**certify.owner_tags(mock.NAME),"Product":certify.PRODUCT}
        require(resources[mock.CLUSTER]["tags"] == expected, "forwarded tags "+key)
        cp = resources[mock.CAPACITY]
        weight = args.get("fargate_weight",1)
        require(cp["default_capacity_provider_strategy"] == [
            {"capacity_provider":"FARGATE","base":0,"weight":weight}], "forwarded weight "+key)
        require(sorted(cp["capacity_providers"]) == (["FARGATE","FARGATE_SPOT"] if args.get("include_spot")
                                                     else ["FARGATE"]), "capacity")
        if label in ("build","joint"):
            require(plan["output_changes"]["fargate_weight"]["after"]==weight, "weight output")
    require(plans == {k for k, (_, fail) in rows.items() if not fail}, "missing plans")
    print(label, len(rows), "JUnit PASS · plans", sorted(plans), "· rejected", sorted(set(rows)-plans))


def joint():
    require(git("merge-base", RUN, BUILD)==BASE, "base")
    tree = git("merge-tree", "--write-tree", RUN, BUILD)
    require(git("diff","--name-only",BASE,tree)=="main.tf", "scope")
    return tree


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        require(json.loads(terraform(tmp, "version", "-json"))["terraform_version"]=="1.17.3","Terraform")
        for name,rev in [("stable",STABLE),("run",RUN),("build",BUILD),("joint",joint())]:
            tests = {k:(a,f) for k,a,f in cases(name!="build",name in ("build","joint"),name!="stable")}
            test_revision(tmp,name,rev,tests)
