"""Entrena Iris (4-1-3) por EP con el arranque que realmente tiene el circuito.

Un tanque RLC que arranca con amplitud ~0 y esta acoplado a fuentes de entrada queda enganchado de inmediato a la
direccion del campo local: theta0_i = arg( b_i + sum_j K_ij e^{i theta_j} ), sumando solo los vecinos clampeados
(entradas y referencia); las aristas h-o recien actuan cuando los osciladores crecen. Es deterministico y es lo que
hace el hardware. (El entrenamiento original de general_ep arranca de theta_h=+0.1, theta_o=-0.1, que en el circuito
solo se logra apagando las fuentes durante el crecimiento.)

Uso:  PYTHONPATH=../../src python3 train_iris_hw.py
"""
import os, zipfile, numpy as np
from concurrent.futures import ProcessPoolExecutor
from oscnet.experiments import general_ep as gep
from oscnet.core.models import KuramotoModel

HERE = os.path.dirname(os.path.abspath(__file__))
M = KuramotoModel(alpha=0.0)

def load():
    z = zipfile.ZipFile(os.path.join(HERE, "..", "bibliografia", "iris.zip"))
    rows = [l.strip().split(",") for l in z.read("iris.data").decode().splitlines() if l.strip()]
    X = np.array([[float(v) for v in r[:4]] for r in rows]); names = sorted(set(r[4] for r in rows))
    y = np.array([names.index(r[4]) for r in rows]); th = np.pi*(X-X.min(0))/(X.max(0)-X.min(0))
    rng = np.random.default_rng(0); tr, te = [], []
    for c in range(3):
        idx = rng.permutation(np.where(y == c)[0]); k = int(round(0.75*len(idx))); tr += list(idx[:k]); te += list(idx[k:])
    return th[tr], y[tr], th[te], y[te]

def init_phases(theta_in, P):
    e = np.exp(1j*theta_in)
    h0 = np.angle(P["b_h"][None, :] + e @ P["W_ih"])
    o0 = np.angle(P["b_o"][None, :] + e @ P["W_io"])
    return h0, o0

KW = dict(eta=1.5, beta=0.4, t_free=(0, 10), t_nudge=(0, 5), steps_free=50, steps_nudge=25)

def epoch(X, y, P):
    Y = gep.target_phase(y, 3); h0, o0 = init_phases(X, P)
    h, o = gep.relax(X, P, 1, 3, t_span=KW["t_free"], n_steps=KW["steps_free"], theta_h0=h0, theta_o0=o0, model=M)
    hp, op = gep.relax(X, P, 1, 3, t_span=KW["t_nudge"], n_steps=KW["steps_nudge"], beta=KW["beta"], y=Y, theta_h0=h, theta_o0=o, model=M)
    hm, om = gep.relax(X, P, 1, 3, t_span=KW["t_nudge"], n_steps=KW["steps_nudge"], beta=-KW["beta"], y=Y, theta_h0=h, theta_o0=o, model=M)
    gep.ep_update(X, hp, op, hm, om, P, KW["eta"], KW["beta"], update_io=True, update_hh=False, update_oo=False,
                  mask_ih=None, mask_io=None, mask_ho=None, mask_hh=None, mask_oo=None)

def accuracy(X, y, P):
    h0, o0 = init_phases(X, P)
    h, o = gep.relax(X, P, 1, 3, t_span=(0, 10), n_steps=50, theta_h0=h0, theta_o0=o0, model=M)
    return float((gep.decode(o) == y).mean())

def run(seed):
    Xtr, ytr, Xte, yte = load()
    P = gep.init_params(4, 1, 3, scale=0.7, seed=seed)
    for _ in range(180): epoch(Xtr, ytr, P)
    return seed, accuracy(Xtr, ytr, P), accuracy(Xte, yte, P), P

if __name__ == "__main__":
    with ProcessPoolExecutor() as ex:
        res = list(ex.map(run, range(1, 13)))
    for s, a, b, _ in res: print(f"semilla {s}: train {a:.3f}  test {b:.3f}", flush=True)
    s, a, b, P = max(res, key=lambda r: r[1])          # se elige por exactitud de ENTRENAMIENTO (no de test)
    print(f"elegida: semilla {s}  train {a:.3f}  test {b:.3f}")
    for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o"): print(k, np.round(P[k], 3).tolist())
    Xtr, ytr, Xte, yte = load()
    np.savez(os.path.join(HERE, "iris_weights_hw.npz"), **{k: P[k] for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o")}, Xte=Xte, yte=yte, Xtr=Xtr, ytr=ytr)
