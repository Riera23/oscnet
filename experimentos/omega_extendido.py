"""Experimentos extendidos de sensibilidad de EP a frecuencias naturales omega != 0.

Complementa experimentos/omega_iris.py (no modificado). Reutiliza de alli la integracion con omega
(relax, velocidad), el entrenamiento con omega fijo en Iris (entrenar_una) y la carga de datos.

Modos (desde experimentos/, con el python del venv ds):
  A       : desplazamiento comun omega_ref (+ dispersion sigma_d) en Iris, red 4-1-3 (T 60/30).
            Evalua la red entrenada con omega = 0 y reentrena con omega fija (4 condiciones + control).
  B       : redes del frente MOEA/D 3x3 (arq09, 14 aristas, REEVAL_3x3) y red completa de Iris
            (19 aristas, E03_iris_protocolo_T60). Evaluacion con desajuste sigma in {0, 0,05, 0,2, 0,5}.
  C       : XOR con patrones exactos (config de E01 con ruido 0 y n_por_patron 1), red 2-1-1.
            Entrena con omega = 0 (20 semillas), evalua con sigma in {0, 0,1, 0,3, 0,5} y reentrena con
            omega fija.
  D       : MNIST-5, red final 30/20/5 (E04_mnist5_protocolo), solo evaluacion, sigma in {0, 0,2, 0,5},
            semillas 0 a 4.

Uso:
  ~/venvs/ds/bin/python -I omega_extendido.py A --procesos 4
  ~/venvs/ds/bin/python -I omega_extendido.py B
  ~/venvs/ds/bin/python -I omega_extendido.py C
  ~/venvs/ds/bin/python -I omega_extendido.py D

Salida: experimentos/resultados/OMEGA_<letra>_*/resumen.json
"""
import argparse
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "src"))

import worker  # noqa: E402
import omega_iris as oi  # noqa: E402
import definiciones as d  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

try:
    from scipy import stats as _st
    def t975(gl):
        return float(_st.t.ppf(0.975, gl))
except ImportError:  # pragma: no cover
    _T = {4: 2.776, 19: 2.093}
    def t975(gl):
        return _T[gl]

RES = RAIZ / "experimentos" / "resultados"
IRIS_DIR = RES / "E03_iris_protocolo_T60"
REEVAL_DIR = RES / "REEVAL_3x3" / "arq09" / "arq09"
MNIST_DIR = RES / "E04_mnist5_protocolo"
XOR_DIR = RES / "OMEGA_C_xor"

REPS = 10


def leer_final(carpeta):
    return json.loads((carpeta / "final.json").read_text())


def cargar_P(carpeta):
    z = np.load(carpeta / "pesos_final.npz")
    return {k: np.array(z[k]) for k in z.files}


def inicio(X, P, n_h, K, init):
    if init == "hardware":
        return worker.inicio_hardware(X, P)
    return np.full((len(X), n_h), 0.1), np.full((len(X), K), -0.1)


def acc_conv(X, y, P, n_h, K, omega, T, paso, init):
    th0, to0 = inicio(X, P, n_h, K, init)
    th, to = oi.relax(X, P, n_h, K, th0, to0, omega, T, paso)
    acc = (gep.decode(to) == y).astype(float)
    v = oi.velocidad(X, P, n_h, K, th, to, omega, paso)
    return acc, (v < 1e-3).astype(float)


def evaluar_realizaciones(X, y, P, n_h, K, omegas, T, paso, init):
    """omegas: (R, n_h+K), una realizacion por fila. Devuelve acc y convergencia por realizacion
    (medias sobre muestras). Misma realizacion para todas las muestras (como omega_iris.evaluar)."""
    R, B = len(omegas), len(y)
    Xr = np.repeat(X, R, axis=0)          # fila b*R + r -> muestra b
    yr = np.repeat(y, R)
    om = np.tile(omegas, (B, 1))          # fila b*R + r -> realizacion r
    acc, conv = acc_conv(Xr, yr, P, n_h, K, om, T, paso, init)
    return acc.reshape(B, R).mean(axis=0), conv.reshape(B, R).mean(axis=0)


