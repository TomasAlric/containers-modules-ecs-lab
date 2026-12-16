"""Local AWS CLI setup. No keys are passed to GitHub. Run outside Actions."""
import argparse, json, os, re, subprocess
REGION = "sa-east-1"
REPO = "TomasAlric/containers-modules-ecs-lab"
RID = "1498701422"
NAME = "cp-ecs-lab-" + RID
ROLE = "ContainersModulesEcsLab-" + RID
ISSUER = "token.actions.githubusercontent.com"
SUB = "repo:TomasAlric@82914085/containers-modules-ecs-lab@1498701422:ref:refs/heads/main"
POLICY = "EcsLabOnly"
KEY = "ecs-lab/" + RID + "/terraform.tfstate"

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def docs(account, bucket):
    cluster = f"arn:aws:ecs:{REGION}:{account}:cluster/{NAME}"
    oidc = f"arn:aws:iam::{account}:oidc-provider/{ISSUER}"
    trust = {"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Federated":oidc},
        "Action":"sts:AssumeRoleWithWebIdentity","Condition":{"StringEquals":{
            ISSUER+":aud":"sts.amazonaws.com", ISSUER+":sub":SUB}}}]}
    state = f"arn:aws:s3:::{bucket}/{KEY}"
    def allow(actions, resource, **equals):
        return {"Effect":"Allow","Action":actions,"Resource":resource,
                "Condition":{"StringEquals":{"aws:RequestedRegion":REGION,**equals}}}
    policy = {"Version":"2012-10-17","Statement":[
        allow(["ecs:CreateCluster"],cluster,**{"aws:RequestTag/ManagedBy":"ContainersProductsLab","aws:RequestTag/LabRun":NAME}),
        allow(["ecs:DescribeClusters","ecs:ListTagsForResource"],cluster),
        allow(["ecs:TagResource"],cluster,**{"ecs:CreateAction":"CreateCluster"}),
        allow(["ecs:TagResource"],cluster,**{"aws:ResourceTag/ManagedBy":"ContainersProductsLab",
                "aws:ResourceTag/LabRun":NAME,"aws:RequestTag/Product":"Containers Products"}),
        allow(["ecs:DeleteCluster","ecs:PutClusterCapacityProviders"],cluster,
              **{"aws:ResourceTag/ManagedBy":"ContainersProductsLab","aws:ResourceTag/LabRun":NAME}),
        allow(["s3:ListBucket"],"arn:aws:s3:::"+bucket),
        allow(["s3:GetObject","s3:PutObject"],[state,state+".tflock"]),
        allow(["s3:DeleteObject"],state+".tflock")]}
    return trust,policy

