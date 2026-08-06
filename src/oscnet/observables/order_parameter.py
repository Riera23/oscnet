"""Kuramoto order parameter r(t), psi(t) -- pure functions on numpy arrays.

Deliberately decoupled from any integrator: these operate on a plain
``theta_traj`` array (shape ``(N, T)``), e.g. from ``SolveResult.unpack()``,
so they work identically regardless of which backend produced the
trajectory (report requirement: observables as pure functions on numpy
arrays, not tied to a specific integrator).
"""

from __future__ import annotations

import numpy as np


def order_parameter(theta_traj: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Kuramoto complex order parameter ``r * exp(i*psi) = (1/N) sum_j
    exp(i*theta_j)``, evaluated at every column (time point) of
    ``theta_traj`` (shape ``(N, T)``).

    Returns
    -------
    r : ndarray, shape (T,)
        Coherence, in [0, 1]. r=1 is full synchronization, r=0 is maximally
        incoherent.
    psi : ndarray, shape (T,)
        Mean phase, in (-pi, pi].
    """
    z = np.mean(np.exp(1j * theta_traj), axis=0)
    return np.abs(z), np.angle(z)
