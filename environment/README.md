# Environment

Fresh machine setup (macOS arm64 or Linux, Python 3.12 available to uv):

```
cd environment
uv sync --python 3.12          # installs the versions pinned in uv.lock into environment/.venv
cd ..
environment/.venv/bin/python -m pytest -q tests
```

MNIST: put the four standard `*-idx?-ubyte.gz` files in one directory and set `MNIST_DIR` to it (default is this laptop's shared cache). Check them against the sha256 values in FEASIBILITY.md.

Single run: `environment/.venv/bin/python src/fedsim.py <fedavg|feddyn|prox50> <seed> <max_rounds> [stop]`. It prints one JSON line per round and a final summary line.
