"""Phase-locking detection and phase clustering.

Convergence criterion (explicit, per A2.2 requirement): the trajectory is
declared phase-locked once ``|dE/dt| < tol`` holds continuously for at
least ``sustained_window`` time units up to the end of the trajectory --
not just at a single instant (which could be a transient crossing).
"""

from __future__ import annotations

import numpy as np


def detect_phase_locking(
    dEdt: np.ndarray, t: np.ndarray, tol: float, sustained_window: float
) -> bool:
    """True iff ``|dEdt| < tol`` for the entire trailing time window of
    length ``sustained_window`` ending at ``t[-1]``.

    Requires at least one full window of samples within ``t``; returns
    False if the trajectory is shorter than ``sustained_window``.
    """
    t = np.asarray(t)
    if t[-1] - t[0] < sustained_window:
        return False
    cutoff = t[-1] - sustained_window
    mask = t >= cutoff
    return bool(np.all(np.abs(dEdt[mask]) < tol))


def detect_clusters(theta_traj: np.ndarray, angle_tol: float) -> np.ndarray:
    """Cluster oscillators by phase proximity at the final time point.

    Two oscillators are placed in the same cluster iff their final-time
    phases differ (mod 2*pi, wrapped to [-pi, pi]) by less than
    ``angle_tol``; clustering is transitive (union-find over the pairwise
    threshold graph), so this is a simple connected-components clustering,
    not a guarantee that every pair within a cluster is pairwise close for
    large ``angle_tol``.

    Returns
    -------
    ndarray of int, shape (N,)
        Cluster label per oscillator (labels are arbitrary small integers,
        not ordered by size or phase).
    """
    theta_final = theta_traj[:, -1]
    N = len(theta_final)
    parent = list(range(N))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    for i in range(N):
        for j in range(i + 1, N):
            diff = np.angle(np.exp(1j * (theta_final[i] - theta_final[j])))
            if abs(diff) < angle_tol:
                union(i, j)

    roots = [find(i) for i in range(N)]
    unique_roots = {r: k for k, r in enumerate(sorted(set(roots)))}
    return np.array([unique_roots[r] for r in roots])
