"""Memristive coupling element (A6.1 Sec. "Seleccion de candidatos": "linea
de exploracion" for physical learning, distinct from and secondary to the
CMOS/RC oscillator platform).

Model: Strukov et al. (2008) linear ion-drift memristor with a Joglekar
window function to keep the state variable inside its physical bounds
(the standard, textbook memristor model -- not invented for this project).
State ``x in [0, 1]`` is the normalized width of the doped region;
resistance interpolates linearly between ``Ron`` (x=1) and ``Roff`` (x=0):

    R(x)    = Ron*x + Roff*(1-x)
    dx/dt   = (mu_v*Ron/D^2) * i(t) * f(x),   f(x) = 1 - (2x-1)^(2p)   (Joglekar)

This module is used only as a *single programmable link* added to the
CMOS/RC network (A6.2 Sec. "Caso experimental B", memristor branch), to
evaluate -- in a bounded, honest way -- whether the EP weight-update signal
can be realized as a physical voltage/current pulse applied directly to a
memristor's own state, rather than as an external digital rewrite of a
current-DAC register. This is *not* a claim that a full memristor-coupled
network implements Equilibrium Propagation; see A6.2 Sec. 4 for the
explicit distinction between "EP matematico", "EP simulado" and "EP
implementable fisicamente".
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class MemristorParams:
    Ron: float = 100.0
    Roff: float = 16_000.0
    D: float = 10e-9
    mu_v: float = 1e-14
    p: int = 1


def window(x: np.ndarray, p: int) -> np.ndarray:
    x = np.clip(x, 0.0, 1.0)
    return 1.0 - (2.0 * x - 1.0) ** (2 * p)


def resistance(x: float, params: MemristorParams) -> float:
    x = float(np.clip(x, 0.0, 1.0))
    return params.Ron * x + params.Roff * (1.0 - x)


def conductance(x: float, params: MemristorParams) -> float:
    return 1.0 / resistance(x, params)


def step(x: float, current: float, dt: float, params: MemristorParams) -> float:
    """One explicit-Euler update of the ion-drift state under a constant
    applied current ``current`` (amps) held for ``dt`` seconds."""
    dxdt = (params.mu_v * params.Ron / params.D**2) * current * window(np.array(x), params.p)
    return float(np.clip(x + dt * dxdt, 0.0, 1.0))


def apply_pulse(x0: float, current: float, duration: float, params: MemristorParams, n_steps: int = 50) -> float:
    """Integrate ``step`` over ``duration`` seconds at constant ``current``."""
    x = x0
    dt = duration / n_steps
    for _ in range(n_steps):
        x = step(x, current, dt, params)
    return x


def ep_pulse_update(
    x0: float,
    cos_diff_plus: float,
    cos_diff_minus: float,
    eta_current: float,
    beta: float,
    pulse_duration: float,
    params: MemristorParams,
) -> float:
    """Apply the EP two-phase weight-update signal directly as a current
    pulse on the memristor's own state, in place of an externally-computed
    digital weight write.

    The abstract update (``general_ep.ep_update``) is
    ``Delta_lambda = (eta / 2*beta) * (cos(diff_+) - cos(diff_-))``; here the
    same scalar signal is converted to a physical current
    ``i = eta_current * (cos(diff_+) - cos(diff_-)) / (2*beta)`` and applied
    as a constant pulse of ``pulse_duration`` seconds, i.e. the *sign and
    relative magnitude* of the update come from the two physical relaxations
    (free/nudged) exactly as EP requires, while ``eta_current`` is the one
    externally-set gain (bench current-source scale) -- the minimal
    "physically local" version of the rule that this substrate can support,
    per the honest, bounded scope declared in A6.1's decision for the
    memristor line."""
    current = eta_current * (cos_diff_plus - cos_diff_minus) / (2.0 * beta)
    return apply_pulse(x0, current, pulse_duration, params)
