"""Comparacion EP (red de osciladores 2/1/1 con conexion directa entrada-salida) frente a retropropagacion (perceptron 2/1/1 con la misma conexion directa)
en los cuatro patrones exactos de XOR, con semillas 0 a 7.

Uso: ~/venvs/ds/bin/python -I comparacion_retropropagacion_xor.py [--paralelo 4]
EP reusa worker.py (entrenamiento) con la configuracion de E01 (XOR_exactos), n_h=1 e io=True.
Salida: experimentos/resultados/COMP_RETROPROPAGACION_XOR/resumen.json
"""
import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "src"))
from definiciones import EXPERIMENTOS  # noqa: E402
import ep_generico as eg  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

PY = os.path.expanduser("~/venvs/ds/bin/python")
EXP = "COMP_RETROPROPAGACION_XOR"
SALIDA = RAIZ / "experimentos" / "resultados" / EXP
SEMILLAS = list(range(8))

# Patrones exactos de XOR (entrenamiento = prueba = los cuatro patrones).
X_XOR = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
Y_XOR = np.array([0, 1, 1, 0])
# Codificacion de fase del oscilador: 0 o pi, como worker.patrones_booleanos.
X_FASE = np.pi * X_XOR

# ---- EP: configuracion de E01 con patrones exactos, 2/1/1 y con conexion directa ----
E01 = EXPERIMENTOS["E01_xor"][0]
EXACTOS = dict(E01, ruido=0.0, n_por_patron=1, exactos=True)
CFG_EP = dict(EXACTOS, n_h=1, io=True, nombre="ep_2_1_1", experimento=EXP)
EP_EPOCAS = int(CFG_EP["epocas"])
EP_PASOS_LIBRE = round(CFG_EP["T"] / CFG_EP["paso"])      # 12 / 0.15 = 80
EP_PASOS_NUDGE = round(CFG_EP["T_nudge"] / CFG_EP["paso"])  # 6 / 0.15 = 40


def correr_ep(seed):
    carpeta = SALIDA / f"{CFG_EP['nombre']}_s{seed}"
    cfg = dict(CFG_EP, seed=seed)
    entorno = dict(os.environ, OSC_DEVICE="cuda", OMP_NUM_THREADS="1")
    if not (carpeta / "final.json").exists():
        subprocess.run([PY, "-I", str(RAIZ / "experimentos" / "worker.py"), json.dumps(cfg)],
                       check=True, env=entorno, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    return seed


def evaluar_ep(seed):
    carpeta = SALIDA / f"{CFG_EP['nombre']}_s{seed}"
    fin = json.loads((carpeta / "final.json").read_text())
    pesos = dict(np.load(carpeta / "pesos_final.npz"))
    P = {k: pesos[k] for k in pesos}
    n_h, K, T = int(fin["n_h"]), int(fin["K"]), float(CFG_EP["T"])
    eg.PASO = float(fin["paso_final"])
    # El worker codifica la entrada como fases 0 o pi (patrones_booleanos): usar la misma codificacion.
    _, to = eg.libre(X_FASE, P, n_h, K, T)
    acc = float((gep.decode(to) == Y_XOR).mean())
    Y = gep.target_phase(Y_XOR, K)
    costo = float(np.mean(np.sum(1 - np.cos(to - Y), axis=1)))
    # Parametros entrenables: W_ih, b_h, W_ho, b_o y W_io (la conexion directa); W_hh y W_oo quedan en cero.
    entrenables = sum(pesos[k].size for k in ("W_ih", "b_h", "W_ho", "b_o", "W_io"))
    fijos_nulos = all(np.all(pesos[k] == 0) for k in ("W_hh", "W_oo") if k in pesos)
    tiempo = None
    with (carpeta / "resumen.jsonl").open() as f:
        ultimo = json.loads(f.readlines()[-1])
        tiempo = ultimo["segundos"]
    return {
        "semilla": seed,
        "exactitud_entrenamiento": acc,
        "exactitud_prueba": acc,
        "costo_final": costo,
        "costo_final_unidades": "1 - cos(fase_salida - fase_objetivo), media sobre patrones (no es entropia cruzada)",
        "epocas": EP_EPOCAS,
        "n_parametros": int(entrenables),
        "control_acc_worker": fin["acc"],
        "control_fijos_nulos": bool(fijos_nulos),
        "tiempo_s": tiempo,
    }


# ---- Retropropagacion: perceptron 2/1/1 con conexion directa, tanh oculta, sigmoidea de salida, entropia cruzada binaria ----
def sigmoide(z):
    return 1.0 / (1.0 + np.exp(-z))


def bce(z, y):
    # -[y log p + (1-y) log(1-p)] con p = sigmoide(z), en forma estable.
    return float(np.mean(np.logaddexp(0.0, z) - y * z))


def entrenar_perceptron(seed, epocas=2000, tasa=0.5):
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0.0, 0.5, size=(2, 1))
    b1 = np.zeros(1)
    W2 = rng.normal(0.0, 0.5, size=(1, 1))
    b2 = np.zeros(1)
    Wd = rng.normal(0.0, 0.5, size=(2, 1))   # conexion directa entrada-salida
    X, y = X_XOR, Y_XOR.reshape(-1, 1).astype(float)
    n = len(X)
    for _ in range(epocas):
        H = np.tanh(X @ W1 + b1)
        z = H @ W2 + X @ Wd + b2
        p = sigmoide(z)
        dz = (p - y) / n                      # gradiente de la entropia cruzada media respecto de z
        gW2 = H.T @ dz
        gWd = X.T @ dz
        gb2 = dz.sum(axis=0)
        dA = (dz @ W2.T) * (1.0 - H ** 2)
        gW1 = X.T @ dA
        gb1 = dA.sum(axis=0)
        W1 -= tasa * gW1
        b1 -= tasa * gb1
        W2 -= tasa * gW2
        Wd -= tasa * gWd
        b2 -= tasa * gb2
    z = np.tanh(X @ W1 + b1) @ W2 + X @ Wd + b2
    acc = float(((sigmoide(z) >= 0.5).astype(int).ravel() == Y_XOR).mean())
    parametros = W1.size + b1.size + W2.size + Wd.size + b2.size
    return {
        "semilla": seed,
        "exactitud_entrenamiento": acc,
        "exactitud_prueba": acc,
        "costo_final": bce(z, y),
        "costo_final_unidades": "entropia cruzada binaria media",
        "epocas": epocas,
        "n_parametros": int(parametros),
    }


