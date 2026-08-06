"""Invariant checks for symmetric K, omega=0 (report requirement).

d(sum_i theta_i)/dt = sum_i omega_i + (1/N) sum_i sum_j K_ij sin(theta_j-theta_i).
For symmetric K, the double sum vanishes exactly (each pair i,j contributes
K_ij*sin(theta_j-theta_i) + K_ji*sin(theta_i-theta_j) = 0 since K_ij=K_ji and
sin is odd), so with omega=0 the phase centroid sum_i theta_i is exactly
conserved up to numerical/discretization error. Also dE/dt = -||grad E||^2
<= 0 when omega=0 (pure gradient descent), so E(t) must be non-increasing.
"""

import numpy as np

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.observables.energy import energy_trajectory, energy_derivative_analytical


def _symmetric_random_K(N, rng, scale=2.0):
    A = rng.uniform(0, scale, size=(N, N))
    K = (A + A.T) / 2
    np.fill_diagonal(K, 0.0)
    return K


def test_phase_centroid_conserved_for_symmetric_K_zero_omega():
    N = 6
    rng = np.random.default_rng(42)
    K = _symmetric_random_K(N, rng)
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork(N, K, omega=np.zeros(N), model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    for method, kwargs in [("casadi", {}), ("scipy", {"scipy_method": "RK45"})]:
        res = net.solve(x0, (0, 20), method=method, rtol=1e-10, atol=1e-12, **kwargs)
        centroid = np.sum(res.x, axis=0)
        drift = np.max(np.abs(centroid - centroid[0]))
        assert drift < 1e-5, f"{method}: centroid drift {drift}"


def test_energy_non_increasing_for_symmetric_K_zero_omega():
    N = 5
    rng = np.random.default_rng(7)
    K = _symmetric_random_K(N, rng)
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork(N, K, omega=np.zeros(N), model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    res = net.solve(x0, (0, 20), method="casadi", rtol=1e-10, atol=1e-12)
    E = energy_trajectory(res.x, K)
    # Allow tiny numerical upticks from sampling/integration error.
    increases = np.diff(E)
    assert np.max(increases) < 1e-6
