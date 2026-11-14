"""Corrida de la busqueda MOEA/D y del control aleatorio sobre Iris 4-1-3 (docs/moead.md).

Guarda por generacion (MOEA/D) y por lote (control) un estado completo que permite reanudar:
  resultados/MOEAD_IRIS/estado_moead.pkl     estado tras la ultima generacion terminada
  resultados/MOEAD_IRIS/estado_aleatoria.pkl estado tras el ultimo lote
  resultados/MOEAD_IRIS/progreso.log         una linea por generacion/lote (tiempo, evaluaciones, hipervolumen)
Al terminar escribe:
  resultados/MOEAD_IRIS/moead.json, aleatoria.json (frente, historia del hipervolumen, configuracion)

Uso:
  python moead_iris_run.py                 # MOEA/D y luego control, reanudando si hay estado
  python moead_iris_run.py --solo moead
  python moead_iris_run.py --solo aleatoria
  python moead_iris_run.py --desde_cero    # ignora estados previos
"""
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import moead_iris as m  # noqa: E402
from oscnet.optimization import moead as mo  # noqa: E402
from oscnet.optimization import topology as topo  # noqa: E402

SALIDA = Path(__file__).resolve().parent / "resultados" / "MOEAD_IRIS"
CFG = mo.MOEADConfig(N=50, T=10, generations=40, CR=1.0, F=0.5, eta_m=20.0, delta=0.9, n_r=2, rho0=0.5, seed=0)
LOTE_ALEATORIO = 50


def _escribir_pickle(ruta: Path, obj) -> None:
    tmp = ruta.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(obj, f)
    tmp.replace(ruta)


def _log(linea: str) -> None:
    SALIDA.mkdir(parents=True, exist_ok=True)
    with open(SALIDA / "progreso.log", "a") as f:
        f.write(linea + "\n")
    print(linea, flush=True)


def serializar(archivo, evaluaciones, historia=None, extra=None):
    return {
        "evaluaciones": evaluaciones,
        "frente": [{"z": s.z.astype(int).tolist(), "f1": s.objetivos[0], "f2": s.objetivos[1],
                    "acc_validacion": 1.0 - s.objetivos[0], "n_aristas": int(s.z.sum())}
                   for s in sorted(archivo, key=lambda s: s.objetivos[1])],
        "historia_hv": historia or [],
        **(extra or {}),
    }


def correr_moead(desde_cero: bool):
    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = SALIDA / "estado_moead.pkl"
    estado = None
    if ruta.exists() and not desde_cero:
        with open(ruta, "rb") as f:
            estado = pickle.load(f)
        _log(f"reanudando MOEA/D desde la generacion {estado['generacion']}")
    inicio = time.perf_counter()
    marca = {"t": time.perf_counter()}

    def al_terminar(e):
        ahora = time.perf_counter()
        hv = e["historia_hv"][-1]
        _log(f"MOEA/D gen {e['generacion']:2d}/{CFG.generations} | evaluaciones {e['evaluaciones']} | "
             f"frente {len(e['archivo'])} | hipervolumen {hv:.4f} | {ahora - marca['t']:.0f} s esta generacion | "
             f"{(ahora - inicio) / 60:.1f} min desde el inicio de esta sesion")
        marca["t"] = ahora
        _escribir_pickle(ruta, e)
        # Trayectoria: frente y poblacion de esta generacion, para seguir la busqueda despues.
        trayectoria = {
            "generacion": e["generacion"],
            "evaluaciones": e["evaluaciones"],
            "hipervolumen": hv,
            "frente": [{"z": s.z.astype(int).tolist(), "f1": s.objetivos[0], "f2": s.objetivos[1]}
                       for s in sorted(e["archivo"], key=lambda s: s.objetivos[1])],
            "poblacion": [{"z": z.astype(int).tolist(), "f1": f[0], "f2": f[1]}
                          for z, f in zip(e["Z"], e["F"])],
        }
        (SALIDA / "trayectoria").mkdir(exist_ok=True)
        (SALIDA / "trayectoria" / f"gen_{e['generacion']:02d}.json").write_text(json.dumps(trayectoria))

    opt = mo.MOEADOptimizer(m.SPEC, evaluator=m.objetivos, config=CFG, evaluador_lote=m.objetivos_lote)
    res = opt.ejecutar(al_terminar_generacion=al_terminar, estado=estado)
    (SALIDA / "moead.json").write_text(json.dumps(
        serializar(res.archivo, res.evaluaciones, res.historia_hv, {"config": CFG.__dict__}), indent=1))
    _log(f"MOEA/D terminado: {res.evaluaciones} evaluaciones, frente de {len(res.archivo)} puntos")
    return res


def correr_aleatoria(n_evaluaciones: int, desde_cero: bool):
    SALIDA.mkdir(parents=True, exist_ok=True)
    ruta = SALIDA / "estado_aleatoria.pkl"
    if ruta.exists() and not desde_cero:
        with open(ruta, "rb") as f:
            st = pickle.load(f)
        rng = np.random.default_rng(CFG.seed)
        rng.bit_generator.state = st["rng_state"]
        archivo, restantes, hechas = st["archivo"], st["restantes"], st["hechas"]
        _log(f"reanudando control aleatorio con {hechas} evaluaciones hechas")
    else:
        rng = np.random.default_rng(CFG.seed)
        archivo, restantes, hechas = [], n_evaluaciones, 0
    inicio = time.perf_counter()
    while restantes > 0:
        k = min(LOTE_ALEATORIO, restantes)
        zs = [topo.random_feasible_z(m.SPEC, rng, rho0=CFG.rho0) for _ in range(k)]
        fs = m.objetivos_lote(zs)
        for z, f in zip(zs, fs):
            archivo = mo.actualizar_archivo(archivo, mo.Solucion(z=z.copy(), objetivos=f))
        restantes -= k
        hechas += k
        hv = mo.hipervolumen_2d([s.objetivos for s in archivo])
        _log(f"aleatoria {hechas}/{n_evaluaciones} | frente {len(archivo)} | hipervolumen {hv:.4f} | "
             f"{(time.perf_counter() - inicio) / 60:.1f} min desde el inicio de esta sesion")
        _escribir_pickle(ruta, {"rng_state": rng.bit_generator.state, "archivo": archivo,
                                "restantes": restantes, "hechas": hechas})
    (SALIDA / "aleatoria.json").write_text(json.dumps(
        serializar(archivo, hechas, extra={"rho0": CFG.rho0, "seed": CFG.seed}), indent=1))
    _log(f"aleatoria terminada: {hechas} evaluaciones, frente de {len(archivo)} puntos")


if __name__ == "__main__":
    # Solo MOEA/D: no se corre control aleatorio (decision del proyecto). correr_aleatoria queda disponible.
    correr_moead("--desde_cero" in sys.argv)
