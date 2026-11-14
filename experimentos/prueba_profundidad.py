"""Prueba de profundidad y diversidad en la busqueda 3x3 (semilla 0).

1) Muestrea redes aleatorias factibles con profundidad 1, 2 y 3 (20 de cada una), las entrena con el
   mismo f1 de la busqueda (4 pliegues sobre datos de busqueda) y compara exactitud, aristas y osciladores.
2) Mide la diversidad de la poblacion final (distancia de Hamming media entre genotipos binarizados).
Salida: resultados/PRUEBA_PROFUNDIDAD/resultados.json
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moead_capas as m  # noqa: E402

RAIZ = Path(__file__).resolve().parents[0]
SAL = RAIZ / "resultados" / "PRUEBA_PROFUNDIDAD"
POR_PROFUNDIDAD = 20


def dominada(f, otros):
    return any(all(o <= v for o, v in zip(g, f)) and any(o < v for o, v in zip(g, f)) for g in otros)


def main():
    rng = np.random.default_rng(123)
    grupos = {1: [], 2: [], 3: []}
    intentos = 0
    while min(len(v) for v in grupos.values()) < POR_PROFUNDIDAD:
        intentos += 1
        a = m.decode(m.encode_aleatorio(rng))
        if len(grupos[a.L]) < POR_PROFUNDIDAD:
            grupos[a.L].append(a)
    archs, prof = [], []
    for L, lst in grupos.items():
        archs += lst
        prof += [L] * len(lst)
    Xf, yf, Xv, yv = m.datos_pliegues()
    t0 = time.perf_counter()
    acc = m.entrenar_lote(archs, Xf, yf, Xv, yv, list(range(m.N_PLIEGUES)))
    tiempo = time.perf_counter() - t0
    F = [m.objetivos(a, e) for a, e in zip(archs, acc)]
    filas = [{"profundidad": p, "exactitud_val": float(e), "f": [float(v) for v in f],
              "aristas": a.n_aristas, "ocultos": a.n_nodos}
             for p, a, e, f in zip(prof, archs, acc, F)]
    resumen = {}
    for L in (1, 2, 3):
        g = [r for r in filas if r["profundidad"] == L]
        resumen[str(L)] = {
            "n": len(g),
            "exactitud_media": float(np.mean([r["exactitud_val"] for r in g])),
            "exactitud_max": float(np.max([r["exactitud_val"] for r in g])),
            "aristas_mediana": float(np.median([r["aristas"] for r in g])),
            "ocultos_media": float(np.mean([r["ocultos"] for r in g])),
            "dominadas_por_otra_redes_de_prof1_o_prof2_3": None,
        }
    otras = {L: [r["f"] for r in filas if r["profundidad"] == L] for L in (1, 2, 3)}
    for L in (2, 3):
        resumen[str(L)]["dominadas_por_alguna_prof1"] = int(sum(dominada(r["f"], otras[1]) for r in filas if r["profundidad"] == L))
        resumen[str(L)]["dominadas_por_alguna_de_cualquier_profundidad"] = int(
            sum(dominada(r["f"], [q["f"] for q in filas if q is not r]) for r in filas if r["profundidad"] == L))
    for L in (1,):
        resumen[str(L)].pop("dominadas_por_otra_redes_de_prof1_o_prof2_3")
    # diversidad de la poblacion final
    with open(RAIZ / "resultados" / "MOEAD_CAPAS_L3W3" / "estado.pkl", "rb") as fh:
        class U(pickle.Unpickler):
            def find_class(self, mod, name):
                return super().find_class("moead_capas" if mod == "__main__" else mod, name)
        est = U(fh).load()
    B = (np.asarray(est["X"]) >= 0.5).astype(int)
    dist = [int((B[i] != B[j]).sum()) for i in range(len(B)) for j in range(i + 1, len(B))]
    diversidad = {"hamming_media": float(np.mean(dist)), "bits_totales": int(B.shape[1]),
                  "bits_fijos": int(np.sum(B.min(0) == B.max(0))),
                  "profundidades_poblacion_final": {str(k): int(v) for k, v in
                                                    zip(*np.unique([m.decode(x).L for x in est["X"]], return_counts=True))}}
    SAL.mkdir(parents=True, exist_ok=True)
    out = {"muestreo_intentos": intentos, "tiempo_entrenamiento_s": tiempo, "resumen": resumen,
           "redes": filas, "diversidad_poblacion_final": diversidad}
    (SAL / "resultados.json").write_text(json.dumps(out, indent=2))
    print(json.dumps({"resumen": resumen, "diversidad": diversidad, "tiempo": tiempo}, indent=2))


if __name__ == "__main__":
    main()
