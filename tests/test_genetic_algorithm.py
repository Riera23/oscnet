"""Invariant: PopulationOptimizer keeps population size fixed across
generations, elitism makes best fitness non-decreasing in t, the same seed
gives identical history/best individual across two independent runs,
G_max/G_stall termination criteria are respected, and tournament selection
statistically prefers higher-fitness individuals."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T
from oscnet.optimization.evaluation import CountingEvaluator, EvaluationBudget
from oscnet.optimization.genetic import GAConfig, PopulationOptimizer, _tournament


def _toy_evaluator(spec, budget=None):
    def J(z):
        # Minimized at exactly 4 edges; encourages non-trivial search.
        return float((int(z.sum()) - 4) ** 2)
    return CountingEvaluator(J, budget=budget)


def test_population_size_constant_across_generations():
    spec = T.build_emax(2, 2, 1)
    ev = _toy_evaluator(spec)
    cfg = GAConfig(pop_size=10, g_max=8, seed=0, delta_max=4, delta_min=1)
    ga = PopulationOptimizer(spec, ev, cfg)
    result = ga.run()
    assert result.final_population.shape[0] == cfg.pop_size


def test_elitism_best_fitness_non_decreasing():
    spec = T.build_emax(4, 4, 3)
    ev = _toy_evaluator(spec)
    cfg = GAConfig(pop_size=14, g_max=20, n_elite=2, seed=1, delta_max=6, delta_min=1)
    ga = PopulationOptimizer(spec, ev, cfg)
    result = ga.run()
    fits = [rec.best_fitness for rec in result.history]
    for prev, nxt in zip(fits, fits[1:]):
        assert nxt >= prev - 1e-12


def test_reproducibility_same_seed_identical_results():
    spec = T.build_emax(2, 2, 1)
    cfg = GAConfig(pop_size=10, g_max=10, seed=123, delta_max=4, delta_min=1)

    ev1 = _toy_evaluator(spec)
    ga1 = PopulationOptimizer(spec, ev1, cfg)
    r1 = ga1.run()

    ev2 = _toy_evaluator(spec)
    ga2 = PopulationOptimizer(spec, ev2, cfg)
    r2 = ga2.run()

    assert np.array_equal(r1.best_z, r2.best_z)
    assert r1.best_fitness == r2.best_fitness
    assert len(r1.history) == len(r2.history)
    for a, b in zip(r1.history, r2.history):
        assert a.best_fitness == b.best_fitness
        assert a.mean_fitness == b.mean_fitness
        assert a.diversity == b.diversity


def test_termination_respects_g_max():
    spec = T.build_emax(2, 2, 1)
    ev = _toy_evaluator(spec)
    cfg = GAConfig(pop_size=8, g_max=5, g_stall=1000, seed=2, delta_max=4, delta_min=1)
    ga = PopulationOptimizer(spec, ev, cfg)
    result = ga.run()
    # history[0] is generation 0 (init), then up to g_max more generations.
    assert result.history[-1].generation <= cfg.g_max
    assert len(result.history) <= cfg.g_max + 1


def test_termination_respects_stall():
    spec = T.build_emax(2, 2, 1)

    def J_constant(z):
        return 1.0  # every individual has identical fitness -> stalls immediately

    budget = EvaluationBudget(max_evals=None)
    ev = CountingEvaluator(J_constant, budget=budget)
    cfg = GAConfig(pop_size=8, g_max=200, g_stall=3, seed=3, delta_max=4, delta_min=1)
    ga = PopulationOptimizer(spec, ev, cfg)
    result = ga.run()
    assert result.history[-1].generation <= 3 + 1  # stalls quickly, well under g_max


def test_evaluation_budget_respected():
    spec = T.build_emax(4, 4, 3)
    budget = EvaluationBudget(max_evals=50)
    ev = _toy_evaluator(spec, budget=budget)
    cfg = GAConfig(pop_size=10, g_max=50, seed=4, delta_max=6, delta_min=1)
    ga = PopulationOptimizer(spec, ev, cfg, budget=budget)
    ga.run()
    assert budget.used <= 50 + cfg.pop_size  # allow the generation in progress to finish


def test_tournament_selection_prefers_higher_fitness_statistically():
    rng = np.random.default_rng(0)
    fitness = np.array([0.0, 1.0, 2.0, 3.0, 10.0])
    counts = np.zeros(len(fitness))
    n_trials = 2000
    for _ in range(n_trials):
        winner = _tournament(rng, fitness, k=3)
        counts[winner] += 1
    # The best individual (index 4) should win far more often than the worst (index 0).
    assert counts[4] > counts[0] * 3
    assert counts[4] == counts.max()
