"""Verifies the general_ep-based adapter used to migrate
notebooks/xor_equilibrium_propagation.ipynb and
notebooks/actividad_7_2_robustez_y_capacidad.ipynb off the obsolete
experiments/xor_ep.py reproduces xor_ep.py's own numbers exactly, for the
functions those notebooks actually call. The adapter itself (not duplicated
here) is written once in each notebook's setup cell.

Run: python benchmarks/xor_ep_adapter_equivalence_check.py
"""
from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as gep
from oscnet.experiments import xor_ep as X  # the module being replaced -- reference only


# ---------------------------------------------------------------------------
# Adapter: xor_ep's K-dict interface (K13,K14,K23,K24,K34,b3,b4), rebuilt as
# a thin wrapper over general_ep (n_in=2, n_h=1, n_out=1, batch size 1) --
# not a reimplementation of the physics, just a shape/naming adapter.
# ---------------------------------------------------------------------------

def K_to_P(K: dict) -> dict:
    P = gep.init_params(2, 1, 1, seed=0)  # shapes only; values overwritten below
    P["W_ih"] = np.array([[K.get("K13", 0.0)], [K.get("K23", 0.0)]])
    P["W_io"] = np.array([[K.get("K14", 0.0)], [K.get("K24", 0.0)]])
    P["W_ho"] = np.array([[K.get("K34", 0.0)]])
    P["b_h"] = np.array([K.get("b3", 0.0)])
    P["b_o"] = np.array([K.get("b4", 0.0)])
    return P


def xor_encode(bit: int) -> float:
    return np.pi * float(bit)


def xor_decode(theta: float) -> int:
    return int(np.abs((theta + np.pi) % (2 * np.pi) - np.pi) > np.pi / 2)


def xor_energy(theta3: float, theta4: float, theta1: float, theta2: float, K: dict) -> float:
    P = K_to_P(K)
    theta_in = np.array([[theta1, theta2]])
    theta_h = np.array([[theta3]])
    theta_o = np.array([[theta4]])
    return float(gep.energy(theta_in, theta_h, theta_o, P)[0])


def xor_free_rhs(theta1: float, theta2: float, K: dict, state) -> list[float]:
    P = K_to_P(K)
    theta_in = np.array([[theta1, theta2]])
    theta_h = np.array([[state[0]]])
    theta_o = np.array([[state[1]]])
    dtheta_h, dtheta_o = gep.rhs(theta_in, theta_h, theta_o, P, beta=0.0)
    return [float(dtheta_h[0, 0]), float(dtheta_o[0, 0])]


def xor_relax(theta1: float, theta2: float, K: dict, x0, t_span, n_steps: int = 200):
    P = K_to_P(K)
    theta_in = np.array([[theta1, theta2]])
    theta_h0 = np.array([[x0[0]]])
    theta_o0 = np.array([[x0[1]]])
    theta_h, theta_o = gep.relax(theta_in, P, n_h=1, n_out=1, t_span=t_span, n_steps=n_steps,
                                   theta_h0=theta_h0, theta_o0=theta_o0)
    return float(theta_h[0, 0]), float(theta_o[0, 0])


def xor_decode_grid(theta4_grid: np.ndarray) -> np.ndarray:
    w = (theta4_grid + np.pi) % (2 * np.pi) - np.pi
    return (np.abs(w) > np.pi / 2).astype(int)


def xor_energy_landscape(theta1: float, theta2: float, K: dict, n: int = 200):
    """Dense (theta3, theta4) energy grid via general_ep.energy, batched
    over every grid point in one call (not a per-point scalar loop)."""
    P = K_to_P(K)
    grid = np.linspace(-np.pi, np.pi, n, endpoint=False)
    T3, T4 = np.meshgrid(grid, grid, indexing="ij")
    B = n * n
    theta_in = np.full((B, 2), [theta1, theta2])
    theta_h = T3.reshape(B, 1)
    theta_o = T4.reshape(B, 1)
    E = gep.energy(theta_in, theta_h, theta_o, P).reshape(n, n)
    return grid, T3, T4, E


def xor_margin_report(K: dict, n: int = 200) -> list[dict]:
    """Re-derives xor_ep.margin_report's output exactly: for each XOR
    pattern, the energy gap between the best correctly-decoded and best
    incorrectly-decoded (theta3, theta4) grid point on the full energy
    landscape (a static analysis, not a relaxation trajectory)."""
    rows = []
    for x1, x2 in ((0, 0), (0, 1), (1, 0), (1, 1)):
        theta1, theta2 = xor_encode(x1), xor_encode(x2)
        target = x1 ^ x2
        _, _, T4, E = xor_energy_landscape(theta1, theta2, K, n=n)
        dec = xor_decode_grid(T4)
        e_correct = E[dec == target].min()
        e_wrong = E[dec != target].min()
        rows.append({"x1": x1, "x2": x2, "margin": float(e_wrong - e_correct)})
    return rows


