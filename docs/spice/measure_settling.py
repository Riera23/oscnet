"""Mide el tiempo de asentamiento de la relajacion de la red XOR (circuito
completo de gen_falstad.py) para cada uno de los cuatro patrones: el primer
instante final de ventana a partir del cual la fase de salida estimada (y
el bit decodificado) se mantienen estables hasta el final de la simulacion.

Reutiliza exactamente el mismo metodo de estimacion de fase que la
validacion ya correcta de gen_falstad.py (DFT de una ventana de 0.1 s
terminada en distintos instantes), para no introducir un metodo de
medicion nuevo y sin validar.

Uso: python3 measure_settling.py
"""
from __future__ import annotations

import subprocess
import tempfile

import numpy as np

import gen_falstad as g

WIN = 0.1      # s, mismo largo de ventana que la validacion de gen_falstad.py
TOL_DEG = 5.0


def run_full(x1, x2, tstop=0.8):
    lines = g.build_file(x1, x2)
    sp, nd = g.parse_to_spice(lines, tstop)
    caps = [l for l in sp if l[0] == "C" and l[1].isdigit()]
    nH, nO = caps[0].split()[1], caps[1].split()[1]
    vref = [l for l in sp if l.startswith("V")][0].split()[1]
    net = ("\n".join(sp)
           + f"\n.ic v({nH})=0.05 v({nO})=-0.05\n.tran 5u {tstop} uic\n"
           + f".control\nrun\nwrdata o.txt v({vref}) v({nO}) v({nH})\nquit\n.endc\n.end\n")
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    return D


def phase_at(D, f0, t_end, win=WIN):
    t = D[:, 0]
    vref, vo = D[:, 1], D[:, 3]
    tt = np.arange(max(t_end - win, t[0]), t_end, 1 / (f0 * 200))
    if len(tt) < 20:
        return None
    w = np.exp(-2j * np.pi * f0 * tt)
    zr = np.sum(np.interp(tt, t, vref) * w)
    zo = np.sum(np.interp(tt, t, vo) * w)
    return np.angle(zo / zr)


def main():
    g.FSRC, g.ASRC = g.free_run()
    f0 = g.FSRC
    print(f"f libre = {f0:.2f} Hz")
    t_ends = np.arange(0.2, 0.8001, 0.05)
    for x1, x2 in [(0, 0), (0, 1), (1, 0), (1, 1)]:
        D = run_full(x1, x2, tstop=t_ends[-1])
        phases = [phase_at(D, f0, te) for te in t_ends]
        final = phases[-1]
        bit_final = int(abs(final) > np.pi / 2)
        diffs_deg = [np.degrees(abs(np.angle(np.exp(1j * (p - final))))) for p in phases]
        t_settle = None
        for i, d in enumerate(diffs_deg):
            if all(dd < TOL_DEG for dd in diffs_deg[i:]):
                t_settle = t_ends[i]
                break
        print(f"x=({x1},{x2})  fase final (ventana [{t_ends[-1]-WIN:.2f},{t_ends[-1]:.2f}]s)="
              f"{final:+.3f} rad  bit={bit_final} (esperado {x1 ^ x2})  "
              f"t_asentamiento(<{TOL_DEG:.0f} grados, fin de ventana)="
              f"{'no alcanzado en ' + f'{t_ends[-1]*1000:.0f} ms' if t_settle is None else f'{t_settle*1000:.0f} ms'}")
        print("   fases por ventana:", [f"{p:+.2f}" for p in phases])


if __name__ == "__main__":
    main()
