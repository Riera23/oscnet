"""EP con la configuracion de referencia y beta chico (control del sesgo del estimador por beta finito).

Uso: python ep_beta_chico.py PROBLEMA --beta B [--semillas 0-29] [--paralelo 24]
PROBLEMA: xor | iris. Mismas epocas, tasa de aprendizaje y semillas que la referencia. Se puede reanudar.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
from definiciones import EXPERIMENTOS  # noqa: E402

REF = {"xor": ("E01_xor", 250, 20), "iris": ("E03_iris_protocolo_T60", 200, 30)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("problema", choices=sorted(REF))
    p.add_argument("--semillas", default=None)
    p.add_argument("--paralelo", type=int, default=24)
    p.add_argument("--epocas", type=int, default=None)
    p.add_argument("--beta", type=float, required=True)
    a = p.parse_args()
    exp, ep, n = REF[a.problema]
    if a.epocas:
        ep = a.epocas
    sem = range(n)
    if a.semillas:
        x, y = a.semillas.split("-")
        sem = range(int(x), int(y) + 1)
    base = dict(EXPERIMENTOS[exp][0])
    nombre_exp = f"EP_BETA_{a.problema}_{str(a.beta).replace('.', '')}"
    salida = RAIZ / "experimentos" / "resultados" / nombre_exp
    (salida / "logs").mkdir(parents=True, exist_ok=True)
    trabajos = []
    for s in sem:
        c = dict(base, experimento=nombre_exp, seed=s, epocas=ep, beta=a.beta)
        carpeta = salida / f"{c['nombre']}_s{s}"
        if not (carpeta / "final.json").exists():
            trabajos.append(c)
    print(f"{nombre_exp}: {len(trabajos)} corridas, {ep} epocas, beta {a.beta}", flush=True)
    entorno = dict(os.environ, OSC_DEVICE="cpu", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    activos = []
    while trabajos or activos:
        while trabajos and len(activos) < a.paralelo:
            c = trabajos.pop(0)
            f = open(salida / "logs" / f"{c['nombre']}_s{c['seed']}.txt", "w")
            pr = subprocess.Popen([str(Path(sys.prefix) / "bin" / "python"), "-I", str(RAIZ / "experimentos" / "worker.py"), json.dumps(c)],
                                  stdout=f, stderr=subprocess.STDOUT, env=entorno)
            activos.append((pr, f, c))
        time.sleep(5)
        for par in list(activos):
            pr, f, c = par
            if pr.poll() is not None:
                f.close()
                activos.remove(par)
                print(f"terminada {c['nombre']} s{c['seed']}: {'ok' if pr.returncode == 0 else 'error'}", flush=True)


if __name__ == "__main__":
    main()
