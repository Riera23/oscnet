"""Control: EP (mismo estimador simetrico, beta 0,4, red 4-1-3 con I-O de E03_iris_protocolo_T60) con Adam sobre minilotes.

El gradiente de cada minilote es el estimador de EP: -(Delta de gep.ep_update con eta=1). Se aplica Adam
(0,9; 0,999; 1e-8; sin l2) con minilotes de 32 (LOTE de comparacion_metodos), 200 epocas (= 4 actualizaciones
por epoca con 112 muestras, 800 en total; EP de referencia hace 200 de lote completo). Misma inicializacion,
datos y semillas que la referencia. Tasa elegida entre TASAS con las semillas 0 y 1 y la validacion interna
(cm.particion_interna), como comparacion_control_lote.py.

Uso: ./.venv/bin/python experimentos/ep_adam.py [--procesos 24] [--semillas 30]
Salida: experimentos/resultados/EP_ADAM/
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
os.environ["OSC_DEVICE"] = "cpu"
import numpy as np
import torch
torch.set_num_threads(1)

RAIZ = Path(__file__).resolve().parents[1]
for p in ("experimentos", "benchmarks", "src"):
    sys.path.insert(0, str(RAIZ / p))
import worker  # noqa: E402
import ep_generico as eg  # noqa: E402
import ep_torch as et  # noqa: E402
import comparacion_metodos as cm  # noqa: E402
import comparacion_analisis as ca  # noqa: E402
import comparacion_correcciones as cc  # noqa: E402

SALIDA = RAIZ / "experimentos" / "resultados" / "EP_ADAM"
CLAVES = ("W_ih", "W_io", "W_ho", "b_h", "b_o")
TASAS = [1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1]
LOTE = cm.LOTE
EPOCAS = 200
PROB = "iris"


def entrenar(tasa, seed, Xtr, ytr, Xev, yev):
    cfg = cm.cfg_ref(PROB)
    n_in = Xtr.shape[1]
    K = int(cfg["K"])
    P, masks, n_h = worker.construir(cfg, seed, n_in)
    beta, T, Tn = float(cfg["beta"]), float(cfg["T"]), float(cfg["T_nudge"])
    inicio = worker.inicio_hardware
    W = np.ones((LOTE, K))
    rng = np.random.default_rng(seed + 7)
    mom = {k: np.zeros_like(P[k]) for k in CLAVES}
    vel = {k: np.zeros_like(P[k]) for k in CLAVES}
    t = 0
    paso = 20.0 / 150.0
    curva = []
    for ep in range(1, EPOCAS + 1):
        orden = rng.permutation(len(Xtr))
        cs, ac, ns = 0.0, 0.0, 0
        for i in range(0, len(orden), LOTE):
            b = orden[i:i + LOTE]
            Wb = W[:len(b)]
            paso = worker.paso_adaptivo(Xtr[b], P, n_h, K, inicio, beta, float(Wb.max()))
            P2 = {k: v.copy() for k, v in P.items()}
            c, a = et.epoca_t(Xtr[b], ytr[b], P2, n_h, K, T, 1.0, beta, paso, Wb, masks=masks, use_io=True,
                              T_nudge=Tn, update_hh=False, update_oo=False, inicio=inicio)
            cs += c * len(b); ac += a * len(b); ns += len(b)
            t += 1
            for k in CLAVES:
                g = P[k] - P2[k]  # -(delta de EP) = estimador del gradiente
                mom[k] = 0.9 * mom[k] + 0.1 * g
                vel[k] = 0.999 * vel[k] + 0.001 * g ** 2
                P[k] = P[k] - tasa * (mom[k] / (1 - 0.9 ** t)) / (np.sqrt(vel[k] / (1 - 0.999 ** t)) + 1e-8)
        curva.append({"epoca": ep, "costo": cs / ns, "acc_train": ac / ns})
    eg.PASO = paso
    acc = worker.diagnostico_arranque(Xev, yev, P, n_h, K, T, inicio)["acc"]
    return acc, curva, sum(P[k].size for k in CLAVES)


def _escribir(ruta, obj):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(obj, indent=1))


def tarea_busqueda(i, seed):
    t0 = time.perf_counter()
    Xtr, ytr, _, _ = cm.datos(PROB, seed)
    a, b = cm.particion_interna(ytr, seed)
    acc, _, _ = entrenar(TASAS[i], seed, Xtr[a], ytr[a], Xtr[b], ytr[b])
    r = {"config": i, "tasa": TASAS[i], "semilla": seed, "acc_validacion": acc, "segundos": time.perf_counter() - t0}
    _escribir(SALIDA / "busqueda" / f"c{i}_s{seed}.json", r)
    return r


def tarea_final(tasa, seed):
    t0 = time.perf_counter()
    Xtr, ytr, Xte, yte = cm.datos(PROB, seed)
    acc, curva, npar = entrenar(tasa, seed, Xtr, ytr, Xte, yte)
    r = {"semilla": seed, "tasa": tasa, "acc_prueba": acc, "n_parametros": npar, "n_entrenamiento": int(len(ytr)),
         "n_prueba": int(len(yte)), "curva": curva, "segundos": time.perf_counter() - t0}
    _escribir(SALIDA / "final" / f"s{seed}.json", r)
    return r


def comparar(S, acc, met):
    o = {s: json.loads((cm.SALIDA / "final" / PROB / met / f"s{s}.json").read_text()) for s in S}
    dif = acc - np.array([o[s]["acc_prueba"] for s in S])
    n = cc.nb(dif, o[S[0]]["n_prueba"], o[S[0]]["n_entrenamiento"])
    return {"media_otro": float(np.mean([o[s]["acc_prueba"] for s in S])), "dif_media": float(dif.mean()),
            "ic95_t": ca.ic_t(dif), "p_wilcoxon": ca.wilcoxon(dif), "ic95_nadeau_bengio": n["ic_nb"],
            "p_nadeau_bengio": float(n["p_nb"]), "factor_nb": n["factor"],
            "victorias": int((dif > 0).sum()), "empates": int((dif == 0).sum()), "derrotas": int((dif < 0).sum())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procesos", type=int, default=24)
    ap.add_argument("--semillas", type=int, default=30)
    a = ap.parse_args()
    t0 = time.perf_counter()
    with ProcessPoolExecutor(a.procesos) as ex:
        bus = list(ex.map(tarea_busqueda, *zip(*[(i, s) for i in range(len(TASAS)) for s in cm.SEMILLAS_BUSQUEDA])))
    t1 = time.perf_counter()
    medias = [float(np.mean([r["acc_validacion"] for r in bus if r["config"] == i])) for i in range(len(TASAS))]
    mejor = int(np.argmax(medias))
    sel = {"tasa": TASAS[mejor], "tasas": TASAS, "validacion_media": medias}
    _escribir(SALIDA / "seleccion.json", sel)
    S = cm.PROBLEMAS[PROB]["semillas"][:a.semillas]
    with ProcessPoolExecutor(a.procesos) as ex:
        list(ex.map(tarea_final, [TASAS[mejor]] * len(S), S))
    t2 = time.perf_counter()
    acc = np.array([json.loads((SALIDA / "final" / f"s{s}.json").read_text())["acc_prueba"] for s in S])
    res = {"descripcion": "EP (estimador simetrico, beta 0,4, 4-1-3 con I-O) con Adam, minilotes de 32, 200 epocas (800 actualizaciones)",
           "n_semillas": len(S), "seleccion": sel, "segundos": {"busqueda": round(t1 - t0, 1), "final": round(t2 - t1, 1)},
           "exactitud_prueba": ca.descr(acc), "vs_ep_referencia": comparar(S, acc, "ep"), "vs_mlp_top": comparar(S, acc, "mlp_top")}
    _escribir(SALIDA / "resumen.json", res)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
