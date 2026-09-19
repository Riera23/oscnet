"""Tests for the "fidelity 0" structural pre-filter (A5.2 Observacion
`no-caja-negra`): ``evaluation.structural_prefilter``, the ``delta_min_h``
extension to ``topology.is_feasible``/``repair``, and the
``ArchitectureEvaluator(prefilter=True)`` short-circuit that must reject
without ever spending ``EvaluationBudget``.
"""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as topo
from oscnet.optimization.evaluation import (
    FAST,
    ArchitectureEvaluator,
    EvaluationBudget,
    grounded_laplacian,
    spectral_margin,
    structural_prefilter,
)


# ---------------------------------------------------------------------------
# grounded_laplacian / spectral_margin sign-sufficiency: hand-picked cases
# where the PD/not-PD outcome is predictable analytically.
# ---------------------------------------------------------------------------


def test_grounded_laplacian_pd_when_every_free_node_grounded():
    # Two free nodes coupled to each other (K=1) and each grounded (g=1):
    # H = [[1+1, -1], [-1, 1+1]] = [[2,-1],[-1,2]], eigenvalues {1,3} > 0.
    K = np.array([[0.0, 1.0], [1.0, 0.0]])
    g = np.array([1.0, 1.0])
    H = grounded_laplacian(K, g=g)
    assert np.allclose(H, np.array([[2.0, -1.0], [-1.0, 2.0]]))
    assert spectral_margin(H) > 0


def test_grounded_laplacian_not_pd_when_ungrounded_and_disconnected():
    # A node with no coupling and no ground term contributes an all-zero
    # row/column -> H has a zero eigenvalue (not PD, margin == 0).
    K = np.zeros((2, 2))
    g = np.array([0.0, 0.0])
    H = grounded_laplacian(K, g=g)
    assert np.allclose(H, np.zeros((2, 2)))
    assert spectral_margin(H) == 0.0
    assert not (spectral_margin(H) > 0)


def test_grounded_laplacian_not_pd_with_negative_ground_outweighing_coupling():
    # One grounded node (g=1) coupled (K=1) to one node with a strongly
    # NEGATIVE ground term: H = [[1+1,-1],[-1,1-5]] = [[2,-1],[-1,-4]],
    # det = 2*(-4) - (-1)(-1) = -8-1=-9 < 0 -> indefinite, min eigenvalue < 0.
    K = np.array([[0.0, 1.0], [1.0, 0.0]])
    g = np.array([1.0, -5.0])
    H = grounded_laplacian(K, g=g)
    assert np.allclose(H, np.array([[2.0, -1.0], [-1.0, -4.0]]))
    assert spectral_margin(H) < 0


# ---------------------------------------------------------------------------
# structural_prefilter: feasibility branch (I-O connectivity / degree)
# ---------------------------------------------------------------------------


def test_structural_prefilter_rejects_disconnected_empty_architecture():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    z_empty = np.zeros(spec.n_emax, dtype=np.int8)
    ok, reason = structural_prefilter(spec, z_empty)
    assert not ok
    assert "infeasible" in reason


def test_structural_prefilter_accepts_a_well_connected_architecture():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    rng = np.random.default_rng(1)
    z = topo.random_feasible_z(spec, rng, rho0=0.8)
    ok, reason = structural_prefilter(spec, z)
    assert ok
    assert reason == "ok"


