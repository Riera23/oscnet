"""Corre los experimentos XOR del protocolo final (semillas 0 a 19) y escribe resumen.json por experimento.

Uso: python xor_protocolo_final.py [--paralelo 4] [--solo XOR_exactos]
Cada run: worker.py (entrenamiento) y luego xor_evaluar.py (exactitud recalculada y, si corresponde, robustez).
Salida: experimentos/resultados/<XOR_nombre>/<nombre>_s<seed>/ y experimentos/resultados/<XOR_nombre>/resumen.json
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

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
from definiciones import EXPERIMENTOS  # noqa: E402

PY = os.path.expanduser("~/venvs/ds/bin/python")
SEMILLAS = list(range(20))
E01 = EXPERIMENTOS["E01_xor"][0]
EXACTOS = dict(E01, ruido=0.0, n_por_patron=1, exactos=True)
CONFIGURACIONES = {
    "XOR_exactos": [dict(EXACTOS, nombre="exactos")],
    "XOR_robustez_fase": [dict(E01, nombre="robustez", robustez=True)],
    "XOR_no_negativo_exactos": [dict(EXACTOS, nombre="nonneg_exactos", no_negativo=True)],
    "XOR_no_negativo_E01": [dict(E01, nombre="nonneg_E01", no_negativo=True)],
    "IRIS_no_negativo": [dict(EXPERIMENTOS["E03_iris_protocolo_T60"][0], nombre="nonneg", no_negativo=True)],
}


def resumen(exp, cfg):
    base = RAIZ / "experimentos" / "resultados" / exp
    filas = []
    for s in SEMILLAS:
        d = base / f"{cfg['nombre']}_s{s}"
        fin = json.loads((d / "final.json").read_text())
        fila = {"seed": s, "acc_test": fin["acc"]}
        ev = d / "evaluacion.json"
        if ev.exists():
            e = json.loads(ev.read_text())
            fila["acc_train"] = e["acc_train_pesos"]
            if "robustez_acc" in e:
                fila["robustez_acc"] = e["robustez_acc"]
        filas.append(fila)
    def est(x):
        return {"media": statistics.mean(x), "mediana": statistics.median(x), "min": min(x), "max": max(x),
                "fraccion_exitosa": sum(v == 1.0 for v in x) / len(x)}
    out = {"experimento": exp, "configuracion": {k: v for k, v in cfg.items()}, "n_semillas": len(filas),
           "acc_prueba": est([f["acc_test"] for f in filas])}
    if "acc_train" in filas[0]:
        out["acc_entrenamiento"] = est([f["acc_train"] for f in filas])
    if "robustez_acc" in filas[0]:
        out["robustez_por_sigma"] = {}
        for s in filas[0]["robustez_acc"]:
            out["robustez_por_sigma"][s] = est([f["robustez_acc"][s] for f in filas])
    out["semillas"] = filas
    (base / "resumen.json").write_text(json.dumps(out, indent=2))
    return out


def correr(exp, cfg, seed):
    base = RAIZ / "experimentos" / "resultados" / exp
    carpeta = base / f"{cfg['nombre']}_s{seed}"
    logs = base / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    entorno = dict(os.environ, OSC_DEVICE="cuda", OMP_NUM_THREADS="1")
    c = dict(cfg, experimento=exp, seed=seed)
    with open(logs / f"{cfg['nombre']}_s{seed}.txt", "w") as f:
        if not (carpeta / "final.json").exists():
            subprocess.run([PY, "-I", str(RAIZ / "experimentos" / "worker.py"), json.dumps(c)],
                           stdout=f, stderr=subprocess.STDOUT, env=entorno, check=True)
        if not (carpeta / "evaluacion.json").exists():
            subprocess.run([PY, "-I", str(RAIZ / "experimentos" / "xor_evaluar.py"), str(carpeta), json.dumps(c)],
                           stdout=f, stderr=subprocess.STDOUT, env=entorno, check=True)
    return exp, seed


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--paralelo", type=int, default=4)
    p.add_argument("--solo", default=None)
    a = p.parse_args()
    t0 = time.perf_counter()
    trabajos = [(exp, cfg, s) for exp, cfgs in CONFIGURACIONES.items() if a.solo in (None, exp)
                for cfg in cfgs for s in SEMILLAS]
    with ThreadPoolExecutor(max_workers=a.paralelo) as ex:
        for exp, seed in ex.map(lambda t: correr(*t), trabajos):
            print(f"lista {exp} semilla {seed}", flush=True)
    for exp, cfgs in CONFIGURACIONES.items():
        if a.solo in (None, exp):
            for cfg in cfgs:
                r = resumen(exp, cfg)
                print(exp, json.dumps({k: r[k] for k in r if k.startswith("acc") or k == "robustez_por_sigma"}), flush=True)
    print(f"TIEMPO_TOTAL_S {time.perf_counter() - t0:.1f}", flush=True)


if __name__ == "__main__":
    main()
