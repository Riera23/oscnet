"""A6.2 demonstration script: trains the XOR network digitally (A3.1
architecture via ``general_ep``, same hyperparameters validated in
``notebooks/xor_iris_mnist_ep.ipynb``), then runs both experimental cases on
the CMOS/RC relaxation-oscillator substrate selected in A6.1:

    Case A (Sec. 3): load the externally-trained weights into the physical
    substrate and measure classification accuracy.
    Case B (Sec. 4): train "internally" -- free/nudged relaxations happen in
    the physical substrate, the weight update is computed externally
    ("algorithmic EP", A6.1's decision for A6.2).

Also reproduces the diagnostic that drove the coupling-mechanism redesign
documented in A6.2 Sec. 7 (``coupling_mode="dc"`` vs ``"pulse"``): a
sustained coupling current shifts each free oscillator's own natural period
by an amount that scales with the trained weight/bias magnitude, which for
unbounded EP weights produces a frequency detuning between hidden and output
oscillators far beyond what any coupling strength can lock (Adler's
condition) without saturating the node and destroying the oscillation
itself. Pulse-coupling (kicks delivered only at the partner's switching
instants, current chapter's default) removes this failure mode for every
*oscillating* link; only the bias term (coupling to the never-toggling
ground reference) remains a genuine, smaller residual source of detuning.

Run with ``python examples/substrate_cmos_relaxation_experiment.py``.
"""

from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as G
from oscnet.substrates.cmos_relaxation import simulate_tripartite
from oscnet.substrates.io_params import save_params
from oscnet.substrates.mapping import (
    decode_physical,
    default_bank,
    physical_train_epoch,
    run_physical_forward,
)

X_XOR = np.array([[0, 0], [0, 1], [1, 0], [1, 1]]) * np.pi
Y_XOR = np.array([0, 1, 1, 0])


def diagnostic_detuning(P: dict, n_in: int, n_h: int, n_out: int, params, g0: float, coupling_mode: str) -> None:
    """Measures the free-running period of the hidden and output banks in
    isolation from each other (``W_ho`` zeroed), under their own trained
    bias/input coupling -- the diagnostic that revealed the "dc" mode's
    fatal detuning (A6.2 Sec. 7)."""
    T0 = float(np.mean(params.natural_period))
    theta_in = np.zeros(n_in)
    P_iso = dict(P)
    P_iso["W_ho"] = np.zeros_like(P["W_ho"])
    out = simulate_tripartite(params, n_in, n_h, n_out, theta_in, P_iso, t_final=60 * T0, g0=g0, coupling_mode=coupling_mode)
    flips_h = [t for t, idx, s in out["flip_log"] if idx < n_h and s > 0]
    flips_o = [t for t, idx, s in out["flip_log"] if idx >= n_h and s > 0]
    T_h = float(np.mean(np.diff(sorted(flips_h)))) if len(flips_h) > 1 else float("nan")
    T_o = float(np.mean(np.diff(sorted(flips_o)))) if len(flips_o) > 1 else float("nan")
    print(f"  [{coupling_mode:5s}] T0={T0:.3e}  T_h={T_h:.3e}  T_o={T_o:.3e}  detuning=(T_h-T_o)/T0={100*(T_h-T_o)/T0:.1f}%")


def case_a_external_training() -> None:
    print("=== Caso A: entrenamiento externo (n_h=3, pulse-coupling) ===")
    n_in, n_h, n_out = 2, 3, 1
    P = G.init_params(n_in, n_h, n_out, scale=0.7, seed=1)
    for _ in range(200):
        G.train_epoch(
            X_XOR, Y_XOR, P, n_h=n_h, n_out=n_out, eta=0.5, beta=0.3,
            t_free=(0, 10), t_nudge=(0, 5), steps_free=60, steps_nudge=30,
        )
    acc_abs, pred_abs, _, _ = G.evaluate(X_XOR, Y_XOR, P, n_h=n_h, n_out=n_out)
    print(f"accuracy abstracta (digital): {acc_abs:.2f}  pred={pred_abs}")
    save_params(P, "xor_trained_params.npz")

    params = default_bank(n_h + n_out)
    print("Diagnostico de detuning (H y O desacoplados entre si, con su propio sesgo/entrada):")
    g0_ref = 0.1 / params.R[0]
    diagnostic_detuning(P, n_in, n_h, n_out, params, g0_ref, "dc")
    diagnostic_detuning(P, n_in, n_h, n_out, params, g0_ref, "pulse")

    g0 = 0.1 / params.R[0]
    print("Estabilidad del bloqueo de fase fisico frente a la duracion de relajacion:")
    for t_periods in (15, 30, 45, 60):
        preds = []
        for x1, x2 in X_XOR:
            out = run_physical_forward(np.array([x1, x2]), P, n_in, n_h, n_out, params=params, g0=g0, t_periods=t_periods)
            preds.append(decode_physical(out["theta_o"]))
        acc_phys = float(np.mean(np.array(preds) == Y_XOR))
        print(f"  t_periods={t_periods:3d}  pred={preds}  acc={acc_phys:.2f}")


def case_b_internal_training() -> None:
    print("\n=== Caso B: entrenamiento interno (EP algoritmico, pulse-coupling) ===")
    n_in, n_h, n_out = 2, 1, 1
    P = G.init_params(n_in, n_h, n_out, scale=0.5, seed=2)
    params = default_bank(n_h + n_out)
    g0 = 0.1 / params.R[0]
    for epoch in range(10):
        acc, cost = physical_train_epoch(
            X_XOR, Y_XOR, P, n_in, n_h, n_out, params, g0, eta=0.6, beta=0.35,
            t_periods_free=15, t_periods_nudge=10,
        )
        print(f"epoch {epoch:2d}  acc={acc:.2f}  cost={cost:.4f}")


if __name__ == "__main__":
    case_a_external_training()
    case_b_internal_training()
