"""Compara, semilla por semilla, la exactitud del circuito (ngspice) con la del modelo de fase.

Usa los pesos y la particion de prueba de cada corrida del protocolo Iris (docs/protocolo_iris.md,
experimento E03_iris_protocolo_T60), con el paso adaptativo y los tiempos de esa corrida.
El circuito se simula con dos arranques: el de hardware (fase inicial de cada oscilador segun sus
entradas, el que usa el protocolo) y el de reposo (tanques sin carga inicial, lo que hace el netlist
de Falstad por defecto).

Uso: python3 comparar_iris_distribucion.py [--semillas 0-29] [--muestras N]
Salida: experimentos/resultados/E03_iris_protocolo_T60/circuito_comparacion.json
"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RAIZ = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))

import gen_falstad as g  # noqa: E402
import gen_falstad_iris as gfi  # noqa: E402
import ep_generico as eg  # noqa: E402
import worker  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

CARPETA = RAIZ / "experimentos" / "resultados" / "E03_iris_protocolo_T60"
T_LIBRE = 60.0
K = 3


def cargar_corrida(seed):
    carpeta = CARPETA / f"iris_proto60_s{seed}"
    W = np.load(carpeta / "pesos_final.npz")
    P = {k: W[k] for k in W.files}
    fin = json.loads((carpeta / "final.json").read_text())
    _, _, Xte, yte = worker.cargar_iris(38 / 150, seed=seed)
    return P, fin, Xte, yte


def clase_circuito(P, x, modo):
    lineas = g.layout(gfi.components_iris(P, x))
    if modo == "hardware":
        h0, o0 = worker.inicio_hardware(x[None, :], P)
        init = [h0[0, 0], o0[0, 0], o0[0, 1], o0[0, 2]]
    else:
        init = None
    ph, _ = gfi.simulate(lineas, init=init)
    return int(np.argmax(np.cos(np.array(ph)[1:])))


def trabajo(args):
    seed, idx, modo = args
    P, _, Xte, _ = cargar_corrida(seed)
    return seed, idx, modo, clase_circuito(P, Xte[idx], modo)


def modelo_por_semilla(seed):
    P, fin, Xte, yte = cargar_corrida(seed)
    eg.PASO = fin["paso_final"]
    h0, o0 = worker.inicio_hardware(Xte, P)
    _, to = eg.relax_nudge(Xte, P, K, h0, o0, np.zeros((len(Xte), K)), np.zeros((len(Xte), K)), 0.0, T_LIBRE)
    pred = gep.decode(to)
    return pred, fin["acc"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--semillas", default="0-29")
    p.add_argument("--muestras", type=int, default=None, help="limita muestras de prueba por semilla (prueba rapida)")
    a = p.parse_args()
    a_, b_ = (int(x) for x in a.semillas.split("-"))
    semillas = list(range(a_, b_ + 1))

    g.FSRC, g.ASRC = g.free_run()
    print(f"oscilador libre: f = {g.FSRC:.2f} Hz", flush=True)

    modelo, acc_reportada, yte_por = {}, {}, {}
    for s in semillas:
        pred, acc = modelo_por_semilla(s)
        _, _, _, yte = cargar_corrida(s)
        modelo[s], acc_reportada[s], yte_por[s] = pred, acc, yte
        if (pred == yte).mean() != acc:
            raise RuntimeError(f"semilla {s}: la exactitud recalculada no coincide con final.json")

    trabajos = []
    muestras = {}
    for s in semillas:
        n = len(yte_por[s]) if a.muestras is None else min(a.muestras, len(yte_por[s]))
        muestras[s] = n
        for i in range(n):
            for modo in ("hardware", "reposo"):
                trabajos.append((s, i, modo))
    print(f"simulaciones: {len(trabajos)}", flush=True)

    circuito = {s: {"hardware": {}, "reposo": {}} for s in semillas}
    with ProcessPoolExecutor() as ex:
        for seed, idx, modo, cls in ex.map(trabajo, trabajos, chunksize=4):
            circuito[seed][modo][idx] = cls

    resumen = {}
    for s in semillas:
        n = muestras[s]
        y = yte_por[s][:n]
        ch = np.array([circuito[s]["hardware"][i] for i in range(n)])
        cr = np.array([circuito[s]["reposo"][i] for i in range(n)])
        mo = modelo[s][:n]
        resumen[s] = {
            "acc_modelo": float((mo == y).mean()),
            "acc_circuito_hardware": float((ch == y).mean()),
            "acc_circuito_reposo": float((cr == y).mean()),
            "acuerdo_circuito_hw_modelo": float((ch == mo).mean()),
            "acuerdo_circuito_reposo_modelo": float((cr == mo).mean()),
            "muestras": n,
            "pred_modelo": mo.tolist(), "pred_circuito_hardware": ch.tolist(), "pred_circuito_reposo": cr.tolist(),
            "etiquetas": y.tolist(),
        }
        print(f"semilla {s:2d}: modelo {resumen[s]['acc_modelo']:.3f}  circuito hw {resumen[s]['acc_circuito_hardware']:.3f}  "
              f"circuito reposo {resumen[s]['acc_circuito_reposo']:.3f}  acuerdo hw-modelo {resumen[s]['acuerdo_circuito_hw_modelo']:.3f}", flush=True)

    CARPETA.mkdir(parents=True, exist_ok=True)
    (CARPETA / "circuito_comparacion.json").write_text(json.dumps(
        {"frecuencia_libre_hz": g.FSRC, "resumen": resumen}, indent=1))
    print("guardado en", CARPETA / "circuito_comparacion.json")


if __name__ == "__main__":
    main()
