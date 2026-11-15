"""Comparacion de XOR entre EP y retropropagacion, con la misma topologia 2/1/1 con conexion directa.

EP: usa las corridas de referencia de XOR (E01_xor, 20 semillas, las mismas del capitulo de resultados);
no se vuelve a entrenar. Se evalua la exactitud de prueba y el costo final de cada corrida.
Retropropagacion: perceptron 2/1/1 con conexion directa entrada-salida, entrenado sobre los mismos
cuatro patrones y las mismas 20 semillas (la inicializacion depende solo de la semilla).

Uso: ~/venvs/ds/bin/python -I comparacion_retropropagacion_xor.py
Salida: experimentos/resultados/COMP_RETROPROPAGACION_XOR/resumen.json
"""
import json
import statistics
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
REF = RAIZ / "experimentos" / "resultados" / "E01_xor"
SALIDA = RAIZ / "experimentos" / "resultados" / "COMP_RETROPROPAGACION_XOR"
SEMILLAS = list(range(20))

X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
Y = np.array([0, 1, 1, 0], dtype=float).reshape(-1, 1)


def sigmoide(z):
    return 1.0 / (1.0 + np.exp(-z))


def bce(z, y):
    return float(np.mean(np.logaddexp(0.0, z) - y * z))


def perceptron(seed, epocas=2000, tasa=0.5):
    """Perceptron 2/1/1: oculta tanh (1 unidad), salida sigmoidea, conexion directa entrada-salida.
    Parametros: W1 (2), b1 (1), W2 (1), Wd (2), b2 (1): 7 en total."""
    rng = np.random.default_rng(seed)
    W1 = rng.normal(0.0, 0.5, size=(2, 1))
    b1 = np.zeros(1)
    W2 = rng.normal(0.0, 0.5, size=(1, 1))
    Wd = rng.normal(0.0, 0.5, size=(2, 1))
    b2 = np.zeros(1)
    n = len(X)
    for _ in range(epocas):
        H = np.tanh(X @ W1 + b1)
        z = H @ W2 + X @ Wd + b2
        p = sigmoide(z)
        dz = (p - Y) / n
        dA = (dz @ W2.T) * (1.0 - H ** 2)
        W1 -= tasa * (X.T @ dA)
        b1 -= tasa * dA.sum(axis=0)
        W2 -= tasa * (H.T @ dz)
        Wd -= tasa * (X.T @ dz)
        b2 -= tasa * dz.sum(axis=0)
    z = np.tanh(X @ W1 + b1) @ W2 + X @ Wd + b2
    acc = float(((sigmoide(z) >= 0.5).astype(int).ravel() == Y.ravel()).mean())
    return {"semilla": seed, "exactitud_prueba": acc, "costo_final": bce(z, Y),
            "n_parametros": int(W1.size + b1.size + W2.size + Wd.size + b2.size)}


def ep(seed):
    fin = json.loads((REF / f"xor_s{seed}" / "final.json").read_text())
    return {"semilla": seed, "exactitud_prueba": float(fin["acc"]), "epocas": int(fin["epocas"]),
            "n_h": int(fin["n_h"])}


def resumen(valores):
    return {"media": statistics.mean(valores), "mediana": statistics.median(valores),
            "minimo": min(valores), "maximo": max(valores),
            "desvio_estandar_muestral": statistics.stdev(valores)}


def main():
    filas_ep = [ep(s) for s in SEMILLAS]
    filas_bp = [perceptron(s) for s in SEMILLAS]
    out = {
        "experimento": "COMP_RETROPROPAGACION_XOR",
        "tarea": "XOR, cuatro patrones exactos; entrenamiento y prueba sobre los mismos cuatro patrones",
        "topologia": "2 entradas, 1 oculta, 1 salida, con conexion directa entrada-salida, 7 parametros entrenables",
        "semillas": SEMILLAS,
        "metodos": {
            "retropropagacion_perceptron": {
                "descripcion": "perceptron 2/1/1 con conexion directa, tanh oculta, sigmoidea de salida, entropia cruzada binaria, "
                               "pesos normales de desvio 0,5, sesgos nulos, descenso de gradiente de lote completo, tasa 0,5, 2000 epocas",
                "resultados_por_semilla": filas_bp,
                "exactitud_final": resumen([f["exactitud_prueba"] for f in filas_bp]),
            },
            "EP_oscilador_2_1_1": {
                "descripcion": "red de osciladores 2/1/1 con conexion directa, la configuracion de referencia de XOR "
                               "(corridas E01_xor, sin reentrenar)",
                "resultados_por_semilla": filas_ep,
                "exactitud_final": resumen([f["exactitud_prueba"] for f in filas_ep]),
            },
        },
    }
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "resumen.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    for k, v in out["metodos"].items():
        e = v["exactitud_final"]
        print(k, {kk: round(vv, 4) for kk, vv in e.items()})


if __name__ == "__main__":
    main()
