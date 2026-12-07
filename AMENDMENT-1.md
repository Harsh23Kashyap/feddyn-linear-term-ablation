# Amendment 1: per-call timeout under a shared machine

Written 2026-12-02, after the sealed run's first timeout and before any rerun. Sealed files (PROTOCOL.md, scripts/run_extension.py, scripts/analyze.py, src/fedsim.py, the environment lock) are unchanged.

## What failed

scripts/run_extension.py gives each (method, seed) call a 3600 s timeout. That limit came from uncontended timings on seed 0 (8.4 s per FedDyn round, so 100 rounds is about 840 s). During the sealed run four heavy jobs shared the machine and a FedDyn round took about 31 s (feddyn seed 1: 1,064 s for 34 rounds). feddyn seed 2 hit the timeout at 3,600 s with no captured stdout, so its round count is unknown. Its row in results/extension/runs.jsonl has returncode null and result null, and its receipt (results/extension/receipt-feddyn-seed2.json.gz, timed_out true) is kept as the failed attempt.

A timeout is not the censoring the protocol defines (a run that finishes its round cap without reaching 97.2%). Counting it as cap + 1 would put 101 rounds into the endpoint without any evidence that FedDyn needed that many.

## Correction

scripts/amend1_rerun.py reruns each timed-out pair with the same command, code, seed and round cap, writing to the new run directory results/extension-amendment-1/. Only the per-call timeout changes, from 3,600 s to 14,400 s. Seeds fix the partition, participation draws, initialization and batch order, so the rerun is the run that would have finished. Every other pair keeps its sealed-run result.

`amend1_rerun.py combine` writes results/extension-amendment-1/summary-combined.json: the sealed-run rows with each timed-out row replaced by its completed rerun. The sealed scripts/analyze.py is run unchanged on that file. Any further timeout in the sealed run is handled the same way and listed below.

## Pairs rerun

- feddyn seed 2 (timed out at 3,600 s in the sealed run).

## Outcome (appended after the reruns)

- feddyn seed 2 rerun: exit 0, 2,207 s, 97.2% at round 29 on the active-client average (server model also 29). No other pair in the sealed run timed out; the other 14 calls exited 0.
- Primary analysis (sealed scripts/analyze.py on results/extension-amendment-1/summary-combined.json): D = 48, 60, 45, 54, 55 for seeds 1 to 5; median 54; 5 of 5 above the 8-round margin; one-sided sign test p = 0.031; verdict "supports hypothesis".
- The same analyzer on the sealed-run rows alone (results/extension/summary.json) counts the timeout as R = 101 for FedDyn, giving D = -12 on seed 2 and verdict "inconclusive". Both outputs are kept in results/extension-amendment-1/.
