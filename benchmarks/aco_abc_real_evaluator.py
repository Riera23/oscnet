"""GA vs. ACO vs. ABC on the real EP-based architecture evaluator.

The only remaining open item from the consolidation of `optimization/`
(see `optimization/__init__.py`'s module docstring): ACO and ABC were only
ever compared against GA on a synthetic toy landscape
(`tests/test_aco_abc.py`), where GA won clearly. This benchmark repeats the
comparison on the real `ArchitectureEvaluator` (actual EP training, not a
closed-form toy function), at FAST fidelity for the search loop, over two
problem sizes (XOR-shaped and Iris-shaped), several seeds each, same
evaluation budget for the three optimizers.

Run: python benchmarks/aco_abc_real_evaluator.py
"""

from __future__ import annotations

import time

import numpy as np

from oscnet.optimization import topology as topo
from oscnet.optimization.abc import ABCConfig, BeeColonyOptimizer
from oscnet.optimization.aco import ACOConfig, AntColonyOptimizer
from oscnet.optimization.evaluation import FAST, ArchitectureEvaluator, EvaluationBudget
from oscnet.optimization.genetic import GAConfig, PopulationOptimizer

N_SEEDS = 5
MAX_EVALS = 300


def _xor_problem():
    X = np.array([[0.0, 0.0], [0.0, np.pi], [np.pi, 0.0], [np.pi, np.pi]])
    y = np.array([0, 1, 1, 0])
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    return spec, X, y


def _iris_problem():
    rng = np.random.default_rng(0)
    spec = topo.build_emax(n_in=4, n_h=4, n_out=3)
    X = rng.uniform(-np.pi, np.pi, size=(30, 4))
    y = rng.integers(0, 3, size=30)
    return spec, X, y


def _run_one(name, spec, X, y, seed):
    budget = EvaluationBudget(max_evals=MAX_EVALS)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu2=0.0, seed=seed, budget=budget)
    ga = PopulationOptimizer(spec, evaluator, GAConfig(pop_size=12, g_max=200, seed=seed))
    t0 = time.perf_counter()
    result = ga.run()
    dt = time.perf_counter() - t0
    return result.best_fitness, dt, budget.used


def _run_aco(spec, X, y, seed):
    budget = EvaluationBudget(max_evals=MAX_EVALS)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu2=0.0, seed=seed, budget=budget)
    aco = AntColonyOptimizer(spec, evaluator, ACOConfig(n_ants=12, g_max=200, seed=seed, delta_max=6, delta_min=1), budget=budget)
    t0 = time.perf_counter()
    result = aco.run()
    dt = time.perf_counter() - t0
    return result.best_fitness, dt, budget.used


def _run_abc(spec, X, y, seed):
    budget = EvaluationBudget(max_evals=MAX_EVALS)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu2=0.0, seed=seed, budget=budget)
    abc = BeeColonyOptimizer(spec, evaluator, ABCConfig(n_sources=12, g_max=200, seed=seed, delta_max=6, delta_min=1), budget=budget)
    t0 = time.perf_counter()
    result = abc.run()
    dt = time.perf_counter() - t0
    return result.best_fitness, dt, budget.used


def main() -> None:
    for name, (spec, X, y) in [("XOR (2,2,1)", _xor_problem()), ("Iris-shaped (4,4,3)", _iris_problem())]:
        print(f"\n=== {name}, {N_SEEDS} seeds, budget={MAX_EVALS} evals, FAST fidelity ===")
        for label, fn in [("GA", _run_one), ("ACO", _run_aco), ("ABC", _run_abc)]:
            fits, times, evals_used = [], [], []
            for seed in range(N_SEEDS):
                if label == "GA":
                    fit, dt, used = fn(name, spec, X, y, seed)
                else:
                    fit, dt, used = fn(spec, X, y, seed)
                fits.append(fit)
                times.append(dt)
                evals_used.append(used)
            fits = np.array(fits)
            print(f"{label:4s}: best_fitness mean={fits.mean():.4f} std={fits.std():.4f} "
                  f"min={fits.min():.4f} max={fits.max():.4f}  "
                  f"mean_time={np.mean(times):.1f}s  mean_evals={np.mean(evals_used):.0f}")


if __name__ == "__main__":
    main()
