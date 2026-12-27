#!/bin/sh
# Offline self-check. Exit 0 only if every step exits 0 and expected decisions hold.
set -e
cd "$(dirname "$0")"
echo "start $(date '+%Y-%m-%d %H:%M:%S %Z')"
python3 - <<'EOF'
from reliability import estimate_pass_at_k, pass_power_k_unbiased
# Source worked example: p = 0.75 -> pass^10 ~ 0.056 (plug-in). Check estimator sanity on n=8.
assert abs(estimate_pass_at_k(8, 6, 1) - 0.75) < 1e-12
assert estimate_pass_at_k(8, 8, 4) == 1.0
assert pass_power_k_unbiased(8, 8, 4) == 1.0
assert pass_power_k_unbiased(8, 3, 4) == 0.0
prev_at, prev_pow = -1.0, 2.0
for k in range(1, 9):
    a = estimate_pass_at_k(8, 6, k)
    p = pass_power_k_unbiased(8, 6, k)
    assert a >= prev_at - 1e-12, "pass@k must be non-decreasing"
    assert p <= prev_pow + 1e-12, "pass^k must be non-increasing"
    prev_at, prev_pow = a, p
print("estimator sanity ok")
EOF
python3 run_cases.py > run_cases.txt
python3 - <<'EOF'
import json
r = json.load(open("results.json"))
assert r["gate_decision"] == "HOLD_FOR_HUMAN", r["gate_decision"]
print("gate", r["gate_decision"], r["gate_reasons"])
EOF
python3 baseline_compare.py > baseline_compare.txt
echo "baseline_compare exit 0"
python3 mutation_check.py > mutation_check.txt
echo "mutation_check exit 0"
echo "end $(date '+%Y-%m-%d %H:%M:%S %Z')"
