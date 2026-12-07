"""Check a seed comparison exported from the site against the package's own records.

Usage, from the package folder: python3 website/tools/check_export.py <export.json>
Exit 0 only if the provenance matches the built data and every round count matches results/.
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
METHODS = ("feddyn", "prox50", "fedavg")


def main(path):
    exp = json.load(open(path))
    problems = []
    data_path = os.path.join(PKG, "website", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(PKG, "website", "public", "data.json")
    data = json.load(open(data_path))
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs from the built data")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the built data")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    summary = json.load(open(os.path.join(PKG, "results/extension-amendment-1/summary-combined.json")))
    rounds = {(r["method"], r["seed"]): r["result"]["rounds_to_target_avg"] for r in summary}
    seed = exp.get("seed")
    if seed not in (1, 2, 3, 4, 5):
        problems.append(f"seed {seed!r} is not a cohort seed")
    else:
        got = exp.get("rounds_to_target", {})
        for m in METHODS:
            if got.get(m) != rounds[(m, seed)]:
                problems.append(f"{m} rounds {got.get(m)!r} != results {rounds[(m, seed)]}")
        primary = json.load(open(os.path.join(PKG, "results/extension-amendment-1/analysis-primary.json")))
        if exp.get("d_prox50_minus_feddyn") != primary["diffs_prox50_minus_feddyn"][seed - 1]:
            problems.append("d_prox50_minus_feddyn differs from analysis-primary.json")
        if exp.get("d_prox50_minus_feddyn") != rounds[("prox50", seed)] - rounds[("feddyn", seed)]:
            problems.append("d_prox50_minus_feddyn is not prox50 minus feddyn")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
