"""Unified architecture+weight search: one pipeline replacing the separate
GA/SA/hybrid(A,B)/memetic schemes with a single staged search.

Stages
------
1. Structural prefilter (``evaluation.structural_prefilter``, zero EP cost;
   flat topology only -- the layered representation has none, see
   ``LayeredTopologyBackend``).
2. Architecture search via a population optimizer over the architecture
   representation (``genetic.PopulationOptimizer`` over flat ``z``, or
   ``topology_layered.LayeredPopulationOptimizer`` over a layered genotype
   -- see "Topology backends" below), evaluated by REAL (but cheap-fidelity)
   EP training (``evaluation.ArchitectureEvaluator``/
   ``topology_layered.LayeredArchitectureEvaluator``, via
   ``TopologyBackend.real_evaluator``). An earlier design used
   ``SAProxyEvaluator`` (a cheap simulated-annealing search directly over
   the continuous weights, intended as a fast proxy for architecture
   quality without paying for full EP) -- measured on MNIST-5 to have
   Spearman(proxy_accuracy, real_accuracy) = 0.004 (p=0.988), statistically
   indistinguishable from random, while raw edge count alone correlated at
   0.714 (p=0.004); see
   ``.claude/auditoria_unificado_2026-10-17.md``. ``SAProxyEvaluator`` is
   kept (``UnifiedSearchConfig.use_sa_proxy=True``) only for comparison/
   testing, not as the default.
3. Top-``top_k`` architectures selected from the GA's final population by
   proxy fitness.
4. For each survivor, continuous-weight refinement via
   ``memetic.MemeticOptimizer`` (population of weight sets + EP as local
   search), seeded from the stage-2 SA winner's weights instead of a random
   initial population -- the SA search already found a reasonable
   neighborhood of weight space for this architecture; starting the
   memetic population there, not from scratch, is strictly cheaper.
5. Final fine-tune of the single best (architecture, weights) pair via
   plain ``general_ep.train_epoch`` epochs (no metaheuristic at all), so
   the reported number is an ordinary EP result, comparable to any
   single-architecture EP baseline.

Every stage reuses the library's existing, independently tested building
blocks (``genetic.PopulationOptimizer``/``topology_layered.
LayeredPopulationOptimizer``, ``memetic.MemeticOptimizer``,
``experiments.general_ep``) rather than reimplementing selection,
crossover, local search or the EP update rule -- this module is
orchestration, not a sixth independent optimizer.

Topology backends
------------------
Stages 2-5 only need four representation-specific operations: decode a
candidate into an architecture (for edge counts and reporting), derive
``general_ep`` masks from it, know ``n_in``/``n_h``/``n_out`` and whether a
direct I-O block exists, and build the right population optimizer. Every
other stage (the SA weight proxy, memetic refinement, EP fine-tune) already
operates purely on masks/weight dicts, independent of how the architecture
is encoded -- so a single pipeline covers both the flat tripartite model
(``topology.py``, via ``FlatTopologyBackend``) and the layered/sequential
model (``topology_layered.py``, via ``LayeredTopologyBackend``), rather
than duplicating stages 2-5 per representation.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Protocol

import numpy as np

from oscnet.experiments import general_ep as ep

from . import topology as topo
from . import topology_layered as tl
from .evaluation import ArchitectureEvaluator, EvalResult, EvaluationBudget, FidelityConfig, STANDARD, as_J, structural_prefilter
from .genetic import GAConfig, PopulationOptimizer
from .memetic import EPRecipe, MemeticConfig, MemeticOptimizer, MemeticResult
from .topology_layered import LayeredArchitectureEvaluator

# ---------------------------------------------------------------------------
# Topology backends (see module docstring)
# ---------------------------------------------------------------------------


class TopologyBackend(Protocol):
    """The four operations stages 2-5 need from an architecture
    representation -- see module docstring."""

    n_in: int
    n_out: int

    def n_h(self) -> int: ...
    def decode(self, z: np.ndarray): ...  # -> an object with .n_edges()
    def masks(self, z: np.ndarray) -> dict: ...
    def use_io(self) -> bool: ...
    def prefilter(self, z: np.ndarray) -> tuple[bool, str] | None: ...  # None = unavailable
    def population_optimizer(self, evaluator, ga_config, budget=None): ...
    def real_evaluator(self, X: np.ndarray, y: np.ndarray, fidelity: FidelityConfig, mu1: float, budget=None): ...


@dataclass
class FlatTopologyBackend:
    """Backend over ``topology.py``'s flat tripartite ``TopologySpec``."""

    spec: topo.TopologySpec
    allow_io: bool = True

    @property
    def n_in(self) -> int:
        return self.spec.n_in

    @property
    def n_out(self) -> int:
        return self.spec.n_out

    def n_h(self) -> int:
        return self.spec.n_h

    def decode(self, z: np.ndarray):
        return topo.decode(self.spec, z)

    def masks(self, z: np.ndarray) -> dict:
        return topo.z_to_masks(self.spec, z)

    def use_io(self) -> bool:
        return self.allow_io

    def prefilter(self, z: np.ndarray) -> tuple[bool, str] | None:
        return structural_prefilter(self.spec, z)

    def population_optimizer(self, evaluator, ga_config, budget=None):
        return PopulationOptimizer(self.spec, evaluator, ga_config, budget=budget)

    def real_evaluator(self, X: np.ndarray, y: np.ndarray, fidelity: FidelityConfig, mu1: float, budget=None):
        return ArchitectureEvaluator(self.spec, X, y, fidelity=fidelity, mu1=mu1, use_io=self.allow_io, budget=budget)


