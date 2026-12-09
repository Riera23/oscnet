"""Control XOR: inicializacion aleatoria de fases y costo -ln(1+cos) (variantes tipo Wang et al. 2024).

Misma configuracion que E01_xor (definiciones.py), semillas 0 a 19, EP simetrico, NumPy en CPU.
Variantes: V0 referencia; V1a/V1b inicio aleatorio (por epoca / una vez por muestra); V2 costo -ln(1+cos);
V3a/V3b ambos. No modifica src/ ni benchmarks/: relajacion propia copiada de ep_generico.relax_nudge.
Uso: python ctrl_xor_init_costo.py [--paralelo 24]
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "experimentos"))
import worker as wk  # noqa: E402
from definiciones import EXPERIMENTOS  # noqa: E402
from oscnet.core.integrators import rk4_step  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

SALIDA = RAIZ / "experimentos" / "resultados" / ("CTRL_XOR_INIT_COSTO" + os.environ.get("SUFIJO", ""))
CFG = EXPERIMENTOS["E01_xor"][0]
EPS_LOG = float(os.environ.get("EPS_LOG", 0.1))  # regularizacion de 1+cos en la fuerza del costo logaritmico (la fuerza diverge en dif = pi)
N_DRAWS_EVAL = 20
VARIANTES = {
    "V0": dict(init="det", costo="coseno"),
    "V1a": dict(init="epoca", costo="coseno"),
    "V1b": dict(init="una_vez", costo="coseno"),
    "V2": dict(init="det", costo="log"),
    "V3a": dict(init="epoca", costo="log"),
    "V3b": dict(init="una_vez", costo="log"),
}


def relax(X, P, n_out, th_h0, th_o0, Y, Wm, beta, T, paso, costo):
    n_h = th_h0.shape[1]
    B = X.shape[0]
    K, layout = gep.build_augmented_K(P, X.shape[1], n_h, n_out, beta=0.0)
    h0 = layout[2]
    n = int(round(T / paso))
    h = T / n

    def f(x):
        th_all = np.concatenate([np.zeros((B, 1)), X, x], axis=1)
        s, c = np.sin(th_all), np.cos(th_all)
        A = s @ K.T
        Bc = c @ K.T
        dx = c[:, h0:] * A[:, h0:] - s[:, h0:] * Bc[:, h0:]
        d = x[:, n_h:] - Y
        if costo == "coseno":      # -d/dtheta (1-cos d) = -sin d
            g = np.sin(d)
        else:                      # -d/dtheta [-ln(1+cos d)] = -sin d/(1+cos d)
            g = np.sin(d) / (1.0 + np.cos(d) + EPS_LOG)
        dx[:, n_h:] += -beta * Wm * g
        return dx

    x = np.concatenate([th_h0, th_o0], axis=1)
    for _ in range(n):
        x = rk4_step(f, x, h)
    return x[:, :n_h], x[:, n_h:]


def libre(X, P, n_h, K, T, paso, th0, to0):
    z = np.zeros((len(X), K))
    return relax(X, P, K, th0, to0, z, z, 0.0, T, paso, "coseno")


def inicio(modo, n, n_h, K, rng):
    if modo == "det":
        return np.full((n, n_h), 0.1), np.full((n, K), -0.1)
    a = rng.uniform(-np.pi, np.pi, size=(n, n_h + K))
    return a[:, :n_h], a[:, n_h:]


def eval_acc(X, y, P, n_h, K, T, paso, modo, rng):
    th0, to0 = inicio(modo, len(X), n_h, K, rng)
    _, to = libre(X, P, n_h, K, T, paso, th0, to0)
    return float((gep.decode(to) == y).mean())


def correr(args):
    nombre, seed = args
    v = VARIANTES[nombre]
    cfg = dict(CFG)
    out = SALIDA / f"{nombre}_s{seed}.json"
    if out.exists():
        return json.loads(out.read_text())
    Xtr, ytr, Xte, yte = wk.cargar(cfg, seed)
    Xex, yex = wk.patrones_booleanos(cfg["tabla"], n_por_patron=1, ruido=0.0)
    n_h, K = int(cfg["n_h"]), int(cfg["K"])
    P, masks, n_h = wk.construir(cfg, seed, Xtr.shape[1])
    eta, beta = float(cfg["eta"]), float(cfg["beta"])
    T, T_n, paso = float(cfg["T"]), float(cfg["T_nudge"]), float(cfg["paso"])
    W = np.ones((len(ytr), K))
    Y = gep.target_phase(ytr, K)
    fijo = inicio("aleatorio", len(Xtr), n_h, K, np.random.default_rng(10**6 * seed + 7)) if v["init"] == "una_vez" else None
    for ep in range(1, int(cfg["epocas"]) + 1):
        if v["init"] == "det":
            th0, to0 = inicio("det", len(Xtr), n_h, K, None)
        elif v["init"] == "una_vez":
            th0, to0 = fijo
        else:
            th0, to0 = inicio("aleatorio", len(Xtr), n_h, K, np.random.default_rng(10**6 * seed + ep))
        th_l, to_l = libre(Xtr, P, n_h, K, T, paso, th0, to0)
        thp, top = relax(Xtr, P, K, th_l, to_l, Y, W, beta, T_n, paso, v["costo"])
        thm, tom = relax(Xtr, P, K, th_l, to_l, Y, W, -beta, T_n, paso, v["costo"])
        gep.ep_update(Xtr, thp, top, thm, tom, P, eta, beta, update_io=True, update_hh=False, update_oo=False, **masks)
    r = {"variante": nombre, "seed": seed, **v}
    rd = np.random.default_rng(555 + seed)
    for etiqueta, X, y in (("test", Xte, yte), ("train", Xtr, ytr), ("cuatro", Xex, yex)):
        r[f"acc_{etiqueta}_det"] = eval_acc(X, y, P, n_h, K, T, paso, "det", rd)
        r[f"acc_{etiqueta}_alea"] = float(np.mean([eval_acc(X, y, P, n_h, K, T, paso, "aleatorio", rd) for _ in range(N_DRAWS_EVAL)]))
    r["pesos"] = {k: np.asarray(P[k]).tolist() for k in P}
    out.write_text(json.dumps(r))
    return r


def wilson(k, n, z=1.959964):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def resumen(res):
    from scipy.stats import fisher_exact
    ref = res["V0"]
    k0 = sum(r["acc_test_det"] == 1.0 for r in ref)
    filas = {}
    for nombre, rs in res.items():
        k = sum(r["acc_test_det"] == 1.0 for r in rs)
        lo, hi = wilson(k, len(rs))
        kc = sum(r["acc_cuatro_det"] == 1.0 for r in rs)
        ka = sum(r["acc_cuatro_alea"] == 1.0 for r in rs)
        filas[nombre] = {
            **VARIANTES[nombre], "n": len(rs),
            "acc_test_media": float(np.mean([r["acc_test_det"] for r in rs])),
            "perfectas_test": k, "wilson95": [lo, hi],
            "fisher_p_vs_V0": float(fisher_exact([[k, len(rs) - k], [k0, len(ref) - k0]])[1]),
            "acc_cuatro_media": float(np.mean([r["acc_cuatro_det"] for r in rs])), "perfectas_cuatro": kc,
            "acc_train_media": float(np.mean([r["acc_train_det"] for r in rs])),
            "acc_test_media_inicio_aleatorio_eval": float(np.mean([r["acc_test_alea"] for r in rs])),
            "perfectas_cuatro_inicio_aleatorio_eval": ka,
            "acc_cuatro_media_inicio_aleatorio_eval": float(np.mean([r["acc_cuatro_alea"] for r in rs])),
        }
    (SALIDA / "resumen.json").write_text(json.dumps(filas, indent=2))
    for n, f in filas.items():
        print(n, f"test={f['acc_test_media']:.3f} perf={f['perfectas_test']}/20 W=[{f['wilson95'][0]:.2f},{f['wilson95'][1]:.2f}] "
              f"p={f['fisher_p_vs_V0']:.3f} | cuatro={f['acc_cuatro_media']:.3f} perf4={f['perfectas_cuatro']} | "
              f"eval-alea test={f['acc_test_media_inicio_aleatorio_eval']:.3f} perf4alea={f['perfectas_cuatro_inicio_aleatorio_eval']}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--paralelo", type=int, default=24)
    a = p.parse_args()
    SALIDA.mkdir(parents=True, exist_ok=True)
    trabajos = [(n, s) for n in VARIANTES for s in range(20)]
    with Pool(a.paralelo) as pool:
        rs = pool.map(correr, trabajos, chunksize=1)
    res = {n: [r for r in rs if r["variante"] == n] for n in VARIANTES}
    resumen(res)


if __name__ == "__main__":
    main()
