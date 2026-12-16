"""Optional local probes. Use Terraform 1.17.3. No live credentials or backend."""
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
REVISIONS = {
    "1.0.1": ("ce3c74ac28c2c2e1d2dd855e2ab69f01b61d5d2f", "7a589ab33dbbd30b4fcdb6eadaf64a78abc460aa"),
    "1.0.2": ("556bd64989e7099fabb90c6b883b5d4d92da3ae8", "684942a29df80767500e1539af83ffa2467d6ff0"),
}


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def run(root, *args, code=0):
    p = subprocess.run(args, cwd=root, env=env, capture_output=True, text=True, timeout=180)
    require(p.returncode == code, f"{args[:2]} returned {p.returncode} {p.stderr[-500:]}")
    return p.stdout + p.stderr


def test(root, names, label, *args):
    path = root / (label + ".xml")
    output = run(root, "terraform", "test", "-no-color", "-junit-xml=" + str(path), *args)
    suite = ElementTree.parse(path)
    require(sorted(c.get("name") for c in suite.iter("testcase")) == sorted(names) and
            not any(suite.find(".//" + tag) is not None for tag in ("error", "failure", "skipped")),
            "Missing, duplicate or unsuccessful cases")
    return output


def contracts(root):
    run(root, "terraform", "init", "-backend=false", "-input=false", "-lockfile=readonly")
    output = test(root, ["real_child", "isolated_child"], "contracts")
    require("Deprecated variable got a value" in output and "Deprecated value used" in output,
            "Missing compatibility warning")
    fixture = root / "modern.tftest.hcl"
    fixture.write_text(fixture.read_text().replace('"fixture-only"', '"wrong-value"'))
    failed = run(root, "terraform", "test", "-no-color", code=1)
    require("Resource postcondition failed" in failed and "test double" in failed,
            "Ephemeral mutation was not detected")
    print("PASS mock_data, override_module, deprecation, mock_ephemeral and negative mutation")


def teardown(root):
    run(root, "terraform", "init", "-backend=false", "-input=false")
    graph = run(root, "terraform", "graph", "-format=mermaid")
    require("terraform_data.child --> terraform_data.lane" in graph, "Missing dependency")
    print(graph.strip())
    for parallelism in (1, 2):
        test(root, ["a", "b"], str(parallelism), f"-run-parallelism={parallelism}")
        intervals = []
        for lane in ("a", "b"):
            marker = root / (lane + ".interval")
            intervals.append(tuple(map(int, marker.read_text().split())))
            marker.unlink()
        overlap = min(t[1] for t in intervals) - max(t[0] for t in intervals)
        print(f"teardown run-parallelism={parallelism} overlap_ms={max(0, overlap) / 1e6:.2f}")
        require((overlap > 0) == (parallelism == 2), "Expected teardown overlap was not observed")


def registry(root):
    for version, identity in REVISIONS.items():
        run(root, "terraform", "init", "-backend=false", "-input=false", "-var=revision=" + version)
        modules = root / ".terraform/modules"
        entry, = (m for m in json.loads((modules / "modules.json").read_text())["Modules"] if m["Key"] == "files")
        require(entry["Source"] == "registry.terraform.io/hashicorp/dir/template" and
                entry["Version"] == version and root / entry["Dir"] == modules / "files", "Wrong version")
        git = modules / "files"
        require(run(git, "git", "config", "--get", "remote.origin.url").strip() ==
                "https://github.com/hashicorp/terraform-template-dir" and
                tuple(run(git, "git", "rev-parse", "HEAD", "HEAD^{tree}").split()) == identity and
                not run(git, "git", "status", "--porcelain", "--ignored").strip(), "Wrong checkout")
        print("PASS Registry", version, *identity)


def policy(root):
    if not (shutil.which("tfpolicy") and shutil.which("tfpolicy-plugin")):
        raise SystemExit("BLOCKED: both policy tools must be available")
    run(root, "tfpolicy", "validate", "--policies=policies")
    run(root, "tfpolicy", "test", "--policies=policies")
    print("PASS tfpolicy standalone tests (mock module metadata)")
    p = subprocess.run(["terraform", "plan", "-input=false", "-json", "-policies=policies",
                        "-var=revision=1.0.2"], env=env, cwd=root, capture_output=True,
                       text=True, timeout=120)
    for line in p.stdout.splitlines():
        event = json.loads(line)
        if event.get("type") == "policy_diagnostic" and event.get("@level") == "error":
            print("BLOCKED terraform plan", event.get("result"), "exit", p.returncode)
            raise SystemExit(2)
    require(p.returncode == 0, "Plan failed")
    print("PARTIAL: no policy errors found, enforcement needs independent verification")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--policy", action="store_true", help="Also check standalone tools and engine")
    opts = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="modern-") as tmp:
        base = Path(tmp)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, TMPDIR=tmp, CHECKPOINT_DISABLE="1",
                   GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0", TF_IN_AUTOMATION="true")
        require(json.loads(run(base, "terraform", "version", "-json"))["terraform_version"] == "1.17.3",
                "Use Terraform 1.17.3")
        for name in ("contracts", "parallel", "registry"):
            shutil.copytree(HERE / name, base / name, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*"))
        contracts(base / "contracts")
        teardown(base / "parallel")
        registry(base / "registry")
        if opts.policy:
            policy(base / "registry")
