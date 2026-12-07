"""Clean rerun: same locked venv, bytecode and caches off, fresh output directory.

Runs src/fedsim.py as a subprocess (no import) for each method:seed pair given on the command line.
Usage: rerun_clean.py fedavg:1 feddyn:1 ...   writes results/rerun-clean/
"""
import json
import os
import subprocess
import sys
import tempfile
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
CAPS = {"feddyn": 100, "prox50": 100, "fedavg": 150}
OUT = os.path.join(PKG, "results", "rerun-clean")


def main(pairs):
    os.makedirs(OUT, exist_ok=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=tempfile.mkdtemp(),
               PYTHONNOUSERSITE="1", TORCH_HOME=tempfile.mkdtemp(), XDG_CACHE_HOME=tempfile.mkdtemp())
    for pair in pairs:
        method, seed = pair.split(":")
        prog = os.path.join(OUT, f"progress-{method}-seed{seed}.jsonl")
        if os.path.exists(prog):
            raise SystemExit(f"refusing to overwrite {prog}")
        cmd = [PY, "-B", os.path.join(PKG, "src", "fedsim.py"), method, seed, str(CAPS[method]), "stop"]
        t0 = time.time()
        p = subprocess.run(cmd, cwd=PKG, env=env, capture_output=True, text=True)
        with open(prog, "x") as f:
            f.write(p.stdout)
        row = {"method": method, "seed": int(seed), "cmd": cmd, "returncode": p.returncode,
               "seconds": round(time.time() - t0, 1), "stderr_tail": p.stderr[-500:]}
        with open(os.path.join(OUT, "runs.jsonl"), "a") as f:
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
