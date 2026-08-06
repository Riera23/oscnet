"""RK4 is a 4th-order method: global error ~ C*h^4, so h_optimal(eps) ~
(eps/C)^(1/4). This test checks that optimal_fixed_h recovers roughly that
scaling exponent when the tolerance eps is varied, using a tight scipy
Radau solve as the high-precision reference (report decision #5).
"""

import numpy as np
from scipy.integrate import solve_ivp

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.core.integrators import get_rhs_numpy
from oscnet.core.step_analysis import optimal_fixed_h


def test_h_optimal_scales_like_eps_to_the_one_quarter():
    N = 4
    rng = np.random.default_rng(5)
    K = rng.uniform(2.0, 6.0, size=(N, N))  # strong coupling -> stiffer field
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(scale=1.5, size=N)
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork(N, K, omega=omega, model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    t_span = (0, 5)
    rhs = get_rhs_numpy(net)
    ref = solve_ivp(rhs, t_span, x0, method="Radau", rtol=1e-12, atol=1e-12, dense_output=True)

    def reference_fn(t):
        return ref.sol(t)

    eps_values = [1e-3, 1e-6]
    h_values = [
        optimal_fixed_h(rhs, x0, t_span, reference_fn, epsilon=eps, h_bracket=(1e-3, 0.2))
        for eps in eps_values
    ]

    # h_optimal must shrink as the tolerance tightens.
    assert h_values[1] < h_values[0]

    # Empirical order: log(h1/h2) / log(eps1/eps2) should be close to 1/4
    # for a 4th-order method (loose bound: bisection + a single decade of
    # eps variation only gives a rough estimate, not a precise fit).
    order = np.log(h_values[0] / h_values[1]) / np.log(eps_values[0] / eps_values[1])
    assert 0.15 < order < 0.4
