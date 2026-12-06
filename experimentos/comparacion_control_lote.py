"""Control de la convergencia: MLP-top con descenso de gradiente de lote completo y paso constante.

EP hace 1 actualizacion por epoca (lote completo); el MLP de la comparacion usa Adam con minilotes de 32.
Este control entrena el MLP-top (misma topologia, con conexion directa) con descenso de gradiente simple
(sin momento ni Adam), lote completo, con el mismo numero de actualizaciones que EP (cfg_ref(prob)["epocas"]),
en Iris y MNIST-5, con los datos, particiones y semillas de comparacion_metodos.

Busqueda: 8 configuraciones (tasa, l2, escala), semillas 0 y 1, validacion interna (particion_interna).
Mismo sorteo que configuraciones() para mlp_top (generador 12345 + indice de mlp_top, mismo orden de llamadas
y mismos espacios de l2 y escala), salvo el espacio de la tasa: log-U(1e-2; 3) y config 0 con tasa 0,1,
porque el espacio del protocolo (1e-3; 0,3) esta pensado para Adam y en descenso simple da pasos efectivos
mucho menores.

Uso: ./.venv/bin/python experimentos/comparacion_control_lote.py [--procesos 22]
Salida: experimentos/resultados/COMP_CONTROL_LOTE/
"""
import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "experimentos"))
import comparacion_metodos as cm  # noqa: E402
import comparacion_analisis as ca  # noqa: E402

SALIDA = RAIZ / "experimentos" / "resultados" / "COMP_CONTROL_LOTE"
PROBS = ["iris", "mnist5"]


def configuraciones_gd():
    rng = np.random.default_rng(12345 + cm.INDICE_METODO["mlp_top"])
    out = []
    for i in range(cm.N_CONFIG):
        if i == 0:
            out.append({"tasa": 0.1, "l2": 0.0, "escala": 0.5})
            continue
        l2 = 0.0 if rng.uniform() < 0.5 else float(10 ** rng.uniform(-5, -2))
        out.append({"tasa": float(10 ** rng.uniform(-2, np.log10(3.0))), "l2": l2,
                    "escala": float(rng.uniform(0.2, 1.0))})
    return out


def epocas(prob):
    return int(cm.cfg_ref(prob)["epocas"])


def entrenar_gd(prob, hp, seed, Xtr, ytr, n_act):
    d, h, k = cm.dims(prob)
    m = cm.MLP(d, h, k, directa=True, escala=hp["escala"], seed=seed)
    curva = []
    for t in range(1, n_act + 1):
        g = m.gradiente(Xtr, ytr, hp["l2"])
        for k_ in m.P:
            m.P[k_] -= hp["tasa"] * g[k_]
        curva.append({"actualizacion": t, "costo": m.costo(Xtr, ytr),
                      "acc_train": float((m.predecir(Xtr) == ytr).mean())})
    return m, curva


def _escribir(ruta, obj):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(obj, indent=1))


def tarea_busqueda(prob, i, seed):
    t0 = time.perf_counter()
    Xtr, ytr, _, _ = cm.datos(prob, seed)
    a, b = cm.particion_interna(ytr, seed)
    hp = configuraciones_gd()[i]
    m, _ = entrenar_gd(prob, hp, seed, Xtr[a], ytr[a], epocas(prob))
    acc = float((m.predecir(Xtr[b]) == ytr[b]).mean())
    r = {"problema": prob, "config": i, "hp": hp, "semilla": seed, "acc_validacion": acc,
         "n_entrenamiento": int(len(a)), "n_validacion": int(len(b)), "segundos": time.perf_counter() - t0}
    _escribir(SALIDA / "busqueda" / prob / f"c{i}_s{seed}.json", r)
    return r


def tarea_final(prob, hp, config, seed):
    t0 = time.perf_counter()
    Xtr, ytr, Xte, yte = cm.datos(prob, seed)
    m, curva = entrenar_gd(prob, hp, seed, Xtr, ytr, epocas(prob))
    um = cm.PROBLEMAS[prob]["umbral"]
    alc = next((r["actualizacion"] for r in curva if r["acc_train"] >= um - 1e-12), None)
    r = {"problema": prob, "metodo": "mlp_top_gd_lote", "semilla": seed, "config": config, "hp": hp,
         "n_entrenamiento": int(len(ytr)), "n_prueba": int(len(yte)), "n_parametros": m.n_param(),
         "acc_prueba": float((m.predecir(Xte) == yte).mean()), "actualizaciones_umbral": alc,
         "curva": curva, "segundos": time.perf_counter() - t0}
    _escribir(SALIDA / "final" / prob / f"s{seed}.json", r)
    return r


def _h(*arrs):
    mm = hashlib.sha256()
    for x in arrs:
        mm.update(np.ascontiguousarray(x).tobytes())
    return mm.hexdigest()[:16]


def verificar():
    import worker
    ver = json.loads((cm.SALIDA / "verificacion_particiones.json").read_text())["hashes"]
    fallas = []
    for prob in PROBS:
        cfg = cm.cfg_ref(prob)
        for s in cm.PROBLEMAS[prob]["semillas"]:
            Xtr, ytr, Xte, yte = cm.datos(prob, s)
            hd = _h(Xtr, ytr, Xte, yte)
            if hd != _h(*worker.cargar(cfg, s)) or hd != ver[f"{prob}_s{s}"]["datos"]:
                fallas.append(f"{prob} s{s}: datos")
            a, b = cm.particion_interna(ytr, s)
            if _h(a, b) != ver[f"{prob}_s{s}"]["validacion"]:
                fallas.append(f"{prob} s{s}: validacion")
            r = json.loads((SALIDA / "final" / prob / f"s{s}.json").read_text())
            c = json.loads((cm.SALIDA / "final" / prob / "mlp_top" / f"s{s}.json").read_text())
            if (r["semilla"], r["n_entrenamiento"], r["n_prueba"]) != (c["semilla"], c["n_entrenamiento"], c["n_prueba"]):
                fallas.append(f"{prob} s{s}: tamanos")
    return fallas


