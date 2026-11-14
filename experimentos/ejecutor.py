"""Encola las corridas de un experimento en la GPU (una por configuracion y semilla).

Uso:
  python ejecutor.py E01                      # todas las semillas (0-19), 3 corridas en paralelo
  python ejecutor.py E01 --semillas 0-4 --paralelo 4
  python ejecutor.py E01 --dry-run            # sólo lista lo que correria

Las corridas que ya tienen final.json se omiten (se puede reanudar).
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
from definiciones import EXPERIMENTOS, SEMILLAS_POR_DEFECTO  # noqa: E402


def semillas(texto):
    if texto is None:
        return SEMILLAS_POR_DEFECTO
    if "-" in texto:
        a, b = texto.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(s) for s in texto.split(",")]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("experimento", choices=sorted(EXPERIMENTOS))
    p.add_argument("--semillas", default=None)
    p.add_argument("--paralelo", type=int, default=3)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--solo", default=None, help="prefijo del nombre de configuracion (p. ej. tabla_0001)")
    a = p.parse_args()

    trabajos = []
    for cfg in EXPERIMENTOS[a.experimento]:
        if a.solo and not cfg["nombre"].startswith(a.solo):
            continue
        for s in semillas(a.semillas):
            c = dict(cfg)
            c["experimento"] = a.experimento
            c["seed"] = s
            carpeta = RAIZ / "experimentos" / "resultados" / a.experimento / f"{c['nombre']}_s{s}"
            if (carpeta / "final.json").exists():
                continue
            trabajos.append((c, carpeta))

    print(f"{a.experimento}: {len(trabajos)} corridas pendientes", flush=True)
    if a.dry_run:
        for c, _ in trabajos:
            print(json.dumps(c))
        return

    logs = RAIZ / "experimentos" / "resultados" / a.experimento / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    entorno = dict(os.environ, OSC_DEVICE="cuda", OMP_NUM_THREADS="1")
    activos = []
    pendientes = list(trabajos)
    while pendientes or activos:
        while pendientes and len(activos) < a.paralelo:
            c, carpeta = pendientes.pop(0)
            log = logs / f"{c['nombre']}_s{c['seed']}.txt"
            f = open(log, "w")
            proc = subprocess.Popen([sys.executable, "-I", str(RAIZ / "experimentos" / "worker.py"),
                                     json.dumps(c)], stdout=f, stderr=subprocess.STDOUT, env=entorno)
            activos.append((proc, f, c))
            print(f"lanzada {c['nombre']} semilla {c['seed']}", flush=True)
        time.sleep(5)
        for par in list(activos):
            proc, f, c = par
            if proc.poll() is not None:
                f.close()
                activos.remove(par)
                estado = "ok" if proc.returncode == 0 else f"error {proc.returncode}"
                print(f"terminada {c['nombre']} semilla {c['seed']}: {estado}", flush=True)


if __name__ == "__main__":
    main()
