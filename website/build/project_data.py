"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
METHODS = ("feddyn", "prox50", "fedavg")
SEEDS = (1, 2, 3, 4, 5)
CLAIM_IDS = ("C1", "C3", "C4", "C9", "C11")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def progress_path(method, seed):
    # FedDyn seed 2 timed out in the sealed run; AMENDMENT-1 reran it into its own folder.
    if (method, seed) == ("feddyn", 2):
        return "results/extension-amendment-1/progress-feddyn-seed2.jsonl"
    return f"results/extension/progress-{method}-seed{seed}.jsonl"


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    summary = json.load(open(os.path.join(PKG, "results/extension-amendment-1/summary-combined.json")))
    primary = json.load(open(os.path.join(PKG, "results/extension-amendment-1/analysis-primary.json")))
    rounds = {(r["method"], r["seed"]): r["result"] for r in summary}
    seeds = []
    for seed in SEEDS:
        entry = {"seed": seed, "methods": {}}
        for method in METHODS:
            rel = progress_path(method, seed)
            rows = [json.loads(line) for line in open(os.path.join(PKG, rel)) if line.strip()]
            rows = [r for r in rows if "round" in r]
            assert [r["round"] for r in rows] == list(range(1, len(rows) + 1)), f"{rel} rounds out of order"
            entry["methods"][method] = {
                "rounds_to_target_avg": rounds[(method, seed)]["rounds_to_target_avg"],
                "rounds_to_target_server": rounds[(method, seed)]["rounds_to_target_server"],
                "acc_avg": [r["acc_avg"] for r in rows],
                "source": rel,
            }
        entry["d_prox50_minus_feddyn"] = primary["diffs_prox50_minus_feddyn"][seed - 1]
        seeds.append(entry)
    return {
        "schema": 1,
        "package_version": "1.0.0",
        "target": 0.972,
        "claim_ids": list(CLAIM_IDS),
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "seeds": seeds,
    }


def main():
    data = build()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
