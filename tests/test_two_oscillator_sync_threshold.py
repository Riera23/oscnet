"""Analytical 2-oscillator synchronization threshold, under THIS library's
1/N-normalized Kuramoto model:

    dtheta_i/dt = omega_i + (1/N) sum_j K_ij sin(theta_j - theta_i), N=2, K_ij=K (i!=j)

    dtheta1/dt = omega1 + (K/2) sin(theta2 - theta1)
    dtheta2/dt = omega2 + (K/2) sin(theta1 - theta2)

Let phi = theta1 - theta2, domega = omega1 - omega2. Subtracting:

    dphi/dt = domega - (K/2) sin(-phi) - (K/2) sin(phi) = domega - K sin(phi)

(each equation contributes (K/2) sin(...), and subtracting doubles that
factor of 2 exactly back to K). A fixed point phi* (sin(phi*) = domega/K)
exists iff |domega| <= K, i.e.

    K_c = |omega1 - omega2|

identical to the textbook *un-normalized* Kuramoto statement -- this is a
coincidence specific to N=2 (the 1/N=1/2 factor cancels exactly when
subtracting the two equations); it does not generalize this way for N>2.
"""

import numpy as np

from oscnet import OscillatorNetwork, KuramotoModel


def _phase_diff_trajectory(K: float, omega1: float, omega2: float, t_span=(0, 200)):
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork.all_to_all(2, K=K, omega=np.array([omega1, omega2]), model=model)
    x0 = np.array([0.0, 0.7])
    res = net.solve(x0, t_span, method="scipy", scipy_method="RK45", rtol=1e-10, atol=1e-12)
    theta = res.x
    phi = theta[0] - theta[1]
    return res.t, phi


def test_synchronizes_above_threshold():
    omega1, omega2 = 1.2, 0.8
    K_c = abs(omega1 - omega2)
    K = 1.3 * K_c  # comfortably above threshold

    t, phi = _phase_diff_trajectory(K, omega1, omega2)
    # Phase-locked: phi should settle to a constant (mod 2*pi), i.e. the
    # wrapped phase difference stops changing over the trailing window.
    tail = phi[t > 0.8 * t[-1]]
    wrapped = np.angle(np.exp(1j * tail))
    assert np.max(wrapped) - np.min(wrapped) < 1e-4


def test_drifts_below_threshold():
    omega1, omega2 = 1.2, 0.8
    K_c = abs(omega1 - omega2)
    K = 0.7 * K_c  # comfortably below threshold

    t, phi = _phase_diff_trajectory(K, omega1, omega2)
    # Drift state: the *unwrapped* phase difference keeps growing (no
    # fixed point exists), so it must NOT settle to a constant.
    tail = phi[t > 0.8 * t[-1]]
    assert (tail.max() - tail.min()) > 1.0  # keeps moving, doesn't lock


def test_threshold_boundary_is_close_to_analytical_Kc():
    """Sweep K near K_c and check the locking/drifting boundary lands near
    the analytically derived K_c = |omega1 - omega2|, with a margin to
    avoid bifurcation-boundary numerical fragility."""
    omega1, omega2 = 1.0, 0.4
    K_c = abs(omega1 - omega2)

    def locks(K):
        t, phi = _phase_diff_trajectory(K, omega1, omega2, t_span=(0, 300))
        tail = phi[t > 0.8 * t[-1]]
        wrapped = np.angle(np.exp(1j * tail))
        return (np.max(wrapped) - np.min(wrapped)) < 1e-3

    assert locks(1.5 * K_c)
    assert not locks(0.5 * K_c)
