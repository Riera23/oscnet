"""Tests for the CMOS/RC relaxation-oscillator substrate (A6.2), selected in
A6.1 (Sec. "Seleccion de candidatos") as the primary experimental platform.

Covers items 1-6 of A6.2 Sec. 9: individual-oscillator correctness,
sustained oscillation, coupling behaviour, expected synchronization,
numerical stability, and abstract<->physical parameter correspondence.
"""

from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as G
from oscnet.substrates.cmos_relaxation import (
    RelaxationParams,
    protophase_from_flips,
    simulate_single,
    simulate_tripartite,
)
from oscnet.substrates.mapping import decode_physical, default_bank, run_physical_forward


def test_single_oscillator_matches_closed_form_period():
    params = RelaxationParams(R=1e4, C=1e-8, Vsat=5.0, beta_fb=0.5)
    T0 = params.natural_period[0]
    out = simulate_single(params, t_final=6 * T0)
    measured = np.diff(out["flip_times"][::2])
    assert measured.size >= 3
    assert np.allclose(measured, T0, rtol=1e-6)


def test_single_oscillator_sustains_oscillation_many_cycles():
    params = RelaxationParams(R=2e3, C=2e-9, Vsat=3.3, beta_fb=0.4)
    T0 = params.natural_period[0]
    out = simulate_single(params, t_final=50 * T0)
    assert out["flip_times"].size >= 90
    assert np.all(np.isfinite(out["V"]))
    assert np.max(np.abs(out["V"])) < params.Vsat + 1e-6


def test_comparator_delay_causes_overshoot_past_threshold():
    params = RelaxationParams(R=1e4, C=1e-8, Vsat=5.0, beta_fb=0.5)
    T0 = params.natural_period[0]
    delay = T0 * 0.02
    out = simulate_single(params, t_final=8 * T0, comparator_delay=delay)
    # with a finite comparator delay the capacitor keeps charging past the
    # nominal threshold before the flip is recorded, so voltages beyond the
    # nominal Vth must appear (a real, physically-caused non-ideality).
    assert np.max(np.abs(out["V"])) > params.Vth[0] * 1.001


def test_protophase_from_flips_is_periodic_ramp():
    flips = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    theta_mid = protophase_from_flips([flips], t_query=2.5)
    assert np.isclose(theta_mid[0], np.pi, atol=1e-6)
    theta_start = protophase_from_flips([flips], t_query=3.0)
    assert np.isclose(theta_start[0], 0.0, atol=1e-6) or np.isclose(theta_start[0], 2 * np.pi, atol=1e-6)


def test_coupled_pair_locks_for_strong_symmetric_coupling():
    """Two identical, zero-detuning oscillators under strong coupling settle
    into a stable, reproducible relative phase regardless of how long they
    are allowed to run (a minimal in-silico analogue of R4, "sincronizacion
    esperada"). At zero/weak coupling the (near-zero) initial-condition phase
    offset is likewise stable, since nothing perturbs it."""
    n_h, n_out = 1, 1
    params = default_bank(n_h + n_out)
    theta_in = np.array([0.0])

    for w, tol in ((0.0, 0.05), (5.0, 0.05)):
        P = G.init_params(1, n_h, n_out, scale=0.0, seed=0)
        P["W_ho"][0, 0] = w
        thetas = []
        for t_periods in (20, 30, 40):
            out = run_physical_forward(
                theta_in, P, 1, n_h, n_out, params=params, g0=0.1 / params.R[0], t_periods=t_periods
            )
            thetas.append(np.angle(np.exp(1j * (out["theta_h"][0] - out["theta_o"][0]))))
        # circular dispersion: mean resultant length of exp(i*theta) is 1
        # for a perfectly stable phase and < 1 as it disperses -- avoids the
        # +-pi branch-cut artifact of a plain np.std on wrapped angles.
        R_bar = np.abs(np.mean(np.exp(1j * np.array(thetas))))
        assert R_bar > 1 - tol, f"unstable locked phase at w={w}: {thetas} (R_bar={R_bar})"


def test_coupling_strength_changes_the_dynamics():
    """Coupling must actually influence the physical dynamics -- guards
    against a silently-ignored coupling term (R3, 'comportamiento del
    acoplamiento'): turning on a moderate coupling measurably shifts the
    relative phase away from the uncoupled baseline."""
    n_h, n_out = 1, 1
    params = default_bank(n_h + n_out)
    theta_in = np.array([0.0])

    P_zero = G.init_params(1, n_h, n_out, scale=0.0, seed=0)
    P_zero["W_ho"][0, 0] = 0.0
    P_on = G.init_params(1, n_h, n_out, scale=0.0, seed=0)
    P_on["W_ho"][0, 0] = 0.5

    out_zero = run_physical_forward(theta_in, P_zero, 1, n_h, n_out, params=params, g0=0.1 / params.R[0], t_periods=25)
    out_on = run_physical_forward(theta_in, P_on, 1, n_h, n_out, params=params, g0=0.1 / params.R[0], t_periods=25)
    diff_zero = np.angle(np.exp(1j * (out_zero["theta_h"][0] - out_zero["theta_o"][0])))
    diff_on = np.angle(np.exp(1j * (out_on["theta_h"][0] - out_on["theta_o"][0])))
    assert abs(np.angle(np.exp(1j * (diff_on - diff_zero)))) > 0.2


def test_simulation_is_numerically_stable_no_nan_no_blowup():
    n_in, n_h, n_out = 2, 1, 1
    params = default_bank(n_h + n_out)
    P = G.init_params(n_in, n_h, n_out, scale=1.5, seed=3)
    for x1 in (0, 1):
        for x2 in (0, 1):
            theta_in = np.array([np.pi * x1, np.pi * x2])
            out = run_physical_forward(theta_in, P, n_in, n_h, n_out, params=params, g0=0.15 / params.R[0], t_periods=15)
            assert np.all(np.isfinite(out["t"]))
            assert np.all(np.isfinite(out["theta_h"]))
            assert np.all(np.isfinite(out["theta_o"]))


def test_decode_physical_matches_general_ep_readout_rule():
    theta_o_class0 = np.array([0.1])
    theta_o_class1 = np.array([np.pi - 0.1])
    assert decode_physical(theta_o_class0) == 0
    assert decode_physical(theta_o_class1) == 1


def test_scales_to_larger_network_without_error():
    """The substrate simulator is not hard-coded to a single network size
    (A6.2 Sec. 8, 'compatible con distintos tamanos de red')."""
    n_in, n_h, n_out = 4, 3, 2
    params = default_bank(n_h + n_out)
    P = G.init_params(n_in, n_h, n_out, scale=0.5, seed=1)
    theta_in = np.array([0.0, np.pi, 0.0, np.pi])
    out = simulate_tripartite(params, n_in, n_h, n_out, theta_in, P, t_final=15 * float(np.mean(params.natural_period)), g0=0.1 / params.R[0])
    assert out["theta_h"].shape == (n_h,)
    assert out["theta_o"].shape == (n_out,)
