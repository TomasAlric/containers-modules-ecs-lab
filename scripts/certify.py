"""Manual GitHub Actions lab for one empty ECS cluster. Never logs state or plan."""
import hashlib,json,os,re,shutil,subprocess,tempfile,time
from pathlib import Path
from bootstrap import REGION as BACKEND_REGION
from bootstrap import NAME,ROLE,RID,REPO,KEY,require
ROOT=Path(__file__).resolve().parents[1]
CWD=ROOT/"examples/consumer"
ADDR="module.ecs.module.cluster."
CLUSTER=ADDR+"aws_ecs_cluster.this[0]"
CAPACITY=ADDR+"aws_ecs_cluster_capacity_providers.this[0]"
SLEEP=ADDR+"time_sleep.this[0]"
MANAGED={CLUSTER,CAPACITY,SLEEP}
PROVIDERS={
    CLUSTER:("aws_ecs_cluster","registry.terraform.io/hashicorp/aws"),
    CAPACITY:("aws_ecs_cluster_capacity_providers","registry.terraform.io/hashicorp/aws"),
    SLEEP:("time_sleep","registry.terraform.io/hashicorp/time"),
}
DATA_TYPES={"aws_region","aws_partition","aws_caller_identity","aws_iam_policy_document"}
TF_ENV={
    "PATH","HOME","TMPDIR","LANG","LC_ALL","TF_IN_AUTOMATION","CHECKPOINT_DISABLE",
    "TF_VAR_lab_account_id","TF_VAR_name","TF_VAR_region","TF_VAR_include_spot","TF_VAR_fargate_weight",
    "TF_VAR_wrapper_sha","AWS_REGION","AWS_DEFAULT_REGION","AWS_ACCESS_KEY_ID","AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN","AWS_EC2_METADATA_DISABLED",
}
WRAPPER_URL=f"https://github.com/{REPO}.git"
UPSTREAM_URL="https://github.com/terraform-aws-modules/terraform-aws-ecs"
UPSTREAM_SHA="19e7a5dec5a2f5d052c7896654c9fd512e4ea0c8"
UPSTREAM_TREE="0b5246ecc9d31b9129d1e5def9c1a8a6b2e29811"
PRODUCT="Containers Products"
REGION="us-east-1"
NONDEFAULT_WEIGHT=2


def workload_region():
    region=os.environ.get("LAB_WORKLOAD_REGION", REGION)
    require(region in {REGION,BACKEND_REGION},"Região fora do laboratório")
    return region


def configured_weight():
    value=os.environ.get("TF_VAR_fargate_weight", "1")
    require(value in {"1",str(NONDEFAULT_WEIGHT)},"Peso fora da cobertura aprovada")
    return int(value)


def owner_tags(name):
    return {"ManagedBy":"ContainersProductsLab","LabRun":name}

def run(*cmd,cwd=CWD,codes=(0,)):
    opts={}
    if cmd[0]=="terraform":
        opts["env"]={k:v for k,v in os.environ.items() if k in TF_ENV}
        opts["env"]["GIT_TERMINAL_PROMPT"]="0"
    p=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True,**opts)
    if p.returncode not in codes:
        # Do not emit Terraform state, plans or API output on public runners.
        code=re.search(r'AccessDenied(?:Exception)?|InvalidClientTokenId|ResourceNotFoundException|ExpiredToken|Error acquiring the state lock|NoSuchBucket|Forbidden|InvalidParameterException|ClusterNotFoundException|ClientException|BucketRegionError|UnsupportedOperationException|InvalidConfigurationException|not authorized to perform: [\w:]+',p.stderr)
        raise RuntimeError(" ".join(cmd[:2])+" failed, exit "+str(p.returncode)+" "+(code.group() if code else ""))
    return p.stdout.strip()

def api(*args):
    return json.loads(run("aws",*args,"--region",workload_region(),"--output","json"))

def tf(*args):
    return run("terraform",*args,cwd=CWD)

