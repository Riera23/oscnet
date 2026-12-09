"""Diagnosticos de EP sobre las redes de Iris entrenadas (E03_iris_protocolo_T60, 30 semillas).

1. Hessiana: autovalor maximo del jacobiano de la dinamica libre (la hessiana de la energia es su
   opuesto) en el equilibrio libre de cada muestra. La condicion (A) pide que sea negativo.
2. Gradiente: estimador simetrico de EP frente al gradiente exacto de la perdida, por diferencias
   centrales a traves de la relajacion libre, para varios valores de beta.
Uso: .venv/bin/python experimentos/ep_diagnosticos.py
Salida: experimentos/resultados/EP_DIAGNOSTICOS/resumen.json
"""
import json
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
RES = RAIZ / "experimentos" / "resultados"
for p in ("experimentos", "benchmarks", "src"):
    sys.path.insert(0, str(RAIZ / p))
import worker  # noqa: E402
import ep_generico as eg  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

CLAVES = ("W_ih", "W_io", "W_ho", "b_h", "b_o")
CFG = dict(dataset="iris", particion="semilla", normalizacion="todas", test=38 / 150)
T, K, N_H = 60.0, 3, 1


def cargar_pesos(s):
    Z = np.load(RES / "E03_iris_protocolo_T60" / f"iris_proto60_s{s}" / "pesos_final.npz")
    P = {k: Z[k].copy() for k in Z.files}
    return P


def libre(X, P):
    h0, o0 = worker.inicio_hardware(X, P)
    z = np.zeros((len(X), K))
    return eg.relax_nudge(X, P, K, h0, o0, z, z, 0.0, T), (h0, o0)


def lmax_jacobiano(X, P, th_h, th_o):
    Kk, lay = gep.build_augmented_K(P, X.shape[1], N_H, K, beta=0.0)
    _, _, h0, _, _, N = lay
    B = len(X)
    th_all = np.concatenate([np.zeros((B, 1)), X, th_h, th_o], axis=1)
    free = np.arange(h0, N)
    C = np.cos(th_all[:, None, :] - th_all[:, free][:, :, None])
    M = Kk[free][None, :, :] * C
    Dg = M.sum(axis=2)
    J = M[:, :, free] - np.einsum("bi,ik->bik", Dg, np.eye(len(free)))
    return np.linalg.eigvalsh(J).max(axis=1)


def perdida(X, Y, P, ini):
    h0, o0 = ini
    z = np.zeros((len(X), K))
    _, to = eg.relax_nudge(X, P, K, h0, o0, z, z, 0.0, T)
    return float(np.mean(np.sum(1 - np.cos(to - Y), axis=1)))


def vec(P):
    return np.concatenate([P[k].ravel() for k in CLAVES])


def grad_exacto(X, Y, P, ini, h=1e-4):
    g = []
    for k in CLAVES:
        for i in range(P[k].size):
            Pp = {a: b.copy() for a, b in P.items()}; Pm = {a: b.copy() for a, b in P.items()}
            Pp[k].flat[i] += h; Pm[k].flat[i] -= h
            g.append((perdida(X, Y, Pp, ini) - perdida(X, Y, Pm, ini)) / (2 * h))
    return np.array(g)


def grad_ep(X, y, Y, P, th_h, th_o, beta):
    W = np.ones((len(X), K))
    hp, op = eg.relax_nudge(X, P, K, th_h, th_o, Y, W, beta, T)
    hm, om = eg.relax_nudge(X, P, K, th_h, th_o, Y, W, -beta, T)
    P2 = {a: b.copy() for a, b in P.items()}
    gep.ep_update(X, hp, op, hm, om, P2, 1.0, beta, update_io=True)
    return -(vec(P2) - vec(P))


def main(semillas=range(30)):
    betas = [0.4, 0.2, 0.1, 0.05, 0.01]
    out = {"semillas": [], "betas": betas}
    for s in semillas:
        Xtr, ytr, Xte, yte = worker.cargar(CFG, s)
        P = cargar_pesos(s)
        Y = gep.target_phase(ytr, K)
        (th_h, th_o), ini = libre(Xtr, P)
        lm_tr = lmax_jacobiano(Xtr, P, th_h, th_o)
        (te_h, te_o), _ = libre(Xte, P)
        lm_te = lmax_jacobiano(Xte, P, te_h, te_o)
        # velocidad residual (convergencia del equilibrio libre)
        h2, o2 = eg.relax_nudge(Xtr, P, K, th_h, th_o, np.zeros((len(Xtr), K)), np.zeros((len(Xtr), K)), 0.0, eg.PASO)
        vel = np.abs(np.angle(np.exp(1j * (o2 - th_o)))).max(axis=1) / eg.PASO
        g = grad_exacto(Xtr, Y, P, ini)
        fila = {"semilla": s, "lmax_train": float(lm_tr.max()), "lmax_test": float(lm_te.max()),
                "frac_neg_train": float((lm_tr < -1e-6).mean()), "frac_neg_test": float((lm_te < -1e-6).mean()),
                "frac_conv": float((vel < 1e-3).mean()), "norma_grad": float(np.linalg.norm(g)), "ep": {}}
        for b in betas:
            ge = grad_ep(Xtr, ytr, Y, P, th_h, th_o, b)
            cs = float(ge @ g / (np.linalg.norm(ge) * np.linalg.norm(g)))
            fila["ep"][str(b)] = {"coseno": cs, "err_rel": float(np.linalg.norm(ge - g) / np.linalg.norm(g)),
                                  "razon": float(ge @ g / (g @ g))}
        out["semillas"].append(fila)
        print(s, round(fila["lmax_train"], 4), fila["frac_neg_train"], {b: round(v["coseno"], 4) for b, v in fila["ep"].items()}, flush=True)
    carpeta = RES / "EP_DIAGNOSTICOS"
    carpeta.mkdir(exist_ok=True)
    (carpeta / f"semillas_{semillas[0]}_{semillas[-1]}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    a, b = (int(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (0, 29)
    main(list(range(a, b + 1)))
