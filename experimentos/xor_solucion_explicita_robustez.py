"""Estudios sobre la solucion explicita de XOR (constructive_K, con sesgo): margenes de energia,
busqueda al azar, cota omega_max, desajuste de fase de entrada, amortiguacion (segundo orden)
y relajacion. Regenera las cifras de las secciones de XOR y de robustez del libro.

Uso: python -I xor_solucion_explicita_robustez.py <estudio>
  estudio: margenes | omega_max | fase_entrada | amortiguacion | ruido_amortiguacion | relajacion
Salida: resultados/RLC_XOR_EXPLICITA_<ESTUDIO>/resumen.json
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "benchmarks"))

import numpy as np  # noqa: E402
import xor_ep_adapter as xor_ep  # noqa: E402
from oscnet.core.integrators import rk4_step  # noqa: E402

K_STAR = xor_ep.constructive_K(kappa=1.0)


def guardar(nombre, datos):
    d = RAIZ / "experimentos" / "resultados" / f"RLC_XOR_EXPLICITA_{nombre.upper()}"
    d.mkdir(parents=True, exist_ok=True)
    (d / "resumen.json").write_text(json.dumps(datos, indent=1, ensure_ascii=False))
    print("guardado", d / "resumen.json")


def relax_detuned(theta1, theta2, K, omega3, omega4, x0=(0.05, -0.05), t_span=(0.0, 60.0), h=0.02):
    def f(s):
        d3, d4 = xor_ep.free_rhs(theta1, theta2, K, s)
        return np.array([d3 + omega3, d4 + omega4])
    n = int(round((t_span[1] - t_span[0]) / h))
    x = np.array(x0, dtype=float)
    for _ in range(n):
        x = rk4_step(f, x, h)
    return x[0], x[1]


def xor_accuracy_detuned(K, omega3, omega4, x0=(0.05, -0.05), t_span=(0.0, 60.0)):
    correct = 0
    for x1, x2 in xor_ep.PATTERNS:
        th1, th2 = xor_ep.encode(x1), xor_ep.encode(x2)
        _, th4 = relax_detuned(th1, th2, K, omega3, omega4, x0=x0, t_span=t_span)
        correct += int(xor_ep.decode(th4) == xor_ep.xor(x1, x2))
    return correct / len(xor_ep.PATTERNS)


def estudio_margenes():
    cfg = dict(n_grilla_tabla=240, kappas_sin_sesgo=[0.5, 1.0, 1.5, 3.0, 8.0, 20.0],
               kappas_con_sesgo=[0.3, 0.5, 1.0, 2.0], n_sorteos=4000, escalas=[2, 4, 8],
               semilla_sorteos=11, n_grilla_sorteos=90)
    sin = {}
    for k in cfg["kappas_sin_sesgo"]:
        rows = xor_ep.margin_report(xor_ep.constructive_K_naive(kappa=k), n=240)
        m = [r["margin"] for r in rows]
        sin[str(k)] = dict(margenes=m, suma_margen_00_11=m[0] + m[3], todos_positivos=all(x > 0 for x in m))
    con = {}
    for k in cfg["kappas_con_sesgo"]:
        rows = xor_ep.margin_report(xor_ep.constructive_K(kappa=k), n=240)
        m = [r["margin"] for r in rows]
        con[str(k)] = dict(margenes=m, todos_positivos=all(x > 0 for x in m),
                           menor_sobre_kappa=min(m) / k, ref_3_menos_2raiz2=3 - 2 * np.sqrt(2))

    def margin_and_ok(K, n=90):
        rows = xor_ep.margin_report(K, n=n)
        return all(r["margin"] > 0 for r in rows), min(r["margin"] for r in rows)

    busq = {}
    for nombre, claves in (("sin_sesgo", xor_ep.PAIR_KEYS), ("con_sesgo", xor_ep.ALL_PARAM_KEYS)):
        rng = np.random.default_rng(cfg["semilla_sorteos"])
        best, bestK, n_ok = -np.inf, None, 0
        t0 = time.time()
        for _ in range(cfg["n_sorteos"]):
            s = rng.choice(cfg["escalas"])
            K = {kk: rng.uniform(-s, s) for kk in claves}
            ok, m = margin_and_ok(K, n=cfg["n_grilla_sorteos"])
            n_ok += int(ok)
            if m > best:
                best, bestK = m, dict(K)
        busq[nombre] = dict(n_sorteos=cfg["n_sorteos"], n_todos_margenes_positivos=n_ok,
                            mejor_margen_minimo=float(best), mejor_K=bestK, segundos=time.time() - t0)
    guardar("margenes", dict(configuracion=cfg, sin_sesgo_constructive_K_naive=sin,
                             con_sesgo_constructive_K=con, busqueda_al_azar=busq))


def estudio_omega_max():
    def lock_limit(kappa, coarse=0.1, tol=1e-3):
        Kk = xor_ep.constructive_K(kappa=kappa)
        good, w = 0.0, coarse
        while xor_accuracy_detuned(Kk, w, w) == 1.0:
            good, w = w, w + coarse
            if w > 6 * kappa + 1:
                return float("nan")
        bad = w
        while bad - good > tol:
            mid = 0.5 * (good + bad)
            if xor_accuracy_detuned(Kk, mid, mid) == 1.0:
                good = mid
            else:
                bad = mid
        return good

    omegas = np.linspace(0.0, 3.0, 31)
    acc_k1 = [xor_accuracy_detuned(K_STAR, w, w) for w in omegas]
    locked = [float(w) for w, a in zip(omegas, acc_k1) if a == 1.0]
    kappas = np.array([0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0])
    wmax = np.array([lock_limit(k) for k in kappas])
    a, b = np.polyfit(kappas, wmax, 1)
    r2 = 1 - np.sum((wmax - (a * kappas + b)) ** 2) / np.sum((wmax - wmax.mean()) ** 2)
    a0 = np.sum(kappas * wmax) / np.sum(kappas ** 2)
    r2_0 = 1 - np.sum((wmax - a0 * kappas) ** 2) / np.sum((wmax - wmax.mean()) ** 2)
    razon = wmax / kappas
    guardar("omega_max", dict(
        configuracion=dict(h_rk4=0.02, t_span=[0, 60], x0=[0.05, -0.05], grilla_gruesa_omega=0.1, tolerancia_biseccion=1e-3,
                           kappas=kappas.tolist(), semillas="determinista (sin azar)"),
        grilla_k1=dict(omegas=omegas.tolist(), exactitud=acc_k1, omega_max_en_grilla=max(locked)),
        biseccion=[dict(kappa=float(k), omega_max=float(w), razon=float(w / k)) for k, w in zip(kappas, wmax)],
        ajuste_afin=dict(pendiente=float(a), ordenada=float(b), R2=float(r2)),
        ajuste_por_origen=dict(pendiente=float(a0), R2=float(r2_0)),
        desvio_max_razon_relativo=float(np.max(np.abs(razon - razon.mean())) / razon.mean())))


def acc_input_mismatch(K, delta, n_trials, rng, x0=(0.05, -0.05), t_span=(0.0, 60.0)):
    correct = total = 0
    for _ in range(n_trials):
        for x1, x2 in xor_ep.PATTERNS:
            d1, d2 = rng.uniform(-delta, delta, size=2)
            _, th4 = relax_detuned(xor_ep.encode(x1) + d1, xor_ep.encode(x2) + d2, K, 0.0, 0.0, x0=x0, t_span=t_span)
            correct += int(xor_ep.decode(th4) == xor_ep.xor(x1, x2))
            total += 1
    return correct / total


def estudio_fase_entrada():
    deltas = np.linspace(0.0, np.pi / 2, 13)
    rng = np.random.default_rng(7)
    acc = [acc_input_mismatch(K_STAR, d, 60, rng) for d in deltas]
    tol = [float(d) for d, a in zip(deltas, acc) if a >= 0.99]
    guardar("fase_entrada", dict(
        configuracion=dict(kappa=1.0, deltas=deltas.tolist(), repeticiones_por_valor=60, patrones=4,
                           semilla_rng=7, rng_secuencial_compartido_entre_deltas=True, h_rk4=0.02, t_span=[0, 60]),
        exactitud=[dict(delta=float(d), exactitud=float(a)) for d, a in zip(deltas, acc)],
        mayor_delta_con_exactitud_ge_0_99=max(tol), grados=float(np.degrees(max(tol)))))


def relax_damped(theta1, theta2, K, gamma, m=1.0, x0=(0.05, -0.05), v0=(0.0, 0.0), t_span=(0.0, 60.0),
                 h=0.02, record=False, sigma=0.0, rng=None):
    if rng is None:
        rng = np.random.default_rng(0)
    state = (np.array(x0, dtype=float), np.array(v0, dtype=float))

    def f(s):
        theta, omega = s
        F = np.array(xor_ep.free_rhs(theta1, theta2, K, theta))
        return (omega, (F - gamma * omega) / m)

    n = int(round((t_span[1] - t_span[0]) / h))
    traj = [state[0].copy()] if record else None
    for _ in range(n):
        state = rk4_step(f, state, h)
        if sigma > 0.0:
            state = (state[0] + sigma * np.sqrt(h) * rng.normal(size=2), state[1])
        if record:
            traj.append(state[0].copy())
    if record:
        return state[0], state[1], np.array(traj)
    return state[0], state[1]


def settling_time(traj, ts, band=0.05):
    err = np.abs(traj - traj[-1])
    out = np.where(~(err <= band))[0]
    return ts[out[-1] + 1] if len(out) else ts[0]


def estudio_amortiguacion():
    t_span, h = (0.0, 40.0), 0.01
    n = int(round((t_span[1] - t_span[0]) / h))
    ts = np.linspace(*t_span, n + 1)
    gammas = np.linspace(0.2, 8.0, 25)
    filas = []
    for g in gammas:
        correct, st = 0, []
        for x1, x2 in xor_ep.PATTERNS:
            tf, _, traj = relax_damped(xor_ep.encode(x1), xor_ep.encode(x2), K_STAR, gamma=g, t_span=t_span, h=h, record=True)
            correct += int(xor_ep.decode(tf[1]) == xor_ep.xor(x1, x2))
            st.append(float(settling_time(traj[:, 1], ts)))
        filas.append(dict(gamma=float(g), exactitud=correct / 4, tiempo_asentamiento_medio=float(np.mean(st)),
                          tiempo_asentamiento_por_patron=st))
    best = filas[int(np.argmin([f["tiempo_asentamiento_medio"] for f in filas]))]["gamma"]
    guardar("amortiguacion", dict(
        configuracion=dict(kappa=1.0, m=1.0, gammas=gammas.tolist(), t_span=list(t_span), h_rk4=h, banda_asentamiento=0.05,
                           velocidad_inicial=[0, 0], semillas="determinista (sin ruido)"),
        barrido=filas, exactitud_minima=min(f["exactitud"] for f in filas), gamma_asentamiento_minimo=best))


def estudio_ruido_amortiguacion():
    sigma, n_trials, gammas = 0.15, 80, [0.3, 1.0, 3.0, 8.0]
    rng = np.random.default_rng(3)
    res = []
    for g in gammas:
        correct = total = 0
        for x1, x2 in xor_ep.PATTERNS:
            for _ in range(n_trials):
                tf, _ = relax_damped(xor_ep.encode(x1), xor_ep.encode(x2), K_STAR, gamma=g, t_span=(0.0, 40.0), h=0.01,
                                     sigma=sigma, rng=rng)
                correct += int(xor_ep.decode(tf[1]) == xor_ep.xor(x1, x2))
                total += 1
        res.append(dict(gamma=g, correctas=correct, total=total, exactitud=correct / total))
        print(res[-1], flush=True)
    guardar("ruido_amortiguacion", dict(
        configuracion=dict(kappa=1.0, sigma=sigma, repeticiones_por_patron=n_trials, gammas=gammas, semilla_rng=3,
                           rng_secuencial_compartido_entre_gammas=True, t_span=[0, 40], h=0.01, m=1.0),
        resultados=res))


def estudio_relajacion():
    K = xor_ep.constructive_K(kappa=1.0)
    eq = []
    for kappa in (0.5, 1.0, 2.0):
        Kk = xor_ep.constructive_K(kappa=kappa)
        filas = []
        for x1, x2 in xor_ep.PATTERNS:
            th3, th4 = xor_ep.free_equilibrium(xor_ep.encode(x1), xor_ep.encode(x2), Kk, x0=(0.05, -0.05), t_span=(0.0, 60.0))
            filas.append(dict(patron=[x1, x2], theta3=float(th3), theta4=float(th4),
                              decodifica_bien=xor_ep.decode(th4) == xor_ep.xor(x1, x2)))
        eq.append(dict(kappa=kappa, equilibrios=filas))
    t1, t2 = xor_ep.encode(1), xor_ep.encode(0)
    r = xor_ep.relax(t1, t2, K, x0=(0.3, -0.2), t_span=(0, 25), method="RK45", rtol=1e-10, atol=1e-12,
                     t_eval=np.linspace(0, 25, 400))
    E = np.array([xor_ep.energy(a, b, t1, t2, K) for a, b in zip(r.theta3, r.theta4)])
    dE = np.diff(E)
    guardar("relajacion", dict(
        configuracion=dict(x0_equilibrios=[0.05, -0.05], t_span_equilibrios=[0, 60], x0_energia=[0.3, -0.2], t_span_energia=[0, 25]),
        equilibrios_por_kappa=eq,
        energia_patron_1_0=dict(max_dE=float(dE.max()), dE_menor_igual_1e9=bool(np.all(dE <= 1e-9)), E_inicial=float(E[0]), E_final=float(E[-1]),
                                theta4_final=float(r.theta4[-1]))))


ESTUDIOS = dict(margenes=estudio_margenes, omega_max=estudio_omega_max, fase_entrada=estudio_fase_entrada,
                amortiguacion=estudio_amortiguacion, ruido_amortiguacion=estudio_ruido_amortiguacion,
                relajacion=estudio_relajacion)

if __name__ == "__main__":
    ESTUDIOS[sys.argv[1]]()
