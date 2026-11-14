"""Simulacion en ngspice de las redes de referencia (XOR, AND, OR, Iris, MNIST-5) con los pesos
de la configuracion de referencia, y medicion de: frecuencia libre, umbral de sincronizacion del par
(Kc = |dw|/2), fase final y decodificacion por muestra, tiempo de asentamiento, componentes e impedancia
de fuente, y comparacion con el modelo de fase (gep.relax, KuramotoModel alpha=0).

No modifica ningun archivo existente de docs/spice/: solo importa de ellos y escribe en
docs/spice/ngspice/ (netlists) y experimentos/resultados/NGSPICE_<NOMBRE>/ (resultados).

Uso (desde docs/spice/ngspice): python3 ngspice_redes.py <xor|and|or|iris|mnist5|base>
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SPICE = HERE.parent
RAIZ = SPICE.parents[1]
RES = RAIZ / "experimentos" / "resultados"
sys.path.insert(0, str(SPICE))
sys.path.insert(0, str(RAIZ / "experimentos"))
sys.path.insert(0, str(RAIZ / "benchmarks"))
sys.path.insert(0, str(RAIZ / "src"))

import gen_falstad as g  # noqa: E402
import gen_falstad_mnist as gm  # noqa: E402
import gen_falstad_iris as gfi  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402
from oscnet.core.models import KuramotoModel  # noqa: E402

M = KuramotoModel(alpha=0.0)
DT = 1e-5          # rejilla uniforme para la demodulacion
STEP = os.environ.get("NG_STEP", "5u")               # paso maximo de .tran (5u o 1u)
SUF = "" if STEP == "5u" else "_dt" + STEP[:-1] + "us"
TOL = 0.05         # rad, tolerancia de asentamiento
CLAVES = ("W_ih", "W_io", "W_ho", "b_h", "b_o")


def wrap(x):
    return np.angle(np.exp(1j * x))


# ---------------------------------------------------------------- simulacion
def simular(comps, tstop, method="gear", ic_nodos=None, step=None):
    """Netlist de comps -> ngspice -> (netlist_texto, nodos_tanque, V[N, m] en rejilla DT, tg)."""
    lines = g.layout(comps)
    sp, _ = g.parse_to_spice(lines, tstop)
    caps = [l for l in sp if l[0] == "C" and l[1].isdigit()]
    nodes = [c.split()[1] for c in caps]
    vref = [l for l in sp if l.startswith("V")][0].split()[1]
    if ic_nodos is None:
        ic = " ".join(f"v({n})=0" for n in nodes)
    else:
        ic = ic_nodos(nodes)
    opts = ".options method=gear\n" if method == "gear" else ""
    cols_txt = f"wrdata o.txt v({vref}) " + " ".join(f"v({n})" for n in nodes)
    net = ("\n".join(sp) + f"\n.ic {ic}\n{opts}.tran {step or STEP} {tstop} uic\n.control\nrun\n"
           + cols_txt + "\nquit\n.endc\n.end\n")
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        r = subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True, text=True, timeout=3600)
        D = np.loadtxt(f"{d}/o.txt")
    t = D[:, 0]
    tg = np.arange(0.0, tstop, DT)
    cols = list(range(1, 2 * (len(nodes) + 1), 2))
    V = np.column_stack([np.interp(tg, t, D[:, c]) for c in cols])
    return net, nodes, V, tg


def demod(V, tg, f, n_win):
    """Fasor de ventana deslizante de n_win muestras (2 periodos): Z[k] ~ amplitud * e^{i phase}."""
    e = np.exp(-2j * np.pi * f * tg)
    X = V * e[:, None]
    S = np.vstack([np.zeros((1, X.shape[1]), complex), np.cumsum(X, axis=0)])
    Z = 2.0 * (S[n_win:] - S[:-n_win]) / n_win
    tc = tg[n_win // 2: n_win // 2 + len(Z)]
    return tc, Z


def fasor_final(V, tg, f, t_ini):
    e = np.exp(-2j * np.pi * f * tg)
    m = tg >= t_ini
    return 2.0 * np.mean(V[m] * e[m, None], axis=0)


def analizar(V, tg, f, tstop, t_fin=0.1):
    """Fase relativa a Vref por nodo de salida (columnas 1..), asentamiento y amplitud final."""
    n_win = int(round(2.0 / f / DT))
    tc, Z = demod(V, tg, f, n_win)
    ph_rel = wrap(np.angle(Z[:, 1:]) - np.angle(Z[:, [0]]))            # [k, nodo]
    zf = fasor_final(V, tg, f, tstop - t_fin)
    ph_fin = wrap(np.angle(zf[1:]) - np.angle(zf[0]))
    amp_fin = np.abs(zf[1:])
    dev = np.abs(wrap(ph_rel - ph_fin[None, :]))
    t_set = []
    for j in range(dev.shape[1]):
        bad = np.where(dev[:, j] > TOL)[0]
        t_set.append(float(tc[bad[-1]]) if len(bad) else float(tc[0]))
    return {"tc": tc, "ph": ph_rel, "ph_fin": ph_fin, "amp_fin": amp_fin, "t_asent": t_set,
            "dev_final_max": float(dev[tc >= tstop - t_fin].max())}


def frecuencia_cruces(V, tg, col, t_ini):
    m = tg >= t_ini
    v, t = V[m, col], tg[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    return float(1.0 / np.mean(np.diff(tz)))


def free_run_L(L, tstop=0.3):
    """Oscilador NIC aislado con inductancia L (mismos componentes que gen_falstad.free_run)."""
    net = f"""free
