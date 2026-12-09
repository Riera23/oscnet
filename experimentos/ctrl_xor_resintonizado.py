"""XOR semilla 3, valores ideales, fuente = frecuencia libre medida con el mismo paso (Gear). Reutiliza ctrl_xor_paso.job."""
import json, sys, math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / "docs/spice"), str(RAIZ / "experimentos")]
import ctrl_xor_paso as cx, ctrl_paso_resintonizado as cr
g = cx.g


def job(a):
    paso, f, A, x = a
    g.FSRC, g.ASRC = f, A
    r = cx.job(("ideal", x, paso, 3.0)); r["paso"] = paso; r["fuente_hz"] = f
    return r


if __name__ == "__main__":
    jobs = []
    for paso in ("5u", "1u", "0.5u"):
        f, A = cr.libre("gear", paso)
        jobs += [(paso, f, A, x) for x in cx.mc.PATRONES]
    with ProcessPoolExecutor(12) as ex:
        res = list(ex.map(job, jobs))
    for r in res: print(r["paso"], r["fuente_hz"], r["x"], r["fase_salida"], r["bit"], r["esperado"], flush=True)
    json.dump(res, open(RAIZ / "experimentos/resultados/CTRL_PASO_RESINTONIZADO/xor_resintonizado.json", "w"), indent=1)
