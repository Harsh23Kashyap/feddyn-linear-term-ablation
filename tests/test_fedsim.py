import os
import sys

import numpy as np
import pytest
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import analyze  # noqa: E402
import fedsim  # noqa: E402
import run_extension  # noqa: E402


def test_partition_balanced_and_disjoint():
    y = np.repeat(np.arange(10), 100)
    parts = fedsim.dirichlet_partition(y, 10, 0.3, seed=0)
    assert all(len(p) == 100 for p in parts)
    allidx = np.concatenate(parts)
    assert len(np.unique(allidx)) == len(y)


def _loop_reference(start, x, y, lr, steps, batch, wd, alpha, lin):
    model = fedsim.make_model()
    fedsim.set_vec(model, start.clone())
    opt = torch.optim.SGD(model.parameters(), lr=lr, weight_decay=wd + alpha)
    for s in range(steps):
        idx = torch.arange(s * batch, (s + 1) * batch)
        loss = torch.nn.functional.cross_entropy(model(x[idx]), y[idx])
        if lin is not None:
            w = torch.nn.utils.parameters_to_vector(model.parameters())
            loss = loss + alpha * torch.sum(w * (lin - start))
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), fedsim.MAX_NORM)
        opt.step()
    return fedsim.get_vec(model)


@pytest.mark.parametrize("method", ["fedavg", "feddyn"])
def test_batched_matches_torch_sgd(method, monkeypatch):
    torch.manual_seed(0)
    n, batch = 20, 10
    x = torch.randn(2, n, 784)
    y = torch.randint(0, 10, (2, n))
    start = fedsim.get_vec(fedsim.make_model())
    starts = start.unsqueeze(0).repeat(2, 1)
    alpha = 0.0 if method == "fedavg" else 0.01
    lin = None if method == "fedavg" else torch.randn(2, start.numel()) * 0.01
    monkeypatch.setattr(torch, "randperm", lambda k, generator=None: torch.arange(k))
    out = fedsim.local_train(starts, x, y, 0.1, 1, batch, 1e-4, torch.Generator(), alpha=alpha, lin=lin)
    for k in range(2):
        ref = _loop_reference(start, x[k], y[k], 0.1, n // batch, batch, 1e-4, alpha,
                              None if lin is None else lin[k])
        assert torch.allclose(out[k], ref, atol=1e-5)


def test_active_clients_nonempty_and_deterministic():
    a = fedsim.active_clients(100, 0.1, 3, 1)
    b = fedsim.active_clients(100, 0.1, 3, 1)
    assert len(a) > 0 and np.array_equal(a, b)


def test_analysis_verdicts():
    def rows(d, p):
        return [{"method": "feddyn", "seed": s, "result": {"rounds_to_target_avg": d}} for s in range(5)] + \
               [{"method": "prox50", "seed": s, "result": {"rounds_to_target_avg": p}} for s in range(5)]
    assert analyze.analyze(rows(40, 60))["verdict"].startswith("supports")
    assert analyze.analyze(rows(40, 42))["verdict"].startswith("tie")
    assert analyze.analyze(rows(40, 20))["verdict"].startswith("contradicts")
    assert analyze.analyze(rows(40, 60)[:6])["verdict"] == "inconclusive"
    censored = rows(40, None)
    assert analyze.analyze(censored)["diffs_prox50_minus_feddyn"][0] == 101 - 40


def test_runner_refuses_without_seal_and_on_existing_output(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_extension.preflight(str(tmp_path))
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("a")
    sys.path.insert(0, "../../toolkit")
    from prt import integrity
    integrity.seal(str(tmp_path), ["f.txt"])
    out = tmp_path / "results" / "extension"
    out.mkdir()
    with pytest.raises(SystemExit, match="refusing"):
        run_extension.preflight(str(tmp_path), str(out))
    (tmp_path / "f.txt").write_text("b")
    with pytest.raises(SystemExit, match="seal broken"):
        run_extension.preflight(str(tmp_path), str(out))
