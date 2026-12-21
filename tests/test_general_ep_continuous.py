"""Continuous-time Equilibrium Propagation (relax_continuous) must agree
exactly with the discrete two-phase relax() in the two cases where they
describe the same dynamics -- see relax_continuous's docstring."""

import numpy as np

from oscnet.experiments import general_ep as gep


def test_continuous_zero_beta_matches_free_relax():
    n_in, n_h, n_out = 3, 4, 2
    rng = np.random.default_rng(50)
    P = gep.init_params(n_in, n_h, n_out, seed=5)
    theta_in = rng.uniform(-np.pi, np.pi, size=(6, n_in))

    theta_h_disc, theta_o_disc = gep.relax(theta_in, P, n_h, n_out, t_span=(0, 8), n_steps=60, beta=0.0)
    theta_h_cont, theta_o_cont = gep.relax_continuous(
        theta_in, P, n_h, n_out, beta_fn=lambda t: 0.0, t_span=(0, 8), n_steps=60
    )

    np.testing.assert_allclose(theta_h_cont, theta_h_disc, atol=1e-10)
    np.testing.assert_allclose(theta_o_cont, theta_o_disc, atol=1e-10)


def test_continuous_constant_beta_matches_nudge_relax():
    n_in, n_h, n_out = 3, 4, 2
    rng = np.random.default_rng(51)
    P = gep.init_params(n_in, n_h, n_out, seed=6)
    theta_in = rng.uniform(-np.pi, np.pi, size=(6, n_in))
    y = rng.uniform(-np.pi, np.pi, size=(6, n_out))

    theta_h0, theta_o0 = gep.relax(theta_in, P, n_h, n_out, t_span=(0, 8), n_steps=60, beta=0.0)

    beta_const = 0.3
    theta_h_disc, theta_o_disc = gep.relax(
        theta_in, P, n_h, n_out, t_span=(0, 4), n_steps=30,
        beta=beta_const, y=y, theta_h0=theta_h0, theta_o0=theta_o0,
    )
    theta_h_cont, theta_o_cont = gep.relax_continuous(
        theta_in, P, n_h, n_out, beta_fn=lambda t: beta_const, y=y,
        t_span=(0, 4), n_steps=30, theta_h0=theta_h0, theta_o0=theta_o0,
    )

    np.testing.assert_allclose(theta_h_cont, theta_h_disc, atol=1e-10)
    np.testing.assert_allclose(theta_o_cont, theta_o_disc, atol=1e-10)


def test_continuous_ramp_runs_and_moves_toward_target():
    """Smoke test for the genuinely new capability (no discrete equivalent
    to compare against): a beta ramp from 0 to beta_max should pull the
    output phase measurably toward the target relative to beta staying at
    0 throughout."""
    n_in, n_h, n_out = 2, 3, 1
    rng = np.random.default_rng(52)
    P = gep.init_params(n_in, n_h, n_out, seed=7)
    theta_in = rng.uniform(-np.pi, np.pi, size=(4, n_in))
    y = np.zeros((4, n_out))  # pull toward phase 0

    def ramp(t, t_on=4.0, t_full=8.0, beta_max=0.6):
        if t < t_on:
            return 0.0
        if t > t_full:
            return beta_max
        return beta_max * (t - t_on) / (t_full - t_on)

    theta_h0, theta_o0 = gep.relax(theta_in, P, n_h, n_out, t_span=(0, 8), n_steps=60, beta=0.0)

    _, theta_o_ramped = gep.relax_continuous(
        theta_in, P, n_h, n_out, beta_fn=ramp, y=y,
        t_span=(0, 12), n_steps=90, theta_h0=theta_h0, theta_o0=theta_o0,
    )
    _, theta_o_unnudged = gep.relax_continuous(
        theta_in, P, n_h, n_out, beta_fn=lambda t: 0.0, y=y,
        t_span=(0, 12), n_steps=90, theta_h0=theta_h0, theta_o0=theta_o0,
    )

    cost_ramped = np.mean(1 - np.cos(theta_o_ramped - y))
    cost_unnudged = np.mean(1 - np.cos(theta_o_unnudged - y))
    assert cost_ramped < cost_unnudged