@dataclass
class LayeredTopologyBackend:
    """Backend over ``topology_layered.py``'s sequential/layered genotype.
    No direct I-O block and no structural prefilter exist in this
    representation (see ``topology_layered`` module docstring)."""

    spec: tl.LayeredTopologySpec

    @property
    def n_in(self) -> int:
        return self.spec.n_in

    @property
    def n_out(self) -> int:
        return self.spec.n_out

    def n_h(self) -> int:
        return self.spec.n_h_flat

    def decode(self, z: np.ndarray):
        return tl.decode(self.spec, z)

    def masks(self, z: np.ndarray) -> dict:
        return tl.z_to_masks(self.spec, z)

    def use_io(self) -> bool:
        return False

    def prefilter(self, z: np.ndarray) -> tuple[bool, str] | None:
        return None

    def population_optimizer(self, evaluator, ga_config, budget=None):
        return tl.LayeredPopulationOptimizer(self.spec, evaluator, ga_config, budget=budget)

    def real_evaluator(self, X: np.ndarray, y: np.ndarray, fidelity: FidelityConfig, mu1: float, budget=None):
        return LayeredArchitectureEvaluator(self.spec, X, y, fidelity=fidelity, mu1=mu1, budget=budget)


def _as_backend(spec_or_backend) -> TopologyBackend:
    """Accept a raw ``TopologySpec``/``LayeredTopologySpec`` (wrapped
    automatically for convenience) or an already-built backend."""
    if isinstance(spec_or_backend, (FlatTopologyBackend, LayeredTopologyBackend)):
        return spec_or_backend
    if isinstance(spec_or_backend, topo.TopologySpec):
        return FlatTopologyBackend(spec_or_backend)
    if isinstance(spec_or_backend, tl.LayeredTopologySpec):
        return LayeredTopologyBackend(spec_or_backend)
    raise TypeError(
        f"expected a TopologySpec, LayeredTopologySpec, or topology backend, got {type(spec_or_backend)!r}"
    )

# ---------------------------------------------------------------------------
# Stage 2: SA over continuous weights (lambda), used as a cheap architecture
# proxy -- NOT trajectory.TrajectoryOptimizer, which searches over z.
# ---------------------------------------------------------------------------


@dataclass
class WeightSAConfig:
    """Simulated-annealing hyperparameters for the stage-2 weight proxy.
    Deliberately cheaper than a real EP epoch: each SA iteration spends one
    FREE-phase relaxation only (no nudge phase, no EP update rule) to score
    a perturbed weight set, instead of the free+2x-nudge relaxation plus
    Hebbian update a real ``train_epoch`` call pays."""

    t0: float = 1.0
    alpha: float = 0.9
    t_min: float = 1e-3
    n_stall: int = 30
    max_iters: int = 150
    sigma0: float = 0.3
    n_samples: int | None = 32  # subsample of (X, y) per iteration; None = all
    relax_t_span: tuple[float, float] = (0.0, 8.0)
    relax_steps: int = 40
    init_scale: float = 0.5
    seed: int = 0