def resumir(filas, base, campo_valor, campo_conv="conv"):
    """filas: lista de dicts con seed, cond, valor. Estadisticas por condicion; Delta pareado vs base."""
    por = {}
    for f in filas:
        por.setdefault(f["cond"], {})[f["seed"]] = (f[campo_valor], f[campo_conv])
    seeds = sorted(por[base])
    b = np.array([por[base][s][0] for s in seeds])
    salida = {}
    for c, dic in por.items():
        v = np.array([dic[s][0] for s in seeds])
        cv = np.array([dic[s][1] for s in seeds])
        dd = v - b
        n = len(v)
        ic = t975(n - 1) * dd.std(ddof=1) / np.sqrt(n) if n > 1 else 0.0
        salida[c] = {"n_semillas": n, "media": float(v.mean()), "mediana": float(np.median(v)),
                     "sd_entre_semillas": float(v.std(ddof=1)) if n > 1 else 0.0,
                     "conv_libre_media": float(cv.mean()),
                     "delta_media_vs_base": float(dd.mean()), "delta_ic95": float(ic)}
    return salida


def guardar(carpeta, datos):
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "resumen.json").write_text(json.dumps(datos, indent=1))


# ---------------------------------------------------------------- A: desplazamiento comun
CONDS_A_EVAL = [("ref0", 0.0, 0.0), ("ref0.2", 0.2, 0.0), ("ref0.5", 0.5, 0.0), ("ref1.0", 1.0, 0.0),
                ("disp0.2", 0.0, 0.2), ("ref0.5_disp0.2", 0.5, 0.2)]
CONDS_A_TRAIN = [("ref0", 0.0, 0.0), ("ref0.2", 0.2, 0.0), ("ref0.5", 0.5, 0.0), ("ref1.0", 1.0, 0.0),
                 ("ref0.5_disp0.2", 0.5, 0.2)]


def eval_A(seeds):
    filas = []
    for s in seeds:
        P = cargar_P(IRIS_DIR / f"iris_proto60_s{s}")
        fin = leer_final(IRIS_DIR / f"iris_proto60_s{s}")
        X, y = oi.cargar_prueba(s)
        z = np.random.default_rng(12345 + s).normal(size=(REPS, oi.N_H + oi.K))
        for nombre, ref, disp in CONDS_A_EVAL:
            if disp == 0.0:
                om = np.full((1, oi.N_H + oi.K), ref)
            else:
                om = ref + disp * z
            acc, conv = evaluar_realizaciones(X, y, P, oi.N_H, oi.K, om, oi.T, fin["paso_final"], "hardware")
            filas.append({"seed": s, "cond": nombre, "ref": ref, "disp": disp, "valor": float(acc.mean()),
                          "conv": float(conv.mean()), "acc_min_realiz": float(acc.min()),
                          "acc_max_realiz": float(acc.max())})
            if nombre == "ref0":
                filas[-1]["control_vs_final_json"] = float(acc.mean() - fin["acc"])
    return filas


def tarea_A(args):
    seed, nombre, ref, disp = args
    z = np.random.default_rng(777 + seed).normal(size=oi.N_H + oi.K)
    omega = ref * np.ones(oi.N_H + oi.K) + disp * z
    r = oi.entrenar_una(seed, 1.0, omega)     # omega_fija = 1.0 * omega
    r.update(cond=nombre, ref=ref, disp=disp)
    return r


