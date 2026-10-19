"""Tests for the successive-halving / progressive-fidelity promotion
mechanism (``oscnet.optimization.evaluation.SuccessiveHalvingEvaluator``),
and its wiring into GA (``genetic.PopulationOptimizer``) and SA
(``trajectory.TrajectoryOptimizer``).

Most tests use a fake per-fidelity ``evaluator_factory`` (candidates encoded
as z=[id], J looked up from a table keyed by (fidelity, id)) so the ladder
mechanics can be checked deterministically and fast, without paying for real
EP training on every phase. A couple of tests exercise the real
``ArchitectureEvaluator`` wiring end-to-end on a tiny XOR problem.
"""

from __future__ import annotations

import numpy as np

from oscnet.optimization.evaluation import (
    FAST,
    FULL,
    STANDARD,
    ArchitectureEvaluator,
    EvalResult,
    EvaluationBudget,
    SuccessiveHalvingConfig,
    SuccessiveHalvingEvaluator,
)
from oscnet.optimization import topology as topo
from oscnet.optimization.genetic import GAConfig, PopulationOptimizer
from oscnet.optimization.trajectory import SAConfig, TrajectoryOptimizer


def _fake_result(z, fidelity_name, J):
    return EvalResult(
        z=z, architecture=None, fidelity=fidelity_name, loss=J, accuracy=0.0,
        n_edges=0, spectral_margin_inv=0.0, relax_time=0.0, J=J, params={},
    )


def _make_factory(table, budget=None):
    """``table[fidelity_name][cand_id] -> J``. z encodes cand_id in z[0]."""

    def factory(fidelity):
        def ev(z):
            cand_id = int(z[0])
            J = table[fidelity.name][cand_id]
            if budget is not None:
                budget.spend(fidelity.weight)
            return _fake_result(z, fidelity.name, J)

        return ev

    return factory


def _toy_zs(n):
    return [np.array([i], dtype=float) for i in range(n)]


def test_phase_survivor_counts_shrink_and_final_is_highest_fidelity():
    n = 8
    # Same ranking at every fidelity: candidate id itself is the J to
    # minimize (lower id = better), so the ladder's promotions are
    # deterministic and easy to check.
    table = {
        "fast": {i: float(i) for i in range(n)},
        "standard": {i: float(i) for i in range(n)},
        "full": {i: float(i) for i in range(n)},
    }
    cfg = SuccessiveHalvingConfig(fidelities=(FAST, STANDARD, FULL), promote_fraction=(0.5, 0.5))
    sh = SuccessiveHalvingEvaluator(
        spec=None, X=None, y=None, config=cfg, evaluator_factory=_make_factory(table),
    )
    results = sh.run(_toy_zs(n))
    assert len(results) == n

    n_fast = sum(1 for r in results if r.fidelity == "fast")
    n_standard = sum(1 for r in results if r.fidelity == "standard")
    n_full = sum(1 for r in results if r.fidelity == "full")
    assert n_fast == 4  # eliminated after phase 0 (8 -> keep top 4)
    assert n_standard == 2  # promoted to standard, eliminated after phase 1 (4 -> keep top 2)
    assert n_full == 2  # survive to the last rung
    assert n_full < n_standard + n_full  # strictly fewer survive each promotion than entered it
    assert n_full <= n

    best = min(results, key=lambda r: r.J)
    assert best.fidelity == "full"
    assert best.J == 0.0  # candidate 0 is best at every fidelity here


def test_budget_respected_across_phases():
    n = 10
    table = {
        "fast": {i: float(n - i) for i in range(n)},
        "standard": {i: float(n - i) for i in range(n)},
        "full": {i: float(n - i) for i in range(n)},
    }
    budget = EvaluationBudget(max_evals=6.0)
    cfg = SuccessiveHalvingConfig(fidelities=(FAST, STANDARD, FULL), promote_fraction=(0.5, 0.5))
    sh = SuccessiveHalvingEvaluator(
        spec=None, X=None, y=None, config=cfg, budget=budget,
        evaluator_factory=_make_factory(table, budget=budget),
    )
    sh.run(_toy_zs(n))
    # Phase costs: 10*FAST.weight(0.25)=2.5, then budget already close to
    # exhausted -- at most one phase's worth of evaluations can overshoot.
    assert budget.used <= 6.0 + FULL.weight


