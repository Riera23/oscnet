"""Casos de fallo: clasificacion de equilibrios de la grilla, pliegue (silla-nodo) y sillas."""
import json
import numpy as np
import verificacion as v

def clasificar(red, om, p, th_in, y):
    x = v.flujo(red, np.zeros(red.nf), om, p, th_in, y)
    x, ok = v.newton(red, x, om, 0.0, p, th_in, y)
    if not ok:
        return "sin_convergencia", None, None
    _, H = red.EH(x, p, th_in)
    lam = np.linalg.eigvalsh(H)
    if lam[0] > 1e-9:
        return "estable", float(lam[0]), x
    if abs(lam[0]) < 1e-9 or np.any(np.abs(lam) < 1e-9):
        return "degenerado", float(lam[0]), x
    return "silla_convergida", float(lam[0]), x

def error_identidad(red, x0, om, p, th_in, y, beta=1e-4, h=1e-5):
    f = v.combo.__globals__  # reutiliza combo con x0 forzado
    out = v.combo(red, p, th_in, y, om, betas=(beta,), hs=(h,), x0=x0, exigir_estable=False)
    if out["status"] != "ok":
        return out["status"], None, None
    k = f"{beta:g}|{h:g}"
    return "ok", out["err_W"][k], out["err_om"][k]

# ---- A: clasificacion de los 252 casos de la grilla (mismos RNG que verificacion.grilla)
def grilla_clas():
    datos = v.tareas_principales()
    cont, sillas = {}, []
    for ds, (X, yc, n_in, n_out, _) in datos.items():
        for L in (1, 2):
            for nh in (1, 2, 3):
                for ws in (0, 1):
                    rng = np.random.default_rng(10000 * (ds == "iris") + 100 * L + 10 * nh + ws)
                    red = v.Red(n_in, nh, L, n_out)
                    p = np.concatenate([rng.normal(0, 1, red.nE), rng.normal(0, 0.5, red.nf)])
                    nm = 4 if ds == "xor" else 3
                    idxs = rng.choice(len(X), size=nm, replace=False)
                    for sg in (0.05, 0.2, 0.5):
                        for si in idxs:
                            th_in = X[si]
                            if n_out == 1:
                                y = np.array([np.pi * yc[si]], dtype=float)
                            else:
                                y = np.pi * np.ones(n_out); y[yc[si]] = 0.0
                            om = sg * rng.normal(size=red.nf)
                            c, lam, x = clasificar(red, om, p, th_in, y)
                            cont[c] = cont.get(c, 0) + 1
                            if c == "silla_convergida":
                                st, eW, eO = error_identidad(red, x, om, p, th_in, y, beta=1e-4, h=1e-5)
                                sillas.append({"ds": ds, "L": L, "nh": nh, "sigma": sg, "lam_min": lam, "err_W": eW, "err_om": eO, "st": st})
    return cont, sillas

# ---- B: pliegue a lo largo de una direccion de omega fija
def pliegue(red, p, th_in, y, u):
    def estable(s):
        x = v.flujo(red, np.zeros(red.nf), s * u, p, th_in, y, pasos=20000, dt=0.05)
        x, ok = v.newton(red, x, s * u, 0.0, p, th_in, y)
        if not ok:
            return False, None
        _, H = red.EH(x, p, th_in)
        return bool(np.linalg.eigvalsh(H)[0] > 1e-9), x
    grid = np.arange(0, 3.0001, 0.02)
    last_ok = None
    for s in grid:
        ok, _ = estable(s)
        if ok:
            last_ok = s
        elif last_ok is not None:
            break
    if last_ok is None:
        return None
    a, b = last_ok, last_ok + 0.02
    for _ in range(50):
        m = 0.5 * (a + b)
        ok, _ = estable(m)
        a, b = (m, b) if ok else (a, m)
    sstar = a
    filas = []
    for dl in (1e-1, 1e-2, 1e-3, 1e-4):
        s = sstar * (1 - dl)
        ok, x = estable(s)
        if not ok:
            continue
        _, H = red.EH(x, p, th_in)
        lam = float(np.linalg.eigvalsh(H)[0])
        st, eW, eO = error_identidad(red, x, s * u, p, th_in, y, beta=1e-4, h=1e-6)
        filas.append({"delta_rel": dl, "lam_min": lam, "st": st, "err_W": eW, "err_om": eO})
    return {"s_star": float(sstar), "filas": filas}

# ---- C: sillas aleatorias en una red fija
def sillas_aleatorias(red, p, th_in, y, om, n=300, seed=0):
    rng = np.random.default_rng(seed)
    encontrados = []
    for _ in range(n):
        x, ok = v.newton(red, rng.uniform(-np.pi, np.pi, red.nf), om, 0.0, p, th_in, y)
        if not ok:
            continue
        _, H = red.EH(x, p, th_in)
        lam = np.linalg.eigvalsh(H)
        if lam[0] <= 1e-9 and lam[-1] > 0 and np.all(np.abs(lam) > 1e-6):
            if not any(np.linalg.norm(x - e[0]) < 1e-6 for e in encontrados):
                encontrados.append((x, lam))
    res = []
    for x, lam in encontrados:
        st, eW, eO = error_identidad(red, x, om, p, th_in, y, beta=1e-4, h=1e-5)
        res.append({"lam": lam.tolist(), "st": st, "err_W": eW, "err_om": eO})
    return res

if __name__ == "__main__":
    cont, sillas = grilla_clas()
    print("clasificacion grilla:", cont)
    errs = [s["err_W"] for s in sillas if s["err_W"] is not None]
    print("sillas convergidas en grilla:", len(sillas), "err_W medio", np.mean(errs) if errs else None, "max", np.max(errs) if errs else None)
    print("sillas err_om max", max([s["err_om"] for s in sillas if s["err_om"] is not None] or [np.nan]))

    rng = np.random.default_rng(7)
    red = v.Red(2, 2, 1, 1)
    p = np.concatenate([rng.normal(0, 1, red.nE), rng.normal(0, 0.5, red.nf)])
    th_in = np.pi * np.array([0.0, 1.0]); y = np.array([np.pi])
    u = rng.normal(size=red.nf); u /= np.linalg.norm(u)
    pl = pliegue(red, p, th_in, y, u)
    print("pliegue:", json.dumps(pl, indent=1))

    om = 0.5 * rng.normal(size=red.nf)
    sr = sillas_aleatorias(red, p, th_in, y, om)
    print("sillas aleatorias (XOR 1H nh=2, sigma 0.5):", len(sr))
    for r in sr:
        print(r)
    json.dump({"clasificacion": cont, "sillas_grilla": sillas, "pliegue": pl, "sillas_aleatorias": sr},
              open(v.SAL / "resultados_fallos.json", "w"), indent=1, default=float)
