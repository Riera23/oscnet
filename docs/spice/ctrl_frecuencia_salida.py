"""Control: frecuencia y amplitud real de la oscilacion de los tanques en los sorteos de tolerancias.

Mismo circuito, sorteo (default_rng(1000 + sorteo)), horizonte (mc.TSTOP), paso (5 us, gear) y fuente
(free_run) que mc_tolerancias_semilla3.py / ctrl_tolerancias_separadas.py. Ademas de la lectura original
(fase y amplitud del fasor a la frecuencia de la fuente sobre los ultimos 0,1 s, nodo de salida), mide
sobre la ventana final (ultimos 0,5 s) en cada tanque:
  f_cz   frecuencia por cruces por cero ascendentes con interpolacion lineal (sobre la senal sin media):
         numero de periodos / (ultimo cruce - primer cruce)  [metodo principal]
  f_fft  maximo del espectro con ventana de Hann, relleno x8 e interpolacion parabolica  [contraste]
  f_ph   f_fuente + pendiente de la fase del fasor deslizante (2 periodos) / 2 pi  [contraste]
  vpp, rms  amplitud real de la oscilacion en la ventana
  amp_f05   |fasor| a f_fuente sobre la ventana de 0,5 s
  mod_env   (max - min) / media del modulo del fasor deslizante de 2 periodos (batido si no hay enganche)

Uso: python3 ctrl_frecuencia_salida.py [--casos conjunto,soloC1,soloC5,soloR1] [--sorteos N]
     [--procesos P] [--salida DIR]
"""
import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mc_tolerancias_semilla3 as mc  # noqa: E402

nr = mc.nr
RAIZ = mc.RAIZ
VENTANA = 0.5
CASOS = {"conjunto": (0.01, 0.05), "soloC1": (0.0, 0.01), "soloC5": (0.0, 0.05), "soloR1": (0.01, 0.0)}


def f_cruces(v, t):
    v = v - v.mean()
    i = np.where((v[:-1] < 0) & (v[1:] >= 0))[0]
    if len(i) < 3:
        return float("nan")
    tz = t[i] - v[i] * (t[i + 1] - t[i]) / (v[i + 1] - v[i])
    return float((len(tz) - 1) / (tz[-1] - tz[0]))


def f_espectro(v, dt):
    v = (v - v.mean()) * np.hanning(len(v))
    n = 8 * len(v)
    S = np.abs(np.fft.rfft(v, n))
    k = int(np.argmax(S[1:])) + 1
    a, b, c = np.log(S[k - 1:k + 2] + 1e-300)
    d = 0.5 * (a - c) / (a - 2 * b + c)
    return float((k + d) / (n * dt))


def medidas(V, tg, fsrc, tstop):
    m = tg >= tstop - VENTANA
    dt = tg[1] - tg[0]
    n_win = int(round(2.0 / fsrc / dt))
    tc, Z = nr.demod(V[m], tg[m], fsrc, n_win)
    zf = nr.fasor_final(V, tg, fsrc, tstop - VENTANA)
    out = []
    for j in range(V.shape[1]):
        v, t = V[m, j], tg[m]
        ph = np.unwrap(np.angle(Z[:, j]))
        env = np.abs(Z[:, j])
        out.append({"f_cz": f_cruces(v, t), "f_fft": f_espectro(v, dt),
                    "f_ph": float(fsrc + np.polyfit(tc, ph, 1)[0] / (2 * np.pi)),
                    "vpp": float(v.max() - v.min()), "rms": float(np.std(v)),
                    "amp_f05": float(abs(zf[j])),
                    "mod_env": float((env.max() - env.min()) / max(env.mean(), 1e-12))})
    return out


def simular_medir(comps, fsrc):
    net, nodes, V, tg = nr.simular(comps, mc.TSTOP, method="gear", step="5u")
    A = nr.analizar(V, tg, fsrc, mc.TSTOP)
    return nodes, float(A["ph"][-1][-1]), float(A["amp_fin"][-1]), medidas(V, tg, fsrc, mc.TSTOP)


def _init(fsrc, asrc):
    mc.g.FSRC, mc.g.ASRC = fsrc, asrc