def modo_A(procesos, out):
    t0 = time.perf_counter()
    filas_eval = eval_A(list(range(NS_A)))
    print("eval A lista", round(time.perf_counter() - t0, 1), flush=True)
    tareas = [(s, n, r, dp) for (n, r, dp) in CONDS_A_TRAIN for s in range(NS_A)]
    tareas += [(s, "ref0", 0.0, 0.0) for s in range(NS_A)]  # control sigma = 0 en el mismo codigo
    tareas = list(dict.fromkeys(tareas))
    with Pool(procesos) as pool:
        entr = list(pool.imap_unordered(tarea_A, tareas))
    seg = time.perf_counter() - t0
    filas_tr = [{"seed": r["seed"], "cond": r["cond"], "valor": r["acc_test_con_omega"],
                 "conv": r["conv_libre_test_final"], "acc_train": r["acc_train_con_omega"],
                 "acc_test_sin_omega": r["acc_test_sin_omega"]} for r in entr]
    # por condicion, estadisticas de test con omega (desplegada) y de test sin omega (evaluada con 0)
    st_tr = resumir(filas_tr, "ref0", "valor")
    tr_sin = [dict(f, valor=f["acc_test_sin_omega"]) for f in filas_tr]
    st_tr_sin = resumir(tr_sin, "ref0", "valor")
    st_ev = resumir(filas_eval, "ref0", "valor")
    datos = {"experimento": "A: desplazamiento comun omega_ref + dispersion sigma_d (Iris 4-1-3, T 60/30)",
             "config": {"semillas": NS_A, "reps_dispersion": REPS, "z_eval": "rng(12345+s)",
                        "z_entrenamiento": "rng(777+s)", "unidades": "pesos y tiempo del modelo",
                        "nota": "omega_i = omega_ref + sigma_d*z_i para los nodos libres (ocultas y salidas); "
                                "la entrada esta fijada y no recibe omega"},
             "evaluacion_red_entrenada_con_omega_0": {"estadisticas": st_ev, "filas": filas_eval},
             "entrenamiento_con_omega_fija": {"estadisticas_test_con_omega": st_tr,
                                              "estadisticas_test_sin_omega": st_tr_sin,
                                              "filas": filas_tr,
                                              "acc_train_media": {c: float(np.mean([f["acc_train"] for f in filas_tr if f["cond"] == c])) for c in {f["cond"] for f in filas_tr}}},
             "segundos": round(seg, 1)}
    guardar(out, datos)
    print("A listo", round(seg, 1), "s", flush=True)


# ---------------------------------------------------------------- B: arquitecturas del frente y Iris completo
NS_A = 30  # semillas del modo A (Iris, protocolo de referencia con 30 semillas)
SIGMAS_B = [0.0, 0.05, 0.2, 0.5]


def eval_red_iris(carpeta_fn, seeds, sigmas):
    filas, control = [], []
    for s in seeds:
        carp = carpeta_fn(s)
        P = cargar_P(carp)
        fin = leer_final(carp)
        n_h = int(fin["n_h"])
        X, y = oi.cargar_prueba(s)
        z = np.random.default_rng(12345 + s).normal(size=(REPS, n_h + oi.K))
        for sg in sigmas:
            om = np.zeros((1, n_h + oi.K)) if sg == 0 else sg * z
            acc, conv = evaluar_realizaciones(X, y, P, n_h, oi.K, om, oi.T, fin["paso_final"], "hardware")
            filas.append({"seed": s, "cond": f"sigma{sg}", "sigma": sg, "valor": float(acc.mean()),
                          "conv": float(conv.mean()), "acc_min_realiz": float(acc.min())})
            if sg == 0:
                control.append(abs(float(acc.mean()) - fin["acc"]))
    return filas, max(control)


def modo_B(out_base):
    t0 = time.perf_counter()
    seeds = list(range(20))
    res = {}
    for nombre, fn in [("arq09_3x3_14aristas", lambda s: REEVAL_DIR / f"s{s:02d}"),
                       ("iris_completa_19aristas", lambda s: IRIS_DIR / f"iris_proto60_s{s}")]:
        filas, dif = eval_red_iris(fn, seeds, SIGMAS_B)
        res[nombre] = {"max_dif_sigma0_vs_final_json": dif,
                       "estadisticas": resumir(filas, "sigma0.0", "valor"), "filas": filas}
        print(nombre, "control max dif", dif, flush=True)
    seg = time.perf_counter() - t0
    guardar(out_base, {"experimento": "B: arquitecturas del frente 3x3 (arq09) e Iris completa, evaluacion con desajuste",
                       "config": {"semillas": 20, "sigmas": SIGMAS_B, "reps": REPS,
                                  "red_entrenada_con": "omega = 0 (protocolo final, sin reentrenar)",
                                  "fuentes": {"arq09": "resultados/REEVAL_3x3/arq09/arq09/s<seed>",
                                              "iris": "resultados/E03_iris_protocolo_T60/iris_proto60_s<seed>"}},
                       "resultados": res, "segundos": round(seg, 1)})
    print("B listo", round(seg, 1), "s", flush=True)


