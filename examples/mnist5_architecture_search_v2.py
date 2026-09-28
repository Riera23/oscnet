"""A5.1/A5.2 on MNIST-5, second iteration: warm-started GA + structural
prefilter + larger budget, plus an A5.1 memetic baseline on the fixed
all-to-all architecture.

Builds directly on ``mnist5_architecture_search.py`` (see its docstring and
``.claude/auditoria_A5_2026-09-20.md`` for the first two runs: 31.0% then
38.7% test accuracy, both well below the 74.7% all-to-all EP baseline).
Three changes, each one of the concrete next steps that audit recommended:

1. **Warm start**: instead of purely random Bernoulli(rho0) individuals,
   the initial population is seeded with a few high-density variants of the
   *exact* I-H/H-O/I-O-only topology the 74.7% baseline uses (no H-H/O-O),
   so the search starts from the neighborhood of a known-good solution
   instead of exploring 1050 bits from scratch.
2. **Structural prefilter** (``ArchitectureEvaluator(prefilter=True)``):
   free (no EP) rejection of candidates that fail I-O connectivity or the
   nominal spectral-margin sign-sufficiency check, before spending any
   fidelity budget on them -- not used in either of the first two runs.
3. **Larger budget** (~4x the second run) and a small **A5.1 memetic
   baseline**: ``MemeticOptimizer`` (population of continuous EP parameters
   for one FIXED architecture) run on the same all-to-all topology as the
   74.7% baseline, to test -- for the first time -- whether A5.1's scheme
   improves on plain single-run EP for a topology already known to work,
   independently of the topology-search question A5.2 asks.

Run: python examples/mnist5_architecture_search_v2.py
"""

from __future__ import annotations

import time

import numpy as np

from oscnet.experiments import general_ep as gep
from oscnet.optimization import (
    ArchitectureEvaluator,
    EPRecipe,
    EvaluationBudget,
    FidelityConfig,
    FULL,
    GAConfig,
    MemeticConfig,
    PopulationOptimizer,
    STANDARD,
    SuccessiveHalvingConfig,
    SuccessiveHalvingEvaluator,
    TopologySpec,
    train_architecture_memetic,
    z_to_masks,
)

from mnist5_architecture_search import (
    FAST_MNIST,
    N_COMPONENTS,
    N_H,
    N_OUT,
    RNG_SEED,
    load_mnist5,
)


def warm_start_population(spec: TopologySpec, pop_size: int, rng: np.random.Generator) -> np.ndarray:
    """A few high-density variants of the exact I-H/H-O/I-O-only baseline
    topology (no H-H/O-O), plus random Bernoulli(0.35) fill for the rest of
    the population -- see module docstring, point 1."""
    baseline = np.zeros(spec.n_emax, dtype=np.int8)
    for name in ("IH", "HO", "IO"):
        start, end = spec.block_slices[name]
        baseline[start:end] = 1

    pop = np.zeros((pop_size, spec.n_emax), dtype=np.int8)
    pop[0] = baseline  # the exact known-good (74.7%) topology, unperturbed
    n_warm = min(5, pop_size)
    for i in range(1, n_warm):
        # Thin the baseline by a small random fraction (5-25%), still deep
        # in the "known good neighborhood" but not identical copies.
        drop_frac = rng.uniform(0.05, 0.25)
        z = baseline.copy()
        on = np.where(z == 1)[0]
        n_drop = int(len(on) * drop_frac)
        drop_idx = rng.choice(on, size=n_drop, replace=False)
        z[drop_idx] = 0
        pop[i] = z
    for i in range(n_warm, pop_size):
        pop[i] = (rng.random(spec.n_emax) < 0.35).astype(np.int8)
    return pop


