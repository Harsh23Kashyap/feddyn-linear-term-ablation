# src

fedsim.py is our own batched reimplementation of FedAvg, FedDyn and the prox50 ablation on MNIST (784-200-200-10 MLP, 100 clients, Dirichlet 0.3, 10% participation). It reads MNIST from MNIST_DIR.

Run: `environment/.venv/bin/python src/fedsim.py <fedavg|feddyn|prox50> <seed> <max_rounds>`. It prints one JSON line per round and a summary line. This file is sealed in results/freeze.json; do not edit it.
