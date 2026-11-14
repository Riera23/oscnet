"""Frontera densidad-exactitud bajo EP real, en los cuatro problemas de
dificultad creciente del trabajo (XOR, Iris, MNIST-5, MNIST-10).

No es una busqueda de topologia: para cada nivel de densidad objetivo se
muestrean arquitecturas aleatorias *factibles* (conectividad I-O y grado
minimo garantizados por reparacion, oscnet.optimization.topology.repair),
cada una se entrena desde cero con la receta ya validada de ese problema, y
se repite con varias semillas de arquitectura+inicializacion para tener
media, desvio estandar y rango por nivel de densidad. La pregunta que
responde: cuanto se puede podar antes de perder exactitud, y ese punto
cambia con la dificultad del problema.

Reutiliza, sin modificar:
  - oscnet.optimization.topology.build_emax / random_feasible_z / z_to_masks
  - oscnet.experiments.general_ep.init_params / train_epoch / evaluate

Uso: python3 benchmarks/pareto_densidad_exactitud.py [--problema xor|iris|mnist5|mnist10|all]
"""
from __future__ import annotations

import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field

import numpy as np

from oscnet.experiments import general_ep as gep
from oscnet.optimization.topology import build_emax, random_feasible_z, z_to_masks

DENSITIES = (0.20, 0.35, 0.50, 0.65, 0.80, 1.00)


def stratified_subsample(X, y, classes, n_per_class, seed=0):
    rng = np.random.default_rng(seed)
    idxs = []
    for c in classes:
        ci = np.where(y == c)[0]
        idxs.append(rng.choice(ci, size=min(n_per_class, len(ci)), replace=False))
    idxs = np.concatenate(idxs)
    rng.shuffle(idxs)
    return X[idxs], y[idxs]


def to_phase_robust(Z, lo, hi):
    return np.pi * np.clip((Z - lo) / (hi - lo), 0.0, 1.0)


@dataclass
class ProblemConfig:
    name: str
    n_in: int
    n_h: int
    n_out: int
    eta: float
    beta: float
    epochs: int
    t_free: tuple
    t_nudge: tuple
    steps_free: int
    steps_nudge: int
    n_seeds: int
    data: dict = field(default_factory=dict)  # filled by load_data()


def load_xor():
    rng = np.random.default_rng(0)
    base = np.array([[0, 0], [0, 1], [1, 0], [1, 1]]) * np.pi
    y_base = np.array([0, 1, 1, 0])
    X = np.repeat(base, 20, axis=0) + rng.normal(scale=0.12, size=(80, 2))
    y = np.repeat(y_base, 20)
    idx = rng.permutation(80)
    X, y = X[idx], y[idx]
    Xtr, ytr, Xte, yte = X[:60], y[:60], X[60:], y[60:]
    return {"Xtr": Xtr, "ytr": ytr, "Xte": Xte, "yte": yte}


def load_iris():
    from sklearn.datasets import load_iris as _load_iris
    from sklearn.model_selection import train_test_split
    d = _load_iris()
    Xraw, y = d.data, d.target
    lo, hi = Xraw.min(axis=0), Xraw.max(axis=0)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        Xraw, y, test_size=38, random_state=0, stratify=y
    )
    Xtr = np.pi * (Xtr_raw - lo) / (hi - lo)
    Xte = np.pi * (Xte_raw - lo) / (hi - lo)
    return {"Xtr": Xtr, "ytr": ytr, "Xte": Xte, "yte": yte}


def load_mnist(n_classes: int, n_per_class: int, test_size: float = 0.2, n_components: int = 30, split_seed: int = 0):
    from sklearn.datasets import fetch_openml
    from sklearn.decomposition import PCA
    from sklearn.model_selection import train_test_split

    mnist = fetch_openml("mnist_784", version=1, as_frame=False, cache=True)
    X_all, y_all = mnist.data.astype(float), mnist.target.astype(int)
    X5, y5 = stratified_subsample(X_all, y_all, range(n_classes), n_per_class, seed=0)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X5, y5, test_size=test_size, random_state=split_seed, stratify=y5
    )
    pca = PCA(n_components=n_components, whiten=True, random_state=0).fit(Xtr_raw)
    Ztr, Zte = pca.transform(Xtr_raw), pca.transform(Xte_raw)
    lo, hi = np.percentile(Ztr, 2, axis=0), np.percentile(Ztr, 98, axis=0)
    Xtr, Xte = to_phase_robust(Ztr, lo, hi), to_phase_robust(Zte, lo, hi)
    return {"Xtr": Xtr, "ytr": ytr, "Xte": Xte, "yte": yte}


def ventanas_4x4(X784: np.ndarray) -> np.ndarray:
    """Intensidad media de cada ventana 4x4 con paso 2 sobre 28x28 (13x13 = 169 valores), en [0, 1]."""
    img = X784.reshape(-1, 28, 28) / 255.0
    out = np.empty((len(img), 13, 13))
    for i in range(13):
        for j in range(13):
            out[:, i, j] = img[:, 2 * i:2 * i + 4, 2 * j:2 * j + 4].mean(axis=(1, 2))
    return out.reshape(len(img), 169)


