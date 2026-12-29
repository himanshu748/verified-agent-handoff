"""Replay the synthetic Knolo handoff and check and render one isolated run."""
import argparse
from pathlib import Path
import sys
import unittest

from receiver import BIN
from render_review import render
from review_gate import mount_and_replay
from review_gate_test import GateTest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="New directory for this run")
    out = parser.parse_args().out.resolve()
    if not __debug__:
        parser.error("Run without Python optimization so replay assertions are enabled.")
    if not all((BIN / name).is_file() for name in ("knolo", "knolo-mcp")):
        parser.error("Install dependencies with npm ci --ignore-scripts --no-audit --no-fund")
    try:
        out.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error(f"{out} already exists. Choose a new directory.")

    print(f"Replaying locally in {out}", flush=True)
    result = mount_and_replay(out)

    class RunTests(GateTest):
        directory = out

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RunTests)
    if not unittest.TextTestRunner(stream=sys.stdout).run(suite).wasSuccessful():
        raise SystemExit("Replay checks failed. No viewer generated.")

    viewer = out / "review.html"
    render(out / "report.json", viewer, source="Local replay snapshot")
    print("\nScenario           Receipt     Decision   Failed checks")
    for case in result["scenarios"]:
        failed = ", ".join(c["label"] for c in case["checks"] if not c["passed"])
        print(f"{case['id']:18} {case['receipt']:11} {case['verdict']:10} {failed or '-'}")
    print("\nAll three receipts verified. HOLD is expected for four cases.")
    print("Fresh intended query:", result["proofs"]["fresh"]["bundle"]["receipt"]["receiptId"])
    print("Open", viewer.as_uri())


if __name__ == "__main__":
    main()
