"""A5.1/A5.2 architecture search, actually run on MNIST-5 for the first time.

Context (see docs/actividad_5_1.tex / actividad_5_2.tex and .claude/HANDOFF.md):
the GA/SA/hybrid/memetic machinery in ``oscnet.optimization`` was fully
implemented and unit-tested at XOR/toy-Iris scale, but its own design docs
say plainly that it was never actually executed on MNIST -- that stage was
always deferred. This script closes that gap with one honest, budget-bounded
run: not a from-scratch tuning sweep (out of scope for a single session),
but a real search over MNIST-5's admissible topology superset, using the
exact same data pipeline (PCA 784->30, N_h=20, 300 samples/class,
80/20 split) already validated in
``notebooks/xor_iris_mnist_ep.ipynb``'s plain-EP MNIST-5 baseline
(test accuracy 0.747 there, with the all-to-all I-H/H-O/I-O architecture),
so the search's winner can be compared directly against that fixed-topology
baseline.

Concrete audit finding fixed here (not a library bug, a usage pitfall):
``ArchitectureEvaluator``'s edge-count penalty ``mu1`` defaults to 0.01,
calibrated implicitly for XOR/Iris-scale |E_max| (5-22 edges, so mu1*n_edges
stays in [0, 0.2] -- comparable to the loss term). At MNIST-5 scale
(|E_max|=1050 for N_in=30, N_h=20, N_out=5), the SAME default would let the
edge penalty reach mu1*n_edges=10.5 -- two orders of magnitude larger than
the [0,1]-ranged loss term it is supposed to balance, so the search would
almost entirely optimize for "fewer edges" and ignore accuracy. This script
instead scales the penalty by 1/|E_max| (a density penalty, scale-invariant
across problem sizes) rather than reusing the raw default.

Results (full details and diagnosis in .claude/auditoria_A5_2026-09-20.md):
a first run with the library's stock ``FAST`` fidelity (n_epochs=1,
n_samples=16) converged (by stagnation, not budget exhaustion) to a
20%-density architecture that only reached 31.0% test accuracy after an
honest full retrain -- barely above the 20% chance rate, far below the
74.7% all-to-all baseline. Retuning the fidelity to the ``FAST_MNIST``
preset below (more samples/epochs, a less noisy ranking signal), a denser
random initialization (``rho0=0.35``), and a larger promotion fraction
(kept in this file) improved that to 38.7% test accuracy at 32% density --
a real gain, confirming fidelity noise was a genuine contributing factor,
but still well short of the dense baseline. This is reported here as an
honest, budget-bounded first data point, not a closed/tuned result: the
audit document lists concrete next steps (much larger search budget run in
the background rather than interactively, warm-starting from the
all-to-all architecture instead of a random Bernoulli init, enabling the
free structural prefilter, and trying the hybrid/memetic schemes, none of
which were exercised here).

Run: python examples/mnist5_architecture_search.py
"""

from __future__ import annotations

import time

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

from oscnet.experiments import general_ep as gep
from oscnet.optimization import (
    ArchitectureEvaluator,
    EvaluationBudget,
    FidelityConfig,
    FULL,
    GAConfig,
    PopulationOptimizer,
    STANDARD,
    SuccessiveHalvingConfig,
    SuccessiveHalvingEvaluator,
    TopologySpec,
    z_to_masks,
)

# Audit finding: the library's stock FAST preset (n_epochs=1, n_samples=16,
# steps_free=15) was calibrated implicitly for XOR/toy-Iris (a handful of
# samples, few classes). At MNIST-5 scale (1200 train samples, 5 classes),
# 16 samples is ~1.3% of the training set and gives an extremely noisy
# accuracy/loss signal for ranking hundreds of candidate architectures --
# a first run using the stock FAST preset (kept in git history/this file's
# earlier revision) converged the GA to a 20%-density architecture that only
# reached 31% test accuracy after a full retrain, far below the 74.7%
# all-to-all baseline. This tailored preset trades a bit of the FAST stage's
# cheapness for a much less noisy ranking signal (more samples, one more
# epoch), while still staying far cheaper than STANDARD/FULL.
FAST_MNIST = FidelityConfig(
    name="fast_mnist", n_epochs=2, n_samples=200, steps_free=20, steps_nudge=10, weight=0.5,
)

N_COMPONENTS = 30
N_H = 20
N_OUT = 5
N_PER_CLASS = 300
RNG_SEED = 0


def stratified_subsample(X, y, classes, n_per_class, seed):
    """Matches notebooks/xor_iris_mnist_ep.ipynb's own ``stratified_subsample``
    exactly, including the final ``rng.shuffle`` -- an earlier revision of
    this function omitted that shuffle, which left the per-class blocks in
    array order. ``sklearn.train_test_split(..., stratify=...)`` computes
    its stratified split from each class's *positions* in the array, so
    without the shuffle it silently produced a different (still valid, but
    NOT reproducible against the notebook's own 0.747 MNIST-5 baseline)
    train/test split despite using the identical ``random_state`` -- this
    was caught by the PCA-dimension sweep's N=30 case landing at 0.563
    instead of ~0.75; see .claude/auditoria_A5_2026-09-20.md."""
    rng = np.random.default_rng(seed)
    idx = []
    for c in classes:
        c_idx = np.where(y == c)[0]
        idx.append(rng.choice(c_idx, size=min(n_per_class, len(c_idx)), replace=False))
    idx = np.concatenate(idx)
    rng.shuffle(idx)
    return X[idx], y[idx]


