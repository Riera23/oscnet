"""Analisis del control de EP con cinco veces mas epocas (EP_LARGO_*), contra la corrida de referencia
y contra MLP-top. Escribe resultados/EP_LARGO/resumen.json."""
import json
import statistics as st
from pathlib import Path

import numpy as np
from scipy import stats

R = Path(__file__).resolve().parent / "resultados"
PROB = {"xor": ("E01_xor", "xor", 20, 250), "iris": ("E03_iris_protocolo_T60", "iris_proto60", 30, 200),
        "mnist5": ("E04_mnist5_protocolo", "mnist5_proto", 30, 200)}


def curva(d):
    return [json.loads(l) for l in (d / "resumen.jsonl").read_text().splitlines() if l]


def ic_t(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return [float(x.mean() - h), float(x.mean() + h)]


def pareada(a, b):
    d = np.asarray(a) - np.asarray(b)
    out = {"dif_media": float(d.mean()), "ic_t": ic_t(d), "mayor": int((d > 0).sum()), "igual": int((d == 0).sum()),
           "menor": int((d < 0).sum())}
    out["wilcoxon_p"] = float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0
    return out


def main():
    res = {}
    for p, (exp, nom, n, ep_ref) in PROB.items():
        carp = R / f"EP_LARGO_{p}"
        semillas = [s for s in range(n) if (carp / f"{nom}_s{s}" / "final.json").exists()]
        if not semillas:
            continue
        ref, lar, top, tr_ref, tr_lar, c_ref, c_lar = [], [], [], [], [], [], []
        ep_largo = None
        puntos = {}
        for s in semillas:
            fr = json.loads((R / exp / f"{nom}_s{s}" / "final.json").read_text())
            fl = json.loads((carp / f"{nom}_s{s}" / "final.json").read_text())
            ep_largo = fl["epocas"]
            ref.append(fr["acc"]); lar.append(fl["acc"])
            tr_ref.append(fr["acc_train_final"]); tr_lar.append(fl["acc_train_final"])
            c_ref.append(fr["costo_final"]); c_lar.append(fl["costo_final"])
            top.append(json.loads((R / "COMP_METODOS" / "final" / p / "mlp_top" / f"s{s}.json").read_text())["acc_prueba"])
            cv = curva(carp / f"{nom}_s{s}")
            for e in sorted({ep_ref, ep_largo // 2, ep_largo}):
                puntos.setdefault(e, []).append(cv[e - 1]["acc_train"])
        res[p] = {"n_semillas": len(semillas), "epocas_referencia": ep_ref, "epocas_largo": ep_largo,
                  "acc_prueba_referencia": {"media": float(np.mean(ref)), "ic_t": ic_t(ref), "perfectas": int(sum(x == 1 for x in ref))},
                  "acc_prueba_largo": {"media": float(np.mean(lar)), "ic_t": ic_t(lar), "perfectas": int(sum(x == 1 for x in lar))},
                  "acc_prueba_mlp_top": {"media": float(np.mean(top))},
                  "acc_train_final_referencia": float(np.mean(tr_ref)), "acc_train_final_largo": float(np.mean(tr_lar)),
                  "costo_final_referencia": float(np.mean(c_ref)), "costo_final_largo": float(np.mean(c_lar)),
                  "acc_train_por_epoca_media": {str(e): float(np.mean(v)) for e, v in puntos.items()},
                  "largo_menos_referencia": pareada(lar, ref), "mlp_top_menos_largo": pareada(top, lar),
                  "acc_prueba_largo_por_semilla": lar, "acc_prueba_referencia_por_semilla": ref}
    (R / "EP_LARGO").mkdir(exist_ok=True)
    (R / "EP_LARGO" / "resumen.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(json.dumps({p: {k: v for k, v in r.items() if "por_semilla" not in k} for p, r in res.items()}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
