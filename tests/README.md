# tests

test_fedsim.py covers the partition (balanced, disjoint), the batched optimizer against torch.optim.SGD to 1e-5 for each method, the participation draws, the analysis verdict rules, and the runner's refusal to run without a seal or over an existing output. Run from the package folder: `environment/.venv/bin/python -m pytest -q tests` (6 of 6 passed on 2026-12-02).
