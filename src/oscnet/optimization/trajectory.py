"""Trajectory metaheuristic: simulated annealing over z in {0,1}^|E_max|.

Implements A5.2 Sec. "Metaheuristica de trayectoria: busqueda local"
(Sec. `trayectoria`): the three structural neighborhood operators
(``add_edge``/``remove_edge``/``rewire_edge`` of ``topology.py``, Eq.
`vecindad-general`), Metropolis acceptance on J (Eq. `metropolis`),
geometric cooling T_t = T_0 * alpha_T^t, and termination on T_t < T_min or
N_stall iterations without improving the running-best J.

``remove_edge`` (via ``topology.py``) rejects moves that would break I-O
connectivity *before* acceptance is even considered (per the spec: "verificable
... mediante DFS antes de aceptar el movimiento, evitando asi generar
individuos infactibles por construccion en lugar de repararlos ex post"),
so no feasibility repair step is needed here, unlike in the GA's mutation.

Reproducibility: all randomness flows through one ``numpy.random.Generator``
seeded from ``SAConfig.seed``.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import topology as topo
from .evaluation import EvalResult, SuccessiveHalvingEvaluator, as_J


@dataclass
class SAConfig:
    t0: float = 1.0
    alpha: float = 0.9
    t_min: float = 1e-3
    n_stall: int = 50
    max_iters: int = 2000
    p_add: float = 1.0 / 3
    p_rem: float = 1.0 / 3
    p_rew: float = 1.0 / 3
    delta_max: int | None = None
    delta_min: int = 1
    seed: int = 0


@dataclass
class SAStepRecord:
    iteration: int
    J: float
    T: float
    accepted: bool
    best_J: float


@dataclass
class SAResult:
    best_z: np.ndarray
    best_J: float
    final_z: np.ndarray
    final_J: float
    history: list[SAStepRecord] = field(default_factory=list)
    promoted_result: EvalResult | None = None


def metropolis_accept(delta_J: float, T: float, rng: np.random.Generator) -> bool:
    """Eq. metropolis: accept with probability min(1, exp(-delta_J/T)).
    Exposed standalone (used internally by ``TrajectoryOptimizer.run`` and
    directly testable): as T -> 0 only delta_J <= 0 is ever accepted; as
    T -> infinity every move is accepted with probability -> 1."""
    if delta_J <= 0:
        return True
    return bool(rng.random() < np.exp(-delta_J / max(T, 1e-300)))


class TrajectoryOptimizer:
    """Simulated annealing over architectures of a fixed ``TopologySpec``.

    ``evaluator(z)`` follows the same contract as ``genetic.PopulationOptimizer``
    (returns a float J(a), or an object with a ``.J`` attribute); this class
    minimizes J directly (no sign flip -- SA works on cost, GA on fitness =
    -J, per their respective formalizations in the spec).
    """

    def __init__(
        self, spec: topo.TopologySpec, evaluator, config: SAConfig, budget=None,
        promotion: SuccessiveHalvingEvaluator | None = None,
    ):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.budget = budget
        self.rng = np.random.default_rng(config.seed)
        # Same fidelity-ladder mechanism as PopulationOptimizer (see
        # cambios.md 2026-09-08): here applied to a *single* candidate, the
        # running best, before it is reported -- "al menos la reevaluacion
        # final del mejor individuo a fidelidad mayor" from the task spec.
        self.promotion = promotion

    def _eval(self, z: np.ndarray) -> float:
        return as_J(self.evaluator(z))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def _propose(self, arch: topo.Architecture) -> topo.Architecture | None:
        cfg = self.config
        weights = np.array([cfg.p_add, cfg.p_rem, cfg.p_rew], dtype=float)
        # Disable moves that cannot possibly apply, per Sec. trayectoria
        # ("p_add=0 si ya se alcanzo E_max_presup", "p_rem=0 si ya se esta
        # en Delta_min global").
        degrees = arch.degrees()
        if cfg.delta_max is not None and all(d >= cfg.delta_max for d in degrees.values()):
            weights[0] = 0.0
        if all(d <= cfg.delta_min for d in degrees.values()):
            weights[1] = 0.0
            weights[2] = 0.0  # rewire needs a removable edge too
        if weights.sum() == 0:
            return None
        weights = weights / weights.sum()
        move = self.rng.choice(3, p=weights)
        if move == 0:
            return topo.add_edge(arch, self.rng, delta_max=cfg.delta_max)
        if move == 1:
            return topo.remove_edge(arch, self.rng, delta_min=cfg.delta_min)
        return topo.rewire_edge(arch, self.rng, delta_max=cfg.delta_max, delta_min=cfg.delta_min)

    def run(self, z0: np.ndarray | None = None) -> SAResult:
        cfg = self.config
        if z0 is None:
            arch = topo.random_architecture(self.spec, self.rng, rho0=0.3)
            arch = topo.repair(arch, self.rng, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
        else:
            arch = topo.decode(self.spec, z0)

        z = topo.encode(arch)
        J = self._eval(z)
        best_z, best_J = z.copy(), J
        T = cfg.t0
        stall = 0
        history: list[SAStepRecord] = []

        for it in range(cfg.max_iters):
            if T < cfg.t_min or stall >= cfg.n_stall or self._budget_exhausted():
                break

            proposal = self._propose(arch)
            if proposal is None:
                T *= cfg.alpha
                continue
            z_prop = topo.encode(proposal)
            J_prop = self._eval(z_prop)

            delta = J_prop - J
            accept = metropolis_accept(delta, T, self.rng)

            if accept:
                arch, z, J = proposal, z_prop, J_prop

            if J < best_J:
                best_J = J
                best_z = z.copy()
                stall = 0
            else:
                stall += 1

            history.append(SAStepRecord(iteration=it, J=J, T=T, accepted=bool(accept), best_J=best_J))
            T *= cfg.alpha

        promoted_result = None
        if self.promotion is not None:
            promoted = self.promotion.run([best_z])
            if promoted:
                promoted_result = promoted[0]
                best_z = promoted_result.z
                best_J = promoted_result.J

        return SAResult(best_z=best_z, best_J=best_J, final_z=z, final_J=J, history=history,
                         promoted_result=promoted_result)
