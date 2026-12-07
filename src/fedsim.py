"""FedAvg, FedDyn and a FedDyn ablation without the linear term, on Dirichlet-partitioned MNIST.

Reimplemented from the FedDyn paper (arXiv 2111.04263v2) and the authors' MIT code at
https://github.com/alpemreacar/FedDyn@48a19fac440ef079ce563da8e0c2896f8256fef9 (utils_methods.py,
utils_general.py, utils_dataset.py). Settings follow the paper's appendix A.1 for MNIST.
"""
import gzip
import json
import os
import time

import numpy as np
import torch
from torch import nn

MNIST_DIR = os.environ.get(
    "MNIST_DIR", "../../cache/datasets/mnist")
MAX_NORM = 10.0
METHODS = ("fedavg", "feddyn", "prox50")


def _idx(path):
    with gzip.open(path, "rb") as f:
        raw = f.read()
    ndim = raw[3]
    shape = [int.from_bytes(raw[4 + 4 * i:8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(raw, dtype=np.uint8, offset=4 + 4 * ndim).reshape(shape)


def load_mnist(root=MNIST_DIR):
    def norm(x):
        return ((x.astype(np.float32) / 255.0 - 0.1307) / 0.3081).reshape(len(x), -1)
    trn_x = norm(_idx(os.path.join(root, "train-images-idx3-ubyte.gz")))
    trn_y = _idx(os.path.join(root, "train-labels-idx1-ubyte.gz")).astype(np.int64)
    tst_x = norm(_idx(os.path.join(root, "t10k-images-idx3-ubyte.gz")))
    tst_y = _idx(os.path.join(root, "t10k-labels-idx1-ubyte.gz")).astype(np.int64)
    return trn_x, trn_y, tst_x, tst_y


def dirichlet_partition(trn_y, n_client, alpha, seed, n_cls=10):
    """Balanced Dirichlet label split, same sampling scheme as utils_dataset.py (rule 'Dirichlet')."""
    rng = np.random.RandomState(seed)
    left = np.full(n_client, len(trn_y) // n_client, dtype=int)
    priors = rng.dirichlet([alpha] * n_cls, size=n_client)
    cum = np.cumsum(priors, axis=1)
    pools = [list(rng.permutation(np.where(trn_y == c)[0])) for c in range(n_cls)]
    parts = [[] for _ in range(n_client)]
    while left.sum() > 0:
        k = rng.randint(n_client)
        if left[k] <= 0:
            continue
        left[k] -= 1
        while True:
            c = int(np.argmax(rng.uniform() <= cum[k]))
            if pools[c]:
                parts[k].append(pools[c].pop())
                break
    return [np.array(p) for p in parts]


def make_model():
    return nn.Sequential(nn.Linear(784, 200), nn.ReLU(), nn.Linear(200, 200), nn.ReLU(), nn.Linear(200, 10))


def get_vec(model):
    return torch.nn.utils.parameters_to_vector(model.parameters()).detach().clone()


def set_vec(model, vec):
    torch.nn.utils.vector_to_parameters(vec, model.parameters())


def accuracy(model, x, y):
    with torch.no_grad():
        return float((model(x).argmax(1) == y).float().mean())


SHAPES = [(200, 784), (200,), (200, 200), (200,), (10, 200), (10,)]


def _split(vecs):
    """[K, n_par] -> per-layer tensors [K, *shape], in nn.Sequential parameter order."""
    out, i = [], 0
    for shp in SHAPES:
        n = int(np.prod(shp))
        out.append(vecs[:, i:i + n].reshape(len(vecs), *shp))
        i += n
    return out


def _forward(ps, x):
    w1, b1, w2, b2, w3, b3 = ps
    h = torch.relu(torch.baddbmm(b1.unsqueeze(1), x, w1.transpose(1, 2)))
    h = torch.relu(torch.baddbmm(b2.unsqueeze(1), h, w2.transpose(1, 2)))
    return torch.baddbmm(b3.unsqueeze(1), h, w3.transpose(1, 2))


def local_train(start, xs, ys, lr, epochs, batch, wd, gen, alpha=0.0, lin=None):
    """Plain SGD on K clients at once; each client's update is independent of the others.

    Matches torch.optim.SGD(lr, weight_decay=wd + alpha) with clip_grad_norm_(MAX_NORM) per client, as in the
    authors' code: the loss is CE + alpha * <w, lin - start>, weight decay adds (wd + alpha) * w after
    clipping. lin = None means no regularizer (FedAvg); lin = 0 is the plain proximal term.
    start: [K, n_par]; xs: [K, n, 784]; ys: [K, n]. Returns [K, n_par]."""
    k, n = ys.shape
    w = start.clone().requires_grad_(True)
    shift = None if lin is None else alpha * (lin - start)
    decay = wd + (alpha if lin is not None else 0.0)
    rows = torch.arange(k).unsqueeze(1)
    for _ in range(epochs):
        perm = torch.stack([torch.randperm(n, generator=gen) for _ in range(k)])
        for s in range(0, n, batch):
            idx = perm[:, s:s + batch]
            logits = _forward(_split(w), xs[rows, idx])
            loss = nn.functional.cross_entropy(logits.reshape(-1, 10), ys[rows, idx].reshape(-1),
                                               reduction="none").reshape(k, -1).mean(1).sum()
            if shift is not None:
                loss = loss + torch.sum(w * shift)
            g, = torch.autograd.grad(loss, w)
            with torch.no_grad():
                norm = g.norm(dim=1, keepdim=True)
                g = g * torch.clamp(MAX_NORM / (norm + 1e-6), max=1.0)
                w -= lr * (g + decay * w)
    return w.detach()


def active_clients(n_client, act_prob, rnd, seed):
    """Bernoulli participation seeded by round, as in utils_methods.py; redraw if nobody is selected."""
    inc = 0
    while True:
        rng = np.random.RandomState(rnd + seed + inc)
        sel = np.sort(np.where(rng.uniform(size=n_client) <= act_prob)[0])
        inc += 1
        if len(sel):
            return sel


def default_config(method):
    cfg = dict(n_client=100, act_prob=0.1, dir_alpha=0.3, lr=0.1, lr_decay=0.998, wd=1e-4, batch=50,
               rounds=100, target=0.972)
    if method == "fedavg":
        cfg.update(epochs=10, alpha=0.0)
    else:
        cfg.update(epochs=50, alpha=0.01)
    return cfg


def run(method, seed, cfg, data, progress=None, stop_at_target=False):
    """Returns per-round test accuracy of the active-client average (the authors' reported model) and of the
    FedDyn server model, plus the first round reaching cfg['target'] for each."""
    assert method in METHODS
    trn_x, trn_y, tst_x, tst_y = data
    torch.manual_seed(seed)
    parts = dirichlet_partition(trn_y, cfg["n_client"], cfg["dir_alpha"], seed)
    cx = torch.from_numpy(np.stack([trn_x[p] for p in parts]))
    cy = torch.from_numpy(np.stack([trn_y[p] for p in parts]))
    tx, ty = torch.from_numpy(tst_x), torch.from_numpy(tst_y)
    gen = torch.Generator().manual_seed(seed)
    server = get_vec(make_model())
    n_par = server.numel()
    client_vec = server.unsqueeze(0).repeat(cfg["n_client"], 1)
    hist = torch.zeros(cfg["n_client"], n_par)
    eval_model = make_model()
    acc_avg, acc_srv = [], []
    for rnd in range(cfg["rounds"]):
        t0 = time.time()
        sel = active_clients(cfg["n_client"], cfg["act_prob"], rnd, seed)
        sel = torch.from_numpy(sel)
        lr = cfg["lr"] * cfg["lr_decay"] ** rnd
        start = server.unsqueeze(0).repeat(len(sel), 1)
        if method == "fedavg":
            lin = None
        elif method == "feddyn":
            lin = hist[sel]
        else:
            lin = torch.zeros(len(sel), n_par)
        new = local_train(start, cx[sel], cy[sel], lr, cfg["epochs"], cfg["batch"], cfg["wd"], gen,
                          alpha=cfg["alpha"], lin=lin)
        if method == "feddyn":
            hist[sel] += new - start
        client_vec[sel] = new
        avg = client_vec[sel].mean(0)
        server = avg + hist.mean(0) if method == "feddyn" else avg
        set_vec(eval_model, avg)
        a = accuracy(eval_model, tx, ty)
        set_vec(eval_model, server)
        s = accuracy(eval_model, tx, ty)
        acc_avg.append(a)
        acc_srv.append(s)
        if progress:
            progress({"method": method, "seed": seed, "round": rnd + 1, "n_active": int(len(sel)),
                      "acc_avg": round(a, 4), "acc_server": round(s, 4), "seconds": round(time.time() - t0, 2)})
        if stop_at_target and a >= cfg["target"] and s >= cfg["target"]:
            break
    return {"method": method, "seed": seed, "config": cfg, "acc_avg": acc_avg, "acc_server": acc_srv,
            "rounds_to_target_avg": first_reach(acc_avg, cfg["target"]),
            "rounds_to_target_server": first_reach(acc_srv, cfg["target"])}


def first_reach(accs, target):
    for i, a in enumerate(accs):
        if a >= target:
            return i + 1
    return None


if __name__ == "__main__":
    import sys
    m, sd, rounds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    c = default_config(m)
    c["rounds"] = rounds
    stop = len(sys.argv) > 4 and sys.argv[4] == "stop"
    out = run(m, sd, c, load_mnist(), progress=lambda r: print(json.dumps(r), flush=True), stop_at_target=stop)
    print(json.dumps({k: out[k] for k in ("method", "seed", "rounds_to_target_avg", "rounds_to_target_server")}))
