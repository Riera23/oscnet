"""Empirical calibration of ArchitectureEvaluator's mu1/mu2/mu3 scalarization
weights (optimization/evaluation.py), replacing the previously-unjustified
defaults (mu1=0.01 guessed, mu2=mu3=0 disabled).

Method: sample a batch of random feasible architectures over a realistic
problem size (Iris-shaped: n_in=4, n_h=4, n_out=3), evaluate each at FAST
fidelity, and measure the actual range of each raw term (loss, n_edges,
spectral_margin_inv, relax_time) a real search would encounter. Each mu_i
is then set so that mu_i * range(raw_i) is a modest fraction (~15%) of the
loss range -- a tie-breaking penalty, not one that can dominate accuracy.

This is a single-problem-size, single-seed-batch calibration, not a full
sweep across datasets/sizes -- treat these as a reasoned starting point
(a large improvement over an unjustified guess), not a final answer; a
broader sweep belongs in a dedicated consolidation experiment.

Run: python benchmarks/calibrate_evaluator_weights.py
"""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as topo
from oscnet.optimization.evaluation import FAST, ArchitectureEvaluator

TARGET_FRACTION = 0.15  # each term's typical range as a fraction of the loss range


def main() -> None:
    rng = np.random.default_rng(0)
    n_in, n_h, n_out = 4, 4, 3
    spec = topo.build_emax(n_in, n_h, n_out)
    X = rng.uniform(-np.pi, np.pi, size=(30, n_in))
    y = rng.integers(0, n_out, size=30)

    losses, n_edges_list, spectral_inv_list, relax_times = [], [], [], []
    for trial in range(25):
        z = topo.random_feasible_z(spec, rng, rho0=rng.uniform(0.2, 0.9), delta_min=1)
        ev = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.0, mu2=1.0, mu3=1.0, seed=trial)
        res = ev(z)
        losses.append(res.loss)
        n_edges_list.append(res.n_edges)
        spectral_inv_list.append(res.spectral_margin_inv)
        relax_times.append(res.relax_time)

    losses = np.array(losses)
    n_edges_list = np.array(n_edges_list)
    spectral_inv_list = np.array(spectral_inv_list)
    relax_times = np.array(relax_times)

    loss_range = float(losses.max() - losses.min())
    # Use the 10th-90th percentile range for spectral_margin_inv (heavy-tailed:
    # near-singular architectures should still get an outsized penalty, so we
    # calibrate against the typical case, not the outlier).
    n_edges_range = float(n_edges_list.max() - n_edges_list.min())
    finite_spectral = spectral_inv_list[np.isfinite(spectral_inv_list)]
    spectral_range = float(np.percentile(finite_spectral, 90) - np.percentile(finite_spectral, 10))
    relax_range = float(relax_times.max() - relax_times.min())

    mu1 = TARGET_FRACTION * loss_range / n_edges_range
    mu2 = TARGET_FRACTION * loss_range / spectral_range
    mu3 = TARGET_FRACTION * loss_range / relax_range

    print(f"loss range: {loss_range:.4f}")
    print(f"n_edges range: {n_edges_range:.1f} -> mu1 = {mu1:.5f}")
    print(f"spectral_margin_inv 10-90pct range: {spectral_range:.2f} -> mu2 = {mu2:.5f}")
    print(f"relax_time range: {relax_range:.1f} -> mu3 = {mu3:.6f}")


if __name__ == "__main__":
    main()