def resumen(sel, segundos):
    res = {"descripcion": "MLP-top, descenso de gradiente de lote completo, paso constante, sin momento; "
                          "actualizaciones = epocas de EP", "seleccion": sel, "segundos": segundos,
           "nota_estadistica": "IC t 95 % y Wilcoxon bilateral, sin correccion por comparaciones multiples",
           "problemas": {}}
    for prob in PROBS:
        info = cm.PROBLEMAS[prob]
        S = info["semillas"]
        f = {s: json.loads((SALIDA / "final" / prob / f"s{s}.json").read_text()) for s in S}
        acc = np.array([f[s]["acc_prueba"] for s in S])
        d = ca.descr(acc)
        d["tasa_exito"] = float(np.mean(acc >= info["umbral"] - 1e-12))
        alc = [f[s]["actualizaciones_umbral"] for s in S if f[s]["actualizaciones_umbral"] is not None]
        conv = {"fraccion_alcanza": len(alc) / len(S), "mediana_actualizaciones": float(np.median(alc)) if alc else None,
                "acc_train_final": ca.descr([f[s]["curva"][-1]["acc_train"] for s in S]),
                "acc_train_media_por_actualizacion": np.mean([[r["acc_train"] for r in f[s]["curva"]] for s in S], 0).tolist(),
                "costo_medio_por_actualizacion": np.mean([[r["costo"] for r in f[s]["curva"]] for s in S], 0).tolist()}
        comps = {}
        ref = json.loads((cm.SALIDA / "resumen.json").read_text())["convergencia"][prob]
        for met in ("ep", "mlp_top"):
            o = {s: json.loads((cm.SALIDA / "final" / prob / met / f"s{s}.json").read_text()) for s in S}
            dif = acc - np.array([o[s]["acc_prueba"] for s in S])
            comps[f"control_menos_{met}"] = {"dif_media": float(dif.mean()), "ic95": ca.ic_t(dif), "p_wilcoxon": ca.wilcoxon(dif),
                                             "victorias_control": int((dif > 0).sum()), "empates": int((dif == 0).sum()),
                                             "derrotas_control": int((dif < 0).sum())}
        act = {"ep": {"fraccion_alcanza": ref["ep"]["fraccion_alcanza"], "mediana_actualizaciones": ref["ep"]["mediana_actualizaciones"]},
               "mlp_top_adam_minilotes": {"fraccion_alcanza": ref["mlp_top"]["fraccion_alcanza"],
                                          "mediana_actualizaciones": ref["mlp_top"]["mediana_actualizaciones"]},
               "control_gd_lote": {"fraccion_alcanza": conv["fraccion_alcanza"],
                                   "mediana_actualizaciones": conv["mediana_actualizaciones"]}}
        res["problemas"][prob] = {"exactitud_prueba": d, "convergencia": conv, "comparaciones": comps,
                                  "actualizaciones_hasta_umbral": act, "umbral": info["umbral"],
                                  "actualizaciones_totales": epocas(prob)}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procesos", type=int, default=22)
    a = ap.parse_args()
    t0 = time.perf_counter()
    cfgs = configuraciones_gd()
    with ProcessPoolExecutor(a.procesos) as ex:
        bus = list(ex.map(tarea_busqueda, *zip(*[(p, i, s) for p in PROBS for i in range(cm.N_CONFIG)
                                                  for s in cm.SEMILLAS_BUSQUEDA])))
    t1 = time.perf_counter()
    sel = {}
    for p in PROBS:
        medias = [float(np.mean([r["acc_validacion"] for r in bus if r["problema"] == p and r["config"] == i]))
                  for i in range(cm.N_CONFIG)]
        mejor = int(np.argmax(medias))
        sel[p] = {"config": mejor, "hp": cfgs[mejor], "validacion": medias, "configuraciones": cfgs}
    _escribir(SALIDA / "seleccion.json", sel)
    tareas = [(p, sel[p]["hp"], sel[p]["config"], s) for p in PROBS for s in cm.PROBLEMAS[p]["semillas"]]
    with ProcessPoolExecutor(a.procesos) as ex:
        list(ex.map(tarea_final, *zip(*tareas)))
    t2 = time.perf_counter()
    fallas = verificar()
    res = resumen(sel, {"busqueda": round(t1 - t0, 1), "final": round(t2 - t1, 1)})
    res["verificacion_particiones"] = {"fallas": fallas, "ok": not fallas}
    _escribir(SALIDA / "resumen.json", res)
    print(json.dumps({p: {k: v for k, v in res["problemas"][p].items() if k != "convergencia"} for p in PROBS}, indent=1))
    print({p: {k: v for k, v in res["problemas"][p]["convergencia"].items() if "media_por" not in k and "medio_por" not in k} for p in PROBS})
    print(sel, res["segundos"], "fallas:", fallas)


if __name__ == "__main__":
    main()
