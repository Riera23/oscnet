"""Control de convergencia en el paso de Iris: semillas 0..N-1, todas las muestras de prueba, arranque de hardware,
horizonte 0,8 s, fasor en [0,64; 0,8] s (igual que gen_falstad_iris.simulate). Configuraciones: trap 5u, trap 1u, gear 1u.
Uso: python3 experimentos/ctrl_iris_paso.py [--semillas 10] [--procs 16]
Salida: experimentos/resultados/NGSPICE_IRIS_30S_dt1us/{crudo.npz,resumen.json}
"""
import argparse, json, math, subprocess, sys, tempfile, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / p) for p in ("docs/spice", "experimentos", "benchmarks", "src")]
import gen_falstad as g, gen_falstad_iris as gfi, worker  # noqa
CARPETA = RAIZ / "experimentos/resultados/E03_iris_protocolo_T60"
SAL = RAIZ / "experimentos/resultados/NGSPICE_IRIS_30S_dt1us"
CONF = {"trap5": ("trap", "5u"), "trap1": ("trap", "1u"), "gear1": ("gear", "1u")}
TSTOP = 0.8


def simular(comps, init, metodo, paso, a0=float(__import__("os").environ.get("A0_INI", 0.05))):  # A0_INI=0: condiciones iniciales nulas
    lines = g.layout(comps)
    sp, _ = g.parse_to_spice(lines, TSTOP)
    w0 = 2 * math.pi * g.FSRC; k = 0
    for j, l in enumerate(sp):
        if l[0] == "L" and l[1].isdigit() and k < 4:
            sp[j] = l + f" ic={-g.C*a0*w0*math.cos(init[k]):.6g}"; k += 1
    nodes = [c.split()[1] for c in [l for l in sp if l[0] == "C" and l[1].isdigit()][:4]]
    vref = [l for l in sp if l.startswith("V")][0].split()[1]
    ic = " ".join(f"v({n})={a0*math.sin(init[j]):.6g}" for j, n in enumerate(nodes))
    opt = ".options method=gear\n" if metodo == "gear" else ""
    net = "\n".join(sp) + f"\n.ic {ic}\n{opt}.tran {paso} {TSTOP} uic\n.control\nrun\nwrdata o.txt v({vref}) " + " ".join(f"v({n})" for n in nodes) + "\nquit\n.endc\n.end\n"
    with tempfile.TemporaryDirectory() as d:
        open(f"{d}/n.cir", "w").write(net)
        subprocess.run(["ngspice", "-b", "n.cir"], cwd=d, capture_output=True)
        D = np.loadtxt(f"{d}/o.txt")
    t = D[:, 0]; tt = np.arange(TSTOP * 0.8, t[-1], 1 / (g.FSRC * 200)); w = np.exp(-2j * np.pi * g.FSRC * tt)
    z = np.array([np.sum(np.interp(tt, t, D[:, c]) * w) for c in (1, 3, 5, 7, 9)])
    return np.angle(z[1:] / z[0]), np.abs(z[1:]) / len(tt) * 2


def trabajo(a):
    s, i, conf, fsrc, asrc = a
    g.FSRC, g.ASRC = fsrc, asrc
    W = np.load(CARPETA / f"iris_proto60_s{s}/pesos_final.npz"); P = {k: W[k] for k in W.files}
    _, _, Xte, yte = worker.cargar_iris(38 / 150, seed=s)
    x = Xte[i]
    h0, o0 = worker.inicio_hardware(x[None, :], P)
    init = [h0[0, 0], o0[0, 0], o0[0, 1], o0[0, 2]]
    ph, amp = simular(gfi.components_iris(P, x), init, *CONF[conf])
    return s, i, conf, ph, amp


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--semillas", type=int, default=10); ap.add_argument("--procs", type=int, default=16)
    ap.add_argument("--confs", default="trap5,trap1,gear1"); ap.add_argument("--muestras", type=int, default=None)
    ap.add_argument("--fuente", default=None, help="fija la fuente por configuracion, p. ej. trap5=1005.43,trap1=1005.516 (Hz); 'auto' = frecuencia libre medida con el mismo metodo y paso")
    ap.add_argument("--salida", default=None, help="carpeta de salida")
    a = ap.parse_args()
    global SAL
    if a.salida: SAL = Path(a.salida)
    confs = a.confs.split(",")
    g.FSRC, g.ASRC = g.free_run()
    fs = {c: (g.FSRC, g.ASRC) for c in confs}
    if a.fuente == "auto":
        import ctrl_paso_resintonizado as cr
        fs = {c: cr.libre(*CONF[c]) for c in confs}
    elif a.fuente:
        fs = {k: (float(v), g.ASRC) for k, v in (kv.split("=") for kv in a.fuente.split(","))}
    print("f fuente por conf", fs, flush=True)
    jobs, nm = [], {}
    for s in range(a.semillas):
        _, _, Xte, yte = worker.cargar_iris(38 / 150, seed=s); nm[s] = len(yte) if a.muestras is None else a.muestras
        for i in range(nm[s]):
            for c in confs:
                jobs.append((s, i, c, *fs[c]))
    print("simulaciones", len(jobs), flush=True)
    t0 = time.time(); R = {}
    with ProcessPoolExecutor(a.procs) as ex:
        for n, (s, i, c, ph, amp) in enumerate(ex.map(trabajo, jobs, chunksize=1)):
            R[(s, i, c)] = (ph, amp)
            if n % 20 == 0: print(n, f"{time.time()-t0:.0f}s", flush=True)
    SAL.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(SAL / "crudo.npz", **{f"{c}_s{s}_{n}": np.array([R[(s, i, c)][k] for i in range(nm[s])]) for s in range(a.semillas) for c in confs for k, n in ((0, "fase"), (1, "amp"))})
    resumir(a.semillas, nm, confs, R, {c: fs[c][0] for c in confs})


