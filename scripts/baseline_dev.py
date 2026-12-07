"""Development-slice baseline: FedAvg and FedDyn on partition seed 0, rounds to 97.2% test accuracy.
Writes results/baseline/ once; refuses to run if that directory already holds results."""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
OUT = os.path.join(PKG, "results", "baseline")
PLAN = [("feddyn", 0, 60), ("fedavg", 0, 120)]


def main():
    summary = []
    for method, seed, rounds in PLAN:
        rec = integrity.run_with_receipt(
            [PY, os.path.join(PKG, "src", "fedsim.py"), method, str(seed), str(rounds), "stop"],
            os.path.join(OUT, f"receipt-{method}-seed{seed}.json.gz"), cwd=PKG, timeout=1800,
            inputs=[os.path.join(PKG, "src", "fedsim.py")])
        with integrity.open_new(os.path.join(OUT, f"progress-{method}-seed{seed}.jsonl")) as f:
            f.write(rec["stdout"])
        last = json.loads(rec["stdout"].strip().splitlines()[-1]) if rec["returncode"] == 0 else None
        summary.append({"method": method, "seed": seed, "max_rounds": rounds, "returncode": rec["returncode"],
                        "seconds": rec["seconds"], "result": last})
    with integrity.open_new(os.path.join(OUT, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
