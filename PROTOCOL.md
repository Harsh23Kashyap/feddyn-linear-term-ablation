# Protocol: does FedDyn's linear drift term drive its MNIST speedup?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). The development-slice baseline (seed 0, FedDyn and FedAvg only) ran before the seal; see BASELINE_FIDELITY.md and results/exposure-ledger.md. No ablation run and no cohort-seed run exists at registration.

## Question

On MNIST with 100 clients, 10% participation and Dirichlet 0.3 label skew, how many more rounds does FedDyn need to reach 97.2% test accuracy when its linear drift term (and the matching server correction) is removed, keeping alpha 0.01 and 50 local epochs?

## Hypothesis

Removing the linear term increases rounds to 97.2% by more than 8 rounds on every cohort seed. Mechanism: with 50 local epochs under label skew, each client moves close to the minimizer of its own loss plus the proximal term, which is biased toward its own labels; the linear term, built from the client's accumulated drift, cancels that bias so local optima agree with a stationary point of the global loss.

## Data

MNIST, standard release (sha256 values in FEASIBILITY.md), pixels scaled to [0, 1] and normalized with mean 0.1307 and std 0.3081 as in the authors' code. The 60,000 training images are split over 100 clients, 600 each, by the authors' Dirichlet 0.3 sampling scheme with the seed as the partition seed. Test accuracy is on all 10,000 test images.

## Evaluation cohort

Seeds 1, 2, 3, 4, 5 (each seed sets the partition, the per-round Bernoulli participation draws, torch initialization and batch order). Fixed now, never changed after seeing results. Seed 0 is the development slice, used before the seal for the baseline only, and is excluded from the analysis. Five seeds is the smallest cohort at which a one-sided sign test can reach p below 0.05 (all 5 in one direction gives p = 1/32 = 0.031); four seeds cannot (minimum p = 1/16 = 0.0625).

## Methods

src/fedsim.py, sealed. All three methods use lr 0.1 with decay 0.998 per round, batch 50, weight decay 1e-4, gradient clipping at norm 10 per client, Bernoulli participation with probability 0.1 per client per round.
- feddyn: 50 local epochs, alpha 0.01, local loss CE + alpha <w, h_k - x_server> + (alpha/2) ||w||^2 (through weight decay), client state h_k accumulates (w_k - x_server), server model = mean of active clients + mean over all clients of h_k.
- prox50 (the ablation): identical to feddyn with h_k fixed at 0 and the server model equal to the mean of active clients. The local loss reduces to CE + (alpha/2) ||w - x_server||^2 plus a constant.
- fedavg: 10 local epochs, no regularizer, server model = mean of active clients.
Run with `cd toolkit && python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py`. Caps: feddyn 100 rounds, prox50 100 rounds, fedavg 150 rounds; each run stops once both the active-client average and the server model reach 97.2%.

## Control

prox50 is the control for the linear term: same local epochs, same alpha, same data, seeds and participation draws as feddyn, differing only in the linear term and the server correction. fedavg is the paper's reference method and is kept as a secondary comparison.

## Primary endpoint

Per seed, the paired difference D = R(prox50) - R(feddyn), where R is the first round at which the active-client average model (the model the authors' code reports) reaches at least 97.2% test accuracy. A run that does not reach 97.2% within its cap gets R = cap + 1 (censored; a lower bound). Numerical target for "supports": D > 8 on all 5 seeds.

## Analysis plan

- Independent unit: the seed (partition plus sampling). Rounds within a run are not independent and are not counted as samples. No clustering beyond seed.
- Equivalence margin for a tie: |D| at most 8 rounds. Chosen before the seal from the development slice: in rounds 63 to 74, FedAvg accuracy moved by up to 0.33 points between neighbouring rounds and first came within 0.01 points of 97.2% seven rounds before reaching it (round 67 vs 74), so differences of 7 rounds or fewer can come from threshold noise. The margin was 5 rounds in the first draft and was widened to 8 after this check, before any ablation run.
- Minimum detectable effect: D > 8 on all 5 seeds (discordant-pair floor: all 5 pairs must fall beyond the margin in the same direction for a directional verdict).
- Verdicts (scripts/analyze.py): "supports" if D > 8 on 5 of 5 seeds (one-sided sign test p = 0.031); "contradicts" if D < -8 on 5 of 5; "tie" if |D| at most 8 on 5 of 5, or if |median D| is at most 8 and the seeds do not all fall beyond the margin in one direction; otherwise "inconclusive". Fewer than 5 completed seed pairs, or a censored pair within the margin, is "inconclusive".
- Report every D, the median D, and the sign-test p.
- Discriminating-power check (development slice, before the seal): the design reproduced the paper's ordering on seed 0 (FedDyn 37 rounds, FedAvg 74; gap 37 rounds, more than 4 times the 8-round margin). The endpoint is resolved at integer rounds, and a cap of 100 rounds is 2.7 times FedDyn's 37, so an ablation effect as large as the paper's FedDyn vs FedAvg gap is observable before censoring.

## Secondary measures

- R(fedavg) - R(feddyn) per cohort seed (fresh check of the paper's 2.1x ordering on 5 more seeds).
- R for the FedDyn server model vs the active-client average (does the reported model choice change the round count).
- Per-round test accuracy curves and wall time per round.

## Costs

Measured on seed 0: feddyn and prox50 about 8.4 s per round, fedavg about 1.6 s per round, partition about 10 s. Worst case with every run at its cap: per seed 100 x 8.4 + 100 x 8.4 + 150 x 1.6 = 1,920 s; 5 seeds about 2.7 hours. Expected if prox50 needs 60 rounds: per seed about 37 x 8.4 + 60 x 8.4 + 75 x 1.6 = 935 s; 5 seeds about 78 minutes. CPU only, no GPU, no paid services.

## Rerun tolerance

A clean rerun of any one (method, seed) pair uses the same code and seed; batch order comes from a seeded torch generator, so the round count should match exactly on the same machine and torch build. Tolerance across machines or builds: R within 3 rounds and the verdict unchanged.

## Failure handling

- A run that crashes keeps its receipt and log; the fix goes in AMENDMENT-1.md and a new run directory, and the failed attempt stays.
- If feddyn itself does not reach 97.2% within 100 rounds on a seed, that seed's pair is censored and the verdict rule above applies; we report it, we do not replace the seed.
- If the whole cohort cannot finish in the time available, the completed seeds are reported as partial and the verdict is "inconclusive".
- The runner refuses to start if the seal is broken or results/extension/ already exists.

## Validation scope

What this can show: whether, at the paper's MNIST settings and our reimplementation, the linear term is needed for the round count. It does not cover CIFAR, other alphas or epoch counts, full participation, the 98.2% target, or SCAFFOLD and FedProx at their tuned settings. Our implementation is checked against torch.optim.SGD in tests/test_fedsim.py and matched the paper's FedDyn count on seed 0, but it is not the authors' code.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`, then `environment/.venv/bin/python scripts/analyze.py`.
- The 98.2% target (FedAvg 428 rounds in the paper), SCAFFOLD and FedProx, EMNIST-L and CIFAR rows: out of budget.
- Novelty search of later work: not searched (quick depth).
