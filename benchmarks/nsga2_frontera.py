"""Frente de Pareto real (NSGA-II, oscnet.optimization.nsga2) para Iris,
MNIST-5 y MNIST-10, con el mismo evaluador bilevel (EP real) y las mismas
arquitecturas base que benchmarks/pareto_densidad_exactitud.py, para
contrastar la frontera de muestreo aleatorio por densidad con la que
encuentra una búsqueda dirigida por exactitud y numero de aristas.

Uso: python3 benchmarks/nsga2_frontera.py --problema iris|mnist5|mnist10|all
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np

from oscnet.optimization.evaluation import ArchitectureEvaluator, FidelityConfig
from oscnet.optimization.nsga2 import NSGA2Config, NSGA2Optimizer
from oscnet.optimization.topology import build_emax

from pareto_densidad_exactitud import load_iris, load_mnist


def build_problem(name: str):
    if name == "iris":
        data = load_iris()
        spec = build_emax(n_in=4, n_h=5, n_out=3)
        fidelity = FidelityConfig(name="iris", n_epochs=20, n_samples=None,
                                   steps_free=50, steps_nudge=25, t_free=(0, 10), t_nudge=(0, 5))
        pop_size, g_max = 20, 40
    elif name == "mnist5":
        data = load_mnist(5, 300)
        spec = build_emax(n_in=30, n_h=20, n_out=5)
        fidelity = FidelityConfig(name="mnist5", n_epochs=2, n_samples=200,
                                   steps_free=20, steps_nudge=10, t_free=(0, 8), t_nudge=(0, 4))
        pop_size, g_max = 24, 40
    elif name == "mnist10":
        data = load_mnist(10, 300)
        spec = build_emax(n_in=30, n_h=20, n_out=10)
        fidelity = FidelityConfig(name="mnist10", n_epochs=2, n_samples=200,
                                   steps_free=20, steps_nudge=10, t_free=(0, 8), t_nudge=(0, 4))
        pop_size, g_max = 24, 40
    else:
        raise ValueError(name)
    X, y = data["Xtr"], data["ytr"]
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=fidelity, mu1=0.0, mu2=0.0, mu3=0.0, seed=0)
    return spec, evaluator, pop_size, g_max


def run(name: str) -> dict:
    spec, evaluator, pop_size, g_max = build_problem(name)
    print(f"=== {name}: |E_max|={spec.n_emax} pop={pop_size} g_max={g_max} ===", flush=True)
    cfg = NSGA2Config(pop_size=pop_size, g_max=g_max, rho0=0.3, seed=0)
    t0 = time.perf_counter()
    nsga = NSGA2Optimizer(spec, evaluator, cfg)
    result = nsga.run()
    dt = time.perf_counter() - t0
    front = sorted({(int(ind.objectives[1]), round(1 - ind.objectives[0], 4)) for ind in result.pareto_front})
    print(f"[{name}] listo en {dt:.1f}s. Frente de Pareto (aristas, exactitud):")
    for n_edges, acc in front:
        print(f"  aristas={n_edges:4d}/{spec.n_emax}  exactitud(entrenamiento, fidelidad reducida)={acc:.3f}")
    return {"problema": name, "e_max": spec.n_emax, "tiempo_s": dt, "frente": front}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--problema", default="all", choices=["iris", "mnist5", "mnist10", "all"])
    args = ap.parse_args()
    problems = ["iris", "mnist5", "mnist10"] if args.problema == "all" else [args.problema]
    results = [run(p) for p in problems]
    with open("nsga2_frontera_resultados.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nResultados guardados en benchmarks/nsga2_frontera_resultados.json")


if __name__ == "__main__":
    main()
