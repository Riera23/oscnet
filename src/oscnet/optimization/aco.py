"""Ant Colony Optimization over z in {0,1}^|E_max|: an alternative
topology metaheuristic to ``genetic.PopulationOptimizer``/
``trajectory.TrajectoryOptimizer``, built on the same primitives
(``topology.py``'s encode/decode/repair) and the same ``evaluator(z)``
contract, so it can be dropped into anything that currently takes a GA or
SA optimizer.

Per-edge pheromone ``tau_e`` biases the probability that an ant includes
edge ``e`` in its candidate architecture (no separate heuristic term
``eta_e`` -- there is no a priori reason to prefer one edge of E_max over
another before any pheromone has accumulated, unlike e.g. shortest-path ACO
where edge length gives a natural heuristic). Pheromone evaporates every
generation and is deposited by the generation's best ant(s), proportional
to solution quality (``1 / (1 + J)``) -- the standard elitist-AS update.

Reproducibility: all randomness flows through one ``numpy.random.Generator``
seeded from ``ACOConfig.seed``.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import topology as topo
from .evaluation import EvalResult, as_J
from .genetic import GenerationRecord, _hamming_diversity


@dataclass
class ACOConfig:
    n_ants: int = 20
    g_max: int = 50
    g_stall: int = 15
    rho: float = 0.15  # pheromone evaporation rate
    tau0: float = 1.0  # initial pheromone per edge
    tau_min: float = 0.05
    tau_max: float = 5.0
    alpha: float = 1.0  # pheromone influence (probability ~ tau^alpha / (tau^alpha + 1))
    n_elitist: int = 1  # how many of the generation's best ants deposit pheromone
    rho0_floor: float = 0.05  # minimum inclusion probability, keeps exploration alive
    delta_max: int | None = None
    delta_min: int = 1
    seed: int = 0


@dataclass
class ACOResult:
    best_z: np.ndarray
    best_fitness: float
    history: list[GenerationRecord] = field(default_factory=list)
    final_population: np.ndarray | None = None
    final_fitness: np.ndarray | None = None


class AntColonyOptimizer:
    """ACO over architectures of a fixed ``TopologySpec``. Same
    ``evaluator(z)`` contract as ``genetic.PopulationOptimizer`` (float J,
    or an object with a ``.J`` attribute); fitness is ``-J(a)``.
    """

    def __init__(self, spec: topo.TopologySpec, evaluator, config: ACOConfig, budget=None):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.budget = budget
        self.rng = np.random.default_rng(config.seed)
        self.tau = np.full(spec.n_emax, config.tau0)

    def _eval(self, z: np.ndarray) -> float:
        return as_J(self.evaluator(z))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def _inclusion_prob(self) -> np.ndarray:
        cfg = self.config
        t = self.tau**cfg.alpha
        p = t / (t + 1.0)
        return np.clip(p, cfg.rho0_floor, 1.0 - cfg.rho0_floor)

    def _construct_ant(self) -> np.ndarray:
        p = self._inclusion_prob()
        z = (self.rng.random(self.spec.n_emax) < p).astype(np.int8)
        arch = topo.decode(self.spec, z)
        arch = topo.repair(arch, self.rng, delta_max=self.config.delta_max, delta_min=self.config.delta_min)
        return topo.encode(arch)

    def run(self) -> ACOResult:
        cfg = self.config
        pop = np.array([self._construct_ant() for _ in range(cfg.n_ants)])
        fitness = np.array([-self._eval(z) for z in pop])

        best_fitness = float(np.max(fitness))
        best_z = pop[int(np.argmax(fitness))].copy()
        stall = 0
        history = [GenerationRecord(
            generation=0, best_fitness=best_fitness, mean_fitness=float(np.mean(fitness)),
            diversity=_hamming_diversity(pop), n_evaluations=self.budget.used if self.budget else float(len(pop)),
        )]

        for gen in range(1, cfg.g_max + 1):
            if self._budget_exhausted():
                break

            # Evaporation.
            self.tau *= (1.0 - cfg.rho)
            self.tau = np.clip(self.tau, cfg.tau_min, cfg.tau_max)

            # Elitist deposit: the n_elitist best ants of THIS generation
            # reinforce the edges they used, weighted by solution quality.
            order = np.argsort(-fitness)
            for i in order[: cfg.n_elitist]:
                z = pop[i]
                quality = 1.0 / (1.0 + max(0.0, -fitness[i]))
                self.tau[z.astype(bool)] += quality
            self.tau = np.clip(self.tau, cfg.tau_min, cfg.tau_max)

            new_pop = []
            new_fit = []
            for _ in range(cfg.n_ants):
                if self._budget_exhausted():
                    new_pop.append(pop[0])
                    new_fit.append(-np.inf)
                    continue
                z = self._construct_ant()
                new_pop.append(z)
                new_fit.append(-self._eval(z))
            pop = np.array(new_pop, dtype=np.int8)
            fitness = np.array(new_fit, dtype=float)

            gen_best = float(np.max(fitness))
            if gen_best > best_fitness:
                best_fitness = gen_best
                best_z = pop[int(np.argmax(fitness))].copy()
                stall = 0
            else:
                stall += 1

            history.append(GenerationRecord(
                generation=gen, best_fitness=best_fitness, mean_fitness=float(np.mean(fitness)),
                diversity=_hamming_diversity(pop),
                n_evaluations=self.budget.used if self.budget else float((gen + 1) * len(pop)),
            ))
            if stall >= cfg.g_stall:
                break

        return ACOResult(best_z=best_z, best_fitness=best_fitness, history=history,
                          final_population=pop, final_fitness=fitness)