Cc h 0 {g.C}
Ll h 0 {L}
Rf q h {g.RF}
Ra q m {g.RA}
Rb m 0 {g.RB}
Bo q 0 V = {g.VMAX}*tanh({g.GAIN}*(V(h)-V(m))/{g.VMAX})
Cm m 0 100p
.ic v(h)=0.05 v(q)=0 v(m)=0
.options method=gear
.tran {step or STEP} {tstop} uic
.control
run
wrdata o.txt v(h)
quit
.endc
.end
"""
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t, v = D[:, 0], D[:, 1]
    m = t > 0.15
    t, v = t[m], v[m]
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    amp = float(np.max(np.abs(v)))
    return float(1 / np.mean(np.diff(tz))), amp


def impedancia_fuentes(net):
    """Para cada fuente de entrada: 1/sum(1/R) de las resistencias conectadas a su nodo caliente."""
    Rs, fuentes = [], []
    for l in net.splitlines():
        t = l.split()
        if not t:
            continue
        if t[0].startswith("R"):
            Rs.append((t[1], t[2], float(t[3])))
    vnodes = [l.split()[1] for l in net.splitlines() if l.startswith("V") and "SIN" in l]
    out = {}
    for n in vnodes:
        if n == "0":
            continue
        G = sum(1.0 / r for a, b, r in Rs if n in (a, b))
        out[n] = {"R_paralelo_ohm": (1.0 / G if G > 0 else None), "n_resistencias": sum(1 for a, b, r in Rs if n in (a, b))}
    return out


def componentes(net, ru):
    Rs = [float(l.split()[3]) for l in net.splitlines() if l.startswith("R") and len(l.split()) >= 4]
    return {"R_U_ohm": ru, "R_acople_min_ohm": min(Rs), "R_acople_max_ohm": max(Rs),
            "n_resistencias": len(Rs), "C_tanque_F": g.C, "L_tanque_H": g.L, "RF_ohm": g.RF,
            "RA_ohm": g.RA, "RB_ohm": g.RB, "RINV_ohm": g.RINV, "VMAX_V": g.VMAX,
            "ganancia_opamp_modelo": g.GAIN, "VMAX_inversor_V": g.VMAX * 10,
            "ganancia_NIC_G": 1 + g.RA / g.RB, "g1_S": (1 + g.RA / g.RB - 1) / g.RF,
            "amplitud_libre_V": float(g.ASRC), "frecuencia_fuente_hz": float(g.FSRC)}


# ---------------------------------------------------------------- modelo de fase
def modelo_fase(X, P, n_h, n_out, T, arranque):
    import worker
    if arranque == "hardware":
        h0, o0 = worker.inicio_hardware(X, P)
    else:
        h0, o0 = np.full((len(X), n_h), 0.1), np.full((len(X), n_out), -0.1)
    h, o = gep.relax(X, P, n_h, n_out, t_span=(0, T), n_steps=int(T * 7.5), theta_h0=h0, theta_o0=o0, model=M)
    return h, o


def decodificar(ph, K):
    ph = np.asarray(ph)
    if K == 1:
        return int(np.cos(ph[0]) < 0)
    return int(np.argmax(np.cos(ph)))


# ---------------------------------------------------------------- trabajo por muestra
def _job(args):
    comps, tstop, method, nombre, idx, guardar, step = args
    net, nodes, V, tg = simular(comps, tstop, method=method, step=step)
    A = analizar(V, tg, g.FSRC, tstop)
    f_red = frecuencia_cruces(V, tg, 1, tstop - 0.2)
    f_tanques = [frecuencia_cruces(V, tg, j, tstop - 0.2) for j in range(1, V.shape[1])]
    return {"idx": idx, "net": net, "A": A, "f_red_hz": f_red, "f_tanques": f_tanques,
            "amp_salida": A["amp_fin"].tolist(), "raw": (tg[::100].astype(np.float32),
                                                        V[::100].astype(np.float32), A["tc"][::100].astype(np.float32),
                                                        A["ph"][::100].astype(np.float32))}


def correr(nombre, P, comps_fn, Xs, ys, idxs, K, n_h, n_out, T, arranque, tstop, method, ru, dest, modelo_extra=None):
    dest.mkdir(parents=True, exist_ok=True)
    jobs = [(comps_fn(P, Xs[i]), tstop, method, nombre, int(i), True, STEP) for i in idxs]
    with ProcessPoolExecutor(max_workers=min(len(jobs), int(os.environ.get("MAX_PROCS", "24")))) as ex:
        res = list(ex.map(_job, jobs))
    muestras, aciertos_c, aciertos_m, acuerdos = [], 0, 0, 0
    netdir = SPICE / "ngspice"
    for r, i in zip(res, idxs):
        i = int(i)
        (netdir / f"{nombre}{SUF}_m{i}.cir").write_text(r["net"])
        h, o = modelo_fase(Xs[i:i + 1], P, n_h, n_out, T, arranque)
        pm = decodificar(o[0], K)
        _, o60 = modelo_fase(Xs[i:i + 1], P, n_h, n_out, 60.0, arranque)
        pm60 = decodificar(o60[0], K)
        pc = decodificar(r["A"]["ph"][-1][n_h:], K)
        ok_c = pc == int(ys[i]); ok_m = pm == int(ys[i])
        aciertos_c += ok_c; aciertos_m += ok_m; acuerdos += pc == pm
        muestras.append({"idx": i, "clase_real": int(ys[i]),
                         "fases_circuito_rad": np.round(r["A"]["ph"][-1][n_h:], 4).tolist(),
                         "fases_ocultas_circuito_rad": np.round(r["A"]["ph"][-1][:n_h], 4).tolist(),
                         "fases_modelo_rad": np.round(o[0], 4).tolist(),
                         "fases_modelo_T60_rad": np.round(o60[0], 4).tolist(),
                         "decodificacion_modelo_T60": pm60,
                         "decodificacion_circuito": pc, "decodificacion_modelo": pm,
                         "t_asentamiento_s": [round(x, 4) for x in r["A"]["t_asent"]],
                         "amplitud_salida_V": [round(x, 4) for x in r["amp_salida"]],
                         "frecuencia_red_hz": round(r["f_red_hz"], 2),
                         "frecuencia_tanques_hz": [round(x, 2) for x in r["f_tanques"]],
                         "dev_final_max_rad": round(r["A"]["dev_final_max"], 4)})
        tg_d, V_d, tc_d, ph_d = r["raw"]
        np.savez_compressed(dest / f"crudo_m{i}.npz", tiempo=tg_d, voltajes=V_d, tiempo_fase=tc_d, fase_rel=ph_d)
    return {"net0": res[0]["net"], "muestras": muestras, "n": len(idxs), "aciertos_circuito": aciertos_c,
            "aciertos_modelo_mismas": aciertos_m, "acuerdo_circuito_modelo": acuerdos}


def escribir_resumen(dest, resumen):
    (dest / "resumen.json").write_text(json.dumps(resumen, indent=2, ensure_ascii=False))
    print("escrito", dest / "resumen.json", flush=True)


def cargar_pesos(path):
    Z = np.load(path)
    return {k: Z[k] for k in CLAVES}


# ---------------------------------------------------------------- base: osciladores aislados y par acoplado
def net_libre(L, tstop, step=None):
    return f"""free
