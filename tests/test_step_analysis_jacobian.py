"""CasADi's exact AD Jacobian should match a numerical (central-difference)
Jacobian to high precision -- validates the AD path used for the spectral
radius in step_analysis.py against an independent method.
"""

import numpy as np

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.core.step_analysis import jacobian_spectral_radius
from oscnet.core.integrators import get_rhs_numpy


def _numerical_jacobian(f, x0, h=1e-6):
    n = len(x0)
    J = np.zeros((n, n))
    for k in range(n):
        dx = np.zeros(n)
        dx[k] = h
        J[:, k] = (f(0.0, x0 + dx) - f(0.0, x0 - dx)) / (2 * h)
    return J


def test_spectral_radius_matches_finite_difference_jacobian():
    N = 6
    rng = np.random.default_rng(99)
    K = rng.uniform(0, 2.0, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork(N, K, omega=omega, model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    rho_exact = jacobian_spectral_radius(model, net, x0)

    f = get_rhs_numpy(net)
    J_fd = _numerical_jacobian(f, x0)
    rho_fd = np.max(np.abs(np.linalg.eigvals(J_fd)))

    assert abs(rho_exact - rho_fd) < 1e-4 * max(1.0, rho_exact)
