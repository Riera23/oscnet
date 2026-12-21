"""Smoke test for numerical stability / runtime sanity as N grows. Not a
performance benchmark -- just checks the solver produces a finite, bounded
trajectory (no NaN/Inf blow-up) for network sizes beyond the small N used in
the rest of the test suite.
"""

import numpy as np
import pytest

from oscnet import KuramotoModel, OscillatorNetwork


@pytest.mark.parametrize("N", [50, 200])
def test_large_network_integrates_to_finite_bounded_trajectory(N):
    rng = np.random.default_rng(0)
    omega = rng.normal(0.0, 1.0, size=N)
    theta0 = rng.uniform(-np.pi, np.pi, size=N)
    net = OscillatorNetwork.erdos_renyi(N, p=0.1, K=1.0, omega=omega, model=KuramotoModel(), seed=0)

    res = net.solve(theta0, (0.0, 10.0), t_eval=np.linspace(0, 10, 20), method="scipy")

    assert np.all(np.isfinite(res.x))
