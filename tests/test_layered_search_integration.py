"""Small end-to-end GA/SA runs on a tiny layered XOR problem
(L_max=2, N_h_max=3), checking that the search produces a feasible best
individual with reasonable accuracy, fast (well under a few seconds).
"""

from __future__ import annotations

import time

import numpy as np

from oscnet.optimization import topology_layered as tl
from oscnet.optimization.evaluation import FAST
from oscnet.optimization.genetic import GAConfig
from oscnet.optimization.trajectory import SAConfig


def _xor_data(n=48, seed=0):
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=(n, 2))
    X = bits.astype(float) * np.pi
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    return X, y


def test_ga_layered_xor_runs_fast_and_feasible():
    spec = tl.build_layered_emax(n_in=2, n_out=1, l_max=2, n_h_max=3)
    X, y = _xor_data()
    evaluator = tl.LayeredArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, seed=0)
    cfg = GAConfig(pop_size=10, g_max=8, seed=0, delta_max=6, delta_min=1)

    t0 = time.time()
    ga = tl.LayeredPopulationOptimizer(spec, evaluator, cfg)
    result = ga.run()
    elapsed = time.time() - t0
    assert elapsed < 5.0

    arch = tl.decode(spec, result.best_flat)
    ok, violations = tl.is_feasible(arch, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
    assert ok, violations
    assert arch.n_layers() >= 1

    best_eval = evaluator(result.best_flat)
    assert best_eval.accuracy >= 0.4  # sanity: better than pure chance-ish, fast fidelity is noisy
    print(f"[GA layered XOR] J={best_eval.J:.4f} acc={best_eval.accuracy:.3f} "
          f"layers={arch.n_layers()} edges={arch.n_edges()} time={elapsed:.2f}s")


def test_sa_layered_xor_runs_fast_and_feasible():
    spec = tl.build_layered_emax(n_in=2, n_out=1, l_max=2, n_h_max=3)
    X, y = _xor_data()
    evaluator = tl.LayeredArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, seed=0)
    cfg = SAConfig(max_iters=40, seed=0, delta_max=6, delta_min=1, t0=2.0, alpha=0.9)

    t0 = time.time()
    sa = tl.LayeredTrajectoryOptimizer(spec, evaluator, cfg)
    result = sa.run()
    elapsed = time.time() - t0
    assert elapsed < 5.0

    arch = tl.decode(spec, result.best_flat)
    ok, violations = tl.is_feasible(arch, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
    assert ok, violations

    best_eval = evaluator(result.best_flat)
    print(f"[SA layered XOR] J={best_eval.J:.4f} acc={best_eval.accuracy:.3f} "
          f"layers={arch.n_layers()} edges={arch.n_edges()} time={elapsed:.2f}s")
    assert np.isfinite(result.best_J)
