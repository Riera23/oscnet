"""Analisis de la comparacion de metodos (protocolo: docs/libro/_aud/protocolo_comparacion.md).

Lee experimentos/resultados/COMP_METODOS/{final,curvas}/ y escribe resumen.json y las figuras
docs/libro/figuras/fig_comp_*.png.
Uso: ./.venv/bin/python experimentos/comparacion_analisis.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
import comparacion_metodos as cm  # noqa: E402

FIG = RAIZ / "docs" / "libro" / "figuras"
NOMBRES = {"ep": "EP", "mlp_top": "MLP-top", "mlp_par": "MLP-par", "rl": "RL", "svm": "SVM", "ba": "BA"}
NOMBRES_PROB = {"xor": "XOR", "iris": "Iris", "mnist5": "MNIST-5"}


def leer(carpeta, prob, met, patron):
    d = cm.SALIDA / carpeta / prob / met
    return {json.loads(p.read_text())["semilla"]: json.loads(p.read_text()) for p in sorted(d.glob(patron))}


def ic_t(v):
    v = np.asarray(v, float)
    if len(v) < 2 or np.std(v) == 0:
        return [float(v.mean()), float(v.mean())]
    h = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return [float(v.mean() - h), float(v.mean() + h)]


def descr(v):
    v = np.asarray(v, float)
    q1, q3 = np.percentile(v, [25, 75])
    return {"n": len(v), "media": float(v.mean()), "mediana": float(np.median(v)),
            "desvio": float(v.std(ddof=1)), "minimo": float(v.min()), "maximo": float(v.max()),
            "riq": float(q3 - q1), "ic95": ic_t(v)}


def wilcoxon(d):
    d = np.asarray(d, float)
    if np.all(d == 0):
        return 1.0
    return float(stats.wilcoxon(d).pvalue)


def holm(ps):
    orden = np.argsort(ps)
    m = len(ps)
    aj = np.empty(m)
    acum = 0.0
    for r, i in enumerate(orden):
        acum = max(acum, min(1.0, (m - r) * ps[i]))
        aj[i] = acum
    return aj


def epocas_umbral(curva, umbral):
    for r in curva:
        if r["acc_train"] >= umbral - 1e-12:
            return r["epoca"]
    return None


def main():
    res = {"exactitud": {}, "comparaciones": [], "convergencia": {}, "ruido": {}, "curvas": {}, "seleccion": {}}
    sel = json.loads((cm.SALIDA / "seleccion.json").read_text())
    res["seleccion"] = sel
    finales = {}
    for prob, info in cm.PROBLEMAS.items():
        finales[prob] = {m: leer("final", prob, m, "s*.json") for m in cm.metodos_de(prob)}
        semillas = info["semillas"]
        res["exactitud"][prob] = {}
        for m, filas in finales[prob].items():
            assert sorted(filas) == semillas, (prob, m, sorted(filas))
            acc = [filas[s]["acc_prueba"] for s in semillas]
            d = descr(acc)
            d["tasa_exito"] = float(np.mean([a >= info["umbral"] - 1e-12 for a in acc]))
            d["n_parametros_mediana"] = float(np.median([filas[s]["n_parametros"] for s in semillas]))
            res["exactitud"][prob][m] = d
            if m == "ep":
                dir_ref = cm.REF / info["exp"]
                ref = [json.loads(next(dir_ref.glob(f"*_s{s}")).joinpath("final.json").read_text())["acc"]
                       for s in semillas]
                d["coincide_con_libro"] = bool(np.allclose(ref, acc))
        ep = np.array([finales[prob]["ep"][s]["acc_prueba"] for s in semillas])
        for m in cm.metodos_de(prob):
            if m == "ep":
                continue
            otro = np.array([finales[prob][m][s]["acc_prueba"] for s in semillas])
            dif = otro - ep
            res["comparaciones"].append({"problema": prob, "metodo": m, "dif_media": float(dif.mean()),
                                         "ic95": ic_t(dif), "p": wilcoxon(dif),
                                         "victorias_otro": int((dif > 0).sum()), "empates": int((dif == 0).sum()),
                                         "victorias_ep": int((dif < 0).sum())})
    # Sensibilidad: EP con la configuracion elegida por la busqueda (enmienda 2 del protocolo) frente a la de
    # referencia del libro, que es la que se compara con los demas metodos.
    res["ep_elegida_busqueda"] = {}
    for prob, info in cm.PROBLEMAS.items():
        if "elegida_por_validacion" not in sel[prob]["ep"]:
            continue
        filas = leer("final_ep_elegida", prob, "ep", "s*.json")
        assert sorted(filas) == info["semillas"], (prob, sorted(filas))
        acc_el = np.array([filas[s]["acc_prueba"] for s in info["semillas"]])
        ep = np.array([finales[prob]["ep"][s]["acc_prueba"] for s in info["semillas"]])
        d = descr(acc_el)
        d["tasa_exito"] = float(np.mean([a >= info["umbral"] - 1e-12 for a in acc_el]))
        d["config_elegida"] = sel[prob]["ep"]["elegida_por_validacion"]["config"]
        dif = acc_el - ep
        d["elegida_menos_referencia"] = {"dif_media": float(dif.mean()), "ic95": ic_t(dif), "p": wilcoxon(dif)}
        res["ep_elegida_busqueda"][prob] = d
    aj = holm(np.array([c["p"] for c in res["comparaciones"]]))
    for c, a in zip(res["comparaciones"], aj):
        c["p_holm"] = float(a)
        c["significativa"] = bool(a < 0.05)

    # convergencia
    for prob, info in cm.PROBLEMAS.items():
        res["convergencia"][prob] = {}
        for m in ("ep", "mlp_top", "mlp_par"):
            filas = finales[prob][m]
            eps = [epocas_umbral(filas[s]["curva"], info["umbral"]) for s in info["semillas"]]
            alc = [e for e in eps if e is not None]
            curvas = np.array([[r["acc_train"] for r in filas[s]["curva"]] for s in info["semillas"]])
            costos = np.array([[r["costo"] for r in filas[s]["curva"]] for s in info["semillas"]])
            res["convergencia"][prob][m] = {
                "fraccion_alcanza": float(len(alc) / len(eps)),
                "mediana_epocas": float(np.median(alc)) if alc else None,
                "acc_train_media_por_epoca": curvas.mean(0).tolist(),
                "costo_medio_por_epoca": costos.mean(0).tolist(),
                "acc_train_final": descr(curvas[:, -1])}

    # ruido
    for prob, info in cm.PROBLEMAS.items():
        res["ruido"][prob] = {"entradas": {}, "pesos": {}}
        for tipo, sigmas in (("entradas", cm.SIGMAS_X), ("pesos", cm.SIGMAS_W)):
            for m, filas in finales[prob].items():
                if tipo == "pesos" and not filas[info["semillas"][0]]["ruido"]["pesos"]:
                    continue
                por = {}
                for sg in sigmas:
                    caidas = [np.mean(filas[s]["ruido"][tipo][str(sg)]) - filas[s]["ruido"]["limpia"]
                              for s in info["semillas"]]
                    por[str(sg)] = {"caida_media": float(np.mean(caidas)), "ic95": ic_t(caidas),
                                    "acc_media": float(np.mean([np.mean(filas[s]["ruido"][tipo][str(sg)])
                                                                for s in info["semillas"]]))}
                res["ruido"][prob][tipo][m] = por
            # diferencia de caidas MLP-top menos EP
            dif = {}
            for sg in sigmas:
                c = lambda m, s: np.mean(finales[prob][m][s]["ruido"][tipo][str(sg)]) - finales[prob][m][s]["ruido"]["limpia"]
                d = [c("mlp_top", s) - c("ep", s) for s in info["semillas"]]
                dif[str(sg)] = {"dif_media": float(np.mean(d)), "ic95": ic_t(d)}
            res["ruido"][prob][tipo]["dif_mlp_top_menos_ep"] = dif

    # curvas de aprendizaje (semillas 0 a 9; la fraccion 1 sale de las corridas finales)
    for prob in cm.PROBLEMAS:
        res["curvas"][prob] = {}
        for m in cm.metodos_de(prob):
            cur = leer("curvas", prob, m, "f*_s*.json")
            por = {}
            for f in cm.FRACCIONES + [1.0]:
                if f >= 1.0:
                    v = [finales[prob][m][s]["acc_prueba"] for s in cm.SEMILLAS_CURVAS]
                    n = finales[prob][m][0]["n_entrenamiento"]
                else:
                    filas = [json.loads(p.read_text()) for p in (cm.SALIDA / "curvas" / prob / m).glob(f"f{f}_s*.json")]
                    filas = sorted(filas, key=lambda r: r["semilla"])
                    assert [r["semilla"] for r in filas] == cm.SEMILLAS_CURVAS, (prob, m, f)
                    v = [r["acc_prueba"] for r in filas]
                    n = filas[0]["n_entrenamiento"]
                por[str(f)] = {"n_entrenamiento": n, "valores": v, **descr(v)}
            res["curvas"][prob][m] = por
            del cur
        dif = {}
        for f in cm.FRACCIONES + [1.0]:
            d = np.array(res["curvas"][prob]["mlp_top"][str(f)]["valores"]) - np.array(res["curvas"][prob]["ep"][str(f)]["valores"])
            dif[str(f)] = {"dif_media": float(d.mean()), "ic95": ic_t(d)}
        res["curvas"][prob]["dif_mlp_top_menos_ep"] = dif

    res["hipotesis"] = hipotesis(res)
    (cm.SALIDA / "resumen.json").write_text(json.dumps(res, indent=1))
    figuras(res)
    for h, v in res["hipotesis"].items():
        print(h, v)


def _comp(res, prob, met):
    return next(c for c in res["comparaciones"] if c["problema"] == prob and c["metodo"] == met)


def hipotesis(res):
    ex = res["exactitud"]
    h = {}
    h["H1"] = ex["xor"]["ep"]["tasa_exito"] < ex["xor"]["mlp_top"]["tasa_exito"]
    c = _comp(res, "iris", "mlp_top")
    h["H2"] = c["dif_media"] > 0 and c["significativa"]
    ok = True
    for m in ("svm", "mlp_par"):
        c = _comp(res, "mnist5", m)
        ok &= c["dif_media"] > 0 and c["significativa"]
    h["H3"] = bool(ok)
    h["H4"] = all(res["ruido"][p]["pesos"]["dif_mlp_top_menos_ep"]["0.1"]["ic95"][1] >= 0 for p in ("iris", "mnist5"))
    h["H5"] = all(res["ruido"][p]["entradas"]["dif_mlp_top_menos_ep"]["0.2"]["ic95"][1] >= 0 for p in ("iris", "mnist5"))
    h["H6"] = all(res["curvas"][p]["dif_mlp_top_menos_ep"]["0.1"]["dif_media"]
                  <= res["curvas"][p]["dif_mlp_top_menos_ep"]["1.0"]["dif_media"] for p in ("iris", "mnist5"))
    h["H7"] = all(ex[p]["ep"]["desvio"] > ex[p]["mlp_top"]["desvio"] for p in cm.PROBLEMAS)
    h["H8"] = all(res["convergencia"][p]["ep"]["fraccion_alcanza"] < res["convergencia"][p]["mlp_top"]["fraccion_alcanza"]
                  for p in cm.PROBLEMAS)
    return {k: ("se confirma" if bool(v) else "se rechaza") for k, v in h.items()}


def figuras(res):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    estilos = {"ep": ("k", "o", "-"), "mlp_top": ("tab:blue", "s", "-"), "mlp_par": ("tab:blue", "^", "--"),
               "rl": ("tab:green", "v", ":"), "svm": ("tab:red", "D", ":"), "ba": ("tab:orange", "x", ":")}
    from matplotlib.ticker import FuncFormatter, NullFormatter
    plt.rcParams.update({"font.size": 9})
    coma = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))

    def comas(axs):
        for a in np.ravel(axs):
            a.yaxis.set_major_formatter(coma)
            if a.get_xscale() != "log":
                a.xaxis.set_major_formatter(coma)
    # curvas de aprendizaje
    fig, ax = plt.subplots(1, 3, figsize=(9, 2.9))
    for a, prob in zip(ax, cm.PROBLEMAS):
        for m in cm.metodos_de(prob):
            por = res["curvas"][prob][m]
            fr = cm.FRACCIONES + [1.0]
            n = [por[str(f)]["n_entrenamiento"] for f in fr]
            y = [por[str(f)]["media"] for f in fr]
            e = [por[str(f)]["ic95"][1] - por[str(f)]["media"] for f in fr]
            c, mk, ls = estilos[m]
            a.errorbar(n, y, yerr=e, color=c, marker=mk, ls=ls, ms=4, capsize=2, label=NOMBRES[m])
        a.set_xscale("log")
        a.set_xticks(n)
        a.set_xticklabels([str(v) for v in n])
        a.xaxis.set_minor_formatter(NullFormatter())
        a.set_title(NOMBRES_PROB[prob])
        a.set_xlabel("muestras de entrenamiento")
    ax[0].set_ylabel("exactitud de prueba")
    ax[1].legend(fontsize=7, loc="lower right")
    comas(ax)
    fig.tight_layout()
    fig.savefig(FIG / "fig_comp_curvas_aprendizaje.png", dpi=200)
    plt.close(fig)
    # ruido
    fig, ax = plt.subplots(2, 3, figsize=(9, 5.2))
    for j, prob in enumerate(cm.PROBLEMAS):
        for i, (tipo, sig, xl) in enumerate((("entradas", cm.SIGMAS_X, r"$\sigma_x$ (rad)"),
                                              ("pesos", cm.SIGMAS_W, r"$\sigma_w$"))):
            a = ax[i, j]
            for m, por in res["ruido"][prob][tipo].items():
                if m.startswith("dif"):
                    continue
                y = [res["exactitud"][prob][m]["media"]] + [por[str(s)]["acc_media"] for s in sig]
                c, mk, ls = estilos[m]
                a.plot([0] + sig, y, color=c, marker=mk, ls=ls, ms=4, label=NOMBRES[m])
            a.set_xlabel(xl)
            if i == 0:
                a.set_title(NOMBRES_PROB[prob])
        ax[0, 0].set_ylabel("exactitud, ruido en entradas")
        ax[1, 0].set_ylabel("exactitud, ruido en pesos")
    ax[0, 1].legend(fontsize=7)
    comas(ax)
    fig.tight_layout()
    fig.savefig(FIG / "fig_comp_ruido.png", dpi=200)
    plt.close(fig)
    # convergencia
    fig, ax = plt.subplots(1, 3, figsize=(9, 2.9))
    for a, prob in zip(ax, cm.PROBLEMAS):
        for m in ("ep", "mlp_top", "mlp_par"):
            y = res["convergencia"][prob][m]["acc_train_media_por_epoca"]
            c, mk, ls = estilos[m]
            a.plot(np.arange(1, len(y) + 1), y, color=c, ls=ls, label=NOMBRES[m])
        a.axhline(cm.PROBLEMAS[prob]["umbral"], color="0.6", lw=0.8, ls=":")
        a.set_title(NOMBRES_PROB[prob])
        a.set_xlabel("época")
    ax[0].set_ylabel("exactitud de entrenamiento")
    ax[0].legend(fontsize=7)
    comas(ax)
    fig.tight_layout()
    fig.savefig(FIG / "fig_comp_convergencia.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    main()