def resumir(S, nm, confs, R, FS=None):
    from oscnet.experiments import general_ep as gep
    import ep_generico as eg
    out = {"fuente_hz": FS, "horizonte_s": TSTOP, "semillas": S, "muestras_por_semilla": nm, "umbral_amplitud_V": 1.0, "por_conf": {}, "por_semilla": {}}
    pc = {c: {"acc_circ": [], "acuerdo": [], "enganch": [], "n_eng": 0, "n": 0} for c in confs}
    acc_mod = []; dif = {}
    for s in range(S):
        fin = json.loads((CARPETA / f"iris_proto60_s{s}/final.json").read_text())
        W = np.load(CARPETA / f"iris_proto60_s{s}/pesos_final.npz"); P = {k: W[k] for k in W.files}
        _, _, Xte, yte = worker.cargar_iris(38 / 150, seed=s)
        eg.PASO = fin["paso_final"]
        h0, o0 = worker.inicio_hardware(Xte, P); z = np.zeros((len(Xte), 3))
        _, to = eg.relax_nudge(Xte, P, 3, h0, o0, z, z, 0.0, 60.0); pm = gep.decode(to)[:nm[s]]; yte = yte[:nm[s]]
        acc_mod.append(float((pm == yte).mean())); fila = {"acc_modelo": acc_mod[-1]}
        for c in confs:
            ph = np.array([R[(s, i, c)][0] for i in range(nm[s])])[:, 1:]; amp = np.array([R[(s, i, c)][1] for i in range(nm[s])])[:, 1:]
            cl = np.argmax(np.cos(ph), axis=1)
            pc[c]["acc_circ"].append(float((cl == yte).mean())); pc[c]["acuerdo"].append(float((cl == pm).mean()))
            e = amp > 1.0; pc[c]["enganch"].append(float(e.mean())); pc[c]["n_eng"] += int(e.sum()); pc[c]["n"] += e.size
            fila[c] = {"acc_circ": pc[c]["acc_circ"][-1], "acuerdo": pc[c]["acuerdo"][-1], "frac_enganchadas": float(e.mean()), "pred": cl.tolist()}
            dif.setdefault(c, []).append((ph, amp, cl))
        out["por_semilla"][s] = fila
    for c in confs:
        out["por_conf"][c] = {"acc_circuito_media": float(np.mean(pc[c]["acc_circ"])), "acuerdo_media": float(np.mean(pc[c]["acuerdo"])),
                              "frac_enganchadas": pc[c]["n_eng"] / pc[c]["n"], "n_enganchadas": pc[c]["n_eng"], "n_salidas": pc[c]["n"]}
    out["acc_modelo_media"] = float(np.mean(acc_mod))
    w = lambda x: np.angle(np.exp(1j * x))
    if "trap5" in confs:
        for c in confs:
            if c == "trap5": continue
            d = np.concatenate([np.abs(w(dif["trap5"][s][0] - dif[c][s][0])).ravel() for s in range(S)])
            dcl = np.mean(np.concatenate([dif["trap5"][s][2] != dif[c][s][2] for s in range(S)]))
            out[f"dif_fase_trap5_vs_{c}_rad"] = {"media": float(d.mean()), "maxima": float(d.max()), "mediana": float(np.median(d)), "frac_clases_distintas": float(dcl)}
    if "trap1" in confs and "gear1" in confs:
        d = np.concatenate([np.abs(w(dif["trap1"][s][0] - dif["gear1"][s][0])).ravel() for s in range(S)])
        out["dif_fase_trap1_vs_gear1_rad"] = {"media": float(d.mean()), "maxima": float(d.max())}
    (SAL / "resumen.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "por_semilla"}, indent=1))


if __name__ == "__main__":
    main()
