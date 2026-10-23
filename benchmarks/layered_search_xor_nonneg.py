"""Second "camino" pedido por el codirector para la implementacion fisica de
XOR: una arquitectura mas grande, buscada con el esquema por capas
(topology_layered.py), bajo la restriccion K>=0, b>=0 (sin elemento activo
extra en el acoplamiento, solo resistores pasivos).

El experimento ya documentado en docs/libro (04a_software.tex, acoplamiento
no negativo) solo prueba que la arquitectura minima (n_h=1) no resuelve XOR
bajo esta restriccion -- no que ninguna arquitectura pueda. Este script deja
que la busqueda por capas explore profundidad/ancho/conectividad con los
pesos proyectados a K>=0, b>=0 despues de cada epoca de EP (misma proyeccion
que notebooks/actividad_7_2_hierarquica_y_positiva.ipynb), para ver si una
red mas ancha si lo logra.

Run: python benchmarks/layered_search_xor_nonneg.py
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from oscnet.experiments import general_ep as gep
from oscnet.optimization.evaluation import FidelityConfig
from oscnet.optimization.genetic import GAConfig
from oscnet.optimization.topology_layered import (
    LayeredArchitectureEvaluator,
    LayeredEvalResult,
    LayeredPopulationOptimizer,
    build_layered_emax,
    decode,
    z_to_masks,
)

RNG_SEED = 0
L_MAX = 2
N_H_MAX = 4

XOR_X = np.array([[0.0, 0.0], [0.0, np.pi], [np.pi, 0.0], [np.pi, np.pi]])
XOR_Y = np.array([0, 1, 1, 0])

FAST_XOR = FidelityConfig(name="fast_xor", n_epochs=60, n_samples=None,
                           steps_free=15, steps_nudge=8,
                           t_free=(0.0, 8.0), t_nudge=(0.0, 4.0), weight=1.0)


def _project_nonneg(P: dict) -> None:
    for key in ("W_ih", "W_io", "W_ho", "W_hh", "W_oo", "b_h", "b_o"):
        if key in P:
            np.clip(P[key], 0.0, None, out=P[key])


@dataclass
class NonNegativeLayeredEvaluator(LayeredArchitectureEvaluator):
    """Same as LayeredArchitectureEvaluator, but projects weights and biases
    to the non-negative orthant after init and after every EP epoch."""

    def __call__(self, flat: np.ndarray) -> LayeredEvalResult:
        arch = decode(self.spec, flat)
        masks = z_to_masks(self.spec, flat)
        n_h = self.spec.n_h_flat

        P = gep.init_params(
            self.spec.n_in, n_h, self.spec.n_out, seed=self.seed,
            use_io=False, use_hh=True, use_oo=False,
            mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
        )
        _project_nonneg(P)

        for _ in range(self.fidelity.n_epochs):
            gep.train_epoch(
                self.X, self.y, P, n_h, self.spec.n_out,
                eta=self.eta, beta=self.beta,
                t_free=self.fidelity.t_free, t_nudge=self.fidelity.t_nudge,
                steps_free=self.fidelity.steps_free, steps_nudge=self.fidelity.steps_nudge,
                use_io=False, update_hh=True, update_oo=False,
                mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
            )
            _project_nonneg(P)

        eval_acc, _, _, _ = gep.evaluate(
            self.X, self.y, P, n_h, self.spec.n_out,
            t_span=self.fidelity.t_free, n_steps=self.fidelity.steps_free,
        )
        eval_loss = 1.0 - eval_acc
        n_edges = arch.n_edges()
        n_layers = arch.n_layers()
        J = eval_loss + self.mu1 * n_edges + self.mu1_layers * n_layers

        if self.budget is not None:
            self.budget.spend(self.fidelity.weight)

        return LayeredEvalResult(
            flat=flat.copy(), architecture=arch, fidelity=self.fidelity.name,
            loss=eval_loss, accuracy=eval_acc, n_edges=n_edges, n_layers=n_layers,
            J=J, params=P,
        )


def main() -> None:
    spec = build_layered_emax(n_in=2, n_out=1, l_max=L_MAX, n_h_max=N_H_MAX)
    mu1 = 0.05 / spec.n_emax
    print(f"|E_max|={spec.n_emax}, mu1={mu1:.5f}")

    evaluator = NonNegativeLayeredEvaluator(
        spec, XOR_X, XOR_Y,
        fidelity=FAST_XOR, mu1=mu1, seed=RNG_SEED, eta=0.5, beta=0.3,
    )
    cfg = GAConfig(pop_size=24, g_max=40, g_stall=20, rho0=0.4, seed=RNG_SEED)

    print("Corriendo GA por capas con proyeccion K>=0, b>=0 sobre XOR...")
    t0 = time.perf_counter()
    ga = LayeredPopulationOptimizer(spec, evaluator, cfg)
    result = ga.run()
    dt = time.perf_counter() - t0

    arch = decode(spec, result.best_flat)
    print(f"GA listo en {dt:.1f}s. best_fitness={result.best_fitness:.4f}")
    print(f"Arquitectura ganadora: {arch.n_layers()} capas activas, {arch.n_edges()} aristas")

    # Full re-evaluation with several seeds, same projected-EP protocol, to
    # get a seed-robust accuracy for the winning architecture (not just the
    # single search seed).
    masks = z_to_masks(spec, result.best_flat)
    n_h = spec.n_h_flat
    accs = []
    for seed in range(12):
        P = gep.init_params(
            2, n_h, 1, seed=seed, use_io=False, use_hh=True, use_oo=False,
            mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
        )
        _project_nonneg(P)
        for _ in range(200):
            gep.train_epoch(
                XOR_X, XOR_Y, P, n_h, 1, eta=0.5, beta=0.3,
                t_free=(0.0, 8.0), t_nudge=(0.0, 4.0), steps_free=15, steps_nudge=8,
                use_io=False, update_hh=True, update_oo=False,
                mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
            )
            _project_nonneg(P)
        acc, _, _, _ = gep.evaluate(XOR_X, XOR_Y, P, n_h, 1, t_span=(0.0, 8.0), n_steps=15)
        accs.append(acc)
        print(f"  seed {seed}: acc={acc:.3f}")

    accs = np.array(accs)
    print(f"RESULTADO FINAL -- XOR, K>=0 b>=0, esquema por capas: "
          f"{arch.n_layers()} capas, {arch.n_edges()} aristas, "
          f"{int((accs == 1.0).sum())}/{len(accs)} semillas con exactitud completa, "
          f"media={accs.mean():.3f}")


if __name__ == "__main__":
    main()
