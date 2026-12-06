"""Controles B4 (acuerdo circuito-modelo a igual horizonte) y B5 (omega_c normalizado por K_tot,min).

No corre ngspice: usa las predicciones de circuito guardadas en
  experimentos/resultados/NGSPICE_{XOR,AND,OR}[_dt1us]/resumen.json  (tstop 3 s)
  experimentos/resultados/E03_iris_protocolo_T60/circuito_comparacion.json (gen_falstad_iris.simulate:
     .tran 5u, tstop por defecto 0,8 s, fase promediada en [0,64; 0,8] s)
Uso: .venv/bin/python experimentos/ctrl_horizonte_y_rigidez.py
Salida: experimentos/resultados/CTRL_HORIZONTE_RIGIDEZ/resumen.json
"""
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "experimentos" / "resultados"
for p in ("experimentos", "benchmarks", "src", "docs/spice"):
    sys.path.insert(0, str(RAIZ / p))

import worker  # noqa: E402
import ep_generico as eg  # noqa: E402
import xor_ep_adapter as xor_ep  # noqa: E402
import gen_falstad_iris as gfi  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402
from oscnet.core.models import KuramotoModel  # noqa: E402

M = KuramotoModel(alpha=0.0)
C0 = 25e-6
CLAVES = ("W_ih", "W_io", "W_ho", "b_h", "b_o")
X4 = np.pi * np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)


def mu(ru):
    return 1.0 / (2 * C0 * ru)


def pesos(path):
    Z = np.load(path)
    return {k: Z[k] for k in CLAVES}


def ktot(P, n_in, n_h, n_out):
    K, lay = gep.build_augmented_K(P, n_in, n_h, n_out)
    g, i0, h0, o0, t0, N = lay
    filas = np.abs(K).sum(axis=1)
    return filas[h0:h0 + n_h].tolist(), filas[o0:o0 + n_out].tolist()


def modelo_bool(P, T, omega=0.0, x0=None):
    """Igual que ngspice_redes.modelo_fase (arranque 'software', n_steps = T*7,5)."""
    h0 = np.full((4, 1), 0.1 if x0 is None else x0[0])
    o0 = np.full((4, 1), -0.1 if x0 is None else x0[1])
    om = None if omega == 0 else np.array([omega])
    _, o = gep.relax(X4, P, 1, 1, t_span=(0, T), n_steps=max(1, int(T * 7.5)), theta_h0=h0, theta_o0=o0,
                     model=M, omega_h=om, omega_o=om)
    return gep.decode(o)


def b4_bool():
    out = {}
    casos = {"XOR": ("NGSPICE_XOR/xor_ref_s3", "0110"), "AND": ("NGSPICE_BOOL/bool_0001_ref_s26", "0001"),
             "OR": ("NGSPICE_BOOL/bool_0111_ref_s26", "0111")}
    for nom, (car, tabla) in casos.items():
        P = pesos(RES / car / "pesos_final.npz")
        y = np.array([int(c) for c in tabla])
        r = json.load(open(RES / f"NGSPICE_{nom}" / "resumen.json"))
        ru = r["R_U_ohm"]
        Teq = 3.0 * mu(ru)
        d = {"R_U_ohm": ru, "mu_s-1": mu(ru), "T_equivalente_3s": Teq}
        for T in (12.0, Teq, 60.0):
            pm = modelo_bool(P, T)
            fila = {"pred_modelo": pm.tolist(), "exactitud_modelo": float((pm == y).mean())}
            for suf in ("", "_dt1us"):
                rc = json.load(open(RES / f"NGSPICE_{nom}{suf}" / "resumen.json"))
                pc = np.array([m["decodificacion_circuito"] for m in rc["muestras"]])
                fila[f"acuerdo_circuito{suf or '_dt5us'}"] = int((pc == pm).sum())
            d[f"T={T:.2f}"] = fila
        out[nom] = d
    return out


