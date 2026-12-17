import sys, unittest, contextlib, io
import tempfile
from pathlib import Path
from unittest.mock import patch
import bootstrap as b
import certify as c

ARN="arn:aws:ecs:sa-east-1:123456789012:cluster/"+b.NAME
def plan(phase):
    values={
        c.CLUSTER:dict(name=b.NAME,id=ARN,arn=ARN,tags={"ManagedBy":"ContainersProductsLab","LabRun":b.NAME},
                       setting=[dict(name="containerInsights",value="disabled")]),
        c.CAPACITY:dict(cluster_name=b.NAME,id=b.NAME,capacity_providers=["FARGATE"],
                        default_capacity_provider_strategy=[dict(capacity_provider="FARGATE",base=0,weight=1)]),
        c.SLEEP:dict(id="sleep",create_duration="20s"),
    }
    rows=[]
    for addr,val in values.items():
        before,after,action=val,dict(val),"no-op"
        if phase=="create": before,action=None,"create"
        if phase=="delete": after,action=None,"delete"
        if phase=="upgrade" and addr==c.CLUSTER:
            after["tags"]={**before["tags"],"Product":"Containers Products"}
            action="update"
        if phase=="spot" and addr==c.CAPACITY:
            after["capacity_providers"]=["FARGATE","FARGATE_SPOT"]
            action="update"
        kind,provider=c.PROVIDERS[addr]
        rows.append(dict(address=addr,mode="managed",type=kind,provider_name=provider,
                         change=dict(actions=[action],before=before,after=after)))
    return dict(complete=True,applyable=True,errored=False,resource_changes=rows)