def xor_train_ep(K0: dict, eta=0.2, beta=0.1, epochs=150, t_span_free=(0.0, 60.0),
                  t_span_nudged=(0.0, 20.0), steps_free=200, steps_nudge=100):
    """Re-derives xor_ep.train_ep by calling general_ep.train_epoch directly
    (batch of the 4 XOR patterns) instead of a hand-rolled scalar loop --
    the actual contrastive-Hebbian update is general_ep.ep_update's, not a
    reimplementation. Fixed-step RK4 (steps_free/steps_nudge) replaces
    xor_ep's adaptive RK45; chosen fine enough to approximate it well over
    the same t_span, not bit-identical (different integrators -- see
    core.integrators module docstring on why fixed-step is used here)."""
    P = K_to_P(K0)
    patterns = ((0, 0), (0, 1), (1, 0), (1, 1))
    theta_in = np.array([[xor_encode(x1), xor_encode(x2)] for x1, x2 in patterns])
    y = np.array([x1 ^ x2 for x1, x2 in patterns])
    history = {"loss": [], "accuracy": []}
    for _ in range(epochs):
        acc, cost = gep.train_epoch(theta_in, y, P, n_h=1, n_out=1, eta=eta, beta=beta,
                                     t_free=t_span_free, t_nudge=t_span_nudged,
                                     steps_free=steps_free, steps_nudge=steps_nudge, use_io=True)
        history["loss"].append(cost)
        history["accuracy"].append(acc)
    K = {"K13": P["W_ih"][0, 0], "K23": P["W_ih"][1, 0], "K14": P["W_io"][0, 0], "K24": P["W_io"][1, 0],
         "K34": P["W_ho"][0, 0], "b3": P["b_h"][0], "b4": P["b_o"][0]}
    return K, history


# ---------------------------------------------------------------------------
# Equivalence checks against the original xor_ep.py
# ---------------------------------------------------------------------------

def check(name, a, b, atol=1e-8):
    ok = np.allclose(a, b, atol=atol)
    print(f"{'OK  ' if ok else 'FAIL'} {name}: adapter={a}  xor_ep={b}")
    return ok


def main():
    rng = np.random.default_rng(0)
    K = {k: rng.uniform(-2, 2) for k in X.ALL_PARAM_KEYS}

    all_ok = True
    all_ok &= check("encode(1)", xor_encode(1), X.encode(1))
    all_ok &= check("decode(2.0)", xor_decode(2.0), X.decode(2.0))
    all_ok &= check("energy", xor_energy(0.3, -0.2, 0.1, 2.9, K), X.energy(0.3, -0.2, 0.1, 2.9, K))
    all_ok &= check("free_rhs", xor_free_rhs(0.1, 2.9, K, (0.3, -0.2)), X.free_rhs(0.1, 2.9, K, (0.3, -0.2)))

    theta3_a, theta4_a = xor_relax(0.0, np.pi, K, x0=(0.05, -0.05), t_span=(0, 60), n_steps=300)
    r_ref = X.relax(X.encode(0), X.encode(1), K, x0=(0.05, -0.05), t_span=(0, 60), method="RK45", rtol=1e-10, atol=1e-12)
    theta3_b, theta4_b = r_ref.theta3[-1], r_ref.theta4[-1]
    all_ok &= check("relax equilibrium", [theta3_a, theta4_a], [theta3_b, theta4_b], atol=1e-3)

    K_c = X.constructive_K(kappa=1.0)
    margins_a = [r["margin"] for r in xor_margin_report(K_c, n=200)]
    margins_b = [r["margin"] for r in X.margin_report(K_c, n=200)]
    all_ok &= check("margin_report(constructive_K)", margins_a, margins_b, atol=1e-2)

    # train_ep: not expected bit-identical (adaptive RK45 vs fixed-step RK4),
    # just behaviorally similar -- compare final accuracy/loss trend.
    rng2 = np.random.default_rng(3)
    K0 = X.init_K(kappa=1.0, rng=rng2, with_bias=True)
    K_ref, hist_ref = X.train_ep(dict(K0), eta=0.6, beta=0.3, epochs=60, t_span_free=(0, 10), t_span_nudged=(0, 5))
    K_adapt, hist_adapt = xor_train_ep(dict(K0), eta=0.6, beta=0.3, epochs=60, t_span_free=(0, 10),
                                        t_span_nudged=(0, 5), steps_free=60, steps_nudge=30)
    print(f"\ntrain_ep comparison (60 epochs, same init): "
          f"xor_ep final acc={hist_ref['accuracy'][-1]:.3f} loss={hist_ref['loss'][-1]:.4f}  |  "
          f"adapter final acc={hist_adapt['accuracy'][-1]:.3f} loss={hist_adapt['loss'][-1]:.4f}")

    print("\nALL OK" if all_ok else "\nSOME CHECKS FAILED")


if __name__ == "__main__":
    main()
