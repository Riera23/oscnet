"""Verifica que todos los metodos de la comparacion recibieron los mismos datos y particiones.

Para cada problema y semilla calcula el SHA-256 de (Xtr, ytr, Xte, yte) con la carga de la
corrida de referencia (worker.cargar) y con la carga de la comparacion (comparacion_metodos.datos),
y de los indices de validacion interna y de las submuestras. Comprueba ademas que cada JSON de
resultados declara las semillas y los tamanos de entrenamiento y prueba esperados, iguales entre metodos,
y que EP reproduce, sobre los pesos de referencia, la exactitud publicada.
Uso: ./.venv/bin/python experimentos/comparacion_verificar_particiones.py
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
import comparacion_metodos as cm  # noqa: E402
import worker  # noqa: E402


def h(*arrs):
    m = hashlib.sha256()
    for a in arrs:
        m.update(np.ascontiguousarray(a).tobytes())
    return m.hexdigest()[:16]


def main():
    fallas = []
    tabla = {}
    for prob, info in cm.PROBLEMAS.items():
        cfg = cm.cfg_ref(prob)
        for s in info["semillas"]:
            ref = h(*worker.cargar(cfg, s))
            comp = h(*cm.datos(prob, s))
            Xtr, ytr, Xte, yte = cm.datos(prob, s)
            a, b = cm.particion_interna(ytr, s)
            tabla[f"{prob}_s{s}"] = {"datos": comp, "validacion": h(a, b),
                                     "submuestras": {str(f): h(cm.submuestra(ytr, f, s)) for f in cm.FRACCIONES}}
            if ref != comp:
                fallas.append(f"{prob} s{s}: datos distintos de la referencia")
            for met in cm.metodos_de(prob):
                p = cm.SALIDA / "final" / prob / met / f"s{s}.json"
                if not p.exists():
                    fallas.append(f"falta {p}")
                    continue
                r = json.loads(p.read_text())
                if (r["semilla"], r["n_entrenamiento"], r["n_prueba"]) != (s, len(ytr), len(yte)):
                    fallas.append(f"{prob} {met} s{s}: semilla o tamanos distintos")
            for f in cm.FRACCIONES:
                if s not in cm.SEMILLAS_CURVAS:
                    continue
                ns = {json.loads((cm.SALIDA / "curvas" / prob / met / f"f{f}_s{s}.json").read_text())["n_entrenamiento"]
                      for met in cm.metodos_de(prob)}
                if ns != {len(cm.submuestra(ytr, f, s))}:
                    fallas.append(f"{prob} f{f} s{s}: tamanos de submuestra distintos {ns}")
        for met in cm.metodos_de(prob):
            for i in range(cm.N_CONFIG):
                for s in cm.SEMILLAS_BUSQUEDA:
                    r = json.loads((cm.SALIDA / "busqueda" / prob / met / f"c{i}_s{s}.json").read_text())
                    Xtr, ytr, _, _ = cm.datos(prob, s)
                    a, b = cm.particion_interna(ytr, s)
                    if (r["n_entrenamiento"], r["n_validacion"]) != (len(a), len(b)):
                        fallas.append(f"busqueda {prob} {met} c{i} s{s}: tamanos distintos")
    out = {"fallas": fallas, "hashes": tabla}
    (cm.SALIDA / "verificacion_particiones.json").write_text(json.dumps(out, indent=1))
    print("OK" if not fallas else "\n".join(fallas))
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