def load_mnist_espacial(n_classes: int, n_per_class: int, test_size: float = 0.2, split_seed: int = 0):
    """MNIST-5/10 con entradas espaciales: ventanas 4x4 solapadas, theta = pi * intensidad."""
    from sklearn.datasets import fetch_openml
    from sklearn.model_selection import train_test_split

    mnist = fetch_openml("mnist_784", version=1, as_frame=False, cache=True)
    X_all, y_all = mnist.data.astype(float), mnist.target.astype(int)
    X5, y5 = stratified_subsample(X_all, y_all, range(n_classes), n_per_class, seed=0)
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(
        X5, y5, test_size=test_size, random_state=split_seed, stratify=y5
    )
    Xtr, Xte = np.pi * ventanas_4x4(Xtr_raw), np.pi * ventanas_4x4(Xte_raw)
    return {"Xtr": Xtr, "ytr": ytr, "Xte": Xte, "yte": yte}


def mascara_local_3x3(n_in_grilla: int = 13, n_h_grilla: int = 6, ventana: int = 3, paso: int = 2) -> np.ndarray:
    """Máscara (entradas x ocultas) de conexión local: cada oculta (a, b) recibe la ventana de 3x3 en (2a, 2b)."""
    n_in = n_in_grilla * n_in_grilla
    m = np.zeros((n_in, n_h_grilla * n_h_grilla), dtype=bool)
    for a in range(n_h_grilla):
        for b in range(n_h_grilla):
            h = a * n_h_grilla + b
            for r in range(paso * a, paso * a + ventana):
                for c in range(paso * b, paso * b + ventana):
                    m[r * n_in_grilla + c, h] = True
    return m


def mascaras_espaciales(tamanos, ventanas, pasos, n_out):
    """Red espacial ordenada: capas de grilla cuadrada, cada unidad conectada a una ventana de la capa anterior.

    tamanos = [lado de la entrada, lado capa oculta 1, ..., lado capa oculta L]
    ventanas[l], pasos[l] = lado de la ventana y paso con que la capa l+1 mira a la capa l.
    Solo hay conexiones entre capas consecutivas, ninguna dentro de una capa y no hay conexion
    directa entrada-salida. Las salidas se conectan a todas las unidades de la ultima capa.
    Verifica que cada capa cubra completamente a la anterior.
    """
    n_in = tamanos[0] ** 2
    offs = np.cumsum([0] + [t ** 2 for t in tamanos[1:]])
    n_h = int(offs[-1])
    mih = np.zeros((n_in, n_h), dtype=bool)
    mhh = np.zeros((n_h, n_h), dtype=bool)
    for l in range(len(tamanos) - 1):
        prev, act, w, s = tamanos[l], tamanos[l + 1], ventanas[l], pasos[l]
        if (prev - w) % s != 0 or act != (prev - w) // s + 1:
            raise ValueError(f"capa {l + 1}: la ventana {w} con paso {s} no cubre {prev}x{prev} o da {act}x{act}")
        cubierto = np.zeros(prev * prev, dtype=bool)
        for a in range(act):
            for b in range(act):
                u = offs[l] + a * act + b  # indice de la unidad en la capa l+1 (sin contar la entrada)
                for r in range(s * a, s * a + w):
                    for c in range(s * b, s * b + w):
                        j = r * prev + c
                        cubierto[j] = True
                        if l == 0:
                            mih[j, u] = True
                        else:
                            i = offs[l - 1] + j
                            mhh[i, u] = mhh[u, i] = True
        if not cubierto.all():
            raise ValueError(f"capa {l + 1} deja {(~cubierto).sum()} unidades de la capa anterior afuera")
    mho = np.zeros((n_h, n_out), dtype=bool)
    mho[int(offs[-2]):int(offs[-1]), :] = True
    return {"mask_ih": mih, "mask_hh": mhh, "mask_ho": mho}, n_h


def build_configs() -> dict[str, ProblemConfig]:
    return {
        "xor": ProblemConfig(
            name="xor", n_in=2, n_h=4, n_out=1, eta=0.6, beta=0.35, epochs=250,
            t_free=(0.0, 12.0), t_nudge=(0.0, 6.0), steps_free=80, steps_nudge=40,
            n_seeds=10, data=load_xor(),
        ),
        "iris": ProblemConfig(
            name="iris", n_in=4, n_h=5, n_out=3, eta=1.5, beta=0.4, epochs=180,
            t_free=(0.0, 10.0), t_nudge=(0.0, 5.0), steps_free=50, steps_nudge=25,
            n_seeds=10, data=load_iris(),
        ),
        "mnist5": ProblemConfig(
            name="mnist5", n_in=30, n_h=20, n_out=5, eta=1.2, beta=0.3, epochs=70,
            t_free=(0.0, 8.0), t_nudge=(0.0, 4.0), steps_free=60, steps_nudge=30,
            n_seeds=5, data=load_mnist(5, 300),
        ),
        "mnist10": ProblemConfig(
            name="mnist10", n_in=100, n_h=35, n_out=10, eta=1.2, beta=0.3, epochs=60,
            t_free=(0.0, 8.0), t_nudge=(0.0, 4.0), steps_free=60, steps_nudge=30,
            n_seeds=5, data=load_mnist(10, 300, n_components=100),
        ),
    }


