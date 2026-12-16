"""Offline examples. The real validation runs in contracts.sh."""
import json
import unittest
from unittest.mock import patch

import impact


class TestImpact(unittest.TestCase):
    def setUp(self):
        self.base = {"main.tf": b'tags = merge(var.tags, { ManagedBy = "ContainersProductsLab", LabRun = var.name })',
                     "versions.tf": b"versions", ".terraform.lock.hcl": b"lock"}
        self.head = {**self.base, "main.tf": b'tags = merge(var.tags, { ManagedBy = "ContainersProductsLab", LabRun = var.name, Product = "Containers Products" })'}

    def test_known_changes(self):
        self.assertIn("Primeira", impact.compare({}, self.base, None))
        self.assertIn("inalterados", impact.compare(self.base, self.base, None))
        self.assertIn("tags.Product", impact.compare(self.base, self.head, "Containers Products"))

    def test_unknown(self):
        self.assertIsNone(impact.compare(self.base, self.head, None))
        for diff in ({"versions.tf": b"changed"}, {"extra.tf": b"new"},
                     {".terraform.lock.hcl": b"other"}, {"main.tf": self.head["main.tf"] + b"\n"}):
            self.assertIsNone(impact.compare(self.base, {**self.head, **diff}, "Containers Products"))

    @patch.object(impact, "validate", return_value=4)
    @patch.object(impact, "check_plan")
    def test_summary(self, check, validate):
        row = {"address": impact.CLUSTER, "change": {"after": {"tags": {"Product": "Containers Products"}}}}
        events = [json.dumps({"type": "test_plan", "@testrun": name, "test_plan": {"resource_changes": [row]}})
                  for name in ("baseline", "spot_opt_in")]
        with patch.object(impact, "root_files", side_effect=[self.base, self.head]):
            result = impact.summary(events, None, "a" * 40)
        self.assertIn("SIMULATED", result)
        self.assertIn("tags.Product", result)
        self.assertEqual(check.call_count, 2)
        self.assertIn("desconhecido", impact.summary(events, None, ""))
        for bad in [[], events[:1], events * 2]:
            self.assertIn("incompleta", impact.summary(bad, None, "a" * 40))


if __name__ == "__main__":
    unittest.main()
