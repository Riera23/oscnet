"""Validacion de XOR en el sustrato RLC (Kuramoto puro, alpha=0, n_h=1): 40 semillas, 250 epocas;
verificacion numerica de dE/dt <= 0 en la red elegida (mejor semilla) para los cuatro patrones;
y paisaje de energia de la semilla 10.

Uso: python -I rlc_validacion_xor.py
Salida: resultados/RLC_VALIDACION_XOR/resumen.json y paisaje_energia.npz
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import json
from pathlib import Path

import numpy as np
from oscnet.core.models import KuramotoModel
from oscnet.experiments import general_ep as gep

RAIZ = Path(__file__).resolve().parents[1]
SAL = RAIZ / "experimentos" / "resultados" / "RLC_VALIDACION_XOR"
SAL.mkdir(parents=True, exist_ok=True)

X_XOR = np.array([[0.0, 0.0], [0.0, np.pi], [np.pi, 0.0], [np.pi, np.pi]])
Y_XOR = np.array([0, 1, 1, 0])
EP_KW = dict(eta=0.6, beta=0.35, t_free=(0, 12), t_nudge=(0, 6), steps_free=80, steps_nudge=40)
N_SEMILLAS, EPOCAS, ESCALA = 40, 250, 0.9
modelo = KuramotoModel(alpha=0.0)


def entrenar(seed, n_h=1, epochs=EPOCAS):
    P = gep.init_params(2, n_h, 1, seed=seed, scale=ESCALA)
    acc = cost = 0.0
    for _ in range(epochs):
        acc, cost = gep.train_epoch(X_XOR, Y_XOR, P, n_h, 1, model=modelo, **EP_KW)
    return P, float(acc), float(cost)


redes = [entrenar(s) for s in range(N_SEMILLAS)]
accs = np.array([r[1] for r in redes])
# criterio del cuaderno: se queda con la primera semilla de mayor exactitud (comparacion estricta)
mejor = int(np.argmax(accs))
P_best = redes[mejor][0]
vals, cnt = np.unique(accs, return_counts=True)

# dE/dt <= 0 en la red elegida, relajacion libre de 12 unidades en 120 pasos, los cuatro patrones
dE_pat = []
for k in range(4):
    th_in = X_XOR[k:k + 1]
    _, _, th, to = gep.relax(th_in, P_best, 1, 1, t_span=(0, 12), n_steps=120, model=modelo, record=True)
    E = np.array([float(gep.energy(th_in, th[t], to[t], P_best)[0]) for t in range(th.shape[0])])
    dE = np.diff(E)
    dE_pat.append(dict(patron=[int(k // 2), int(k % 2)], max_dE=float(dE.max()), todos_dE_menor_igual_1e9=bool(np.all(dE <= 1e-9)),
                       E_inicial=float(E[0]), E_final=float(E[-1])))

# paisaje de energia: semilla 10, 250 epocas
P_land, acc_land, _ = entrenar(10)
n_grid = 220
g = np.linspace(-np.pi, np.pi, n_grid)
TH_H, TH_O = np.meshgrid(g, g)
paisaje, Es = [], []
for k in range(4):
    th_in = np.broadcast_to(X_XOR[k], (n_grid * n_grid, 2))
    E = gep.energy(th_in, TH_H.reshape(-1, 1), TH_O.reshape(-1, 1), P_land).reshape(n_grid, n_grid)
    th_eq, to_eq = gep.relax(X_XOR[k:k + 1], P_land, 1, 1, t_span=(0, 12), n_steps=80, model=modelo)
    i, j = np.unravel_index(np.argmin(E), E.shape)
    paisaje.append(dict(patron=[int(k // 2), int(k % 2)], objetivo=int(Y_XOR[k]), equilibrio_libre=[float(th_eq[0, 0]), float(to_eq[0, 0])],
                        minimo_grilla=dict(theta_h=float(g[j]), theta_o=float(g[i]), E=float(E.min()))))
    Es.append(E)
np.savez_compressed(SAL / "paisaje_energia.npz", theta=g, E=np.array(Es))

res = dict(
    configuracion=dict(modelo="KuramotoModel(alpha=0)", n_h=1, semillas=list(range(N_SEMILLAS)), epocas=EPOCAS, escala_init=ESCALA, **{"EP_KW": {k: (list(v) if isinstance(v, tuple) else v) for k, v in EP_KW.items()}},
                       exactitud="de entrenamiento, ultima epoca, sobre los 4 patrones"),
    exactitud_por_semilla=accs.tolist(),
    n_con_exactitud_1=int(np.sum(np.isclose(accs, 1.0))), n_semillas=N_SEMILLAS,
    media=float(accs.mean()), desvio_poblacional=float(accs.std()), desvio_muestral=float(accs.std(ddof=1)),
    mejor=float(accs.max()), semilla_elegida=mejor,
    valores_de_exactitud={f"{v:.2f}": int(c) for v, c in zip(vals, cnt)},
    dE_dt_red_elegida=dE_pat,
    paisaje=dict(semilla=10, epocas=EPOCAS, exactitud_entrenamiento=acc_land, n_grilla=n_grid, por_patron=paisaje, archivo="paisaje_energia.npz"),
)
(SAL / "resumen.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print(json.dumps({k: res[k] for k in ("n_con_exactitud_1", "media", "desvio_poblacional", "desvio_muestral", "mejor", "semilla_elegida", "valores_de_exactitud")}, indent=1))
print([d["max_dE"] for d in dE_pat], acc_land)