def test_structural_prefilter_delta_min_h_rejects_single_fanin_hidden_node():
    # 2 inputs, 2 hidden, 1 output, wired as two disjoint I-H-O chains
    # (I0-H0-O0, I1-H1-O0): every hidden node has in-degree 1 from I and
    # out-degree 1 to O, so degree 2 overall -- satisfies plain delta_min=1
    # and even a generic delta_min=2, but each hidden unit only ever
    # aggregates from ONE distinct source (I) plus the single shared O, i.e.
    # never combines two *different* input sources -- this is the "hidden
    # unit routes a single input, never aggregates" case documented in
    # cambios.md. We use delta_min_h to require a stricter fan-in and show
    # it forces additional aggregating edges via repair.
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    edges = {
        (("H", 0), ("I", 0)),
        (("H", 1), ("I", 1)),
        (("H", 0), ("O", 0)),
        (("H", 1), ("O", 0)),
    }
    edges = {topo._canon(e) for e in edges}
    arch = topo.Architecture(spec=spec, edges=frozenset(edges))
    ok_plain, viol_plain = topo.is_feasible(arch, delta_min=1)
    assert ok_plain, viol_plain  # satisfies the generic constraint already

    ok_strict, viol_strict = topo.is_feasible(arch, delta_min=1, delta_min_h=3)
    assert not ok_strict
    assert any(v.startswith("degree_min_h:") for v in viol_strict)

    rng = np.random.default_rng(0)
    repaired = topo.repair(arch, rng, delta_min=1, delta_min_h=3)
    ok_after, viol_after = topo.is_feasible(repaired, delta_min=1, delta_min_h=3)
    assert ok_after, viol_after
    degs = repaired.degrees()
    for node, d in degs.items():
        if node[0] == "H":
            assert d >= 3
    # repair only adds edges, never removes -- original edges still present
    assert edges.issubset(repaired.edges)


def test_delta_min_h_none_reproduces_existing_behaviour_exactly():
    spec = topo.build_emax(n_in=3, n_h=3, n_out=2)
    for seed in range(5):
        rng_a = np.random.default_rng(seed)
        rng_b = np.random.default_rng(seed)
        z_a = topo.random_feasible_z(spec, rng_a, rho0=0.3, delta_min=1)
        z_b = topo.random_feasible_z(spec, rng_b, rho0=0.3, delta_min=1, delta_min_h=None)
        assert np.array_equal(z_a, z_b)

    rng = np.random.default_rng(3)
    z = topo.random_feasible_z(spec, rng, rho0=0.3)
    arch = topo.decode(spec, z)
    ok_a, viol_a = topo.is_feasible(arch, delta_min=1)
    ok_b, viol_b = topo.is_feasible(arch, delta_min=1, delta_min_h=None)
    assert ok_a == ok_b
    assert viol_a == viol_b


# ---------------------------------------------------------------------------
# Fidelity-0 wiring: ArchitectureEvaluator(prefilter=True) must not spend
# budget on a rejected candidate.
# ---------------------------------------------------------------------------


def test_prefilter_rejection_does_not_spend_evaluation_budget():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    X = np.zeros((5, 2))
    y = np.zeros(5, dtype=int)
    budget = EvaluationBudget(max_evals=50)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget, prefilter=True)

    z_empty = np.zeros(spec.n_emax, dtype=np.int8)
    result = evaluator(z_empty)

    assert result.fidelity == "prefilter_reject"
    assert budget.used == 0.0
    assert budget.remaining() == 50.0


def test_prefilter_pass_through_spends_budget_normally():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    rng = np.random.default_rng(2)
    X = rng.uniform(0, 2 * np.pi, size=(16, 2))
    bits = (X > np.pi).astype(int)
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    budget = EvaluationBudget(max_evals=50)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget, prefilter=True)

    z = topo.random_feasible_z(spec, rng, rho0=0.8)
    result = evaluator(z)

    assert result.fidelity == FAST.name
    assert budget.used == FAST.weight


def test_prefilter_disabled_reproduces_default_evaluator_behaviour():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    rng = np.random.default_rng(4)
    X = rng.uniform(0, 2 * np.pi, size=(16, 2))
    bits = (X > np.pi).astype(int)
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    z = topo.random_feasible_z(spec, rng, rho0=0.8)

    budget_a = EvaluationBudget(max_evals=50)
    ev_default = ArchitectureEvaluator(spec, X, y, fidelity=FAST, seed=0, budget=budget_a)
    budget_b = EvaluationBudget(max_evals=50)
    ev_explicit_off = ArchitectureEvaluator(spec, X, y, fidelity=FAST, seed=0, budget=budget_b, prefilter=False)

    r_default = ev_default(z.copy())
    r_off = ev_explicit_off(z.copy())

    assert r_default.fidelity == r_off.fidelity == FAST.name
    assert np.isclose(r_default.J, r_off.J)
    assert budget_a.used == budget_b.used
