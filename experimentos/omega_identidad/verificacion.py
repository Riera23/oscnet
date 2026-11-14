"""Verificacion numerica de la identidad de EP con frecuencias omega fijas.

Modelo: E(theta;W) = -sum_e K_e cos(th_a - th_b) - sum_i b_i cos th_i, con entradas
fijas (ancla) y nodos libres (ocultos y salidas). F_omega = E - omega . theta.
Equilibrio nudged: grad E - omega + beta * grad C = 0, C = sum_k (1 - cos(th_k - y_k)).
G_beta = (1/2beta)[dE/dW(th_beta) - dE/dW(th_-beta)]  vs  J'(W), J = C(th_0(W)).
Estimador de omega: Om_beta = (1/2beta)[th(-beta) - th(beta)]  vs  dJ/domega.
"""
import json
import sys
from pathlib import Path

import numpy as np
from sklearn.datasets import load_iris

SAL = Path(__file__).resolve().parent


class Red:
    def __init__(self, n_in, n_h, L, n_out):
        sizes = [n_in] + [n_h] * L + [n_out]
        ea, eb, capas, idx, prev = [], [], [], n_in, list(range(n_in))
        for l in range(1, len(sizes)):
            cur = list(range(idx, idx + sizes[l]))
            idx += sizes[l]
            for j in cur:
                for i in prev:
                    ea.append(i)
                    eb.append(j)
            capas.append(cur)
            prev = cur
        self.n_in, self.N, self.nf = n_in, idx, idx - n_in
        self.ea, self.eb = np.array(ea), np.array(eb)
        self.nE = len(ea)
        self.oi = np.array(capas[-1]) - n_in
        self.n_out = n_out
        # cota de bloqueo: |dE/dth_i| <= sum_j |K_ij| + |b_i| (necesaria para existir equilibrio)
        self.ii = np.arange(n_in, idx)

    def EH(self, x, p, th_in):
        K, b = p[:self.nE], p[self.nE:]
        th = np.concatenate([th_in, x])
        d = th[self.ea] - th[self.eb]
        s, c = np.sin(d), np.cos(d)
        g = np.zeros(self.N)
        np.add.at(g, self.ea, K * s)
        np.add.at(g, self.eb, -K * s)
        g[self.n_in:] += b * np.sin(x)
        H = np.zeros((self.N, self.N))
        np.add.at(H, (self.ea, self.ea), K * c)
        np.add.at(H, (self.eb, self.eb), K * c)
        np.add.at(H, (self.ea, self.eb), -K * c)
        np.add.at(H, (self.eb, self.ea), -K * c)
        H[self.ii, self.ii] += b * np.cos(x)
        return g[self.n_in:], H[self.n_in:, self.n_in:]

    def dWE(self, x, p, th_in):
        th = np.concatenate([th_in, x])
        d = th[self.ea] - th[self.eb]
        return np.concatenate([-np.cos(d), -np.cos(x)])

    def J(self, x, y):
        return float(np.sum(1 - np.cos(x[self.oi] - y)))

    def L(self, x, om, beta, p, th_in, y):
        g, H = self.EH(x, p, th_in)
        r = x[self.oi] - y
        gC = np.zeros(self.nf)
        gC[self.oi] = np.sin(r)
        HC = np.zeros((self.nf, self.nf))
        HC[self.oi, self.oi] = np.cos(r)
        return g - om + beta * gC, H + beta * HC


def newton(red, x, om, beta, p, th_in, y, tol=1e-13, maxit=100):
    for _ in range(maxit):
        g, H = red.L(x, om, beta, p, th_in, y)
        if np.linalg.norm(g) < tol:
            return x, True
        try:
            dx = np.linalg.solve(H, g)
        except np.linalg.LinAlgError:
            return x, False
        x = x - dx
        if not np.all(np.isfinite(x)):
            return x, False
    g, _ = red.L(x, om, beta, p, th_in, y)
    return x, bool(np.linalg.norm(g) < 1e-9)


def flujo(red, x, om, p, th_in, y, pasos=4000, dt=0.05):
    """Dinamica libre theta' = -grad F_omega (sin ruido), para el arranque."""
    for _ in range(pasos):
        g, _ = red.L(x, om, 0.0, p, th_in, y)
        x = x - dt * g
    return x


def equilibrio_libre(red, om, p, th_in, y):
    x = flujo(red, np.zeros(red.nf), om, p, th_in, y)
    x, ok = newton(red, x, om, 0.0, p, th_in, y)
    if not ok:
        return x, False, np.nan
    _, H = red.EH(x, p, th_in)
    lam = float(np.linalg.eigvalsh(H)[0])
    return x, lam > 1e-9, lam


def rel(a, b):
    return float(np.linalg.norm(a - b) / max(np.linalg.norm(b), 1e-300))


