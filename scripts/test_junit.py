"""Negative JUnit fixtures, independent of Terraform's exit status."""
import io
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree as ET

from check_junit import validate


def example():
    root = ET.Element("testsuites")
    name = "tests/contract.tftest.hcl"
    suite = ET.SubElement(root, "testsuite", name=name, tests="1", failures="0", skipped="0", errors="0")
    ET.SubElement(suite, "testcase", classname=name, name="candidate_source")
    return root


class TestJUnit(unittest.TestCase):
    def verify(self, root):
        return validate("dynamic", io.BytesIO(ET.tostring(root)))

    def test_expected_case(self):
        self.assertEqual(self.verify(example()), 1)

    def test_absent_and_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                validate("dynamic", Path(tmp) / "missing.xml")
        with self.assertRaises(ET.ParseError):
            validate("dynamic", io.BytesIO(b""))
        with self.assertRaises(ValueError):
            self.verify(ET.Element("testsuites"))

    def test_wrong_inventory(self):
        for change in ("missing", "duplicate", "wrong_name", "wrong_class"):
            with self.subTest(change=change), self.assertRaises(ValueError):
                root = example()
                suite = root[0]
                if change == "missing":
                    suite.remove(suite[0])
                elif change == "duplicate":
                    suite.append(example()[0][0])
                else:
                    suite[0].set("classname" if change == "wrong_class" else "name", "unexpected")
                suite.set("tests", str(len(suite)))
                self.verify(root)

    def test_rejected_results(self):
        for tag in ("failure", "skipped", "error"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                root = example()
                ET.SubElement(root[0][0], tag)
                self.verify(root)

    def test_inconsistent_totals(self):
        for level in ("suite", "root"):
            for key in ("tests", "errors", "failures", "skipped"):
                with self.subTest(level=level, key=key), self.assertRaises(ValueError):
                    root = example()
                    node = root if level == "root" else root[0]
                    node.set(key, "0" if key == "tests" else "1")
                    self.verify(root)


if __name__ == "__main__":
    unittest.main()
