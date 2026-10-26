"""NSGA-II over architectures of a fixed ``TopologySpec``: the multiobjective
alternative to the weighted-sum criterion ``J(a)`` of ``evaluation.py``,
mentioned in the thesis as discussed during design but not programmed until
now. Two objectives, both minimized: the error rate ``1-A(a)`` and the
number of edges ``|E(a)|`` (the same two terms ``J(a)`` scalarizes with
``mu1``). Reuses, unmodified, ``topology.py``'s feasible-architecture
sampling/repair and ``genetic.py``'s block crossover and bit-flip mutation
-- only selection and survival change (non-dominated sorting + crowding
distance instead of a single scalar fitness and tournament-by-fitness).

Reference: Deb, Pratap, Agarwal and Meyarivan, "A fast and elitist
multiobjective genetic algorithm: NSGA-II", IEEE TEC 6(2), 2002.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import topology as topo
from .genetic import _block_crossover, _mutate


@dataclass
class NSGA2Config:
    pop_size: int = 20
    p_crossover: float = 0.9
    p_mutation: float | None = None  # None -> 1/|E_max|
    rho0: float = 0.3
    g_max: int = 50
    delta_max: int | None = None
    delta_min: int = 1
    seed: int = 0


@dataclass
class NSGA2Individual:
    z: np.ndarray
    objectives: tuple[float, float]  # (1 - accuracy, n_edges), both minimized


@dataclass
class NSGA2Result:
    pareto_front: list[NSGA2Individual]
    history_front_size: list[int] = field(default_factory=list)


def _dominates(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return all(ai <= bi for ai, bi in zip(a, b)) and any(ai < bi for ai, bi in zip(a, b))


def fast_non_dominated_sort(objs: list[tuple[float, float]]) -> list[list[int]]:
    n = len(objs)
    dominated_by: list[list[int]] = [[] for _ in range(n)]
    domination_count = [0] * n
    fronts: list[list[int]] = [[]]
    for p in range(n):
        for q in range(n):
            if p == q:
                continue
            if _dominates(objs[p], objs[q]):
                dominated_by[p].append(q)
            elif _dominates(objs[q], objs[p]):
                domination_count[p] += 1
        if domination_count[p] == 0:
            fronts[0].append(p)
    i = 0
    while fronts[i]:
        next_front = []
        for p in fronts[i]:
            for q in dominated_by[p]:
                domination_count[q] -= 1
                if domination_count[q] == 0:
                    next_front.append(q)
        i += 1
        fronts.append(next_front)
    return fronts[:-1]


def crowding_distance(objs: list[tuple[float, float]], front: list[int]) -> dict[int, float]:
    dist = {i: 0.0 for i in front}
    if len(front) <= 2:
        for i in front:
            dist[i] = float("inf")
        return dist
    n_obj = len(objs[0])
    for m in range(n_obj):
        front_sorted = sorted(front, key=lambda i: objs[i][m])
        dist[front_sorted[0]] = float("inf")
        dist[front_sorted[-1]] = float("inf")
        lo, hi = objs[front_sorted[0]][m], objs[front_sorted[-1]][m]
        span = hi - lo
        if span == 0:
            continue
        for k in range(1, len(front_sorted) - 1):
            i = front_sorted[k]
            dist[i] += (objs[front_sorted[k + 1]][m] - objs[front_sorted[k - 1]][m]) / span
    return dist


class NSGA2Optimizer:
    """``evaluator(z)`` must return an object with ``.accuracy`` and
    ``.n_edges`` (e.g. ``evaluation.EvalResult``)."""

    def __init__(self, spec: topo.TopologySpec, evaluator, config: NSGA2Config):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.rng = np.random.default_rng(config.seed)
        self.p_m = config.p_mutation if config.p_mutation is not None else 1.0 / spec.n_emax

    def _objectives(self, z: np.ndarray) -> tuple[float, float]:
        r = self.evaluator(z)
        return (1.0 - r.accuracy, float(r.n_edges))

    def init_population(self) -> np.ndarray:
        cfg = self.config
        return np.array([
            topo.random_feasible_z(self.spec, self.rng, rho0=cfg.rho0,
                                    delta_max=cfg.delta_max, delta_min=cfg.delta_min)
            for _ in range(cfg.pop_size)
        ])

    def _tournament_by_rank_crowding(self, rank: dict[int, int], crowd: dict[int, float], n: int) -> int:
        i1, i2 = self.rng.integers(0, n), self.rng.integers(0, n)
        if rank[i1] != rank[i2]:
            return i1 if rank[i1] < rank[i2] else i2
        return i1 if crowd[i1] > crowd[i2] else i2

    def run(self) -> NSGA2Result:
        cfg = self.config
        pop = self.init_population()
        objs = [self._objectives(z) for z in pop]
        history = []

        for _ in range(cfg.g_max):
            fronts = fast_non_dominated_sort(objs)
            rank = {i: r for r, front in enumerate(fronts) for i in front}
            crowd: dict[int, float] = {}
            for front in fronts:
                crowd.update(crowding_distance(objs, front))

            n = len(pop)
            offspring = []
            while len(offspring) < cfg.pop_size:
                i1 = self._tournament_by_rank_crowding(rank, crowd, n)
                i2 = self._tournament_by_rank_crowding(rank, crowd, n)
                c1, c2 = _block_crossover(self.spec, pop[i1], pop[i2], self.rng, cfg.p_crossover)
                c1 = _mutate(self.spec, c1, self.rng, self.p_m, cfg.delta_max, cfg.delta_min)
                c2 = _mutate(self.spec, c2, self.rng, self.p_m, cfg.delta_max, cfg.delta_min)
                offspring += [c1, c2]
            offspring = offspring[:cfg.pop_size]
            offspring_objs = [self._objectives(z) for z in offspring]

            combined = list(pop) + offspring
            combined_objs = objs + offspring_objs
            fronts = fast_non_dominated_sort(combined_objs)

            new_pop, new_objs = [], []
            for front in fronts:
                if len(new_pop) + len(front) <= cfg.pop_size:
                    new_pop += [combined[i] for i in front]
                    new_objs += [combined_objs[i] for i in front]
                else:
                    cd = crowding_distance(combined_objs, front)
                    ordered = sorted(front, key=lambda i: -cd[i])
                    take = cfg.pop_size - len(new_pop)
                    new_pop += [combined[i] for i in ordered[:take]]
                    new_objs += [combined_objs[i] for i in ordered[:take]]
                if len(new_pop) >= cfg.pop_size:
                    break

            pop, objs = np.array(new_pop), new_objs
            history.append(len(fast_non_dominated_sort(objs)[0]))

        final_fronts = fast_non_dominated_sort(objs)
        pareto = [NSGA2Individual(z=pop[i], objectives=objs[i]) for i in final_fronts[0]]
        pareto.sort(key=lambda ind: ind.objectives[1])
        return NSGA2Result(pareto_front=pareto, history_front_size=history)