def weight_sa_search(
    n_in: int,
    n_h: int,
    n_out: int,
    X: np.ndarray,
    y: np.ndarray,
    masks: dict,
    use_hh: bool,
    use_oo: bool,
    config: WeightSAConfig,
    use_io: bool = True,
) -> tuple[dict, float, float]:
    """Simulated annealing directly over ``P=(W_ih,W_io,W_ho,W_hh,W_oo,
    b_h,b_o)`` for a FIXED architecture (given by ``masks``): propose a
    Gaussian-perturbed (masked) neighbor, score it by one free-phase EP
    relaxation's cost (``general_ep.evaluate``, no nudge phase, no weight
    update), accept/reject via the standard Metropolis rule, cool
    geometrically. Returns ``(best_P, best_loss, best_accuracy)``.
    """
    rng = np.random.default_rng(config.seed)
    P = ep.init_params(
        n_in, n_h, n_out, scale=config.init_scale, seed=config.seed,
        use_io=use_io, use_hh=use_hh, use_oo=use_oo, **masks,
    )

    def _score(P_: dict) -> tuple[float, float]:
        n = X.shape[0]
        if config.n_samples is not None and config.n_samples < n:
            idx = rng.choice(n, size=config.n_samples, replace=False)
        else:
            idx = np.arange(n)
        acc, _, _, theta_o = ep.evaluate(
            X[idx], y[idx], P_, n_h, n_out,
            t_span=config.relax_t_span, n_steps=config.relax_steps,
        )
        Y = ep.target_phase(y[idx], n_out)
        loss = float(np.mean(np.sum(1 - np.cos(theta_o - Y), axis=1)))
        return loss, acc

    J, acc = _score(P)
    best_P, best_J, best_acc = {k: v.copy() for k, v in P.items()}, J, acc
    T = config.t0
    stall = 0

    for it in range(config.max_iters):
        if T < config.t_min or stall >= config.n_stall:
            break
        sigma = config.sigma0 * (T / config.t0)
        P_prop = {k: v + rng.normal(scale=sigma, size=v.shape) for k, v in P.items()}
        for key, mask_key in (("W_ih", "mask_ih"), ("W_io", "mask_io"), ("W_ho", "mask_ho"),
                               ("W_hh", "mask_hh"), ("W_oo", "mask_oo")):
            m = masks.get(mask_key)
            if m is not None:
                P_prop[key] = P_prop[key] * m
        if not use_io:
            P_prop["W_io"] = np.zeros_like(P["W_io"])

        J_prop, acc_prop = _score(P_prop)
        delta = J_prop - J
        accept = delta <= 0 or rng.random() < np.exp(-delta / max(T, 1e-300))
        if accept:
            P, J, acc = P_prop, J_prop, acc_prop
        if J < best_J:
            best_P, best_J, best_acc = {k: v.copy() for k, v in P.items()}, J, acc
            stall = 0
        else:
            stall += 1
        T *= config.alpha

    return best_P, best_J, best_acc


@dataclass
class SAProxyEvaluator:
    """Stage-2 evaluator: ``evaluator(z) -> EvalResult`` contract compatible
    with ``genetic.PopulationOptimizer``/``trajectory.TrajectoryOptimizer``
    (same as ``evaluation.ArchitectureEvaluator``), scoring ``z`` by
    ``weight_sa_search`` instead of full EP training -- the cheap proxy
    stage 2 of the unified search uses to drive the GA over architectures.

    ``spec`` accepts a flat ``topo.TopologySpec``, a layered
    ``tl.LayeredTopologySpec``, or an already-built ``TopologyBackend`` --
    see module docstring's "Topology backends" section.
    """

    spec: topo.TopologySpec | tl.LayeredTopologySpec | TopologyBackend
    X: np.ndarray
    y: np.ndarray
    sa_config: WeightSAConfig = field(default_factory=WeightSAConfig)
    mu1: float = 0.002  # see evaluation.ArchitectureEvaluator's calibration comment
    budget: EvaluationBudget | None = None
    weight: float = 0.1  # relative cost for budget accounting (cheaper than FAST=0.25)
    prefilter: bool = True

    def __post_init__(self) -> None:
        self.backend: TopologyBackend = _as_backend(self.spec)

    def __call__(self, z: np.ndarray) -> EvalResult:
        backend = self.backend
        if self.prefilter:
            check = backend.prefilter(z)
            if check is not None:
                ok, reason = check
                if not ok:
                    arch = backend.decode(z)
                    return EvalResult(
                        z=z.copy(), architecture=arch, fidelity="prefilter_reject",
                        loss=float("inf"), accuracy=0.0, n_edges=arch.n_edges(),
                        spectral_margin_inv=float("inf"), relax_time=0.0,
                        J=1e6, params={"_prefilter_reason": reason},
                    )

        arch = backend.decode(z)
        masks = backend.masks(z)
        use_hh = bool(np.any(masks.get("mask_hh")))
        use_oo = bool(np.any(masks.get("mask_oo"))) if masks.get("mask_oo") is not None else False

        best_P, best_loss, best_acc = weight_sa_search(
            backend.n_in, backend.n_h(), backend.n_out, self.X, self.y,
            masks=masks, use_hh=use_hh, use_oo=use_oo, config=self.sa_config, use_io=backend.use_io(),
        )
        n_edges = arch.n_edges()
        J = best_loss + self.mu1 * n_edges

        if self.budget is not None:
            self.budget.spend(self.weight)

        return EvalResult(
            z=z.copy(), architecture=arch, fidelity="sa_proxy",
            loss=best_loss, accuracy=best_acc, n_edges=n_edges,
            spectral_margin_inv=0.0, relax_time=float(self.sa_config.relax_steps),
            J=J, params=best_P,
        )


