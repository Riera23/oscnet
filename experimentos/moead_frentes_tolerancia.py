"""Reanalisis de las tres busquedas MOEA/D de Iris (capacidad 3x3) sin correr nada nuevo.

1. Reconstruye cada frente con dominancia tolerante (tol = 1e-9): el archivo original
   comparaba objetivos con igualdad exacta de flotantes y conservaba pares que difieren
   en el ultimo bit (p. ej. validacion 0.9017857142857142 frente a ...143).
   El frente original contiene al tolerante: un punto descartado por dominancia exacta
   tambien esta dominado con tolerancia, de modo que basta filtrar el archivo final.
2. Recalcula el hipervolumen de cada frente (original y tolerante).
3. Compara candidatos y red plana con pruebas pareadas por semilla (mismas semillas
   0-19 y mismas particiones): diferencia media, intervalo t de 95 % y Wilcoxon.

Salida: resultados/MOEAD_FRENTES_TOL/resumen.json
"""
import json
from pathlib import Path

import numpy as np
from scipy import stats

from moead_capas import hipervolumen_3d

R = Path(__file__).parent / "resultados"
TOL = 1e-9
BUSQUEDAS = {0: "MOEAD_CAPAS_L3W3", 1: "MOEAD_CAPAS_L3W3_s1", 2: "MOEAD_CAPAS_L3W3_s2"}


def objetivos(p):
    return (p["f1_1_menos_acc"], p["f2_aristas"], p["f3_osciladores"])


def domina_tol(a, b, tol=TOL):
    return all(x <= y + tol for x, y in zip(a, b)) and any(x < y - tol for x, y in zip(a, b))


def iguales_tol(a, b, tol=TOL):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def frente_tolerante(puntos):
    nd = []
    for p in puntos:
        fp = objetivos(p)
        if any(domina_tol(objetivos(q), fp) for q in puntos):
            continue
        if any(iguales_tol(objetivos(q), fp) for q in nd):
            continue
        nd.append(p)
    return nd


def accs_por_semilla(d):
    out = {}
    for s in sorted(d.glob("s*")):
        f = json.loads((s / "final.json").read_text())
        out[int(f["seed"])] = f["acc"]
    return out


def pareada(a, b, nombre_a, nombre_b):
    semillas = sorted(set(a) & set(b))
    d = np.array([a[s] - b[s] for s in semillas])
    n = len(d)
    m, sd = d.mean(), d.std(ddof=1)
    h = stats.t.ppf(0.975, n - 1) * sd / np.sqrt(n)
    w = stats.wilcoxon(d) if np.any(d != 0) else None
    xa, xb = np.array([a[s] for s in semillas]), np.array([b[s] for s in semillas])
    welch = stats.ttest_ind(xa, xb, equal_var=False)
    sa2, sb2 = xa.var(ddof=1) / n, xb.var(ddof=1) / n
    gl = (sa2 + sb2) ** 2 / (sa2**2 / (n - 1) + sb2**2 / (n - 1))
    hw = stats.t.ppf(0.975, gl) * np.sqrt(sa2 + sb2)
    return {
        "a": nombre_a, "b": nombre_b, "n": n, "media_a": xa.mean(), "media_b": xb.mean(),
        "dif_media": m, "desvio_dif": sd, "ic95_t_pareado": [m - h, m + h],
        "semiancho_pareado": h,
        "wilcoxon_estadistico": None if w is None else float(w.statistic),
        "wilcoxon_p": None if w is None else float(w.pvalue),
        "semillas_a_mayor": int((d > 0).sum()), "semillas_empate": int((d == 0).sum()),
        "semillas_b_mayor": int((d < 0).sum()),
        "welch_ic95_anterior": [m - hw, m + hw], "welch_p": float(welch.pvalue),
    }


def main():
    res = {"tolerancia": TOL, "busquedas": {}, "comparaciones": []}
    for sem, carpeta in BUSQUEDAS.items():
        f = json.loads((R / carpeta / "frente.json").read_text())
        orig = f["frente"]
        tol = frente_tolerante(orig)
        quitados = [p for p in orig if p not in tol]
        res["busquedas"][sem] = {
            "carpeta": carpeta,
            "tam_frente_original": len(orig), "tam_frente_tolerante": len(tol),
            "hv_registrado_final": f["hipervolumen"][-1],
            "hv_original_recalc": hipervolumen_3d([objetivos(p) for p in orig]),
            "hv_tolerante": hipervolumen_3d([objetivos(p) for p in tol]),
            "quitados": quitados,
            "frente_tolerante": sorted(tol, key=lambda p: (p["aristas"], -p["acc_validacion"])),
        }
    plana = {s: v for s, v in accs_por_semilla_plana().items() if s < 20}
    c = {
        "elegido_s0_14ar": accs_por_semilla(R / "REEVAL_3x3/arq10/arq10"),
        "s1_12ar": accs_por_semilla(R / "REEVAL_BASE_S1/arq06"),
        "s1_18ar": accs_por_semilla(R / "REEVAL_BASE_S1/arq09"),
        "s2_15ar": accs_por_semilla(R / "REEVAL_BASE_S2/arq01"),
        "elegido_s0_14ar_300ep": accs_por_semilla(R / "SENS_EP300_arq10/arq10"),
        "s1_12ar_300ep": accs_por_semilla(R / "SENS_EP300_arq06/arq06"),
    }
    pares = [("s1_12ar", "plana"), ("elegido_s0_14ar", "plana"), ("s1_18ar", "plana"),
             ("s2_15ar", "plana"), ("s1_12ar", "elegido_s0_14ar"),
             ("s1_12ar_300ep", "elegido_s0_14ar_300ep")]
    c["plana"] = plana
    for a, b in pares:
        res["comparaciones"].append(pareada(c[a], c[b], a, b))
    out = R / "MOEAD_FRENTES_TOL"
    out.mkdir(exist_ok=True)
    (out / "resumen.json").write_text(json.dumps(res, indent=1, default=float))
    for sem, b in res["busquedas"].items():
        print(sem, b["tam_frente_original"], "->", b["tam_frente_tolerante"],
              "HV", b["hv_registrado_final"], b["hv_original_recalc"], b["hv_tolerante"],
              "quitados", [(q["aristas"], q["acc_validacion"]) for q in b["quitados"]])
    for r in res["comparaciones"]:
        print(f"{r['a']:>22} - {r['b']:<22} dif {r['dif_media']:+.4f} "
              f"IC par [{r['ic95_t_pareado'][0]:+.3f},{r['ic95_t_pareado'][1]:+.3f}] "
              f"Wil p {r['wilcoxon_p']:.3g} | Welch [{r['welch_ic95_anterior'][0]:+.3f},"
              f"{r['welch_ic95_anterior'][1]:+.3f}] | {r['semillas_a_mayor']}/{r['semillas_empate']}/{r['semillas_b_mayor']}")


def accs_por_semilla_plana():
    out = {}
    for d in (R / "E03_iris_protocolo_T60").glob("iris_proto60_s*"):
        f = json.loads((d / "final.json").read_text())
        out[int(f["seed"])] = f["acc"]
    return out


if __name__ == "__main__":
    main()
