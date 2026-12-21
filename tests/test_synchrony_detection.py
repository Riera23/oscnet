import numpy as np

from oscnet.observables.synchrony import detect_phase_locking, detect_clusters


def test_detect_phase_locking_true_when_sustained_below_tol():
    t = np.linspace(0, 20, 2000)
    dEdt = np.where(t < 10, -0.5 * np.exp(-t), 1e-8 * np.sin(t))  # settles near 0 after t~10
    assert detect_phase_locking(dEdt, t, tol=1e-4, sustained_window=5.0)


def test_detect_phase_locking_false_when_never_settles():
    t = np.linspace(0, 20, 2000)
    dEdt = 0.1 * np.sin(t)  # never decays below tol
    assert not detect_phase_locking(dEdt, t, tol=1e-4, sustained_window=5.0)


def test_detect_phase_locking_false_when_trajectory_shorter_than_window():
    t = np.linspace(0, 2, 100)
    dEdt = np.zeros_like(t)
    assert not detect_phase_locking(dEdt, t, tol=1e-4, sustained_window=5.0)


def test_detect_clusters_groups_close_phases():
    # Two clusters: {0,1} near phase 0, {2,3} near phase pi.
    theta_final = np.array([0.01, -0.02, np.pi + 0.01, np.pi - 0.02])
    theta_traj = theta_final.reshape(-1, 1)
    labels = detect_clusters(theta_traj, angle_tol=0.1)
    assert labels[0] == labels[1]
    assert labels[2] == labels[3]
    assert labels[0] != labels[2]


def test_detect_clusters_all_separate_when_tol_tiny():
    theta_final = np.array([0.0, 0.5, 1.0, 1.5])
    theta_traj = theta_final.reshape(-1, 1)
    labels = detect_clusters(theta_traj, angle_tol=1e-6)
    assert len(set(labels)) == 4
