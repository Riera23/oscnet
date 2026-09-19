"""Energy E(theta(t)) and its time derivative.

Design decision (report #6): dE/dt is computed **analytically** as the
primary path, since ``dtheta/dt = -grad(E) + omega`` gives
``dE/dt = -||grad(E)||^2 + grad(E).omega`` for free (reuses CasADi's AD
infrastructure, already built for the Jacobian in ``core.step_analysis``).
The finite-difference version on a sampled trajectory
(``energy_derivative_finite_diff``) exists **only as a cross-check** in the
test suite -- it should not feed the convergence detector in
``observables.synchrony``, since its error depends on the (arbitrary)
output-sampling rate.
"""

from __future__ import annotations

import casadi as ca
import numpy as np


def energy_trajectory(theta_traj: np.ndarray, K: np.ndarray) -> np.ndarray:
    """E(theta(t)) = -(1/2) sum_ij K_ij cos(theta_i(t) - theta_j(t)), for
    each time column of ``theta_traj`` (shape ``(N, T)``). Only meaningful
    for phase models with symmetric K, alpha=0 (see
    ``OscillatorModel.energy``); this is the pure-numpy post-hoc evaluator
    used once a trajectory already exists.

    Must stay in sync with ``KuramotoModel.energy()`` (core/models.py),
    which uses the same un-normalized (absolute K_ij) convention.
    """
    N, T = theta_traj.shape
    diff = theta_traj[:, None, :] - theta_traj[None, :, :]  # (N, N, T)
    return -np.einsum("ij,ijt->t", K, np.cos(diff)) / 2


def energy_derivative_analytical(model, network, theta_traj: np.ndarray) -> np.ndarray:
    """Exact dE/dt(t) = -||grad E||^2 + grad(E).omega, evaluated at each
    column of ``theta_traj`` via CasADi symbolic differentiation of the
    model's energy. Raises if ``model.energy`` is undefined for this
    network's parameters (alpha != 0 or asymmetric K).
    """
    N = network.N
    theta = ca.SX.sym("theta", N)
    K_sym = ca.SX.sym("K", N, N)
    omega_sym = ca.SX.sym("omega", N)
    E = model.energy(theta, K_sym, N)
    if E is None:
        raise ValueError(
            "energy_derivative_analytical requires a model/network for which "
            "energy() is defined (alpha=0, symmetric K)."
        )
    gradE = ca.gradient(E, theta)
    dEdt_expr = -ca.dot(gradE, gradE) + ca.dot(gradE, omega_sym)
    dEdt_fn = ca.Function("dEdt", [theta, K_sym, omega_sym], [dEdt_expr])

    T = theta_traj.shape[1]
    out = np.empty(T)
    for t in range(T):
        out[t] = float(dEdt_fn(theta_traj[:, t], network.K, network.omega))
    return out


def energy_derivative_finite_diff(E_traj: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Finite-difference dE/dt from a sampled E(t) trajectory. Cross-check
    only -- see module docstring for why this must not replace the
    analytical path in production code.
    """
    return np.gradient(E_traj, t)
