"""Hybrid population + trajectory search over topologies (A5.2 Sec.
`hibrido-topologia`).

Both schemes are built strictly on top of ``genetic.PopulationOptimizer``'s
and ``trajectory.TrajectoryOptimizer``'s public API (``step``/``run``): this
module never reimplements selection, crossover, mutation, or the Metropolis
acceptance rule, per the outer instructions' "keep GA and SA as decoupled
reusable components" requirement, and per Observacion `dos-hibridos`
(distinct from A5.1's memetic scheme, which combined AG on lambda with EP;
here both AG and SA operate on the discrete architecture a).

- Scheme A (Eq. `esquema-a-topologia`): run the GA to completion, then run
  SA only on the ``n_refinar`` best individuals of the final population, as
  a post-processing refinement pass.
- Scheme B (Eq. `esquema-b-topologia`): each GA generation, after the
  standard GA operators (via ``PopulationOptimizer.step``), run ``n_sa``
  steps of SA on a subset (elite or top-k, size <= n_refinar) of that
  generation's best individuals, replacing them with the refined result
  before the next generation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from . import topology as topo
from .evaluation import as_J
from .genetic import GAConfig, GenerationRecord, PopulationOptimizer
from .trajectory import SAConfig, TrajectoryOptimizer


@dataclass
class HybridConfig:
    scheme: Literal["A", "B"] = "B"
    n_refinar: int = 3
    n_sa_steps: int = 10
    selection: Literal["elite", "topk"] = "elite"
    frequency: int = 1  # scheme B: run local search every `frequency` generations
    seed: int = 0


@dataclass
class HybridResult:
    best_z: np.ndarray
    best_fitness: float
    history: list[GenerationRecord] = field(default_factory=list)


class HybridOptimizer:
    def __init__(
        self,
        spec: topo.TopologySpec,
        evaluator,
        ga_config: GAConfig,
        sa_config: SAConfig,
        hybrid_config: HybridConfig,
        budget=None,
    ):
        self.spec = spec
        self.evaluator = evaluator
        self.ga_config = ga_config
        self.sa_config = sa_config
        self.hybrid_config = hybrid_config
        self.budget = budget
        self.ga = PopulationOptimizer(spec, evaluator, ga_config, budget=budget)

    def _eval(self, z: np.ndarray) -> float:
        return as_J(self.evaluator(z))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def _select_indices(self, fitness: np.ndarray) -> np.ndarray:
        cfg = self.hybrid_config
        n = self.ga_config.n_elite if cfg.selection == "elite" else cfg.n_refinar
        n = min(n, cfg.n_refinar, len(fitness))
        order = np.argsort(-fitness)
        return order[:n]

    def _refine_with_sa(self, z: np.ndarray, seed: int) -> tuple[np.ndarray, float]:
        sa_cfg = SAConfig(
            t0=self.sa_config.t0, alpha=self.sa_config.alpha, t_min=self.sa_config.t_min,
            n_stall=max(self.hybrid_config.n_sa_steps, 1), max_iters=self.hybrid_config.n_sa_steps,
            p_add=self.sa_config.p_add, p_rem=self.sa_config.p_rem, p_rew=self.sa_config.p_rew,
            delta_max=self.sa_config.delta_max, delta_min=self.sa_config.delta_min, seed=seed,
        )
        sa = TrajectoryOptimizer(self.spec, self.evaluator, sa_cfg, budget=self.budget)
        result = sa.run(z0=z)
        return result.best_z, result.best_J

    def run(self) -> HybridResult:
        if self.hybrid_config.scheme == "A":
            return self._run_scheme_a()
        return self._run_scheme_b()

    # -- Scheme A: population -> trajectory (post-processing) -------------

    def _run_scheme_a(self) -> HybridResult:
        ga_result = self.ga.run()
        history = list(ga_result.history)

        best_z, best_fit = ga_result.best_z, ga_result.best_fitness
        if ga_result.final_population is not None and not self._budget_exhausted():
            idx = self._select_indices(ga_result.final_fitness)
            for k, i in enumerate(idx):
                if self._budget_exhausted():
                    break
                refined_z, refined_J = self._refine_with_sa(ga_result.final_population[i], seed=self.hybrid_config.seed + k)
                refined_fit = -refined_J
                if refined_fit > best_fit:
                    best_fit = refined_fit
                    best_z = refined_z

        history.append(GenerationRecord(
            generation=len(history), best_fitness=best_fit, mean_fitness=best_fit,
            diversity=0.0, n_evaluations=self.budget.used if self.budget else float("nan"),
        ))
        return HybridResult(best_z=best_z, best_fitness=best_fit, history=history)

    # -- Scheme B: population + trajectory interleaved ---------------------

    def _run_scheme_b(self) -> HybridResult:
        cfg = self.ga_config
        pop = self.ga.init_population()
        fitness = np.array([-self._eval(z) for z in pop])

        best_fitness = float(np.max(fitness))
        best_z = pop[int(np.argmax(fitness))].copy()
        stall = 0
        history: list[GenerationRecord] = [GenerationRecord(
            generation=0, best_fitness=best_fitness, mean_fitness=float(np.mean(fitness)),
            diversity=0.0, n_evaluations=self.budget.used if self.budget else float(len(pop)),
        )]

        for gen in range(1, cfg.g_max + 1):
            if self._budget_exhausted():
                break
            pop, fitness = self.ga.step(pop, fitness)

            if not self._budget_exhausted() and gen % max(self.hybrid_config.frequency, 1) == 0:
                idx = self._select_indices(fitness)
                for k, i in enumerate(idx):
                    if self._budget_exhausted():
                        break
                    refined_z, refined_J = self._refine_with_sa(pop[i], seed=self.hybrid_config.seed + gen * 1000 + k)
                    refined_fit = -refined_J
                    if refined_fit >= fitness[i]:
                        pop[i] = refined_z
                        fitness[i] = refined_fit

            gen_best = float(np.max(fitness))
            if gen_best > best_fitness:
                best_fitness = gen_best
                best_z = pop[int(np.argmax(fitness))].copy()
                stall = 0
            else:
                stall += 1

            history.append(GenerationRecord(
                generation=gen, best_fitness=best_fitness, mean_fitness=float(np.mean(fitness)),
                diversity=0.0, n_evaluations=self.budget.used if self.budget else float("nan"),
            ))
            if stall >= cfg.g_stall:
                break

        return HybridResult(best_z=best_z, best_fitness=best_fitness, history=history)
