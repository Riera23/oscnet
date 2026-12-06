"""Control: tolerancias separadas (R sola, C sola) con los mismos sorteos que mc_tolerancias_semilla3.py.

Reutiliza mc_tolerancias_semilla3 (componentes, medir, ejecutar_sorteo): solo cambia TOL_R y TOL_C.
Semilla por sorteo: default_rng(1000 + sorteo), como el original. uniform(-0, 0) consume igual el
numero aleatorio, asi que los factores de R (o la fraccion uniforme de C) coinciden con el caso conjunto.
Los procesos hijos reciben FSRC/ASRC por initializer (Python 3.14 usa forkserver por defecto y no
heredaria los valores medidos en el proceso principal).

Uso: python3 ctrl_tolerancias_separadas.py TOL_R TOL_C SALIDA_JSON [--sorteos N] [--procesos P]
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mc_tolerancias_semilla3 as mc  # noqa: E402


def _init(fsrc, asrc, tol_r, tol_c, paso="5u"):
    mc.g.FSRC, mc.g.ASRC = fsrc, asrc
    mc.TOL_R, mc.TOL_C = tol_r, tol_c
    if paso != "5u":  # misma medida que mc.medir, con otro paso de .tran
        def medir(comps):
            net, nodes, V, tg = mc.nr.simular(comps, mc.TSTOP, method="gear", step=paso)
            A = mc.nr.analizar(V, tg, mc.g.FSRC, mc.TSTOP)
            return float(A["ph"][-1][-1]), float(A["amp_fin"][-1])
        mc.medir = medir


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tol_r", type=float)
    ap.add_argument("tol_c", type=float)
    ap.add_argument("salida")
    ap.add_argument("--sorteos", type=int, default=60)
    ap.add_argument("--procesos", type=int, default=12)
    ap.add_argument("--paso", default="5u")
    ap.add_argument("--fuente", default="medida", choices=["medida", "defecto"],
                    help="defecto: FSRC=1000 Hz, ASRC=1 V (valores de gen_falstad sin free_run)")
    a = ap.parse_args()
    t0 = time.time()
    if a.fuente == "medida":
        fsrc, asrc = mc.g.free_run()
    else:
        fsrc, asrc = 1000.0, 1.0
    print(f"fuente {fsrc:.2f} Hz {asrc:.3f} V; tol_R={a.tol_r} tol_C={a.tol_c}", flush=True)
    with ProcessPoolExecutor(max_workers=a.procesos, initializer=_init,
                             initargs=(fsrc, asrc, a.tol_r, a.tol_c, a.paso)) as ex:
        res = list(ex.map(mc.ejecutar_sorteo, range(a.sorteos), chunksize=1))
    P = [p for r in res for p in r["patrones"]]
    amp = np.array([p["amp"] for p in P])
    out = {"tol_R": a.tol_r, "tol_C": a.tol_c, "fuente_hz": fsrc, "amp_fuente_V": asrc,
           "tstop_s": mc.TSTOP, "paso": a.paso, "metodo": "gear", "semilla": "default_rng(1000+sorteo)",
           "sorteos": len(res), "ok": sum(r["ok_total"] for r in res),
           "lecturas_ok": sum(p["ok"] for p in P), "amp_lt_1V": int((amp < 1).sum()),
           "amp_min": float(amp.min()), "amp_mediana": float(np.median(amp)),
           "segundos": time.time() - t0, "resultados": res}
    os.makedirs(os.path.dirname(a.salida), exist_ok=True)
    json.dump(out, open(a.salida, "w"), indent=1)
    print({k: v for k, v in out.items() if k != "resultados"}, flush=True)


if __name__ == "__main__":
    main()