# ---------------------------------------------------------------------------
# Top-level orchestration
# ---------------------------------------------------------------------------


@dataclass
class UnifiedSearchConfig:
    ga_config: GAConfig = field(default_factory=GAConfig)
    # Stage-2 evaluator: real (but cheap) EP training by default -- see
    # module docstring "Stage 2" and the 2026-10-17 audit
    # (.claude/auditoria_unificado_2026-10-17.md) for why the earlier
    # SA-weight-proxy design (``use_sa_proxy=True``) was abandoned as the
    # default: measured Spearman(proxy_accuracy, real_accuracy) = 0.004
    # (p=0.988) on MNIST-5 -- statistically indistinguishable from random,
    # while density alone (`n_edges`) correlated at 0.714 (p=0.004). A cheap
    # *real* EP fidelity, even a few epochs on a subsample, is a genuine
    # (if noisy) measurement of what the search is supposed to optimize;
    # the SA proxy measured something else entirely. ``search_fidelity``
    # should be tuned per problem size (the library's stock ``FAST`` preset
    # is calibrated for XOR/Iris scale and is too noisy at MNIST scale --
    # see ``examples/mnist5_architecture_search.py``'s ``FAST_MNIST``).
    search_fidelity: FidelityConfig = field(default_factory=lambda: STANDARD)
    use_sa_proxy: bool = False  # kept for comparison/testing only, see above
    sa_proxy_config: WeightSAConfig = field(default_factory=WeightSAConfig)
    memetic_config: MemeticConfig = field(default_factory=MemeticConfig)
    ep_recipe: EPRecipe = field(default_factory=EPRecipe)
    top_k: int = 3
    final_ep_epochs: int = 20
    mu1: float = 0.002  # see evaluation.ArchitectureEvaluator's calibration comment
    seed: int = 0


@dataclass
class UnifiedSearchResult:
    best_z: np.ndarray
    best_architecture: object
    best_P: dict
    final_eval: EvalResult
    ga_result: object
    stage_results: list[EvalResult] = field(default_factory=list)


def _final_ep_finetune(
    backend: TopologyBackend, z: np.ndarray, P: dict, masks: dict, use_hh: bool, use_oo: bool,
    X: np.ndarray, y: np.ndarray, recipe: EPRecipe, n_epochs: int, mu1: float,
) -> tuple[dict, EvalResult]:
    """Stage 5: plain EP epochs (no metaheuristic) starting from the
    memetic winner's weights, so the reported result is an ordinary EP
    number, comparable to a single-architecture EP baseline."""
    P = {k: v.copy() for k, v in P.items()}
    n_h, n_out = backend.n_h(), backend.n_out
    for _ in range(n_epochs):
        ep.train_epoch(
            X, y, P, n_h, n_out,
            eta=recipe.eta, beta=recipe.beta, t_free=recipe.t_free, t_nudge=recipe.t_nudge,
            steps_free=recipe.steps_free, steps_nudge=recipe.steps_nudge,
            use_io=recipe.use_io, update_hh=use_hh, update_oo=use_oo, **masks,
        )
    eval_acc, _, _, theta_o = ep.evaluate(X, y, P, n_h, n_out, t_span=recipe.t_free, n_steps=recipe.steps_free)
    Y = ep.target_phase(y, n_out)
    eval_loss = float(np.mean(np.sum(1 - np.cos(theta_o - Y), axis=1)))
    arch = backend.decode(z)
    n_edges = arch.n_edges()
    J = eval_loss + mu1 * n_edges
    result = EvalResult(
        z=z.copy(), architecture=arch, fidelity="ep_finetune",
        loss=eval_loss, accuracy=eval_acc, n_edges=n_edges,
        spectral_margin_inv=0.0, relax_time=float(recipe.steps_free),
        J=J, params=P,
    )
    return P, result