def status(region=None):
    args=("ecs","describe-clusters","--clusters",NAME,"--include","TAGS","SETTINGS")
    region=region or workload_region()
    result=api(*args) if region==workload_region() else json.loads(
        run("aws",*args,"--region",region,"--output","json"))
    expected=os.environ["EXPECTED_ARN"].replace(":"+workload_region()+":",":"+region+":",1)
    failures=result.get("failures",[])
    items=result.get("clusters",[])
    if not items:
        require(len(failures)==1 and failures[0].get("reason")=="MISSING","Consulta ECS inconclusiva")
        print("API ECS: MISSING",flush=True)
        return None
    require(len(items)==1 and not failures,"Resposta ECS inesperada")
    c=items[0]
    require(c["clusterArn"]==expected,"Identidade do cluster divergente")
    require(all(c[k]==0 for k in ["runningTasksCount","pendingTasksCount","activeServicesCount","registeredContainerInstancesCount"]),"Cluster não está vazio. Intervenção manual necessária.")
    if c["status"]=="INACTIVE":
        print("API ECS: INACTIVE",flush=True)
        return None
    tags={t["key"]:t["value"] for t in c["tags"]}
    require(owner_tags(NAME).items()<=tags.items(),"Tags de propriedade divergentes")
    return c

def verify(spot,product):
    for _ in range(20):
        c=status()
        if (c and c["status"]=="ACTIVE" and
                {t["key"]:t["value"] for t in c["tags"]}.get("Product")==product and
                sorted(c["capacityProviders"])==(["FARGATE","FARGATE_SPOT"] if spot else ["FARGATE"])):
            strategy=c["defaultCapacityProviderStrategy"]
            require(len(strategy)==1 and strategy[0]["capacityProvider"]=="FARGATE" and strategy[0].get("base",0)==0 and strategy[0]["weight"]==configured_weight(),"Estratégia padrão divergente")
            require(any(s["name"]=="containerInsights" and s["value"]=="disabled" for s in c["settings"]),"Configuração de insights divergente")
            return
        time.sleep(5)
    raise RuntimeError("Cluster não convergiu.")

def installed(root,key):
    modules=json.loads((root/".terraform/modules/modules.json").read_text())["Modules"]
    matches=[m for m in modules if m["Key"]==key]
    require(len(matches)==1,"Módulo ausente ou ambíguo")
    return matches[0]

def check_git(directory,url,sha,tree):
    require(run("git","config","--get","remote.origin.url",cwd=directory)==url,"Origem Git divergente")
    require(run("git","rev-parse","HEAD","HEAD^{tree}",cwd=directory).splitlines()==[sha,tree],"Commit ou árvore divergente")
    require(not run("git","status","--porcelain","--ignored",cwd=directory),"Checkout alterado")

def verify_upstream(root,key):
    entry=installed(root,key)
    checkout=root/".terraform/modules"/key
    require(entry["Source"]=="registry.terraform.io/terraform-aws-modules/ecs/aws//modules/cluster"
            and entry.get("Version")=="7.9.0" and root/entry["Dir"]==checkout/"modules/cluster",
            "Módulo upstream divergente")
    check_git(checkout,UPSTREAM_URL,UPSTREAM_SHA,UPSTREAM_TREE)

def select(sha,spot,tag=None):
    require(not tag or re.fullmatch(r"v[0-9]+[.][0-9]+[.][0-9]+",tag),"Tag inválida")
    ref=tag or sha
    if tag:
        # Check out the official remote tag in the consumer, then verify the exact commit it resolved to.
        run("git","fetch","--quiet","--no-tags",WRAPPER_URL,"refs/tags/"+tag,cwd=ROOT)
        require(run("git","rev-parse","FETCH_HEAD^{commit}",cwd=ROOT)==sha,"Tag remota mudou")
    os.environ.update(TF_VAR_wrapper_sha=ref,TF_VAR_include_spot=str(spot).lower())
    tf("init","-input=false","-lockfile=readonly","-backend-config=bucket="+os.environ["LAB_STATE_BUCKET"])
    entry=installed(CWD,"ecs")
    checkout=CWD/".terraform/modules/ecs"
    require(entry["Source"]==f"git::{WRAPPER_URL}?ref={ref}" and CWD/entry["Dir"]==checkout,"Wrapper divergente")
    check_git(checkout,WRAPPER_URL,sha,run("git","rev-parse",sha+"^{tree}",cwd=ROOT))
    verify_upstream(CWD,"ecs.cluster")
    tf("validate","-no-color")
    print("Wrapper verificado",sha,run("git","rev-parse","HEAD^{tree}",cwd=checkout),
          "upstream",UPSTREAM_SHA, "lock",hashlib.sha256((CWD/".terraform.lock.hcl").read_bytes()).hexdigest(),flush=True)

