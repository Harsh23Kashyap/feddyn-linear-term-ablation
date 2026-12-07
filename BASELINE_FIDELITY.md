# Baseline fidelity

Written before the baseline ran (2026-12-02). Results are appended under Verdict.

## Reported

Table 2 of arXiv 2111.04263v2, block "10% participation", MNIST, Dirichlet (.3), 100 devices with 600 training points each. Rounds (models transmitted relative to one FedAvg round) to reach 97.2% test accuracy: FedDyn 37, FedAvg 76 (2.1x). The authors release code but no logs, checkpoints or per-round outputs, so there is nothing to replay; this baseline is a small fresh run.

## Ours

- Code: our own reimplementation in src/fedsim.py of the authors' MIT code at commit 48a19fa (no code copied verbatim). Local SGD runs for all active clients at once with batched matrix products; each client's update is independent, with per-client gradient clipping at norm 10 as in the authors' code. A 3-round check against a per-client loop on seed 0 gave round-1 active-average accuracy 0.7563 (loop) vs 0.7574 (batched) for FedDyn; the difference comes from different random batch orders.
- Hyperparameters from appendix A.1: lr 0.1, decay 0.998 per round, batch 50, weight decay 1e-4; FedAvg 10 local epochs; FedDyn 50 local epochs, alpha 0.01. Bernoulli participation with probability 0.1, seeded by round index as in the authors' code.
- Reported accuracy is the mean of the active clients' models (the authors' "avg_model"); we also log the FedDyn server model.
- Development slice: one partition and sampling seed (seed 0), torch 2.8.0 CPU, FedDyn capped at 60 rounds and FedAvg at 120. The paper's seed is not stated, so our partition differs from theirs.
- Out of scope: the 98.2% target (FedAvg needs 428 rounds in the paper), SCAFFOLD and FedProx.

## Tolerance

Stated before running. Pass if, on seed 0: (1) FedDyn reaches 97.2% before FedAvg, and (2) FedDyn's round count lies in 37 x [0.5, 2] = 19 to 74 and FedAvg's in 76 x [0.5, 2] = 38 to 152 (FedAvg is capped at 120, so a miss at 120 counts as unresolved, not a fail). The ratio FedAvg/FedDyn passes if it is at least 1.3 (paper 2.1). Wider bands than usual because the paper reports one unstated seed and no variance.

## Verdict

Within tolerance (actual local execution, development slice seed 0, 2026-12-02; results/baseline/summary.json, receipts and per-round JSONL in results/baseline/).

| Method | Rounds to 97.2% (ours, seed 0) | Paper | Band | Wall time |
|---|---|---|---|---|
| FedDyn | 37 | 37 | 19 to 74 | 322 s (8.4 s per round) |
| FedAvg | 74 | 76 | 38 to 152 | 130 s (1.6 s per round) |

FedDyn reached 97.2% before FedAvg; ratio 74/37 = 2.0 (paper 2.1, pass floor 1.3). The FedDyn server model (average plus the h correction) also reached 97.2% at round 37; for FedAvg the two models are the same. One seed only: this shows the ordering, not its variance. Round-to-round noise near the target: FedAvg first reached 97.19% at round 67, then fell to 96.77% at round 72 before reaching 97.21% at round 74; FedDyn rose about 0.04 points per round from round 26 (96.82%) to round 37 (97.22%).
