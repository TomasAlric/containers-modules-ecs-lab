"""Three paired, AWS-free source switches. Run from an isolated checkout."""
import csv,datetime,os,subprocess,sys,tempfile,time
from pathlib import Path

repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(repo/"scripts"))
import certify as c
a,b="929b617610c5e26c48e528261be146e191dfdf71","006447af7583bbc0995f80a577dd77f9f6cdc797"
source=repo/"examples/consumer/main.tf"
lock=source.with_name(".terraform.lock.hcl")
raw=source.read_text()
out=csv.writer(sys.stdout,lineterminator="\n")
out.writerow(["utc","pair","profile","sha","terraform","seconds","hcl_files","ref_changes","result"])
with tempfile.TemporaryDirectory() as tmp:
 env=dict(PATH=os.environ["PATH"],HOME=tmp,TF_IN_AUTOMATION="1",AWS_EC2_METADATA_DISABLED="true",
          CHECKPOINT_DISABLE="1",GIT_CONFIG_NOSYSTEM="1",GIT_TERMINAL_PROMPT="0")
 def run(*args):
  return subprocess.check_output(args,env=env,cwd=root,text=True,stderr=None).strip()
 for n in range(3):
  for mode in (["dynamic","literal"] if n%2 else ["literal","dynamic"]):
   root=Path(tmp)/f"{mode}{n}"
   root.mkdir()
   (root/lock.name).write_bytes(lock.read_bytes())
   path=root/"main.tf"
   path.write_text(raw)
   assert run("terraform","version").startswith("Terraform v1.17.3")
   for ref in [a,b]:
    utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    t=time.monotonic()
    if mode=="dynamic":
     env["TF_VAR_wrapper_sha"]=ref
    else:
     env["TF_VAR_wrapper_sha"]=a  # Unused const still needs a value at init.
     path.write_text(raw.replace("${var.wrapper_sha}",ref))
    run("terraform","init","-backend=false","-input=false","-lockfile=readonly",*sys.argv[1:])
    run("terraform","validate","-no-color")
    elapsed=time.monotonic()-t
    tree=subprocess.check_output(["git","rev-parse",ref+"^{tree}"],text=True,cwd=repo).strip()
    c.check_git(root/".terraform/modules/ecs",c.WRAPPER_URL,ref,tree)
    c.verify_upstream(root,"ecs.cluster")
    assert (root/lock.name).read_bytes()==lock.read_bytes()
    if ref==b:
     out.writerow([utc,n+1,mode,ref,"1.17.3",round(elapsed,3),int(mode=="literal"),1,"PASS"])
     sys.stdout.flush()