def execute(args,missing=None):
    p=subprocess.run(args,capture_output=True,text=True)
    if p.returncode:
        if missing and missing in p.stderr: return None
        raise SystemExit(p.stderr.strip() or "Comando falhou")
    return json.loads(p.stdout) if p.stdout.strip() else {}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile",required=True)
    ap.add_argument("--account",required=True,help="Conta pessoal esperada, 12 dígitos")
    ap.add_argument("--apply",action="store_true")
    ap.add_argument("--create-bucket",action="store_true")
    ap.add_argument("--bucket-only",action="store_true",help="Prepare apenas o backend antes de homologar o subject")
    ap.add_argument("--create-ecs-slr",action="store_true")
    opts=ap.parse_args()
    require(not os.getenv("GITHUB_ACTIONS"),"Execute localmente.")
    require(re.fullmatch("[0-9]{12}",opts.account),"Conta inválida")
    os.environ["AWS_PAGER"]=""
    def aws(*args,missing=None):
        return execute(["aws","--profile",opts.profile,"--region",REGION,"--output","json",*args],missing)
    account=aws("sts","get-caller-identity")["Account"]
    require(account==opts.account,"Conta do perfil diverge da conta esperada.")
    meta=execute(["gh","api","repos/"+REPO])
    require(str(meta["id"])==RID and meta["full_name"]==REPO and meta["owner"]["id"]==82914085 and meta["default_branch"]=="main","Repositório ou branch divergente")
    bucket=f"cp-ecs-state-{RID}-{account}"
    trust,policy=docs(account,bucket)
    provider=aws("iam","get-open-id-connect-provider","--open-id-connect-provider-arn",trust["Statement"][0]["Principal"]["Federated"])
    require(provider["Url"].removeprefix("https://").rstrip("/")==ISSUER and "sts.amazonaws.com" in provider["ClientIDList"],"Provedor OIDC incompatível")
    slr=aws("iam","get-role","--role-name","AWSServiceRoleForECS",missing="NoSuchEntity")
    role=aws("iam","get-role","--role-name",ROLE,missing="NoSuchEntity")
    inline=None
    if role:
        require(role["Role"]["AssumeRolePolicyDocument"]==trust and role["Role"]["Path"]=="/" and
                {"Key":"LabRepositoryId","Value":RID} in role["Role"].get("Tags",[]),"Role preexistente incompatível. Pare e revise.")
        require(not aws("iam","list-attached-role-policies","--role-name",ROLE)["AttachedPolicies"],"Role com políticas extras")
        names=aws("iam","list-role-policies","--role-name",ROLE)["PolicyNames"]
        require(set(names)<={POLICY},"Políticas inline extras")
        if POLICY in names:
            inline=aws("iam","get-role-policy","--role-name",ROLE,"--policy-name",POLICY)["PolicyDocument"]
            require(inline==policy,"Política divergente. Sem sobrescrita.")
    existing=aws("s3api","head-bucket","--bucket",bucket,"--expected-bucket-owner",account,missing="(404)")
    print("Conta final",account[-4:],"| região",REGION,"| role",ROLE,"| bucket", "existente" if existing is not None else "ausente","| AWSServiceRoleForECS", "existe" if slr else "ausente")
    if not opts.apply:
        print("Simulação, sem escritas. Trust e permissões propostas localmente.")
        print("OIDC", SUB, "ECS limitado ao cluster, S3 limitado ao state e lock")
        return
    require(slr or opts.create_ecs_slr,"Falta AWSServiceRoleForECS. Revise --create-ecs-slr.")
    require(existing is not None or opts.create_bucket,"Falta bucket dedicado. Revise --create-bucket.")
    names={s["name"] for s in execute(["gh","secret","list","--repo",REPO,"--json","name"])}
    require(role or not names.intersection({"LAB_AWS_ACCOUNT","LAB_STATE_BUCKET"}),"Secrets preexistentes sem role correspondente. Revise antes de continuar.")
    if existing is None:
        aws("s3api","create-bucket","--bucket",bucket,"--create-bucket-configuration","LocationConstraint="+REGION)
        aws("s3api","put-public-access-block","--bucket",bucket,"--public-access-block-configuration","BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true")
        aws("s3api","put-bucket-encryption","--bucket",bucket,"--server-side-encryption-configuration",
            json.dumps({"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}))
        aws("s3api","put-bucket-versioning","--bucket",bucket,"--versioning-configuration","Status=Enabled")
        aws("s3api","put-bucket-tagging","--bucket",bucket,"--tagging","TagSet=[{Key=LabRepositoryId,Value="+RID+"}]")
    require(aws("s3api","get-bucket-location","--bucket",bucket)["LocationConstraint"]==REGION,"Região de bucket incorreta")
    require({"Key":"LabRepositoryId","Value":RID} in aws("s3api","get-bucket-tagging","--bucket",bucket)["TagSet"],"Bucket não dedicado")
    require(aws("s3api","get-bucket-versioning","--bucket",bucket).get("Status")=="Enabled","Bucket sem versão")
    block=aws("s3api","get-public-access-block","--bucket",bucket)["PublicAccessBlockConfiguration"]
    require(len(block)==4 and all(block.values()),"Bucket sem bloqueio público integral")
    encryption=aws("s3api","get-bucket-encryption","--bucket",bucket)["ServerSideEncryptionConfiguration"]
    require([rule.get("ApplyServerSideEncryptionByDefault",{}).get("SSEAlgorithm")
             for rule in encryption["Rules"]]==["AES256"],"Criptografia divergente")
    print("Bucket verificado, privado, versionado e com SSE-S3")
    if opts.bucket_only: return
    if not slr:
        aws("iam","create-service-linked-role","--aws-service-name","ecs.amazonaws.com")
    if not role:
        aws("iam","create-role","--role-name",ROLE,"--assume-role-policy-document",json.dumps(trust),"--tags","Key=LabRepositoryId,Value="+RID)
        aws("iam","wait","role-exists","--role-name",ROLE)
    if not inline:
        aws("iam","put-role-policy","--role-name",ROLE,"--policy-name",POLICY,"--policy-document",json.dumps(policy))
    require(aws("iam","get-role-policy","--role-name",ROLE,"--policy-name",POLICY)["PolicyDocument"]==policy,"Readback da política divergente")
    require(aws("iam","get-role","--role-name",ROLE)["Role"]["AssumeRolePolicyDocument"]==trust,"Readback da trust divergente")
    for name,val in [("LAB_AWS_ACCOUNT",account),("LAB_STATE_BUCKET",bucket)]:
        if name not in names:
            subprocess.run(["gh","secret","set",name,"--repo",REPO],input=val,text=True,check=True)
        else:
            print(name,"já existe. Valor preservado, confirme no probe.")
    print("Bootstrap concluído. Rode probe na main antes da certificação.")
if __name__=="__main__":
    main()