def tarea(arg):
    caso, sorteo = arg
    tol_r, tol_c = CASOS[caso] if caso != "nominal" else (0.0, 0.0)
    rng = np.random.default_rng(1000 + sorteo)
    factores, res = {}, []
    for x1, x2 in mc.PATRONES:
        comps = []
        for tipo, nombre, nodos, val in mc.componentes(x1, x2):
            if tipo in ("R", "C") and caso != "nominal":
                if nombre not in factores:  # mismo orden de consumo que mc.ejecutar_sorteo
                    tol = tol_r if tipo == "R" else tol_c
                    factores[nombre] = 1.0 + rng.uniform(-tol, tol)
                val = val * factores[nombre]
            comps.append((tipo, nombre, nodos, val))
        nodes, fase, amp, med = simular_medir(comps, mc.g.FSRC)
        bit = int(math.cos(fase) < 0)
        res.append({"x": [x1, x2], "fase": fase, "amp": amp, "bit": bit, "esperado": x1 ^ x2,
                    "ok": bit == (x1 ^ x2), "nodos": nodes, "medidas": med})
    return {"caso": caso, "sorteo": sorteo, "patrones": res}


def validar(fsrc):
    """Estimadores contra el tanque libre (3 s, mismo paso) y contra senales sinteticas."""
    import subprocess
    import tempfile
    g = mc.g
    net = f"""free
Cc h 0 {g.C}
Ll h 0 {g.L}
Rf q h {g.RF}
Ra q m {g.RA}
Rb m 0 {g.RB}
Bo q 0 V = {g.VMAX}*tanh({g.GAIN}*(V(h)-V(m))/{g.VMAX})
Cm m 0 100p
.ic v(h)=0.05 v(q)=0 v(m)=0
.options method=gear
.tran 5u {mc.TSTOP} uic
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
    tg = np.arange(0.0, mc.TSTOP, nr.DT)
    V = np.interp(tg, D[:, 0], D[:, 1])[:, None]
    libre = medidas(V, tg, fsrc, mc.TSTOP)[0]
    sint = []
    for df in (0.0, 0.5, 1.0, 5.0):
        for a2 in (0.0, 0.3):  # tono unico y tono mas un segundo tono a f_fuente (batido)
            f0 = fsrc + df
            v = np.sin(2 * np.pi * f0 * tg + 0.3) + a2 * np.sin(2 * np.pi * fsrc * tg)
            mm = medidas(v[:, None], tg, fsrc, mc.TSTOP)[0]
            sint.append({"f_real": f0, "a2": a2, **{k: mm[k] for k in ("f_cz", "f_fft", "f_ph", "mod_env")}})
    return {"tanque_libre_3s": libre, "fuente_free_run_0p3s": fsrc, "sinteticas": sint}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--casos", default="conjunto,soloC1,soloC5,soloR1")
    ap.add_argument("--sorteos", type=int, default=60)
    ap.add_argument("--procesos", type=int, default=24)
    ap.add_argument("--salida", default=os.path.join(RAIZ, "experimentos", "resultados", "CTRL_FRECUENCIA_SALIDA"))
    a = ap.parse_args()
    t0 = time.time()
    fsrc, asrc = mc.g.free_run()
    _init(fsrc, asrc)
    print(f"fuente {fsrc:.4f} Hz {asrc:.3f} V", flush=True)
    os.makedirs(a.salida, exist_ok=True)
    val = validar(fsrc)
    json.dump(val, open(os.path.join(a.salida, "validacion.json"), "w"), indent=1)
    print("validacion:", val["tanque_libre_3s"], flush=True)
    tareas = [("nominal", 0)] + [(c, s) for c in a.casos.split(",") for s in range(a.sorteos)]
    res = {}
    with ProcessPoolExecutor(max_workers=a.procesos, initializer=_init, initargs=(fsrc, asrc)) as ex:
        for r in ex.map(tarea, tareas, chunksize=1):
            res.setdefault(r["caso"], []).append(r)
            print(f"{time.time() - t0:8.0f} s  {r['caso']} {r['sorteo']}", flush=True)
            for caso, lst in res.items():
                json.dump({"caso": caso, "tol": CASOS.get(caso, (0, 0)), "fuente_hz": fsrc, "amp_fuente_V": asrc,
                           "tstop_s": mc.TSTOP, "paso": "5u", "ventana_s": VENTANA, "resultados": lst},
                          open(os.path.join(a.salida, f"{caso}.json"), "w"), indent=1)
    print(f"total {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
