"""Terraformed local test. Uses no remote resources, Git remotes or credentials."""
from pathlib import Path
import argparse, json, tempfile, subprocess, os, shutil, hashlib, sys

def check(value, message):
    if not value:
        raise RuntimeError(message)

def run(*args, cwd=None, allowed=(0,)):
    proc = subprocess.run(args, cwd=cwd, text=True, capture_output=True, env=env)
    if proc.returncode not in allowed:
        raise RuntimeError(str(args[:2]) + " " + proc.stdout[-1500:] + proc.stderr[-1500:])
    return proc.stdout.strip(), proc.returncode

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--junit-dir", type=Path, help="Directory for validated per-scenario XML files")
reports = parser.parse_args().junit_dir
env = {k:v for k,v in os.environ.items() if k in {"PATH","LANG","TMPDIR","SYSTEMROOT"}}
env.update(CHECKPOINT_DISABLE="1",TF_IN_AUTOMATION="1",GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,
           GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="file")
source = Path(__file__).resolve().parent / "consumer"
checker = Path(__file__).resolve().parents[2] / "scripts/check_junit.py"
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp)
    env["HOME"] = str(base)
    repo = base/"module"
    repo.mkdir()
    def git(*args):
        return run("git",*args,cwd=repo)[0]
    git("init","-q","-b","main")
    git("config","user.email","demo@example.invalid")
    git("config","user.name","Local test")
    def revision(phase):
        (repo/"main.tf").write_text('resource "terraform_data" "subject" { input = "' + phase + '" }\noutput "id" { value = terraform_data.subject.id }\noutput "phase" { value = terraform_data.subject.input }\n')
        git("add","main.tf")
        git("commit","-qm",phase)
        return git("rev-parse","HEAD")
    stable = revision("stable")
    stable_tree = git("rev-parse","HEAD^{tree}")
    git("tag","v1.0.0")
    rc = revision("candidate")
    trees = {stable: stable_tree, rc: git("rev-parse","HEAD^{tree}")}
    git("tag","v1.1.0-rc.1")
    git("commit","--allow-empty","-qm","docs: no functional change")
    identical = git("rev-parse","HEAD")
    trees[identical] = git("rev-parse","HEAD^{tree}")
    check(identical != rc and trees[identical] == trees[rc], "Expected identical tree")
    out = []
    def scenario(label, before, after, upgrade):
        root = base/label
        shutil.copytree(source, root, ignore=shutil.ignore_patterns(".terraform","*.tfstate*","*.tfvars*","*.xml"))
        def tf(*args,allowed=(0,)):
            return run("terraform",*args,cwd=root,allowed=allowed)
        def state():
            return json.loads(tf("state","pull")[0])
        def sha(p):
            return hashlib.sha256((root/p).read_bytes()).hexdigest()
        def select(ref, expected, refresh):
            (root/"selection.auto.tfvars.json").write_text(json.dumps({"repo":repo.as_uri(),"ref":ref}))
            tf("init","-input=false","-no-color",*(["-upgrade"] if refresh else []))
            modules = json.loads((root/".terraform/modules/modules.json").read_text())["Modules"]
            installed = next(m for m in modules if m["Key"]=="subject")
            check(installed["Source"]=="git::"+repo.as_uri()+"?ref="+ref, "Wrong source")
            checkout=root/installed["Dir"]
            check(run("git","remote","get-url","origin",cwd=checkout)[0]==repo.as_uri(), "Wrong Git origin")
            check(run("git","rev-parse","HEAD",cwd=checkout)[0]==expected, "Unexpected commit")
            check(run("git","rev-parse","HEAD^{tree}",cwd=checkout)[0]==trees[expected], "Unexpected tree")
            check(not run("git","status","--porcelain","--ignored",cwd=checkout)[0], "Unexpected local changes")
            check(sha(checkout/"main.tf")==hashlib.sha256(git("show",expected+":main.tf").encode()+b"\n").hexdigest(),"Unexpected source content")
        hcl = sha("main.tf")
        def apply(expected):
            tf("plan","-input=false","-out=plan.bin")
            digest=sha("plan.bin")
            plan=json.loads(tf("show","-json","plan.bin")[0])
            actions=[(r["address"],r["change"]["actions"]) for r in plan["resource_changes"]]
            check(plan["complete"] and plan["applyable"] and not plan["errored"],"Plan not usable")
            check(actions==[("module.subject.terraform_data.subject",[expected])],str(actions))
            change=plan["resource_changes"][0]["change"]
            check(change["after"]["input"]==("stable" if before and expected=="create" else "candidate"),
                  "Unexpected planned input")
            if expected=="update":
                check(change["before"]["input"]=="stable","Unexpected baseline input")
            check(sha("plan.bin")==digest,"Plan changed")
            tf("apply","-input=false","plan.bin")
            check(sha("plan.bin")==digest,"Plan changed")
            return state()
        def noop():
            check(tf("plan","-detailed-exitcode","-input=false",allowed=(0,2))[1]==0,"Expected no-op")
        if before:
            select(before,stable,False)
            original=apply("create")
            noop()
        select(after,rc,upgrade)
        check(sha("main.tf")==hcl,"Consumer modified")
        report=root/"candidate.xml"
        tf("test","-no-color","-junit-xml="+str(report))
        run(sys.executable,str(checker),"dynamic",str(report))
        if reports:
            shutil.copyfile(report,reports/(label+".xml"))
        final=apply("update" if before else "create")
        check(final["outputs"]["phase"]["value"]=="candidate","Wrong data")
        if before:
            check(original["lineage"]==final["lineage"] and original["outputs"]["identity"]==final["outputs"]["identity"],"Identity changed")
        noop()
        if label=="sha_sha":
            snapshot=sha("terraform.tfstate")
            select(identical, identical, False)
            noop()
            check(sha("terraform.tfstate")==snapshot, "No-op changed the state")
            invalid="0"*40
            (root/"selection.auto.tfvars.json").write_text(json.dumps({"repo":repo.as_uri(),"ref":invalid}))
            bad= subprocess.run(["terraform","init","-no-color","-input=false"],cwd=root,
                                capture_output=True,text=True,env=env)
            check(bad.returncode!=0 and "Failed to download module" in bad.stderr, "Expected a missing Git SHA")
            check(sha("terraform.tfstate")==snapshot, "Failed init changed the state")
            select(rc,rc,False)
            noop()
            check(sha("terraform.tfstate")==snapshot, "Recovery changed the state")
            print("PASS identical tree with changed SHA, missing SHA rejected, state preserved after recovery")
        tf("destroy","-auto-approve","-input=false")
        check(not tf("state","list")[0],"Inventory not empty")
        out.append({"case":label,"init_upgrade":upgrade,"plan_action":"update" if before else "create","checkout_verified":True,"candidate_sha":rc,"candidate_tree":trees[rc],"test_passed":True,"preserved_id_and_lineage":True if before else None,"idempotent":True,"remaining":0})
    scenario("fresh_sha",None,rc,False)
    scenario("tag_rc","v1.0.0","v1.1.0-rc.1",False)
    scenario("sha_sha",stable,rc,False)
    scenario("tag_sha_upgrade","v1.0.0",rc,True)
    print(json.dumps(out,indent=2))
