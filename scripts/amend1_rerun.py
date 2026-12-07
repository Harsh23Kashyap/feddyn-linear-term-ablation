"""AMENDMENT-1: rerun (method, seed) pairs that hit the sealed runner's 3600 s timeout.

Same command, code and seed as scripts/run_extension.py; only the per-call timeout changes (14400 s).
Usage: amend1_rerun.py rerun feddyn:2 [prox50:3 ...]   writes results/extension-amendment-1/
       amend1_rerun.py combine                         writes results/extension-amendment-1/summary-combined.json
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
CAPS = {"feddyn": 100, "prox50": 100, "fedavg": 150}
OUT = os.path.join(PKG, "results", "extension-amendment-1")
TIMEOUT = 14400


def rerun(pairs):
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal broken: {changed}")
    os.makedirs(OUT, exist_ok=True)
    for pair in pairs:
        method, seed = pair.split(":")
        tag = f"{method}-seed{seed}"
        rec = integrity.run_with_receipt(
            [PY, os.path.join(PKG, "src", "fedsim.py"), method, seed, str(CAPS[method]), "stop"],
            os.path.join(OUT, f"receipt-{tag}.json.gz"), cwd=PKG, timeout=TIMEOUT,
            inputs=[os.path.join(PKG, "src", "fedsim.py")])
        with integrity.open_new(os.path.join(OUT, f"progress-{tag}.jsonl")) as f:
            f.write(rec["stdout"])
        last = json.loads(rec["stdout"].strip().splitlines()[-1]) if rec["returncode"] == 0 else None
        integrity.append_progress(os.path.join(OUT, "runs.jsonl"), {
            "method": method, "seed": int(seed), "cap": CAPS[method], "returncode": rec["returncode"],
            "seconds": rec["seconds"], "result": last, "timeout": TIMEOUT})


def combine():
    """Sealed-run rows, with each timed-out row replaced by its completed amendment rerun."""
    with open(os.path.join(PKG, "results", "extension", "runs.jsonl")) as f:
        main = [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(OUT, "runs.jsonl")) as f:
        fixes = {(r["method"], r["seed"]): r for r in map(json.loads, f) if r["returncode"] == 0}
    rows = [fixes.get((r["method"], r["seed"]), r) if r["returncode"] is None else r for r in main]
    with integrity.open_new(os.path.join(OUT, "summary-combined.json")) as f:
        json.dump(rows, f, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "rerun":
        rerun(sys.argv[2:])
    elif sys.argv[1] == "combine":
        combine()
