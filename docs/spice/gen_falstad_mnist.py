"""Red de referencia de MNIST-5/MNIST-10 (30 entradas, 20 ocultas, con
conexion directa entrada-salida) como circuito de osciladores van der Pol
acoplados, generalizando gen_falstad_iris.py (que fija n_h=1) a n_h
arbitrario, sin bloque oculta-oculta (la red de referencia se entreno con
update_hh=False, ver train_mnist_hw.py).

Requiere los pesos de train_mnist_hw.py (mnist{5,10}_weights_hw.npz).
Simula solo un subconjunto de muestras de prueba (una o pocas por clase),
no el conjunto de prueba completo: el circuito es denso (cientos de
resistores de acople) y simular las ~60-120 muestras de prueba completas
en ngspice no es practico en el tiempo de esta tesis.

Uso: python3 gen_falstad_mnist.py --classes 5 [--n-por-clase 1]
"""
from __future__ import annotations

import argparse
import math
import os

import numpy as np

import gen_falstad as g

HERE = os.path.dirname(os.path.abspath(__file__))


def ru_for(P, target_r_ohm: float = 2000.0) -> float:
    """Elige R_U tal que la mediana de |K| entre todos los bloques mapee a
    target_r_ohm, siguiendo el mismo criterio que RU_IRIS (mantener la carga
    total sobre cada tanque bastante por debajo de g1)."""
    mags = np.concatenate([np.abs(P["W_ih"]).ravel(), np.abs(P["W_io"]).ravel(),
                            np.abs(P["W_ho"]).ravel(), np.abs(P["b_h"]).ravel(), np.abs(P["b_o"]).ravel()])
    med = np.median(mags[mags > 1e-6])
    return float(target_r_ohm * med)


def components_mnist(P, theta, n_in: int, n_h: int, n_out: int, ru: float):
    """theta: n_in fases de entrada en [0,pi]. Generaliza components_iris de
    gen_falstad_iris.py a n_h arbitrario, sin bloque oculta-oculta."""
    comps = [("V", "Vref", ["GND", "REF"], (g.FSRC, g.ASRC, 0.0))]
    used = {}

    def src(name, phase, net):
        if net not in used:
            used[net] = True
            comps.append(("V", "V" + net, ["GND", net], (g.FSRC, g.ASRC, phase)))

    def srcnet(base, phase, K):
        net = base if K > 0 else base + "N"
        src(base, phase if K > 0 else phase + math.pi, net)
        return net

    hidden_names = [f"H{h+1}" for h in range(n_h)]
    output_names = [f"O{o+1}" for o in range(n_out)]
    for N in hidden_names + output_names:
        n = N.lower()
        comps += [("C", "C" + n, [N, "GND"], g.C), ("L", "L" + n, [N, "GND"], g.L),
                  ("R", "Rf" + n, ["Q" + n, N], g.RF), ("R", "Ra" + n, ["Q" + n, "M" + n], g.RA),
                  ("R", "Rb" + n, ["M" + n, "GND"], g.RB),
                  ("OA", "NIC" + n, [N, "M" + n, "Q" + n], g.VMAX)]

    R = lambda k: ru / abs(k)
    for i in range(n_in):
        for h in range(n_h):
            K = P["W_ih"][i, h]
            if abs(K) < 1e-6:
                continue
            comps.append(("R", f"Rih{i}_{h}", [srcnet(f"I{i+1}", theta[i], K), hidden_names[h]], R(K)))
        for o in range(n_out):
            K = P["W_io"][i, o]
            if abs(K) < 1e-6:
                continue
            comps.append(("R", f"Rio{i}_{o}", [srcnet(f"I{i+1}", theta[i], K), output_names[o]], R(K)))

    def refnet(K):
        if K > 0:
            return "REF"
        src("REF", math.pi, "REFN")
        return "REFN"

    for h in range(n_h):
        K = P["b_h"][h]
        if abs(K) >= 1e-6:
            comps.append(("R", f"Rbh{h}", [refnet(K), hidden_names[h]], R(K)))
    for o in range(n_out):
        K = P["b_o"][o]
        if abs(K) >= 1e-6:
            comps.append(("R", f"Rbo{o}", [refnet(K), output_names[o]], R(K)))

    inv = {}

    def inverted(node):
        if node not in inv:
            inv[node] = node + "N"
            comps.extend([("R", "Rin" + node, [node, "MI" + node], g.RINV),
                          ("R", "Rfb" + node, ["MI" + node, node + "N"], g.RINV),
                          ("OA", "INV" + node, ["GND", "MI" + node, node + "N"], g.VMAX * 10)])
        return node + "N"

    for h in range(n_h):
        for o in range(n_out):
            K = P["W_ho"][h, o]
            if abs(K) < 1e-6:
                continue
            Hn, On = hidden_names[h], output_names[o]
            if K > 0:
                comps.append(("R", f"Rho{h}_{o}", [Hn, On], R(K)))
            else:
                comps.append(("R", f"Rho{h}_{o}a", [inverted(Hn), On], R(K)))
                comps.append(("R", f"Rho{h}_{o}b", [inverted(On), Hn], R(K)))
    return comps, hidden_names, output_names


