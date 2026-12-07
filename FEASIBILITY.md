# Feasibility

## Tools

- Python 3.12.13 (uv-managed CPython), uv 0.11.31, torch 2.8.0 (CPU wheel, macOS arm64), numpy 2.2.6, pytest 8.4.2. Lockfile: environment/uv.lock (from environment/pyproject.toml).
- Machine: Apple M4 Pro laptop, CPU only, torch reports 10 threads. Environment size 459 MB.

## Install commands used

```
cd environment
UV_CACHE_DIR=<workspace>/cache/uv uv sync --python 3.12
```

The authors' requirements.txt pins torch 1.5.0, which has no wheel for current Python on macOS arm64; we did not install it. We do not import the authors' code: src/fedsim.py reimplements the MNIST path (partition, MLP, FedAvg, FedDyn) and adds the ablation.

## Pinned inputs

| Input | Revision | sha256 |
|---|---|---|
| FedDyn code (read only, shared cache) | https://github.com/alpemreacar/FedDyn@48a19fac440ef079ce563da8e0c2896f8256fef9 | git commit |
| MNIST train-images-idx3-ubyte.gz | standard MNIST release | 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609 |
| MNIST train-labels-idx1-ubyte.gz | standard MNIST release | 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c |
| MNIST t10k-images-idx3-ubyte.gz | standard MNIST release | 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6 |
| MNIST t10k-labels-idx1-ubyte.gz | standard MNIST release | f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6 |

## Preflight

- Data loads: 60,000 x 784 train, 10,000 x 784 test.
- Dirichlet 0.3 partition, 100 clients: 600 points each; about 10 seconds.
- Per-round time on seed 0, measured over 3 rounds: FedDyn 7.8 to 8.6 s (batched trainer), FedAvg 1.7 to 2.4 s. A per-client loop took 23 to 28 s per FedDyn round, so we batch the active clients.
- tests/test_fedsim.py: the batched trainer matches torch.optim.SGD with weight decay and per-client clipping to 1e-5 on 2 clients x 2 steps, for FedAvg and FedDyn losses; 6 of 6 tests pass.
