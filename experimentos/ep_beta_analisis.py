"""Analisis del control de EP con beta chico (EP_BETA_*), contra la referencia y contra MLP-top.
Escribe resultados/EP_BETA/resumen.json."""
import json
from pathlib import Path

import numpy as np
from scipy import stats

R = Path(__file__).resolve().parent / "resultados"
PROB = {"xor": ("E01_xor", "xor", 20, 0.35, None), "iris": ("E03_iris_protocolo_T60", "iris_proto60", 30, 0.4, (38, 112))}


def ic_t(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [float(x.mean() - h), float(x.mean() + h)]


def pareada(a, b, nt=None):
    d = np.asarray(a) - np.asarray(b)
    out = {"dif_media": float(d.mean()), "ic_t": ic_t(d), "mayor": int((d > 0).sum()), "igual": int((d == 0).sum()), "menor": int((d < 0).sum())}
    out["wilcoxon_p"] = float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    if nt:
        J = len(d); v = d.var(ddof=1); se = np.sqrt((1 / J + nt[0] / nt[1]) * v); q = stats.t.ppf(0.975, J - 1)
        out["ic_nb"] = [float(d.mean() - q * se), float(d.mean() + q * se)]
    return out


def main():
    res = {}
    for p, (exp, nom, n, b_ref, nt) in PROB.items():
        top = np.array([json.loads((R / "COMP_METODOS" / "final" / p / "mlp_top" / f"s{s}.json").read_text())["acc_prueba"] for s in range(n)])
        ref = np.array([json.loads((R / exp / f"{nom}_s{s}" / "final.json").read_text())["acc"] for s in range(n)])
        ref_tr = np.array([json.loads((R / exp / f"{nom}_s{s}" / "final.json").read_text())["acc_train_final"] for s in range(n)])
        res[p] = {"beta_referencia": b_ref, "referencia": {"media": float(ref.mean()), "ic_t": ic_t(ref), "perfectas": int((ref == 1).sum()), "acc_train": float(ref_tr.mean())},
                  "mlp_top": float(top.mean()), "betas": {}}
        for carp in sorted((R).glob(f"EP_BETA_{p}_*")):
            fs = [carp / f"{nom}_s{s}" / "final.json" for s in range(n)]
            if not all(f.exists() for f in fs):
                continue
            F = [json.loads(f.read_text()) for f in fs]
            b = F[0]["beta"]; a = np.array([f["acc"] for f in F]); tr = np.array([f["acc_train_final"] for f in F])
            res[p]["betas"][str(b)] = {"media": float(a.mean()), "ic_t": ic_t(a), "perfectas": int((a == 1).sum()), "acc_train": float(tr.mean()),
                                       "menos_referencia": pareada(a, ref, nt), "mlp_top_menos": pareada(top, a, nt)}
    out = R / "EP_BETA"; out.mkdir(exist_ok=True)
    (out / "resumen.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
