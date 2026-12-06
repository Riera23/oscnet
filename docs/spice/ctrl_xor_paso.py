"""Control: XOR semilla 3 nominal (valores ideales y E24 + 25 uF) con paso de .tran elegido.

Reutiliza nr.simular / nr.analizar (Gear, rejilla de 10 us, fase final = fasor de los ultimos 0,1 s,
asentamiento con ventana deslizante de 2 periodos y tolerancia 0,05 rad) y mc.componentes.

Uso: python3 ctrl_xor_paso.py PASO TSTOP SALIDA_JSON   (p. ej. 0.5u 3.0 ...)
"""
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mc_tolerancias_semilla3 as mc  # noqa: E402

nr, g, gm = mc.nr, mc.g, mc.gm


def _init(fsrc, asrc):
    g.FSRC, g.ASRC = fsrc, asrc


def comps_ideal(x1, x2):
    import numpy as np
    return gm.components_mnist(mc._P, np.pi * np.array([x1, x2], float), 2, 1, 1, mc._RU)[0]


def job(args):
    caso, x, paso, tstop = args
    t0 = time.time()
    comps = comps_ideal(*x) if caso == "ideal" else mc.componentes(*x)
    _, _, V, tg = nr.simular(comps, tstop, method="gear", step=paso)
    A = nr.analizar(V, tg, g.FSRC, tstop)
    fase = float(A["ph"][-1][-1])
    return {"caso": caso, "x": list(x), "fase_salida": fase, "fase_oculta": float(A["ph"][-1][0]),
            "fase_fasor_final": [float(v) for v in A["ph_fin"]], "amp": [float(v) for v in A["amp_fin"]],
            "t_asent_s": A["t_asent"], "bit": int(math.cos(fase) < 0), "esperado": x[0] ^ x[1],
            "segundos": time.time() - t0}


def main():
    paso, tstop, salida = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    fsrc, asrc = g.free_run()
    jobs = [(c, x, paso, tstop) for c in ("ideal", "e24") for x in mc.PATRONES]
    with ProcessPoolExecutor(max_workers=8, initializer=_init, initargs=(fsrc, asrc)) as ex:
        res = list(ex.map(job, jobs))
    for r in res:
        print(r, flush=True)
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    json.dump({"paso": paso, "tstop_s": tstop, "metodo": "gear", "fuente_hz": fsrc, "resultados": res},
              open(salida, "w"), indent=1)


if __name__ == "__main__":
    main()
