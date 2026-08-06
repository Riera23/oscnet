import numpy as np

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.experiments.sensitivity import sweep
from oscnet.observables.order_parameter import order_parameter


def _factory(K, N=4):
    model = KuramotoModel(alpha=0.0)
    omega = np.zeros(N)
    net = OscillatorNetwork.all_to_all(N, K=K, omega=omega, model=model)
    rng = np.random.default_rng(int(K * 1000))
    x0 = rng.uniform(-np.pi, np.pi, N)
    return net, x0


def _final_r(result):
    theta = result.unpack()["theta"]
    r, _ = order_parameter(theta)
    return r[-1]


def test_sweep_returns_one_row_per_grid_point_sequential():
    K_values = np.array([0.1, 1.0, 5.0])
    rows = sweep(
        _factory,
        param_grid={"K": K_values},
        t_span=(0, 20),
        observable_fns={"r_final": _final_r},
        n_jobs=1,
        method="scipy",
    )
    assert len(rows) == len(K_values)
    for row in rows:
        assert "K" in row and "r_final" in row
        assert 0.0 <= row["r_final"] <= 1.0
    # Weak coupling should be less synchronized than strong coupling.
    r_by_K = {row["K"]: row["r_final"] for row in rows}
    assert r_by_K[5.0] > r_by_K[0.1]


def test_sweep_parallel_matches_sequential():
    K_values = np.array([0.5, 2.0])
    rows_seq = sweep(
        _factory, {"K": K_values}, (0, 15), {"r_final": _final_r}, n_jobs=1, method="scipy"
    )
    rows_par = sweep(
        _factory, {"K": K_values}, (0, 15), {"r_final": _final_r}, n_jobs=2, method="scipy"
    )
    for a, b in zip(rows_seq, rows_par):
        assert a["K"] == b["K"]
        assert abs(a["r_final"] - b["r_final"]) < 1e-8
