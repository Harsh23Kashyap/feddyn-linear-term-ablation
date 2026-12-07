"""Primary analysis for PROTOCOL.md: paired rounds-to-97.2% differences, prox50 minus FedDyn, per cohort seed."""
import json
import math
import os
import sys

MARGIN = 8
CAPS = {"feddyn": 100, "prox50": 100, "fedavg": 150}


def rounds(row):
    """Rounds to target on the active-client average; a run that never reaches it counts as cap + 1 (censored)."""
    r = (row.get("result") or {}).get("rounds_to_target_avg")
    return (r, False) if r is not None else (CAPS[row["method"]] + 1, True)


def sign_test_one_sided(k_pos, n):
    return sum(math.comb(n, i) for i in range(k_pos, n + 1)) / 2 ** n


def analyze(runs):
    by = {(r["method"], r["seed"]): r for r in runs}
    seeds = sorted({r["seed"] for r in runs})
    diffs, censored = [], []
    for s in seeds:
        if ("feddyn", s) not in by or ("prox50", s) not in by:
            continue
        (d, cd), (p, cp) = rounds(by[("feddyn", s)]), rounds(by[("prox50", s)])
        diffs.append(p - d)
        censored.append(cd or cp)
    n = len(diffs)
    pos = sum(1 for d in diffs if d > MARGIN)
    within = sum(1 for d in diffs if abs(d) <= MARGIN)
    neg = sum(1 for d in diffs if d < -MARGIN)
    med = sorted(diffs)[n // 2] if n % 2 else (sum(sorted(diffs)[n // 2 - 1:n // 2 + 1]) / 2 if n else None)
    if n < 5 or any(c for c, d in zip(censored, diffs) if abs(d) <= MARGIN):
        verdict = "inconclusive"
    elif pos == n:
        verdict = "supports hypothesis (ablation slower on every seed)"
    elif within == n or (med is not None and abs(med) <= MARGIN and pos < n and neg < n):
        verdict = "tie (median paired difference within margin)"
    elif neg == n:
        verdict = "contradicts hypothesis (ablation faster on every seed)"
    else:
        verdict = "inconclusive"
    return {"n_seeds": n, "diffs_prox50_minus_feddyn": diffs, "censored": censored, "median_diff": med,
            "n_slower_beyond_margin": pos, "n_within_margin": within, "n_faster_beyond_margin": neg,
            "sign_test_p_one_sided": sign_test_one_sided(pos, n) if n else None, "margin": MARGIN,
            "verdict": verdict}


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results", "extension", "summary.json")
    with open(path) as f:
        print(json.dumps(analyze(json.load(f)), indent=1))
