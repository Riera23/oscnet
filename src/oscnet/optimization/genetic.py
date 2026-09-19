"""Population metaheuristic: genetic algorithm over z in {0,1}^|E_max|.

Implements A5.2 Sec. "Metaheuristica de poblacion: algoritmo genetico"
(Sec. `poblacion`) in full: Bernoulli(rho0) initialization with feasibility
repair, fitness = -J(a), tournament selection, block crossover (Eq.
`cruce-bloques`, one of the five E_max blocks inherited whole from one
parent), bit-flip mutation p_m=1/|E_max| (Eiben & Smith) interpreted
structurally as add/remove edge followed by repair, elitism
(N_elite individuals carried over unmodified, so max fitness is
non-decreasing), mean pairwise Hamming diversity tracking, and termination
on G_max generations or G_stall stagnation.

Reproducibility: every random draw goes through the single
``numpy.random.Generator`` built from the config's ``seed`` -- no global
``np.random`` state is touched anywhere in this module.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import topology as topo
from .evaluation import EvalResult, SuccessiveHalvingEvaluator, as_J


@dataclass
class GAConfig:
    pop_size: int = 20
    n_elite: int = 2
    tournament_k: int = 3
    p_crossover: float = 0.9
    p_mutation: float | None = None  # None -> 1/|E_max| (Eiben & Smith rule)
    rho0: float = 0.3
    g_max: int = 50
    g_stall: int = 15
    delta_max: int | None = None
    delta_min: int = 1
    seed: int = 0


@dataclass
class GenerationRecord:
    generation: int
    best_fitness: float
    mean_fitness: float
    diversity: float
    n_evaluations: float


@dataclass
class GAResult:
    best_z: np.ndarray
    best_fitness: float
    history: list[GenerationRecord] = field(default_factory=list)
    final_population: np.ndarray | None = None
    final_fitness: np.ndarray | None = None
    promoted_result: EvalResult | None = None


def _hamming_diversity(pop: np.ndarray) -> float:
    """Mean pairwise Hamming distance over the population."""
    n = pop.shape[0]
    if n < 2:
        return 0.0
    total = 0
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            total += int(np.sum(pop[i] != pop[j]))
            count += 1
    return total / count if count else 0.0


def _tournament(rng: np.random.Generator, fitness: np.ndarray, k: int) -> int:
    idx = rng.choice(len(fitness), size=min(k, len(fitness)), replace=False)
    return int(idx[np.argmax(fitness[idx])])


def _block_crossover(spec: topo.TopologySpec, z1: np.ndarray, z2: np.ndarray, rng: np.random.Generator, p_c: float):
    """Eq. cruce-bloques: each of the five E_max blocks is inherited whole
    from parent 1 or parent 2 (child roles swap between the two children)."""
    c1, c2 = z1.copy(), z2.copy()
    if rng.random() >= p_c:
        return c1, c2
    for name in topo.BLOCK_ORDER:
        start, end = spec.block_slices[name]
        if rng.random() < 0.5:
            c1[start:end], c2[start:end] = z2[start:end].copy(), z1[start:end].copy()
    return c1, c2


def _mutate(spec: topo.TopologySpec, z: np.ndarray, rng: np.random.Generator, p_m: float,
            delta_max: int | None, delta_min: int) -> np.ndarray:
    flips = rng.random(spec.n_emax) < p_m
    if not flips.any():
        return z
    z2 = z.copy()
    z2[flips] = 1 - z2[flips]
    arch = topo.decode(spec, z2)
    arch = topo.repair(arch, rng, delta_max=delta_max, delta_min=delta_min)
    return topo.encode(arch)


class PopulationOptimizer:
    """Genetic algorithm over architectures of a fixed ``TopologySpec``.

    ``evaluator(z)`` must return either a plain float J(a) (to minimize) or
    an object exposing a ``.J`` attribute (e.g. ``evaluation.EvalResult``);
    fitness is always ``-J(a)``. Pass a shared ``evaluation.EvaluationBudget``
    (as the evaluator's own budget, or independently) to bound total
    evaluations -- ``run()`` stops issuing new evaluations once
    ``budget.exhausted()`` is True.
    """

    def __init__(
        self, spec: topo.TopologySpec, evaluator, config: GAConfig, budget=None,
        promotion: SuccessiveHalvingEvaluator | None = None, promote_fraction: float = 0.2,
    ):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.budget = budget
        self.rng = np.random.default_rng(config.seed)
        self.p_m = config.p_mutation if config.p_mutation is not None else 1.0 / spec.n_emax
        # Successive-halving promotion (Sec. evaluacion-costo): optional,
        # end-of-run only -- see cambios.md 2026-09-08 "Promocion progresiva
        # de fidelidad" for why end-of-run (not per-generation) was chosen.
        # Independent from ``evaluator`` (which stays at one fixed, usually
        # cheap fidelity for the whole GA search): ``promotion`` re-ranks the
        # top ``promote_fraction`` of the *final* population through a
        # separate, higher-fidelity ladder before reporting the final winner.
        self.promotion = promotion
        self.promote_fraction = promote_fraction

    def _eval(self, z: np.ndarray) -> float:
        return as_J(self.evaluator(z))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def init_population(self) -> np.ndarray:
        pop = np.zeros((self.config.pop_size, self.spec.n_emax), dtype=np.int8)
        for p in range(self.config.pop_size):
            pop[p] = topo.random_feasible_z(
                self.spec, self.rng, rho0=self.config.rho0,
                delta_max=self.config.delta_max, delta_min=self.config.delta_min,
            )
        return pop

    def step(self, pop: np.ndarray, fitness: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """One GA generation: elitism + tournament/crossover/mutation to
        refill the rest of the population. Returns (new_pop, new_fitness).
        Exposed separately from ``run`` so ``hybrid.py`` (scheme B) can
        interleave SA between generations without reimplementing GA
        internals."""
        cfg = self.config
        order = np.argsort(-fitness)
        elite_idx = order[: cfg.n_elite]
        new_pop = [pop[i].copy() for i in elite_idx]
        new_fit = [fitness[i] for i in elite_idx]

        while len(new_pop) < cfg.pop_size:
            i1 = _tournament(self.rng, fitness, cfg.tournament_k)
            i2 = _tournament(self.rng, fitness, cfg.tournament_k)
            c1, c2 = _block_crossover(self.spec, pop[i1], pop[i2], self.rng, cfg.p_crossover)
            c1 = _mutate(self.spec, c1, self.rng, self.p_m, cfg.delta_max, cfg.delta_min)
            c2 = _mutate(self.spec, c2, self.rng, self.p_m, cfg.delta_max, cfg.delta_min)
            for c in (c1, c2):
                if len(new_pop) >= cfg.pop_size:
                    break
                if self._budget_exhausted():
                    new_pop.append(c)
                    new_fit.append(-np.inf)
                    continue
                new_pop.append(c)
                new_fit.append(-self._eval(c))

        new_pop = np.array(new_pop[: cfg.pop_size], dtype=np.int8)
        new_fit = np.array(new_fit[: cfg.pop_size], dtype=float)
        return new_pop, new_fit

    def run(self) -> GAResult:
        cfg = self.config
        pop = self.init_population()
        fitness = np.array([-self._eval(z) for z in pop])

        history: list[GenerationRecord] = []
        best_fitness = float(np.max(fitness))
        best_z = pop[int(np.argmax(fitness))].copy()
        stall = 0

        history.append(GenerationRecord(
            generation=0, best_fitness=best_fitness, mean_fitness=float(np.mean(fitness)),
            diversity=_hamming_diversity(pop), n_evaluations=self.budget.used if self.budget else float(len(pop)),
        ))

        for gen in range(1, cfg.g_max + 1):
            if self._budget_exhausted():
                break
            pop, fitness = self.step(pop, fitness)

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

        promoted_result = None
        if self.promotion is not None and not self._budget_exhausted():
            order = np.argsort(-fitness)
            n = max(1, int(round(len(order) * self.promote_fraction)))
            idx = order[:n]
            cand_zs = [pop[i] for i in idx]
            promoted = self.promotion.run(cand_zs)
            if promoted:
                promoted_result = min(promoted, key=lambda r: r.J)
                best_z = promoted_result.z
                best_fitness = -promoted_result.J

        return GAResult(best_z=best_z, best_fitness=best_fitness, history=history,
                         final_population=pop, final_fitness=fitness, promoted_result=promoted_result)
