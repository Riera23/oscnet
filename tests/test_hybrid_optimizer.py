"""Invariant: both hybrid schemes (A: post-processing, B: interleaved) run
end-to-end without crashing on a tiny toy J, the hybrid's best individual is
no worse than GA alone within the same evaluation budget on a small
deterministic toy problem, the shared evaluation-budget counter is respected
by GA, SA and hybrid alike, and results are reproducible under a fixed seed."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T
from oscnet.optimization.evaluation import CountingEvaluator, EvaluationBudget
from oscnet.optimization.genetic import GAConfig, PopulationOptimizer
from oscnet.optimization.hybrid import HybridConfig, HybridOptimizer
from oscnet.optimization.trajectory import SAConfig


def _toy_J(z):
    # Deterministic bowl-shaped toy cost, minimized at edge count == 5.
    return float((int(z.sum()) - 5) ** 2)


def test_scheme_a_runs_end_to_end():
    spec = T.build_emax(2, 2, 1)
    budget = EvaluationBudget(max_evals=300)
    ev = CountingEvaluator(_toy_J, budget=budget)
    hy = HybridOptimizer(
        spec, ev,
        GAConfig(pop_size=8, g_max=6, seed=0, delta_max=4, delta_min=1),
        SAConfig(max_iters=10, seed=0, delta_max=4, delta_min=1),
        HybridConfig(scheme="A", n_refinar=2, n_sa_steps=5, seed=0),
        budget=budget,
    )
    result = hy.run()
    assert result.best_z.shape[0] == spec.n_emax
    assert np.isfinite(result.best_fitness)


def test_scheme_b_runs_end_to_end():
    spec = T.build_emax(4, 4, 3)
    budget = EvaluationBudget(max_evals=500)
    ev = CountingEvaluator(_toy_J, budget=budget)
    hy = HybridOptimizer(
        spec, ev,
        GAConfig(pop_size=10, g_max=8, seed=1, delta_max=6, delta_min=1),
        SAConfig(max_iters=8, seed=1, delta_max=6, delta_min=1),
        HybridConfig(scheme="B", n_refinar=2, n_sa_steps=4, frequency=1, seed=1),
        budget=budget,
    )
    result = hy.run()
    assert result.best_z.shape[0] == spec.n_emax
    assert np.isfinite(result.best_fitness)


def test_hybrid_no_worse_than_ga_alone_same_budget():
    spec = T.build_emax(2, 2, 1)
    max_evals = 400

    budget_ga = EvaluationBudget(max_evals=max_evals)
    ev_ga = CountingEvaluator(_toy_J, budget=budget_ga)
    ga_cfg = GAConfig(pop_size=10, g_max=50, seed=7, delta_max=4, delta_min=1)
    ga = PopulationOptimizer(spec, ev_ga, ga_cfg, budget=budget_ga)
    ga_result = ga.run()

    budget_hy = EvaluationBudget(max_evals=max_evals)
    ev_hy = CountingEvaluator(_toy_J, budget=budget_hy)
    hy = HybridOptimizer(
        spec, ev_hy, ga_cfg, SAConfig(max_iters=6, seed=7, delta_max=4, delta_min=1),
        HybridConfig(scheme="B", n_refinar=2, n_sa_steps=5, frequency=1, seed=7),
        budget=budget_hy,
    )
    hy_result = hy.run()

    assert hy_result.best_fitness >= ga_result.best_fitness - 1e-9


def test_budget_respected_by_ga_sa_hybrid():
    spec = T.build_emax(4, 4, 3)

    b1 = EvaluationBudget(max_evals=40)
    ev1 = CountingEvaluator(_toy_J, budget=b1)
    PopulationOptimizer(spec, ev1, GAConfig(pop_size=8, g_max=100, seed=0, delta_max=6, delta_min=1), budget=b1).run()
    assert b1.used <= 40 + 8

    from oscnet.optimization.trajectory import TrajectoryOptimizer
    b2 = EvaluationBudget(max_evals=40)
    ev2 = CountingEvaluator(_toy_J, budget=b2)
    TrajectoryOptimizer(spec, ev2, SAConfig(max_iters=100000, n_stall=100000, t_min=0, seed=0, delta_max=6, delta_min=1), budget=b2).run()
    assert b2.used <= 40 + 1

    b3 = EvaluationBudget(max_evals=40)
    ev3 = CountingEvaluator(_toy_J, budget=b3)
    HybridOptimizer(
        spec, ev3, GAConfig(pop_size=8, g_max=100, seed=0, delta_max=6, delta_min=1),
        SAConfig(max_iters=5, seed=0, delta_max=6, delta_min=1), HybridConfig(scheme="B", n_refinar=2, n_sa_steps=3),
        budget=b3,
    ).run()
    assert b3.used <= 40 + 8 + 3 * 2


def test_hybrid_reproducibility_same_seed():
    spec = T.build_emax(2, 2, 1)
    ga_cfg = GAConfig(pop_size=8, g_max=6, seed=3, delta_max=4, delta_min=1)
    sa_cfg = SAConfig(max_iters=5, seed=3, delta_max=4, delta_min=1)
    hy_cfg = HybridConfig(scheme="B", n_refinar=2, n_sa_steps=3, seed=3)

    ev1 = CountingEvaluator(_toy_J)
    r1 = HybridOptimizer(spec, ev1, ga_cfg, sa_cfg, hy_cfg).run()
    ev2 = CountingEvaluator(_toy_J)
    r2 = HybridOptimizer(spec, ev2, ga_cfg, sa_cfg, hy_cfg).run()

    assert np.array_equal(r1.best_z, r2.best_z)
    assert r1.best_fitness == r2.best_fitness
