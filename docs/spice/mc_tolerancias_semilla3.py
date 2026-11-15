"""Analisis de tolerancias de la red del montaje de XOR: pesos entrenados de la semilla 3.

Misma metodologia que mc_tolerancias_xor.py (solucion explicita), con la red entrenada por EP de la
semilla 3 (pesos de experimentos/resultados/NGSPICE_XOR/xor_ref_s3). Cada resistor se redondea a la serie
E24 y se toma C = 25 uF y L = 1 mH. En cada sorteo, cada resistor varia uniforme e independiente en +-1 %
y cada capacitor en +-5 %; las inductancias quedan nominales. Horizonte de 3 s, paso de 5 us.

Uso: python3 mc_tolerancias_semilla3.py [--sorteos N] [--procesos P] [--salida RUTA]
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
sys.path.insert(0, os.path.join(HERE, "ngspice"))
import gen_falstad as g  # noqa: E402
import gen_falstad_mnist as gm  # noqa: E402
import ngspice_redes as nr  # noqa: E402
import verificar_e24 as v  # noqa: E402
import numpy as np  # noqa: E402

RAIZ = os.path.abspath(os.path.join(HERE, "..", ".."))
PESOS = os.path.join(RAIZ, "experimentos", "resultados", "NGSPICE_XOR", "xor_ref_s3", "pesos_final.npz")

PATRONES = [(0, 0), (0, 1), (1, 0), (1, 1)]
TOL_R, TOL_C = 0.01, 0.05
TSTOP = v.TSTOP


_P = nr.cargar_pesos(PESOS)
_RU = gm.ru_for(_P)


def componentes(x1, x2):
    X = np.pi * np.array([x1, x2], float)
    comps = gm.components_mnist(_P, X, 2, 1, 1, _RU)[0]
    return [(t, n, ns, (v.e24(x) if t == "R" else (25e-6 if t == "C" else x))) for t, n, ns, x in comps]


def medir(comps):
    net, nodes, V, tg = nr.simular(comps, TSTOP, method="gear", step="5u")
    A = nr.analizar(V, tg, g.FSRC, TSTOP)
    fase = float(A["ph"][-1][-1])  # nodo de salida: última columna, como en verificar_e24
    return fase, float(A["amp_fin"][-1])


def ejecutar_sorteo(sorteo):
    rng = np.random.default_rng(1000 + sorteo)
    factores = {}
    resultados = []
    for x1, x2 in PATRONES:
        comps = []
        for tipo, nombre, nodos, val in componentes(x1, x2):
            if tipo in ("R", "C"):
                if nombre not in factores:
                    tol = TOL_R if tipo == "R" else TOL_C
                    factores[nombre] = 1.0 + rng.uniform(-tol, tol)
                val = val * factores[nombre]
            comps.append((tipo, nombre, nodos, val))
        fase, amp = medir(comps)
        bit = int(math.cos(fase) < 0)
        margen = abs(abs(fase) - math.pi / 2)
        resultados.append({"x": [x1, x2], "fase": fase, "amp": amp, "bit": bit,
                           "esperado": x1 ^ x2, "ok": bit == (x1 ^ x2), "margen": margen})
    return {"sorteo": sorteo, "ok_total": all(r["ok"] for r in resultados), "patrones": resultados}


def nominal():
    res = []
    for x1, x2 in PATRONES:
        fase, amp = medir(componentes(x1, x2))
        res.append({"x": [x1, x2], "fase": fase, "amp": amp, "bit": int(math.cos(fase) < 0),
                    "esperado": x1 ^ x2})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sorteos", type=int, default=60)
    ap.add_argument("--procesos", type=int, default=20)
    ap.add_argument("--salida", default=os.path.join(RAIZ, "experimentos", "resultados", "MC_TOLERANCIAS_SEMILLA3_3S", "mc_tolerancias_semilla3_3s.json"))
    args = ap.parse_args()
    g.FSRC, g.ASRC = g.free_run()
    print(f"oscilador libre: f = {g.FSRC:.2f} Hz, amplitud = {g.ASRC:.3f} V", flush=True)
    nom = nominal()
    print("nominal:", [(r["x"], round(r["fase"], 3), r["bit"] == r["esperado"]) for r in nom], flush=True)
    salida = []
    with ProcessPoolExecutor(max_workers=args.procesos) as ex:
        for r in ex.map(ejecutar_sorteo, range(args.sorteos), chunksize=1):
            salida.append(r)
            print(f"sorteo {r['sorteo']:3d}: {'4/4' if r['ok_total'] else 'FALLA'}", flush=True)
    ok = sum(r["ok_total"] for r in salida)
    margenes = [p["margen"] for r in salida for p in r["patrones"]]
    print(f"\nsorteos con 4/4: {ok}/{len(salida)}")
    print(f"margen minimo (rad): {min(margenes):.3f}; mediana: {float(np.median(margenes)):.3f}")
    os.makedirs(os.path.dirname(args.salida), exist_ok=True)
    json.dump({"tol_R": TOL_R, "tol_C": TOL_C, "fuente_hz": g.FSRC, "amp_fuente_V": g.ASRC,
               "tstop_s": TSTOP, "nominal": nom, "sorteos": len(salida), "ok": ok,
               "resultados": salida}, open(args.salida, "w"), indent=1)
    print("guardado en", args.salida)


if __name__ == "__main__":
    main()