# ---------------------------------------------------------------- C: XOR exacto 2-1-1
EXACTOS = dict(d.EXPERIMENTOS["E01_xor"][0], ruido=0.0, n_por_patron=1, exactos=True, nombre="exactos")
SIGMAS_C = [0.0, 0.1, 0.3, 0.5]
EP_XOR = int(EXACTOS["epocas"])
T_XOR, TN_XOR, PASO_XOR = float(EXACTOS["T"]), float(EXACTOS["T_nudge"]), float(EXACTOS["paso"])
ETA_XOR, BETA_XOR = float(EXACTOS["eta"]), float(EXACTOS["beta"])


def entrenar_xor(seed, sigma, z):
    """Replica worker.ejecutar para XOR (paso fijo, arranque por software) con omega = sigma*z fija."""
    X, y, _, _ = worker.cargar(EXACTOS, seed)
    P, masks, n_h = worker.construir(EXACTOS, seed, X.shape[1])
    K = 1
    om = sigma * np.asarray(z, dtype=float)
    Y = gep.target_phase(y, K)
    Wm = np.ones((len(y), K))
    for _ in range(EP_XOR):
        th0, to0 = inicio(X, P, n_h, K, "software")
        th0, to0 = oi.relax(X, P, n_h, K, th0, to0, om, T_XOR, PASO_XOR)
        thp, top = oi.relax(X, P, n_h, K, th0, to0, om, TN_XOR, PASO_XOR, beta=BETA_XOR, Y=Y, Wm=Wm)
        thm, tom = oi.relax(X, P, n_h, K, th0, to0, om, TN_XOR, PASO_XOR, beta=-BETA_XOR, Y=Y, Wm=Wm)
        gep.ep_update(X, thp, top, thm, tom, P, ETA_XOR, BETA_XOR, update_io=True, update_hh=False,
                      update_oo=False, **masks)
    acc_te, conv_te = acc_conv(X, y, P, n_h, K, om.reshape(1, -1).repeat(len(y), 0), T_XOR, PASO_XOR, "software")
    return P, float(acc_te.mean()), float(conv_te.mean())


def modo_C(out):
    t0 = time.perf_counter()
    XOR_DIR.mkdir(parents=True, exist_ok=True)
    # 1) Red entrenada con omega = 0 (20 semillas) con el codigo del worker
    filas_eval, control = [], []
    for s in range(20):
        carp = XOR_DIR / "redes_omega0" / f"xor_s{s}"
        carp.mkdir(parents=True, exist_ok=True)
        if not (carp / "final.json").exists():
            worker.ejecutar(EXACTOS, s, carp)
        fin = leer_final(carp)
        P = cargar_P(carp)
        X, y, _, _ = worker.cargar(EXACTOS, s)
        if s < 7:  # comparacion con los archivos existentes de XOR_exactos
            ref = leer_final(RES / "XOR_exactos" / f"exactos_s{s}")
            control.append({"seed": s, "acc_worker_ref": ref["acc"], "acc_nueva": fin["acc"]})
        z = np.random.default_rng(12345 + s).normal(size=(REPS, 2))
        for sg in SIGMAS_C:
            om = np.zeros((1, 2)) if sg == 0 else sg * z
            acc, conv = evaluar_realizaciones(X, y, P, 1, 1, om, T_XOR, fin["paso_final"], "software")
            filas_eval.append({"seed": s, "cond": f"sigma{sg}", "sigma": sg, "valor": float(acc.mean()),
                               "conv": float(conv.mean()), "acc_min_realiz": float(acc.min())})
    print("C eval lista", round(time.perf_counter() - t0, 1), flush=True)
    # 2) Reentrenamiento con omega fija
    filas_tr = []
    for s in range(20):
        z = np.random.default_rng(777 + s).normal(size=2)
        for sg in SIGMAS_C:
            _, acc_te, conv_te = entrenar_xor(s, sg, z)
            filas_tr.append({"seed": s, "cond": f"sigma{sg}", "sigma": sg, "valor": acc_te, "conv": conv_te})
    seg = time.perf_counter() - t0
    guardar(out, {"experimento": "C: XOR exacto 2-1-1 (E01 con ruido 0, n_por_patron 1)",
                  "config": {"semillas": 20, "sigmas": SIGMAS_C, "reps": REPS, "T": T_XOR, "T_nudge": TN_XOR,
                             "paso": PASO_XOR, "eta": ETA_XOR, "beta": BETA_XOR, "epocas": EP_XOR,
                             "evaluacion_con_omega_0": "resultados/OMEGA_C_xor/redes_omega0",
                             "nota": "la prueba son los mismos 4 patrones; acc en pasos de 0,25 por patron"},
                  "control_vs_XOR_exactos": control,
                  "evaluacion_red_entrenada_con_omega_0": {"estadisticas": resumir(filas_eval, "sigma0.0", "valor"),
                                                           "filas": filas_eval},
                  "entrenamiento_con_omega_fija": {"estadisticas": resumir(filas_tr, "sigma0.0", "valor"),
                                                   "filas": filas_tr},
                  "segundos": round(seg, 1)})
    print("C listo", round(seg, 1), "s", flush=True)


