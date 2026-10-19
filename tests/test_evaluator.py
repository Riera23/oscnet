"""Invariant: J(a)'s edge-count term responds monotonically to mu1 and to
adding/removing edges, the three fidelity presets are distinguishable (fast
uses fewer EP epochs/samples than full and is tagged accordingly), and the
evaluation-budget counter increments by exactly the fidelity weight per
call."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T
from oscnet.optimization.evaluation import (
    FAST,
    FULL,
    STANDARD,
    ArchitectureEvaluator,
    EvaluationBudget,
)


def _xor_data(n=32, seed=0):
    rng = np.random.default_rng(seed)
    # Antipodal XOR-style encoding: theta_in in {0, pi}, label = XOR(x1,x2).
    bits = rng.integers(0, 2, size=(n, 2))
    theta_in = bits.astype(float) * np.pi
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    return theta_in, y


def test_j_monotonic_in_mu1_edge_count_direction():
    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data()
    rng = np.random.default_rng(0)

    z_sparse = T.random_feasible_z(spec, rng, rho0=0.2, delta_max=4, delta_min=1)
    z_dense = np.ones(spec.n_emax, dtype=np.int8)
    arch_dense = T.repair(T.decode(spec, z_dense), rng, delta_max=None, delta_min=1)
    z_dense = T.encode(arch_dense)

    n_sparse = int(z_sparse.sum())
    n_dense = int(z_dense.sum())
    assert n_dense >= n_sparse

    ev_mu1_0 = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.0, mu2=0.0, mu3=0.0, seed=0)
    ev_mu1_big = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=10.0, mu2=0.0, mu3=0.0, seed=0)

    r_sparse_0 = ev_mu1_0(z_sparse)
    r_dense_0 = ev_mu1_0(z_dense)
    # With mu1=0, J only reflects loss (edge count doesn't matter directly).
    assert r_sparse_0.n_edges == n_sparse and r_dense_0.n_edges == n_dense

    r_sparse_big = ev_mu1_big(z_sparse)
    r_dense_big = ev_mu1_big(z_dense)
    # With a large mu1, J must be strictly ordered by edge count (dense > sparse)
    # regardless of any loss difference, since mu1 * n_edges dominates.
    if n_dense > n_sparse:
        assert r_dense_big.J > r_sparse_big.J


def test_fidelity_presets_are_distinguishable_and_tagged():
    assert FAST.n_epochs < FULL.n_epochs
    assert FAST.steps_free < FULL.steps_free
    assert FAST.n_samples is not None and (FULL.n_samples is None or FAST.n_samples < FULL.n_samples)
    assert FAST.weight < STANDARD.weight < FULL.weight

    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data()
    rng = np.random.default_rng(1)
    z = T.random_feasible_z(spec, rng, rho0=0.4, delta_max=4, delta_min=1)

    ev_fast = ArchitectureEvaluator(spec, X, y, fidelity=FAST, seed=0)
    ev_full = ArchitectureEvaluator(spec, X, y, fidelity=FULL, seed=0)
    r_fast = ev_fast(z)
    r_full = ev_full(z)
    assert r_fast.fidelity == "fast"
    assert r_full.fidelity == "full"


def test_budget_increments_by_fidelity_weight_per_call():
    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data()
    rng = np.random.default_rng(2)
    z = T.random_feasible_z(spec, rng, rho0=0.4, delta_max=4, delta_min=1)

    budget = EvaluationBudget()
    ev = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget, seed=0)
    ev(z)
    assert budget.used == FAST.weight
    ev(z)
    assert budget.used == 2 * FAST.weight


def test_eval_result_keeps_components_separate():
    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data()
    rng = np.random.default_rng(3)
    z = T.random_feasible_z(spec, rng, rho0=0.4, delta_max=4, delta_min=1)
    ev = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.05, mu2=0.0, mu3=0.0, seed=0)
    r = ev(z)
    # J must decompose exactly as documented (raw components kept separate).
    expected_J = r.loss + 0.05 * r.n_edges + 0 * r.spectral_margin_inv + 0 * r.relax_time
    assert abs(r.J - expected_J) < 1e-9
