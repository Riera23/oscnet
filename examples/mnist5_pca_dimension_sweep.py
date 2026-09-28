"""How much does the PCA 784->30 dimensionality reduction itself cap
MNIST-5 accuracy, independently of architecture search?

Motivation: the topology search in ``mnist5_architecture_search*.py``
fixes N_in=30 (the PCA dimensionality already validated in
``notebooks/xor_iris_mnist_ep.ipynb``) and only searches the discrete
topology/weights on top of it -- ``oscnet.optimization.topology.TopologySpec``
treats N_in as fixed, not a search variable. If the 74.7% all-to-all
baseline's ceiling is set mostly by how much the PCA step throws away, no
amount of architecture search on top of it will close much of the gap to a
better accuracy, and that would be worth knowing before spending more
budget on the topology search itself.

This script isolates that question with the FIXED all-to-all (I-H/H-O/I-O,
no H-H/O-O) architecture -- no search at all -- varying only the number of
PCA components, everything else identical to the notebook's own MNIST-5
recipe (N_h=20, same EP hyperparameters, same stratified 300/class split).

Run: python examples/mnist5_pca_dimension_sweep.py
"""

from __future__ import annotations

import time

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

from oscnet.experiments import general_ep as gep

N_H = 20
N_OUT = 5
N_PER_CLASS = 300
RNG_SEED = 0
COMPONENTS_TO_TRY = (10, 20, 30, 50, 100, 150)


def stratified_subsample(X, y, classes, n_per_class, seed):
    """Matches notebooks/xor_iris_mnist_ep.ipynb's own ``stratified_subsample``
    exactly, including the final ``rng.shuffle`` (see the same-named function
    in mnist5_architecture_search.py for why the shuffle matters: without
    it, ``train_test_split(..., stratify=...)`` produces a different split
    despite the same ``random_state``)."""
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
    return frac * np.pi


def train_and_eval(n_components: int, Xtr_raw, Xte_raw, ytr, yte):
    pca = PCA(n_components=n_components, whiten=True, random_state=RNG_SEED).fit(Xtr_raw)
    Ztr, Zte = pca.transform(Xtr_raw), pca.transform(Xte_raw)
    lo, hi = np.percentile(Ztr, 2, axis=0), np.percentile(Ztr, 98, axis=0)
    theta_tr, theta_te = to_phase_robust(Ztr, lo, hi), to_phase_robust(Zte, lo, hi)

    P = gep.init_params(n_components, N_H, N_OUT, seed=RNG_SEED, use_io=True)
    t0 = time.time()
    for _ in range(70):
        gep.train_epoch(
            theta_tr, ytr, P, N_H, N_OUT, eta=1.2, beta=0.3,
            t_free=(0, 8), t_nudge=(0, 4), steps_free=30, steps_nudge=15, use_io=True,
        )
    wall = time.time() - t0

    acc_train, _, _, _ = gep.evaluate(theta_tr, ytr, P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    acc_test, _, _, _ = gep.evaluate(theta_te, yte, P, N_H, N_OUT, t_span=(0, 8), n_steps=40)
    explained = pca.explained_variance_ratio_.sum()
    return acc_train, acc_test, explained, wall


def main():
    print("Cargando MNIST-5 (300/clase, 80/20 split)...")
    mnist = fetch_openml("mnist_784", version=1, as_frame=False, cache=True)
    X, y = mnist.data.astype(float), mnist.target.astype(int)
    X5, y5 = stratified_subsample(X, y, range(N_OUT), N_PER_CLASS, seed=RNG_SEED)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X5, y5, test_size=0.2, random_state=RNG_SEED, stratify=y5
    )
    print(f"train={Xtr_raw.shape[0]}  test={Xte_raw.shape[0]}")

    print(f"\n{'N_componentes':>14}{'var. explicada':>16}{'train acc':>12}{'test acc':>10}{'tiempo':>9}")
    results = []
    for n_components in COMPONENTS_TO_TRY:
        acc_train, acc_test, explained, wall = train_and_eval(n_components, Xtr_raw, Xte_raw, ytr, yte)
        results.append((n_components, explained, acc_train, acc_test, wall))
        print(f"{n_components:>14}{explained:>15.1%}{acc_train:>12.3f}{acc_test:>10.3f}{wall:>8.1f}s")

    print(f"\n[referencia] N=30 (notebook original, misma semilla/recipe): test acc = 0.747")


if __name__ == "__main__":
    main()
