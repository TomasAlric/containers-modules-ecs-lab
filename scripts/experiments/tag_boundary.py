
"""Check the narrow RUN alternative against the stable and current candidate behavior."""
import subprocess
import tempfile
from pathlib import Path

from boundaries import TAG_CASES, ROOT, RUN, require, test_revision


def compare():
    original = subprocess.check_output(["git", "show", RUN + ":main.tf"], cwd=ROOT)
    before = b"length(trimspace(key)) > 0"
    after = b"length(key) > 0"
    require(original.count(before) == 1, "Unexpected RUN source")
    scoped = original.replace(before, after).replace(
        "A chave da tag não pode ser vazia ou conter apenas espaços.".encode(),
        "A chave da tag não pode ser vazia.".encode(),
    )
    rows = {name: ({} if tags is None else {"tags": tags}, "tags" if name == "empty_key" else None)
            for name, tags in TAG_CASES.items()}
    # The historic mixed case contains one whitespace-only key. Also test a mix with a zero-length key.
    rows["mixed_empty"] = ({"tags": {"Example": "ok", "": "x"}}, "tags")
    with tempfile.TemporaryDirectory() as temp:
        test_revision(Path(temp), "narrow_tags", RUN, rows, source=scoped)


if __name__ == "__main__":
    compare()
