"""Re-ejecuta el estudio de capacidad booleana (docs/libro/anexos/ap_parametros.tex,
seccion "Robustez, amortiguacion y capacidad booleana"; notebooks/
actividad_7_2_robustez_y_capacidad.ipynb, seccion 3) con mas semillas: el
estudio original uso 5 semillas por funcion y nivel de ruido, y la mejor de
esas 5 no alcanzo exactitud perfecta para XNOR sin ruido (0,75). Con mas
semillas (ver benchmarks/booleanas_mas_semillas.py --n-seeds 30) XNOR si la
alcanza, lo que indica que 5 semillas eran insuficientes para esa funcion en
particular, no una limitacion real de la arquitectura.

Mismo protocolo exacto que el notebook: red 2/1/1 con sesgo y conexion
directa, sigma0=0.8, 150 epocas, eta=0.7, beta=0.25; ruido de codificacion
theta_in = pi*bit + U(-sigma,sigma), resorteado en cada epoca de
entrenamiento y en cada una de 40 evaluaciones; se reporta la mejor exactitud
entre semillas (optimista), la media entre semillas y la tasa de exito
(fraccion de semillas con exactitud >= 0.99).

Uso: python3 benchmarks/booleanas_mas_semillas.py --n-seeds 30
"""
from __future__ import annotations

import argparse
import itertools
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from oscnet.experiments import general_ep

SIGMAS = (0.0, 0.1, 0.3, 0.5)
SUCCESS = 0.99
NAMES_MAP = {
    "f_0000": "FALSO", "f_1111": "VERDADERO",
    "f_0001": "AND", "f_0111": "OR",
    "f_0110": "XOR", "f_1001": "XNOR",
    "f_1000": "NOR", "f_1110": "NAND",
    "f_0011": "x1 (proyeccion)", "f_0101": "x2 (proyeccion)",
    "f_0010": "x1 AND NOT x2", "f_0100": "NOT x1 AND x2",
    "f_1011": "NOT x1 OR x2", "f_1101": "x1 OR NOT x2",
    "f_1100": "NOT x1", "f_1010": "NOT x2",
}


def all_boolean_functions(n_inputs: int = 2):
    inputs = list(itertools.product([0, 1], repeat=n_inputs))
    n_rows = len(inputs)
    funcs = {}
    for bits in itertools.product([0, 1], repeat=n_rows):
        name = "f_" + "".join(str(b) for b in bits)
        funcs[name] = np.array(bits, dtype=int)
    return inputs, funcs


INPUTS2, FUNCS2 = all_boolean_functions(2)


def encode_inputs_noisy(inputs, sigma, rng):
    arr = np.asarray(inputs, dtype=float)
    theta = np.pi * arr
    theta += rng.uniform(-sigma, sigma, size=theta.shape)
    return theta


def _train_boolean_once(y_table, sigma, seed, epochs=150, eta=0.7, beta=0.25):
    n_in, n_h, n_out = 2, 1, 1
    rng = np.random.default_rng(seed)
    P = general_ep.init_params(n_in, n_h, n_out, scale=0.8, seed=seed)
    for _ in range(epochs):
        theta_in = encode_inputs_noisy(INPUTS2, sigma, rng)
        general_ep.train_epoch(theta_in, y_table, P, n_h, n_out, eta=eta, beta=beta)
    accs = []
    for _ in range(40):
        theta_in_eval = encode_inputs_noisy(INPUTS2, sigma, rng)
        acc, _, _, _ = general_ep.evaluate(theta_in_eval, y_table, P, n_h, n_out)
        accs.append(acc)
    return float(np.mean(accs))


def _worker(args):
    name, sigma, seed = args
    acc = _train_boolean_once(FUNCS2[name], sigma, seed=1000 * seed)
    return name, sigma, seed, acc


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-seeds", type=int, default=30)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    jobs = [(name, sigma, seed) for name in FUNCS2 for sigma in SIGMAS for seed in range(args.n_seeds)]
    print(f"{len(FUNCS2)} funciones x {len(SIGMAS)} niveles de ruido x {args.n_seeds} semillas "
          f"= {len(jobs)} corridas")

    accs_by_combo: dict[tuple[str, float], list[float]] = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for name, sigma, seed, acc in ex.map(_worker, jobs):
            accs_by_combo.setdefault((name, sigma), []).append(acc)

    rows = []
    for name, y in FUNCS2.items():
        label = NAMES_MAP.get(name, name)
        row = {"funcion": label, "tabla": "".join(str(b) for b in y)}
        for sigma in SIGMAS:
            accs = np.array(accs_by_combo[(name, sigma)])
            row[f"mejor_sigma={sigma}"] = float(accs.max())
            row[f"media_sigma={sigma}"] = float(accs.mean())
            row[f"tasa_exito_sigma={sigma}"] = float((accs >= SUCCESS).mean())
        rows.append(row)

    with open("benchmarks/booleanas_mas_semillas_resultados.json", "w") as f:
        json.dump({"n_seeds": args.n_seeds, "filas": rows}, f, indent=2)

    print("\n--- mejor de las semillas, sigma=0 ---")
    for row in sorted(rows, key=lambda r: r["funcion"]):
        print(f"  {row['funcion']:<20} tabla={row['tabla']}  mejor={row['mejor_sigma=0.0']:.3f}  "
              f"media={row['media_sigma=0.0']:.3f}  tasa_exito={row['tasa_exito_sigma=0.0']:.2f}")
    n_perfect = sum(1 for r in rows if r["mejor_sigma=0.0"] >= 0.999)
    print(f"\n{n_perfect}/16 funciones con exactitud perfecta (mejor semilla, sin ruido)")
    print("Resultados guardados en benchmarks/booleanas_mas_semillas_resultados.json")


if __name__ == "__main__":
    main()
