"""Figura de entrenamiento de XOR por EP (configuracion de referencia E01_xor, semilla 3): exactitud y costo por epoca
(de resultados/E01_xor/xor_s3/resumen.jsonl) y norma de Frobenius de cada bloque de pesos por epoca.

Las normas por epoca no se guardaron en la corrida original, asi que se reentrena la semilla 3 con worker.ejecutar
(misma configuracion y semilla) registrando las normas tras cada epoca; se comprueba que el costo y la exactitud por
epoca coinciden con los del resumen.jsonl original y se guarda el resultado en normas_pesos.json de esa carpeta.
Uso: python -I figura_xor_entrenamiento.py
Salida: docs/libro/figuras/fig_07_xor_entrenamiento.png
"""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "benchmarks"))
import estilo_figuras as ef  # noqa: E402
from estilo_figuras import plt, AZUL, ROJO, RAIZ  # noqa: E402

CARPETA = RAIZ / "experimentos" / "resultados" / "E01_xor" / "xor_s3"
SEMILLA = 3
BLOQUES = [("W_ih", "pesos entrada–oculta"), ("W_io", "pesos entrada–salida"), ("W_ho", "pesos oculta–salida"),
           ("b_h", "sesgo de la oculta"), ("b_o", "sesgo de la salida")]


def reentrenar():
    import worker
    import ep_torch as et
    from definiciones import EXPERIMENTOS
    cfg = dict(EXPERIMENTOS["E01_xor"][0])
    normas = {k: [] for k, _ in BLOQUES}
    original = et.epoca_t

    def envuelta(Xtr, ytr, P, *a, **kw):
        r = original(Xtr, ytr, P, *a, **kw)
        for k in normas:
            normas[k].append(float(np.linalg.norm(P[k])))
        return r

    et.epoca_t = envuelta
    with tempfile.TemporaryDirectory() as tmp:
        worker.ejecutar(cfg, SEMILLA, Path(tmp) / "xor_s3")
        nuevo = [json.loads(l) for l in (Path(tmp) / "xor_s3" / "resumen.jsonl").read_text().splitlines()]
    et.epoca_t = original
    return normas, nuevo


def main():
    original = [json.loads(l) for l in (CARPETA / "resumen.jsonl").read_text().splitlines()]
    cache = CARPETA / "normas_pesos.json"
    if cache.exists():
        normas = json.loads(cache.read_text())
    else:
        normas, nuevo = reentrenar()
        dc = max(abs(a["costo"] - b["costo"]) for a, b in zip(original, nuevo))
        da = max(abs(a["acc_train"] - b["acc_train"]) for a, b in zip(original, nuevo))
        print("diferencia maxima de costo y exactitud respecto del resumen original:", dc, da)
        assert dc < 1e-6 and da < 1e-9, "el reentrenamiento no reproduce la corrida original"
        cache.write_text(json.dumps(normas))
    ep = [r["epoca"] for r in original]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 3.8))
    a1.plot(ep, [r["acc_train"] for r in original], color=AZUL)
    a1.set_xlabel("Época")
    a1.set_ylabel("Exactitud de entrenamiento", color=AZUL)
    a1.tick_params(axis="y", colors=AZUL)
    a1.set_ylim(0.48, 1.03)
    b = a1.twinx()
    b.spines["right"].set_visible(True)
    b.grid(False)
    b.plot(ep, [r["costo"] for r in original], color=ROJO, alpha=0.85)
    b.set_ylabel(r"Costo $C$", color=ROJO)
    b.tick_params(axis="y", colors=ROJO)
    b.set_ylim(-0.03, 1.05)
    ef.coma(a1, b)
    for (k, nombre), c in zip(BLOQUES, ef.CICLO):
        a2.plot(ep, normas[k], color=c, label=nombre)
    a2.set_xlabel("Época")
    a2.set_ylabel("Norma de Frobenius del bloque")
    a2.legend(fontsize=8, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.17), frameon=False)
    ef.coma(a2)
    fig.tight_layout()
    ef.guardar(fig, "fig_07_xor_entrenamiento.png")


if __name__ == "__main__":
    main()
