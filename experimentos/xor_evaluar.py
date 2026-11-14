"""Evaluacion posterior al entrenamiento de un run XOR (worker.py): recalcula la exactitud de entrenamiento
y de prueba desde pesos_final.npz y, opcionalmente, la robustez a ruido gaussiano en las fases de entrada.

Uso: python xor_evaluar.py <carpeta_del_run> <json_config> [--sigmas 0,0.1,0.3,0.5]
Salida: <carpeta_del_run>/evaluacion.json
"""
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))

import worker as wk  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402
import ep_generico as eg  # noqa: E402

PRESENTACIONES = 40


def exactitud(X, y, P, n_h, K, T):
    _, to = eg.libre(X, P, n_h, K, T)
    return float((gep.decode(to) == y).mean())


def main():
    carpeta = Path(sys.argv[1])
    cfg = json.loads(sys.argv[2])
    sigmas = [0.0, 0.1, 0.3, 0.5]
    if "--sigmas" in sys.argv:
        sigmas = [float(s) for s in sys.argv[sys.argv.index("--sigmas") + 1].split(",")]
    seed = int(cfg["seed"])
    fin = json.loads((carpeta / "final.json").read_text())
    pesos = dict(np.load(carpeta / "pesos_final.npz"))
    P = {k: pesos[k] for k in pesos}
    n_h, K = int(fin["n_h"]), int(fin["K"])
    T = float(cfg.get("T", 60.0))
    eg.PASO = float(fin["paso_final"])
    Xtr, ytr, Xte, yte = wk.cargar(cfg, seed)
    out = {"seed": seed, "acc_train_pesos": exactitud(Xtr, ytr, P, n_h, K, T),
           "acc_test_pesos": exactitud(Xte, yte, P, n_h, K, T), "acc_test_final_json": fin["acc"]}
    if cfg.get("robustez"):
        Xb, yb = wk.patrones_booleanos(cfg["tabla"], n_por_patron=PRESENTACIONES, ruido=0.0)
        rob = {}
        for i, s in enumerate(sigmas):
            rng = np.random.default_rng(10000 * seed + i)
            Xs = Xb + rng.normal(scale=s, size=Xb.shape)
            rob[str(s)] = exactitud(Xs, yb, P, n_h, K, T)
        out["robustez_acc"] = rob
    (carpeta / "evaluacion.json").write_text(json.dumps(out, indent=2))
    print("EVAL", json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