Cc h 0 {g.C}
Ll h 0 {L}
Rf q h {g.RF}
Ra q m {g.RA}
Rb m 0 {g.RB}
Bo q 0 V = {g.VMAX}*tanh({g.GAIN}*(V(h)-V(m))/{g.VMAX})
Cm m 0 100p
.ic v(h)=0.05 v(q)=0 v(m)=0
.options method=gear
.tran {step or STEP} {tstop} uic
.control
run
wrdata o.txt v(h)
quit
.endc
.end
"""


def libre_completo(L, tstop=0.4, step=None):
    """Frecuencia (cruces por cero, t>0.2 s), amplitud final y tiempo al 99 % de la amplitud final."""
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net_libre(L, tstop, step))
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t, v = D[:, 0], D[:, 1]
    m = t > 0.2
    tm, vm = t[m], v[m]
    i = np.where((vm[:-1] < 0) & (vm[1:] >= 0))[0]
    tz = tm[i] - vm[i] * (tm[i + 1] - tm[i]) / (vm[i + 1] - vm[i])
    f = float(1 / np.mean(np.diff(tz)))
    # envolvente: maximo |v| por ciclo de 1 ms
    tb = np.arange(0, tstop, 1e-3)
    env = np.array([np.max(np.abs(np.interp(np.linspace(a, a + 1e-3, 50), t, v))) for a in tb])
    amp_fin = float(env[tb >= tstop - 0.1].mean())
    bad = np.where(np.abs(env - amp_fin) > 0.01 * amp_fin)[0]
    t99 = float(tb[bad[-1]]) if len(bad) else 0.0
    return {"f_hz": f, "amp_final_V": amp_fin, "t_asent_1pct_s": t99}


def comps_par(L1, L2, R):
    """Par de tanques NIC con acople resistivo R entre H y O, en la misma forma que las redes (layout)."""
    def tank(n, Lk):
        N_ = n.upper()
        return [("C", "C" + n, [N_, "GND"], g.C), ("L", "L" + n, [N_, "GND"], Lk),
                ("R", "Rf" + n, ["Q" + n, N_], g.RF), ("R", "Ra" + n, ["Q" + n, "M" + n], g.RA),
                ("R", "Rb" + n, ["M" + n, "GND"], g.RB), ("OA", "NIC" + n, [N_, "M" + n, "Q" + n], g.VMAX)]
    return [("V", "Vref", ["GND", "REF"], (g.FSRC, g.ASRC, 0.0))] + tank("h", L1) + tank("o", L2) + \
        [("R", "Rc", ["H", "O"], R)]


def _par_job(args):
    L1, L2, R, tstop, step = args
    net, nodes, V, tg = simular(comps_par(L1, L2, R), tstop, method="gear", step=step,
                                ic_nodos=lambda nd: "v(%s)=0.05 v(%s)=-0.05" % (nd[0], nd[1]))
    return net, tg, V[:, 1:3]


def base(tstop_par=1.5):
    C = g.C
    L = g.L
    lib = libre_completo(L, step=STEP)
    res = {"f0_nominal_hz": F0, "oscilador_aislado": {**lib, "error_relativo_frecuencia": (lib["f_hz"] - F0) / F0,
                                                       "L_H": L, "C_F": C, "RF": g.RF, "RA": g.RA, "RB": g.RB,
                                                       "VMAX_V": g.VMAX, "ganancia_modelo": g.GAIN}}
    g.FSRC, g.ASRC = g.free_run()
    res["oscilador_aislado"]["f_free_run_gen_falstad_hz"] = g.FSRC
    casos = []
    for delta, Rs in ((0.005, [800, 1000, 1100, 1200, 1250, 1268, 1290, 1350, 1500, 2000, 3000]),
                      (0.01, [300, 400, 500, 550, 600, 620, 634, 650, 700, 800, 1000, 1500])):
        L2 = L / (1 + delta) ** 2
        l1, l2 = libre_completo(L, step=STEP), libre_completo(L2, step=STEP)
        dw = 2 * math.pi * (l1["f_hz"] - l2["f_hz"])
        dw_nom = 2 * math.pi * (F0 - F0 / (1 + delta))
        jobs = [(L, L2, R, tstop_par, STEP) for R in Rs]
        with ProcessPoolExecutor(max_workers=min(len(jobs), 24)) as ex:
            outs = list(ex.map(_par_job, jobs))
        filas = []
        for R, (net, tg, V) in zip(Rs, outs):
            fav = 0.5 * (l1["f_hz"] + l2["f_hz"])
            n_win = int(round(2.0 / fav / DT))
            tc, Z = demod(V, tg, fav, n_win)
            dphi = np.unwrap(np.angle(Z[:, 0] * np.conj(Z[:, 1])))
            m = tc >= tstop_par - 0.2
            amp_rel = float(np.min(np.abs(Z[m])) / l1["amp_final_V"])
            slope = float(np.polyfit(tc[m], dphi[m], 1)[0])
            locked = abs(slope) < 0.01 * abs(dw) and amp_rel > 0.8
            kc_pred = 1.0 / (C * abs(dw))                     # R_c = 1/(C |dw|)  <=>  K_c = |dw|/2
            beat_pred = math.sqrt(max(dw ** 2 - (1.0 / (C * R)) ** 2, 0.0))
            filas.append({"R_ohm": R, "bloqueado": bool(locked), "pendiente_fase_rad_s": round(slope, 3),
                          "K_acople_rad_s_1_2CR": round(1.0 / (2 * C * R), 2), "2K_rad_s": round(1.0 / (C * R), 2),
                          "frecuencia_batido_medida_rad_s": None if locked else round(abs(slope), 2),
                          "frecuencia_batido_pred_rad_s": None if locked else round(beat_pred, 2),
                          "dphi_final_rad": round(float(np.mean(np.angle(Z[m, 0] * np.conj(Z[m, 1])))), 3),
                          "amplitud_minima_relativa": round(amp_rel, 3)})
        bloq = [f["R_ohm"] for f in filas if f["bloqueado"]]
        desb = [f["R_ohm"] for f in filas if not f["bloqueado"]]
        casos.append({"delta_rel": delta, "L2_H": L2, "f1_hz": l1["f_hz"], "f2_hz": l2["f_hz"],
                      "dw_medido_rad_s": dw, "dw_nominal_rad_s": dw_nom,
                      "Kc_medido_rad_s": abs(dw) / 2, "Kc_pred_rad_s": abs(dw_nom) / 2,
                      "R_c_pred_ohm": 1.0 / (C * abs(dw)),
                      "R_bloqueo_max_ohm": max(bloq) if bloq else None,
                      "R_desbloqueo_min_ohm": min(desb) if desb else None,
                      "consistente_con_pred_tol_2pct": bool(max(bloq) <= 1.02 / (C * abs(dw)) and 0.98 / (C * abs(dw)) < min(desb))
                      if bloq and desb else None,
                      "barrido": filas})
        print("delta", delta, "R_c pred", 1 / (C * abs(dw)), "bloq", bloq, "desbloq", desb, flush=True)
    res["par_acoplado"] = casos
    res["nota"] = ("Par de NIC con acople resistivo Rc entre h1 y h2 (sin inversor). Se usan desintonias pequenas (0,5 % y 1 %) "
                   "para que el acople sea debil frente al margen del NIC (con Rc de 150 ohm la amplitud de un tanque colapsa). "
                   "Umbral predicho por la ecuacion "
                   "(subseccion de Kc): bloqueo si R <= 1/(C|dw|). Frecuencia de batido predicha: sqrt(dw^2 - (1/(CR))^2).")
    dest = RES / ("NGSPICE_BASE" + SUF)
    dest.mkdir(parents=True, exist_ok=True)
    escribir_resumen(dest, res)
    return res


# ---------------------------------------------------------------- redes
def red_xor_and_or(nombre, carpeta, pesos_npz, tabla, T, arranque, tstop, K=1):
    g.FSRC, g.ASRC = g.free_run()
    P = cargar_pesos(pesos_npz)
    ru = gm.ru_for(P)
    X = np.pi * np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
    y = np.array([int(c) for c in tabla])
    comps_fn = lambda P_, th: gm.components_mnist(P_, th, 2, 1, 1, ru)[0]
    dest = RES / (carpeta + SUF)
    out = correr(nombre, P, comps_fn, X, y, range(4), K, 1, 1, T, arranque, tstop, "gear", ru, dest)
    return P, ru, out, dest


def chequear_sin_bloques(P):
    """Las redes de referencia no tienen bloques oculta-oculta ni salida-salida: deben ser cero."""
    for k in ("W_hh", "W_oo"):
        if k in P and np.abs(P[k]).max() > 0:
            raise RuntimeError(f"{k} no nulo: el netlist no lo representa")


def ejecutar_red(nombre, carpeta, P, comps_fn, Xte, yte, idxs, K, n_h, n_out, T, arranque, tstop, method, ru, sw_acc, extra):
    dest = RES / (carpeta + SUF)
    out = correr(nombre, P, comps_fn, Xte, yte, idxs, K, n_h, n_out, T, arranque, tstop, method, ru, dest)
    net0 = out.pop("net0")
    # modelo de fase sobre TODA la prueba (mismo arranque y T que el protocolo)
    _, o_all = modelo_fase(Xte, P, n_h, n_out, T, arranque)
    pred_all = gep.decode(o_all)
    _, o_all60 = modelo_fase(Xte, P, n_h, n_out, 60.0, arranque)
    resumen = {"circuito": nombre, "arranque": arranque, "T_libre_T_perturbada": [T, extra.get("T_nudge")],
               "paso_tran": STEP,
               "tstop_s": tstop, "metodo_ngspice": method, "R_U_ohm": ru,
               "frecuencia_libre_hz": g.FSRC, "amplitud_libre_V": g.ASRC,
               "frecuencia_nominal_hz": F0, "error_relativo_frecuencia": (g.FSRC - F0) / F0,
               "componentes": componentes(net0, ru), "impedancia_fuentes": impedancia_fuentes(net0),
               "muestras_simuladas": idxs if isinstance(idxs, list) else [int(i) for i in idxs],
               "n_muestras_simuladas": out["n"],
               "exactitud_circuito_sobre_muestras": out["aciertos_circuito"] / out["n"],
               "exactitud_modelo_fase_sobre_mismas": out["aciertos_modelo_mismas"] / out["n"],
               "acuerdo_circuito_modelo_sobre_muestras": out["acuerdo_circuito_modelo"] / out["n"],
               "exactitud_modelo_fase_prueba_completa": float((pred_all == yte).mean()),
               "exactitud_modelo_fase_prueba_completa_T60": float((gep.decode(o_all60) == yte).mean()),
               "exactitud_software_protocolo_final_json": sw_acc,
               "n_prueba_completa": int(len(yte)),
               **out, **extra.get("extra_resumen", {})}
    resumen.pop("T_nudge", None)
    escribir_resumen(dest, resumen)
    print(nombre, "circuito", out["aciertos_circuito"], "/", out["n"], "modelo", out["aciertos_modelo_mismas"],
          "acuerdo", out["acuerdo_circuito_modelo"], flush=True)
    return resumen


F0 = 1.0 / (2 * math.pi * math.sqrt(g.L * g.C))


def red_bool(nombre, carpeta, npz, tabla, tstop):
    P = cargar_pesos(npz)
    chequear_sin_bloques(P)
    ru = gm.ru_for(P)
    X = np.pi * np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
    y = np.array([int(c) for c in tabla])
    comps_fn = lambda P_, th: gm.components_mnist(P_, th, 2, 1, 1, ru)[0]
    sw = float(json.load(open(str(Path(npz).parent / "final.json")))["acc"])
    ejecutar_red(nombre, carpeta, P, comps_fn, X, y, [0, 1, 2, 3], 1, 1, 1, 12.0, "software", tstop, "gear", ru, sw,
                 {"T_nudge": 6.0, "extra_resumen": {"tabla": tabla, "pesos": str(npz),
                                                  "patrones": [[0, 0], [0, 1], [1, 0], [1, 1]]}})


def red_iris(tstop):
    import worker
    P = cargar_pesos(str(RES / "E03_iris_protocolo_T60/iris_proto60_s0/pesos_final.npz"))
    chequear_sin_bloques(P)
    _, _, Xte, yte = worker.cargar_iris(38 / 150, 0)
    if os.environ.get("IRIS_TODAS") == "1":
        sel = list(range(len(yte)))
        sel_desc = "todas las muestras de prueba (38)"
    else:
        sel = [int(np.where(yte == c)[0][0]) for c in range(3)]
    if os.environ.get("IRIS_TODAS"):
        sel = list(range(len(yte)))
    if os.environ.get("IRIS_UNA"):
        sel = [int(os.environ["IRIS_UNA"])]
        sel_desc = "primera muestra de prueba de cada clase"
    sw = float(json.load(open(RES / "E03_iris_protocolo_T60/iris_proto60_s0/final.json"))["acc"])
    comps_fn = lambda P_, th: gfi.components_iris(P_, th)
    ejecutar_red("IRIS", "NGSPICE_IRIS" if not os.environ.get("IRIS_TODAS") else "NGSPICE_IRIS_TODAS", P, comps_fn, Xte, yte, sel, 3, 1, 3, 60.0, "hardware", tstop, "trap",
                 gfi.RU_IRIS, sw,
                 {"T_nudge": 30.0, "extra_resumen": {"seed": 0, "particion": "semilla 0, prueba 38/150",
                                                  "muestras_por_clase": sel_desc}})


def red_mnist5(tstop, por_clase):
    import worker
    cfg = {"dataset": "mnist", "K": 5, "n_clase": 300, "n_in": 30, "test": 0.2, "particion": "semilla"}
    _, _, Xte, yte = worker.cargar(cfg, 0)
    P = cargar_pesos(str(RES / "NGSPICE_MNIST5/reentreno_ref_omp1_s0/pesos_final.npz"))
    chequear_sin_bloques(P)
    ru = gm.ru_for(P)
    n_azar = int(os.environ.get("MUESTRAS_AZAR", "0"))
    if n_azar > 0:
        rng = np.random.default_rng(int(os.environ.get("SEMILLA_AZAR", "0")))
        sel = sorted(rng.choice(len(yte), size=n_azar, replace=False).tolist())
        desc = f"{n_azar} muestras aleatorias de prueba (semilla de muestreo {os.environ.get('SEMILLA_AZAR', '0')})"
    else:
        sel = []
        for c in range(5):
            sel += np.where(yte == c)[0][:por_clase].tolist()
        desc = f"{por_clase} por clase"
    carpeta = os.environ.get("NG_CARPETA", "NGSPICE_MNIST5")
    comps_fn = lambda P_, th: gm.components_mnist(P_, th, 30, 20, 5, ru)[0]
    fin = json.load(open(RES / "NGSPICE_MNIST5/reentreno_ref_omp1_s0/final.json"))
    ejecutar_red("MNIST5", carpeta, P, comps_fn, Xte, yte, sel, 5, 20, 5, 60.0, "hardware", tstop, "gear", ru,
                 float(fin["acc"]), {"T_nudge": 30.0, "extra_resumen": {"seed": 0, "muestras_por_clase": desc,
                                                                       "n_muestras_prueba": int(len(yte))}})


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "base"
    tstop = float(os.environ.get("TSTOP", "3.0"))
    g.FSRC, g.ASRC = g.free_run()
    print(f"oscilador libre: f={g.FSRC:.2f} Hz, amplitud={g.ASRC:.3f} V; f0 nominal={F0:.2f} Hz", flush=True)
    if which == "base":
        base()
    elif which == "xor":
        red_bool("XOR", "NGSPICE_XOR", str(RES / "NGSPICE_XOR/xor_ref_s3/pesos_final.npz"), "0110", tstop)
    elif which == "and":
        red_bool("AND", "NGSPICE_AND", str(RES / "NGSPICE_BOOL/bool_0001_ref_s26/pesos_final.npz"), "0001", tstop)
    elif which == "or":
        red_bool("OR", "NGSPICE_OR", str(RES / "NGSPICE_BOOL/bool_0111_ref_s26/pesos_final.npz"), "0111", tstop)
    elif which == "iris":
        red_iris(tstop)
    elif which == "mnist5":
        red_mnist5(tstop, int(os.environ.get("POR_CLASE", "2")))


if __name__ == "__main__":
    main()
