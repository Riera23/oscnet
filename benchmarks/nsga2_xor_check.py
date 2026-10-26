"""Comprobacion de funcionamiento de NSGA-II (src/oscnet/optimization/nsga2.py)
sobre XOR, en el mismo espiritu que las comprobaciones de recocido/hibridos
ya existentes: una corrida rapida sobre un problema chico, no una busqueda
exhaustiva. Reporta el frente de Pareto real (exactitud vs. numero de
aristas) para documentar en el libro el resultado de programar NSGA-II,
mencionado en el diseno pero no implementado hasta ahora.

Uso: python3 benchmarks/nsga2_xor_check.py
"""
from __future__ import annotations

import numpy as np

from oscnet.optimization.evaluation import STANDARD, ArchitectureEvaluator
from oscnet.optimization.nsga2 import NSGA2Config, NSGA2Optimizer
from oscnet.optimization.topology import build_emax


def load_xor():
    rng = np.random.default_rng(0)
    base = np.array([[0, 0], [0, 1], [1, 0], [1, 1]]) * np.pi
    y_base = np.array([0, 1, 1, 0])
    X = np.repeat(base, 20, axis=0) + rng.normal(scale=0.12, size=(80, 2))
    y = np.repeat(y_base, 20)
    return X, y


def main() -> None:
    spec = build_emax(n_in=2, n_h=4, n_out=1)
    X, y = load_xor()
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=STANDARD, mu1=0.0, mu2=0.0, mu3=0.0, seed=0)

    cfg = NSGA2Config(pop_size=20, g_max=30, rho0=0.3, seed=0)
    nsga = NSGA2Optimizer(spec, evaluator, cfg)
    result = nsga.run()

    print(f"|E_max|={spec.n_emax}")
    print(f"Tamano del frente de Pareto final: {len(result.pareto_front)}")
    print("Frente de Pareto (aristas -> exactitud):")
    for ind in result.pareto_front:
        err, n_edges = ind.objectives
        print(f"  aristas={int(n_edges):2d}  exactitud={1-err:.3f}")
    print(f"Evolucion del tamano del frente (primeras/ultimas 5 generaciones): "
          f"{result.history_front_size[:5]} ... {result.history_front_size[-5:]}")


if __name__ == "__main__":
    main()