@patch.dict(c.os.environ,EXPECTED_ARN=ARN,AWS_REGION=b.REGION,AWS_DEFAULT_REGION=b.REGION,LAB_WORKLOAD_REGION=b.REGION)
class TestLab(unittest.TestCase):
    def test_pre_apply_guards(self):
        for fault in ("stale_main", "changed_plan", "none"):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                binary = Path(tmp) / "plan.bin"
                applied = []
                def terraform(command, *args):
                    if command == "plan":
                        binary.write_bytes(b"original")
                    elif command == "show":
                        if fault == "changed_plan":
                            binary.write_bytes(b"different")
                        return c.json.dumps(plan("create"))
                    elif command == "apply":
                        applied.append((args[-1], binary.read_bytes()))
                    else:
                        self.fail(command)
                head = "a" * 40
                remote = "b" * 40 if fault == "stale_main" else head
                with patch.object(c, "CWD", Path(tmp)), patch.object(c, "tf", side_effect=terraform), \
                        patch.dict(c.os.environ, GITHUB_SHA=head), patch.object(c, "run", return_value=remote):
                    if fault == "none":
                        c.stage("create")
                        self.assertEqual(applied, [("plan.bin", b"original")])
                    else:
                        with self.assertRaises(SystemExit):
                            c.stage("create")
                        self.assertFalse(applied)
                self.assertFalse(binary.exists())
    def test_trust(self):
        trust,perm=b.docs("123456789012","demo")
        eq=trust["Statement"][0]["Condition"]["StringEquals"]
        self.assertEqual(eq[b.ISSUER+":sub"],"repo:TomasAlric@82914085/containers-modules-ecs-lab@1498701422:ref:refs/heads/main")
        self.assertEqual(eq[b.ISSUER+":aud"],"sts.amazonaws.com")
        for rule in perm["Statement"]:
            self.assertNotIn("*",str(rule))
            self.assertEqual(rule["Condition"]["StringEquals"]["aws:RequestedRegion"],"sa-east-1")
            self.assertTrue(all(a.startswith(("ecs:","s3:")) for a in rule["Action"]))
            if "s3:DeleteObject" in rule["Action"]:
                self.assertTrue(rule["Resource"].endswith(".tflock"))
            if "ecs:DeleteCluster" in rule["Action"]:
                self.assertTrue(rule["Resource"].endswith("cluster/"+b.NAME))
                self.assertEqual(rule["Condition"]["StringEquals"]["aws:ResourceTag/LabRun"],b.NAME)
    def test_empty_backend(self):
        with patch.object(c,"tf",return_value="") as tf:
            self.assertEqual(c.inventory(),set())
            tf.assert_called_once_with("state","pull")
    def test_new_s3_backend(self):
        state=dict(version=4,lineage="new",serial=0,resources=[])
        with patch.object(c,"tf",return_value=c.json.dumps(state)) as tf:
            self.assertEqual(c.inventory(),set())
            tf.assert_called_once_with("state","pull")
    def test_unknown_state_format(self):
        for raw in ("{}",'{"version":4,"resources":null}','{"version":5,"resources":[]}'):
            with patch.object(c,"tf",return_value=raw), self.assertRaises(SystemExit):
                c.inventory()
    def test_state_command_failure(self):
        for sequence in ([RuntimeError()],['{"version":4,"resources":[{}]}', RuntimeError()]):
            with patch.object(c,"tf",side_effect=sequence), self.assertRaises(RuntimeError):
                c.inventory()
    def test_lock_release_on_failed_contention(self):
        import signal
        from types import SimpleNamespace
        head=SimpleNamespace(returncode=0,stdout='{"VersionId":"a","ETag":"b"}')
        missing=SimpleNamespace(returncode=1,stderr="(404)")
        for failed in (False,True):
            second=SimpleNamespace(returncode=0 if failed else 1,stderr="Error acquiring the state lock")
            with patch.dict(c.os.environ,LAB_STATE_BUCKET="fixture"), \
                    patch.object(c.subprocess,"run",side_effect=[missing,head,head,head,second,missing,head]), \
                    patch.object(c.subprocess,"Popen") as launch, patch.object(c,"inventory",return_value=set()):
                holder=launch.return_value
                holder.poll.return_value=None
                holder.wait.return_value=0
                if failed:
                    with self.assertRaises(SystemExit): c.lock_probe()
                else:
                    c.lock_probe()
                self.assertEqual([call.args[0] for call in holder.send_signal.call_args_list],
                                 [signal.SIGSTOP,signal.SIGCONT])
                holder.wait.assert_called_once()
    def test_reject_foreign_state(self):
        with patch.object(c,"tf",side_effect=['{"version":4,"resources":[{}]}',"aws_instance.unknown"]):
            with self.assertRaises(SystemExit): c.inventory()
    def test_no_replacement(self):
        for action in [["delete","create"],["create","delete"],["delete"],["create"],["forget"]]:
            p=plan("upgrade")
            p["resource_changes"][0]["change"]["actions"]=action
            with self.assertRaises(SystemExit): c.check_plan(p,"upgrade")
    def test_create(self):
        p=plan("create")
        self.assertEqual(set(c.check_plan(p,"create")),c.MANAGED)
        for field,bad in (("name","foreign"),("tags",{}),("setting",[]),("configuration",[{}])):
            p=plan("create")
            p["resource_changes"][0]["change"]["after"][field]=bad
            with self.assertRaises(SystemExit): c.check_plan(p,"create")
    def test_product_only(self):
        self.assertEqual(c.check_plan(plan("upgrade"),"upgrade"),{c.CLUSTER:["update"]})
        for bad in ({"tags":c.owner_tags(b.NAME)},{"tags":{**c.owner_tags(b.NAME),"Product":"other"}},
                    {"arn":"other"},{"tags_all":{"Unexpected":"value"}},{"extra":"unexpected"}):
            p=plan("upgrade")
            p["resource_changes"][0]["change"]["after"].update(bad)
            with self.assertRaises(SystemExit): c.check_plan(p,"upgrade")
        with self.assertRaises(SystemExit): c.check_plan(plan("noop"),"upgrade")
    def test_spot_only(self):
        self.assertEqual(c.check_plan(plan("spot"),"spot"),{c.CAPACITY:["update"]})
        with self.assertRaises(SystemExit): c.check_plan(plan("upgrade"),"spot")
        for bad in ({"capacity_providers":["FARGATE"]},{"capacity_providers":["FARGATE_SPOT"]},
                    {"default_capacity_provider_strategy":[]},{"extra":True}):
            p=plan("spot")
            p["resource_changes"][1]["change"]["after"].update(bad)
            with self.assertRaises(SystemExit): c.check_plan(p,"spot")
    def test_guard(self):
        for k,v in [("complete",False),("errored",True),("applyable",False),("resource_drift",[{}])]:
            p=plan("upgrade")
            p[k]=v
            with self.assertRaises(SystemExit): c.check_plan(p,"upgrade")
        p=plan("spot")
        p["resource_changes"][1]["change"]["after_unknown"]={"capacity_providers":True}
        with self.assertRaises(SystemExit): c.check_plan(p,"spot")
    def test_scope(self):
        for bad in (c.CLUSTER,"aws_iam_role.test"):
            p=plan("upgrade")
            p["resource_changes"][1]["address"]=bad
            with self.assertRaises(SystemExit): c.check_plan(p,"upgrade")
    def test_destroy_only_accepts_the_known_unresolved_input_checks(self):
        checks = [
            {"address": {"kind": "var", "name": name, "module": "module.ecs",
                         "to_display": f"module.ecs.var.{name}"}, "status": "unknown"}
            for name in ("name", "tags", "fargate_weight")
        ]
        checks.append({"address": {"kind": "var", "name": "wrapper_sha", "to_display": "var.wrapper_sha"},
                       "status": "unknown"})
        destroy = {**plan("delete"), "checks": checks}
        self.assertEqual(c.check_plan(destroy, "delete", c.MANAGED),
                         {addr: ["delete"] for addr in c.MANAGED})
        for phase in ("create", "compatible"):
            with self.subTest(phase=phase), self.assertRaises(SystemExit):
                c.check_plan({**plan("create"), "checks": checks}, phase)
        for refused in [
            {"address": {"kind": "var", "name": "region", "to_display": "var.region"}, "status": "unknown"},
            {"address": {**checks[0]["address"], "module": "module.ecs.module.cluster"}, "status": "unknown"},
            {"address": {**checks[0]["address"], "name": "other"}, "status": "unknown"},
            {"address": {**checks[0]["address"], "name": "invalid.name",
                         "to_display": "module.ecs.var.invalid.name"}, "status": "unknown"},
            {"address": checks[0]["address"], "status": "fail"},
            {"address": checks[0]["address"], "status": "error"},
            {"address": checks[0]["address"], "status": "unknown", "instances": [{"status": "fail"}]},
            {"address": checks[0]["address"], "status": "unknown", "instances": [{"status": "unknown"}]},
            {"address": {"kind": "check", "to_display": "var.wrapper_sha"}, "status": "unknown"},
        ]:
            with self.subTest(refused=refused), self.assertRaises(SystemExit):
                c.check_plan({**destroy, "checks": [refused]}, "delete", c.MANAGED)
        with self.assertRaises(SystemExit):
            c.check_plan(destroy, "delete", {c.CLUSTER})


    def test_cleanup_rejects_update(self):
        self.assertEqual(set(c.check_plan(plan("delete"),"delete",c.MANAGED)),c.MANAGED)
        with self.assertRaises(SystemExit): c.check_plan(plan("upgrade"),"delete",c.MANAGED)
        with self.assertRaises(SystemExit): c.check_plan(plan("delete"),"delete",{c.CLUSTER})
        p=plan("delete")
        p["resource_changes"][0]["change"]["before"]["tags"]={}
        with self.assertRaises(SystemExit): c.check_plan(p,"delete",c.MANAGED)
    def test_cleanup_on_error(self):
        with patch.dict(c.os.environ,{"MODE":"certify","GITHUB_EVENT_NAME":"workflow_dispatch","GITHUB_REF":"refs/heads/main","GITHUB_REPOSITORY":b.REPO,"GITHUB_REPOSITORY_ID":b.RID,"GITHUB_SHA":"a"*40,"BASELINE_SHA":"","LAB_AWS_ACCOUNT":"123456789012","LAB_STATE_BUCKET":"cp-ecs-state-"+b.RID+"-123456789012"}), patch.object(c,"api",return_value={"Account":"123456789012","Arn":"arn:aws:sts::123456789012:assumed-role/"+b.ROLE+"/test"}), patch.object(c,"run",return_value="a"*40), patch.object(c,"select"), patch.object(c,"inventory",return_value=set()),patch.object(c,"status",return_value=None),patch.object(c,"stage",side_effect=RuntimeError),patch.object(c,"cleanup") as cleanup:
            with self.assertRaises(RuntimeError): c.main()
            cleanup.assert_called_once_with("a"*40,None)
    def test_cleanup_avoids_untracked(self):
        with patch.object(c,"select"), patch.object(c,"inventory",return_value=set()),patch.object(c,"status",return_value={"status":"ACTIVE"}),patch.object(c,"stage") as stage:
            with self.assertRaises(SystemExit): c.cleanup("a"*40)
            stage.assert_not_called()
    def test_cleanup_avoids_changed_lineage(self):
        with patch.object(c,"select"),patch.object(c,"inventory",return_value=c.MANAGED), \
                patch.object(c,"status",return_value={"status":"ACTIVE"}),patch.object(c,"stage") as stage, \
                patch.object(c,"read_state",return_value=({"lineage":"other"},{})):
            with self.assertRaises(SystemExit): c.cleanup("a"*40,"original")
            stage.assert_not_called()
    def test_failed_candidate_init_recovers_with_baseline(self):
        baseline,head="b"*40,"a"*40
        env=dict(MODE="certify",GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main",
                 GITHUB_REPOSITORY=b.REPO,GITHUB_REPOSITORY_ID=b.RID,GITHUB_SHA=head,BASELINE_SHA=baseline,
                 LAB_AWS_ACCOUNT="123456789012",LAB_STATE_BUCKET="cp-ecs-state-"+b.RID+"-123456789012")
        identity=dict(Account=env["LAB_AWS_ACCOUNT"],Arn="arn:aws:sts::123456789012:assumed-role/"+b.ROLE+"/test")
        with patch.dict(c.os.environ,env),patch.object(c,"api",return_value=identity), \
                patch.object(c,"run",side_effect=[head,baseline]),patch.object(c,"status",return_value=None), \
                patch.object(c,"select",side_effect=[None,RuntimeError("init failed")]), \
                patch.object(c,"validate",return_value=("original",ARN,{},6)),patch.object(c,"inventory",return_value=set()), \
                patch.object(c,"stage") as stage,patch.object(c,"cleanup") as cleanup:
            with self.assertRaisesRegex(RuntimeError,"init failed"): c.main()
            stage.assert_called_once_with("create")
            cleanup.assert_called_once_with(baseline,"original")
    def test_checkout(self):
        values=["https://example.invalid", "a"*40+"\n"+"b"*40,""]
        for i,bad in enumerate(("different","a"*40+"\n"+"c"*40," M main.tf")):
            replies=values.copy()
            replies[i]=bad
            with patch.object(c,"run",side_effect=replies),self.assertRaises(SystemExit):
                c.check_git(c.CWD,values[0],"a"*40,"b"*40)
    def test_product_readback_required(self):
        live=dict(status="ACTIVE",capacityProviders=["FARGATE"],tags=[],
                  defaultCapacityProviderStrategy=[dict(capacityProvider="FARGATE",weight=1)],
                  settings=[dict(name="containerInsights",value="disabled")])
        with patch.object(c,"status",return_value=live),patch.object(c.time,"sleep"):
            with self.assertRaises(RuntimeError): c.verify(False,c.PRODUCT)
            live["tags"]=[dict(key="Product",value=c.PRODUCT)]
            c.verify(False,c.PRODUCT)
    def test_readback_tasks(self):
        live={"clusterArn":"test","status":"ACTIVE","tags":[{"key":"ManagedBy","value":"ContainersProductsLab"},{"key":"LabRun","value":b.NAME}],"runningTasksCount":1,"activeServicesCount":0,"registeredContainerInstancesCount":0,"pendingTasksCount":0}
        with patch.dict(c.os.environ,EXPECTED_ARN="test"), patch.object(c,"api",return_value={"clusters":[live]}):
            with self.assertRaises(SystemExit): c.status()
    @patch.dict(b.os.environ,GITHUB_ACTIONS="")
    def test_account(self):
        with patch.object(sys,"argv",["bootstrap.py","--profile","fake","--account","123456789012","--apply"]),patch.object(b,"execute",return_value={"Account":"999999999999"}) as cmd:
            with self.assertRaises(SystemExit): b.main()
            self.assertEqual(cmd.call_count,1)

    @patch.dict(b.os.environ,GITHUB_ACTIONS="")
    def test_bootstrap_repeat(self):
        account="123456789012"
        store={}
        writes=[]
        def execute(args,missing=None):
            if args[0]=="gh":
                if args[1]=="api":
                    return {"id":int(b.RID),"full_name":b.REPO,"default_branch":"main","owner":{"id":82914085}}
                return [{"name":name} for name in store.get("secrets",[])]
            command=args[8]
            if command=="get-caller-identity": return {"Account":account}
            if command=="get-open-id-connect-provider": return {"Url":b.ISSUER,"ClientIDList":["sts.amazonaws.com"]}
            if command=="get-role":
                if args[-1]=="AWSServiceRoleForECS": return {"Role":{"Path":"/aws-service-role/"}}
                return store.get("role")
            if command=="head-bucket": return store.get("bucket")
            if command in ("create-bucket","put-public-access-block","put-bucket-encryption","put-bucket-versioning","put-bucket-tagging"):
                store["bucket"]={}
                writes.append(command)
                return {}
            if command=="get-bucket-encryption":
                return {"ServerSideEncryptionConfiguration":{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}}
            if command=="get-bucket-location":return {"LocationConstraint":b.REGION}
            if command=="get-bucket-tagging":return {"TagSet":[{"Key":"LabRepositoryId","Value":b.RID}]}
            if command=="get-bucket-versioning":return {"Status":"Enabled"}
            if command=="get-public-access-block":return {"PublicAccessBlockConfiguration":dict.fromkeys(range(4),True)}
            if command=="create-role":
                writes.append(command)
                store["role"]={"Role":{"AssumeRolePolicyDocument":b.json.loads(args[args.index("--assume-role-policy-document")+1]),"Path":"/","Tags":[{"Key":"LabRepositoryId","Value":b.RID}]}}
                return {}
            if command=="wait":return {}
            if command=="put-role-policy":
                writes.append(command)
                store["policy"]={"PolicyDocument":b.json.loads(args[-1])}
                return {}
            if command=="get-role-policy":return store["policy"]
            if command=="list-role-policies":return {"PolicyNames":[b.POLICY]}
            if command=="list-attached-role-policies":return {"AttachedPolicies":[]}
            raise AssertionError(command)
        def secrets(args,**kwargs):
            store.setdefault("secrets",[]).append(args[3])
            writes.append(args[3])
        args=["bootstrap.py","--profile","demo","--account",account]
        with patch.object(b,"execute",side_effect=execute),patch.object(b.subprocess,"run",side_effect=secrets),patch.object(sys,"argv",args),contextlib.redirect_stdout(io.StringIO()):
            b.main()
            self.assertEqual(writes,[])
            args.extend(["--apply","--create-bucket"])
            b.main()
            self.assertEqual(len(writes),9)
            writes.clear()
            b.main()
            self.assertEqual(writes,[])
if __name__=="__main__":
    unittest.main(buffer=True)
