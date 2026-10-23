"""Final adopted metaheuristics scheme (GA over variable depth/width/
connectivity, topology_layered.py, evaluated directly with EP -- no cheap
proxy) run on MNIST-5, the same protocol already used for the flat GA in
notebooks/xor_iris_mnist_ep.ipynb and reported in docs/libro: MNIST real via
sklearn fetch_openml, 5 classes, 300 images/class, 80/20 split, PCA 784->30
whitened, phase encoding by [2,98] percentile.

The flat scheme used N_H=20 in a single hidden layer; here the search can
place those 20 oscillators across up to 2 layers, so l_max=2, n_h_max=10
(2*10=20, same total budget as the flat baseline) keeps the comparison fair.

Run: python benchmarks/layered_search_mnist5.py
"""

from __future__ import annotations

import time

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

from oscnet.experiments import general_ep as gep
from oscnet.optimization.evaluation import FULL, STANDARD
from oscnet.optimization.genetic import GAConfig
from oscnet.optimization.topology_layered import (
    LayeredArchitectureEvaluator,
    LayeredPopulationOptimizer,
    build_layered_emax,
    decode,
    z_to_masks,
)

RNG_SEED = 0
N_COMPONENTS = 30
N_PER_CLASS = 300
L_MAX = 2
N_H_MAX = 10


def stratified_subsample(X, y, classes, n_per_class, seed=0):
    rng = np.random.default_rng(seed)
    idxs = []
    for c in classes:
        ci = np.where(y == c)[0]
        idxs.append(rng.choice(ci, size=min(n_per_class, len(ci)), replace=False))
    idxs = np.concatenate(idxs)
    rng.shuffle(idxs)
    return X[idxs], y[idxs]


def to_phase_robust(Z, lo, hi):
    return np.pi * np.clip((Z - lo) / (hi - lo), 0.0, 1.0)


def main() -> None:
    print("Cargando MNIST...")
    mnist = fetch_openml("mnist_784", version=1, as_frame=False, cache=True)
    mnist_X, mnist_y = mnist.data.astype(float), mnist.target.astype(int)

    X5, y5 = stratified_subsample(mnist_X, mnist_y, range(5), N_PER_CLASS, seed=RNG_SEED)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X5, y5, test_size=0.2, random_state=RNG_SEED, stratify=y5
    )
    pca = PCA(n_components=N_COMPONENTS, whiten=True, random_state=RNG_SEED).fit(Xtr_raw)
    Ztr, Zte = pca.transform(Xtr_raw), pca.transform(Xte_raw)
    lo, hi = np.percentile(Ztr, 2, axis=0), np.percentile(Ztr, 98, axis=0)
    theta_tr, theta_te = to_phase_robust(Ztr, lo, hi), to_phase_robust(Zte, lo, hi)
    print(f"MNIST-5: {theta_tr.shape[0]} train, {theta_te.shape[0]} test, "
          f"PCA 784->{N_COMPONENTS} (var. explicada {pca.explained_variance_ratio_.sum():.2%})")

    spec = build_layered_emax(n_in=N_COMPONENTS, n_out=5, l_max=L_MAX, n_h_max=N_H_MAX)

    # mu1=0.002 (el default, calibrado para XOR/Iris con |E_max| entre 5 y 22)
    # resulta demasiado grande para un |E_max| de cientos en MNIST: domina la
    # pérdida de exactitud y la busqueda colapsa a una red casi desconectada
    # que no aprende nada (0.200 de exactitud, azar puro, en una corrida de
    # prueba). Igual que el GA plano histórico sobre MNIST (ver docs/libro),
    # se reescala mu1 con el tamaño real del espacio de aristas del problema.
    mu1 = 0.05 / spec.n_emax
    print(f"|E_max|={spec.n_emax}, mu1 reescalado={mu1:.6f}")
    # FAST fidelity (1 epoca, 16 muestras) resulto en una senal de fitness
    # demasiado ruidosa para 5 clases: incluso con mu1=0 el GA convergia a
    # arquitecturas con 1-4 aristas de salida por clase (de 10 posibles) y
    # nunca superaba el azar al reentrenar. STANDARD (5 epocas, 64 muestras,
    # mas pasos de integracion) da una senal mas confiable a costa de ~0.8s
    # por evaluacion en vez de ~0.05s.
    evaluator = LayeredArchitectureEvaluator(
        spec, theta_tr, ytr, fidelity=STANDARD, mu1=mu1, seed=RNG_SEED,
    )
    cfg = GAConfig(pop_size=24, g_max=40, g_stall=20, rho0=0.35, seed=RNG_SEED)

    print("Corriendo GA por capas (STANDARD fidelity)...")
    t0 = time.perf_counter()
    ga = LayeredPopulationOptimizer(spec, evaluator, cfg)
    result = ga.run()
    dt = time.perf_counter() - t0
    print(f"GA listo en {dt:.1f}s. best_fitness(FAST)={result.best_fitness:.4f}")

    arch = decode(spec, result.best_flat)
    print(f"Arquitectura ganadora: {arch.n_layers()} capas activas, {arch.n_edges()} aristas")

    # Full re-train + evaluate on the real test set, same protocol as the flat baseline.
    masks = z_to_masks(spec, result.best_flat)
    n_h = spec.n_h_flat
    P = gep.init_params(
        N_COMPONENTS, n_h, 5, seed=RNG_SEED, use_io=False, use_hh=True, use_oo=False,
        mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
    )
    for ep_i in range(FULL.n_epochs * 4):  # longer final fit, matches "receta larga" spirit
        gep.train_epoch(
            theta_tr, ytr, P, n_h, 5, eta=1.2, beta=0.3,
            t_free=FULL.t_free, t_nudge=FULL.t_nudge,
            steps_free=FULL.steps_free, steps_nudge=FULL.steps_nudge,
            use_io=False, update_hh=True, update_oo=False,
            mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
        )
        if ep_i % 10 == 0:
            acc_tr, _, _, _ = gep.evaluate(theta_tr, ytr, P, n_h, 5)
            print(f"  epoch {ep_i}: train_acc={acc_tr:.3f}")

    acc_tr, _, _, _ = gep.evaluate(theta_tr, ytr, P, n_h, 5)
    acc_te, _, _, _ = gep.evaluate(theta_te, yte, P, n_h, 5)
    print(f"RESULTADO FINAL -- esquema por capas, MNIST-5: train={acc_tr:.3f} test={acc_te:.3f}")
    print(f"Arquitectura: {arch.n_layers()} capas, {arch.n_edges()} aristas, "
          f"vs. {N_COMPONENTS*N_H_MAX*L_MAX} posibles en el presupuesto plano equivalente")


if __name__ == "__main__":
    main()
