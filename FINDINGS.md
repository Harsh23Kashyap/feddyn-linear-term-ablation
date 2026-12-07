# Findings: does FedDyn's linear drift term drive its MNIST speedup?

Paper: Federated Learning Based on Dynamic Regularization (FedDyn), arXiv 2111.04263v2, Table 2. Setting: MNIST, 100 clients, 10% participation, Dirichlet 0.3 label skew, rounds until test accuracy first reaches 97.2%. Code: our own reimplementation (src/fedsim.py) of the authors' MIT code at commit 48a19fa, not the authors' code itself.

## Primary result

On 5 of 5 cohort seeds, FedDyn with its linear drift term removed (prox50: same alpha 0.01, same 50 local epochs) needed more than 8 extra rounds to reach 97.2%. Paired differences D = R(prox50) - R(feddyn) for seeds 1 to 5 were 48, 60, 45, 54 and 55 rounds. The median D was 54, and the one-sided sign test gave p = 0.031, the smallest p five seeds can give. The protocol's verdict is "supports hypothesis". Label: actual local execution, locally frozen protocol (results/freeze.json), separately implemented local validation.

| Seed | FedDyn | prox50 (control) | D | FedAvg |
|---|---|---|---|---|
| 1 | 33 | 81 | 48 | 78 |
| 2 | 29 | 89 | 60 | 73 |
| 3 | 40 | 85 | 45 | 80 |
| 4 | 30 | 84 | 54 | 71 |
| 5 | 31 | 86 | 55 | 76 |

Rounds are counted on the active-client average model, which is the model the authors' code reports. No run in this table was censored.

## The control beside it

prox50 differs from FedDyn only in the linear term and the matching server correction. It uses the same data, seeds, participation draws, alpha and local epochs. It reached 97.2% in 81 to 89 rounds. FedAvg (10 local epochs, no regularizer) took 71 to 80 rounds. On these seeds the proximal term alone, at FedDyn's settings, did not beat FedAvg: prox50 was slower than FedAvg on 5 of 5 seeds, by 3 to 16 rounds.

The paper's ordering, checked on 5 new seeds: FedAvg minus FedDyn was 45, 44, 40, 41 and 45 rounds. The paper reports 76 vs 37 on one unstated seed. Our development seed 0 gave FedDyn 37 and FedAvg 74, within the tolerance stated before that run (BASELINE_FIDELITY.md).

Model choice: on 2 of 5 seeds the FedDyn server model (average plus the h correction) reached 97.2% at a different round from the active-client average: seed 1 at 34 vs 33, seed 5 at 34 vs 31. On the other 3 seeds the two counts matched.

## What failed

The sealed runner gave each run a 3,600 s timeout. FedDyn seed 2 hit it while four heavy jobs shared the machine, with no output captured. AMENDMENT-1.md, written before any rerun, reran that one pair with the same command and seed and a 14,400 s timeout. It finished in 2,207 s and reached 97.2% at round 29. The timed-out attempt and its receipt are kept. The sealed analyzer run on the sealed-run rows alone counts the timeout as censored at 101 rounds, giving D = -12 on seed 2, median 48, 4 of 5 beyond the margin, p = 0.1875 and the verdict "inconclusive". Both outputs are in results/extension-amendment-1/. The "supports" verdict depends on accepting the amendment.

## Checks

- Independent validator (validate/validate_extension.py, no imports from the producing code): 96 of 96 checks passed, and 5 of 5 planted corruptions were rejected (round reorder, score change, dropped seed, added development seed, method label flip). It recomputed the same D values, median, p and both verdicts.
- Clean rerun: 2 of 15 method-seed pairs (FedAvg seed 1 and FedDyn seed 1) were rerun with caches off. Both matched exactly on round counts and on every per-round accuracy (results/rerun.json).

## Limits

- One dataset (MNIST), one alpha (0.01), one local-epoch count (50), 10% participation, one accuracy target (97.2%). CIFAR, EMNIST-L, full participation and the 98.2% target were not run.
- Five seeds is the smallest cohort that can reach p below 0.05 with a sign test. The test says the direction is consistent. It does not estimate the effect's size with any interval.
- Reimplementation, not the authors' code. It matches torch.optim.SGD to 1e-5 in tests (6 of 6 pass) and matched the paper's FedDyn count of 37 on seed 0. Our partitions differ from the paper's because its seed is not stated.
- prox50 keeps FedDyn's 50 epochs and alpha, which were tuned for FedDyn. A proximal method tuned on its own (FedProx at its own settings) could do better. This ablation isolates the linear term at fixed settings. It does not compare tuned methods.
- Wall time per round varied from about 3 s to over 100 s because other jobs shared the machine. Wall-time numbers are not comparable across runs.

## Unrun

- Clean rerun of the other 13 of 15 pairs: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python -B ./scripts/rerun_clean.py prox50:1 feddyn:2 prox50:2 fedavg:2 feddyn:3 prox50:3 fedavg:3 feddyn:4 prox50:4 fedavg:4 feddyn:5 prox50:5 fedavg:5`, then `python3 -B validate/compare_rerun.py` into a new record.
- The 98.2% target, SCAFFOLD, FedProx at tuned settings, EMNIST-L and CIFAR rows: out of budget.
- Novelty search of later work on this ablation: not searched.
