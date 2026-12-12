import numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from oscnet.experiments import general_ep as gep

X, y = load_iris(return_X_y=True)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=38, stratify=y, random_state=0)
lo, hi = Xtr.min(axis=0), Xtr.max(axis=0)
def fases(A): return np.pi * np.clip((A - lo) / (hi - lo), 0, 1)

P = gep.init_params(n_in=4, n_h=1, n_out=3, scale=0.7, seed=0)
for epoca in range(200):
    gep.train_epoch(fases(Xtr), ytr, P, n_h=1, n_out=3, eta=1.5, beta=0.4,
                    t_free=(0, 60), t_nudge=(0, 30), steps_free=450, steps_nudge=225)
exactitud, *_ = gep.evaluate(fases(Xte), yte, P, n_h=1, n_out=3, t_span=(0, 60), n_steps=450)
print(f"exactitud de prueba: {exactitud:.3f}")
