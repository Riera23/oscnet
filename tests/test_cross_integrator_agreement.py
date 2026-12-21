"""CasADi/CVODES and scipy (RK45, Radau) backends must agree on the same
trajectory within tight tolerance -- basic consistency check for the two
first-class solve() backends (report decision #1)."""

import numpy as np
import pytest

from oscnet import OscillatorNetwork, KuramotoModel, StuartLandauModel


@pytest.mark.parametrize("scipy_method", ["RK45", "Radau"])
def test_casadi_scipy_agree_kuramoto(scipy_method):
    N = 5
    rng = np.random.default_rng(11)
    K = rng.uniform(0, 1.5, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = KuramotoModel(alpha=0.1)
    net = OscillatorNetwork(N, K, omega=omega, model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    t_eval = np.linspace(0, 15, 100)
    res_c = net.solve(x0, (0, 15), t_eval=t_eval, method="casadi", rtol=1e-10, atol=1e-12)
    res_s = net.solve(
        x0, (0, 15), t_eval=t_eval, method="scipy", scipy_method=scipy_method, rtol=1e-10, atol=1e-12
    )
    assert np.max(np.abs(res_c.x - res_s.x)) < 1e-4


def test_casadi_scipy_agree_stuart_landau():
    N = 3
    rng = np.random.default_rng(12)
    K = rng.uniform(0, 1.0, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = StuartLandauModel(lam=1.0, mu=0.4)
    net = OscillatorNetwork(N, K, omega=omega, model=model)
    x0 = rng.normal(scale=0.5, size=2 * N)

    t_eval = np.linspace(0, 8, 80)
    res_c = net.solve(x0, (0, 8), t_eval=t_eval, method="casadi", rtol=1e-10, atol=1e-12)
    res_s = net.solve(
        x0, (0, 8), t_eval=t_eval, method="scipy", scipy_method="RK45", rtol=1e-10, atol=1e-12
    )
    assert np.max(np.abs(res_c.x - res_s.x)) < 1e-3