def inventory():
    raw=tf("state","pull")
    if not raw:
        return set()
    # On a new S3 key, pull can synthesize an empty v4 state while list fails.
    state=json.loads(raw)
    require(isinstance(state,dict) and state.get("version")==4 and
            isinstance(state.get("resources"),list),"Formato de state inesperado")
    if not state["resources"]:
        return set()
    addresses=set(tf("state","list").splitlines())
    managed={a for a in addresses if ".data." not in a}
    require(managed<=MANAGED,"State contém recursos não autorizados")
    return managed

def check_identity(address,values):
    require(values.get("id"),"Identidade ausente")
    if address==CLUSTER:
        require(values.get("name")==NAME and values.get("arn")==os.environ["EXPECTED_ARN"]
                and values["id"] in {NAME,os.environ["EXPECTED_ARN"]}
                and owner_tags(NAME).items()<=(values.get("tags") or {}).items(),
                "Identidade ou propriedade do cluster divergentes")
    if address==CAPACITY:
        require(values.get("cluster_name")==NAME and values["id"]==NAME,"Associação divergente")

def read_state(owned):
    state=json.loads(tf("state","pull"))
    ids={}
    for resource in state["resources"]:
        if resource["mode"]=="data": continue
        for item in resource["instances"]:
            region = item.get("attributes", {}).get("region")
            require(not region or region==workload_region(),"State pertence a outra região")
            address=f'{resource.get("module")}.{resource["type"]}.{resource["name"]}[{item.get("index_key")}]'
            require(address in owned and address not in ids,"Objeto desconhecido no state")
            check_identity(address,item["attributes"])
            ids[address]=item["attributes"]["id"]
    require(set(ids)==owned and state.get("lineage"),"Inventário ou lineage divergentes")
    return state,ids

def check_cluster(values,name=NAME):
    require(values.get("name")==name and values.get("tags") in
            (owner_tags(name),{**owner_tags(name),"Product":PRODUCT}),"Nome ou tags inesperados")
    require(values.get("setting")==[{"name":"containerInsights","value":"disabled"}],
            "Container Insights deve permanecer desabilitado")
    require(not values.get("configuration") and not values.get("service_connect_defaults"),
            "Configuração adicional do cluster")

def check_capacity(values,spot,name=NAME):
    expected=["FARGATE","FARGATE_SPOT"] if spot else ["FARGATE"]
    require(values.get("cluster_name")==name and sorted(values.get("capacity_providers") or [])==expected,
            "Nome ou associação de capacidade inesperados")
    require(values.get("default_capacity_provider_strategy")==[{"capacity_provider":"FARGATE","weight":configured_weight(),"base":0}],
            "Estratégia padrão inesperada")

def has_unknown(value):
    if isinstance(value,dict): return any(map(has_unknown,value.values()))
    if isinstance(value,list): return any(map(has_unknown,value))
    return value is True

def plan_check_passes(row, phase):
    if row.get("status") == "pass":
        return True

    # Destroy can omit variable validation for a detached module. Its
    # checkout is verified before planning, and state, ownership and allowed
    # delete addresses are checked independently. Root provider inputs must
    # still pass, as must all checks with evaluated instances.
    address = row.get("address") or {}
    if (phase != "delete" or row.get("status") != "unknown" or
            address.get("kind") != "var" or row.get("instances", []) != []):
        return False
    name = address.get("name")
    module = address.get("module")
    display = address.get("to_display")
    if module is None:
        return name == "wrapper_sha" and display == "var.wrapper_sha"
    return (module == "module.ecs" and isinstance(name, str)
            and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", name) is not None
            and display == f"module.ecs.var.{name}")


