"""Cross-check: analytical dE/dt (report decision #6, primary path) must
agree with finite-differencing the sampled E(theta(t)) trajectory, away
from the coarse-sampling artifacts that make the FD version unsuitable as
the production path.
"""

import numpy as np

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.observables.energy import (
    energy_trajectory,
    energy_derivative_analytical,
    energy_derivative_finite_diff,
)


def test_analytical_and_finite_diff_dEdt_agree():
    N = 4
    rng = np.random.default_rng(3)
    A = rng.uniform(0, 2.0, size=(N, N))
    K = (A + A.T) / 2
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(scale=0.1, size=N)

    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork(N, K, omega=omega, model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    t_eval = np.linspace(0, 10, 4000)  # fine grid to keep FD error small
    res = net.solve(x0, (0, 10), t_eval=t_eval, method="casadi", rtol=1e-11, atol=1e-13)

    E = energy_trajectory(res.x, K)
    dEdt_analytical = energy_derivative_analytical(model, net, res.x)
    dEdt_fd = energy_derivative_finite_diff(E, t_eval)

    # Compare away from the boundary points where np.gradient is one-sided.
    err = np.max(np.abs(dEdt_analytical[2:-2] - dEdt_fd[2:-2]))
    assert err < 1e-3, f"analytical/FD dE/dt disagreement: {err}"
