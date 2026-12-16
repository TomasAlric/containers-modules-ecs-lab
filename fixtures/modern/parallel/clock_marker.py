"""Measure only local teardown overlap. Called by the fixture's destroy provisioner."""
import os
import time
from pathlib import Path

lane = os.environ["LANE"]
if lane not in ("a", "b"):
    raise ValueError("Unexpected marker")
start = time.monotonic_ns()
time.sleep(0.5)
Path(lane + ".interval").write_text(f"{start} {time.monotonic_ns()}\n")
