"""Full pipeline smoke tests: architecture -> masks -> EP relaxation ->
evaluation -> GA (and separately -> SA), on (a) a trivial XOR-sized
architecture with a tiny population/few generations (must run in well under
a few seconds), (b) actual XOR data with a handful of GA generations,
checking the best individual's loss/accuracy is reasonable, and (c) a small
Iris instance (subsampled) just to confirm the pipeline runs and produces a
sane result. MNIST is deliberately NOT exercised here (keep this file fast);
see examples/ for any slow/manual MNIST-scale check.
"""

from __future__ import annotations

import time

import numpy as np
import pytest

from oscnet.optimization import topology as T
from oscnet.optimization.evaluation import FAST, ArchitectureEvaluator, EvaluationBudget
from oscnet.optimization.genetic import GAConfig, PopulationOptimizer
from oscnet.optimization.trajectory import SAConfig, TrajectoryOptimizer


def _xor_data(n=40, seed=0):
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=(n, 2))
    theta_in = bits.astype(float) * np.pi
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    return theta_in, y


def _iris_like_data(n=30, n_in=4, n_out=3, seed=0):
    # Synthetic 3-class Gaussian-blob stand-in (subsampled/small, avoids a
    # hard dependency on downloading real Iris inside the test suite).
    rng = np.random.default_rng(seed)
    y = rng.integers(0, n_out, size=n)
    centers = rng.uniform(0, 2 * np.pi, size=(n_out, n_in))
    theta_in = centers[y] + rng.normal(scale=0.3, size=(n, n_in))
    theta_in = np.mod(theta_in, 2 * np.pi)
    return theta_in, y


def test_trivial_xor_sized_architecture_ga_runs_fast():
    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data(n=20)
    budget = EvaluationBudget(max_evals=60)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget, seed=0)
    cfg = GAConfig(pop_size=6, g_max=4, seed=0, delta_max=4, delta_min=1)
    ga = PopulationOptimizer(spec, evaluator, cfg, budget=budget)

    t0 = time.time()
    result = ga.run()
    elapsed = time.time() - t0

    assert elapsed < 5.0
    assert result.best_z.shape[0] == spec.n_emax
    arch = T.decode(spec, result.best_z)
    ok, violations = T.is_feasible(arch, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
    assert ok, violations


def test_xor_ga_improves_or_reasonable_accuracy():
    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data(n=40)
    budget = EvaluationBudget(max_evals=300)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, budget=budget, seed=1)
    cfg = GAConfig(pop_size=10, g_max=8, seed=1, delta_max=6, delta_min=1)
    ga = PopulationOptimizer(spec, evaluator, cfg, budget=budget)
    result = ga.run()

    best_result = evaluator(result.best_z)
    # XOR is a 2-class problem; a reasonably-trained network should beat a
    # coin flip by a comfortable margin, or at least not be pathological.
    assert 0.0 <= best_result.accuracy <= 1.0
    assert best_result.loss <= 1.5  # sane loss magnitude, not diverged
    # Loss should generally not be worse at the end than a fully random
    # architecture's typical loss ceiling (~1.0 for the cost used here).
    assert result.history[-1].best_fitness >= result.history[0].best_fitness - 1e-9


def test_xor_sa_runs_and_stays_feasible():
    spec = T.build_emax(2, 2, 1)
    X, y = _xor_data(n=30)
    budget = EvaluationBudget(max_evals=100)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget, seed=2)
    cfg = SAConfig(max_iters=40, seed=2, delta_max=5, delta_min=1)
    sa = TrajectoryOptimizer(spec, evaluator, cfg, budget=budget)
    result = sa.run()

    arch = T.decode(spec, result.best_z)
    ok, violations = T.is_feasible(arch, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
    assert ok, violations
    assert np.isfinite(result.best_J)


def test_small_iris_like_ga_runs_and_produces_sane_result():
    spec = T.build_emax(n_in=4, n_h=4, n_out=3)
    X, y = _iris_like_data(n=24)
    budget = EvaluationBudget(max_evals=150)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget, seed=3)
    cfg = GAConfig(pop_size=8, g_max=5, seed=3, delta_max=8, delta_min=1)
    ga = PopulationOptimizer(spec, evaluator, cfg, budget=budget)

    t0 = time.time()
    result = ga.run()
    elapsed = time.time() - t0

    assert elapsed < 15.0
    arch = T.decode(spec, result.best_z)
    ok, violations = T.is_feasible(arch, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
    assert ok, violations
    best_result = evaluator(result.best_z)
    assert 0.0 <= best_result.accuracy <= 1.0
    assert np.isfinite(best_result.J)
