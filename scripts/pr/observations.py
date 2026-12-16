"""Decode only the existing trusted candidate job's allowlisted facts, never publish raw logs."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from certify import MANAGED, UPSTREAM_SHA
from pr.review import REPO, configuration, ensure


def parse(lines, proposal):
    anchor = configuration("brownfield")
    lock = hashlib.sha256(Path("examples/consumer/.terraform.lock.hcl").read_bytes()).hexdigest()
    plans, applied, serial, modules = [], [], [], []
    cleaned = active = no_apply = output = 0
    for line in lines:
        match = re.fullmatch(r"(create|noop|output|delete|upgrade|spot) (\{.{0,1024}\}) SHA256 ([a-f0-9]{64})",line)
        if match:
            phase, changes, sha = match.groups()
            changes = ast.literal_eval(changes)
            ensure(isinstance(changes,dict) and changes.keys() <= MANAGED,"scope")
            if phase in ("create","delete"):
                ensure(changes=={addr:[phase] for addr in MANAGED},"lifecycle")
            else:
                ensure(phase in ("noop","output") and not changes, "unsupported upgrade")
            plans.append((phase,sha,len(changes)))
        if line.startswith("Wrapper verificado "):
            modules.append(line.split()[2:])
        if line.startswith("Apply confirmado com o mesmo binário "):
            applied.append(line.split()[-1])
        if line.startswith("AWS, ARN e idempotência confirmados. Serial "):
            serial.append(int(line.split()[-1]))
        cleaned += line=="Cleanup confirmado pelo state e pela API ECS"
        active += line.startswith("ECS ACTIVE vazio, estratégia FARGATE base 0 peso 1, Insights desativado, Spot False Product Containers Products")
        no_apply += line=="No-op confirmado. Nenhum apply necessário."
        output += line=="Somente output fargate_weight, sem operação de infraestrutura"
    head = [proposal["head"],proposal["tree"],"upstream",UPSTREAM_SHA,"lock",lock]
    stable = [anchor["commit"],anchor["tree"],"upstream",UPSTREAM_SHA,"lock",lock]
    ensure(modules==[head,head,stable,head,head], "checkout")
    ensure(len(plans)==5 and len({p[1] for p in plans})==5,"plan inventory")
    upgrade = plans[3][0]
    ensure(upgrade in {"noop","output"} and [p[0] for p in plans]==["create","delete","create",upgrade,"delete"],"order")
    ensure([p[1] for p in plans if p[0]!="noop"]==applied,"apply")
    ensure(active==3 and cleaned==2 and len(serial)==3,"runtime")
    if upgrade=="noop":
        ensure(no_apply==1 and not output and serial[1]==serial[2], "no-op")
    else:
        ensure(output==1 and not no_apply and serial[2]>serial[1],"output")
    return {"phase":upgrade,"created":plans[0][2],"deleted":plans[-1][2],
            "upgrade_sha256":plans[3][1],"serial":serial, "lock":lock}


def read(job, proposal):
    ensure(str(job).isdecimal(), "job")
    data = subprocess.check_output(["gh","run","view","--job",str(job),"--repo",REPO,"--log"],
                                   stderr=subprocess.DEVNULL,text=True,timeout=35)
    lines = []
    for row in data.splitlines():
        fields = row.split("\t")
        if len(fields)==3 and fields[1]=="Validar conta, plano, cluster e limpeza":
            lines.append(fields[2].partition(" ")[2].strip())
    return parse(lines, proposal)


if __name__=="__main__":
    try:
        print(json.dumps(read(sys.argv[1],dict(head=sys.argv[2],tree=sys.argv[3]))))
    except Exception:
        sys.exit("Evidência do job ausente ou incompatível")
