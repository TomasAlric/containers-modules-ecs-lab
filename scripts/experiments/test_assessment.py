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
from pr.observations import parse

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

    def test_missing_logs(self):
        with self.assertRaises(RuntimeError):
            parse([],dict(head=RUN,tree=git("rev-parse",RUN+"^{tree}")))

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
