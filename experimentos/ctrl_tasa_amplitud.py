"""Tasa de relajacion de la amplitud del tanque saturante aislado (ngspice y descriptiva analitica)
y recalculo de la carga de amplitud c de XOR (semilla 3) e Iris (30 semillas).
Escribe en experimentos/resultados/CTRL_TASA_AMPLITUD/. No modifica nada mas.
Uso: python3 ctrl_tasa_amplitud.py"""
import json, math, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.optimize import brentq, curve_fit

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "experimentos/resultados"
OUT = RES / "CTRL_TASA_AMPLITUD"; OUT.mkdir(exist_ok=True)
L, C, RF, RA, RB, VMAX, GAIN = 1e-3, 25e-6, 40.0, 1e3, 1e3, 2.0, 2e3
W0 = 1 / math.sqrt(L * C)

# ---------- analitica: funcion descriptiva del NIC (misma no linealidad que el netlist)
def q_de_h(h):
    f = lambda q: q - VMAX * math.tanh(GAIN * (h - q * RB / (RA + RB)) / VMAX)
    return brentq(f, -VMAX * 1.0001, VMAX * 1.0001)
def i_act(h): return (q_de_h(h) - h) / RF
phi = np.linspace(0, 2 * np.pi, 4001)[:-1]
def N(rho):
    cs = np.cos(phi); hs = rho * cs
    q = np.array([i_act(x) for x in hs])
    return float(np.mean(q * cs) * 2 / rho)          # (1/(pi rho)) int i cos
g1 = 1 / RF * (RA / RB)                               # (G-1)/RF
rho_s = brentq(N, 0.5, 5.0, xtol=1e-9)
h = 1e-4
dN = (N(rho_s + 1e-3) - N(rho_s - 1e-3)) / 2e-3
lam_desc = -rho_s * dN / (2 * C)                      # tasa de relajacion de la amplitud (1/s)
g3 = 4 * g1 / (3 * rho_s ** 2)                        # cubica con el mismo rho_s
res = {"g1_S": g1, "g0_cubica_g1_sobre_2C0": g1 / (2 * C), "2g0_cubica": g1 / C,
       "rho_s_descriptiva_V": rho_s, "lambda_descriptiva_1_s": lam_desc,
       "g0_efectivo_descriptiva": lam_desc / 2}

# ---------- ngspice: transitorio del tanque aislado con perturbacion
def net(v0, tstop, step):
    return f"""free
Cc h 0 {C}
Ll h 0 {L} ic=0
Rf q h {RF}
Ra q m {RA}
Rb m 0 {RB}
Bo q 0 V = {VMAX}*tanh({GAIN}*(V(h)-V(m))/{VMAX})
Cm m 0 100p
.ic v(h)={v0} v(q)=0 v(m)=0
.options method=gear
.tran {step} {tstop} uic
.control
run
wrdata o.txt v(h)
quit
.endc
.end
"""
def correr(v0, tstop=0.5, step="1u"):
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net(v0, tstop, step))
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True, timeout=3600)
        D = np.loadtxt(f"{d}/o.txt")
    return D[:, 0], D[:, 1]
def envolvente(t, v, f=1005.17):
    T = 1 / f; tb = np.arange(0, t[-1] - T, T / 2)       # picos por semiperiodo
    te, ae = [], []
    for a in tb:
        m = (t >= a) & (t < a + T / 2)
        if m.sum() > 5:
            k = np.argmax(np.abs(v[m])); te.append(t[m][k]); ae.append(abs(v[m][k]))
    return np.array(te), np.array(ae)

ngs = {}
for step in ("1u", "5u"):
    t0, v0 = correr(0.05, 0.6, step)                      # crecimiento desde la semilla
    te0, ae0 = envolvente(t0, v0)
    A_ss = float(np.mean(ae0[te0 > 0.45]))
    fila = {"A_ss_V": A_ss}
    for nombre, fac in (("pert_+10pc", 1.10), ("pert_-10pc", 0.90), ("pert_+3pc", 1.03), ("pert_-3pc", 0.97)):
        t, v = correr(A_ss * fac, 0.4, step)
        te, ae = envolvente(t, v)
        # amplitud final del propio tramo, para evitar sesgo de la A_ss del otro transitorio
        Af = float(np.mean(ae[te > 0.3])); dev = ae - Af
        d0 = dev[0]
        m = (np.abs(dev) > 0.03 * abs(d0)) & (np.abs(dev) < 0.9 * abs(d0)) & (te < 0.1)
        # ajuste log-lineal de |dev| en la ventana de decaimiento
        # (se usan los picos con |dev| entre 3 % y 90 % de la desviacion inicial, el mismo signo)
        m &= np.sign(dev) == np.sign(d0)
        p = np.polyfit(te[m], np.log(np.abs(dev[m])), 1)
        fila[nombre] = {"A_final_V": Af, "dev_inicial_V": float(d0), "tasa_amplitud_1_s": float(-p[0]),
                        "n_picos_ajuste": int(m.sum())}
    # crecimiento lineal desde la semilla: tasa de A(t)=A0 e^{s t} para A << A_ss
    m = (te0 > 0.0) & (ae0 < 0.3 * A_ss) & (ae0 > 0.08)
    fila["crecimiento_lineal_1_s"] = float(np.polyfit(te0[m], np.log(ae0[m]), 1)[0]) if m.sum() > 3 else None
    ngs[step] = fila
    print(step, json.dumps(fila, indent=1), flush=True)