def resumen_estadistico(valores):
    return {
        "media": statistics.mean(valores),
        "mediana": statistics.median(valores),
        "minimo": min(valores),
        "maximo": max(valores),
        "desvio_estandar_muestral": statistics.stdev(valores),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--paralelo", type=int, default=4)
    args = ap.parse_args()
    SALIDA.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.paralelo) as ex:
        list(ex.map(correr_ep, SEMILLAS))
    filas_ep = [evaluar_ep(s) for s in SEMILLAS]
    t_ep = time.perf_counter() - t0  # solo evaluacion si el entrenamiento ya existia

    t0 = time.perf_counter()
    filas_bp = [entrenar_perceptron(s) for s in SEMILLAS]
    t_bp = time.perf_counter() - t0

    metodos = {
        "retropropagacion_perceptron": {
            "descripcion": "perceptron 2/1/1 con conexion directa entrada-salida, tanh oculta, sigmoidea de salida, entropia cruzada binaria, "
                           "pesos normales de desvio 0,5, sesgos nulos, descenso de gradiente de lote completo, tasa 0,5",
            "entradas": "x en {0,1}^2 (los cuatro patrones de XOR)",
            "semillas": SEMILLAS,
            "epocas": 2000,
            "n_parametros": filas_bp[0]["n_parametros"],
            "evaluaciones_gradiente_por_epoca": 1,
            "evaluaciones_gradiente_totales": 2000,
            "tiempo_total_s": round(t_bp, 2),
            "resultados_por_semilla": filas_bp,
            "exactitud_final": resumen_estadistico([f["exactitud_entrenamiento"] for f in filas_bp]),
        },
        "EP_oscilador_2_1_1": {
            "descripcion": "red de osciladores 2/1/1 con conexion directa (io=True), sigma0=0,9, eta=0,6, beta=0,35, "
                           "250 epocas, fase libre T=12 con 80 pasos, fase perturbada T=6 con 40 pasos (+beta y -beta)",
            "entradas": "fases 0 o pi para los cuatro patrones de XOR",
            "semillas": SEMILLAS,
            "epocas": EP_EPOCAS,
            "n_parametros": filas_ep[0]["n_parametros"],
            "relajaciones_por_epoca": 3,
            "pasos_integracion_por_epoca": 1 * EP_PASOS_LIBRE + 2 * EP_PASOS_NUDGE,
            "relajaciones_totales": 3 * EP_EPOCAS,
            "tiempo_total_s": round(sum(f["tiempo_s"] for f in filas_ep), 2),
            "resultados_por_semilla": filas_ep,
            "exactitud_final": resumen_estadistico([f["exactitud_entrenamiento"] for f in filas_ep]),
        },
    }
    out = {
        "experimento": EXP,
        "tarea": "XOR, cuatro patrones exactos; entrenamiento y prueba sobre los mismos cuatro patrones",
        "topologia": "2 entradas, 1 oculta, 1 salida, con conexion directa entrada-salida, 7 parametros entrenables",
        "semillas": SEMILLAS,
        "metodos": metodos,
        "notas": [
            "Exactitud de entrenamiento y de prueba coinciden: el conjunto de prueba son los mismos cuatro patrones.",
            "Los costos finales no son comparables entre metodos: EP reporta 1-cos de fase, retropropagacion entropia cruzada.",
            "Tiempos medidos en hardware distinto (EP en GPU via worker.py, perceptron en CPU con numpy); no son comparables.",
        ],
    }
    (SALIDA / "resumen.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print(json.dumps({m: metodos[m]["exactitud_final"] for m in metodos}, indent=2))


if __name__ == "__main__":
    main()
