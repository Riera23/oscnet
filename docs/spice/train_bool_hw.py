"""Entrena una funcion booleana de dos entradas (arquitectura 2/1/1 con sesgo y
conexion directa, la misma de XOR) por EP con el arranque que realmente tiene el
circuito -- igual criterio que train_iris_hw.py/train_mnist_hw.py: el tanque
oculto/de salida arranca con amplitud ~0 y queda enganchado de inmediato a la
direccion del campo local de sus vecinos clampeados (entradas y referencia), no
al arranque theta_h=0.1/theta_o=-0.1 del entrenamiento original de general_ep.

Entrena sobre los cuatro patrones exactos {0,pi}^2 (sin ruido de codificacion),
con varias semillas de peso, y conserva la de mejor exactitud de entrenamiento
-- mismo protocolo y misma receta (sigma0, epocas, eta, beta) que el estudio de
las 16 funciones booleanas (docs/libro/anexos/ap_parametros.tex, seccion
"Robustez, amortiguacion y capacidad booleana").

Guarda los pesos entrenados en bool_<nombre>_weights_hw.npz, para que
gen_falstad_bool.py los cargue igual que gen_falstad_iris.py carga
iris_weights_hw.npz.

Uso: python3 train_bool_hw.py --funcion AND|OR|NAND|NOR|XOR|XNOR
"""
from __future__ import annotations

import argparse
import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from oscnet.core.models import KuramotoModel
from oscnet.experiments import general_ep as gep

HERE = os.path.dirname(os.path.abspath(__file__))
M = KuramotoModel(alpha=0.0)

PATTERNS = ((0, 0), (0, 1), (1, 0), (1, 1))
# tabla de verdad en el orden de PATTERNS, igual convencion que ap_parametros.tex
TABLES = {
    "AND": (0, 0, 0, 1),
    "OR": (0, 1, 1, 1),
    "NAND": (1, 1, 1, 0),
    "NOR": (1, 0, 0, 0),
    "XOR": (0, 1, 1, 0),
    "XNOR": (1, 0, 0, 1),
}

KW = dict(eta=0.7, beta=0.25, t_free=(0, 8), t_nudge=(0, 4), steps_free=60, steps_nudge=30)
N_EPOCHS = 150
N_SEEDS = 200


def load(funcion: str):
    X = np.pi * np.array(PATTERNS, dtype=float)
    y = np.array(TABLES[funcion], dtype=int)
    return X, y


def init_phases(theta_in, P):
    e = np.exp(1j * theta_in)
    h0 = np.angle(P["b_h"][None, :] + e @ P["W_ih"])
    o0 = np.angle(P["b_o"][None, :] + e @ P["W_io"])
    return h0, o0


def epoch(X, y, P):
    Y = gep.target_phase(y, 1)
    h0, o0 = init_phases(X, P)
    h, o = gep.relax(X, P, 1, 1, t_span=KW["t_free"], n_steps=KW["steps_free"], theta_h0=h0, theta_o0=o0, model=M)
    hp, op = gep.relax(X, P, 1, 1, t_span=KW["t_nudge"], n_steps=KW["steps_nudge"], beta=KW["beta"], y=Y,
                        theta_h0=h, theta_o0=o, model=M)
    hm, om = gep.relax(X, P, 1, 1, t_span=KW["t_nudge"], n_steps=KW["steps_nudge"], beta=-KW["beta"], y=Y,
                        theta_h0=h, theta_o0=o, model=M)
    gep.ep_update(X, hp, op, hm, om, P, KW["eta"], KW["beta"], update_io=True, update_hh=False, update_oo=False,
                  mask_ih=None, mask_io=None, mask_ho=None, mask_hh=None, mask_oo=None)


def accuracy_and_margin(X, y, P):
    """Exactitud y margen de decision: para cada patron, distancia angular de
    theta_o al umbral de decision mas cercano (+-pi/2); el margen reportado es
    el minimo entre los cuatro patrones (cuanto mas lejos del umbral, mas
    tolerante es la solucion a las no idealidades del circuito)."""
    h0, o0 = init_phases(X, P)
    h, o = gep.relax(X, P, 1, 1, t_span=(0, 8), n_steps=60, theta_h0=h0, theta_o0=o0, model=M)
    pred = gep.decode(o)
    acc = float((pred == y).mean())
    theta_wrapped = (o[:, 0] + np.pi) % (2 * np.pi) - np.pi
    dist_to_boundary = np.abs(np.abs(theta_wrapped) - np.pi / 2)
    margin = float(dist_to_boundary.min())
    return acc, margin


def run(funcion: str, seed: int):
    X, y = load(funcion)
    P = gep.init_params(2, 1, 1, scale=0.8, seed=seed)
    for _ in range(N_EPOCHS):
        epoch(X, y, P)
    acc, margin = accuracy_and_margin(X, y, P)
    return seed, acc, margin, P


def main(funcion: str) -> None:
    print(f"Entrenando {funcion} (arquitectura 2/1/1, {N_SEEDS} semillas, {N_EPOCHS} epocas)...")
    X, y = load(funcion)
    with ProcessPoolExecutor() as ex:
        results = list(ex.map(partial(run, funcion), range(N_SEEDS)))
    perfect = [r for r in results if r[1] >= 0.999]
    print(f"  {len(perfect)}/{N_SEEDS} semillas con exactitud 1.000")
    if perfect:
        seed, acc, margin, P = max(perfect, key=lambda r: r[2])
    else:
        seed, acc, margin, P = max(results, key=lambda r: (r[1], r[2]))
    print(f"elegida: semilla {seed}  exactitud {acc:.3f}  margen {margin:.3f} rad "
          f"({'entre las de exactitud perfecta, mayor margen' if perfect else 'sin semilla perfecta'})")

    out = os.path.join(HERE, f"bool_{funcion.lower()}_weights_hw.npz")
    np.savez(out, W_ih=P["W_ih"], W_io=P["W_io"], W_ho=P["W_ho"], b_h=P["b_h"], b_o=P["b_o"],
             X=X, y=y, acc=acc, margen_rad=margin)
    print(f"Guardado en {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--funcion", default="AND", choices=list(TABLES))
    args = ap.parse_args()
    main(args.funcion)