# ---------------------------------------------------------------- D: MNIST-5 30/20/5, solo evaluacion
SIGMAS_D = [0.0, 0.2, 0.5]
SEMILLAS_D = list(range(5))
CFG_MNIST = {"dataset": "mnist", "K": 5, "n_clase": 300, "n_in": 30, "test": 0.2, "particion": "semilla"}


def modo_D(out):
    t0 = time.perf_counter()
    filas, control = [], []
    for s in SEMILLAS_D:
        carp = MNIST_DIR / f"mnist5_proto_s{s}"
        P = cargar_P(carp)
        fin = leer_final(carp)
        _, _, X, y = worker.cargar(CFG_MNIST, s)
        n_h, K = int(fin["n_h"]), int(fin["K"])
        z = np.random.default_rng(12345 + s).normal(size=(REPS, n_h + K))
        for sg in SIGMAS_D:
            om = np.zeros((1, n_h + K)) if sg == 0 else sg * z
            acc, conv = evaluar_realizaciones(X, y, P, n_h, K, om, oi.T, fin["paso_final"], "hardware")
            filas.append({"seed": s, "cond": f"sigma{sg}", "sigma": sg, "valor": float(acc.mean()),
                          "conv": float(conv.mean()), "acc_min_realiz": float(acc.min())})
            if sg == 0:
                control.append(abs(float(acc.mean()) - fin["acc"]))
        print("D semilla", s, round(time.perf_counter() - t0, 1), "s", flush=True)
    seg = time.perf_counter() - t0
    guardar(out, {"experimento": "D: MNIST-5 red final 30/20/5, evaluacion con desajuste (sin reentrenar)",
                  "config": {"semillas": SEMILLAS_D, "sigmas": SIGMAS_D, "reps": REPS,
                             "fuente": "resultados/E04_mnist5_protocolo/mnist5_proto_s<seed>"},
                  "max_dif_sigma0_vs_final_json": max(control),
                  "estadisticas": resumir(filas, "sigma0.0", "valor"), "filas": filas,
                  "segundos": round(seg, 1)})
    print("D listo", round(seg, 1), "s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["A", "B", "C", "D"])
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args()
    if a.modo == "A":
        modo_A(a.procesos, RES / "OMEGA_A_desplazamiento")
    elif a.modo == "B":
        modo_B(RES / "OMEGA_B_arquitecturas")
    elif a.modo == "C":
        modo_C(RES / "OMEGA_C_xor")
    else:
        modo_D(RES / "OMEGA_D_mnist5")


if __name__ == "__main__":
    main()
