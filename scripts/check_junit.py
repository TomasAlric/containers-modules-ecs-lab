"""Validate the exact Terraform test inventory, including an otherwise successful empty run."""
from collections import Counter
from pathlib import Path
import sys
from xml.etree import ElementTree as ET


SUITES = {
    "interaction": ("tests/interaction.tftest.hcl", "increase_weight reduce_ceiling together"),
    "local": ("tests/contracts.tftest.hcl", "valid_midnight invalid_start_hour invalid_end_hour invalid_minute invalid_day weight_requires_spot weight_upper_bound weight_max_valid baseline isolated upgrade"),
    "wrapper": ("tests/cluster.tftest.hcl", "baseline spot_opt_in invalid_name apply_and_read_mock"),
    "override": ("fixtures/override/outputs.tftest.hcl", "one_provider providers_in_order"),
    "dynamic": ("tests/contract.tftest.hcl", "candidate_source"),
}


def validate(kind, path):
    filename, expected = SUITES[kind]
    root = ET.parse(path).getroot()
    suites = root.findall("testsuite")
    if root.tag != "testsuites" or len(suites) != 1 or suites[0].get("name") != filename:
        raise ValueError("Suíte Terraform ausente, duplicada ou inesperada.")
    suite = suites[0]
    cases = suite.findall("testcase")
    required = Counter((filename, name) for name in expected.split())
    actual = Counter((case.get("classname"), case.get("name")) for case in cases)
    if actual != required or len(list(root.iter("testcase"))) != len(cases):
        raise ValueError(f"Inventário divergente. Esperados {sum(required.values())}, encontrados {len(cases)}.")
    if any(root.find(".//" + tag) is not None for tag in ("failure", "error", "skipped")):
        raise ValueError("O JUnit contém falha, erro ou skip.")
    for node in (suite, root):
        if node is suite or "tests" in node.attrib:
            if node.get("tests") != str(len(cases)):
                raise ValueError("Quantidade declarada de testes divergente.")
        if any(node.get(key, "0") != "0" for key in ("failures", "errors", "skipped")):
            raise ValueError("O JUnit declara falha, erro ou skip.")
    return len(cases)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in SUITES:
        sys.exit("Uso: python3 check_junit.py local|wrapper|dynamic|interaction|override arquivo.xml")
    try:
        count = validate(sys.argv[1], Path(sys.argv[2]))
    except (ET.ParseError, OSError, ValueError) as error:
        sys.exit(f"FAIL: {error}")
    print(f"{sys.argv[1]} · {count} testes obrigatórios aprovados")
