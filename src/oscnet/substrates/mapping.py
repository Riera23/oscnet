"""Mapping between the abstract EP parameters of ``oscnet.experiments.general_ep``
(``W_ih, W_ho, W_io, b_h, b_o``) and the physical CMOS/RC relaxation-oscillator
substrate of ``oscnet.substrates.cmos_relaxation``, and the numerical checks
used to establish (or bound) the correspondence

    modelo fisico  <->  modelo dinamico reducido  <->  modelo de Kuramoto/EP

required by A6.2 Sec. 2. The three levels do *not* coincide exactly: the
relaxation oscillator's phase-response is not sinusoidal, so a network of
physical oscillators governed by the abstract ``W`` does not, in general,
lock to exactly the same relative-phase pattern as the gradient-flow
equilibrium of ``general_ep.relax``. This module makes the mismatch
measurable rather than assuming it away (A6.2 Sec. 7, "Validacion").
"""

from __future__ import annotations

import numpy as np

from oscnet.substrates.cmos_relaxation import RelaxationParams, simulate_tripartite


def default_bank(n_free: int, R0: float = 1.0e4, C0: float = 1.0e-8, Vsat: float = 5.0, beta_fb: float = 0.5) -> RelaxationParams:
    """A bank of ``n_free`` nominally-identical oscillators (ideal, no
    dispersion) -- the baseline before any non-ideality (Sec. 6) is added."""
    return RelaxationParams(R=np.full(n_free, R0), C=np.full(n_free, C0), Vsat=Vsat, beta_fb=beta_fb)


def run_physical_forward(
    theta_in: np.ndarray,
    P: dict,
    n_in: int,
    n_h: int,
    n_out: int,
    params: RelaxationParams | None = None,
    g0: float = 1.0,
    t_periods: float = 40.0,
    comparator_delay: float = 0.0,
) -> dict:
    """Load externally-trained weights ``P`` into the physical substrate and
    relax it (A6.2 Sec. 3, "Caso experimental A"): the "training" step is
    entirely digital (``general_ep.train_epoch``); this function only
    exercises the physical *inference* dynamics with those weights.

    ``t_periods`` sets the simulated duration as a multiple of the bank's
    natural period, so the network has time to lock (or fail to lock)
    regardless of the absolute RC time constant chosen.
    """
    if params is None:
        params = default_bank(n_h + n_out)
    t_final = t_periods * float(np.mean(params.natural_period))
    out = simulate_tripartite(
        params, n_in, n_h, n_out, theta_in, P, t_final, g0=g0, comparator_delay=comparator_delay
    )
    return out


def decode_physical(theta_o: np.ndarray) -> int:
    """Same readout rule as ``general_ep.decode`` (A3.1 absolute rule /
    A4.1-A4.2 argmax-cos rule), applied to a single sample's measured
    physical output protophases."""
    if theta_o.shape[0] == 1:
        return int(np.cos(theta_o[0]) < 0)
    return int(np.argmax(np.cos(theta_o)))


def locking_error(theta_physical: np.ndarray, theta_abstract: np.ndarray) -> float:
    """Circular RMS error between the physical protophase pattern and the
    abstract equilibrium phase pattern (relative phases, both wrapped to
    ``(-pi, pi]``) -- the quantitative gap between the "modelo fisico
    simulado" and the "modelo ideal" columns of A6.2 Sec. 7."""
    diff = np.angle(np.exp(1j * (theta_physical - theta_abstract)))
    return float(np.sqrt(np.mean(diff**2)))


def _relax_physical_one(
    theta_in: np.ndarray,
    P: dict,
    n_in: int,
    n_h: int,
    n_out: int,
    params: RelaxationParams,
    g0: float,
    t_final: float,
    beta: float = 0.0,
    y: np.ndarray | None = None,
    comparator_delay: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """One physical relaxation of a single sample, free (``beta=0``) or
    nudged. The nudge toward target phases ``y`` (one per output) is
    realized exactly as ``general_ep``'s ``-beta*sin(theta_o - y)`` term is
    realized everywhere else in this module: as an ordinary clamped input,
    coupled only to the corresponding output oscillator with weight
    ``beta`` -- i.e. a physical reference square wave at phase ``y[k]``
    injected through the *same* current-DAC coupling cell used for every
    other link, not a separate mechanism (A6.2 Sec. 4)."""
    if beta == 0.0 or y is None:
        theta_in_ext, P_ext, n_in_ext = theta_in, P, n_in
    else:
        n_in_ext = n_in + n_out
        theta_in_ext = np.concatenate([theta_in, y])
        W_io = P.get("W_io", np.zeros((n_in, n_out)))
        P_ext = dict(P)
        P_ext["W_ih"] = np.vstack([P["W_ih"], np.zeros((n_out, n_h))])
        P_ext["W_io"] = np.vstack([W_io, beta * np.eye(n_out)])
    out = simulate_tripartite(
        params, n_in_ext, n_h, n_out, theta_in_ext, P_ext, t_final, g0=g0, comparator_delay=comparator_delay
    )
    return out["theta_h"], out["theta_o"]


def physical_train_epoch(
    X: np.ndarray,
    y_labels: np.ndarray,
    P: dict,
    n_in: int,
    n_h: int,
    n_out: int,
    params: RelaxationParams,
    g0: float,
    eta: float = 0.5,
    beta: float = 0.3,
    t_periods_free: float = 25.0,
    t_periods_nudge: float = 15.0,
) -> tuple[float, float]:
    """A6.2 Sec. 4 "Caso experimental B" (algorithmic EP, A6.1's decision for
    A6.2): for every sample, relax the *physical* substrate at the free and
    the two nudged (+-beta) equilibria -- there is no batched/vectorized
    physical relaxation, each sample is a genuinely separate physical run,
    which is why this loop is a Python ``for`` over samples rather than the
    array-batched ``general_ep.train_epoch`` -- then hand the *measured*
    physical protophases to the exact same digital
    ``general_ep.ep_update``/``target_phase``/``decode`` used for the
    abstract network, so the only physical component of the learning rule is
    the two relaxations; the weight update itself is computed externally, as
    A6.1's decision for A6.2 explicitly specifies ("una aproximacion
    algoritmica de EP")."""
    from oscnet.experiments import general_ep as G

    t_free = t_periods_free * float(np.mean(params.natural_period))
    t_nudge = t_periods_nudge * float(np.mean(params.natural_period))

    B = len(y_labels)
    Y = G.target_phase(y_labels, n_out)
    theta_h0 = np.zeros((B, n_h))
    theta_o0 = np.zeros((B, n_out))
    theta_h_p = np.zeros((B, n_h))
    theta_o_p = np.zeros((B, n_out))
    theta_h_m = np.zeros((B, n_h))
    theta_o_m = np.zeros((B, n_out))

    for b in range(B):
        theta_h0[b], theta_o0[b] = _relax_physical_one(X[b], P, n_in, n_h, n_out, params, g0, t_free)
        theta_h_p[b], theta_o_p[b] = _relax_physical_one(
            X[b], P, n_in, n_h, n_out, params, g0, t_nudge, beta=beta, y=Y[b]
        )
        theta_h_m[b], theta_o_m[b] = _relax_physical_one(
            X[b], P, n_in, n_h, n_out, params, g0, t_nudge, beta=-beta, y=Y[b]
        )

    G.ep_update(X, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P, eta, beta)

    pred = G.decode(theta_o0)
    acc = float(np.mean(pred == y_labels))
    cost = float(np.mean(np.sum(1 - np.cos(theta_o0 - Y), axis=1)))
    return acc, cost
