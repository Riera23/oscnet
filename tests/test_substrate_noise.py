"""Tests for the physically-justified non-idealities of A6.2 Sec. 6
(component tolerance, coupling calibration mismatch, DAC quantization,
initial-condition jitter) and their effect on the substrate -- item 10 of
A6.2 Sec. 9, "robustez ante perturbaciones"."""

from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as G
from oscnet.substrates.mapping import decode_physical, default_bank, run_physical_forward
from oscnet.substrates.noise import calibration_mismatch, component_tolerance, quantize


def test_component_tolerance_stays_within_declared_bound():
    rng = np.random.default_rng(0)
    nominal = np.full(10, 1e4)
    perturbed = component_tolerance(nominal, tolerance=0.05, rng=rng)
    assert np.all(np.abs(perturbed - nominal) <= nominal * 0.05 + 1e-9)


def test_calibration_mismatch_breaks_exact_symmetry():
    rng = np.random.default_rng(0)
    W = np.array([[0.0, 1.0], [1.0, 0.0]])
    W_mismatched = calibration_mismatch(W, mismatch=0.1, rng=rng)
    assert not np.allclose(W_mismatched, W_mismatched.T)
    assert np.all(np.abs(W_mismatched - W) <= 0.1 * np.abs(W) + 1e-12)


def test_quantize_limits_distinct_levels():
    W = np.linspace(-1, 1, 200)
    Wq = quantize(W, n_bits=4, w_max=1.0)
    n_levels = len(np.unique(Wq))
    assert n_levels <= 2**4 + 1


def test_frequency_dispersion_degrades_but_does_not_crash_classification():
    """Injecting realistic component-tolerance dispersion (R1) into an
    otherwise-working XOR substrate must not produce NaNs/crashes, and the
    resulting behaviour must remain a valid (finite, decodable) protophase
    pattern -- classification accuracy may drop, but the simulation itself
    must stay well-posed (Sec. 6, "no idealidades ... fisicamente
    justificadas", not simulator breakage)."""
    n_in, n_h, n_out = 2, 1, 1
    P = G.init_params(n_in, n_h, n_out, scale=0.9, seed=10)
    for _ in range(250):
        G.train_epoch(
            np.array([[0, 0], [0, 1], [1, 0], [1, 1]]) * np.pi,
            np.array([0, 1, 1, 0]),
            P, n_h=1, n_out=1, eta=0.6, beta=0.35,
            t_free=(0, 12), t_nudge=(0, 6), steps_free=80, steps_nudge=40,
        )
    rng = np.random.default_rng(1)
    params = default_bank(n_h + n_out)
    params.R = component_tolerance(params.R, tolerance=0.05, rng=rng)
    g0 = 0.05 / np.mean(params.R)

    for x1, x2 in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        out = run_physical_forward(np.array([x1 * np.pi, x2 * np.pi]), P, n_in, n_h, n_out, params=params, g0=g0, t_periods=30)
        assert np.isfinite(out["theta_h"]).all()
        assert np.isfinite(out["theta_o"]).all()
        pred = decode_physical(out["theta_o"])
        assert pred in (0, 1)