def run_topology_search(theta_tr, ytr, theta_te, yte, spec: TopologySpec) -> None:
    mu1_density = 0.05 / spec.n_emax
    budget = EvaluationBudget(max_evals=900)

    search_evaluator = ArchitectureEvaluator(
        spec=spec, X=theta_tr, y=ytr, fidelity=FAST_MNIST, mu1=mu1_density,
        seed=RNG_SEED, budget=budget, use_io=True,
        prefilter=True,  # free (no EP) rejection -- not used in prior runs
    )
    promotion = SuccessiveHalvingEvaluator(
        spec=spec, X=theta_tr, y=ytr,
        config=SuccessiveHalvingConfig(fidelities=(STANDARD, FULL), promote_fraction=(0.4,)),
        mu1=mu1_density, seed=RNG_SEED, use_io=True,
    )
    ga_config = GAConfig(
        pop_size=24, n_elite=3, tournament_k=3, p_crossover=0.9,
        rho0=0.35, g_max=30, g_stall=12, seed=RNG_SEED,
    )
    optimizer = PopulationOptimizer(
        spec, search_evaluator, ga_config, budget=budget,
        promotion=promotion, promote_fraction=0.4,
    )

    rng = np.random.default_rng(RNG_SEED)
    pop = warm_start_population(spec, ga_config.pop_size, rng)
    fitness = np.array([-optimizer._eval(z) for z in pop])
    best_fitness = float(np.max(fitness))
    best_z = pop[int(np.argmax(fitness))].copy()
    stall = 0

    t0 = time.time()
    gen = 0
    for gen in range(1, ga_config.g_max + 1):
        if budget.exhausted():
            break
        pop, fitness = optimizer.step(pop, fitness)
        gen_best = float(np.max(fitness))
        if gen_best > best_fitness:
            best_fitness, best_z, stall = gen_best, pop[int(np.argmax(fitness))].copy(), 0
        else:
            stall += 1
        if stall >= ga_config.g_stall:
            break
    wall = time.time() - t0

    # Same end-of-run promotion PopulationOptimizer.run() would do.
    order = np.argsort(-fitness)
    n_promote = max(1, int(round(len(order) * 0.4)))
    promoted = promotion.run([pop[i] for i in order[:n_promote]])
    if promoted:
        best_result = min(promoted, key=lambda r: r.J)
        if best_result.J < -best_fitness:
            best_z, best_fitness = best_result.z, -best_result.J

    n_edges = int(best_z.sum())
    print(f"\n[Búsqueda de topología, warm-start+prefiltro] {wall:.1f}s, "
          f"{budget.used:.1f} evaluaciones equivalentes, {gen} generaciones.")
    print(f"Mejor arquitectura: {n_edges}/{spec.n_emax} aristas "
          f"({100 * n_edges / spec.n_emax:.1f}% de E_max), J={-best_fitness:.4f}")

    masks = z_to_masks(spec, best_z)
    use_hh, use_oo = bool(np.any(masks["mask_hh"])), bool(np.any(masks["mask_oo"]))
    P = gep.init_params(N_COMPONENTS, N_H, N_OUT, seed=RNG_SEED, use_io=True, use_hh=use_hh, use_oo=use_oo, **masks)
    for _ in range(FULL.n_epochs):
        gep.train_epoch(
            theta_tr, ytr, P, N_H, N_OUT, eta=0.5, beta=0.2,
            t_free=FULL.t_free, t_nudge=FULL.t_nudge,
            steps_free=FULL.steps_free, steps_nudge=FULL.steps_nudge,
            use_io=True, update_hh=use_hh, update_oo=use_oo, **masks,
        )
    acc_train, _, _, _ = gep.evaluate(theta_tr, ytr, P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    acc_test, _, _, _ = gep.evaluate(theta_te, yte, P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    print(f"Reentrenada FULL: train acc = {acc_train:.3f}   test acc = {acc_test:.3f}")


def run_memetic_baseline(theta_tr, ytr, theta_te, yte, spec: TopologySpec) -> None:
    """A5.1: population-of-lambdas + EP local search, on the FIXED
    all-to-all (I-H/H-O/I-O) topology -- never run before this session."""
    cfg = MemeticConfig(n_pop=10, n_elite=2, e_ep=2, g_max=15, minibatch_size=200, seed=RNG_SEED)
    recipe = EPRecipe(eta=1.2, beta=0.3, steps_free=30, steps_nudge=15)

    t0 = time.time()
    best_P, result = train_architecture_memetic(spec, {}, theta_tr, ytr, memetic_config=cfg, recipe=recipe)
    wall = time.time() - t0

    acc_train, _, _, _ = gep.evaluate(theta_tr, ytr, best_P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    acc_test, _, _, _ = gep.evaluate(theta_te, yte, best_P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    print(f"\n[Memético A5.1, topología fija todos-con-todos] {wall:.1f}s")
    print(f"train acc = {acc_train:.3f}   test acc = {acc_test:.3f}   "
          f"[referencia] EP simple (notebook): test acc = 0.747")


def main():
    print("Cargando MNIST-5 (PCA 784->30, 300/clase, 80/20 split)...")
    theta_tr, ytr, theta_te, yte = load_mnist5()
    spec = TopologySpec(n_in=N_COMPONENTS, n_h=N_H, n_out=N_OUT)
    print(f"train={theta_tr.shape[0]}  test={theta_te.shape[0]}  |E_max|={spec.n_emax}")

    run_topology_search(theta_tr, ytr, theta_te, yte, spec)
    run_memetic_baseline(theta_tr, ytr, theta_te, yte, spec)


if __name__ == "__main__":
    main()
