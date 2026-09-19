"""End-to-end tests for A6.2's two experimental cases on the CMOS/RC
relaxation-oscillator substrate:

- Case A ("entrenamiento externo", Sec. 3): weights trained digitally by
  ``general_ep`` are loaded into the physical substrate and its
  classification accuracy is measured -- items 7 and 9 of A6.2 Sec. 9.
- Case B ("entrenamiento interno", Sec. 4): the free/nudged relaxations
  happen in the physical substrate itself; only the weight update is
  computed externally (the "algorithmic EP" A6.1's decision selects for
  A6.2) -- item 8 of A6.2 Sec. 9.

Both use the XOR task/hyperparameters already validated digitally in
``notebooks/xor_iris_mnist_ep.ipynb`` (n_h=1, n_out=1, eta=0.6, beta=0.35),
so any accuracy gap measured here is attributable to the physical substrate,
not to an unrelated training-hyperparameter choice.
"""

from __future__ import annotations

import numpy as np
import pytest

from oscnet.experiments import general_ep as G
from oscnet.substrates.mapping import (
    decode_physical,
    default_bank,
    physical_train_epoch,
    run_physical_forward,
)

X_XOR = np.array([[0, 0], [0, 1], [1, 0], [1, 1]]) * np.pi
Y_XOR = np.array([0, 1, 1, 0])


def _train_xor_digitally(seed: int = 10) -> dict:
    P = G.init_params(2, 1, 1, scale=0.9, seed=seed)
    for _ in range(250):
        G.train_epoch(
            X_XOR, Y_XOR, P, n_h=1, n_out=1, eta=0.6, beta=0.35,
            t_free=(0, 12), t_nudge=(0, 6), steps_free=80, steps_nudge=40,
        )
    return P


def test_digital_xor_reference_is_perfect():
    """Sanity check on the digital reference itself before blaming the
    substrate for any gap (seed=10 is a known-good XOR solution for these
    hyperparameters -- see notebook Sec. 3.x)."""
    P = _train_xor_digitally()
    acc, pred, _, _ = G.evaluate(X_XOR, Y_XOR, P, n_h=1, n_out=1)
    assert acc == 1.0


def _train_xor_digitally_wide(seed: int = 1, n_h: int = 3) -> dict:
    """A wider (n_h=3) digitally-trained XOR solution -- see A6.2 Sec. 7 for
    why the minimal n_h=1 network was abandoned for the physical experiment:
    with pulse-coupling (the corrected coupling mechanism, see
    ``cmos_relaxation.simulate_tripartite`` docstring) it never reaches a
    stable, non-degenerate lock, while n_h=3 does."""
    P = G.init_params(2, n_h, 1, scale=0.7, seed=seed)
    for _ in range(200):
        G.train_epoch(
            X_XOR, Y_XOR, P, n_h=n_h, n_out=1, eta=0.5, beta=0.3,
            t_free=(0, 10), t_nudge=(0, 5), steps_free=60, steps_nudge=30,
        )
    return P


def test_digital_wide_xor_reference_is_perfect():
    """Sanity check: seed=1 with n_h=3 is a known-good digital XOR solution
    (found by a small seed sweep), so any gap measured on the physical
    substrate in the next test is attributable to the substrate, not to an
    unconverged digital reference."""
    P = _train_xor_digitally_wide()
    acc, pred, _, _ = G.evaluate(X_XOR, Y_XOR, P, n_h=3, n_out=1)
    assert acc == 1.0


def test_case_a_external_training_locks_stably_but_only_partially_correct():
    """Case A (Sec. 3), corrected pulse-coupling model: externally-trained
    XOR weights (n_h=3, digitally perfect, see
    ``test_digital_wide_xor_reference_is_perfect``), loaded into the
    physical substrate, must reach a *stable* locked classification (same
    prediction regardless of how long the relaxation runs -- unlike the
    "dc" coupling mode, see A6.2 Sec. 7) even though that locked pattern is
    only partially correct (measured, not assumed, to track ``x1`` alone
    rather than full XOR -- the honest result of this activity's
    investigation, not a bug to hide)."""
    P = _train_xor_digitally_wide()
    n_h, n_out = 3, 1
    params = default_bank(n_h + n_out)
    g0 = 0.1 / params.R[0]

    preds_by_duration = []
    for t_periods in (15, 30, 45, 60):
        preds = []
        for x1, x2 in X_XOR:
            out = run_physical_forward(np.array([x1, x2]), P, 2, n_h, n_out, params=params, g0=g0, t_periods=t_periods)
            preds.append(decode_physical(out["theta_o"]))
        preds_by_duration.append(tuple(preds))

    assert len(set(preds_by_duration)) == 1, f"prediction is not stable across durations: {preds_by_duration}"
    preds = np.array(preds_by_duration[0])
    assert len(set(preds.tolist())) > 1, "degenerate: substrate ignores the inputs entirely"
    acc = float(np.mean(preds == Y_XOR))
    assert acc >= 0.5


def test_case_b_internal_training_reduces_cost():
    """Case B (Sec. 4): a handful of epochs of physically-relaxed
    free/nudged phases (externally-computed update) should reduce the
    training cost relative to the untrained initialization -- the physical
    substrate is actually driving learning, not just being loaded with a
    fixed answer."""
    n_in, n_h, n_out = 2, 1, 1
    P = G.init_params(n_in, n_h, n_out, scale=0.5, seed=2)
    params = default_bank(n_h + n_out)
    g0 = 0.1 / params.R[0]

    _, cost0 = physical_train_epoch(
        X_XOR, Y_XOR, P, n_in, n_h, n_out, params, g0, eta=0.6, beta=0.35,
        t_periods_free=15, t_periods_nudge=10,
    )
    costs = [cost0]
    for _ in range(5):
        _, cost = physical_train_epoch(
            X_XOR, Y_XOR, P, n_in, n_h, n_out, params, g0, eta=0.6, beta=0.35,
            t_periods_free=15, t_periods_nudge=10,
        )
        costs.append(cost)
    assert costs[-1] < costs[0]


@pytest.mark.parametrize("n_h,n_out", [(1, 1), (2, 1)])
def test_case_a_runs_for_more_than_one_network_size(n_h, n_out):
    """Compatibility with different network sizes (A6.2 Sec. 8), not just
    the minimal XOR case."""
    n_in = 2
    P = G.init_params(n_in, n_h, n_out, scale=0.5, seed=1)
    params = default_bank(n_h + n_out)
    out = run_physical_forward(
        np.array([0.0, np.pi]), P, n_in, n_h, n_out, params=params, g0=0.1 / params.R[0], t_periods=15
    )
    assert out["theta_h"].shape == (n_h,)
    assert out["theta_o"].shape == (n_out,)
