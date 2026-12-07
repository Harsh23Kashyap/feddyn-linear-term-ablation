"""Independent validator for the sealed extension run and AMENDMENT-1.

Reads only raw outputs (gzip receipts, progress JSONL, runs.jsonl), results/freeze.json and the
reported analysis files. Recomputes R (first round with active-client average accuracy >= 0.972,
cap + 1 if never reached), D = R(prox50) - R(feddyn), median D, the one-sided sign test and the
verdict from the rules in PROTOCOL.md. Does not import any producer module.
Writes results/extension-validation.json.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import statistics
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = 0.972
CAPS = {"feddyn": 100, "prox50": 100, "fedavg": 150}
SEEDS = [1, 2, 3, 4, 5]
METHODS = ["feddyn", "prox50", "fedavg"]
MARGIN = 8
EXT = "results/extension"
AMD = "results/extension-amendment-1"


def sha(rel):
    with open(os.path.join(PKG, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_json(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def load_jsonl(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(x) for x in f if x.strip()]


def load_dir(d):
    out = {}
    for m in METHODS:
        for s in SEEDS:
            rp = f"{d}/receipt-{m}-seed{s}.json.gz"
            if not os.path.exists(os.path.join(PKG, rp)):
                continue
            with gzip.open(os.path.join(PKG, rp), "rt") as f:
                rec = json.load(f)
            with open(os.path.join(PKG, f"{d}/progress-{m}-seed{s}.jsonl")) as f:
                prog = f.read()
            out[(m, s)] = {"receipt": rec, "progress": prog}
    return out


def first_reach(rows, cap):
    for r in rows:
        if r["acc_avg"] >= TARGET:
            return r["round"], False
    return cap + 1, True


def sign_p(k, n):
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def verdict(diffs, censored):
    n = len(diffs)
    if n < 5 or any(c and abs(d) <= MARGIN for d, c in zip(diffs, censored)):
        return "inconclusive"
    up = sum(d > MARGIN for d in diffs)
    down = sum(d < -MARGIN for d in diffs)
    within = sum(abs(d) <= MARGIN for d in diffs)
    if up == n:
        return "supports"
    if down == n:
        return "contradicts"
    if within == n or abs(statistics.median(diffs)) <= MARGIN:
        return "tie"
    return "inconclusive"


def check_pair(key, item, fedsim_sha, checks):
    m, s = key
    rec, prog = item["receipt"], item["progress"]
    name = f"{m} seed {s}"
    ok_cmd = rec["cmd"][-4:] == [m, str(s), str(CAPS[m]), "stop"]
    checks.append({"name": f"{name}: receipt command matches method, seed, cap", "ok": ok_cmd,
                   "detail": " ".join(rec["cmd"][-4:])})
    in_sha = list(rec.get("input_sha256", {}).values())
    checks.append({"name": f"{name}: fedsim.py hash in receipt equals sealed hash", "ok": in_sha == [fedsim_sha],
                   "detail": str(in_sha)[:80]})
    if rec["returncode"] != 0:
        checks.append({"name": f"{name}: receipt stdout equals progress file (failed call)",
                       "ok": rec["stdout"] == prog, "detail": f"returncode {rec['returncode']}"})
        return None
    checks.append({"name": f"{name}: receipt stdout equals progress file", "ok": rec["stdout"] == prog, "detail": ""})
    lines = [json.loads(x) for x in prog.strip().splitlines()]
    rows, final = lines[:-1], lines[-1]
    seq_ok = [r["round"] for r in rows] == list(range(1, len(rows) + 1))
    lab_ok = all(r["method"] == m and r["seed"] == s for r in rows) and final["method"] == m and final["seed"] == s
    checks.append({"name": f"{name}: rounds 1..N contiguous, labels consistent", "ok": seq_ok and lab_ok,
                   "detail": f"{len(rows)} rounds"})
    r_avg, cens = first_reach(rows, CAPS[m])
    srv = next((r["round"] for r in rows if r["acc_server"] >= TARGET), CAPS[m] + 1)
    checks.append({"name": f"{name}: recomputed R equals reported R", "ok":
                   r_avg == final["rounds_to_target_avg"] and srv == final["rounds_to_target_server"],
                   "detail": f"recomputed avg {r_avg} server {srv}; reported {final['rounds_to_target_avg']} "
                             f"{final['rounds_to_target_server']}"})
    return {"R": r_avg, "R_server": srv, "censored": cens, "n_active": [r["n_active"] for r in rows]}


def validate(ext, amd, reported):
    checks = []
    fedsim_sha = load_json("results/freeze.json")["files"]["src/fedsim.py"]
    checks.append({"name": "src/fedsim.py on disk equals sealed hash", "ok": sha("src/fedsim.py") == fedsim_sha,
                   "detail": fedsim_sha[:16]})
    want = {(m, s) for m in METHODS for s in SEEDS}
    checks.append({"name": "sealed directory has exactly the 15 cohort pairs (seeds 1 to 5, no seed 0)",
                   "ok": set(ext) == want, "detail": f"{len(ext)} pairs"})
    checks.append({"name": "amendment directory holds only feddyn seed 2",
                   "ok": set(amd) == {("feddyn", 2)}, "detail": str(sorted(amd))})
    sealed = {k: check_pair(k, v, fedsim_sha, checks) for k, v in ext.items()}
    fixes = {k: check_pair(k, v, fedsim_sha, checks) for k, v in amd.items()}
    failed = sorted(k for k, v in sealed.items() if v is None)
    checks.append({"name": "only feddyn seed 2 failed in the sealed run", "ok": failed == [("feddyn", 2)],
                   "detail": str(failed)})
    combined = {k: (fixes.get(k) if v is None else v) for k, v in sealed.items()}

    # identity: participation draws depend only on seed, so n_active per round must agree across methods
    for s in SEEDS:
        seqs = [combined[(m, s)]["n_active"] for m in METHODS if combined.get((m, s))]
        n = min(len(q) for q in seqs)
        checks.append({"name": f"seed {s}: per-round active-client counts identical across methods",
                       "ok": all(q[:n] == seqs[0][:n] for q in seqs), "detail": f"first {n} rounds"})

    def endpoint(table, timeout_censored):
        diffs, cens = [], []
        for s in SEEDS:
            p, f = table[("prox50", s)], table[("feddyn", s)]
            rf, cf = (CAPS["feddyn"] + 1, True) if f is None and timeout_censored else (f["R"], f["censored"])
            diffs.append(p["R"] - rf)
            cens.append(p["censored"] or cf)
        return diffs, cens

    out = {}
    for label, table, rep in (("primary", combined, reported["primary"]), ("sealed_only", sealed, reported["sealed_only"])):
        diffs, cens = endpoint(table, True)
        up = sum(d > MARGIN for d in diffs)
        p = sign_p(up, len(diffs))
        v = verdict(diffs, cens)
        out[label] = {"diffs": diffs, "median": statistics.median(diffs), "p": p, "verdict": v}
        checks.append({"name": f"{label}: D per seed matches report", "ok": diffs == rep["diffs_prox50_minus_feddyn"],
                       "detail": f"{diffs} vs {rep['diffs_prox50_minus_feddyn']}"})
        checks.append({"name": f"{label}: censoring flags match report", "ok": cens == rep["censored"], "detail": str(cens)})
        checks.append({"name": f"{label}: median, counts and sign-test p match report", "ok":
                       statistics.median(diffs) == rep["median_diff"] and up == rep["n_slower_beyond_margin"]
                       and sum(abs(d) <= MARGIN for d in diffs) == rep["n_within_margin"]
                       and sum(d < -MARGIN for d in diffs) == rep["n_faster_beyond_margin"]
                       and abs(p - rep["sign_test_p_one_sided"]) < 1e-12,
                       "detail": f"median {statistics.median(diffs)}, up {up}, p {p}"})
        checks.append({"name": f"{label}: verdict matches report", "ok": rep["verdict"].startswith(v),
                       "detail": f"recomputed {v}; reported {rep['verdict']}"})

    rs = {f"{m}-seed{s}": combined[(m, s)]["R"] for m in METHODS for s in SEEDS}
    fa = [combined[("fedavg", s)]["R"] - combined[("feddyn", s)]["R"] for s in SEEDS]
    srv_diff = [s for s in SEEDS if combined[("feddyn", s)]["R_server"] != combined[("feddyn", s)]["R"]]
    rr = reported["run_record"]["primary_result"]
    checks.append({"name": "run record primary_result matches recomputation", "ok":
                   rr["diffs_prox50_minus_feddyn"] == out["primary"]["diffs"] and rr["median_diff"] == out["primary"]["median"],
                   "detail": ""})
    passed = all(c["ok"] for c in checks)
    return passed, checks, {"primary_endpoint": out["primary"]["diffs"], "median_D": out["primary"]["median"],
                            "sign_test_p": out["primary"]["p"], "verdict": out["primary"]["verdict"],
                            "sealed_only": out["sealed_only"], "R": rs, "fedavg_minus_feddyn": fa,
                            "feddyn_server_differs_on_seeds": srv_diff}


def corrupt_progress(data, key, fn):
    d = copy.deepcopy(data)
    lines = d[key]["progress"].strip().splitlines()
    lines = fn(lines)
    text = "\n".join(lines) + "\n"
    d[key]["progress"] = text
    d[key]["receipt"]["stdout"] = text  # attacker keeps receipt and progress consistent
    return d


def main():
    ext, amd = load_dir(EXT), load_dir(AMD)
    reported = {"primary": load_json(f"{AMD}/analysis-primary.json"),
                "sealed_only": load_json(f"{AMD}/analysis-sealed-run-only.json"),
                "run_record": load_json("results/extension-run.json")}
    passed, checks, recomputed = validate(ext, amd, reported)

    def bump(lines):  # score change: lift prox50 seed 3 over the target ten rounds early
        r = json.loads(lines[60]); r["acc_avg"] = 0.99; lines[60] = json.dumps(r); return lines

    def swap(lines):
        lines[3], lines[4] = lines[4], lines[3]; return lines

    def flip(d):
        d = copy.deepcopy(d)
        d[("prox50", 4)], d[("feddyn", 4)] = d[("feddyn", 4)], d[("prox50", 4)]
        return d

    def drop_seed(d):
        d = copy.deepcopy(d); d.pop(("prox50", 5)); d.pop(("feddyn", 5)); d.pop(("fedavg", 5)); return d

    def add_dev_seed(d):
        d = copy.deepcopy(d); d[("feddyn", 0)] = d[("feddyn", 1)]; return d

    def run(e):
        try:
            return not validate(e, amd, reported)[0]
        except Exception:
            return True

    tests = [
        {"name": "reorder: swap rounds 4 and 5 in fedavg seed 1", "rejected": run(corrupt_progress(ext, ("fedavg", 1), swap))},
        {"name": "score change: prox50 seed 3 round 61 accuracy set to 0.99", "rejected": run(corrupt_progress(ext, ("prox50", 3), bump))},
        {"name": "membership change: drop cohort seed 5", "rejected": run(drop_seed(ext))},
        {"name": "membership change: add development seed 0", "rejected": run(add_dev_seed(ext))},
        {"name": "label flip: swap feddyn and prox50 files for seed 4", "rejected": run(flip(ext))},
    ]
    inputs = {}
    for d in (EXT, AMD):
        for f in sorted(os.listdir(os.path.join(PKG, d))):
            inputs[f"{d}/{f}"] = sha(f"{d}/{f}")
    for f in ("results/freeze.json", "results/extension-run.json", "src/fedsim.py"):
        inputs[f] = sha(f)
    rec = {"validator": "validate/validate_extension.py", "inputs": inputs,
           "passed": passed and all(t["rejected"] for t in tests), "checks": checks,
           "corruption_tests": tests, "recomputed": recomputed}
    if "--dry" not in sys.argv:
        with open(os.path.join(PKG, "results", "extension-validation.json"), "x") as f:
            json.dump(rec, f, indent=1)
    print(json.dumps({"passed": rec["passed"], "n_checks": len(checks), "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_rejected": sum(t["rejected"] for t in tests), "recomputed": recomputed["primary_endpoint"]}))


if __name__ == "__main__":
    main()