def run_unified_search(
    spec: topo.TopologySpec | tl.LayeredTopologySpec | TopologyBackend,
    X: np.ndarray,
    y: np.ndarray,
    config: UnifiedSearchConfig | None = None,
    budget: EvaluationBudget | None = None,
) -> UnifiedSearchResult:
    """Run the full 5-stage unified search (see module docstring) and
    return the best (architecture, weights) pair found, with the stage-2
    GA result and every stage-4/5 candidate result kept for inspection.

    ``spec`` selects the architecture representation: a flat
    ``topo.TopologySpec``, a layered ``tl.LayeredTopologySpec``, or an
    explicit ``TopologyBackend`` (``FlatTopologyBackend``/
    ``LayeredTopologyBackend``) -- see module docstring.
    """
    cfg = config if config is not None else UnifiedSearchConfig()
    backend = _as_backend(spec)
    # The layered representation has no direct I-O block at all; force the
    # EP recipe to match the backend instead of trusting the caller's
    # default (EPRecipe.use_io defaults to True, correct for the flat
    # model, wrong for layered).
    recipe = replace(cfg.ep_recipe, use_io=backend.use_io())

    # Stages 1-3: population search over the architecture. Default
    # evaluator is real (cheap-fidelity) EP training -- see
    # UnifiedSearchConfig.search_fidelity's docstring for why the SA weight
    # proxy (``use_sa_proxy=True``) was abandoned as the default.
    if cfg.use_sa_proxy:
        search_evaluator = SAProxyEvaluator(backend, X, y, sa_config=cfg.sa_proxy_config, mu1=cfg.mu1, budget=budget)
    else:
        search_evaluator = backend.real_evaluator(X, y, fidelity=cfg.search_fidelity, mu1=cfg.mu1, budget=budget)
    ga = backend.population_optimizer(search_evaluator, cfg.ga_config, budget=budget)
    ga_result = ga.run()

    final_pop = getattr(ga_result, "final_population", None)
    final_fit = getattr(ga_result, "final_fitness", None)
    if final_pop is None or final_fit is None:
        best_z = getattr(ga_result, "best_z", None)
        if best_z is None:
            best_z = ga_result.best_flat
        final_pop, final_fit = np.array([best_z]), np.array([ga_result.best_fitness])
    order = np.argsort(-final_fit)
    top_idx = order[: cfg.top_k]
    candidates = [final_pop[i] for i in top_idx]

    # Stages 4-5: memetic weight refinement (seeded from the SA proxy's
    # winner for this architecture) + plain-EP fine-tune, per candidate.
    stage_results: list[EvalResult] = []
    for z in candidates:
        masks = backend.masks(z)
        use_hh = bool(np.any(masks.get("mask_hh")))
        use_oo = bool(np.any(masks.get("mask_oo"))) if masks.get("mask_oo") is not None else False

        seed_eval = search_evaluator(z)  # re-derive this candidate's trained weights to seed memetic
        optimizer = MemeticOptimizer(
            n_in=backend.n_in, n_h=backend.n_h(), n_out=backend.n_out, X=X, y=y,
            config=cfg.memetic_config, recipe=recipe, masks=masks, use_hh=use_hh, use_oo=use_oo,
            seed_P=seed_eval.params,
        )
        memetic_result: MemeticResult = optimizer.run()

        _, finetuned = _final_ep_finetune(
            backend, z, memetic_result.best_P, masks, use_hh, use_oo, X, y,
            recipe, cfg.final_ep_epochs, cfg.mu1,
        )
        stage_results.append(finetuned)

    best = min(stage_results, key=lambda r: r.J)
    return UnifiedSearchResult(
        best_z=best.z, best_architecture=best.architecture, best_P=best.params,
        final_eval=best, ga_result=ga_result, stage_results=stage_results,
    )