def combo(red, p, th_in, y, om, betas=(1e-3, 1e-4), hs=(1e-4, 1e-5, 1e-6), x0=None, exigir_estable=True):
    if x0 is None:
        x0, estable, lam = equilibrio_libre(red, om, p, th_in, y)
    else:
        estable, lam = True, np.nan
    if exigir_estable and not estable:
        return {"status": "sin_eq_estable"}
    out = {"status": "ok", "lam_min": lam, "n_params": len(p), "n_free": red.nf,
           "err_W": {}, "err_om": {}, "err_om_signo_opuesto": {}, "res_newton": {}}
    G, Om = {}, {}
    for b_ in betas:
        xp, okp = newton(red, x0, om, b_, p, th_in, y)
        xm, okm = newton(red, x0, om, -b_, p, th_in, y)
        if not (okp and okm):
            out["status"] = "newton_nudge_fallo"
            return out
        G[b_] = (red.dWE(xp, p, th_in) - red.dWE(xm, p, th_in)) / (2 * b_)
        Om[b_] = (xm - xp) / (2 * b_)                 # (1/2b)[th(-b) - th(b)]
        out["res_newton"][b_] = float(np.linalg.norm(red.L(xp, om, b_, p, th_in, y)[0]))

    def J_p(pp):
        x, ok = newton(red, x0, om, 0.0, pp, th_in, y)
        return red.J(x, y)

    def J_om(oo):
        x, ok = newton(red, x0, oo, 0.0, p, th_in, y)
        return red.J(x, y)

    for h in hs:
        gW = np.zeros(len(p))
        for k in range(len(p)):
            e = np.zeros(len(p)); e[k] = h
            gW[k] = (J_p(p + e) - J_p(p - e)) / (2 * h)
        gO = np.zeros(red.nf)
        for i in range(red.nf):
            e = np.zeros(red.nf); e[i] = h
            gO[i] = (J_om(om + e) - J_om(om - e)) / (2 * h)
        out.setdefault("normas_gradJ", {})[h] = [float(np.linalg.norm(gW)), float(np.linalg.norm(gO))]
        for b_ in betas:
            out["err_W"][f"{b_:g}|{h:g}"] = rel(G[b_], gW)
            out["err_om"][f"{b_:g}|{h:g}"] = rel(Om[b_], gO)
            out["err_om_signo_opuesto"][f"{b_:g}|{h:g}"] = rel(-Om[b_], gO)
    return out


def tareas_principales():
    iris = load_iris()
    Xi = (iris.data - iris.data.min(0)) / (iris.data.max(0) - iris.data.min(0))
    Xi = np.pi * Xi
    yi = iris.target
    Xx = np.pi * np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
    yx = np.array([0, 1, 1, 0])
    datos = {"xor": (Xx, yx, 2, 1, lambda y: np.pi * y.astype(float)),
             "iris": (Xi, yi, 4, 3, None)}
    return datos


def target(nombre, y, n_out):
    if n_out == 1:
        return (np.pi * y).astype(float)
    return y


def grilla():
    datos = tareas_principales()
    filas = []
    for ds, (X, yc, n_in, n_out, _) in datos.items():
        for L in (1, 2):
            for nh in (1, 2, 3):
                for ws in (0, 1):
                    rng = np.random.default_rng(10000 * (ds == "iris") + 100 * L + 10 * nh + ws)
                    red = Red(n_in, nh, L, n_out)
                    p = np.concatenate([rng.normal(0, 1, red.nE), rng.normal(0, 0.5, red.nf)])
                    nm = 4 if ds == "xor" else 3
                    idxs = rng.choice(len(X), size=nm, replace=False)
                    for sg in (0.05, 0.2, 0.5):
                        for si in idxs:
                            th_in = X[si]
                            yy = target(ds, np.array([yc[si]]), n_out)
                            y = np.atleast_1d(yy) if n_out == 1 else np.pi * np.ones(n_out)
                            if n_out > 1:
                                y = np.pi * np.ones(n_out); y[yc[si]] = 0.0
                            om = sg * rng.normal(size=red.nf)
                            R = np.array([np.sum(np.abs(p[:red.nE][(red.eb == i) | (red.ea == i)]))
                                          + abs(p[red.nE + i - n_in]) for i in range(n_in, red.N)])
                            r = combo(red, p, th_in, y, om)
                            r.update({"dataset": ds, "L": L, "n_h": nh, "wseed": ws, "sigma": sg,
                                      "sample": int(si), "bloqueo_violado": bool(np.any(np.abs(om) > R)),
                                      "max_ratio_om_R": float(np.max(np.abs(om) / R))})
                            filas.append(r)
                            print(ds, L, nh, ws, sg, si, r["status"], flush=True)
    return filas


def resumen(filas):
    ok = [f for f in filas if f["status"] == "ok"]
    res = {"n_total": len(filas), "n_ok": len(ok),
           "conteo_status": {s: sum(f["status"] == s for f in filas) for s in set(f["status"] for f in filas)}}
    claves = ["0.001|0.0001", "0.001|1e-05", "0.0001|0.0001", "0.0001|1e-05", "0.0001|1e-06"]
    for k in claves:
        ew = np.array([f["err_W"][k] for f in ok if k in f["err_W"]])
        eo = np.array([f["err_om"][k] for f in ok if k in f["err_om"]])
        eoo = np.array([f["err_om_signo_opuesto"][k] for f in ok if k in f["err_om_signo_opuesto"]])
        res[k] = {"W_media": float(ew.mean()), "W_max": float(ew.max()),
                  "om_media": float(eo.mean()), "om_max": float(eo.max()),
                  "om_signo_opuesto_media": float(eoo.mean())}
    res["lam_min_min"] = float(min(f["lam_min"] for f in ok))
    res["por_sigma"] = {}
    for sg in (0.05, 0.2, 0.5):
        sub = [f for f in ok if f["sigma"] == sg]
        res["por_sigma"][str(sg)] = {"n": len(sub),
                                     "W_max_b1e-4_h1e-5": max(f["err_W"]["0.0001|1e-05"] for f in sub) if sub else None,
                                     "n_sin_eq": sum(1 for f in filas if f["sigma"] == sg and f["status"] != "ok")}
    res["bloqueo_violado_y_sin_eq"] = [sum(1 for f in filas if f["bloqueo_violado"] and f["status"] != "ok"),
                                       sum(1 for f in filas if f["bloqueo_violado"])]
    return res


if __name__ == "__main__":
    if sys.argv[1:] == ["grilla"]:
        filas = grilla()
        (SAL / "resultados_grilla.json").write_text(json.dumps({"filas": filas}, indent=1, default=str))
        print(json.dumps(resumen(filas), indent=1))
