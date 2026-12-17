"""Reproducible offline mutations. The expectations below are the test oracle only."""
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from assessment import assess, compare, contract
from boundaries import ROOT, require, terraform
from pr.review import digest

FIXTURE = ROOT / "fixtures/evolution"
ADDRESS = "module.subject.terraform_data.critical"
INVENTORY = {ADDRESS: "terraform_data"}
BASE = (FIXTURE / "subject/main.tf").read_text()


def edits():
    rename = BASE.replace('default = "blue"', 'default = "green"')
    weight = BASE.replace('default = 1', 'default = 2')
    lower = BASE.replace('default = 4', 'default = 1')
    add = '\noutput "additional" { value = "extra" }\n'
    yield "G14", BASE + '\nvariable "optional" { default = true }\n', "COMPATIBLE", "no-op"
    yield "G15", BASE + '\nvariable "mandatory" { type = string }\n', "INCOMPATIBLE", "Missing required argument"
    yield "G16", BASE[BASE.index('variable "label"'):], "INCOMPATIBLE", "Unsupported argument"
    yield "G17", rename, "COMPATIBLE", "update"
    validation = '  validation {\n    condition = var.legacy != "kept"\n    error_message = "Old value rejected."\n  }\n'
    yield "G18", BASE.replace('  type = string\n', '  type = string\n'+validation,1), "INCOMPATIBLE", "Invalid value for variable"
    yield "G19", BASE + add, "COMPATIBLE", "output"
    yield "G20", BASE.replace('output "original"', 'output "renamed"'), "INCOMPATIBLE", "Unsupported attribute"
    yield "G21", BASE.replace("label  = var.label", 'label  = upper(var.label)'), "COMPATIBLE", "update"
    yield "G22", BASE.replace('"first"', '"next"'), "BLOCK", "replace"
    yield "G23", BASE[:BASE.index('resource "')], "BLOCK", "delete"
    yield "G24", BASE+'\n# Internal clarification\n', "COMPATIBLE", "no-op"
    yield "G25a", rename, "COMPATIBLE", "update"
    yield "G25b", BASE + add, "COMPATIBLE", "output"
    yield "G25", rename + add, "COMPATIBLE", "both"
    yield "G26a", weight, "COMPATIBLE", "update"
    yield "G26b", lower, "COMPATIBLE", "no-op"
    yield "G26", weight.replace("default = 4","default = 1"), "INCOMPATIBLE", "Invalid value for variable"
    yield "G28", BASE.replace("label  = var.label", "label  = timestamp()"), "REVIEW", "unknown"
    yield "G29", BASE.replace("label  = var.label", 'label  = join("-", [var.label, "west"])'), "COMPATIBLE", "update"
    yield "G30", rename, "COMPATIBLE", "update"


def plan(root):
    try:
        terraform(root, "plan","-input=false","-out=upgrade.bin","-json")
    except subprocess.CalledProcessError as err:
        diagnostics = [json.loads(l) for l in err.output.splitlines()]
        return None, [d["diagnostic"]["summary"] for d in diagnostics if
                      d.get("diagnostic",{}).get("severity")=="error"]
    return json.loads(terraform(root,"show","-json","upgrade.bin")), []


def run():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "consumer"
        shutil.copytree(FIXTURE,root,ignore=shutil.ignore_patterns(".terraform","*.tfstate*","*.bin"))
        subject = root / "subject"
        target = subject / "main.tf"
        initial = contract(subject)
        terraform(root, "init","-backend=false","-input=false")
        terraform(root, "plan","-out=baseline.bin","-input=false")
        binary = root / "baseline.bin"
        hashed = hashlib.sha256(binary.read_bytes()).digest()
        install = json.loads(terraform(root,"show","-json",binary.name))
        resource, = install["resource_changes"]
        require(install["complete"] and resource["address"]==ADDRESS and resource["type"]=="terraform_data"
                and resource["change"]["actions"]==["create"], "isolated install")
        require(hashlib.sha256(binary.read_bytes()).digest()==hashed, "digest")
        terraform(root,"apply","-input=false",binary.name)
        state = root / "terraform.tfstate"
        known = state.read_bytes()
        consumer = (root / "consumer.tf").read_bytes()
        try:
            for name, source, expected, effect in edits():
                target.write_text(source)
                delta = compare(initial,contract(subject))
                p, errors = plan(root)
                if errors:
                    require(set(errors)=={effect}, name + str(errors))
                    result = {"decision":"INCOMPATIBLE", "diagnostics":errors}
                else:
                    require(p is not None, name+" missing plan")
                    result = assess(p, INVENTORY)
                    counts = result["counts"] or {}
                    if effect in ("update","replace","delete","both"):
                        require(counts.get("update" if effect=="both" else effect)==1, name+str(result))
                    if effect in ("no-op","output"):
                        require(counts and not sum(counts.values()), name+str(result))
                    require(bool(result["outputs"]) == (effect in ("output","both")), name+str(result))
                    if effect == "unknown":
                        require("unknown values" in result["reasons"], name+str(result))
                    if name == "G30":
                        old = dict(base="a"*40, tree="b"*40, head="c"*40, ci={"attempt":1})
                        new = dict(old,base="d"*40)
                        require(digest(old) != digest(new), "stale ticket")
                        repeated, errors = plan(root)
                        require(not errors and assess(repeated, INVENTORY)==result, "replan")
                        result["ticket"] = "old rejected, offline replay"
                require(result["decision"]==expected,name+str(result))
                require(consumer==(root / "consumer.tf").read_bytes() and known==state.read_bytes(),"consumer or state mutated")
                print(name, json.dumps({"contract":delta,**result},sort_keys=True))
                (root / "upgrade.bin").unlink(missing_ok=True)
        finally:
            target.write_text(BASE)
            terraform(root,"destroy","-auto-approve","-input=false")
            require(not terraform(root,"state","list").strip(), "residue")


if __name__=="__main__":
    run()
