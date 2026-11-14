"""Simula XOR con los valores de fabricacion: resistencias en serie E24 y capacitores de 25 µF.

Compara contra la version con los valores ideales del netlist (la misma que ya validamos), con las
mismas reglas de medicion que gen_falstad.py __main__: bit = |fase_o| > pi/2 frente a x1 XOR x2.

Uso: python3 sim_xor_e24.py
"""
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_falstad as g  # noqa: E402

E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
VALORES = sorted(set(round(b * 10 ** d, 6) for d in range(0, 6) for b in E24))


def e24(x):
    return min(VALORES, key=lambda r: abs(math.log(r / x)))


def componentes(x1, x2, redondear):
    comps = []
    for tipo, nombre, nodos, val in g.components(x1, x2):
        if tipo == "R" and redondear:
            val = e24(val)
        if tipo == "C" and redondear:
            val = 25e-6
        comps.append((tipo, nombre, nodos, val))
    return comps


def medir(comps, fsrc):
    lines = g.layout(comps)
    sp, nd = g.parse_to_spice(lines, 0.4)
    caps = [l for l in sp if l[0] == "C" and l[1].isdigit()]
    nH, nO = caps[0].split()[1], caps[1].split()[1]
    vref = [l for l in sp if l.startswith("V")][0].split()[1]
    net = ("\n".join(sp) + f"\n.ic v({nH})=0.05 v({nO})=-0.05\n.tran 5u 0.6 uic\n.control\nrun\n"
           f"wrdata o.txt v({vref}) v({nO}) v({nH})\nquit\n.endc\n.end\n")
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True, text=True)
        D = np.loadtxt(f"{d}/o.txt")
    t = D[:, 0]
    tt = np.arange(0.5, t[-1], 1 / (fsrc * 200))
    w = np.exp(-2j * np.pi * fsrc * tt)
    z = [np.sum(np.interp(tt, t, D[:, c]) * w) for c in (1, 3, 5)]
    fase_o = float(np.angle(z[1] / z[0]))
    amp_o = float(abs(z[1]) / len(tt) * 2)
    return fase_o, amp_o


def main():
    fsrc, asrc = g.free_run()
    g.FSRC, g.ASRC = fsrc, asrc
    print(f"oscilador libre: f = {fsrc:.2f} Hz, amplitud = {asrc:.3f} V")
    for etiqueta, redondear in (("ideal (netlist)", False), ("E24 + 25 µF", True)):
        ok = 0
        print(f"--- {etiqueta} ---")
        for x1, x2 in [(0, 0), (0, 1), (1, 0), (1, 1)]:
            fase_o, amp_o = medir(componentes(x1, x2, redondear), fsrc)
            bit = int(abs(fase_o) > math.pi / 2)
            ok += bit == (x1 ^ x2)
            print(f"x=({x1},{x2}) fase_o={fase_o:+.2f} amp_o={amp_o:.2f} -> bit {bit} (esperado {x1 ^ x2})")
        print(f"{etiqueta}: {ok}/4 correctos")


if __name__ == "__main__":
    main()
