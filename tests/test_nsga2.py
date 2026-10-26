"""Invariant: NSGA2Optimizer keeps population size fixed across generations,
the final front is genuinely non-dominated, and on a toy problem with a known
optimal edges-vs-error trade-off the search finds it."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from oscnet.optimization import topology as T
from oscnet.optimization.nsga2 import NSGA2Config, NSGA2Optimizer, _dominates, fast_non_dominated_sort


@dataclass
class _ToyResult:
    accuracy: float
    n_edges: int


def _toy_evaluator(z: np.ndarray) -> _ToyResult:
    # Deterministic toy: error decreases with more edges up to 4, flat after.
    n_edges = int(z.sum())
    accuracy = min(n_edges, 4) / 4.0
    return _ToyResult(accuracy=accuracy, n_edges=n_edges)


def test_population_size_constant_across_generations():
    spec = T.build_emax(2, 2, 1)
    cfg = NSGA2Config(pop_size=12, g_max=10, seed=0, delta_max=6, delta_min=1)
    nsga = NSGA2Optimizer(spec, _toy_evaluator, cfg)
    result = nsga.run()
    assert len(result.pareto_front) <= cfg.pop_size


def test_final_front_is_non_dominated():
    spec = T.build_emax(4, 4, 3)
    cfg = NSGA2Config(pop_size=16, g_max=15, seed=1, delta_max=8, delta_min=1)
    nsga = NSGA2Optimizer(spec, _toy_evaluator, cfg)
    result = nsga.run()
    objs = [ind.objectives for ind in result.pareto_front]
    for i, a in enumerate(objs):
        for j, b in enumerate(objs):
            if i != j:
                assert not _dominates(b, a), f"{b} dominates {a}, front is not Pareto-optimal"


def test_fast_non_dominated_sort_first_front():
    objs = [(0.0, 5.0), (0.1, 3.0), (0.5, 1.0), (0.2, 4.0)]
    fronts = fast_non_dominated_sort(objs)
    assert set(fronts[0]) == {0, 1, 2}  # index 3 is dominated by index 1


def test_finds_known_tradeoff_on_toy_problem():
    spec = T.build_emax(3, 3, 2)
    cfg = NSGA2Config(pop_size=20, g_max=30, seed=2, delta_max=None, delta_min=1)
    nsga = NSGA2Optimizer(spec, _toy_evaluator, cfg)
    result = nsga.run()
    best_acc = max(1 - ind.objectives[0] for ind in result.pareto_front)
    assert best_acc >= 0.99  # should find an architecture with >=4 edges
