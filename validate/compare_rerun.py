"""Compare results/rerun-clean/ with the original receipts under PROTOCOL.md's rerun rule
(same machine and torch build: round counts must match exactly). Per-round accuracies and active-client
counts are also compared exactly; wall-clock seconds are excluded. Writes results/rerun.json.
"""
import gzip
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PKG, "results", "rerun-clean")
ALL = [(m, s) for s in (1, 2, 3, 4, 5) for m in ("feddyn", "prox50", "fedavg")]
FIELDS = ("round", "n_active", "acc_avg", "acc_server")


def original(m, s):
    d = "extension-amendment-1" if (m, s) == ("feddyn", 2) else "extension"
    with gzip.open(os.path.join(PKG, "results", d, f"receipt-{m}-seed{s}.json.gz"), "rt") as f:
        return [json.loads(x) for x in json.load(f)["stdout"].strip().splitlines()]


def main():
    with open(os.path.join(OUT, "runs.jsonl")) as f:
        runs = [json.loads(x) for x in f if x.strip()]
    diffs, compared, done = [], [], []
    for r in runs:
        m, s = r["method"], r["seed"]
        with open(os.path.join(OUT, f"progress-{m}-seed{s}.jsonl")) as f:
            new = [json.loads(x) for x in f if x.strip()]
        old = original(m, s)
        done.append(f"{m}:{s}")
        if r["returncode"] != 0:
            diffs.append({"pair": f"{m}:{s}", "field": "returncode", "rerun": r["returncode"]})
            continue
        for key in ("rounds_to_target_avg", "rounds_to_target_server"):
            compared.append(f"{m}:{s}.{key}")
            if new[-1][key] != old[-1][key]:
                diffs.append({"pair": f"{m}:{s}", "field": key, "original": old[-1][key], "rerun": new[-1][key]})
        compared.append(f"{m}:{s}.per_round[{','.join(FIELDS)}]")
        if len(new) != len(old):
            diffs.append({"pair": f"{m}:{s}", "field": "n_rounds", "original": len(old) - 1, "rerun": len(new) - 1})
        for a, b in zip(old[:-1], new[:-1]):
            bad = [k for k in FIELDS if a[k] != b[k]]
            if bad:
                diffs.append({"pair": f"{m}:{s}", "round": a["round"], "fields": bad})
    pkg = "."
    rest = [f"{m}:{s}" for m, s in ALL if f"{m}:{s}" not in done]
    rec = {"label": "clean rerun (partial: " + str(len(done)) + " of 15 method-seed pairs)",
           "environment": "same locked venv (environment/.venv from uv.lock, no rebuild); python -B, "
                          "PYTHONDONTWRITEBYTECODE=1, fresh empty PYTHONPYCACHEPREFIX, TORCH_HOME and XDG_CACHE_HOME",
           "commands": [f"cd ../../toolkit && python3 -m prt heavy -- "
                        f"{pkg}/environment/.venv/bin/python -B {pkg}/scripts/rerun_clean.py {' '.join(done)}"],
           "output_dir": "results/rerun-clean/",
           "pairs_rerun": done, "pairs_not_rerun": rest,
           "not_rerun_command": f"cd ../../toolkit && python3 -m prt heavy -- "
                                f"{pkg}/environment/.venv/bin/python -B {pkg}/scripts/rerun_clean.py {' '.join(rest)}",
           "compared": compared, "excluded_fields": ["seconds (wall time)"],
           "tolerances": {"rounds_to_target": "exact (same machine and torch build, PROTOCOL.md Rerun tolerance)",
                          "per-round acc_avg, acc_server, n_active": "exact"},
           "matched": not diffs and bool(done), "differences": diffs,
           "scope_note": "matched covers only pairs_rerun; the other pairs were not rerun within the stage time box"}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "pairs": done, "differences": diffs[:5]}))


if __name__ == "__main__":
    main()
