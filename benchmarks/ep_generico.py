"""EP de lote completo con dimensiones arbitrarias (entradas, ocultas, salidas).

Misma regla y mismo integrador que la libreria y que _temp_costo_balanceado (validado
contra gep.relax con diferencias de 1e-15). Permite escalar clases, entradas y ocultas.

Uso: python ep_generico.py <K_clases> <n_pca> <n_ocultas> <T> <epocas> <seed>
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pareto_densidad_exactitud import load_mnist  # noqa: E402
from oscnet.core.integrators import rk4_step  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

PASO = float(os.environ.get("OSC_PASO", 20.0 / 150.0))
ETA, BETA = 1.2, 0.3


def relax_nudge(X, P, n_out, theta_h0, theta_o0, Yobj, Wm, beta, T):
    n_h = theta_h0.shape[1]
    B = X.shape[0]
    K, layout = gep.build_augmented_K(P, X.shape[1], n_h, n_out, beta=0.0)
    _, _, h0, _, _, _ = layout
    n = int(round(T / PASO))
    h = T / n

    def f(x):
        th_all = np.concatenate([np.zeros((B, 1)), X, x], axis=1)
        s, c = np.sin(th_all), np.cos(th_all)
        A = s @ K.T
        Bc = c @ K.T
        dx = c[:, h0:] * A[:, h0:] - s[:, h0:] * Bc[:, h0:]
        dx[:, n_h:] += -beta * Wm * np.sin(x[:, n_h:] - Yobj)
        return dx

    x = np.concatenate([theta_h0, theta_o0], axis=1)
    for _ in range(n):
        x = rk4_step(f, x, h)
    return x[:, :n_h], x[:, n_h:]


def libre(X, P, n_h, n_out, T):
    Y = np.zeros((len(X), n_out))
    return relax_nudge(X, P, n_out, np.full((len(X), n_h), 0.1), np.full((len(X), n_out), -0.1),
                       Y, np.zeros((len(X), n_out)), 0.0, T)


def rigidez(X, P, n_h, n_out, estado=None):
    th_h, th_o = libre(X, P, n_h, n_out, 60.0) if estado is None else estado
    K, layout = gep.build_augmented_K(P, X.shape[1], n_h, n_out, beta=0.0)
    _, _, h0, _, _, N = layout
    B = X.shape[0]
    th_all = np.concatenate([np.zeros((B, 1)), X, th_h, th_o], axis=1)
    free = np.arange(h0, N)
    C = np.cos(th_all[:, None, :] - th_all[:, free][:, :, None])
    M = K[free][None, :, :] * C
    Dg = M.sum(axis=2)
    J = M[:, :, free] - np.einsum("bi,ik->bik", Dg, np.eye(len(free)))
    return float(np.abs(np.linalg.eigvalsh(J)).max())


def epoca(X, y, P, n_h, n_out, T, eta=ETA, beta=BETA, masks=None):
    masks = masks or {}
    Y = gep.target_phase(y, n_out)
    W = np.ones_like(Y)
    if os.environ.get("OSC_BAL") == "1":
        W = np.full_like(Y, 1.0 / (n_out - 1))
        W[np.arange(len(y)), y] = 1.0
    th0, to0 = libre(X, P, n_h, n_out, T)
    thp, top = relax_nudge(X, P, n_out, th0, to0, Y, W, beta, T)
    thm, tom = relax_nudge(X, P, n_out, th0, to0, Y, W, -beta, T)
    gep.ep_update(X, thp, top, thm, tom, P, eta, beta, update_io=True, update_hh=True, update_oo=True, **masks)
    cost = float(np.mean(np.sum(1 - np.cos(to0 - Y), axis=1)))
    acc = float((gep.decode(to0) == y).mean())
    return cost, acc


def diagnostico(X, y, P, n_h, n_out, T):
    th, to = libre(X, P, n_h, n_out, T)
    th2, to2 = relax_nudge(X, P, n_out, th, to, np.zeros_like(to), np.zeros_like(to), 0.0, PASO)
    vel = np.abs(np.angle(np.exp(1j * (to2 - to)))).max(axis=1) / PASO
    C = np.cos(to)
    return {"acc": float((gep.decode(to) == y).mean()), "frac_conv": float((vel < 1e-3).mean()),
            "cos_media": float(C.mean()), "b_o": float(P["b_o"].mean()),
            "W_ih_abs": float(np.abs(P["W_ih"]).mean()), "W_ho_abs": float(np.abs(P["W_ho"]).mean())}


def mascaras_capas(n_in, n_out, L, w):
    n_h = L * w
    capa = np.arange(n_h) // w
    mih = np.zeros((n_in, n_h), dtype=bool)
    mih[:, capa == 0] = True
    mho = np.zeros((n_h, n_out), dtype=bool)
    mho[capa == L - 1, :] = True
    mhh = np.abs(capa[:, None] - capa[None, :]) == 1
    return {"mask_ih": mih, "mask_ho": mho, "mask_hh": mhh}


def main():
    global PASO
    K, npca, n_h, T, epochs, seed = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]),
                                     float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
    eta = float(sys.argv[7]) if len(sys.argv) > 7 else ETA
    beta = float(sys.argv[8]) if len(sys.argv) > 8 else BETA
    L = int(sys.argv[9]) if len(sys.argv) > 9 else 1
    masks = mascaras_capas(npca, K, L, n_h // L) if L > 1 else {}
    if L > 1:
        n_h = L * (n_h // L)
    sufijo = "_fanin" if len(sys.argv) > 10 and sys.argv[10] == "fanin" else ""
    sufijo_n = f"_n{sys.argv[11]}" if len(sys.argv) > 11 else ""
    sufijo_b = ("_bal" if os.environ.get("OSC_BAL") == "1" else "") + ("_quad" if os.environ.get("OSC_QUAD") == "1" else "")
    sufijo_h = sufijo_b + ("_adapt" if os.environ.get("OSC_ADAPT") == "1" else "")
    sufijo_h = sufijo_h if sufijo_h else (f"_paso{PASO:g}" if PASO != 20.0 / 150.0 else "")
    out = Path(__file__).resolve().parent / "diagnosticos" / f"prof{sufijo}{sufijo_h}_K{K}_in{npca}_h{n_h}_L{L}_T{T:g}_eta{eta:g}_beta{beta:g}{sufijo_n}_s{seed}"
    out.mkdir(parents=True, exist_ok=True)
    n_clase = int(sys.argv[11]) if len(sys.argv) > 11 else 300
    data = load_mnist(K, n_clase, test_size=0.3, n_components=npca)
    Xtr, ytr, Xte, yte = data["Xtr"], data["ytr"], data["Xte"], data["yte"]
    if os.environ.get("OSC_QUAD") == "1":
        Xtr = np.concatenate([Xtr, np.mod(Xtr + np.pi / 2, 2 * np.pi)], axis=1)
        Xte = np.concatenate([Xte, np.mod(Xte + np.pi / 2, 2 * np.pi)], axis=1)
        npca = Xtr.shape[1]
    escala_fan = len(sys.argv) > 10 and sys.argv[10] == "fanin"
    escala = 0.5 * np.sqrt(135.0 / (npca + n_h)) if escala_fan else 0.5
    P = gep.init_params(npca, n_h, K, seed=seed, scale=escala, use_io=True, use_hh=True, use_oo=True, **masks)
    log = out / "resumen.jsonl"
    log.write_text("")
    t0 = time.perf_counter()
    adaptivo = os.environ.get("OSC_ADAPT") == "1"
    hist_h = []
    for ep in range(1, epochs + 1):
        if adaptivo:
            idx = np.random.default_rng(ep).choice(len(Xtr), size=min(200, len(Xtr)), replace=False)
            lam = rigidez(Xtr[idx], P, n_h, K)
            PASO = min(20.0 / 150.0, 2.0 / lam)
            hist_h.append({"epoca": ep, "lambda_max": lam, "paso": PASO})
        cost, acc = epoca(Xtr, ytr, P, n_h, K, T, eta, beta, masks)
        rec = {"epoca": ep, "costo": cost, "acc_train": acc, "segundos": round(time.perf_counter() - t0, 1)}
        if adaptivo:
            rec["paso"] = PASO
            rec["lambda_max"] = hist_h[-1]["lambda_max"]
        if ep in (1, 5) or ep % 5 == 0:
            rec["test"] = diagnostico(Xte, yte, P, n_h, K, T)
        with log.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"epoca {ep}: costo={cost:.3f} acc_train={acc:.3f}"
              + (f" acc_test={rec['test']['acc']:.3f}" if "test" in rec else ""), flush=True)
    for k, m in masks.items():
        bloque = {"mask_ih": "W_ih", "mask_ho": "W_ho", "mask_hh": "W_hh"}[k]
        assert np.all(P[bloque][~m] == 0), f"{bloque} enmascarado no es cero"
    np.savez(out / "pesos_final.npz", **{k: P[k] for k in P})
    print("FIN", json.dumps(diagnostico(Xte, yte, P, n_h, K, T)), flush=True)


if __name__ == "__main__":
    main()
