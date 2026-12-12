"""Output costs (``experiments.costs``): the cosine and log costs, their forces, and their use in the
NumPy (``general_ep``) and PyTorch (``ep_torch``) relaxations."""

from __future__ import annotations

import numpy as np
import pytest

from oscnet.experiments import costs
from oscnet.experiments import general_ep as gep

N_IN, N_H, N_OUT = 4, 1, 3


def test_force_is_derivative_of_cost():
    d = np.linspace(-3.0, 3.0, 41)
    h = 1e-6
    for cost in costs.COSTS:
        def c(x):
            return costs.cost_value(x[:, None], np.zeros((len(x), 1)), cost=cost, eps=0.1) * len(x)

        num = np.array([(c(np.array([x + h])) - c(np.array([x - h]))) / (2 * h) for x in d])
        assert np.allclose(costs.force_profile(d, cost, 0.1), num, atol=1e-6)


def test_log_force_does_not_vanish_near_pi():
    d = np.pi - 0.05
    assert abs(costs.force_profile(d, "log", 0.1)) > 5 * abs(costs.force_profile(d, "cosine"))


def test_invalid_cost_is_rejected():
    with pytest.raises(ValueError):
        costs.check_cost("quadratic", 0.1)
    with pytest.raises(ValueError):
        costs.check_cost("log", 0.0)


@pytest.fixture(scope="module")
def caso():
    rng = np.random.default_rng(1)
    P = gep.init_params(N_IN, N_H, N_OUT, seed=1, scale=0.7, use_io=True, use_hh=False, use_oo=False)
    X = rng.uniform(0.0, np.pi, size=(6, N_IN))
    y = rng.integers(0, N_OUT, size=6)
    th0 = rng.uniform(-np.pi, np.pi, size=(6, N_H))
    to0 = rng.uniform(-np.pi, np.pi, size=(6, N_OUT))
    return P, X, gep.target_phase(y, N_OUT), th0, to0


def test_cosine_default_unchanged(caso):
    P, X, Y, th0, to0 = caso
    a = gep.relax(X, P, N_H, N_OUT, t_span=(0, 10), n_steps=200, beta=0.4, y=Y, theta_h0=th0, theta_o0=to0)
    b = gep.relax(X, P, N_H, N_OUT, t_span=(0, 10), n_steps=200, beta=0.4, y=Y, theta_h0=th0, theta_o0=to0,
                  cost="cosine")
    assert np.array_equal(a[1], b[1])


def test_log_changes_nudged_but_not_free(caso):
    P, X, Y, th0, to0 = caso
    kw = dict(t_span=(0, 10), n_steps=200, theta_h0=th0, theta_o0=to0)
    free_c = gep.relax(X, P, N_H, N_OUT, **kw)
    free_l = gep.relax(X, P, N_H, N_OUT, cost="log", **kw)
    assert np.array_equal(free_c[1], free_l[1])
    nud_c = gep.relax(X, P, N_H, N_OUT, beta=0.4, y=Y, **kw)
    nud_l = gep.relax(X, P, N_H, N_OUT, beta=0.4, y=Y, cost="log", **kw)
    assert not np.allclose(nud_c[1], nud_l[1])


@pytest.mark.parametrize("beta", [0.4, -0.4])
def test_log_numpy_matches_torch(caso, beta):
    torch = pytest.importorskip("torch")  # noqa: F841
    from oscnet.experiments import ep_torch as et

    P, X, Y, th0, to0 = caso
    T, step = 10.0, 0.05
    _, to_np = gep.relax(X, P, N_H, N_OUT, t_span=(0, T), n_steps=int(T / step), beta=beta, y=Y,
                         theta_h0=th0, theta_o0=to0, cost="log", eps=0.1)
    _, to_t = et.relax_nudge_t(X, P, N_OUT, th0, to0, Y, np.ones_like(Y), beta, T, step, cost="log", eps=0.1)
    assert np.allclose(to_np, to_t.cpu().numpy(), atol=1e-9)
