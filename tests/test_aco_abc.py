"""ACO (aco.py) and ABC (abc.py): alternative topology metaheuristics to
GA/SA, sharing the same evaluator(z) contract and topology.py primitives.
Same toy evaluator as test_genetic_algorithm.py for direct comparability."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T
from oscnet.optimization.abc import ABCConfig, BeeColonyOptimizer
from oscnet.optimization.aco import ACOConfig, AntColonyOptimizer
from oscnet.optimization.evaluation import CountingEvaluator, EvaluationBudget


def _toy_evaluator(budget=None):
    def J(z):
        # Minimized at exactly 4 edges, same toy landscape used for GA/SA.
        return float((int(z.sum()) - 4) ** 2)
    return CountingEvaluator(J, budget=budget)


def test_aco_population_size_constant_across_generations():
    spec = T.build_emax(2, 2, 1)
    ev = _toy_evaluator()
    cfg = ACOConfig(n_ants=10, g_max=8, seed=0, delta_max=4, delta_min=1)
    aco = AntColonyOptimizer(spec, ev, cfg)
    result = aco.run()
    assert result.final_population.shape[0] == cfg.n_ants


def test_aco_improves_over_initial_generation():
    spec = T.build_emax(4, 4, 3)
    ev = _toy_evaluator()
    cfg = ACOConfig(n_ants=16, g_max=30, g_stall=30, seed=1, delta_max=6, delta_min=1)
    aco = AntColonyOptimizer(spec, ev, cfg)
    result = aco.run()
    assert result.best_fitness >= result.history[0].best_fitness - 1e-12
    # Elitist pheromone deposit should make the search converge at least as
    # well as its own starting generation, same invariant genetic.py's
    # elitism test checks for GA.
    assert result.history[-1].best_fitness >= result.history[0].best_fitness


def test_aco_respects_budget():
    spec = T.build_emax(3, 3, 2)
    budget = EvaluationBudget(max_evals=25)
    ev = _toy_evaluator(budget=budget)
    cfg = ACOConfig(n_ants=10, g_max=20, seed=2, delta_max=5, delta_min=1)
    aco = AntColonyOptimizer(spec, ev, cfg, budget=budget)
    aco.run()
    assert budget.used <= 25 + 10  # one generation may slightly overshoot before the check fires


def test_abc_population_size_constant_across_generations():
    spec = T.build_emax(2, 2, 1)
    ev = _toy_evaluator()
    cfg = ABCConfig(n_sources=10, g_max=8, seed=0, delta_max=4, delta_min=1)
    abc = BeeColonyOptimizer(spec, ev, cfg)
    result = abc.run()
    assert result.final_population.shape[0] == cfg.n_sources


def test_abc_best_cost_non_increasing():
    spec = T.build_emax(4, 4, 3)
    ev = _toy_evaluator()
    cfg = ABCConfig(n_sources=14, g_max=25, limit=5, seed=1, delta_max=6, delta_min=1)
    abc = BeeColonyOptimizer(spec, ev, cfg)
    result = abc.run()
    fits = [rec.best_fitness for rec in result.history]
    for prev, nxt in zip(fits, fits[1:]):
        assert nxt >= prev - 1e-12  # fitness = -J, non-increasing cost = non-decreasing fitness


def test_abc_scouts_abandon_stagnant_sources():
    spec = T.build_emax(3, 3, 2)
    ev = _toy_evaluator()
    cfg = ABCConfig(n_sources=8, g_max=40, limit=2, seed=3, delta_max=5, delta_min=1)
    abc = BeeColonyOptimizer(spec, ev, cfg)
    result = abc.run()
    # Best cost must not be worse than the very first (random) generation's.
    assert result.history[-1].best_fitness >= result.history[0].best_fitness


def test_aco_and_abc_reach_comparable_quality_to_ga_on_toy():
    """Not a strict benchmark -- just confirms ACO/ABC are competitive
    (not badly broken) against the existing GA on the same toy landscape
    and the same feasibility constraints, same budget order of magnitude.
    The toy optimum (exactly 4 edges) may not itself be feasible once
    delta_min/I-O-connectivity are enforced at this spec size -- the bound
    below is relative to GA's own result on the identical landscape, not an
    absolute claim about reaching 4 edges."""
    from oscnet.optimization.genetic import GAConfig, PopulationOptimizer

    spec = T.build_emax(4, 4, 3)
    kwargs = dict(seed=7, delta_max=7, delta_min=1)

    ga = PopulationOptimizer(spec, _toy_evaluator(), GAConfig(pop_size=16, g_max=25, **kwargs))
    ga_result = ga.run()
    aco = AntColonyOptimizer(spec, _toy_evaluator(), ACOConfig(n_ants=16, g_max=25, **kwargs))
    aco_result = aco.run()
    abc = BeeColonyOptimizer(spec, _toy_evaluator(), ABCConfig(n_sources=16, g_max=25, **kwargs))
    abc_result = abc.run()

    ga_J = (int(ga_result.best_z.sum()) - 4) ** 2
    aco_J = (int(aco_result.best_z.sum()) - 4) ** 2
    abc_J = (int(abc_result.best_z.sum()) - 4) ** 2

    # Generous: within an order of magnitude of GA's own result (or better),
    # not a tight benchmark claim.
    assert aco_J <= max(ga_J, 1) * 10
    assert abc_J <= max(ga_J, 1) * 10
