"""Artificial Bee Colony over z in {0,1}^|E_max|: another alternative
topology metaheuristic, built on the same neighborhood operators
``trajectory.py`` uses for simulated annealing (``add_edge``/``remove_edge``/
``rewire_edge``) rather than reimplementing a distinct move set, and the
same ``evaluator(z)`` contract as
``genetic.PopulationOptimizer``/``trajectory.TrajectoryOptimizer``.

Standard three-phase ABC loop over a population of food sources (each a
candidate architecture):

- **Employed bees**: every source proposes one neighbor (a random structural
  move) and greedily replaces itself if the neighbor is better.
- **Onlooker bees**: the same neighbor-and-greedily-replace step, but
  applied to sources chosen with probability proportional to fitness
  (roulette wheel) -- concentrates search effort on promising sources.
- **Scout bees**: a source that has gone ``limit`` consecutive trials
  without improving is abandoned and replaced by a fresh random source
  (the mechanism that keeps ABC from stagnating on a local optimum).

Reproducibility: all randomness flows through one ``numpy.random.Generator``
seeded from ``ABCConfig.seed``.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import topology as topo
from .evaluation import as_J
from .genetic import GenerationRecord, _hamming_diversity


@dataclass
class ABCConfig:
    n_sources: int = 20
    limit: int = 10  # trials without improvement before a source is abandoned
    g_max: int = 50
    g_stall: int = 15
    p_add: float = 1.0 / 3
    p_rem: float = 1.0 / 3
    p_rew: float = 1.0 / 3
    rho0: float = 0.3  # scout-replacement initial edge density
    delta_max: int | None = None
    delta_min: int = 1
    seed: int = 0


@dataclass
class ABCResult:
    best_z: np.ndarray
    best_fitness: float
    history: list[GenerationRecord] = field(default_factory=list)
    final_population: np.ndarray | None = None
    final_fitness: np.ndarray | None = None


class BeeColonyOptimizer:
    """ABC over architectures of a fixed ``TopologySpec``. Same
    ``evaluator(z)`` contract as ``genetic.PopulationOptimizer``; fitness is
    ``-J(a)``.
    """

    def __init__(self, spec: topo.TopologySpec, evaluator, config: ABCConfig, budget=None):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.budget = budget
        self.rng = np.random.default_rng(config.seed)

    def _eval(self, z: np.ndarray) -> float:
        return as_J(self.evaluator(z))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def _random_source(self) -> np.ndarray:
        return topo.random_feasible_z(
            self.spec, self.rng, rho0=self.config.rho0,
            delta_max=self.config.delta_max, delta_min=self.config.delta_min,
        )

    def _neighbor(self, z: np.ndarray) -> np.ndarray:
        cfg = self.config
        arch = topo.decode(self.spec, z)
        weights = np.array([cfg.p_add, cfg.p_rem, cfg.p_rew], dtype=float)
        weights = weights / weights.sum()
        move = self.rng.choice(3, p=weights)
        if move == 0:
            new_arch = topo.add_edge(arch, self.rng, delta_max=cfg.delta_max)
        elif move == 1:
            new_arch = topo.remove_edge(arch, self.rng, delta_min=cfg.delta_min)
        else:
            new_arch = topo.rewire_edge(arch, self.rng, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
        return z if new_arch is None else topo.encode(new_arch)

    def _try_improve(self, z: np.ndarray, J: float) -> tuple[np.ndarray, float, bool]:
        z_new = self._neighbor(z)
        if np.array_equal(z_new, z):
            return z, J, False
        J_new = self._eval(z_new)
        if J_new < J:
            return z_new, J_new, True
        return z, J, False

    def run(self) -> ABCResult:
        cfg = self.config
        pop = np.array([self._random_source() for _ in range(cfg.n_sources)])
        costs = np.array([self._eval(z) for z in pop])
        trials = np.zeros(cfg.n_sources, dtype=int)

        best_idx = int(np.argmin(costs))
        best_z, best_J = pop[best_idx].copy(), float(costs[best_idx])
        stall = 0

        def _fitness() -> np.ndarray:
            return -costs

        history = [GenerationRecord(
            generation=0, best_fitness=-best_J, mean_fitness=float(np.mean(_fitness())),
            diversity=_hamming_diversity(pop), n_evaluations=self.budget.used if self.budget else float(len(pop)),
        )]

        for gen in range(1, cfg.g_max + 1):
            if self._budget_exhausted():
                break

            # Employed bees: every source tries one neighbor.
            for i in range(cfg.n_sources):
                if self._budget_exhausted():
                    break
                z_new, J_new, improved = self._try_improve(pop[i], costs[i])
                if improved:
                    pop[i], costs[i], trials[i] = z_new, J_new, 0
                else:
                    trials[i] += 1

            # Onlooker bees: roulette-wheel selection proportional to
            # fitness (shifted positive), same neighbor-and-replace step.
            fit = _fitness()
            fit_shifted = fit - fit.min() + 1e-9
            probs = fit_shifted / fit_shifted.sum()
            for _ in range(cfg.n_sources):
                if self._budget_exhausted():
                    break
                i = int(self.rng.choice(cfg.n_sources, p=probs))
                z_new, J_new, improved = self._try_improve(pop[i], costs[i])
                if improved:
                    pop[i], costs[i], trials[i] = z_new, J_new, 0
                else:
                    trials[i] += 1

            # Scout bees: abandon stagnant sources.
            for i in range(cfg.n_sources):
                if trials[i] >= cfg.limit and not self._budget_exhausted():
                    pop[i] = self._random_source()
                    costs[i] = self._eval(pop[i])
                    trials[i] = 0

            gen_best_idx = int(np.argmin(costs))
            gen_best_J = float(costs[gen_best_idx])
            if gen_best_J < best_J:
                best_J = gen_best_J
                best_z = pop[gen_best_idx].copy()
                stall = 0
            else:
                stall += 1

            history.append(GenerationRecord(
                generation=gen, best_fitness=-best_J, mean_fitness=float(np.mean(_fitness())),
                diversity=_hamming_diversity(pop),
                n_evaluations=self.budget.used if self.budget else float((gen + 1) * len(pop)),
            ))
            if stall >= cfg.g_stall:
                break

        return ABCResult(best_z=best_z, best_fitness=-best_J, history=history,
                          final_population=pop, final_fitness=_fitness())
