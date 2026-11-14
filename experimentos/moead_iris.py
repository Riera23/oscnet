"""Evaluador EP para la busqueda MOEA/D de arquitectura sobre Iris 4-1-3 (docs/moead.md, sec. 9).

Cada arquitectura ``z`` (sobre E_max sin O-O) se entrena con el protocolo de Iris
(docs/protocolo_iris.md), con 100 epocas en la busqueda: eta 1,5, beta 0,4, T 60 / 30, paso adaptativo,
arranque de hardware.
La validacion es por 4 pliegues estratificados sobre los 112 datos de entrenamiento de la particion de
busqueda (semilla 0): cada pliegue entrena con 84 y valida con 28, con una semilla de inicializacion por pliegue.
La exactitud de la arquitectura es la fraccion de los 112 datos predichos correctamente fuera de su pliegue.
El conjunto de prueba de esa particion no se usa.
La parte del entrenamiento replica el bucle de ``worker.ejecutar`` con mascaras de arquitectura.
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))

import ep_generico as eg  # noqa: E402
import ep_torch as et  # noqa: E402
import worker  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402
from oscnet.optimization import topology as topo  # noqa: E402

SPEC = topo.build_emax(4, 1, 3, con_oo=False)
K, N_H = 3, 1
EPOCAS = 100  # busqueda; los extremos se reevaluan con 200 epocas (protocolo de Iris)
ETA, BETA = 1.5, 0.4
T_LIBRE, T_NUDGE = 60.0, 30.0
PARTICION_BUSQUEDA = 0
N_PLIEGUES = 4


@lru_cache(maxsize=1)
def pliegues_busqueda():
    """Lista de (indices_entrenamiento, indices_validacion, Xtr, ytr) para los N_PLIEGUES pliegues."""
    from sklearn.model_selection import StratifiedKFold

    Xtr, ytr, _, _ = worker.cargar_iris(38 / 150, seed=PARTICION_BUSQUEDA)
    skf = StratifiedKFold(n_splits=N_PLIEGUES, shuffle=True, random_state=PARTICION_BUSQUEDA)
    return [(tr, va) for tr, va in skf.split(Xtr, ytr)], Xtr, ytr


def entrenar(z: np.ndarray, semilla: int, Xf, yf, Xev, yev, epocas: int = EPOCAS):
    """Entrena EP con la arquitectura ``z`` y devuelve (exactitud en Xev, exactitud de entrenamiento por epoca)."""
    masks = topo.z_to_masks(SPEC, z)
    P = gep.init_params(SPEC.n_in, N_H, K, seed=semilla, scale=0.7, use_io=True,
                        use_hh=False, use_oo=False, **masks)
    W = np.ones((len(yf), K))
    curva = []
    paso = 20.0 / 150.0
    for ep in range(1, epocas + 1):
        idx = np.random.default_rng(1000 * semilla + ep).choice(len(Xf), size=min(200, len(Xf)), replace=False)
        paso = worker.paso_adaptivo(Xf[idx], P, N_H, K, worker.inicio_hardware, BETA, float(W.max()))
        _, acc = et.epoca_t(Xf, yf, P, N_H, K, T_LIBRE, ETA, BETA, paso, W, masks=masks, use_io=True,
                            T_nudge=T_NUDGE, update_hh=False, update_oo=False, inicio=worker.inicio_hardware)
        curva.append(acc)
    eg.PASO = paso
    h0, o0 = worker.inicio_hardware(Xev, P)
    _, to = eg.relax_nudge(Xev, P, K, h0, o0, np.zeros((len(Xev), K)), np.zeros((len(Xev), K)), 0.0, T_LIBRE)
    acc_ev = float((gep.decode(to) == yev).mean())
    return acc_ev, curva


def _tarea(args):
    """Entrena el pliegue k de la arquitectura z y devuelve (aciertos fuera de pliegue, tamano del pliegue)."""
    z, k = args
    pliegues, Xtr, ytr = pliegues_busqueda()
    tr, va = pliegues[k]
    acc, _ = entrenar(z, k, Xtr[tr], ytr[tr], Xtr[va], ytr[va])
    return acc * len(va), len(va)


def objetivos_lote(zs: list[np.ndarray], procesos: int = 24) -> list[tuple[float, float]]:
    """(f1, f2) de cada arquitectura: f1 = 1 - exactitud fuera de pliegue, f2 = fraccion de aristas.
    Cada arquitectura x cada pliegue es una tarea independiente, en paralelo."""
    from concurrent.futures import ProcessPoolExecutor

    tareas = [(i, k) for i in range(len(zs)) for k in range(N_PLIEGUES)]
    aciertos = np.zeros(len(zs))
    total = 0
    with ProcessPoolExecutor(max_workers=procesos) as ex:
        resultados = ex.map(_tarea, [(zs[i], k) for i, k in tareas], chunksize=1)
        for (i, _), (acc_n, n) in zip(tareas, resultados):
            aciertos[i] += acc_n
    n_total = len(pliegues_busqueda()[1])
    return [(1.0 - float(aciertos[i]) / n_total, float(zs[i].sum()) / SPEC.n_emax) for i in range(len(zs))]


def objetivos(z: np.ndarray) -> tuple[float, float]:
    """Version de una sola arquitectura (misma definicion que objetivos_lote)."""
    return objetivos_lote([z], procesos=N_PLIEGUES)[0]