def simulate(lines, n_h, n_out, tstop=0.8):
    sp, nd = g.parse_to_spice(lines, tstop)
    w0 = 2 * math.pi * g.FSRC
    caps = [l for l in sp if l[0] == "C" and l[1].isdigit()]
    nodes = [c.split()[1] for c in caps[: n_h + n_out]]  # hidden then output tanks, in build order
    vref = [l for l in sp if l.startswith("V")][0].split()[1]
    ic = " ".join(f"v({n})=0" for n in nodes)
    import subprocess
    import tempfile
    net = ("\n".join(sp) + f"\n.ic {ic}\n.options method=gear\n.tran 5u {tstop} uic\n.control\nrun\nwrdata o.txt v({vref}) "
           + " ".join(f"v({n})" for n in nodes) + "\nquit\n.endc\n.end\n")
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True, timeout=600)
        D = np.loadtxt(f"{d}/o.txt")
    t = D[:, 0]
    tt = np.arange(tstop * 0.8, t[-1], 1 / (g.FSRC * 200))
    w = np.exp(-2j * np.pi * g.FSRC * tt)
    cols = list(range(1, 2 * (n_h + n_out) + 2, 2))  # v(ref), v(h1)...v(hn), v(o1)...v(on): odd columns
    z = [np.sum(np.interp(tt, t, D[:, c]) * w) for c in cols]
    ph = [np.angle(zz / z[0]) for zz in z[1:]]
    amp = [abs(zz) / len(tt) * 2 for zz in z[1:]]
    return ph[n_h:], amp[n_h:]  # solo fases/amplitudes de salida


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classes", type=int, default=5, choices=[5, 10])
    ap.add_argument("--n-por-clase", type=int, default=1)
    args = ap.parse_args()
    n_out = args.classes

    npz_path = os.path.join(HERE, f"mnist{n_out}_weights_hw.npz")
    Z = np.load(npz_path)
    P = {k: Z[k] for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o")}
    Xte, yte = Z["Xte"], Z["yte"]
    n_in, n_h = P["W_ih"].shape
    ru = ru_for(P)
    print(f"MNIST-{n_out}: n_in={n_in} n_h={n_h} n_out={n_out}, R_U={ru:.0f} ohm "
          f"(software test acc {float(Z['acc_test']):.3f})")

    g.FSRC, g.ASRC = g.free_run()
    print(f"oscilador libre: f={g.FSRC:.2f} Hz, amplitud={g.ASRC:.3f} V")

    sel = []
    for c in range(n_out):
        idx = np.where(yte == c)[0][: args.n_por_clase]
        sel.extend(idx.tolist())

    ok = 0
    for idx in sel:
        comps, hidden_names, output_names = components_mnist(P, Xte[idx], n_in, n_h, n_out, ru)
        lines = g.layout(comps)
        if idx == sel[0]:
            open(os.path.join(HERE, f"falstad_mnist{n_out}_muestra{idx}.txt"), "w").write("\n".join(lines) + "\n")
        ph, amp = simulate(lines, n_h, n_out)
        pred = int(np.argmax(np.cos(ph)))
        ok += pred == yte[idx]
        print(f"muestra {idx}: clase real {yte[idx]}  circuito->{pred}  "
              f"fases O={np.round(ph, 2)}  amplitudes={np.round(amp, 2)}")

    print(f"circuito: {ok}/{len(sel)} correctas")


if __name__ == "__main__":
    main()
