"""Agrega los final.json de un experimento: CSV por semilla y resumen con IC 95 % (bootstrap).

Uso: python agregar.py E01
Salida: experimentos/resultados/<E>/resultados_por_semilla.csv y resumen.txt
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]


def cargar(experimento):
    filas = []
    base = RAIZ / "experimentos" / "resultados" / experimento
    for fin in sorted(base.glob("*/final.json")):
        d = json.loads(fin.read_text())
        d["configuracion"] = fin.parent.name.rsplit("_s", 1)[0]
        filas.append(d)
    return filas


def bootstrap_ic(x, n=10000, seed=0):
    rng = np.random.default_rng(seed)
    medias = rng.choice(x, size=(n, len(x)), replace=True).mean(axis=1)
    return float(np.percentile(medias, 2.5)), float(np.percentile(medias, 97.5))


def main():
    experimento = sys.argv[1]
    filas = cargar(experimento)
    if not filas:
        print("sin resultados")
        return
    base = RAIZ / "experimentos" / "resultados" / experimento
    with (base / "resultados_por_semilla.csv").open("w", newline="") as f:
        campos = ["configuracion", "seed", "acc", "acc_train_final", "frac_conv", "cos_media", "eta", "beta", "K", "n_h"]
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        for d in filas:
            w.writerow(d)
    lineas = []
    for conf in sorted({d["configuracion"] for d in filas}):
        x = np.array([d["acc"] for d in filas if d["configuracion"] == conf])
        lo, hi = bootstrap_ic(x) if len(x) > 1 else (float("nan"), float("nan"))
        lineas.append(f"{conf}: n={len(x)} acc_prueba media={x.mean():.3f} sd={x.std(ddof=1) if len(x) > 1 else 0:.3f} "
                      f"IC95=[{lo:.3f}, {hi:.3f}]")
    (base / "resumen.txt").write_text("\n".join(lineas) + "\n")
    print("\n".join(lineas))


if __name__ == "__main__":
    main()
