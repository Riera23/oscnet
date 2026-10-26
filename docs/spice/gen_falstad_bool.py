"""Red de referencia de una funcion booleana de dos entradas (arquitectura 2/1/1
con sesgo y conexion directa, la misma de XOR) como circuito de osciladores van
der Pol acoplados. Reutiliza sin cambios gen_falstad_mnist.components_mnist
(generaliza a n_h/n_out arbitrario con el mismo criterio de signos que XOR: fase
de la fuente invertida para pesos negativos del lado de entrada, inversor con
amplificador operacional solo para el peso oculto-salida si es negativo).

Requiere los pesos de train_bool_hw.py (bool_<funcion>_weights_hw.npz).

Uso: python3 gen_falstad_bool.py --funcion AND|OR [--classes 1]
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import gen_falstad as g
import gen_falstad_mnist as gm

HERE = os.path.dirname(os.path.abspath(__file__))
PATTERNS = ((0, 0), (0, 1), (1, 0), (1, 1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--funcion", default="AND", choices=["AND", "OR", "NAND", "NOR", "XOR", "XNOR"])
    args = ap.parse_args()
    nombre = args.funcion.lower()

    npz_path = os.path.join(HERE, f"bool_{nombre}_weights_hw.npz")
    Z = np.load(npz_path)
    P = {k: Z[k] for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o")}
    y = Z["y"]
    n_in, n_h = P["W_ih"].shape
    n_out = P["W_io"].shape[1]
    ru = gm.ru_for(P)
    print(f"{args.funcion}: n_in={n_in} n_h={n_h} n_out={n_out}, R_U={ru:.0f} ohm "
          f"(software exactitud {float(Z['acc']):.3f})")

    g.FSRC, g.ASRC = g.free_run()
    print(f"oscilador libre: f={g.FSRC:.2f} Hz, amplitud={g.ASRC:.3f} V")

    ok = 0
    for idx, (x1, x2) in enumerate(PATTERNS):
        theta = np.pi * np.array([x1, x2], dtype=float)
        comps, hidden_names, output_names = gm.components_mnist(P, theta, n_in, n_h, n_out, ru)
        lines = g.layout(comps)
        open(os.path.join(HERE, f"falstad_{nombre}_{x1}{x2}.txt"), "w").write("\n".join(lines) + "\n")
        ph, amp = gm.simulate(lines, n_h, n_out)
        pred = int(np.cos(ph[0]) < 0)
        ok += pred == y[idx]
        print(f"x=({x1},{x2})  esperado {y[idx]}  circuito->{pred}  "
              f"fase_o={ph[0]:+.2f}  amplitud={amp[0]:.2f}")

    print(f"circuito: {ok}/{len(PATTERNS)} correctas")


if __name__ == "__main__":
    main()
