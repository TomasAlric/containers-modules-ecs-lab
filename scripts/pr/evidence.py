
"""Read the authenticated workflow's small, sanitized evidence file without extracting paths."""
import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile

from review import REPO, ensure

FILE = "ecs-evidence.json"
LIMIT = 65536


def decode(data, digest):
    ensure(len(data) <= LIMIT and "sha256:" + hashlib.sha256(data).hexdigest() == digest,
           "Evidence digest mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        rows = z.infolist()
        ensure(len(rows) == 1 and rows[0].filename == FILE and rows[0].file_size <= LIMIT,
               "Unexpected evidence archive")
        with z.open(rows[0]) as f:
            raw = f.read(LIMIT + 1)
        ensure(len(raw) <= LIMIT, "Evidence too large")
    return json.loads(raw)


if __name__ == "__main__":
    try:
        number, digest = sys.argv[1:]
        ensure(re.fullmatch(r"[1-9][0-9]{0,17}", number), "Artifact id")
        ensure(re.fullmatch(r"sha256:[a-f0-9]{64}", digest), "Artifact digest")
        run = subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts/{number}/zip"],
                             capture_output=True, check=True, timeout=15)
        print(json.dumps(decode(run.stdout, digest), allow_nan=False))
    except Exception:
        sys.exit("Evidência estruturada ausente ou incompatível")
