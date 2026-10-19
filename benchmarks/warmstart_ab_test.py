"""A/B test: does warm-starting general_ep's free-phase relaxation from the
previous epoch's equilibrium (instead of the fixed offset every epoch)
change training speed or final accuracy?

EP assumes quasi-static weight updates between epochs, so the free
equilibrium should move only slightly epoch to epoch -- warm-starting could
in principle converge faster per relaxation (fewer effective RK4 steps
needed) without changing the trained result. This script measures whether
that is actually true, rather than assuming it.

Run: python benchmarks/warmstart_ab_test.py
"""

from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as ep

XOR_X = np.array([[0.0, 0.0], [0.0, np.pi], [np.pi, 0.0], [np.pi, np.pi]])
XOR_Y = np.array([0, 1, 1, 0])


def train_cold(n_in, n_h, n_out, X, y, seed, n_epochs, **kw):
    """Current behavior: free phase always starts from the fixed offset."""
    P = ep.init_params(n_in, n_h, n_out, seed=seed)
    accs = []
    for _ in range(n_epochs):
        acc, _ = ep.train_epoch(X, y, P, n_h, n_out, **kw)
        accs.append(acc)
    return P, np.array(accs)


def train_warm(n_in, n_h, n_out, X, y, seed, n_epochs, t_free=(0.0, 8.0), steps_free=60, **kw):
    """Warm-start variant: the free phase starts from the previous epoch's
    free equilibrium instead of the fixed offset, for every epoch after the
    first. Mirrors train_epoch's internals (not calling it) since train_epoch
    does not expose carrying theta_h0/theta_o0 across calls."""
    P = ep.init_params(n_in, n_h, n_out, seed=seed)
    accs = []
    theta_h0 = theta_o0 = None
    for _ in range(n_epochs):
        Y = ep.target_phase(y, n_out)
        theta_h_eq, theta_o_eq = ep.relax(
            X, P, n_h, n_out, t_span=t_free, n_steps=steps_free, theta_h0=theta_h0, theta_o0=theta_o0,
        )
        beta = kw.get("beta", 0.2)
        eta = kw.get("eta", 0.5)
        t_nudge = kw.get("t_nudge", (0.0, 4.0))
        steps_nudge = kw.get("steps_nudge", 30)
        theta_h_p, theta_o_p = ep.relax(
            X, P, n_h, n_out, t_span=t_nudge, n_steps=steps_nudge,
            beta=beta, y=Y, theta_h0=theta_h_eq, theta_o0=theta_o_eq,
        )
        theta_h_m, theta_o_m = ep.relax(
            X, P, n_h, n_out, t_span=t_nudge, n_steps=steps_nudge,
            beta=-beta, y=Y, theta_h0=theta_h_eq, theta_o0=theta_o_eq,
        )
        ep.ep_update(X, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P, eta, beta)
        pred = ep.decode(theta_o_eq)
        accs.append(float((pred == y).mean()))
        theta_h0, theta_o0 = theta_h_eq, theta_o_eq  # warm-start next epoch's free phase
    return P, np.array(accs)


def main() -> None:
    n_in, n_h, n_out = 2, 4, 1
    n_epochs = 150
    n_seeds = 10

    cold_final, warm_final = [], []
    cold_epochs_to_100, warm_epochs_to_100 = [], []
    for seed in range(n_seeds):
        _, accs_cold = train_cold(n_in, n_h, n_out, XOR_X, XOR_Y, seed, n_epochs)
        _, accs_warm = train_warm(n_in, n_h, n_out, XOR_X, XOR_Y, seed, n_epochs)
        cold_final.append(accs_cold[-1])
        warm_final.append(accs_warm[-1])
        hit_cold = np.argmax(accs_cold >= 1.0) if np.any(accs_cold >= 1.0) else n_epochs
        hit_warm = np.argmax(accs_warm >= 1.0) if np.any(accs_warm >= 1.0) else n_epochs
        cold_epochs_to_100.append(hit_cold)
        warm_epochs_to_100.append(hit_warm)

    print(f"seeds={n_seeds}, epochs={n_epochs}")
    print(f"cold: final acc mean={np.mean(cold_final):.3f}  epochs-to-100%-acc mean={np.mean(cold_epochs_to_100):.1f}")
    print(f"warm: final acc mean={np.mean(warm_final):.3f}  epochs-to-100%-acc mean={np.mean(warm_epochs_to_100):.1f}")


if __name__ == "__main__":
    main()
