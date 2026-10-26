"""Genera un JSON con los valores reales de componentes de los circuitos XOR e
Iris (los mismos netlists que producen falstad_xor_*.txt / falstad_iris_*.txt,
ver gen_falstad.py / gen_falstad_iris.py), mas una estimacion conservadora de
la impedancia total vista por cada fuente, para el visualizador HTML
(circuit_viewer.html).

La impedancia por fuente se estima como el paralelo de los resistores de
acople conectados directamente a esa fuente (sin contar la carga reactiva de
los tanques del otro lado, que depende de la fase relativa): es una cota
conservadora del pedido de corriente a la fuente, suficiente para el chequeo
de factibilidad pedido (no un analisis AC completo).

Uso: python3 circuit_report.py > circuit_data.json
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np

sys.path.insert(0, ".")
import gen_falstad as gx
import gen_falstad_iris as gi
import gen_falstad_mnist as gm


def source_impedances(comps):
    """comps: lista (tipo, nombre, [redes], params) como las que arman
    gen_falstad.components / gen_falstad_iris.components_iris."""
    src_nets = [ns[1] for (t, n, ns, p) in comps if t == "V"]
    loads = {s: [] for s in src_nets}
    for t, n, ns, p in comps:
        if t != "R":
            continue
        for net in ns:
            if net in loads:
                loads[net].append(p)
    out = {}
    for s, rs in loads.items():
        if not rs:
            out[s] = None
        else:
            out[s] = 1.0 / sum(1.0 / r for r in rs)
    return out


def xor_report():
    FSRC, ASRC = gx.free_run()
    Z0 = math.sqrt(gx.L / gx.C)
    g1 = (gx.RA / gx.RB) / gx.RF
    comps = gx.components(0, 0)  # los valores de componentes no dependen del patron
    zs = source_impedances(comps)
    resistors = [
        {"name": n, "nodes": ns, "ohm": p}
        for (t, n, ns, p) in comps if t == "R"
    ]
    K = gx.K
    nodes = [
        {"id": "REF", "kind": "fuente", "label": "REF"},
        {"id": "X1", "kind": "fuente", "label": "x₁"},
        {"id": "X2", "kind": "fuente", "label": "x₂"},
        {"id": "H", "kind": "oculto", "label": "h"},
        {"id": "O", "kind": "salida", "label": "o"},
    ]
    edges = [
        {"src": "X1", "dst": "H", "K": K["K13"], "ohm": gx.RU / abs(K["K13"])},
        {"src": "X2", "dst": "H", "K": K["K23"], "ohm": gx.RU / abs(K["K23"])},
        {"src": "X1", "dst": "O", "K": K["K14"], "ohm": gx.RU / abs(K["K14"])},
        {"src": "X2", "dst": "O", "K": K["K24"], "ohm": gx.RU / abs(K["K24"])},
        {"src": "REF", "dst": "H", "K": K["b3"], "ohm": gx.RU / abs(K["b3"])},
        {"src": "REF", "dst": "O", "K": K["b4"], "ohm": gx.RU / abs(K["b4"])},
        {"src": "H", "dst": "O", "K": K["K34"], "ohm": gx.RU / abs(K["K34"])},
    ]
    return {
        "f_libre_hz": FSRC,
        "amplitud_v": ASRC,
        "tanque": {"L_H": gx.L, "C_F": gx.C, "Z0_ohm": Z0, "f0_nominal_hz": 1 / (2 * math.pi * math.sqrt(gx.L * gx.C))},
        "nic": {"RF_ohm": gx.RF, "RA_ohm": gx.RA, "RB_ohm": gx.RB, "g1_S": g1, "eps": g1 * Z0, "VMAX_V": gx.VMAX},
        "RU_ohm": gx.RU, "RINV_ohm": gx.RINV,
        "pesos": gx.K,
        "grafo": {"nodos": nodes, "aristas": edges},
        "resistores": resistors,
        "impedancia_por_fuente_ohm": zs,
        "patrones": {"00": 0, "01": 1, "10": 1, "11": 0},
    }


def iris_report():
    P = dict(np.load("iris_weights_hw.npz"))
    Z0 = math.sqrt(gi.g.L / gi.g.C)
    g1 = (gi.g.RA / gi.g.RB) / gi.g.RF
    theta0 = [0.0, 0.0, 0.0, 0.0]  # estructura de componentes no depende de la fase de entrada
    comps = gi.components_iris(P, theta0)
    zs = source_impedances(comps)
    resistors = [
        {"name": n, "nodes": ns, "ohm": p}
        for (t, n, ns, p) in comps if t == "R"
    ]
    RU = gi.RU_IRIS
    nodes = (
        [{"id": "REF", "kind": "fuente", "label": "REF"}]
        + [{"id": f"I{i+1}", "kind": "fuente", "label": f"x{i+1}"} for i in range(4)]
        + [{"id": "H", "kind": "oculto", "label": "h"}]
        + [{"id": f"O{k+1}", "kind": "salida", "label": f"o{k+1}"} for k in range(3)]
    )
    edges = []
    for i in range(4):
        K = float(P["W_ih"][i, 0])
        edges.append({"src": f"I{i+1}", "dst": "H", "K": K, "ohm": RU / abs(K)})
        for k in range(3):
            K = float(P["W_io"][i, k])
            edges.append({"src": f"I{i+1}", "dst": f"O{k+1}", "K": K, "ohm": RU / abs(K)})
    K = float(P["b_h"][0])
    edges.append({"src": "REF", "dst": "H", "K": K, "ohm": RU / abs(K)})
    for k in range(3):
        K = float(P["b_o"][k])
        edges.append({"src": "REF", "dst": f"O{k+1}", "K": K, "ohm": RU / abs(K)})
        K = float(P["W_ho"][0, k])
        edges.append({"src": "H", "dst": f"O{k+1}", "K": K, "ohm": RU / abs(K)})
    return {
        "tanque": {"L_H": gi.g.L, "C_F": gi.g.C, "Z0_ohm": Z0, "f0_nominal_hz": 1 / (2 * math.pi * math.sqrt(gi.g.L * gi.g.C))},
        "nic": {"RF_ohm": gi.g.RF, "RA_ohm": gi.g.RA, "RB_ohm": gi.g.RB, "g1_S": g1, "eps": g1 * Z0, "VMAX_V": gi.g.VMAX},
        "RU_ohm": gi.RU_IRIS, "RINV_ohm": gi.g.RINV,
        "pesos": {k: P[k].tolist() for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o")},
        "grafo": {"nodos": nodes, "aristas": edges},
        "resistores": resistors,
        "impedancia_por_fuente_ohm": zs,
    }


def bool_report(funcion: str):
    """Misma arquitectura 2/1/1 con sesgo y conexion directa que XOR, pero con
    los pesos de train_bool_hw.py para AND/OR -- comparte el circuito NIC con
    gen_falstad_mnist.components_mnist, que generaliza gen_falstad.components
    a n_h/n_out arbitrario."""
    P = dict(np.load(f"bool_{funcion.lower()}_weights_hw.npz"))
    Z0 = math.sqrt(gx.L / gx.C)
    g1 = (gx.RA / gx.RB) / gx.RF
    ru = gm.ru_for(P)
    theta0 = [0.0, 0.0]
    comps, _, _ = gm.components_mnist(P, theta0, 2, 1, 1, ru)
    zs = source_impedances(comps)
    resistors = [{"name": n, "nodes": ns, "ohm": p} for (t, n, ns, p) in comps if t == "R"]
    nodes = [
        {"id": "REF", "kind": "fuente", "label": "REF"},
        {"id": "I1", "kind": "fuente", "label": "x₁"},
        {"id": "I2", "kind": "fuente", "label": "x₂"},
        {"id": "H1", "kind": "oculto", "label": "h"},
        {"id": "O1", "kind": "salida", "label": "o"},
    ]
    edges = []
    for i in range(2):
        K = float(P["W_ih"][i, 0])
        edges.append({"src": f"I{i+1}", "dst": "H1", "K": K, "ohm": ru / abs(K)})
        K = float(P["W_io"][i, 0])
        edges.append({"src": f"I{i+1}", "dst": "O1", "K": K, "ohm": ru / abs(K)})
    K = float(P["b_h"][0])
    edges.append({"src": "REF", "dst": "H1", "K": K, "ohm": ru / abs(K)})
    K = float(P["b_o"][0])
    edges.append({"src": "REF", "dst": "O1", "K": K, "ohm": ru / abs(K)})
    K = float(P["W_ho"][0, 0])
    edges.append({"src": "H1", "dst": "O1", "K": K, "ohm": ru / abs(K)})
    patrones = {f"{x1}{x2}": int(y) for (x1, x2), y in zip([(0, 0), (0, 1), (1, 0), (1, 1)], P["y"])}
    return {
        "tanque": {"L_H": gx.L, "C_F": gx.C, "Z0_ohm": Z0, "f0_nominal_hz": 1 / (2 * math.pi * math.sqrt(gx.L * gx.C))},
        "nic": {"RF_ohm": gx.RF, "RA_ohm": gx.RA, "RB_ohm": gx.RB, "g1_S": g1, "eps": g1 * Z0, "VMAX_V": gx.VMAX},
        "RU_ohm": ru, "RINV_ohm": gx.RINV,
        "pesos": {k: P[k].tolist() for k in ("W_ih", "W_io", "W_ho", "b_h", "b_o")},
        "grafo": {"nodos": nodes, "aristas": edges},
        "resistores": resistors,
        "impedancia_por_fuente_ohm": zs,
        "patrones": patrones,
        "exactitud_software": float(P["acc"]),
    }


if __name__ == "__main__":
    data = {"xor": xor_report(), "iris": iris_report(),
            "and": bool_report("AND"), "or": bool_report("OR")}
    print(json.dumps(data, indent=2))