res["ngspice"] = ngs

# ---------- c por red
def carga(P):
    """Max sobre nodos libres de sum_j |K_ij| (entradas, sesgo, bloque oculta-salida)."""
    cargas = {}
    for o in range(P["W_io"].shape[1]):
        cargas[f"o{o}"] = float(np.abs(P["W_io"][:, o]).sum() + np.abs(P["W_ho"][:, o]).sum() + abs(P["b_o"][o]))
    for k in range(P["W_ih"].shape[1]):
        cargas[f"h{k}"] = float(np.abs(P["W_ih"][:, k]).sum() + np.abs(P["W_ho"][k, :]).sum() + abs(P["b_h"][k]))
    return cargas
lam_ref = np.mean([ngs["1u"][k]["tasa_amplitud_1_s"] for k in ("pert_+3pc", "pert_-3pc")])
res["lambda_medida_ngspice_1us_pert3pc_1_s"] = float(lam_ref)
g0_cub = g1 / (2 * C); g0_med = lam_ref / 2
def c_red(nombre, P, RU):
    mu = 1 / (2 * C * RU); cg = carga(P); Kmax = max(cg.values()); i = max(cg, key=cg.get)
    return {"RU": RU, "mu": mu, "nodo_max": i, "K_tot_max": Kmax, "carga_max_1_s": mu * Kmax,
            "c_cubica_g0=500": mu * Kmax / g0_cub, "c_desc_g0ef": mu * Kmax / (lam_desc / 2),
            "c_medida_g0ef": mu * Kmax / g0_med, "cociente_c_sobre_lambda": mu * Kmax / lam_ref, "cargas_K": cg}
P = dict(np.load(RES / "NGSPICE_XOR/xor_ref_s3/pesos_final.npz"))
res["XOR_s3"] = c_red("XOR", P, 2619.8)
ks = res["XOR_s3"]["cargas_K"]["o0"]
res["cota_enganche_XOR_s3_salida"] = {"K_tot": ks, "mu": res["XOR_s3"]["mu"], "mu_Ktot_rad_s": res["XOR_s3"]["mu"] * ks}
iris = []
for s in range(30):
    p = RES / f"E03_iris_protocolo_T60/iris_proto60_s{s}/pesos_final.npz"
    iris.append(c_red("Iris", dict(np.load(p)), 2500.0))
cs = lambda k: [r[k] for r in iris]
res["Iris"] = {"c_cubica_min_max": [min(cs("c_cubica_g0=500")), max(cs("c_cubica_g0=500"))],
               "c_medida_min_max": [min(cs("c_medida_g0ef")), max(cs("c_medida_g0ef"))],
               "c_desc_min_max": [min(cs("c_desc_g0ef")), max(cs("c_desc_g0ef"))],
               "K_tot_max_min_max": [min(cs("K_tot_max")), max(cs("K_tot_max"))], "por_semilla": iris}
# ---------- nominal de la desintonia
nom = {}
for d, L2 in ((0.005, 0.9901e-3), (0.005, L / 1.005 ** 2), (0.01, 0.9803e-3), (0.01, L / 1.01 ** 2)):
    w2 = 1 / math.sqrt(L2 * C); dw = w2 - W0
    nom[f"d={d},L2={L2:.7g}"] = {"dw_rad_s": dw, "mu_c=dw/2": dw / 2, "w0_delta": W0 * d,
                                  "formula_tabla_w0(1-1/(1+d))/2": W0 * (1 - 1 / (1 + d)) / 2}
res["nominal_desintonia"] = {"w0_rad_s": W0, **nom}
json.dump(res, open(OUT / "resumen.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("Iris",)}, indent=1, default=str)[:6000])
print({k: v for k, v in res["Iris"].items() if k != "por_semilla"})
