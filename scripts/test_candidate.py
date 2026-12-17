"""Fail closed without provisioning. Same fixture identities as the historical regressions."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import certify as c
import bootstrap as b
from pr import review
from test_lab import ARN, plan


def compatible(phase):
    value = plan("noop")
    value["applyable"] = phase == "output"
    for row in value["resource_changes"]:
        if row["address"] == c.CLUSTER:
            for key in ("before", "after"):
                row["change"][key]["tags"]["Product"] = c.PRODUCT
    if phase == "output":
        value["output_changes"] = {"fargate_weight": dict(actions=["create"], before=None, after=1)}
    return value


@patch.dict(c.os.environ, EXPECTED_ARN=ARN, AWS_REGION=b.REGION, AWS_DEFAULT_REGION=b.REGION)
class TestCandidate(unittest.TestCase):
    def test_noop_and_output(self):
        for phase in ("noop", "output"):
            with self.subTest(phase=phase), tempfile.TemporaryDirectory() as tmp:
                binary = Path(tmp) / "plan.bin"
                applied = []
                def terraform(cmd, *args):
                    if cmd == "plan":
                        binary.write_bytes(b"approved")
                    elif cmd == "show":
                        return c.json.dumps(compatible(phase))
                    elif cmd == "apply":
                        applied.append((args[-1], binary.read_bytes()))
                    else:
                        self.fail(cmd)
                with patch.object(c, "CWD", Path(tmp)), patch.object(c, "tf", side_effect=terraform), \
                        patch.dict(c.os.environ, GITHUB_SHA="a"*40), patch.object(c, "run", return_value="a"*40):
                    self.assertEqual(c.stage(phase), c.PRODUCT)
                self.assertEqual(applied, [] if phase == "noop" else [("plan.bin", b"approved")])
                self.assertFalse(binary.exists())

    def test_reject_unexpected_effects(self):
        for phase in ("noop", "output"):
            for field, value in (("complete", False), ("errored", True), ("action_invocations", [{}]),
                                 ("resource_drift", [{}]), ("deferred_changes", [{}]), ("resource_changes", [])):
                with self.subTest(phase=phase, field=field), self.assertRaises(SystemExit):
                    c.check_plan({**compatible(phase), field: value}, phase)
            for fault in ({"actions": ["delete", "create"]}, {"actions": ["update"]},
                          {"after_unknown": {"tags": True}}, {"actions": ["forget"]}):
                case = compatible(phase)
                case["resource_changes"][0]["change"].update(fault)
                with self.assertRaises(SystemExit):
                    c.check_plan(case, phase)
        for change in ({"after": 2}, {"after": True}, {"after_unknown": True}, {"actions": ["delete"]}):
            case = compatible("output")
            case["output_changes"]["fargate_weight"].update(change)
            with self.assertRaises(SystemExit):
                c.check_plan(case, "output")

    def test_attempt_and_base(self):
        r = dict(id=1, head_sha="head", workflow_id=456059826, event="pull_request",
                 head_repository={"id": review.REPOSITORY_ID}, display_title="contracts pr-7 base-old",
                 run_attempt=1, conclusion="success")
        with patch.object(review, "api", return_value={"workflow_runs":[r]}):
            self.assertEqual(review.latest_ci(7,"head","new")["status"], "stale")
            self.assertEqual(review.latest_ci(8,"head","old")["status"], "missing")
        jobs = {"jobs":[{"name":"contracts","conclusion":"success"}]}
        assets = {"artifacts":[dict(name="ecs-contracts-1-1",expired=False,digest="sha256:"+"f"*64,id=7)]}
        for attempt, status in ((1,"success"),(2,"incomplete")):
            r["run_attempt"] = attempt
            with patch.object(review,"api",side_effect=[{"workflow_runs":[r]},jobs,assets]):
                self.assertEqual(review.latest_ci(7,"head","old")["status"],status)

    def test_stale_pr_base_cannot_authorize(self):
        repo = {"id": review.REPOSITORY_ID}
        pr = dict(state="open", base=dict(ref="main",sha="old",repo=repo),
                  head=dict(sha="feature",repo=repo), draft=False, title="fix: tags", body="",
                  merge_commit_sha="old-merge")
        anchor = review.configuration("brownfield")
        replies = [pr, {"sha":"new"}, {"workflow_runs":[]}]
        with patch.object(review, "api", side_effect=replies), patch.object(review, "stable_anchor", return_value=anchor), \
                patch.object(review, "git", side_effect=["new","","feature","head-tree","base-tree"]):
            s = review.snapshot(7)
        self.assertEqual((s["base"],s["observed"],s["profile"]), ("new","old","stale"))
        self.assertFalse(s["current"])

    def test_discover_compatible_effects(self):
        for phase, expected_output in (("noop", {}), ("output", {"fargate_weight":"create"})):
            p=compatible(phase)
            report=c.effect(p,"compatible",c.check_plan(p,"compatible"),"a"*64)
            self.assertEqual(report["outputs"],expected_output)
            self.assertEqual(report["operations"],dict(create=0,update=0,replace=0,delete=0))
        product=plan("upgrade")
        self.assertEqual(c.check_plan(product,"compatible"),{c.CLUSTER:["update"]})
        unknown=compatible("noop")
        unknown["resource_changes"][0]["change"]["after_unknown"]={"id":True}
        with self.assertRaises(SystemExit):
            c.check_plan(unknown,"compatible")
        for actions in (["delete","create"],["delete"],["forget"]):
            mutated=plan("upgrade")
            mutated["resource_changes"][0]["change"]["actions"]=actions
            with self.assertRaises(SystemExit):
                c.check_plan(mutated,"compatible")
        for checks in ([],[{"status":"pass"}],[{"status":"unknown"}]):
            p=compatible("noop")
            p["checks"]=checks
            if checks and checks[0]["status"]!="pass":
                with self.assertRaises(SystemExit):
                    c.check_plan(p,"compatible")
            else:
                self.assertEqual(c.check_plan(p,"compatible"),{})

    def test_scope_independent_of_blobs_and_exact_release_files(self):
        files = ["main.tf", "main.tf\nREADME.md", "scripts/certify.py\nmain.tf",
                 ".release-please-manifest.json\nCHANGELOG.md",
                 ".release-please-manifest.json\nCHANGELOG.md\nmain.tf"]
        expected_scopes = [("functional","unreviewed"),("functional","unreviewed"),
                           ("unreviewed","unreviewed"),("unreviewed","release"),("unreviewed","unreviewed")]
        for changed, (functional,release) in zip(files,expected_scopes):
            with patch.object(review,"git",return_value=changed):
                self.assertEqual(review.execution_scope("base","head","fix/lab",True),functional)
                self.assertEqual(review.execution_scope("base","head",review.RELEASE_BRANCH,True),release)
                self.assertEqual(review.execution_scope("base","head",review.RELEASE_BRANCH,False),"unreviewed")

    def test_owner_authorization_pins_current_tree(self):
        sha,base,tree="a"*40,"b"*40,"c"*40
        reviewed = dict(current=True, draft=False, base=base, scope="functional", ci={"status":"success"},
                        head=sha, tree=tree, ticket="ticket")
        env = dict(GITHUB_REPOSITORY=review.REPO,GITHUB_REPOSITORY_ID=str(review.REPOSITORY_ID),
                   GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main",
                   GITHUB_ACTOR_ID=str(review.OWNER),GITHUB_RUN_ATTEMPT="1",PR_NUMBER="7",
                   GITHUB_SHA=base,APPROVED_HEAD=sha,APPROVED_TREE=tree,APPROVED_TICKET="ticket",
                   APPROVED_SCENARIO="standard")
        with patch.dict(review.os.environ,env), patch.object(review,"snapshot",return_value=reviewed), \
                patch.object(review,"approved_hcl") as exact:
            self.assertEqual(review.authorized(),reviewed)
            exact.assert_called_once_with(sha)
            for key,value in (("APPROVED_TREE","d"*40),("APPROVED_TICKET","obsolete"),("GITHUB_RUN_ATTEMPT","2")):
                with patch.dict(review.os.environ,{key:value}),self.assertRaises(RuntimeError):
                    review.authorized()
            exact.assert_called_once_with(sha)

    def test_weighted_cycle_uses_the_temporary_terraform_workspace(self):
        original = c.CWD
        revision = "a" * 40

        def check_working_directory(sha, select, authenticate):
            self.assertEqual(sha, revision)
            self.assertNotEqual(c.CWD, original)
            self.assertTrue((c.CWD / "weight_override.tf").is_file())
            self.assertTrue((c.CWD / "variables.tf").is_file())
            c.tf("version")
            self.assertEqual(process.call_args.kwargs["cwd"], c.CWD)
            self.assertEqual(process.call_args.kwargs["env"]["TF_VAR_fargate_weight"], "2")
            return {"cleanup": True}

        with patch.dict(c.os.environ), patch.object(c.subprocess, "run") as process, \
                patch.object(c, "fresh_cycle", side_effect=check_working_directory):
            process.return_value.returncode = 0
            process.return_value.stdout = ""
            self.assertEqual(c.weighted_cycle(revision, lambda: None), {"cleanup": True, "weight": 2})
        self.assertEqual(c.CWD, original)

    def test_terraform_subprocess_does_not_inherit_github_identity(self):
        env=dict(GH_TOKEN="fixture",GITHUB_TOKEN="fixture",ACTIONS_ID_TOKEN_REQUEST_TOKEN="fixture",
                 ACTIONS_ID_TOKEN_REQUEST_URL="fixture",AWS_SESSION_TOKEN="fixture")
        with patch.dict(c.os.environ,env), patch.object(c.subprocess,"run") as run:
            run.return_value.returncode=0
            run.return_value.stdout=""
            c.tf("version")
            actual=run.call_args.kwargs["env"]
            self.assertEqual(set(env)&actual.keys(),{"AWS_SESSION_TOKEN"})

    def test_provider_and_type_mismatch_are_not_safe(self):
        for key,value in (("type","aws_ecs_service"),("provider_name","example.invalid/unknown/provider")):
            p=compatible("noop")
            p["resource_changes"][0][key]=value
            with self.assertRaisesRegex(SystemExit,"Tipo ou provider"):
                c.check_plan(p,"compatible")

    def test_other_region_must_be_empty_before_provisioning(self):
        with patch.object(c,"inventory",return_value=set()), patch.object(c,"status",side_effect=[None,None]):
            c.available()
        with patch.object(c,"inventory",return_value=set()), patch.object(c,"status",side_effect=[None,{"status":"ACTIVE"}]):
            with self.assertRaisesRegex(SystemExit,"outra região"):
                c.available()

    def test_cleanup_refuses_other_region_even_if_ARN_matches(self):
        deleted=plan("delete")
        deleted["resource_changes"][0]["change"]["before"]["region"]="sa-east-1"
        with patch.dict(c.os.environ,LAB_WORKLOAD_REGION="us-east-1"):
            with self.assertRaisesRegex(SystemExit,"Região do state"):
                c.check_plan(deleted,"delete",c.MANAGED)

    def test_certificate_after_cleanup_and_current_ticket_only(self):
        sha,base,tree="a"*40,"b"*40,"c"*40
        s=dict(number=21,scope="release",head=sha,base=base,tree=tree,merge="f"*40,stable="d"*40,policy="e"*40,
               release_metadata="1"*64,ticket="2"*64,ci={"id":123,"attempt":1})
        cycle={"cleanup":True}
        with tempfile.TemporaryDirectory() as tmp:
            env=dict(RUNNER_TEMP=tmp,GITHUB_RUN_ATTEMPT="1",GITHUB_RUN_ID="555",APPROVED_SCENARIO="standard")
            result=Path(tmp)/"ecs-evidence.json"
            with patch.dict(c.os.environ,env), patch.object(review,"authorized",return_value=s), \
                    patch.object(c,"fresh_cycle",return_value=cycle), \
                    patch.object(c,"upgrade_cycle",side_effect=RuntimeError("cleanup failed")):
                with self.assertRaisesRegex(RuntimeError,"cleanup failed"):
                    c.candidate()
                self.assertFalse(result.exists())
            with patch.dict(c.os.environ,env), patch.object(review,"authorized",side_effect=[s,{**s,"ticket":"stale"}]), \
                    patch.object(c,"fresh_cycle",return_value=cycle),patch.object(c,"upgrade_cycle",return_value=cycle):
                with self.assertRaisesRegex(SystemExit,"Proposta mudou"):
                    c.candidate()
                self.assertFalse(result.exists())
            with patch.dict(c.os.environ,env), patch.object(review,"authorized",return_value=s), \
                    patch.object(c,"fresh_cycle",return_value=cycle), patch.object(c,"upgrade_cycle",return_value=cycle), \
                    patch.object(c,"tf",return_value='{"terraform_version":"1.17.3"}'):
                c.candidate()
            record=c.json.loads(result.read_bytes())
            self.assertEqual((record["pr"],record["head"],record["kind"],record["metadata"]),
                             (21,sha,"release",s["release_metadata"]))
            self.assertTrue(record["scenarios"]["brownfield"]["cleanup"])
            self.assertNotIn("serial",record)

    def test_cleanup_survives_failure(self):
        reviewed = dict(head="head", stable="stable")
        with patch.object(review,"authorized",return_value=reviewed), \
                patch.object(c,"select"), \
                patch.object(c,"inventory",return_value=set()), patch.object(c,"status",return_value=None), \
                patch.object(c,"stage",side_effect=RuntimeError("apply")), patch.object(c,"cleanup") as cleanup:
            with self.assertRaisesRegex(RuntimeError,"apply"):
                c.candidate()
            cleanup.assert_called_once_with("head",None)
            cleanup.side_effect = RuntimeError("cleanup")
            with self.assertRaisesRegex(RuntimeError,"cleanup"):
                c.candidate()


if __name__ == "__main__":
    unittest.main()