def train_one(cfg: ProblemConfig, density: float, seed: int) -> dict:
    spec = build_emax(cfg.n_in, cfg.n_h, cfg.n_out)
    rng = np.random.default_rng(1000 * int(density * 100) + seed)
    z = random_feasible_z(spec, rng, rho0=density)
    masks = z_to_masks(spec, z)
    n_edges = int(z.sum())

    Xtr, ytr, Xte, yte = cfg.data["Xtr"], cfg.data["ytr"], cfg.data["Xte"], cfg.data["yte"]
    P = gep.init_params(
        cfg.n_in, cfg.n_h, cfg.n_out, seed=seed,
        use_io=True, use_hh=True, use_oo=True,
        mask_ih=masks["mask_ih"], mask_io=masks["mask_io"], mask_ho=masks["mask_ho"],
        mask_hh=masks["mask_hh"], mask_oo=masks["mask_oo"],
    )
    for _ in range(cfg.epochs):
        gep.train_epoch(
            Xtr, ytr, P, cfg.n_h, cfg.n_out, eta=cfg.eta, beta=cfg.beta,
            t_free=cfg.t_free, t_nudge=cfg.t_nudge,
            steps_free=cfg.steps_free, steps_nudge=cfg.steps_nudge,
            use_io=True, update_hh=True, update_oo=True,
            mask_ih=masks["mask_ih"], mask_io=masks["mask_io"], mask_ho=masks["mask_ho"],
            mask_hh=masks["mask_hh"], mask_oo=masks["mask_oo"],
        )
    acc_tr, _, _, _ = gep.evaluate(Xtr, ytr, P, cfg.n_h, cfg.n_out, t_span=cfg.t_free, n_steps=cfg.steps_free)
    acc_te, _, _, _ = gep.evaluate(Xte, yte, P, cfg.n_h, cfg.n_out, t_span=cfg.t_free, n_steps=cfg.steps_free)
    return {"density": density, "seed": seed, "n_edges": n_edges, "e_max": spec.n_emax,
            "acc_train": acc_tr, "acc_test": acc_te}


def _worker(args):
    cfg, density, seed = args
    return train_one(cfg, density, seed)


def run_problem(cfg: ProblemConfig, workers: int = 8) -> list[dict]:
    jobs = [(cfg, d, s) for d in DENSITIES for s in range(cfg.n_seeds)]
    t0 = time.perf_counter()
    results = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for r in ex.map(_worker, jobs):
            results.append(r)
            print(f"  [{cfg.name}] densidad={r['density']:.2f} semilla={r['seed']} "
                  f"aristas={r['n_edges']}/{r['e_max']} acc_test={r['acc_test']:.3f}", flush=True)
    print(f"[{cfg.name}] listo en {time.perf_counter()-t0:.1f}s ({len(jobs)} corridas)")
    return results


def summarize(results: list[dict]) -> list[dict]:
    out = []
    for d in DENSITIES:
        rs = [r for r in results if r["density"] == d]
        acc = np.array([r["acc_test"] for r in rs])
        out.append({
            "density": d, "n": len(rs),
            "mean_acc_test": float(acc.mean()), "std_acc_test": float(acc.std()),
            "min_acc_test": float(acc.min()), "max_acc_test": float(acc.max()),
            "mean_edges": float(np.mean([r["n_edges"] for r in rs])),
            "e_max": rs[0]["e_max"],
        })
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--problema", default="all", choices=["xor", "iris", "mnist5", "mnist10", "all"])
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    configs = build_configs()
    problems = list(configs) if args.problema == "all" else [args.problema]

    all_raw, all_summary = {}, {}
    for name in problems:
        cfg = configs[name]
        print(f"\n=== {name}: n_in={cfg.n_in} n_h={cfg.n_h} n_out={cfg.n_out} ===")
        raw = run_problem(cfg, workers=args.workers)
        summ = summarize(raw)
        all_raw[name] = raw
        all_summary[name] = summ
        print(f"\n--- resumen {name} ---")
        for s in summ:
            print(f"  densidad {s['density']*100:.0f}%  n={s['n']}  "
                  f"acc_test = {s['mean_acc_test']:.3f} +- {s['std_acc_test']:.3f}  "
                  f"(min {s['min_acc_test']:.3f}, max {s['max_acc_test']:.3f})  "
                  f"aristas~{s['mean_edges']:.0f}/{s['e_max']}")

    with open("benchmarks/pareto_densidad_exactitud_resultados.json", "w") as f:
        json.dump({"raw": all_raw, "summary": all_summary}, f, indent=2)
    print("\nResultados guardados en benchmarks/pareto_densidad_exactitud_resultados.json")


if __name__ == "__main__":
    main()
