"""Sanity/coherence check for the layered/sequential architecture search
extension (``oscnet.optimization.topology_layered`` -- see cambios.md,
"Estructura en capas multiples"): runs GA alone, SA alone, and GA with
end-of-run successive-halving promotion (see cambios.md, "Promocion
progresiva de fidelidad") on a small layered XOR problem
(L_max=2, N_h_max=3), reporting best J, loss/accuracy, edge count, and
number of active hidden layers found. Fast (seconds), no MNIST -- mirrors
the style of ``examples/topology_search_validation.py`` for the flat
tripartite model.

Run: python examples/layered_topology_search_validation.py
"""

from __future__ import annotations

import time

import numpy as np

from oscnet.optimization import topology_layered as tl
from oscnet.optimization.evaluation import FAST, STANDARD, EvaluationBudget, SuccessiveHalvingConfig, SuccessiveHalvingEvaluator
from oscnet.optimization.genetic import GAConfig
from oscnet.optimization.trajectory import SAConfig


def xor_data(n=60, seed=0):
    rng = np.random.default_rng(seed)
    bits = rng.integers(0, 2, size=(n, 2))
    X = bits.astype(float) * np.pi
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    return X, y


def main():
    spec = tl.build_layered_emax(n_in=2, n_out=1, l_max=2, n_h_max=3)
    X, y = xor_data()
    delta_max = 6

    print(f"=== Layered XOR search (L_max={spec.l_max}, N_h_max={spec.n_h_max}, "
          f"|E_max_layered|={spec.n_emax}, n_geno={spec.n_geno}) ===")

    # -- GA alone (fixed FAST fidelity throughout) --------------------------
    budget = EvaluationBudget(max_evals=120)
    evaluator = tl.LayeredArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, budget=budget, seed=0)
    cfg = GAConfig(pop_size=10, g_max=12, seed=0, delta_max=delta_max, delta_min=1)
    t0 = time.time()
    ga = tl.LayeredPopulationOptimizer(spec, evaluator, cfg, budget=budget)
    ga_result = ga.run()
    elapsed = time.time() - t0
    arch = tl.decode(spec, ga_result.best_flat)
    best_eval = evaluator(ga_result.best_flat)
    print(f"[GA]        best J={best_eval.J:.4f}  acc={best_eval.accuracy:.3f}  "
          f"|E|={arch.n_edges()}  layers={arch.n_layers()}  evals={budget.used:.1f}  time={elapsed:.2f}s")

    # -- SA alone -------------------------------------------------------------
    budget2 = EvaluationBudget(max_evals=120)
    evaluator2 = tl.LayeredArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, budget=budget2, seed=1)
    sa_cfg = SAConfig(max_iters=120, seed=1, delta_max=delta_max, delta_min=1, t0=2.0, alpha=0.95)
    t0 = time.time()
    sa = tl.LayeredTrajectoryOptimizer(spec, evaluator2, sa_cfg, budget=budget2)
    sa_result = sa.run()
    elapsed = time.time() - t0
    arch2 = tl.decode(spec, sa_result.best_flat)
    best_eval2 = evaluator2(sa_result.best_flat)
    print(f"[SA]        best J={best_eval2.J:.4f}  acc={best_eval2.accuracy:.3f}  "
          f"|E|={arch2.n_edges()}  layers={arch2.n_layers()}  evals={budget2.used:.1f}  time={elapsed:.2f}s")

    # -- GA + successive-halving end-of-run promotion (FAST -> STANDARD) ----
    # ``SuccessiveHalvingEvaluator`` is representation-agnostic via its
    # ``evaluator_factory`` hook (see cambios.md): pass it a factory that
    # builds a ``LayeredArchitectureEvaluator`` for each rung, and the exact
    # same ladder mechanism used for the flat tripartite model applies here.
    budget3 = EvaluationBudget(max_evals=150)
    evaluator3 = tl.LayeredArchitectureEvaluator(spec, X, y, fidelity=FAST, mu1=0.01, budget=budget3, seed=2)
    cfg3 = GAConfig(pop_size=10, g_max=12, seed=2, delta_max=delta_max, delta_min=1)
    t0 = time.time()
    ga3 = tl.LayeredPopulationOptimizer(spec, evaluator3, cfg3, budget=budget3)
    ga3_result = ga3.run()

    def factory(fidelity):
        return tl.LayeredArchitectureEvaluator(spec, X, y, fidelity=fidelity, mu1=0.01, budget=budget3, seed=2)

    promotion = SuccessiveHalvingEvaluator(
        spec=spec, X=X, y=y, evaluator_factory=factory,
        config=SuccessiveHalvingConfig(fidelities=(FAST, STANDARD), promote_fraction=(1.0,)),
    )
    order = np.argsort(-ga3_result.final_fitness)
    top = order[: max(2, len(order) // 2)]
    cand = [ga3_result.final_population[i] for i in top]
    best_promoted = promotion.best(cand)
    elapsed = time.time() - t0
    arch3 = tl.decode(spec, best_promoted.flat)
    print(f"[GA+promote] best J={best_promoted.J:.4f}  acc={best_promoted.accuracy:.3f}  "
          f"fidelity={best_promoted.fidelity}  |E|={arch3.n_edges()}  layers={arch3.n_layers()}  "
          f"evals={budget3.used:.1f}  time={elapsed:.2f}s")


if __name__ == "__main__":
    main()
