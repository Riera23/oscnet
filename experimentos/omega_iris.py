"""Sensibilidad de EP a frecuencias naturales omega_i != 0 en el protocolo de Iris (T60).

Dinamica con omega (fuera del worker, que fija omega = 0):
    dtheta_i/dt = omega_i + sum_j K_ij sin(theta_j - theta_i)   (i libres: ocultas y salidas)
La regla de EP y el paso adaptativo replican worker.py / ep_torch.py (en numpy).

Modos:
  validar   : sigma = 0 reproduce final.json (acc y convergencia libre) para semillas dadas.
  evaluar   : red entrenada con omega = 0, evaluada en prueba con omega_i = sigma * z_ir,
              z_ir ~ N(0,1), r = realizaciones (una por fila de omega, fija para toda la prueba).
  entrenar  : EP con omega fijo (no entrenable) = sigma * z_s; variante FUERA DEL PROTOCOLO.

Uso (desde experimentos/):
  ~/venvs/ds/bin/python -I omega_iris.py validar
  ~/venvs/ds/bin/python -I omega_iris.py evaluar  --seeds 0-19 --reps 10 --sigmas 0,0.05,0.1,0.2,0.5 --out RUTA.json
  ~/venvs/ds/bin/python -I omega_iris.py entrenar --seeds 0-9 --sigmas 0,0.1,0.5 --out RUTA.json
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "src"))

import worker  # noqa: E402
import ep_generico as eg  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

RES = RAIZ / "experimentos" / "resultados" / "E03_iris_protocolo_T60"
CFG = {"dataset": "iris", "test": 38 / 150, "particion": "semilla"}
N_IN, N_H, K = 4, 1, 3
EPOCAS, ETA, BETA, T, T_NUDGE = 200, 1.5, 0.4, 60.0, 30.0
PASO_MAX = 20.0 / 150.0


def relax(X, P, n_h, n_out, th0, to0, omega, T, paso, beta=0.0, Y=None, Wm=None):
    """RK4 de paso fijo (como ep_generico.relax_nudge) con omega sumado a los nodos libres.
    omega: array broadcastable a (B, n_h + n_out)."""
    B = X.shape[0]
    Kmat, layout = gep.build_augmented_K(P, X.shape[1], n_h, n_out, beta=0.0)
    _, _, h0, _, _, _ = layout
    n = int(round(T / paso))
    h = T / n
    zero = np.zeros((B, 1))
    om = np.broadcast_to(np.asarray(omega, dtype=float), (B, n_h + n_out))
    if Y is None:
        Y = np.zeros((B, n_out))
        Wm = np.zeros((B, n_out))

    def f(x):
        th_all = np.concatenate([zero, X, x], axis=1)
        s, c = np.sin(th_all), np.cos(th_all)
        A = s @ Kmat.T
        Bc = c @ Kmat.T
        dx = c[:, h0:] * A[:, h0:] - s[:, h0:] * Bc[:, h0:]
        dx[:, n_h:] += -beta * Wm * np.sin(x[:, n_h:] - Y)
        return dx + om

    x = np.concatenate([th0, to0], axis=1)
    for _ in range(n):
        k1 = f(x)
        k2 = f(x + 0.5 * h * k1)
        k3 = f(x + 0.5 * h * k2)
        k4 = f(x + h * k3)
        x = x + (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
    return x[:, :n_h], x[:, n_h:]


def velocidad(X, P, n_h, n_out, th, to, omega, paso):
    """Igual que worker.velocidad, pero con omega en el paso."""
    _, to2 = relax(X, P, n_h, n_out, th, to, omega, paso, paso)
    return np.abs(np.angle(np.exp(1j * (to2 - to)))).max(axis=1) / paso


def cargar_prueba(seed):
    _, _, Xte, yte = worker.cargar(CFG, seed)
    return Xte, yte


def cargar_entrenamiento(seed):
    Xtr, ytr, _, _ = worker.cargar(CFG, seed)
    return Xtr, ytr


def libre_desde_arranque(X, P, omega, paso):
    th0, to0 = worker.inicio_hardware(X, P)
    return relax(X, P, N_H, K, th0, to0, omega, T, paso)


def evaluar_red(X, y, P, omega, paso):
    """Acc de prueba y convergencia libre (criterio de worker.convergencia: velocidad < 1e-3)."""
    th, to = libre_desde_arranque(X, P, omega, paso)
    acc = (gep.decode(to) == y).astype(float)
    v = velocidad(X, P, N_H, K, th, to, omega, paso)
    return acc, (v < 1e-3).astype(float), v


def cargar_P(seed):
    d = np.load(RES / f"iris_proto60_s{seed}" / "pesos_final.npz")
    return {k: np.array(d[k]) for k in d.files}


def paso_final(seed):
    return json.loads((RES / f"iris_proto60_s{seed}" / "final.json").read_text())["paso_final"]


def validar(seeds):
    filas = []
    for s in seeds:
        P = cargar_P(s)
        Xte, yte = cargar_prueba(s)
        fin = json.loads((RES / f"iris_proto60_s{s}" / "final.json").read_text())
        acc, conv, _ = evaluar_red(Xte, yte, P, np.zeros(N_H + K), paso_final(s))
        filas.append({"seed": s, "acc": float(acc.mean()), "acc_final_json": fin["acc"],
                      "conv_libre": float(conv.mean()),
                      "conv_libre_final_json": fin["convergencia"]["test"]["conv_libre"]})
        print(filas[-1], flush=True)
    return filas


def rango(s):
    a, b = s.split("-")
    return list(range(int(a), int(b) + 1))


def evaluar(seeds, reps, sigmas, out, semilla_omega=12345):
    filas = []
    t0 = time.perf_counter()
    for s in seeds:
        P = cargar_P(s)
        Xte, yte = cargar_prueba(s)
        B = len(yte)
        rng = np.random.default_rng(semilla_omega + s)
        z = rng.normal(size=(reps, N_H + K))           # z ~ N(0,1), una fila por realizacion
        for sg in sigmas:
            omega_r = sg * z                             # (reps, n_libres)
            Xrep = np.repeat(Xte, reps, axis=0)          # (B*reps, 4): muestra-major
            om_rep = np.tile(omega_r, (B, 1))            # misma realizacion para todas las muestras de la prueba
            yrep = np.repeat(yte[None, :], reps, axis=0).T.reshape(-1)
            acc, conv, v = evaluar_red(Xrep, yrep, P, om_rep, paso_final(s))
            acc = acc.reshape(B, reps)
            conv = conv.reshape(B, reps)
            v = v.reshape(B, reps)
            for r in range(reps):
                filas.append({"seed": s, "sigma": sg, "rep": r,
                              "omega": omega_r[r].tolist(),
                              "acc": float(acc[:, r].mean()),
                              "conv_libre": float(conv[:, r].mean()),
                              "vel_max_mediana": float(np.median(v[:, r]))})
        print(f"seed {s} listo ({time.perf_counter() - t0:.1f} s)", flush=True)
    out.write_text(json.dumps({"filas": filas, "segundos": time.perf_counter() - t0,
                               "config": {"reps": reps, "sigmas": sigmas, "seeds": seeds}}, indent=1))
    return filas


def entrenar_una(seed, sigma, z):
    """EP con omega fijo; replica worker.ejecutar (paso adaptativo, arranque hardware, T 60/30)."""
    Xtr, ytr = cargar_entrenamiento(seed)
    Xte, yte = cargar_prueba(seed)
    P, masks, n_h = worker.construir({"K": K, "n_h": N_H, "io": True, "escala_init": 0.7}, seed, N_IN)
    omega = sigma * np.asarray(z)                       # (n_h + K,)
    Y = gep.target_phase(ytr, K)
    Wm = np.ones((len(ytr), K))
    rng_s = lambda ep: np.random.default_rng(1000 * seed + ep)
    t0 = time.perf_counter()
    costos = []
    conv_tr = []
    for ep in range(1, EPOCAS + 1):
        # paso adaptativo como worker.paso_adaptivo (con omega en el estado libre)
        idx = rng_s(ep).choice(len(Xtr), size=min(200, len(Xtr)), replace=False)
        Xs = Xtr[idx]
        th_s, to_s = libre_desde_arranque(Xs, P, omega, PASO_MAX)
        lam = eg.rigidez(Xs, P, N_H, K, estado=(th_s, to_s)) + BETA * float(Wm.max())
        paso = min(PASO_MAX, 2.0 / max(lam, 1e-9))
        th0, to0 = libre_desde_arranque(Xtr, P, omega, paso)
        conv_tr.append(float((evaluar_red_vel(Xtr, P, th0, to0, omega, paso) < 1e-3).mean()))
        thp, top = relax(Xtr, P, N_H, K, th0, to0, omega, T_NUDGE, paso, beta=BETA, Y=Y, Wm=Wm)
        thm, tom = relax(Xtr, P, N_H, K, th0, to0, omega, T_NUDGE, paso, beta=-BETA, Y=Y, Wm=Wm)
        gep.ep_update(Xtr, thp, top, thm, tom, P, ETA, BETA, update_io=True, update_hh=False, update_oo=False, **masks)
        costos.append(float(np.mean(np.sum(1 - np.cos(to0 - Y), axis=1))))
    seg = time.perf_counter() - t0
    acc_te_om, conv_te, _ = evaluar_red(Xte, yte, P, omega, paso)
    acc_te_0, _, _ = evaluar_red(Xte, yte, P, np.zeros(N_H + K), paso)
    acc_tr_om, _, _ = evaluar_red(Xtr, ytr, P, omega, paso)
    return {"seed": seed, "sigma": sigma, "omega": omega.tolist(),
            "acc_test_con_omega": float(acc_te_om.mean()), "acc_test_sin_omega": float(acc_te_0.mean()),
            "acc_train_con_omega": float(acc_tr_om.mean()),
            "conv_libre_test_final": float(conv_te.mean()),
            "conv_libre_train_epocas_media": float(np.mean(conv_tr)),
            "costo_final": costos[-1], "paso_final": paso, "segundos": round(seg, 1)}


def evaluar_red_vel(X, P, th, to, omega, paso):
    return velocidad(X, P, N_H, K, th, to, omega, paso)


def entrenar(seeds, sigmas, out, semilla_omega=777):
    tareas = []
    for sg in sigmas:
        for s in seeds:
            z = np.random.default_rng(semilla_omega + s).normal(size=N_H + K)  # mismo z para todo sigma (pareado)
            tareas.append((s, sg, z))
    from multiprocessing import Pool
    with Pool(min(len(tareas), 20)) as pool:
        filas = pool.starmap(entrenar_una, tareas)
    out.write_text(json.dumps({"filas": filas, "config": {"seeds": seeds, "sigmas": sigmas}}, indent=1))
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["validar", "evaluar", "entrenar"])
    ap.add_argument("--seeds", default="0-19")
    ap.add_argument("--reps", type=int, default=10)
    ap.add_argument("--sigmas", default="0,0.05,0.1,0.2,0.5")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    seeds = rango(a.seeds)
    sigmas = [float(x) for x in a.sigmas.split(",")]
    out = Path(a.out) if a.out else None
    if a.modo == "validar":
        validar(seeds)
    elif a.modo == "evaluar":
        evaluar(seeds, a.reps, sigmas, out)
    else:
        entrenar(seeds, sigmas, out)


if __name__ == "__main__":
    main()
