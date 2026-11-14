"""Variabilidad de la frecuencia con pesos fijos (sin reentrenar): XOR en tanques RLC.

Cada sorteo es un circuito fisico con tolerancias: resistencias +-1 %, capacitores de 25 µF +-5 %,
bobinas de 1 mH +-5 % (uniformes e independientes). Los pesos y la topologia son los de XOR.

Dos condiciones, sobre los mismos sorteos:
  - sin ajuste: las fuentes de entrada a la frecuencia nominal (1005,17 Hz);
  - con ajuste: las fuentes a la frecuencia media de los dos tanques del sorteo,
    f_media = (f_H + f_O) / 2, donde f_H y f_O son las frecuencias libres de cada tanque NIC aislado
    con sus propios valores.

Metrica: fraccion de sorteos con los 4 patrones bien decodificados, y margen en fase.

Uso: python3 mc_frecuencia_xor.py [--sorteos N] [--procesos P]
Salida: mc_frecuencia_xor.json
"""
import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_falstad as g  # noqa: E402
import sim_xor_e24 as s  # noqa: E402

PATRONES = [(0, 0), (0, 1), (1, 0), (1, 1)]
TOL = {"R": 0.01, "C": 0.05, "L": 0.05}


def frecuencia_tanque(C, L, RF, RA, RB):
    """Frecuencia libre de un tanque NIC aislado con estos valores (mismo modelo que gen_falstad.free_run)."""
    net = f"""free
Cc h 0 {C}
Ll h 0 {L}
Rf q h {RF}
Ra q m {RA}
Rb m 0 {RB}
Bo q 0 V = {g.VMAX}*tanh({g.GAIN}*(V(h)-V(m))/{g.VMAX})
Cm m 0 100p
.ic v(h)=0.05 v(q)=0 v(m)=0
.options method=gear
.tran 5u 0.3 uic
.control
run
wrdata o.txt v(h)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t, v = D[:, 0], D[:, 1]
    m = t > 0.15
    t, v = t[m], v[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    return 1 / np.mean(np.diff(tz))


def sorteo_factores(rng, nombres_tipos):
    return {n: 1.0 + rng.uniform(-TOL[t], TOL[t]) for n, t in nombres_tipos}


def valores_sorteo(comps, factores):
    salida = []
    for tipo, nombre, nodos, val in comps:
        if tipo in TOL and nombre in factores:
            val = val * factores[nombre]
        salida.append((tipo, nombre, nodos, val))
    return salida


def ejecutar_sorteo(args):
    sorteo, fsrc_nominal, asrc = args
    rng = np.random.default_rng(5000 + sorteo)
    base = s.componentes(0, 0, redondear=True)
    nombres = [(n, t) for t, n, _, _ in base if t in TOL]
    factores = sorteo_factores(rng, nombres)

    # frecuencias libres de cada tanque con sus valores del sorteo
    v = {n: val for t, n, _, val in valores_sorteo(base, factores)}
    f_h = frecuencia_tanque(v["Ch"], v["Lh"], v["Rfh"], v["Rah"], v["Rbh"])
    f_o = frecuencia_tanque(v["Co"], v["Lo"], v["Rfo"], v["Rao"], v["Rbo"])
    f_media = 0.5 * (f_h + f_o)

    resultado = {"sorteo": sorteo, "f_h": f_h, "f_o": f_o, "f_media": f_media, "condiciones": {}}
    for etiqueta, fsrc in (("sin_ajuste", fsrc_nominal), ("con_ajuste", f_media)):
        g.FSRC, g.ASRC = fsrc, asrc
        filas = []
        for x1, x2 in PATRONES:
            comps = valores_sorteo(s.componentes(x1, x2, redondear=True), factores)
            fase, amp = s.medir(comps, fsrc)
            bit = int(abs(fase) > math.pi / 2)
            filas.append({"x": [x1, x2], "fase": fase, "bit": bit, "ok": bit == (x1 ^ x2),
                          "margen": abs(abs(fase) - math.pi / 2)})
        resultado["condiciones"][etiqueta] = {"ok_total": all(f["ok"] for f in filas), "patrones": filas}
    return resultado


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sorteos", type=int, default=60)
    ap.add_argument("--procesos", type=int, default=4)
    args = ap.parse_args()
    fsrc, asrc = g.free_run()
    print(f"frecuencia nominal de fuentes: {fsrc:.2f} Hz", flush=True)
    tareas = [(i, fsrc, asrc) for i in range(args.sorteos)]
    salida = []
    with ProcessPoolExecutor(max_workers=args.procesos) as ex:
        for r in ex.map(ejecutar_sorteo, tareas, chunksize=1):
            salida.append(r)
            c = r["condiciones"]
            print(f"sorteo {r['sorteo']:3d}: f_H={r['f_h']:.1f} f_O={r['f_o']:.1f} media={r['f_media']:.1f} | "
                  f"sin ajuste {'4/4' if c['sin_ajuste']['ok_total'] else 'falla'} | "
                  f"con ajuste {'4/4' if c['con_ajuste']['ok_total'] else 'falla'}", flush=True)
    resumen = {}
    for cond in ("sin_ajuste", "con_ajuste"):
        ok = sum(r["condiciones"][cond]["ok_total"] for r in salida)
        resumen[cond] = {"ok": ok, "n": len(salida)}
        print(f"{cond}: {ok}/{len(salida)} sorteos con 4/4", flush=True)
    ruta = os.path.join(HERE, "mc_frecuencia_xor.json")
    json.dump({"tol": TOL, "fsrc_nominal": fsrc, "resumen": resumen, "sorteos": salida}, open(ruta, "w"), indent=1)
    print("guardado en", ruta)


if __name__ == "__main__":
    main()
