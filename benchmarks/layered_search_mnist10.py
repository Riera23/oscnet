"""Final adopted metaheuristics scheme (GA over variable depth/width/
connectivity, topology_layered.py, evaluated directly with EP -- no cheap
proxy) run on MNIST-10, mirroring benchmarks/layered_search_mnist5.py so
the metaheuristics chapter does not have a gap between the two MNIST
subsets: MNIST real via sklearn fetch_openml, 10 classes, 300 images/class,
80/20 split, PCA 784->30 whitened, phase encoding by [2,98] percentile.

First attempt (N_COMPONENTS=30, n_h_max=10, 20-oscillator budget) gave a
near-chance result (test=0.113 vs 0.10 chance): the 30-component PCA basis
is likely an information bottleneck for 10-class separation, and MNIST-10
shares the same hidden budget as MNIST-5 while having twice the outputs.
Widened per user decision: N_COMPONENTS=100, l_max=3, n_h_max=18
(up to 3*18=54-oscillator budget) -- matches the widened
pareto_densidad_exactitud.py mnist10 config (n_in=100, n_h=35).

Run: python benchmarks/layered_search_mnist10.py
"""

from __future__ import annotations

import time

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

from oscnet.experiments import general_ep as gep
from oscnet.optimization.evaluation import STANDARD
from oscnet.optimization.genetic import GAConfig
from oscnet.optimization.topology_layered import (
    LayeredArchitectureEvaluator,
    LayeredPopulationOptimizer,
    build_layered_emax,
    decode,
    z_to_masks,
)

RNG_SEED = 0
N_COMPONENTS = 100
N_PER_CLASS = 300
L_MAX = 3
N_H_MAX = 18
N_CLASSES = 10
# Receta de referencia de MNIST-10 (ap_parametros.tex): 60 epocas, eta=1.2,
# beta=0.3, sin conexion directa -- la misma que la fila "eta igual" usada
# para comparar con y sin conexion directa en condiciones parejas.
FINAL_EPOCHS = 60
FINAL_ETA = 1.2
FINAL_BETA = 0.3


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

    X10, y10 = stratified_subsample(mnist_X, mnist_y, range(N_CLASSES), N_PER_CLASS, seed=RNG_SEED)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X10, y10, test_size=0.2, random_state=RNG_SEED, stratify=y10
    )
    pca = PCA(n_components=N_COMPONENTS, whiten=True, random_state=RNG_SEED).fit(Xtr_raw)
    Ztr, Zte = pca.transform(Xtr_raw), pca.transform(Xte_raw)
    lo, hi = np.percentile(Ztr, 2, axis=0), np.percentile(Ztr, 98, axis=0)
    theta_tr, theta_te = to_phase_robust(Ztr, lo, hi), to_phase_robust(Zte, lo, hi)
    print(f"MNIST-10: {theta_tr.shape[0]} train, {theta_te.shape[0]} test, "
          f"PCA 784->{N_COMPONENTS} (var. explicada {pca.explained_variance_ratio_.sum():.2%})")

    spec = build_layered_emax(n_in=N_COMPONENTS, n_out=N_CLASSES, l_max=L_MAX, n_h_max=N_H_MAX)

    # mu1 reescalado con |E_max|, misma correccion que en MNIST-5 (el
    # default 0.002, calibrado para XOR/Iris, colapsa la busqueda a redes
    # casi desconectadas en espacios de cientos o miles de aristas).
    mu1 = 0.05 / spec.n_emax
    print(f"|E_max|={spec.n_emax}, mu1 reescalado={mu1:.6f}")
    # FAST fidelity da señal demasiado ruidosa para 5 clases (ya visto en
    # MNIST-5); con 10 clases el problema es si acaso peor, asi que se usa
    # directamente STANDARD.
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

    # Reentrenamiento completo con la receta de referencia de MNIST-10.
    masks = z_to_masks(spec, result.best_flat)
    n_h = spec.n_h_flat
    P = gep.init_params(
        N_COMPONENTS, n_h, N_CLASSES, seed=RNG_SEED, use_io=False, use_hh=True, use_oo=False,
        mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
    )
    for ep_i in range(FINAL_EPOCHS):
        gep.train_epoch(
            theta_tr, ytr, P, n_h, N_CLASSES, eta=FINAL_ETA, beta=FINAL_BETA,
            t_free=(0.0, 8.0), t_nudge=(0.0, 4.0), steps_free=60, steps_nudge=30,
            use_io=False, update_hh=True, update_oo=False,
            mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
        )
        if ep_i % 10 == 0:
            acc_tr, _, _, _ = gep.evaluate(theta_tr, ytr, P, n_h, N_CLASSES)
            print(f"  epoch {ep_i}: train_acc={acc_tr:.3f}")

    acc_tr, _, _, _ = gep.evaluate(theta_tr, ytr, P, n_h, N_CLASSES)
    acc_te, _, _, _ = gep.evaluate(theta_te, yte, P, n_h, N_CLASSES)
    print(f"RESULTADO FINAL -- esquema por capas, MNIST-10: train={acc_tr:.3f} test={acc_te:.3f}")
    print(f"Arquitectura: {arch.n_layers()} capas, {arch.n_edges()} aristas, "
          f"vs. {N_COMPONENTS*N_H_MAX*L_MAX} posibles en el presupuesto plano equivalente")


if __name__ == "__main__":
    main()
