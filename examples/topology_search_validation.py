"""Sanity/coherence check for A5.2 architecture search (docs/actividad_5_2.tex):
runs GA alone, SA alone, and the interleaved hybrid (Scheme B) on XOR and a
small synthetic Iris-like dataset, and reports best J, final loss/accuracy,
edge count, evaluations used, wall time, and the fitness-vs-evaluations
convergence trace for each. This is a fast qualitative check (seconds, not
minutes), not a scientific benchmark -- no claim of one method's superiority
is made or implied, per the spec's Observacion `hibrido-topologia-hipotesis`.

Does NOT touch MNIST (see docs/actividad_5_2.tex Sec. `mnist-52`: fidelity
multiple is a *necessary*, not optional, condition of viability at that
scale -- out of scope for a fast example script).

Run: python examples/topology_search_validation.py
"""

from __future__ import annotations

import time

import numpy as np

from oscnet.optimization import (
    FAST,
    ArchitectureEvaluator,
    EvaluationBudget,
    GAConfig,
    HybridConfig,
    HybridOptimizer,
    PopulationOptimizer,
    SAConfig,
    TrajectoryOptimizer,
    build_emax,
    decode,
)


def xor_data(n=60, seed=0):
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=(n, 2))
    theta_in = bits.astype(float) * np.pi
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    return theta_in, y


def iris_like_data(n=45, n_in=4, n_out=3, seed=0):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, n_out, size=n)
    centers = rng.uniform(0, 2 * np.pi, size=(n_out, n_in))
    theta_in = np.mod(centers[y] + rng.normal(scale=0.3, size=(n, n_in)), 2 * np.pi)
    return theta_in, y


def run_one(name, spec, X, y, max_evals, seed):
    print(f"\n=== {name} ===")
    results = {}

    for method in ("GA", "SA", "Hybrid-B"):
        budget = EvaluationBudget(max_evals=max_evals)
        evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, budget=budget, seed=seed)
        t0 = time.time()

        if method == "GA":
            cfg = GAConfig(pop_size=10, g_max=30, seed=seed, delta_max=min(spec.n_h + spec.n_out + spec.n_in, 8), delta_min=1)
            opt = PopulationOptimizer(spec, evaluator, cfg, budget=budget)
            result = opt.run()
            best_z = result.best_z
            trace = [(rec.n_evaluations, rec.best_fitness) for rec in result.history]
        elif method == "SA":
            cfg = SAConfig(max_iters=max_evals, seed=seed, delta_max=min(spec.n_h + spec.n_out + spec.n_in, 8), delta_min=1, t0=2.0, alpha=0.97)
            opt = TrajectoryOptimizer(spec, evaluator, cfg, budget=budget)
            result = opt.run()
            best_z = result.best_z
            trace = [(rec.iteration, -rec.best_J) for rec in result.history]
        else:
            ga_cfg = GAConfig(pop_size=10, g_max=30, seed=seed, delta_max=min(spec.n_h + spec.n_out + spec.n_in, 8), delta_min=1)
            sa_cfg = SAConfig(max_iters=20, seed=seed, delta_max=ga_cfg.delta_max, delta_min=1)
            hy_cfg = HybridConfig(scheme="B", n_refinar=2, n_sa_steps=5, frequency=2, seed=seed)
            opt = HybridOptimizer(spec, evaluator, ga_cfg, sa_cfg, hy_cfg, budget=budget)
            result = opt.run()
            best_z = result.best_z
            trace = [(rec.n_evaluations, rec.best_fitness) for rec in result.history]

        elapsed = time.time() - t0
        best_eval = evaluator(best_z)
        arch = decode(spec, best_z)

        print(f"[{method}] best J={best_eval.J:.4f}  loss={best_eval.loss:.4f}  "
              f"acc={best_eval.accuracy:.3f}  |E|={arch.n_edges()}  "
              f"evals={budget.used:.1f}  time={elapsed:.2f}s")
        print(f"[{method}] convergence trace (n_evals, best_fitness), first/last 3: "
              f"{trace[:3]} ... {trace[-3:]}")

        results[method] = dict(J=best_eval.J, loss=best_eval.loss, accuracy=best_eval.accuracy,
                                n_edges=arch.n_edges(), evals=budget.used, time=elapsed, trace=trace)
    return results


def main():
    xor_spec = build_emax(n_in=2, n_h=2, n_out=1)
    X_xor, y_xor = xor_data()
    run_one("XOR", xor_spec, X_xor, y_xor, max_evals=150, seed=0)

    iris_spec = build_emax(n_in=4, n_h=4, n_out=3)
    X_iris, y_iris = iris_like_data()
    run_one("small-Iris (synthetic)", iris_spec, X_iris, y_iris, max_evals=250, seed=1)


if __name__ == "__main__":
    main()
