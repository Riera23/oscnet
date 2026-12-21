"""Validation against closed-form analytical solutions for the trivial
uncoupled cases (K=0 or a single oscillator). These are the cases an
audit expects before trusting the solver on coupled systems: if the
vector field or the integrator had a broadcasting/indexing bug, an
uncoupled system is the simplest place it would show up, since every
oscillator's trajectory is then independent and known in closed form.
"""

import numpy as np
import pytest

from oscnet import KuramotoModel, OscillatorNetwork, StuartLandauModel


@pytest.mark.parametrize("method", ["casadi", "scipy"])
def test_single_oscillator_kuramoto_matches_linear_phase(method):
    """A lone oscillator (N=1, K=0) obeys theta(t) = theta0 + omega*t
    exactly, for either backend."""
    omega0 = 1.7
    theta0 = 0.3
    net = OscillatorNetwork(
        N=1, K=np.zeros((1, 1)), omega=np.array([omega0]), model=KuramotoModel()
    )
    t_span = (0.0, 5.0)
    t_eval = np.linspace(*t_span, 50)
    res = net.solve([theta0], t_span, t_eval=t_eval, method=method)

    expected = theta0 + omega0 * res.t
    np.testing.assert_allclose(res.x[0], expected, atol=1e-6)


@pytest.mark.parametrize("method", ["casadi", "scipy"])
def test_fully_uncoupled_network_kuramoto_matches_linear_phase(method):
    """K=0 for N>1: each oscillator must evolve independently as
    theta_i(t) = theta_i(0) + omega_i*t, with no cross-talk between
    oscillators -- this is the case that would expose a broadcasting bug
    in the (N, N) coupling term construction.
    """
    N = 5
    rng = np.random.default_rng(0)
    omega = rng.uniform(-2.0, 2.0, size=N)
    theta0 = rng.uniform(-np.pi, np.pi, size=N)

    net = OscillatorNetwork(N=N, K=np.zeros((N, N)), omega=omega, model=KuramotoModel())
    t_span = (0.0, 3.0)
    t_eval = np.linspace(*t_span, 30)
    res = net.solve(theta0, t_span, t_eval=t_eval, method=method)

    expected = theta0[:, None] + np.outer(omega, res.t)
    np.testing.assert_allclose(res.x, expected, atol=1e-6)


@pytest.mark.parametrize("method", ["casadi", "scipy"])
def test_single_stuart_landau_oscillator_converges_to_limit_cycle_radius(method):
    """A lone Stuart-Landau oscillator (K irrelevant at N=1) with lam>0
    converges onto the limit cycle |z| = sqrt(lam), independent of omega
    and of the initial phase."""
    lam = 0.8
    omega0 = 0.5
    model = StuartLandauModel(lam=lam, mu=0.0)
    net = OscillatorNetwork(
        N=1, K=np.zeros((1, 1)), omega=np.array([omega0]), model=model
    )
    x0 = [0.05, 0.0]  # small perturbation off the origin, re=0.05, im=0
    t_span = (0.0, 30.0)
    res = net.solve(x0, t_span, t_eval=np.linspace(*t_span, 5), method=method)

    r_final = np.hypot(res.x[0, -1], res.x[1, -1])
    assert r_final == pytest.approx(np.sqrt(lam), abs=1e-3)


def test_stuart_landau_subcritical_decays_to_origin():
    """lam<0: the only fixed point is the origin, and z(t) -> 0."""
    model = StuartLandauModel(lam=-0.5, mu=0.0)
    net = OscillatorNetwork(
        N=1, K=np.zeros((1, 1)), omega=np.array([0.3]), model=model
    )
    x0 = [0.2, 0.1]
    t_span = (0.0, 30.0)
    res = net.solve(x0, t_span, t_eval=np.linspace(*t_span, 5), method="casadi")

    r_final = np.hypot(res.x[0, -1], res.x[1, -1])
    assert r_final == pytest.approx(0.0, abs=1e-3)
