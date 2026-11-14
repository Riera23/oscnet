"""Barridos de XOR en el sustrato RLC (n_h=1 salvo indicacion): dispersion de frecuencias sigma_omega,
desfasaje de Sakaguchi alpha con n_h=1 (300 epocas) y con n_h=3 (200 epocas, eta 0,5, beta 0,3).

Uso: python -I rlc_barridos_xor.py <estudio> [procesos]
  estudio: sigma_omega | alpha_nh1 | alpha_nh3
Salida: resultados/RLC_BARRIDO_<ESTUDIO>/resumen.json
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from oscnet.core.models import KuramotoModel
from oscnet.experiments import general_ep as gep

RAIZ = Path(__file__).resolve().parents[1]
X_XOR = np.array([[0.0, 0.0], [0.0, np.pi], [np.pi, 0.0], [np.pi, np.pi]])
Y_XOR = np.array([0, 1, 1, 0])
EP_KW = dict(eta=0.6, beta=0.35, t_free=(0, 12), t_nudge=(0, 6), steps_free=80, steps_nudge=40)
EP_KW_W = dict(eta=0.5, beta=0.3, t_free=(0, 10), t_nudge=(0, 5), steps_free=60, steps_nudge=30)
N_SEMILLAS = 30


def steps_for_omega(sigma_omega, t_span, steps_per_period=30):
    omega_scale = max(3 * sigma_omega, 1.4)
    h_needed = (2 * np.pi / omega_scale) / steps_per_period
    return max(10, int(np.ceil(t_span / h_needed)))


def tarea_sigma(s, epochs=250, seed_omega=0):
    rng_om = np.random.default_rng(seed_omega)
    omega_h = rng_om.normal(scale=s, size=1)
    omega_o = rng_om.normal(scale=s, size=1)
    t_free, t_nudge = (0.0, 12.0), (0.0, 6.0)
    sf, sn = steps_for_omega(s, t_free[1]), steps_for_omega(s, t_nudge[1])
    modelo = KuramotoModel(alpha=0.0)
    accs = []
    for seed in range(N_SEMILLAS):
        P = gep.init_params(2, 1, 1, seed=seed, scale=0.9)
        acc = 0.0
        for _ in range(epochs):
            acc, _ = gep.train_epoch(X_XOR, Y_XOR, P, 1, 1, model=modelo, omega_h=omega_h, omega_o=omega_o,
                                     eta=0.6, beta=0.35, t_free=t_free, t_nudge=t_nudge, steps_free=sf, steps_nudge=sn)
        accs.append(float(acc))
    return dict(valor=s, omega_h=omega_h.tolist(), omega_o=omega_o.tolist(), steps_free=sf, steps_nudge=sn, exactitud=accs)


def tarea_alpha(args):
    a, n_h, epochs, scale, kw = args
    modelo = KuramotoModel(alpha=a)
    accs = []
    for seed in range(N_SEMILLAS):
        P = gep.init_params(2, n_h, 1, seed=seed, scale=scale)
        acc = 0.0
        for _ in range(epochs):
            acc, _ = gep.train_epoch(X_XOR, Y_XOR, P, n_h, 1, model=modelo, **kw)
        accs.append(float(acc))
    return dict(valor=a, exactitud=accs)


def resumir(fila):
    a = np.array(fila["exactitud"])
    fila.update(media=float(a.mean()), desvio_poblacional=float(a.std()), desvio_muestral=float(a.std(ddof=1)),
                fraccion_exactitud_1=float(np.mean(a == 1.0)), n_exactitud_1=int(np.sum(a == 1.0)),
                mesetas={str(p): int(np.sum(np.isclose(a, p))) for p in (0.25, 0.5, 0.75, 1.0)})
    return fila


def kwj(kw):
    return {k: (list(v) if isinstance(v, tuple) else v) for k, v in kw.items()}


if __name__ == "__main__":
    est = sys.argv[1]
    nproc = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    t0 = time.time()
    valores = [0.0, 0.1, 0.5, 1, 5, 10] if est == "sigma_omega" else [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    if est == "sigma_omega":
        cfg = dict(n_h=1, sigmas=valores, epocas=250, semillas=list(range(N_SEMILLAS)), seed_omega=0, escala_init=0.9, EP_KW=kwj(EP_KW),
                   nota="paso adaptado a omega (steps_for_omega); omega_h y omega_o sorteados una vez por sigma con semilla 0")
        with Pool(nproc) as p:
            filas = p.map(tarea_sigma, valores, chunksize=1)
    elif est == "alpha_nh1":
        cfg = dict(n_h=1, alphas=valores, epocas=300, semillas=list(range(N_SEMILLAS)), escala_init=0.9, EP_KW=kwj(EP_KW),
                   nota="alpha=0 se corre a 300 epocas como el resto del barrido")
        with Pool(nproc) as p:
            filas = p.map(tarea_alpha, [(a, 1, 300, 0.9, EP_KW) for a in valores], chunksize=1)
    elif est == "alpha_nh3":
        cfg = dict(n_h=3, alphas=valores, epocas=200, semillas=list(range(N_SEMILLAS)), escala_init=0.7, EP_KW=kwj(EP_KW_W))
        with Pool(nproc) as p:
            filas = p.map(tarea_alpha, [(a, 3, 200, 0.7, EP_KW_W) for a in valores], chunksize=1)
    filas = [resumir(f) for f in filas]
    cfg["segundos"] = time.time() - t0
    d = RAIZ / "experimentos" / "resultados" / f"RLC_BARRIDO_{est.upper()}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "resumen.json").write_text(json.dumps(dict(configuracion=cfg, filas=filas), indent=1, ensure_ascii=False))
    for f in filas:
        print(f["valor"], round(f["media"], 3), round(f["desvio_poblacional"], 3), f["fraccion_exactitud_1"], f["mesetas"])
