"""Analisis de tolerancias del XOR con valores de fabricacion.

Resistencias en serie E24 con tolerancia +-1 % y capacitores de 25 µF con tolerancia +-5 %, variados de
forma uniforme e independiente en cada sorteo. Las inductancias quedan en su valor nominal (1 mH) porque
no se especificó tolerancia. Cada sorteo es un circuito fisico: sus 4 patrones usan los mismos valores.
Las fuentes de entrada siguen a la frecuencia nominal medida (1005,17 Hz).

Uso: python3 mc_tolerancias_xor.py [--sorteos N] [--procesos P]
Salida: mc_tolerancias_xor.json
"""
import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_falstad as g  # noqa: E402
import sim_xor_e24 as s  # noqa: E402

PATRONES = [(0, 0), (0, 1), (1, 0), (1, 1)]
TOL_R, TOL_C = 0.01, 0.05


def ejecutar_sorteo(args):
    sorteo, fsrc, asrc = args
    g.FSRC, g.ASRC = fsrc, asrc
    rng = np.random.default_rng(1000 + sorteo)
    factores = {}
    resultados = []
    for x1, x2 in PATRONES:
        comps = []
        for tipo, nombre, nodos, val in s.componentes(x1, x2, redondear=True):
            if tipo in ("R", "C"):
                if nombre not in factores:
                    tol = TOL_R if tipo == "R" else TOL_C
                    factores[nombre] = 1.0 + rng.uniform(-tol, tol)
                val = val * factores[nombre]
            comps.append((tipo, nombre, nodos, val))
        fase, amp = s.medir(comps, fsrc)
        bit = int(abs(fase) > math.pi / 2)
        # margen: distancia en rad del umbral pi/2 (positivo = clasificacion segura)
        margen = abs(abs(fase) - math.pi / 2)
        resultados.append({"x": [x1, x2], "fase": fase, "amp": amp, "bit": bit,
                           "esperado": x1 ^ x2, "ok": bit == (x1 ^ x2), "margen": margen})
    return {"sorteo": sorteo, "ok_total": all(r["ok"] for r in resultados), "patrones": resultados}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sorteos", type=int, default=60)
    ap.add_argument("--procesos", type=int, default=4)
    args = ap.parse_args()
    fsrc, asrc = g.free_run()
    print(f"oscilador libre: f = {fsrc:.2f} Hz, amplitud = {asrc:.3f} V", flush=True)
    tareas = [(i, fsrc, asrc) for i in range(args.sorteos)]
    salida = []
    with ProcessPoolExecutor(max_workers=args.procesos) as ex:
        for r in ex.map(ejecutar_sorteo, tareas, chunksize=1):
            salida.append(r)
            print(f"sorteo {r['sorteo']:3d}: {'4/4' if r['ok_total'] else 'FALLA'}", flush=True)
    ok = sum(r["ok_total"] for r in salida)
    margenes = [p["margen"] for r in salida for p in r["patrones"]]
    print(f"\nsorteos con 4/4: {ok}/{len(salida)}")
    print(f"margen minimo (rad): {min(margenes):.3f}; mediana: {float(np.median(margenes)):.3f}")
    ruta = os.path.join(HERE, "mc_tolerancias_xor.json")
    json.dump({"tol_R": TOL_R, "tol_C": TOL_C, "sorteos": len(salida), "ok": ok, "resultados": salida},
              open(ruta, "w"), indent=1)
    print("guardado en", ruta)


if __name__ == "__main__":
    main()
