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
        replies = [pr, {"sha":"new"}, {"id":anchor["release_id"],"tag_name":anchor["tag"]},
                   {"object":{"sha":anchor["commit"]}}, {"workflow_runs":[]}]
        with patch.object(review, "api", side_effect=replies), patch.object(review, "git",
                side_effect=["new","","feature",anchor["tree"],"head-tree","base-tree"]):
            s = review.snapshot(7)
        self.assertEqual((s["base"],s["observed"],s["profile"]), ("new","old","stale"))
        self.assertFalse(s["current"])

    def test_cleanup_survives_failure(self):
        reviewed = dict(head="head", stable="stable")
        with patch.object(review,"authorized",return_value=reviewed), \
                patch.object(review,"configuration",return_value={"approved":{"blob":{"expect":"noop"}}}), \
                patch.object(c,"run",return_value="blob"), patch.object(c,"select"), \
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