def b4_iris():
    cc = json.load(open(RES / "E03_iris_protocolo_T60" / "circuito_comparacion.json"))["resumen"]
    m_iris = mu(gfi.RU_IRIS)
    T08, T3 = 0.8 * m_iris, 3.0 * m_iris
    res = {"R_U_ohm": gfi.RU_IRIS, "mu_s-1": m_iris, "tstop_circuito_s": 0.8,
           "T_equivalente_0p8s": T08, "T_equivalente_3s": T3, "por_T": {}}
    for T in (60.0, T08, T3):
        acc, acu_hw, acu_rep, acc_chk = [], [], [], []
        for s in range(30):
            carpeta = RES / "E03_iris_protocolo_T60" / f"iris_proto60_s{s}"
            P = pesos(carpeta / "pesos_final.npz")
            fin = json.loads((carpeta / "final.json").read_text())
            _, _, Xte, yte = worker.cargar_iris(38 / 150, seed=s)
            eg.PASO = fin["paso_final"]
            h0, o0 = worker.inicio_hardware(Xte, P)
            z = np.zeros((len(Xte), 3))
            _, to = eg.relax_nudge(Xte, P, 3, h0, o0, z, z, 0.0, T)
            pm = gep.decode(to)
            r = cc[str(s)]
            ch, cr = np.array(r["pred_circuito_hardware"]), np.array(r["pred_circuito_reposo"])
            acc.append((pm == yte).mean())
            acu_hw.append((ch == pm).mean())
            acu_rep.append((cr == pm).mean())
            if T == 60.0:
                acc_chk.append(abs((pm == yte).mean() - fin["acc"]) < 1e-12)
        d = {"exactitud_modelo_media": float(np.mean(acc)), "exactitud_modelo_min": float(np.min(acc)),
             "acuerdo_hw_media": float(np.mean(acu_hw)), "acuerdo_reposo_media": float(np.mean(acu_rep)),
             "exactitud_por_semilla": [float(a) for a in acc]}
        if acc_chk:
            d["reproduce_final_json"] = bool(all(acc_chk))
        res["por_T"][f"T={T:.2f}"] = d
    return res


def lock_limit(P, T, x0, coarse=0.1, tol=1e-3, h=None):
    y = np.array([0, 1, 1, 0])
    ok = lambda w: bool((modelo_bool_h(P, T, w, x0, h) == y).all())
    good, w = 0.0, coarse
    while ok(w):
        good, w = w, w + coarse
        if w > 20:
            return float("nan")
    bad = w
    while bad - good > tol:
        mid = 0.5 * (good + bad)
        good, bad = (mid, bad) if ok(mid) else (good, mid)
    return good


def modelo_bool_h(P, T, omega, x0, h):
    h0 = np.full((4, 1), x0[0]); o0 = np.full((4, 1), x0[1])
    n = max(1, int(round(T / h))) if h else max(1, int(T * 7.5))
    om = np.array([omega])
    _, o = gep.relax(X4, P, 1, 1, t_span=(0, T), n_steps=n, theta_h0=h0, theta_o0=o0, model=M,
                     omega_h=om, omega_o=om)
    return gep.decode(o)


def b5():
    Pexp = xor_ep._K_to_P(xor_ep.constructive_K(1.0))
    Pxor = pesos(RES / "NGSPICE_XOR/xor_ref_s3/pesos_final.npz")
    Pand = pesos(RES / "NGSPICE_BOOL/bool_0001_ref_s26/pesos_final.npz")
    Por = pesos(RES / "NGSPICE_BOOL/bool_0111_ref_s26/pesos_final.npz")
    out = {}
    for nom, P in (("explicita_kappa1", Pexp), ("XOR_s3", Pxor), ("AND_s26", Pand), ("OR_s26", Por)):
        kh, ko = ktot(P, 2, 1, 1)
        out[nom] = {"K_tot_oculta": kh, "K_tot_salida": ko, "K_tot_min": float(min(kh + ko)),
                    "max_abs_K": float(max(np.abs(P[k]).max() for k in CLAVES))}
    # verificacion: el metodo reproduce 0,2715 en la explicita
    out["explicita_kappa1"]["omega_c_max_mismo_metodo"] = lock_limit(Pexp, 60.0, (0.05, -0.05), h=0.02)
    out["XOR_s3"]["omega_c_max_metodo_explicita_T60_x0_0p05"] = lock_limit(Pxor, 60.0, (0.05, -0.05), h=0.02)
    out["XOR_s3"]["omega_c_max_T12_arranque_0p1"] = lock_limit(Pxor, 12.0, (0.1, -0.1))
    iris = []
    for s in range(30):
        P = pesos(RES / "E03_iris_protocolo_T60" / f"iris_proto60_s{s}" / "pesos_final.npz")
        kh, ko = ktot(P, 4, 1, 3)
        iris.append(min(kh + ko))
    out["Iris_30"] = {"K_tot_min_por_semilla": [float(v) for v in iris], "media": float(np.mean(iris)),
                      "mediana": float(np.median(iris)), "min": float(np.min(iris)), "max": float(np.max(iris))}
    return out


if __name__ == "__main__":
    r = {"B4_booleanas": b4_bool(), "B4_iris": b4_iris(), "B5": b5()}
    d = RES / "CTRL_HORIZONTE_RIGIDEZ"
    d.mkdir(parents=True, exist_ok=True)
    (d / "resumen.json").write_text(json.dumps(r, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in r.items()}, indent=1)[:6000])
