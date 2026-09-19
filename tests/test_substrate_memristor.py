"""Tests for the memristive coupling element (A6.1 Sec. "Seleccion de
candidatos": exploration line for physically-local weight updates), and for
the parameter serialization gap-fill (``io_params``) used to separate
external digital training from physical-substrate loading (A6.2 Sec. 3)."""

from __future__ import annotations

import numpy as np

from oscnet.substrates.io_params import load_params, save_params
from oscnet.substrates.memristor import (
    MemristorParams,
    apply_pulse,
    conductance,
    ep_pulse_update,
    resistance,
    step,
)


def test_resistance_bounds_at_state_extremes():
    p = MemristorParams()
    assert np.isclose(resistance(1.0, p), p.Ron)
    assert np.isclose(resistance(0.0, p), p.Roff)
    assert p.Ron < resistance(0.5, p) < p.Roff


def test_positive_current_increases_conductance_state():
    p = MemristorParams()
    x0 = 0.3
    x1 = apply_pulse(x0, current=1e-4, duration=1e-6, params=p)
    assert x1 > x0
    assert conductance(x1, p) > conductance(x0, p)


def test_negative_current_decreases_conductance_state():
    p = MemristorParams()
    x0 = 0.7
    x1 = apply_pulse(x0, current=-1e-4, duration=1e-6, params=p)
    assert x1 < x0


def test_state_stays_within_physical_bounds():
    p = MemristorParams()
    x = 0.95
    for _ in range(50):
        x = step(x, current=5e-3, dt=1e-6, params=p)
        assert 0.0 <= x <= 1.0


def test_ep_pulse_update_sign_follows_cos_difference_sign():
    """The physically-applied update must have the same sign as the
    software EP rule ``cos(diff_+) - cos(diff_-)`` (A6.2 Sec. 4, the
    'physically local' bounded version of the EP update)."""
    p = MemristorParams()
    x0 = 0.5
    x_pos = ep_pulse_update(x0, cos_diff_plus=0.8, cos_diff_minus=0.2, eta_current=1e-4, beta=0.3, pulse_duration=1e-6, params=p)
    x_neg = ep_pulse_update(x0, cos_diff_plus=0.2, cos_diff_minus=0.8, eta_current=1e-4, beta=0.3, pulse_duration=1e-6, params=p)
    assert x_pos > x0 > x_neg


def test_params_roundtrip(tmp_path):
    P = {
        "W_ih": np.array([[0.1, -0.2], [0.3, 0.4]]),
        "b_h": np.array([0.5, -0.5]),
    }
    path = tmp_path / "params.npz"
    save_params(P, str(path))
    P2 = load_params(str(path))
    assert set(P2.keys()) == set(P.keys())
    for k in P:
        assert np.allclose(P[k], P2[k])
