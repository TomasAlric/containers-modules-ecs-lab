
"""Read Terraform declarations as bounded Git data. Never load candidate code."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))
from assessment import contract, compare


SHA = re.compile(r"[0-9a-f]{40}")
FILE = re.compile(r"[a-zA-Z0-9_.-]{1,90}\.tf(?:\.json)?")
SAFE = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]{0,63}")
# Changed declaration fields for informational output. Unknown fields require review.
FIELDS = {"added", "removed", "optional", "required", "default", "type", "validation",
          "nullable", "sensitive", "ephemeral", "description", "deprecated", "value", "precondition", "depends_on"}
FILE_LIMIT = 128_000
COUNT_LIMIT = 24


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], timeout=8)


def read(rev, root):
    if not SHA.fullmatch(rev):
        raise ValueError("Expected an immutable revision")
    entries = git("ls-tree", "-z", rev).split(b"\0")
    names = []
    for row in entries:
        if not row:
            continue
        details, name = row.split(b"\t")
        if not name.endswith((b".tf", b".tf.json")):
            continue
        path = name.decode("ascii")
        mode, kind, oid = details.decode("ascii").split()
        if not FILE.fullmatch(path) or mode != "100644" or kind != "blob" or not SHA.fullmatch(oid):
            raise ValueError("Unsupported declaration source")
        names.append((path, oid))
    if len(names) > COUNT_LIMIT:
        raise ValueError("Too many files")
    for path, oid in names:
        size = int(git("cat-file", "-s", oid))
        if size > FILE_LIMIT:
            raise ValueError("HCL size limit")
        (root / path).write_bytes(git("cat-file", "blob", oid))
    return contract(root)


def summarize(stable, head):
    with tempfile.TemporaryDirectory() as work:
        left, right = Path(work, "stable"), Path(work, "head")
        left.mkdir()
        right.mkdir()
        before, after = read(stable, left), read(head, right)
    result = []
    for key, fields in compare(before, after).items():
        kind, name = key.split(".", 1)
        if not SAFE.fullmatch(name) or not set(fields) <= FIELDS:
            raise ValueError("Unsupported declaration")
        row = dict(kind=kind, name=name, fields=fields)
        # Numeric/bool defaults help review, without publishing string values or expressions.
        value = after.get(key, {}).get("default")
        if "added" in fields and "optional" in fields and type(value) in (int, bool):
            row["default"] = value
        result.append(row)
    if len(result) > COUNT_LIMIT:
        raise ValueError("Too many changes for preview")
    return result


if __name__ == "__main__":
    try:
        print(json.dumps({"status": "observed", "changes": summarize(*sys.argv[1:])}, allow_nan=False))
    except Exception:
        # HCL origins and diagnostics may contain data untrusted in Markdown or logs.
        print(json.dumps({"status": "review", "changes": []}))