def complete_plan(plan,phase):
    require(phase in {"create","upgrade","spot","delete","noop","output","compatible"},"Fase inválida")
    require(plan.get("complete") is True and plan.get("errored") is False
            and isinstance(plan.get("applyable"),bool)
            and (phase=="compatible" or plan["applyable"] is (phase!="noop")),
            "Plano incompleto ou não aplicável")
    require(not plan.get("resource_drift") and not plan.get("deferred_changes"),"Drift ou ações adiadas")
    require(not plan.get("action_invocations"),"Ação adicional não permitida")
    require(isinstance(plan.get("resource_changes"),list)
            and all(plan_check_passes(row, phase) for row in plan.get("checks", [])),
            "Validação ou inventário do plano inconclusivo")


def compatible_outputs(plan,phase):
    updates=set()
    for name,change in plan.get("output_changes",{}).items():
        require(name in {"fargate_weight","cluster_arn","associated_providers"}
                and not has_unknown(change.get("after_unknown")),"Output desconhecido")
        if change["actions"]==["no-op"]:
            require(change.get("before")==change.get("after"),"Output inconsistente")
            continue
        require(name=="fargate_weight" and change["actions"] in (["create"],["update"])
                and change.get("before") is None and type(change.get("after")) is int
                and change["after"]==1,"Mudança de output fora do contrato")
        updates.add(name)
    if phase!="compatible":
        require(updates==({"fargate_weight"} if phase=="output" else set()),"Efeito de output divergente")
    return updates


