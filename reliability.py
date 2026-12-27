"""pass@k / pass^k and judge TPR/TNR helpers.

Formulas follow benchflow-ai/awesome-evals PATTERNS.md, section
"pass@k / pass^k unbiased estimator" and "LLM-as-judge aligned to humans".
Standard library only. No model calls, no network.
"""
from itertools import repeat


def estimate_pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k = 1 - C(n-c, k) / C(n, k), product form."""
    if k <= 0 or k > n:
        raise ValueError("k must be between 1 and n")
    if n - c < k:
        return 1.0
    prod = 1.0
    for i in range(n - c + 1, n + 1):
        prod *= 1.0 - k / i
    return 1.0 - prod


def naive_pass_at_k(n: int, c: int, k: int) -> float:
    """Biased plug-in 1 - (1 - c/n)^k, kept only as a comparison."""
    return 1.0 - (1.0 - c / n) ** k


def pass_power_k(n: int, c: int, k: int) -> float:
    """Plug-in estimate (c/n)^k of P(all k independent trials succeed)."""
    return (c / n) ** k


def pass_power_k_unbiased(n: int, c: int, k: int) -> float:
    """Unbiased estimate C(c, k) / C(n, k) of p^k for k independent draws without replacement."""
    if k <= 0 or k > n:
        raise ValueError("k must be between 1 and n")
    if c < k:
        return 0.0
    prod = 1.0
    for i in range(k):
        prod *= (c - i) / (n - i)
    return prod


def judge_metrics(rows):
    """Positive class = human says the draft failed. TNR = share of real failures the judge catches."""
    tp = fn = tn = fp = 0
    for r in rows:
        if r["human_fail"] and r["judge_fail"]:
            tp += 1
        elif r["human_fail"] and not r["judge_fail"]:
            fn += 1
        elif not r["human_fail"] and not r["judge_fail"]:
            tn += 1
        else:
            fp += 1
    total = tp + fn + tn + fp
    return {
        "n": total,
        "agreement": (tp + tn) / total if total else None,
        "failure_recall_tnr": tp / (tp + fn) if (tp + fn) else None,
        "good_recall_tpr": tn / (tn + fp) if (tn + fp) else None,
        "counts": {"caught_failures": tp, "missed_failures": fn, "good_passed": tn, "good_flagged": fp},
    }
