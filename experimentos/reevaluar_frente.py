"""Reevalúa el frente de una búsqueda MOEA/D por capas (3x3) con el protocolo final de Iris.

Uso (una arquitectura por proceso, para paralelizar):
    MOEAD_LMAX=3 MOEAD_WMAX=3 python reevaluar_frente.py <carpeta_salida> <n_semillas> <indice_arquitectura>

El protocolo es el de E07 (definiciones.py): 200 épocas, T 60/30, paso adaptativo,
arranque por hardware, partición por semilla, eta 1,5, beta 0,4. Las máscaras de cada
arquitectura del frente se toman de estado.pkl de la búsqueda.
"""
import sys, os, json, pickle, copy
from pathlib import Path
import numpy as np
RAIZ = str(Path(__file__).resolve().parents[1])
sys.path.insert(0, RAIZ + "/experimentos"); sys.path.insert(0, RAIZ + "/benchmarks"); sys.path.insert(0, RAIZ + "/src")
import moead_capas as m, worker as w, definiciones as d
from oscnet.optimization import topology as topo
from oscnet.experiments import general_ep as gep

class U(pickle.Unpickler):
    def find_class(self, mod, name):
        return super().find_class("moead_capas" if mod == "__main__" else mod, name)

def mascaras_arq(a):
    """Máscaras de una arquitectura de una capa, con los osciladores activos compactados."""
    idx = [h for h in range(m.W_MAX) if a.a[h]]
    n_h = len(idx)
    masks = {"mask_ih": np.asarray(a.Mih)[:, idx].copy(),
             "mask_io": np.asarray(a.Mio).copy(),
             "mask_ho": np.asarray(a.Mho)[idx, :].copy(),
             "mask_hh": np.zeros((n_h, n_h), dtype=bool)}
    return n_h, masks

_orig = w.construir
def construir_wrap(cfg, seed, n_in):
    if "mascaras" not in cfg:
        return _orig(cfg, seed, n_in)
    n_h, masks = cfg["mascaras"]["n_h"], cfg["mascaras"]["masks"]
    P = gep.init_params(n_in, n_h, cfg["K"], seed=seed, scale=cfg.get("escala_init", 0.5),
                        use_io=bool(cfg.get("io", True)), use_hh=False, use_oo=False, **masks)
    return P, masks, n_h
w.construir = construir_wrap

if __name__ == "__main__":
    carpeta = sys.argv[1]; n_semillas = int(sys.argv[2]); idxs = [int(i) for i in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
    estado = os.environ.get("ESTADO", RAIZ + "/experimentos/resultados/MOEAD_CAPAS_L3W3/estado.pkl")
    st = U(open(estado, "rb")).load()
    frente = st["archivo"]
    base = d.EXPERIMENTOS["E07_moead_extremo_7"][0]
    os.makedirs(carpeta, exist_ok=True)
    resumen = []
    for k, punto in enumerate(frente):
        if idxs is not None and k not in idxs: continue
        n_h, masks = mascaras_arq(m.decode(punto["x"]))
        cfg = copy.deepcopy(base); cfg.pop("z", None)
        if os.environ.get("EPOCAS"): cfg["epocas"] = int(os.environ["EPOCAS"])
        cfg.update(n_h=n_h, mascaras={"n_h": n_h, "masks": masks}, nombre=f"front_{k:02d}")
        accs = []
        for s in range(n_semillas):
            salida = os.path.join(carpeta, f"arq{k:02d}", f"s{s:02d}")
            Path(salida).mkdir(parents=True, exist_ok=True)
            w.ejecutar(cfg, s, Path(salida))
            accs.append(json.load(open(os.path.join(salida, "final.json")))["acc"])
        resumen.append({"arq": k, "n_h": n_h, "aristas": int(punto["desc"]["aristas"]), "acc_media": float(np.mean(accs)), "acc_mediana": float(np.median(accs)), "acc_min": float(np.min(accs)), "acc_max": float(np.max(accs)), "accs": accs})
        print(resumen[-1]["arq"], round(resumen[-1]["acc_media"], 3), flush=True)
        json.dump(resumen, open(os.path.join(carpeta, "resumen.json"), "w"), indent=1)
    print("terminado", flush=True)