def check_plan(plan,phase,owned=None):
    complete_plan(plan,phase)
    outputs=compatible_outputs(plan,phase) if phase in {"noop","output","compatible"} else set()
    changes={}
    seen=set()
    for r in plan.get("resource_changes",[]):
        a=r["address"]
        change=r["change"]
        action=change["actions"]
        if phase in {"noop","output"}:
            require(action==["no-op"] and not has_unknown(change.get("after_unknown")),
                    "A revisão compatível não pode alterar infraestrutura")
        if r["mode"]=="data":
            require(action in [["read"],["no-op"]] and a.startswith(ADDR+"data.")
                    and r.get("type") in DATA_TYPES
                    and r.get("provider_name")=="registry.terraform.io/hashicorp/aws",
                    "Operação de leitura inesperada")
            continue
        require(r["mode"]=="managed" and a in MANAGED and a not in seen,"Endereço não autorizado")
        require((r.get("type"),r.get("provider_name"))==PROVIDERS[a],"Tipo ou provider divergente")
        seen.add(a)
        require(not r.get("previous_address") and not r.get("deposed") and change.get("importing") is None
                and not change.get("generated_config"),"Migração requer revisão")
        before,after=change.get("before"),change.get("after")
        if phase=="delete":
            require(action==["delete"] and before and after is None,"Plano de cleanup divergente")
            require(a==SLEEP or before.get("region") in {None,workload_region()},"Região do state inesperada")
            check_identity(a,before)
        else:
            require(isinstance(after,dict),"Valores planejados ausentes")
            unknown=change.get("after_unknown") or {}
            # Only derived provider fields can be unknown. The HCL inputs must be known.
            require(isinstance(unknown,dict) and not any(has_unknown(v) for k,v in unknown.items()
                    if k not in {"id","arn","tags_all","region"}),"Atributos do plano desconhecidos")
            if a in {CLUSTER,CAPACITY}:
                require(after.get("region") in {None,workload_region()},"Região do plano inesperada")
            if a==CLUSTER: check_cluster(after)
            if a==CAPACITY: check_capacity(after,phase=="spot")
            if a==SLEEP: require(after.get("create_duration")=="20s","Espera inesperada")
            if phase=="create":
                require(before is None,"Objeto preexistente")
            else:
                require(isinstance(before,dict),"Falta estado anterior")
                check_identity(a,before)
                if action==["no-op"]:
                    require(before==after,"No-op inconsistente")
                    if phase=="compatible":
                        require(not has_unknown(unknown),"No-op com atributo desconhecido")
                elif a==CLUSTER and phase in {"upgrade","compatible"}:
                    require(action==["update"],"Somente atualização in-place")
                    check_cluster(before)
                    require(before["tags"]==owner_tags(NAME) and after["tags"]=={**before["tags"],"Product":PRODUCT},
                            "Upgrade deve acrescentar somente Product")
                    for values in (before,after):
                        require(values.get("tags_all") in (None,{},values["tags"]),"Tags derivadas inesperadas")
                    require({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
                            <= {"tags","tags_all"},"Upgrade altera atributos além da tag")
                elif a==CAPACITY and phase=="spot":
                    check_capacity(before,False)
                    require(after=={**before,"capacity_providers":after["capacity_providers"]},
                            "Spot altera atributos além dos capacity providers")
                else:
                    require(False,"Operação sem política revisada")
        if action!=["no-op"]: changes[a]=action
    require(seen==(owned if phase=="delete" else MANAGED),"Inventário do plano divergente")
    if phase=="create":
        require(changes=={k:["create"] for k in MANAGED},"Greenfield inesperado")
    if phase=="upgrade": require(changes=={CLUSTER:["update"]},"Upgrade funcional exige a alteração de Product")
    if phase=="spot": require(changes=={CAPACITY:["update"]},"Spot deve alterar somente a associação")
    if phase=="compatible":
        require(plan["applyable"]==bool(changes or outputs),"Aplicabilidade divergente do impacto")
    return changes


def effect(plan, phase, changes, digest):
    # Summarize allowlisted actions and attribute names, never values or plan/state.
    operations={op:list(changes.values()).count([op]) for op in ("create","update","delete")}
    operations["replace"]=0
    updates = {a for a,c in changes.items() if c==["update"]}
    attributes = {}
    if CLUSTER in updates:
        attributes[CLUSTER]=["tags.Product"]
    if CAPACITY in updates:
        attributes[CAPACITY]=["capacity_providers"]
    outputs={}
    if phase in {"noop","output","compatible"}:
        outputs={name:plan["output_changes"][name]["actions"][0] for name in compatible_outputs(plan, phase)}
    return {"operations":operations,"attributes":attributes,"outputs":outputs,"sha256":digest,
            "applied":False,"idempotent":False}


def stage(phase,owned=None,report=None):
    path=CWD/"plan.bin"
    try:
        tf("plan","-input=false","-lock-timeout=45s","-out=plan.bin",*(["-destroy"] if phase=="delete" else []))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        plan=json.loads(tf("show","-json","plan.bin"))
        changes=check_plan(plan,phase,owned)
        result=effect(plan,phase,changes,digest)
        if report is not None:
            report.update(result)
        observed=phase
        if phase=="compatible" and not changes:
            observed="output" if result["outputs"] else "noop"
        print(observed,changes,"SHA256",digest,flush=True)
        if phase in {"upgrade","spot"}:
            print("Atributo autorizado", "tags.Product" if phase=="upgrade" else "capacity_providers",
                  "sem substituições ou exclusões",flush=True)
        if phase!="delete":
            if os.environ.get("MODE")=="candidate":
                from pr.review import authorized
                authorized()
            current=run("git","ls-remote","--exit-code",WRAPPER_URL,"refs/heads/main",cwd=ROOT)
            require(current.split()[0]==os.environ["GITHUB_SHA"],"A main mudou durante a validação")
        require(hashlib.sha256(path.read_bytes()).hexdigest()==digest,"Plano alterado")
        if observed=="noop":
            print("No-op confirmado. Nenhum apply necessário.",flush=True)
        else:
            if observed=="output":
                print("Somente output fargate_weight, sem operação de infraestrutura",flush=True)
            require(changes or observed=="output","Apply sem mudança")
            tf("apply","-input=false","-lock-timeout=45s","plan.bin")
            require(hashlib.sha256(path.read_bytes()).hexdigest()==digest,"Binário mudou durante o apply")
            if report is not None:
                report["applied"]=True
            print("Apply confirmado com o mesmo binário",digest,flush=True)

        if phase!="delete":
            cluster=next(r for r in plan["resource_changes"] if r["address"]==CLUSTER)
            return cluster["change"]["after"]["tags"].get("Product")
    finally:
        path.unlink(missing_ok=True)

def validate(spot,product):
    verify(spot,product)
    require(inventory()==MANAGED,"Inventário incompleto")
    state,ids=read_state(MANAGED)
    arn=state["outputs"]["cluster_arn"]["value"]
    require(arn==os.environ["EXPECTED_ARN"],"ARN do state divergente")
    tf("plan","-input=false","-detailed-exitcode","-lock-timeout=45s")
    print("AWS, ARN e idempotência confirmados. Serial",state["serial"],flush=True)
    print(f"ECS ACTIVE vazio, estratégia FARGATE base 0 peso {configured_weight()}, Insights desativado,",
          "Spot",spot,"Product",product or "ausente",flush=True)
    return state["lineage"],arn,ids,state["serial"]

def cleanup(sha,lineage=None):
    select(sha,False)
    owned=inventory()
    live=status()
    if live: require(CLUSTER in owned,"Cluster fora do state. Não será excluído automaticamente.")
    if owned:
        state,_=read_state(owned)
        require(not lineage or state["lineage"]==lineage,"Lineage mudou. Reconciliar antes do cleanup.")
        stage("delete",owned)
    require(not inventory(),"State residual")
    for _ in range(30):
        if status() is None:
            print("Cleanup confirmado pelo state e pela API ECS",flush=True)
            return
        time.sleep(5)
    raise RuntimeError("Cleanup pendente na AWS")

def lock_probe():
    import signal
    def object_version(key):
        args=["aws","s3api","head-object","--bucket",os.environ["LAB_STATE_BUCKET"],
              "--key",key,"--region",BACKEND_REGION]
        result=subprocess.run(args,capture_output=True,text=True,timeout=15)
        if not result.returncode:
            metadata=json.loads(result.stdout)
            return metadata["VersionId"],metadata["ETag"]
        require("(404)" in result.stderr,"Consulta ao backend inconclusiva")
        return None
    def locked():
        return object_version(KEY+".tflock") is not None
    require(not locked(),"Lock preexistente. Não remover.")
    before=object_version(KEY)
    cmd=["terraform","plan","-refresh-only","-no-color","-input=false","-lock-timeout=0s"]
    proc=subprocess.Popen(cmd,cwd=CWD,stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(25):
            require(proc.poll() is None,"Plano inicial terminou antes da observação")
            if locked(): break
        else: raise RuntimeError("Lock não observado")
        # Keep the first plan in its critical section. Never delete a lock ourselves.
        proc.send_signal(signal.SIGSTOP)
        require(proc.poll() is None and locked(),"Lock liberado antes da disputa")
        result=subprocess.run(cmd,cwd=CWD,capture_output=True,text=True,timeout=45)
        require(result.returncode==1 and "Error acquiring the state lock" in result.stderr,
                "Segundo processo não confirmou contenção")
    finally:
        if proc.poll() is None: proc.send_signal(signal.SIGCONT)
        require(proc.wait(timeout=120)==0 and not locked(),"Verifique término do plano e lock")
    require(object_version(KEY)==before and not inventory(),"State alterado durante a contenção")
    print("Lock S3 observado, segundo processo bloqueado, liberação normal e state inalterado")

def compare_identity(initial,final):
    require(initial[:3]==final[:3],"Lineage, ARN ou ID divergente")
    require(final[3]>initial[3],"Serial não avançou na atualização")
    print("Lineage, ARN e três IDs preservados. Serial",initial[3],"→",final[3],flush=True)

def available():
    require(not inventory() and status() is None,"Ambiente ocupado ou state de ciclo anterior")
    other=BACKEND_REGION if workload_region()==REGION else REGION
    require(status(other) is None,"Cluster ainda ativo na outra região")


def installation(sha, select_revision, evidence, authenticate):
    authenticate()
    select_revision(sha)
    available()
    initial=None
    try:
        create={}
        initial=validate(False,stage("create",report=create))
        evidence.update(create={**create,"idempotent":True})
        return initial
    except BaseException:
        cleanup(sha,initial[0] if initial else None)
        raise


def fresh_cycle(sha, select_revision, authenticate):
    evidence={}
    begin=time.monotonic()
    state=installation(sha,select_revision,evidence,authenticate)
    cleanup(sha,state[0])
    return dict(evidence,cleanup=True,seconds=round(time.monotonic()-begin))


def upgrade_cycle(stable,head,select_revision,authenticate):
    evidence={}
    begin=time.monotonic()
    files=[CWD/"main.tf",CWD/".terraform.lock.hcl"]
    original=[p.read_bytes() for p in files]
    initial=installation(stable,select_revision,evidence,authenticate)
    settings={k:os.environ.get(k) for k in ("TF_VAR_lab_account_id","TF_VAR_name","TF_VAR_region",
                                            "TF_VAR_include_spot","TF_VAR_fargate_weight","LAB_STATE_BUCKET")}
    selected=stable
    try:
        authenticate()
        select_revision(head)
        selected=head
        require([p.read_bytes() for p in files]==original
                and settings=={k:os.environ.get(k) for k in settings},
                "HCL, lockfile, inputs ou backend alterados")
        upgrade={}
        final=validate(False,stage("compatible",report=upgrade))
        if upgrade["applied"]:
            compare_identity(initial,final)
        else:
            require(initial==final,"State mudou durante no-op")
        if upgrade["outputs"]:
            require(tf("output","-json","fargate_weight")=="1","Output divergente")
        evidence.update(upgrade={**upgrade,"idempotent":True},identity={"lineage":True,"ids":3,"arn":True},
                        serial=[initial[3],final[3]])
    finally:
        cleanup(selected,initial[0])
    return dict(evidence,cleanup=True,seconds=round(time.monotonic()-begin))


def weighted_cycle(head,authenticate):
    global CWD
    original=CWD
    with tempfile.TemporaryDirectory(prefix="ecs-weighted-") as temporary:
        try:
            CWD=Path(temporary)
            for name in ("main.tf",".terraform.lock.hcl"):
                shutil.copyfile(original/name,CWD/name)
            for name in ("variables.tf","weight_override.tf"):
                shutil.copyfile(ROOT/"examples/consumer-weighted"/name,CWD/name)
            os.environ["TF_VAR_fargate_weight"]=str(NONDEFAULT_WEIGHT)
            result=fresh_cycle(head,lambda sha:select(sha,False),authenticate)
            return dict(result,weight=NONDEFAULT_WEIGHT)
        finally:
            os.environ.pop("TF_VAR_fargate_weight",None)
            CWD=original


def candidate():
    from pr.review import authorized
    review=authorized()
    stable,head=review["stable"],review["head"]
    def select_revision(sha):
        select(sha,False)
    scenarios={"greenfield":fresh_cycle(head,select_revision,authorized),
               "brownfield":upgrade_cycle(stable,head,select_revision,authorized)}
    if os.environ["APPROVED_SCENARIO"]=="nondefault":
        scenarios["nondefault"]=weighted_cycle(head,authorized)
    require(authorized()==review,"Proposta mudou após cleanup")
    record={key:review[key] for key in ("head","base","tree","merge","stable","policy","ticket","ci")}
    record.update(schema=1,kind=review["scope"],pr=review["number"],metadata=review["release_metadata"],
                  run=int(os.environ["GITHUB_RUN_ID"]),attempt=int(os.environ["GITHUB_RUN_ATTEMPT"]),
                  region=workload_region(),scenarios=scenarios,
                  tools={"terraform":json.loads(tf("version","-json"))["terraform_version"],"aws":"6.75.0","time":"0.14.2",
                         "lock_sha256":hashlib.sha256((CWD/".terraform.lock.hcl").read_bytes()).hexdigest()},
                  upstream={"commit":UPSTREAM_SHA,"tree":UPSTREAM_TREE})
    require(record["tools"]["terraform"]=="1.17.3","Versão inesperada")
    (Path(os.environ["RUNNER_TEMP"])/"ecs-evidence.json").write_text(json.dumps(record,sort_keys=True)+"\n")


def consume_official(base):
    from pr.review import api as github, configuration, stable_anchor
    current=stable_anchor(base)
    previous=configuration("brownfield")
    require(current["commit"]!=previous["commit"],"Falta release nova certificada")
    official=github("releases/tags/"+previous["tag"])
    require(official["id"]==previous["release_id"] and not official["prerelease"] and not official["draft"]
            and run("git","rev-parse",previous["commit"]+"^{tree}",cwd=ROOT)==previous["tree"],"Estável anterior mudou")
    tags={previous["commit"]:previous["tag"],current["commit"]:current["tag"]}
    def selected(sha):
        select(sha,False,tags[sha])
    def authenticate():
        require(stable_anchor(base)==current,"Release oficial mudou")
    fresh_cycle(current["commit"],selected,authenticate)
    upgrade_cycle(previous["commit"],current["commit"],selected,authenticate)
    print("Estável publicada consumida por tag em Greenfield e Brownfield com cleanup",flush=True)


def main():
    e=os.environ
    mode=e["MODE"]
    require(mode in {"candidate","probe","certify","greenfield","stable_greenfield","consume","recovery","lock","cleanup"} and e.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and e.get("GITHUB_REF")=="refs/heads/main" and e.get("GITHUB_REPOSITORY")==REPO and e.get("GITHUB_REPOSITORY_ID")==RID,"Contexto inválido")
    sha=e["GITHUB_SHA"]
    base=e.get("BASELINE_SHA") or sha
    require(not e.get("BASELINE_SHA") or base!=sha,"O SHA de baseline deve ser anterior à candidata")
    for rev in (base,sha): require(re.fullmatch("[0-9a-f]{40}",rev),"SHA inválido")
    require(run("git","rev-parse","HEAD",cwd=ROOT)==sha,"Checkout não é o commit do run")
    if base!=sha:
        require(base in run("git","rev-list","--first-parent",sha,cwd=ROOT).splitlines(),"A baseline precisa ser uma revisão anterior da main")
    require(not e.get("BASELINE_SHA") or mode=="certify","Baseline permitida apenas em certify")
    region=workload_region()
    require(e.get("AWS_REGION")==region and e.get("AWS_DEFAULT_REGION")==region,"Região divergente")
    identity=api("sts","get-caller-identity")
    account=e["LAB_AWS_ACCOUNT"]
    require(re.fullmatch("[0-9]{12}",account) and identity["Account"]==account and identity["Arn"].startswith(f"arn:aws:sts::{account}:assumed-role/{ROLE}/"),"Conta ou role divergente")
    require(e["LAB_STATE_BUCKET"]==f"cp-ecs-state-{RID}-{account}","Bucket inesperado")
    e.pop("TF_VAR_fargate_weight",None)
    e.update(TF_VAR_lab_account_id=account,TF_VAR_name=NAME,TF_VAR_region=region,
             EXPECTED_ARN=f"arn:aws:ecs:{region}:{account}:cluster/{NAME}")
    print("STS confirmou conta e role esperadas em",region,flush=True)
    if mode=="candidate":
        return candidate()
    if mode=="cleanup":
        cleanup(sha)
        return
    if mode=="consume":
        return consume_official(sha)
    if mode=="stable_greenfield":
        from pr.review import stable_anchor
        stable=stable_anchor(sha)
        return fresh_cycle(stable["commit"],lambda rev:select(rev,False,stable["tag"]),lambda:None)
    select(base,False)
    available()
    print("STS, backend e disponibilidade do nome verificados",flush=True)
    if mode=="probe": return
    if mode=="lock":
        lock_probe()
        return
    selected=base
    config_files=[CWD/"main.tf",CWD/".terraform.lock.hcl"]
    initial_files=[f.read_bytes() for f in config_files]
    lineage=None
    try:
        initial=validate(False,stage("create"))
        lineage=initial[0]
        if mode=="greenfield": return
        if mode=="recovery":
            print("Interrupção controlada após validação da instalação. Reinicializar pelo backend.",flush=True)
            raise RuntimeError("Interrupção controlada solicitada")
        if base!=sha:
            select(sha,False)
            require([f.read_bytes() for f in config_files]==initial_files,"HCL ou lockfile divergente")
            selected=sha
            compare_identity(initial,validate(False,stage("upgrade")))
            print("Upgrade verificado, alteração exclusiva de Product",flush=True)
            return
        else:
            print("Sem baseline anterior. Upgrade entre versões não executado.",flush=True)
        select(sha,True)
        compare_identity(initial,validate(True,stage("spot")))
    finally:
        # If init failed while changing revisions, restore the last verified checkout.
        cleanup(selected,lineage)
if __name__=="__main__":
    main()
