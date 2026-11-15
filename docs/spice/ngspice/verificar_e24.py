"""Simulacion en ngspice de XOR (solucion explicita), AND y OR con los resistores redondeados a la serie
E24 y capacitores de 25 uF, con paso de 5 us y horizonte de 3 s, y decodificacion de los cuatro patrones.

Para XOR se simulan dos variantes de la solucion explicita: la del montaje (b4 = 1, R = 1 kOhm) y una con
b4 = 1/1,2 (R_b4 = 1,2 kOhm) cuya hessiana en los patrones mixtos no es singular.

Uso (desde docs/spice/ngspice): python3 verificar_e24.py
Salida: experimentos/resultados/NGSPICE_E24/resumen.json
"""
import json
import math
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SPICE = HERE.parent
RAIZ = SPICE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SPICE))
import ngspice_redes as nr  # noqa: E402
from ngspice_redes import g, gm  # noqa: E402

E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
VALORES = sorted(set(round(b * 10 ** d, 6) for d in range(0, 6) for b in E24))
TSTOP = 3.0
PATRONES = [(0, 0), (0, 1), (1, 0), (1, 1)]
RES = RAIZ / "experimentos" / "resultados"


def e24(x):
    return min(VALORES, key=lambda r: abs(math.log(r / x)))


def redondear(comps):
    return [(t, n, ns, (e24(v) if t == "R" else (25e-6 if t == "C" else v))) for t, n, ns, v in comps]


def comps_xor(x1, x2, b4):
    g.K["b4"] = b4
    return g.components(x1, x2)


def comps_bool(npz, i):
    P = nr.cargar_pesos(str(RES / npz))
    ru = gm.ru_for(P)
    X = np.pi * np.array(PATRONES, float)
    return gm.components_mnist(P, X[i], 2, 1, 1, ru)[0], ru


def job(a):
    nombre, i, comps = a
    net, nodes, V, tg = nr.simular(comps, TSTOP, method="gear", step="5u")
    A = nr.analizar(V, tg, g.FSRC, TSTOP)
    return nombre, i, [float(x) for x in A["ph"][-1]], [float(x) for x in A["t_asent"]]


def main():
    g.FSRC, g.ASRC = g.free_run()
    casos = {
        "XOR explicita, b4 = 1 (montaje)": {"tabla": "0110", "comps": lambda i: (comps_xor(*PATRONES[i], 1.0), 1000.0)},
        "XOR explicita, b4 = 1/1,2": {"tabla": "0110", "comps": lambda i: (comps_xor(*PATRONES[i], 1000 / 1200), 1000.0)},
        "AND": {"tabla": "0001", "comps": lambda i: comps_bool("NGSPICE_BOOL/bool_0001_ref_s26/pesos_final.npz", i)},
        "OR": {"tabla": "0111", "comps": lambda i: comps_bool("NGSPICE_BOOL/bool_0111_ref_s26/pesos_final.npz", i)},
    }
    jobs, info = [], {}
    for nombre, c in casos.items():
        for i in range(4):
            comps, ru = c["comps"](i)
            c2 = redondear(comps)
            if i == 0:
                rs = [(n, v, e24(v)) for t, n, ns, v in comps if t == "R"]
                cnt = Counter(v2 for _, _, v2 in rs)
                info[nombre] = {"R_U_ohm": ru, "resistencias": [{"nombre": n, "ideal_ohm": round(v, 1), "e24_ohm": v2} for n, v, v2 in rs],
                                "conteo_por_valor": {str(k): c_ for k, c_ in sorted(cnt.items())}, "tabla": c["tabla"]}
            jobs.append((nombre, i, c2))
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(job, jobs))
    salida = {"paso_tran_s": 5e-6, "tstop_s": TSTOP, "frecuencia_fuente_hz": g.FSRC, "casos": {}}
    for nombre in casos:
        filas = []
        for n, i, ph, ta in res:
            if n != nombre:
                continue
            bit = int(math.cos(ph[-1]) < 0)
            filas.append({"patron": list(PATRONES[i]), "fase_salida_rad": round(ph[-1], 3), "bit": bit,
                          "esperado": int(info[nombre]["tabla"][i]), "t_asentamiento_s": [round(x, 2) for x in ta]})
        salida["casos"][nombre] = {**info[nombre], "decodificados": sum(f["bit"] == f["esperado"] for f in filas), "patrones": filas}
        print(nombre, salida["casos"][nombre]["decodificados"], "de 4", flush=True)
    dest = RES / "NGSPICE_E24"
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "resumen.json").write_text(json.dumps(salida, indent=2, ensure_ascii=False))
    print("escrito", dest / "resumen.json")


if __name__ == "__main__":
    main()
