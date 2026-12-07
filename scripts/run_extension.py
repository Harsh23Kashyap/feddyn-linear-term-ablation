"""Sealed evaluation run: FedDyn, the no-linear-term ablation (prox50) and FedAvg on cohort seeds 1 to 5.
Checks the seal first and refuses to start if results/extension/ already exists."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
SEEDS = (1, 2, 3, 4, 5)
CAPS = {"feddyn": 100, "prox50": 100, "fedavg": 150}
ORDER = ("feddyn", "prox50", "fedavg")


def preflight(pkg=PKG, out_dir=None):
    out_dir = out_dir or os.path.join(pkg, "results", "extension")
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise SystemExit("no seal: results/freeze.json missing")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit(f"seal broken: {changed}")
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite {out_dir}")
    return out_dir


def main():
    out = preflight()
    os.makedirs(out)
    runs = []
    for seed in SEEDS:
        for method in ORDER:
            tag = f"{method}-seed{seed}"
            rec = integrity.run_with_receipt(
                [PY, os.path.join(PKG, "src", "fedsim.py"), method, str(seed), str(CAPS[method]), "stop"],
                os.path.join(out, f"receipt-{tag}.json.gz"), cwd=PKG, timeout=3600,
                inputs=[os.path.join(PKG, "src", "fedsim.py")])
            with integrity.open_new(os.path.join(out, f"progress-{tag}.jsonl")) as f:
                f.write(rec["stdout"])
            last = json.loads(rec["stdout"].strip().splitlines()[-1]) if rec["returncode"] == 0 else None
            row = {"method": method, "seed": seed, "cap": CAPS[method], "returncode": rec["returncode"],
                   "seconds": rec["seconds"], "result": last}
            integrity.append_progress(os.path.join(out, "runs.jsonl"), row)
            runs.append(row)
    with integrity.open_new(os.path.join(out, "summary.json")) as f:
        json.dump(runs, f, indent=1)


if __name__ == "__main__":
    main()
