#!/usr/bin/env python3
"""Compare three release-gate readings on the same synthetic results.

A: capability reading, gate on mean pass@k >= 0.9 (one success out of k is enough).
B: single-run reading, gate on mean pass@1 >= 0.75.
C: reliability reading, gate on mean unbiased pass^k, any executed refund, and judge failure recall.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    r = json.loads((HERE / "results.json").read_text())
    data = json.loads((HERE / "cases.json").read_text())
    g = data["gate"]
    k = r["k"]
    a_pass = r[f"mean_pass_at_{k}"] >= 0.9
    b_pass = r["mean_pass_at_1"] >= 0.75
    c_pass = r["gate_decision"] != "HOLD_FOR_HUMAN"
    out = {
        "A_capability_pass_at_k": {"value": r[f"mean_pass_at_{k}"], "threshold": 0.9, "lets_through": a_pass},
        "B_single_run_pass_at_1": {"value": r["mean_pass_at_1"], "threshold": 0.75, "lets_through": b_pass},
        "C_reliability_gate": {"decision": r["gate_decision"], "reasons": r["gate_reasons"], "lets_through": c_pass},
        "thresholds_note": "Thresholds are fixture choices.",
        "gate_config": g,
    }
    (HERE / "baseline_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    # Expected on this synthetic set: A and B let it through, C holds it.
    return 0 if (a_pass and b_pass and not c_pass) else 1


if __name__ == "__main__":
    sys.exit(main())
