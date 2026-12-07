# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. Machine-readable copy: claims.json.

## C1

On 5 of 5 seeds, removing FedDyn's linear drift term (same alpha 0.01, same 50 local epochs) raised the rounds needed to reach 97.2% MNIST test accuracy by 48, 60, 45, 54 and 55 rounds.

- Label: actual local execution
- Evidence: results/extension-amendment-1/analysis-primary.json#/diffs_prox50_minus_feddyn, results/extension-amendment-1/analysis-primary.json#/n_slower_beyond_margin

## C2

The median increase was 54 rounds and the one-sided sign test gave p = 0.031, the protocol's preregistered threshold for a supporting verdict.

- Label: locally frozen
- Evidence: results/extension-amendment-1/analysis-primary.json#/median_diff, results/extension-amendment-1/analysis-primary.json#/sign_test_p_one_sided, results/freeze.json

## C3

FedDyn reached 97.2% in 29 to 40 rounds, the ablation in 81 to 89 rounds and FedAvg in 71 to 80 rounds.

- Label: actual local execution
- Evidence: results/extension-amendment-1/summary-combined.json#/0/result/rounds_to_target_avg, results/extension-amendment-1/summary-combined.json#/4/result/rounds_to_target_avg

## C4

FedAvg needed 45, 44, 40, 41 and 45 more rounds than FedDyn on the five seeds, the same ordering as the paper's 76 vs 37.

- Label: actual local execution
- Evidence: results/extension-validation.json#/recomputed/fedavg_minus_feddyn

## C5

On development seed 0 our reimplementation gave FedDyn 37 rounds and FedAvg 74, against the paper's 37 and 76.

- Label: actual local execution
- Evidence: results/baseline/summary.json#/0/result/rounds_to_target_avg, results/baseline/summary.json#/1/result/rounds_to_target_avg

## C6

One FedDyn run (seed 2) timed out at 3,600 s on a shared machine; a documented rerun with a 14,400 s timeout reached 97.2% at round 29, and without that rerun the verdict is inconclusive (p = 0.1875).

- Label: actual local execution
- Evidence: AMENDMENT-1.md, results/extension-amendment-1/analysis-sealed-run-only.json#/verdict, results/extension-amendment-1/analysis-sealed-run-only.json#/sign_test_p_one_sided, results/extension-amendment-1/summary-combined.json#/3/result/rounds_to_target_avg

## C7

An independent validator passed 96 of 96 checks and rejected 5 of 5 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/extension-validation.json#/checks, results/extension-validation.json#/corruption_tests

## C8

A clean rerun of 2 of 15 method-seed pairs matched exactly on every per-round accuracy; the other 13 were not rerun.

- Label: clean rerun
- Evidence: results/rerun.json#/matched, results/rerun.json#/pairs_rerun

## C9

On 2 of 5 seeds the FedDyn server model reached 97.2% at a different round from the active-client average (seed 1: 34 vs 33, seed 5: 34 vs 31).

- Label: actual local execution
- Evidence: results/extension-amendment-1/summary-combined.json#/0/result/rounds_to_target_server, results/extension-amendment-1/summary-combined.json#/12/result/rounds_to_target_server

## C10

Scope: MNIST only, 100 clients, 10% participation, Dirichlet 0.3, alpha 0.01, 50 local epochs; CIFAR, EMNIST-L, the 98.2% target and tuned FedProx were not run.

- Label: unrun
- Evidence: PROTOCOL.md

## C11

Rounds to 97.2% on the active-client average for seeds 1, 2, 3, 4 and 5: FedDyn 33, 29, 40, 30, 31; prox50 81, 89, 85, 84, 86; FedAvg 78, 73, 80, 71, 76.

- Label: actual local execution
- Evidence: results/extension-amendment-1/summary-combined.json#/0/result/rounds_to_target_avg through #/14/result/rounds_to_target_avg (one entry per method and seed)
