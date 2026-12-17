"""Independent contract and policy controls. No calls to AWS or GitHub."""
import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from assessment import assess, contract, compare
from boundaries import BASE, BUILD, RUN, STABLE, git, joint
from matrix import INVENTORY, ADDRESS
from pr import review
from ecs_upgrade import assess_ecs, ecs
from test_lab import plan as scenario, ARN

DOCS = "8c95278ef48c38374f143aec65d16d239001f372"


def interface(rev):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for path in git("ls-tree","--name-only",rev).splitlines():
            if path.endswith((".tf",".tf.json")):
                (root/path).write_text(git("show",rev+":"+path))
        return contract(root)


def sample():
    before = dict(input=dict(label="blue",weight=1),id="unchanged",output={})
    after = copy.deepcopy(before)
    after["input"]["label"] = "green"
    return dict(format_version="1.2",complete=True,errored=False,applyable=True,output_changes={},
                resource_changes=[dict(address=ADDRESS,mode="managed",type="terraform_data",
                    change=dict(actions=["update"],before=before,after=after,after_unknown={"output":True}))])


class Assessment(unittest.TestCase):
    def test_unchanged_consumer_and_real_contracts(self):
        stable = interface(STABLE)
        run = compare(stable,interface(RUN))
        build = compare(stable,interface(BUILD))
        self.assertEqual(run,{"variable.tags":["validation"]})
        self.assertEqual(build,{"variable.fargate_weight":["added","optional"],"output.fargate_weight":["added"]})
        self.assertEqual(compare(stable,interface(joint())),{**run,**build})
        self.assertEqual(interface(joint())["variable.fargate_weight"]["default"],1)
        print("Contract deltas",run,build)

    def test_credentialed_hcl_disallows_files_and_provider_functions(self):
        for expression in ('file("secret")', '"${file("secret")}"', 'provider::example::read()',
                           '<<EOT\n${file("secret")}\nEOT\n',
                           '<<-EOT\n${file("secret")}\nEOT\n'):
            with self.subTest(expression=expression), self.assertRaises(RuntimeError):
                review.checked_hcl('output "sample" { value = ' + expression + '}')
        with self.assertRaises(RuntimeError):
            review.checked_hcl('output "sample" { value = "test" sensitive = true }')
        for revision in (STABLE,RUN,BUILD):
            review.approved_hcl(revision)
        self.assertTrue(review.checked_hcl('output "sample" { value = join("-", ["plain", "output"]) }'))

    def test_scope_is_not_authorization(self):
        self.assertEqual(review.classify(BASE,joint()),"unreviewed")
        self.assertEqual(review.classify(BASE,DOCS),"docs")
        self.assertEqual(compare(interface(BASE),interface(DOCS)),{})
        print("G27 docs only. Joint tree offline only",joint())

    def test_no_automatic_credential_eligibility(self):
        for profile in ("unreviewed","docs","stale"):
            env = dict(GITHUB_REPOSITORY=review.REPO,GITHUB_REPOSITORY_ID=str(review.REPOSITORY_ID),
                GITHUB_EVENT_NAME="workflow_dispatch",GITHUB_REF="refs/heads/main",GITHUB_ACTOR_ID=str(review.OWNER),
                GITHUB_RUN_ATTEMPT="1",PR_NUMBER="7",GITHUB_SHA=BASE)
            with patch.dict(review.os.environ,env), patch.object(review,"snapshot",
                    return_value=dict(current=True,draft=False,base=BASE,profile=profile)), self.assertRaises(RuntimeError):
                review.authorized()

    def test_unresolved_evidence(self):
        for field,val in (("complete",False),("errored",True),("deferred_changes",[{}]),("resource_drift",[{}]),
                          ("action_invocations",[{}]),("checks",[{"status":"unknown"}]),("format_version","2.0"),
                          ("output_changes",None),("resource_changes",[]),("applyable",False)):
            self.assertEqual(assess({**sample(),field:val}, INVENTORY)["decision"],"REVIEW")
        for change in ({"after_unknown":{"input":{"weight":True}}},{"actions":["forget"]},{"importing":{"id":"other"}}):
            p=sample()
            p["resource_changes"][0]["change"].update(change)
            self.assertEqual(assess(p,INVENTORY)["decision"],"REVIEW")
        p=sample()
        p["resource_changes"][0]["change"]["after"]["id"]="replaced"
        self.assertEqual(assess(p,INVENTORY)["decision"],"REVIEW")
        self.assertEqual(assess(sample(),INVENTORY)["decision"],"COMPATIBLE")

    @patch.dict(ecs.os.environ,EXPECTED_ARN=ARN)
    def test_ecs_without_result_profile(self):
        for source in ("upgrade","spot","noop","additive"):
            p = scenario(source)
            p.update(format_version="1.2",output_changes={},applyable=source!="noop")
            for row in p["resource_changes"]:
                row["type"]=row["address"].split(".")[-2]
            if source=="additive":
                p["output_changes"]["novel"] = dict(actions=["create"],before=None,after="public")
            result=assess_ecs(p)
            self.assertEqual(result["decision"],"COMPATIBLE")
            self.assertEqual(result["counts"]["update"],int(source in ("upgrade","spot")))
            self.assertEqual(bool(result["outputs"]),source=="additive")
            print("SIMULATED ECS",source,result["counts"],result["outputs"])
            c=p["resource_changes"][0]["change"]
            for change in ({"after_unknown":{"tags":True}},{"actions":["forget"]}):
                with patch.dict(c,change):
                    self.assertEqual(assess_ecs(p)["decision"],"REVIEW")
            for op in (["delete"],["create","delete"],["delete","create"]):
                with patch.dict(c,actions=op):
                    self.assertEqual(assess_ecs(p)["decision"],"BLOCK")
            with patch.dict(c["after"],name="foreign"):
                self.assertEqual(assess_ecs(p)["decision"],"REVIEW")

    def test_base_advance(self):
        # No network. Compare Git identities and a synthetic changed ticket.
        old_base = git("rev-parse",BASE+"^")
        old_ticket = review.digest(dict(head=BUILD,base=old_base))
        data = dict(head=BUILD,base=BASE)
        self.assertNotEqual(old_ticket, review.digest(data))
        self.assertEqual(git("merge-base",RUN,BUILD),BASE)
        self.assertNotEqual(git("merge-base",RUN,BUILD),RUN)
        self.assertNotEqual(git("rev-parse",BUILD+"^{tree}"),joint())
        self.assertEqual(review.classify(RUN,joint()),"unreviewed")


if __name__=="__main__":
    unittest.main()