def test_reproducibility_with_fixed_seed_real_evaluator():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 2 * np.pi, size=(20, 2))
    y = rng.integers(0, 2, size=20)
    zs = [topo.random_feasible_z(spec, np.random.default_rng(s)) for s in range(4)]

    cfg = SuccessiveHalvingConfig(fidelities=(FAST, STANDARD), promote_fraction=(0.5,))
    sh1 = SuccessiveHalvingEvaluator(spec=spec, X=X, y=y, config=cfg, seed=3)
    sh2 = SuccessiveHalvingEvaluator(spec=spec, X=X, y=y, config=cfg, seed=3)

    r1 = sh1.run([z.copy() for z in zs])
    r2 = sh2.run([z.copy() for z in zs])
    assert [round(r.J, 10) for r in r1] == [round(r.J, 10) for r in r2]
    assert [r.fidelity for r in r1] == [r.fidelity for r in r2]


def test_fidelity_bias_can_wrongly_eliminate_a_candidate():
    """Documents Observacion `sesgo-fidelidad`: a candidate that looks worse
    at low fidelity but is genuinely best at full fidelity can be eliminated
    before ever reaching the top rung. This is the mechanism working exactly
    as specified (and as documented in cambios.md) -- not a bug, and this
    test does not assert any "fix" for it."""
    n = 4
    # Candidate 3 is worst at FAST (so it is cut in phase 0) but would have
    # been best at FULL had it survived.
    table = {
        "fast": {0: 0.0, 1: 1.0, 2: 2.0, 3: 100.0},
        "full": {0: 5.0, 1: 6.0, 2: 7.0, 3: -100.0},
    }
    cfg = SuccessiveHalvingConfig(fidelities=(FAST, FULL), promote_fraction=(0.5,))
    sh = SuccessiveHalvingEvaluator(spec=None, X=None, y=None, config=cfg, evaluator_factory=_make_factory(table))
    results = sh.run(_toy_zs(n))
    # The true optimum (candidate 3, J=-100 at full fidelity) never reaches
    # the top rung: it never gets a "full" result at all -- it is
    # permanently judged by its (misleadingly bad) FAST score. This is the
    # ladder behaving exactly as documented, not a bug to fix here.
    ids_with_full = {int(r.z[0]) for r in results if r.fidelity == "full"}
    assert 3 not in ids_with_full
    by_id = {int(r.z[0]): r for r in results}
    assert by_id[3].fidelity == "fast"
    assert by_id[3].J == 100.0  # its FAST score is all that is ever recorded


def test_ga_end_of_run_promotion_reports_highest_fidelity_best():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 2 * np.pi, size=(24, 2))
    bits = (X > np.pi).astype(int)
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)

    # mu2/mu3=0 here: this test is about the fidelity-ladder/promotion
    # mechanics, not about evaluator scalarization -- at this small a spec
    # (n_in=2,n_h=2,n_out=1), many architectures have a non-positive-definite
    # grounded Laplacian, so a nonzero mu2 would swamp J with the capped
    # spectral_margin_inv penalty and obscure the behavior under test.
    search_evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, mu2=0.0, mu3=0.0, seed=0)
    promotion = SuccessiveHalvingEvaluator(
        spec=spec, X=X, y=y, mu2=0.0, mu3=0.0,
        config=SuccessiveHalvingConfig(fidelities=(FAST, STANDARD), promote_fraction=(0.5,)),
        seed=1,
    )
    cfg = GAConfig(pop_size=6, g_max=3, seed=0, delta_max=4, delta_min=1)
    ga = PopulationOptimizer(spec, search_evaluator, cfg, promotion=promotion, promote_fraction=0.5)
    result = ga.run()

    assert result.promoted_result is not None
    assert result.promoted_result.fidelity == "standard"
    assert np.allclose(result.best_z, result.promoted_result.z)
    assert np.isclose(result.best_fitness, -result.promoted_result.J)


def test_sa_final_promotion_reevaluates_best_at_higher_fidelity():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 2 * np.pi, size=(24, 2))
    bits = (X > np.pi).astype(int)
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)

    search_evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, seed=0)
    promotion = SuccessiveHalvingEvaluator(
        spec=spec, X=X, y=y,
        config=SuccessiveHalvingConfig(fidelities=(STANDARD,), promote_fraction=()),
        seed=1,
    )
    cfg = SAConfig(max_iters=8, seed=0, delta_max=4, delta_min=1)
    sa = TrajectoryOptimizer(spec, search_evaluator, cfg, promotion=promotion)
    result = sa.run()

    assert result.promoted_result is not None
    assert result.promoted_result.fidelity == "standard"
    assert np.allclose(result.best_z, result.promoted_result.z)
    assert np.isclose(result.best_J, result.promoted_result.J)