def to_phase_robust(Z, lo, hi):
    Zc = np.clip(Z, lo, hi)
    frac = (Zc - lo) / np.clip(hi - lo, 1e-9, None)
    return frac * np.pi  # map to [0, pi], same convention as the notebook


def load_mnist5():
    mnist = fetch_openml("mnist_784", version=1, as_frame=False, cache=True)
    X, y = mnist.data.astype(float), mnist.target.astype(int)
    X5, y5 = stratified_subsample(X, y, range(N_OUT), N_PER_CLASS, seed=RNG_SEED)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X5, y5, test_size=0.2, random_state=RNG_SEED, stratify=y5
    )
    pca = PCA(n_components=N_COMPONENTS, whiten=True, random_state=RNG_SEED).fit(Xtr_raw)
    Ztr, Zte = pca.transform(Xtr_raw), pca.transform(Xte_raw)
    lo, hi = np.percentile(Ztr, 2, axis=0), np.percentile(Ztr, 98, axis=0)
    theta_tr, theta_te = to_phase_robust(Ztr, lo, hi), to_phase_robust(Zte, lo, hi)
    return theta_tr, ytr, theta_te, yte


def main():
    print("Cargando MNIST-5 (PCA 784->30, 300/clase, 80/20 split)...")
    theta_tr, ytr, theta_te, yte = load_mnist5()
    print(f"train={theta_tr.shape[0]}  test={theta_te.shape[0]}")

    spec = TopologySpec(n_in=N_COMPONENTS, n_h=N_H, n_out=N_OUT)
    print(f"|E_max| = {spec.n_emax}")

    # Density penalty, scale-invariant across |E_max| -- see module
    # docstring. 0.05 chosen so a fully-dense architecture (n_edges=n_emax)
    # costs 0.05 in J, i.e. a minor tie-breaker against the [0,1] loss term,
    # not a dominant term.
    mu1_density = 0.05 / spec.n_emax

    budget = EvaluationBudget(max_evals=600)
    search_evaluator = ArchitectureEvaluator(
        spec=spec, X=theta_tr, y=ytr, fidelity=FAST_MNIST, mu1=mu1_density,
        seed=RNG_SEED, budget=budget, use_io=True,
    )
    promotion = SuccessiveHalvingEvaluator(
        spec=spec, X=theta_tr, y=ytr,
        config=SuccessiveHalvingConfig(fidelities=(STANDARD, FULL), promote_fraction=(0.4,)),
        mu1=mu1_density, seed=RNG_SEED, use_io=True,
    )
    ga_config = GAConfig(
        pop_size=24, n_elite=3, tournament_k=3, p_crossover=0.9,
        rho0=0.35, g_max=20, g_stall=10, seed=RNG_SEED,
    )
    optimizer = PopulationOptimizer(
        spec, search_evaluator, ga_config, budget=budget,
        promotion=promotion, promote_fraction=0.4,
    )

    t0 = time.time()
    result = optimizer.run()
    wall = time.time() - t0
    print(f"GA terminada en {wall:.1f}s, {budget.used:.1f} evaluaciones equivalentes, "
          f"{len(result.history)} generaciones.")

    best_z = result.best_z
    n_edges = int(best_z.sum())
    print(f"Mejor arquitectura: {n_edges}/{spec.n_emax} aristas "
          f"({100 * n_edges / spec.n_emax:.1f}% de E_max), J={-result.best_fitness:.4f}")

    # Final, honest retrain+evaluation of the winning architecture at FULL
    # fidelity on the *test* split (search itself never sees test data).
    masks = z_to_masks(spec, best_z)
    use_hh = bool(np.any(masks["mask_hh"]))
    use_oo = bool(np.any(masks["mask_oo"]))
    P = gep.init_params(N_COMPONENTS, N_H, N_OUT, seed=RNG_SEED, use_io=True, use_hh=use_hh, use_oo=use_oo, **masks)
    for _ in range(FULL.n_epochs):
        gep.train_epoch(
            theta_tr, ytr, P, N_H, N_OUT, eta=0.5, beta=0.2,
            t_free=FULL.t_free, t_nudge=FULL.t_nudge,
            steps_free=FULL.steps_free, steps_nudge=FULL.steps_nudge,
            use_io=True, update_hh=use_hh, update_oo=use_oo, **masks,
        )
    acc_train, _, _, _ = gep.evaluate(theta_tr, ytr, P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    acc_test, pred_test, _, _ = gep.evaluate(theta_te, yte, P, N_H, N_OUT, t_span=(0, 8), n_steps=40)

    print(f"\nArquitectura ganadora, reentrenada FULL sobre train completo:")
    print(f"  train acc = {acc_train:.3f}   test acc = {acc_test:.3f}  (azar = {1/N_OUT:.2f})")
    print(f"  [referencia] EP puro, topologia completa (notebook A4.2): test acc = 0.747")


if __name__ == "__main__":
    main()
