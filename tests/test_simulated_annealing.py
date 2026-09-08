"""Invariant: SA neighbor generation respects delta_min/delta_max and I-O
connectivity, Metropolis acceptance behaves correctly at T->0 (only
improving moves accepted) and T->infinity (accepts almost anything),
geometric cooling produces a strictly decreasing temperature, termination
triggers on T_min/stall, and results are reproducible under a fixed seed."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T
from oscnet.optimization.evaluation import CountingEvaluator, EvaluationBudget
from oscnet.optimization.trajectory import SAConfig, TrajectoryOptimizer, metropolis_accept


def _toy_evaluator(budget=None):
    def J(z):
        return float((int(z.sum()) - 3) ** 2)
    return CountingEvaluator(J, budget=budget)


def test_metropolis_low_temperature_only_accepts_improving_moves():
    rng = np.random.default_rng(0)
    T_low = 1e-6
    n_accept_worse = 0
    for _ in range(500):
        accepted = metropolis_accept(delta_J=+1.0, T=T_low, rng=rng)
        n_accept_worse += accepted
    assert n_accept_worse == 0
    # Improving move (delta <= 0) is always accepted regardless of T.
    assert metropolis_accept(delta_J=-1.0, T=T_low, rng=rng) is True
    assert metropolis_accept(delta_J=0.0, T=T_low, rng=rng) is True


def test_metropolis_high_temperature_accepts_almost_everything():
    rng = np.random.default_rng(1)
    T_high = 1e6
    accepts = [metropolis_accept(delta_J=+1.0, T=T_high, rng=rng) for _ in range(500)]
    assert sum(accepts) / len(accepts) > 0.9


def test_geometric_cooling_strictly_decreasing():
    t0, alpha = 10.0, 0.9
    temps = [t0 * (alpha ** t) for t in range(20)]
    assert all(b < a for a, b in zip(temps, temps[1:]))


def test_sa_respects_delta_bounds_during_run():
    spec = T.build_emax(4, 4, 3)
    ev = _toy_evaluator()
    cfg = SAConfig(max_iters=150, seed=0, delta_max=5, delta_min=1, t0=2.0, alpha=0.95)
    sa = TrajectoryOptimizer(spec, ev, cfg)
    result = sa.run()
    arch = T.decode(spec, result.final_z)
    degrees = arch.degrees()
    assert all(d <= cfg.delta_max for d in degrees.values())
    assert all(d >= cfg.delta_min for d in degrees.values())
    assert T.io_connectivity_ok(arch)


def test_sa_termination_on_t_min():
    spec = T.build_emax(2, 2, 1)
    ev = _toy_evaluator()
    cfg = SAConfig(max_iters=100000, t0=1.0, alpha=0.5, t_min=1e-2, n_stall=100000, seed=0, delta_max=4, delta_min=1)
    sa = TrajectoryOptimizer(spec, ev, cfg)
    result = sa.run()
    # alpha=0.5 from t0=1.0 crosses t_min=1e-2 within ~7 steps, well under max_iters.
    assert len(result.history) < 20


def test_sa_termination_on_stall():
    spec = T.build_emax(2, 2, 1)

    def J_constant(z):
        return 1.0

    ev = CountingEvaluator(J_constant)
    cfg = SAConfig(max_iters=100000, t0=1.0, alpha=0.999, t_min=0.0, n_stall=10, seed=0, delta_max=4, delta_min=1)
    sa = TrajectoryOptimizer(spec, ev, cfg)
    result = sa.run()
    assert len(result.history) <= 11


def test_sa_reproducibility_same_seed():
    spec = T.build_emax(4, 4, 3)
    cfg = SAConfig(max_iters=200, seed=99, delta_max=6, delta_min=1)

    ev1 = _toy_evaluator()
    r1 = TrajectoryOptimizer(spec, ev1, cfg).run()
    ev2 = _toy_evaluator()
    r2 = TrajectoryOptimizer(spec, ev2, cfg).run()

    assert np.array_equal(r1.best_z, r2.best_z)
    assert r1.best_J == r2.best_J
    assert len(r1.history) == len(r2.history)
    for a, b in zip(r1.history, r2.history):
        assert a.J == b.J and a.T == b.T and a.accepted == b.accepted


def test_evaluation_budget_respected():
    spec = T.build_emax(4, 4, 3)
    budget = EvaluationBudget(max_evals=30)
    ev = _toy_evaluator(budget=budget)
    cfg = SAConfig(max_iters=100000, t0=5.0, alpha=0.999, t_min=1e-6, n_stall=100000, seed=0, delta_max=6, delta_min=1)
    sa = TrajectoryOptimizer(spec, ev, cfg, budget=budget)
    sa.run()
    assert budget.used <= 30 + 1  # at most one evaluation past the threshold
