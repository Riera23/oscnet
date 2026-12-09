"""Control Iris: EP con costo -ln(1+cos d) regularizado, en la configuracion de referencia de Iris.

Configuracion: E03_iris_protocolo_T60 (definiciones.py), semillas 0 a 29 con particion por semilla,
arranque hardware, paso adaptivo. Variantes: coseno (1-cos, verificacion contra la referencia),
log_0.1 y log_0.01 (fuerza de nudging -beta*sin(d)/(1+cos(d)+eps)). NumPy en CPU (la referencia usa
torch float64; las diferencias esperables son de redondeo). No modifica src/ ni benchmarks/.
Uso: python ctrl_iris_costo_log.py [--paralelo 24]
"""
import argparse
import json
import os
import sys
import multiprocessing as mp
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "experimentos"))
import worker as wk  # noqa: E402
import ep_generico as eg  # noqa: E402
from definiciones import EXPERIMENTOS  # noqa: E402
from oscnet.core.integrators import rk4_step  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

SALIDA = RAIZ / "experimentos" / "resultados" / "CTRL_IRIS_COSTO_LOG"
CFG = EXPERIMENTOS["E03_iris_protocolo_T60"][0]
COMP = RAIZ / "experimentos" / "resultados" / "COMP_METODOS" / "final" / "iris"
VARIANTES = {"coseno": None, "log_0.1": 0.1, "log_0.01": 0.01}
SEMILLAS = range(30)


def relax(X, P, n_out, th_h0, th_o0, Y, Wm, beta, T, paso, eps):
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
        g = np.sin(d) if eps is None else np.sin(d) / (1.0 + np.cos(d) + eps)
        dx[:, n_h:] += -beta * Wm * g
        return dx

    x = np.concatenate([th_h0, th_o0], axis=1)
    for _ in range(n):
        x = rk4_step(f, x, h)
    return x[:, :n_h], x[:, n_h:]


def correr(args):
    nombre, seed = args
    eps = VARIANTES[nombre]
    out = SALIDA / f"{nombre}_s{seed}.json"
    if out.exists():
        return json.loads(out.read_text())
    cfg = dict(CFG)
    Xtr, ytr, Xte, yte = wk.cargar(cfg, seed)
    K = int(cfg["K"])
    P, masks, n_h = wk.construir(cfg, seed, Xtr.shape[1])
    eta, beta = float(cfg["eta"]), float(cfg["beta"])
    T, T_n = float(cfg["T"]), float(cfg["T_nudge"])
    W = np.ones((len(ytr), K))
    Y = gep.target_phase(ytr, K)
    inicio = wk.inicio_hardware
    for ep in range(1, int(cfg["epocas"]) + 1):
        idx = np.random.default_rng(1000 * seed + ep).choice(len(Xtr), size=min(200, len(Xtr)), replace=False)
        paso = wk.paso_adaptivo(Xtr[idx], P, n_h, K, inicio, beta, float(W.max()))
        th0, to0 = inicio(Xtr, P)
        z = np.zeros((len(Xtr), K))
        th_l, to_l = relax(Xtr, P, K, th0, to0, z, z, 0.0, T, paso, None)
        thp, top = relax(Xtr, P, K, th_l, to_l, Y, W, beta, T_n, paso, eps)
        thm, tom = relax(Xtr, P, K, th_l, to_l, Y, W, -beta, T_n, paso, eps)
        gep.ep_update(Xtr, thp, top, thm, tom, P, eta, beta, update_io=True, update_hh=False, update_oo=False, **masks)
    th0, to0 = inicio(Xte, P)
    z = np.zeros((len(Xte), K))
    _, to = relax(Xte, P, K, th0, to0, z, z, 0.0, T, paso, None)
    r = {"variante": nombre, "eps": eps, "seed": seed, "acc_prueba": float((gep.decode(to) == yte).mean()), "paso_final": paso}
    out.write_text(json.dumps(r))
    return r


def ic_t(d):
    from scipy import stats
    d = np.asarray(d)
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(len(d))
    t = stats.t.ppf(0.975, len(d) - 1)
    return float(m), [float(m - t * se), float(m + t * se)]


def resumen(res):
    ref = np.array([json.loads((COMP / "ep" / f"s{s}.json").read_text())["acc_prueba"] for s in SEMILLAS])
    mlp = np.array([json.loads((COMP / "mlp_top" / f"s{s}.json").read_text())["acc_prueba"] for s in SEMILLAS])
    filas = {"referencia_media": float(ref.mean()), "mlp_top_media": float(mlp.mean())}
    for nombre, rs in res.items():
        a = np.array([r["acc_prueba"] for r in sorted(rs, key=lambda r: r["seed"])])
        f = {"media": float(a.mean())}
        f["dif_vs_ref"] = dict(zip(("media", "ic95"), ic_t(a - ref)))
        f["a_favor_empate_contra"] = [int((a > ref).sum()), int((a == ref).sum()), int((a < ref).sum())]
        f["brecha_vs_mlp_top"] = dict(zip(("media", "ic95"), ic_t(a - mlp)))
        f["max_abs_dif_vs_ref_por_semilla"] = float(np.abs(a - ref).max())
        f["semillas_identicas_a_ref"] = int((np.abs(a - ref) < 1e-12).sum())
        f["acc_por_semilla"] = a.tolist()
        filas[nombre] = f
        print(nombre, json.dumps({k: v for k, v in f.items() if k != "acc_por_semilla"}))
    (SALIDA / "resumen.json").write_text(json.dumps(filas, indent=2))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--paralelo", type=int, default=24)
    a = p.parse_args()
    SALIDA.mkdir(parents=True, exist_ok=True)
    trabajos = [(n, s) for n in VARIANTES for s in SEMILLAS]
    with mp.get_context("spawn").Pool(a.paralelo) as pool:
        rs = pool.map(correr, trabajos, chunksize=1)
    resumen({n: [r for r in rs if r["variante"] == n] for n in VARIANTES})


if __name__ == "__main__":
    main()
