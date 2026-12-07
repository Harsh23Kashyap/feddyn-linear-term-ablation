# FedDyn linear drift term: an ablation on MNIST

A small study of the paper "Federated Learning Based on Dynamic Regularization" (FedDyn, arXiv 2111.04263v2). We reimplemented the MNIST row of its Table 2, then removed one part of the method to see what the speedup depends on. A static website shows the per-seed results.

## Question

FedDyn adds two terms to each client's local loss: a proximal term and a linear term that tracks client drift. With the linear term removed and everything else fixed (alpha 0.01, 50 local epochs), does FedDyn still reach 97.2% test accuracy in few rounds?

## Finding

No. On 5 of 5 cohort seeds the version without the linear term (prox50) needed more rounds than FedDyn to reach 97.2%. The paired differences were 48, 60, 45, 54 and 55 rounds (median 54, one-sided sign test p = 0.031). The protocol's verdict is "supports hypothesis".

Control beside it: prox50 took 81 to 89 rounds and FedAvg took 71 to 80, so prox50 was slower than FedAvg on 5 of 5 seeds by 3 to 16 rounds.

The verdict depends on Amendment 1. One FedDyn run (seed 2) hit the runner's 3,600 s timeout on a shared machine and was rerun once with a longer timeout. Counting the timed-out attempt as censored gives "inconclusive" (p = 0.1875). Both results are kept in results/.

## What was done

- Reproduced: Table 2, MNIST, 100 clients, 10% participation, Dirichlet 0.3. Development seed 0 gave FedDyn 37 rounds (paper 37) and FedAvg 74 (paper 76).
- Extended and measured: the linear-term ablation on seeds 1 to 5, sealed before the run (results/freeze.json).
- Checked: an independent validator passed 96 of 96 checks and rejected 5 of 5 planted corruptions. A clean rerun matched exactly on 2 of 15 method-seed pairs; the other 13 are not rerun yet.
- The site: one page with the paper's numbers, our reproduction and the ablation, a seed inspector with a per-round accuracy chart, and a JSON export that website/tools/check_export.py checks against the saved results.

## Install and run

From this folder:

```
cd environment && uv sync --python 3.12 && cd ..
environment/.venv/bin/python -m pytest -q tests
python3 -B validate/validate_extension.py --dry
cd website && npm ci && npm run build && npm run check && npm run preview
```

MNIST is not included. Put the four standard idx files in one folder, set MNIST_DIR to it and check them against the sha256 values in FEASIBILITY.md. A single run is `environment/.venv/bin/python src/fedsim.py <fedavg|feddyn|prox50> <seed> <max_rounds>`. The clean rerun is scripts/rerun_clean.py followed by validate/compare_rerun.py. FedDyn takes several minutes per seed on a laptop CPU.

## Evidence labels

- Actual local execution: every round count above.
- Locally frozen protocol: PROTOCOL.md and results/freeze.json, sealed before the extension run.
- Separately implemented local validation: validate/validate_extension.py, which imports nothing from the producing code.

## Limits

- One dataset, one alpha, one local-epoch count, 10% participation and one accuracy target. CIFAR, EMNIST-L and the 98.2% target were not run.
- Five seeds gives a direction, not an effect size with an interval.
- This is a reimplementation, not the authors' code. Our partitions differ from the paper's because its seed is not stated.
- prox50 keeps settings tuned for FedDyn. A proximal method tuned on its own could do better.

## Licenses and credits

Our code is MIT (LICENSE). The FedDyn reference code (MIT) was read, not copied. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Assistance: this study was planned, coded and written with help from AI coding tools. Every number here comes from the saved outputs in results/.

Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
