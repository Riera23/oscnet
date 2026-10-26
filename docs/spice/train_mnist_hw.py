"""Entrena las redes de referencia de MNIST-5 y MNIST-10 (30 componentes,
20 ocultas, con conexion directa entrada-salida) con el arranque que
realmente tiene el circuito -- igual que train_iris_hw.py: un tanque que
arranca con amplitud ~0, acoplado a fuentes de entrada, queda enganchado de
inmediato a la direccion del campo local de sus vecinos clampeados
(entradas y referencia), no al arranque theta_h=0.1/theta_o=-0.1 que usa el
entrenamiento original de general_ep.

Guarda los pesos entrenados y los datos de prueba en
mnist5_weights_hw.npz / mnist10_weights_hw.npz, para que
gen_falstad_mnist.py los cargue igual que gen_falstad_iris.py carga
iris_weights_hw.npz.

Uso: python3 train_mnist_hw.py [--classes 5|10]
"""
from __future__ import annotations

import argparse
import os

import numpy as np
from sklearn.datasets import fetch_openml
from sklearn.decomposition import PCA
from sklearn.model_selection import train_test_split

from oscnet.core.models import KuramotoModel
from oscnet.experiments import general_ep as gep

HERE = os.path.dirname(os.path.abspath(__file__))
M = KuramotoModel(alpha=0.0)
N_COMPONENTS = 30
N_H = 20
N_PER_CLASS = 300
RNG_SEED = 0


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


def load(n_classes: int):
    mnist = fetch_openml("mnist_784", version=1, as_frame=False, cache=True)
    X_all, y_all = mnist.data.astype(float), mnist.target.astype(int)
    X, y = stratified_subsample(X_all, y_all, range(n_classes), N_PER_CLASS, seed=RNG_SEED)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X, y, test_size=0.2, random_state=RNG_SEED, stratify=y
    )
    pca = PCA(n_components=N_COMPONENTS, whiten=True, random_state=RNG_SEED).fit(Xtr_raw)
    Ztr, Zte = pca.transform(Xtr_raw), pca.transform(Xte_raw)
    lo, hi = np.percentile(Ztr, 2, axis=0), np.percentile(Ztr, 98, axis=0)
    return to_phase_robust(Ztr, lo, hi), ytr, to_phase_robust(Zte, lo, hi), yte


def init_phases(theta_in, P, n_out):
    e = np.exp(1j * theta_in)
    h0 = np.angle(P["b_h"][None, :] + e @ P["W_ih"])
    o0 = np.angle(P["b_o"][None, :] + e @ P["W_io"])
    return h0, o0


def epoch(X, y, P, n_out, kw):
    Y = gep.target_phase(y, n_out)
    h0, o0 = init_phases(X, P, n_out)
    h, o = gep.relax(X, P, N_H, n_out, t_span=kw["t_free"], n_steps=kw["steps_free"], theta_h0=h0, theta_o0=o0, model=M)
    hp, op = gep.relax(X, P, N_H, n_out, t_span=kw["t_nudge"], n_steps=kw["steps_nudge"], beta=kw["beta"], y=Y,
                        theta_h0=h, theta_o0=o, model=M)
    hm, om = gep.relax(X, P, N_H, n_out, t_span=kw["t_nudge"], n_steps=kw["steps_nudge"], beta=-kw["beta"], y=Y,
                        theta_h0=h, theta_o0=o, model=M)
    gep.ep_update(X, hp, op, hm, om, P, kw["eta"], kw["beta"], update_io=True, update_hh=False, update_oo=False,
                  mask_ih=None, mask_io=None, mask_ho=None, mask_hh=None, mask_oo=None)


def accuracy(X, y, P, n_out):
    h0, o0 = init_phases(X, P, n_out)
    h, o = gep.relax(X, P, N_H, n_out, t_span=(0, 8), n_steps=60, theta_h0=h0, theta_o0=o0, model=M)
    return float((gep.decode(o) == y).mean())


def main(n_classes: int) -> None:
    print(f"Cargando MNIST-{n_classes}...")
    Xtr, ytr, Xte, yte = load(n_classes)
    print(f"{Xtr.shape[0]} entrenamiento, {Xte.shape[0]} prueba")

    kw = dict(eta=1.2, beta=0.3, t_free=(0, 8), t_nudge=(0, 4), steps_free=60, steps_nudge=30)
    n_epochs = 70 if n_classes == 5 else 60

    P = gep.init_params(N_COMPONENTS, N_H, n_classes, scale=0.5, seed=RNG_SEED)
    for ep_i in range(n_epochs):
        epoch(Xtr, ytr, P, n_classes, kw)
        if ep_i % 10 == 0:
            print(f"  epoch {ep_i}: train_acc={accuracy(Xtr, ytr, P, n_classes):.3f}", flush=True)

    acc_tr = accuracy(Xtr, ytr, P, n_classes)
    acc_te = accuracy(Xte, yte, P, n_classes)
    print(f"RESULTADO -- MNIST-{n_classes} (arranque de circuito): train={acc_tr:.3f} test={acc_te:.3f}")

    out = os.path.join(HERE, f"mnist{n_classes}_weights_hw.npz")
    np.savez(out, W_ih=P["W_ih"], W_io=P["W_io"], W_ho=P["W_ho"], b_h=P["b_h"], b_o=P["b_o"],
             Xte=Xte, yte=yte, acc_train=acc_tr, acc_test=acc_te)
    print(f"Guardado en {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--classes", type=int, default=5, choices=[5, 10])
    ap.add_argument("--n-components", type=int, default=None,
                     help="Por defecto 30 (receta original). Usar un valor mayor (p.ej. 100) "
                          "si la reduccion a 30 componentes deja muy poca informacion para separar "
                          "las clases (visto en MNIST-10, cuyo arranque de circuito da 0.19 de prueba).")
    ap.add_argument("--n-h", type=int, default=None, help="Por defecto 20 (receta original).")
    args = ap.parse_args()
    if args.n_components is not None:
        N_COMPONENTS = args.n_components
    if args.n_h is not None:
        N_H = args.n_h
    main(args.classes)
