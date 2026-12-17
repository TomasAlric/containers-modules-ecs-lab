"""Trusted main checkout only. Read PR objects as Git data. Never run a PR script."""
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = "TomasAlric/containers-modules-ecs-lab"
OWNER = 82914085
SHA = re.compile(r"[a-f0-9]{40}")
RELEASE_BRANCH = "release-please--branches--main"
RELEASE_FILES = {".release-please-manifest.json", "CHANGELOG.md"}
# ECMAScript String.trim uses this explicit set. The publication gate checks the
# digest with the same trim semantics and UTF-8 serialization as the shared kit.
JS_WHITESPACE = "\u0009\u000a\u000b\u000c\u000d\u0020\u00a0\u1680\u2000\u2001\u2002"
JS_WHITESPACE += "\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
REPOSITORY_ID = 1498701422


def ensure(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def api(path):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/{path}"]))


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def configuration(path):
    return json.loads(Path(".release", path + ".json").read_text())


def classify(base, head):
    policy = configuration("profiles")
    files = git("diff", "--no-renames", "--name-only", base, head).splitlines()
    if files and all(f == "README.md" or (f.startswith("docs/") and f.endswith(".md")) for f in files):
        return "docs"
    if files != ["main.tf"] or git("rev-parse", base + ":main.tf") != policy["baseline"]:
        return "unreviewed"
    mode, kind, blob = git("ls-tree", head, "--", "main.tf").split()[:3]
    ensure((mode, kind) == ("100644", "blob"), "Modo de arquivo inesperado")
    return policy["approved"].get(blob, {}).get("profile", "unreviewed")


def metadata(pr):
    fields = [pr["title"].strip(JS_WHITESPACE), (pr.get("body") or "").strip(JS_WHITESPACE)]
    return hashlib.sha256(json.dumps(fields, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def checked_hcl(source):
    import hcl2
    try:
        syntax = hcl2.parses(source)
        hcl = hcl2.loads(source)
    except Exception:
        # Parser diagnostics can contain the supplied source text.
        raise RuntimeError("HCL fora da sintaxe revisada") from None
    for node in ("provider_function_call","heredoc_template","heredoc_template_trim"):
        ensure(not any(syntax.find_data(node)), "Expressão HCL fora do escopo")
    functions = {str(call.children[0].children[0]) for call in syntax.find_data("function_call")}
    pure = {"can","try","regex","floor","sort","flatten","values","tolist","toset","merge","trimspace",
            "length","map","alltrue","join","lower","upper","keys","lookup","contains","concat","format","tonumber","tostring"}
    ensure(functions <= pure,"Função HCL fora do escopo")
    ensure(hcl.keys() <= {"variable", "locals", "module", "output"}, "Bloco HCL fora do escopo")
    for outputs in hcl.get("output",[]):
        ensure(all(attrs.get("sensitive",False) is False and attrs.get("ephemeral",False) is False
                   for attrs in outputs.values()), "Output sensível ou ephemeral requer revisão")
    return hcl


def approved_hcl(head):
    """Independent scope check, before init or obtaining OIDC credentials."""
    mode, kind, _ = git("ls-tree", head, "--", "main.tf").split()[:3]
    ensure((mode, kind) == ("100644", "blob"), "Wrapper precisa ser um arquivo normal")
    hcl = checked_hcl(git("show", head + ":main.tf"))
    pinned = {
        "source": "terraform-aws-modules/ecs/aws//modules/cluster",
        "version": "7.9.0",
        "create_cloudwatch_log_group": False,
        "create_task_exec_iam_role": False,
        "create_task_exec_policy": False,
        "create_infrastructure_iam_role": False,
        "create_node_iam_instance_profile": False,
        "create_security_group": False,
        "configuration": None,
    }
    ensure(len(hcl.get("module", [])) == 1 and list(hcl["module"][0]) == ["cluster"],
           "A candidata deve usar somente o módulo ECS revisado")
    module = hcl["module"][0]["cluster"]
    expected = pinned.keys() | {"name", "setting", "cluster_capacity_providers",
                                 "default_capacity_provider_strategy", "tags"}
    ensure(module.keys() == expected and all(module.get(k) == v for k, v in pinned.items()),
           "Contrato de dependência ou configuração de cluster não autorizado")


def execution_scope(base, head, ref, authored_by_owner):
    files = set(git("diff", "--no-renames", "--name-only", base, head).splitlines())
    if ref == RELEASE_BRANCH:
        # vcs identity and deterministic Release Please proposal verification
        # are independent requirements of the publication gate.
        return "release" if authored_by_owner and files == RELEASE_FILES else "unreviewed"
    docs = {f for f in files if f == "README.md" or (f.startswith("docs/") and f.endswith(".md"))}
    if files - docs == {"main.tf"}:
        return "functional"
    # Documentation and technical changes never obtain authority via this route.
    return "unreviewed"


def stable_anchor(base):
    anchor = configuration("brownfield")
    manifest = json.loads(git("show", base + ":.release-please-manifest.json"))
    if manifest.get(".") != anchor["version"]:
        checked = json.loads(subprocess.check_output(
            ["node", str(Path(__file__).with_name("stable.cjs")), base], text=True))
        ensure(SHA.fullmatch(checked["commit"]), "Estável sem identidade")
        return checked
    stable = api("releases/latest")
    ensure(stable["id"] == anchor["release_id"] and stable["tag_name"] == anchor["tag"] and
           api("git/ref/tags/" + anchor["tag"])["object"]["sha"] == anchor["commit"] and
           git("rev-parse", anchor["commit"] + "^{tree}") == anchor["tree"], "Stable divergente")
    return anchor


def latest_ci(number, head, base):
    entries = api("actions/workflows/contracts.yml/runs?event=pull_request&per_page=100&head_sha=" + head)
    runs = [r for r in entries["workflow_runs"] if r["head_sha"] == head and
            r["workflow_id"] == 456059826 and r["event"] == "pull_request" and
            (r.get("head_repository") or {}).get("id") == REPOSITORY_ID and
            r["display_title"].startswith(f"contracts pr-{number} base-")]
    if not runs:
        return {"status": "missing"}
    r = max(runs, key=lambda item: item["id"])
    run = f'actions/runs/{r["id"]}'
    ci = {"id": r["id"], "attempt": r["run_attempt"], "status": r["conclusion"] or "pending"}
    if r["display_title"] != f"contracts pr-{number} base-{base}":
        ci["status"] = "stale"
    if ci["status"] == "success":
        jobs = api(run + f'/attempts/{ci["attempt"]}/jobs')["jobs"]
        assets = api(run + "/artifacts")["artifacts"]
        match = [a for a in assets if a["name"] == f'ecs-contracts-{r["id"]}-{ci["attempt"]}' and
                 not a["expired"] and re.fullmatch("sha256:[a-f0-9]{64}", a.get("digest") or "")]
        if len(jobs) != 1 or jobs[0]["name"] != "contracts" or jobs[0]["conclusion"] != "success" or len(match) != 1:
            ci["status"] = "incomplete"
        else:
            ci.update(artifact=match[0]["id"], digest=match[0]["digest"])
    return ci


def snapshot(number):
    ensure(isinstance(number, int) and number > 0, "PR inválido")
    pr = api(f"pulls/{number}")
    ensure(pr["state"] == "open" and pr["base"]["ref"] == "main" and
           all((pr[side]["repo"] or {}).get("id") == REPOSITORY_ID for side in ["head", "base"]),
           "PR fora do laboratório")
    # The PR object can keep its old base SHA after a push. It is evidence of
    # staleness, never authority to replace the protected branch tip.
    base, head = api("commits/main")["sha"], pr["head"]["sha"]
    observed = pr["base"]["sha"]
    ensure(git("rev-parse", "HEAD") == base, "Base mudou")
    git("fetch", "-q", "--no-tags", "origin", f"refs/pull/{number}/head")
    ensure(git("rev-parse", "FETCH_HEAD") == head, "Head mudou")
    anchor = stable_anchor(base)
    merge = pr.get("merge_commit_sha")
    tree = git("rev-parse", head + "^{tree}")
    current = False
    if observed == base and merge and git("merge-base", base, head) == base:
        try:
            git("fetch", "-q", "--no-tags", "origin", f"refs/pull/{number}/merge")
            current = (git("rev-parse", "FETCH_HEAD") == merge and
                       git("show", "-s", "--format=%P", merge) == base + " " + head and
                       git("rev-parse", merge + "^{tree}") == tree)
        except subprocess.CalledProcessError:
            current = False
    policy = git("rev-parse", base + "^{tree}")
    result = dict(number=number, base=base, observed=observed, head=head, merge=merge, tree=tree,
                  stable=anchor["commit"], policy=policy, current=current, draft=pr["draft"],
                  metadata=digest([pr["title"], pr["body"] or ""]), release_metadata=metadata(pr),
                  scope=execution_scope(base, head, pr["head"]["ref"], pr["user"]["id"] == OWNER) if current else "stale",
                  profile=classify(base, head) if current else "stale",
                  ci=latest_ci(number, head, base))
    result["ticket"] = digest(result)
    return result


def authorized():
    e = os.environ
    ensure(e["GITHUB_REPOSITORY"] == REPO and e["GITHUB_REPOSITORY_ID"] == str(REPOSITORY_ID)
           and e["GITHUB_EVENT_NAME"] == "workflow_dispatch" and e["GITHUB_REF"] == "refs/heads/main"
           and e["GITHUB_ACTOR_ID"] == str(OWNER) and e["GITHUB_RUN_ATTEMPT"] == "1",
           "Exige um novo dispatch do owner na main")
    ensure(e.get("APPROVED_SCENARIO") in ("standard", "nondefault"), "Cenário fora do escopo")
    ensure(all(SHA.fullmatch(e.get(key, "")) for key in ("APPROVED_HEAD", "APPROVED_TREE")),
           "Informe head e árvore Git completos")
    data = snapshot(int(e["PR_NUMBER"]))
    ensure(data["current"] and not data["draft"] and data["base"] == e["GITHUB_SHA"]
           and data["scope"] in ("functional", "release") and data["ci"]["status"] == "success"
           and data["head"] == e["APPROVED_HEAD"] and data["ticket"] == e["APPROVED_TICKET"]
           and data["tree"] == e["APPROVED_TREE"],
           "Autorização, conteúdo ou contrato desatualizado")
    if e["APPROVED_SCENARIO"] == "nondefault":
        ensure(data["scope"] == "functional", "Cobertura de peso em candidata funcional somente")
    approved_hcl(data["head"])
    return data


if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(json.dumps(snapshot(int(sys.argv[1]))))
    else:
        checked = authorized()
        print("Revisão conferida", checked["profile"], checked["head"], checked["merge"], checked["tree"])
