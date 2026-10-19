"""Architecture evaluator: scalar cost J(a) for a candidate topology,
obtained by actually training its continuous weights via Equilibrium
Propagation (a bilevel problem: the outer search picks the discrete
architecture a, the inner loop trains lambda*(a)).

Implements:

- The multicriterion cost vector F(a) and its weighted-sum scalarization
  ``J(a) = Lbar(a, lambda*(a)) + mu1*|E(a)| + mu2*lambda_min(H)^-1 +
  mu3*T_relax(a)``, adopted as a single working scalarization rather than
  carrying all of F(a) through the search unreduced. Seed-variance (a
  natural fifth criterion) is left to the caller running the evaluator
  across multiple seeds -- it is expensive and is better treated as a
  diagnostic computed over several runs, not part of a single evaluation.
- Three fidelity presets (FAST/STANDARD/FULL, see ``FidelityConfig``),
  tagged on every result, trading EP training depth for evaluation cost.
- ``lambda*(a)`` is obtained by calling the existing
  ``oscnet.experiments.general_ep`` machinery (``init_params``,
  ``train_epoch``, ``evaluate``) -- EP itself is never reimplemented here.
- An evaluations budget shared across GA/SA/hybrid/memetic searches (see
  ``EvaluationBudget``).

Spectral margin: for a *fixed* all-to-all tripartite topology, the grounded
Laplacian ``H = D - A + G`` relates the network's bias/ground structure to
whether its energy landscape has a well-posed (positive-definite) minimum.
No existing helper in ``oscnet.core``/``oscnet.observables`` builds ``H``
for an arbitrary sparse subgraph with an explicit ground-coupling vector
(the closest is ``core.step_analysis.jacobian_spectral_radius``, a generic
CasADi Jacobian spectral radius of the *dynamics*, not this specific
``D - A + G`` construction), so ``grounded_laplacian`` below is a new
minimal implementation local to this package, not a duplicate of anything
elsewhere in the library.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable

import numpy as np

from oscnet.experiments import general_ep as ep

from . import topology as topo
from .memetic import EPRecipe, MemeticConfig, MemeticOptimizer, MemeticResult

# ---------------------------------------------------------------------------
# Evaluation budget (shared across GA/SA/hybrid/memetic searches)
# ---------------------------------------------------------------------------


@dataclass
class EvaluationBudget:
    """Shared counter of architecture evaluations, optionally fidelity-weighted.

    GA/SA/hybrid all check ``exhausted()`` before spending further evaluations
    and stop (respecting the budget) once it returns True; ``spend`` is
    normally called once per ``ArchitectureEvaluator``/``CountingEvaluator``
    call, weighted by the fidelity's relative cost.
    """

    max_evals: float | None = None
    used: float = 0.0

    def spend(self, amount: float = 1.0) -> None:
        self.used += amount

    def exhausted(self) -> bool:
        return self.max_evals is not None and self.used >= self.max_evals

    def remaining(self) -> float:
        if self.max_evals is None:
            return float("inf")
        return max(0.0, self.max_evals - self.used)


# ---------------------------------------------------------------------------
# Fidelity presets (Sec. evaluacion-costo)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FidelityConfig:
    """One multi-fidelity preset: how much EP is run per candidate
    architecture (epochs, sample subsample, relaxation length)."""

    name: str
    n_epochs: int
    n_samples: int | None  # None = use all available samples
    steps_free: int
    steps_nudge: int
    t_free: tuple[float, float] = (0.0, 8.0)
    t_nudge: tuple[float, float] = (0.0, 4.0)
    weight: float = 1.0  # relative cost, for budget accounting


FAST = FidelityConfig(name="fast", n_epochs=1, n_samples=16, steps_free=15, steps_nudge=8, weight=0.25)
STANDARD = FidelityConfig(name="standard", n_epochs=5, n_samples=64, steps_free=40, steps_nudge=20, weight=1.0)
FULL = FidelityConfig(name="full", n_epochs=20, n_samples=None, steps_free=60, steps_nudge=30, weight=4.0)

FIDELITIES: dict[str, FidelityConfig] = {"fast": FAST, "standard": STANDARD, "full": FULL}


# ---------------------------------------------------------------------------
# Grounded Laplacian / spectral margin
# ---------------------------------------------------------------------------


def grounded_laplacian(K: np.ndarray, ground_mask: np.ndarray | None = None, g: np.ndarray | None = None) -> np.ndarray:
    """H = D - A + G for a weighted adjacency ``K`` (symmetric, zero diagonal).

    D = diag(sum_j |K_ij|) (degree by absolute coupling strength), A = K
    (weighted adjacency), G = diag(g) the ground-coupling vector (e.g. each
    free oscillator's bias strength to the ground reference in
    ``experiments.general_ep``, zero for nodes without a ground term such
    as clamped inputs). ``ground_mask``, if given, zeroes
    ``g`` outside it (nodes not coupled to ground). New minimal
    implementation local to ``oscnet.optimization`` -- see module
    docstring.
    """
    N = K.shape[0]
    D = np.diag(np.abs(K).sum(axis=1))
    G = np.zeros((N, N))
    if g is not None:
        gg = np.asarray(g, dtype=float).copy()
        if ground_mask is not None:
            gg = gg * ground_mask
        G = np.diag(gg)
    return D - K + G


def spectral_margin(H: np.ndarray) -> float:
    """lambda_min(H): positive iff the grounded Laplacian is positive
    definite, i.e. the network's energy landscape has a unique well-posed
    minimum (the margin by which it clears singularity)."""
    return float(np.min(np.linalg.eigvalsh(H)))


def free_to_full_K(spec: topo.TopologySpec, P: dict) -> tuple[np.ndarray, np.ndarray]:
    """Assemble the dense weighted adjacency ``K`` (over all N=N_I+N_h+N_O
    nodes, in that node order) and ground vector ``g`` (bias, zero for
    inputs) from a ``general_ep`` parameter dict, for ``grounded_laplacian``.
    """
    n_in, n_h, n_out = spec.n_in, spec.n_h, spec.n_out
    N = n_in + n_h + n_out
    K = np.zeros((N, N))

    def sl(part: str) -> slice:
        if part == "I":
            return slice(0, n_in)
        if part == "H":
            return slice(n_in, n_in + n_h)
        return slice(n_in + n_h, N)

    K[sl("I"), sl("H")] = P["W_ih"]
    K[sl("H"), sl("I")] = P["W_ih"].T
    K[sl("I"), sl("O")] = P["W_io"]
    K[sl("O"), sl("I")] = P["W_io"].T
    K[sl("H"), sl("O")] = P["W_ho"]
    K[sl("O"), sl("H")] = P["W_ho"].T
    if "W_hh" in P:
        K[sl("H"), sl("H")] = P["W_hh"]
    if "W_oo" in P:
        K[sl("O"), sl("O")] = P["W_oo"]

    g = np.zeros(N)
    g[sl("H")] = P["b_h"]
    g[sl("O")] = P["b_o"]
    return K, g


# ---------------------------------------------------------------------------
# Structural pre-filter ("fidelity 0"): O(|E(a)|) checks on the topology
# alone, no EP/training at all. I-O connectivity and the grounded-Laplacian
# sign-sufficiency criterion (an all-nonnegative coupling/ground assignment
# is *sufficient* for a positive-definite H, see ``spectral_margin``) are
# both checkable without training anything, so they make a cheap feasibility
# filter to run BEFORE any costly EP evaluation. This "fidelity 0" stage
# (cheaper than FAST, ahead of FAST/STANDARD/FULL) and the tightened
# ``delta_min_h`` default used with it are this library's own engineering
# addition, not a requirement derived from EP theory itself.
# ---------------------------------------------------------------------------


def structural_prefilter(
    spec: topo.TopologySpec,
    z: np.ndarray,
    delta_min_h: int | None = None,
    require_spectral_sign_ok: bool = True,
) -> tuple[bool, str]:
    """Zero-cost (no EP, no trained lambda) feasibility/plausibility check
    on a candidate architecture ``z`` alone.

    Two independent checks, both O(|E(a)|):

    1. **Topological feasibility** (``topo.is_feasible``, with the given
       ``delta_min_h`` -- see ``topology.is_feasible``/``repair``): I-O
       connectivity and (optionally) the minimum hidden-fan-in requirement.
    2. **Nominal sign-sufficiency proxy** (only if
       ``require_spectral_sign_ok``): builds a NOMINAL grounded Laplacian
       assuming every live edge carries a fixed positive nominal coupling
       K_ij=1 and every free (H/O) node has ground bias g_i=1, and checks
       ``spectral_margin(...) > 0``. This is the general sign-sufficiency
       criterion (an all-nonnegative coupling/ground assignment is
       sufficient for a positive-definite H) evaluated at its own best
       case (all-nonnegative by construction). It is a proxy for "this
       topology is *capable of* a stable, well-posed equilibrium under some
       all-nonnegative coupling assignment" -- it is emphatically NOT a
       guarantee that the actual trained K (of arbitrary sign, from EP) will
       satisfy H succ 0: sign-sufficiency is only a sufficient, not a
       necessary, condition for H succ 0, so a topology that fails this
       nominal check might still admit a
       PD H after training with a different (non-uniform-sign) K, and a
       topology that passes it is not thereby guaranteed a trained result.
       It is used here purely as a cheap pre-filter to reject architectures
       that cannot even achieve H succ 0 under the most favorable sign
       assignment, before spending any EP budget on them.

    Returns ``(ok, reason)``: ``reason`` is ``"ok"`` on success, else a short
    string naming which check failed (and why), for logging/debugging.
    """
    arch = topo.decode(spec, z)
    feasible_ok, violations = topo.is_feasible(arch, delta_min=1, delta_min_h=delta_min_h)
    if not feasible_ok:
        return False, "infeasible: " + ",".join(violations)

    if require_spectral_sign_ok:
        masks = topo.z_to_masks(spec, z)
        n_in, n_h, n_out = spec.n_in, spec.n_h, spec.n_out
        N = n_in + n_h + n_out

        def sl(part: str) -> slice:
            if part == "I":
                return slice(0, n_in)
            if part == "H":
                return slice(n_in, n_in + n_h)
            return slice(n_in + n_h, N)

        K = np.zeros((N, N))
        K[sl("I"), sl("H")] = masks["mask_ih"].astype(float)
        K[sl("H"), sl("I")] = masks["mask_ih"].T.astype(float)
        K[sl("I"), sl("O")] = masks["mask_io"].astype(float)
        K[sl("O"), sl("I")] = masks["mask_io"].T.astype(float)
        K[sl("H"), sl("O")] = masks["mask_ho"].astype(float)
        K[sl("O"), sl("H")] = masks["mask_ho"].T.astype(float)
        K[sl("H"), sl("H")] = masks["mask_hh"].astype(float)
        K[sl("O"), sl("O")] = masks["mask_oo"].astype(float)

        g = np.zeros(N)
        g[sl("H")] = 1.0
        g[sl("O")] = 1.0

        margin = spectral_margin(grounded_laplacian(K, g=g))
        if margin <= 0:
            return False, f"nominal_spectral_margin<=0 ({margin:.4g})"

    return True, "ok"


# ---------------------------------------------------------------------------
# Result dataclass: raw components kept separate, not pre-reduced to J alone
# ---------------------------------------------------------------------------


@dataclass
class EvalResult:
    z: np.ndarray
    architecture: topo.Architecture
    fidelity: str
    loss: float
    accuracy: float
    n_edges: int
    spectral_margin_inv: float
    relax_time: float
    J: float
    params: dict = field(repr=False, default_factory=dict)


# ---------------------------------------------------------------------------
# Evaluator (bilevel: EP solves lambda*(a) for each candidate a)
# ---------------------------------------------------------------------------


@dataclass
class ArchitectureEvaluator:
    """Callable ``evaluator(z) -> EvalResult``: decodes ``z`` into masks,
    trains lambda*(a) via ``general_ep`` for the given fidelity, and returns
    the scalarized J(a) plus every raw component.

    Increments ``budget`` (if given) by ``fidelity.weight`` on every call and
    raises nothing when the budget is already exhausted -- callers (GA/SA/
    hybrid) are expected to check ``budget.exhausted()`` themselves *before*
    calling, so the last call that crosses the threshold still completes
    (simplifies bookkeeping without ever silently skipping an evaluation the
    caller explicitly requested).

    ``prefilter`` (default ``False``, a 4th fidelity stage ahead of
    FAST/STANDARD/FULL -- see ``structural_prefilter``): when enabled,
    every call first runs the zero-cost
    ``structural_prefilter`` check (``O(|E(a)|)``, no EP at all) and, if it
    fails, returns immediately with ``fidelity="prefilter_reject"`` and a
    large failing ``J`` -- crucially, WITHOUT calling ``budget.spend(...)``,
    since no EP was run and therefore no evaluation-budget cost was
    incurred. A candidate that passes the prefilter proceeds through the
    normal EP pipeline exactly as before, still spending budget as usual.
    """

    spec: topo.TopologySpec
    X: np.ndarray  # (n_samples, n_in) inputs
    y: np.ndarray  # (n_samples,) integer labels
    fidelity: FidelityConfig = STANDARD
    # mu1/mu2/mu3 calibrated empirically by
    # benchmarks/calibrate_evaluator_weights.py: sample random feasible
    # architectures at a realistic problem size (Iris-shaped, n_in=4,
    # n_h=4, n_out=3), evaluate at FAST fidelity, measure each raw term's
    # actual range, and pick mu_i so mu_i * range(raw_i) is ~15% of the
    # loss range -- a tie-breaking penalty, not one that can dominate
    # accuracy. Single-problem-size, single-seed-batch calibration (not a
    # full sweep across datasets/sizes): a reasoned starting point,
    # replacing the previous mu1=0.01 (unjustified, and shown to DOMINATE
    # the loss at realistic sizes: at n_in=20,n_h=12,n_out=5,
    # mu1*n_edges could reach ~4.8 against a loss range of ~2) and
    # mu2=mu3=0 (mu2 was disabled as "expensive", which is false at the
    # sizes this library uses -- measured ~0.06ms/eval at N=40; mu3's
    # `relax_time` used to be `fidelity.steps_free`, a constant
    # independent of `z`, making mu3 a complete no-op regardless of its
    # value -- now `steps_free * n_edges`, a real compute-cost proxy).
    #
    # Known fragility found while enabling mu2: at very small specs (e.g.
    # n_in=2, n_h=2, n_out=1), many architectures have a non-positive-
    # definite grounded Laplacian, so `spectral_margin_inv` saturates at
    # its cap (see below) for most candidates and can swamp J uniformly,
    # muting the loss signal the search is actually supposed to optimize.
    # `spectral_margin_inv` is capped at a large-but-finite value (not
    # literal inf) specifically so this degrades gracefully (a uniformly
    # large but still comparable penalty) rather than producing inf/nan in
    # J; tests that are not about this penalty explicitly pass mu2=0 to
    # isolate what they test (see tests/test_evaluator.py,
    # tests/test_successive_halving.py). Set mu2=0 explicitly for very
    # small specs until a size-aware calibration exists.
    mu1: float = 0.002
    mu2: float = 0.006
    mu3: float = 0.00013
    seed: int = 0
    budget: EvaluationBudget | None = None
    use_io: bool = True
    eta: float = 0.5
    beta: float = 0.2
    prefilter: bool = False
    prefilter_delta_min_h: int | None = None
    prefilter_require_spectral_sign_ok: bool = True
    prefilter_reject_J: float = 1e6

    def __call__(self, z: np.ndarray) -> EvalResult:
        if self.prefilter:
            ok, reason = structural_prefilter(
                self.spec, z, delta_min_h=self.prefilter_delta_min_h,
                require_spectral_sign_ok=self.prefilter_require_spectral_sign_ok,
            )
            if not ok:
                arch = topo.decode(self.spec, z)
                # No budget.spend() here -- rejected at fidelity 0, no EP ran,
                # so this candidate must not consume any evaluation budget.
                return EvalResult(
                    z=z.copy(), architecture=arch, fidelity="prefilter_reject",
                    loss=float("inf"), accuracy=0.0, n_edges=int(z.sum()),
                    spectral_margin_inv=float("inf"), relax_time=0.0,
                    J=self.prefilter_reject_J, params={"_prefilter_reason": reason},
                )

        arch = topo.decode(self.spec, z)
        masks = topo.z_to_masks(self.spec, z)
        use_hh = bool(np.any(masks["mask_hh"]))
        use_oo = bool(np.any(masks["mask_oo"]))

        rng = np.random.default_rng(self.seed)
        n_samples = self.X.shape[0]
        if self.fidelity.n_samples is not None and self.fidelity.n_samples < n_samples:
            idx = rng.choice(n_samples, size=self.fidelity.n_samples, replace=False)
        else:
            idx = np.arange(n_samples)
        X_sub, y_sub = self.X[idx], self.y[idx]

        P = ep.init_params(
            self.spec.n_in, self.spec.n_h, self.spec.n_out, seed=self.seed,
            use_io=self.use_io, use_hh=use_hh, use_oo=use_oo, **masks,
        )

        acc, loss = 0.0, float("inf")
        for _ in range(self.fidelity.n_epochs):
            acc, loss = ep.train_epoch(
                X_sub, y_sub, P, self.spec.n_h, self.spec.n_out,
                eta=self.eta, beta=self.beta,
                t_free=self.fidelity.t_free, t_nudge=self.fidelity.t_nudge,
                steps_free=self.fidelity.steps_free, steps_nudge=self.fidelity.steps_nudge,
                use_io=self.use_io, update_hh=use_hh, update_oo=use_oo, **masks,
            )
        eval_acc, _, _, _ = ep.evaluate(
            X_sub, y_sub, P, self.spec.n_h, self.spec.n_out,
            t_span=self.fidelity.t_free, n_steps=self.fidelity.steps_free,
        )
        eval_loss = 1.0 - eval_acc

        n_edges = int(z.sum())

        spectral_inv = 0.0
        if self.mu2 != 0.0:
            K, g = free_to_full_K(self.spec, P)
            lam_min = spectral_margin(grounded_laplacian(K, g=g))
            # Capped at a large but finite value (not literal inf): with mu2
            # now enabled by default, an unbounded value here would make J
            # itself inf for a near-singular network, destroying ranking
            # between "bad" candidates instead of just penalizing them
            # heavily. 1e-6 floor -> spectral_inv capped at 1e6.
            spectral_inv = 1.0 / max(lam_min, 1e-6)

        # See the mu1/mu2/mu3 comment above: this used to be
        # `float(self.fidelity.steps_free)`, independent of `z`, making
        # `mu3` a complete no-op regardless of its value. Scaling by
        # `n_edges` at least makes it a real (if still uncalibrated)
        # architecture-dependent compute-cost proxy.
        relax_time = float(self.fidelity.steps_free) * n_edges

        J = eval_loss + self.mu1 * n_edges + self.mu2 * spectral_inv + self.mu3 * relax_time

        if self.budget is not None:
            self.budget.spend(self.fidelity.weight)

        return EvalResult(
            z=z.copy(),
            architecture=arch,
            fidelity=self.fidelity.name,
            loss=eval_loss,
            accuracy=eval_acc,
            n_edges=n_edges,
            spectral_margin_inv=spectral_inv,
            relax_time=relax_time,
            J=J,
            params=P,
        )


# ---------------------------------------------------------------------------
# Lightweight wrapper for toy/float-valued J functions (used by GA/SA tests
# and by scheme composition in hybrid.py) -- shares the same budget contract
# as ArchitectureEvaluator without requiring a full EP evaluation.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SuccessiveHalvingConfig:
    """Fidelity ladder + promotion fractions for successive-halving, an
    elimination-tournament structure for partial EP training. Default is a
    literal 3-rung halving ladder: evaluate the whole candidate set at FAST,
    keep the top 50% for STANDARD, keep the top 50% of *those* (25% of the
    original set) for FULL, and report the best FULL result --
    concentrating the expensive near-full-EP budget on a shrinking
    shortlist. Not a bias-free selection: a candidate that looks worse
    than the promotion cutoff at a low fidelity is eliminated even if it
    would have ranked better at a higher one -- this is a known, documented
    limitation, not something this mechanism tries to correct.
    """

    fidelities: tuple[FidelityConfig, ...] = (FAST, STANDARD, FULL)
    promote_fraction: tuple[float, ...] = (0.5, 0.5)

    def __post_init__(self) -> None:
        if len(self.promote_fraction) != len(self.fidelities) - 1:
            raise ValueError(
                "promote_fraction must have exactly len(fidelities)-1 entries "
                f"(got {len(self.promote_fraction)} for {len(self.fidelities)} fidelities)"
            )


@dataclass
class SuccessiveHalvingEvaluator:
    """Runs the successive-halving ladder of ``SuccessiveHalvingConfig`` over
    an explicit candidate set ``zs``.

    ``run(zs)`` returns one ``EvalResult`` per input candidate that was
    evaluated at least once, in input order (omitted only if the budget was
    already exhausted before phase 0 ever reached that candidate -- an
    extreme-budget edge case):
    a candidate eliminated at phase p keeps the result computed at phase p's
    fidelity (its last actual evaluation); a candidate that survives to the
    end carries the highest fidelity's result. Every phase's evaluations go
    through a fresh ``ArchitectureEvaluator`` (or ``evaluator_factory``, for
    testing/composition) bound to that phase's ``FidelityConfig``, so
    ``EvaluationBudget`` accounting (weighted by ``FidelityConfig.weight``)
    is respected exactly as for a single-fidelity run -- later phases simply
    evaluate fewer candidates, so the total spend shrinks automatically as
    the ladder progresses.
    """

    spec: topo.TopologySpec
    X: np.ndarray
    y: np.ndarray
    config: SuccessiveHalvingConfig = field(default_factory=SuccessiveHalvingConfig)
    mu1: float = 0.002  # see ArchitectureEvaluator's mu1/mu2/mu3 comment
    mu2: float = 0.006
    mu3: float = 0.00013
    seed: int = 0
    budget: EvaluationBudget | None = None
    use_io: bool = True
    eta: float = 0.5
    beta: float = 0.2
    evaluator_factory: Callable[[FidelityConfig], Callable] | None = None

    def _evaluator_for(self, fidelity: FidelityConfig):
        if self.evaluator_factory is not None:
            return self.evaluator_factory(fidelity)
        return ArchitectureEvaluator(
            self.spec, self.X, self.y, fidelity=fidelity, mu1=self.mu1, mu2=self.mu2, mu3=self.mu3,
            seed=self.seed, budget=self.budget, use_io=self.use_io, eta=self.eta, beta=self.beta,
        )

    def run(self, zs: list[np.ndarray]) -> list[EvalResult]:
        results: dict[int, EvalResult] = {}
        alive = list(range(len(zs)))
        n_phases = len(self.config.fidelities)
        for phase, fidelity in enumerate(self.config.fidelities):
            if not alive:
                break
            evaluator = self._evaluator_for(fidelity)
            for i in alive:
                if self.budget is not None and self.budget.exhausted():
                    continue
                results[i] = evaluator(zs[i])
            alive = sorted(alive, key=lambda i: results[i].J if i in results else float("inf"))
            if phase < n_phases - 1:
                frac = self.config.promote_fraction[phase]
                n_promote = max(1, int(round(len(alive) * frac)))
                alive = alive[:n_promote]
        return [results[i] for i in range(len(zs)) if i in results]

    def best(self, zs: list[np.ndarray]) -> EvalResult:
        results = self.run(zs)
        return min(results, key=lambda r: r.J)


@dataclass
class CountingEvaluator:
    """Wrap any ``fn(z) -> float`` (a cost J(a) to minimize) so it respects
    a shared ``EvaluationBudget``, exposing the same ``__call__`` contract
    GA/SA/hybrid rely on (an object with a ``.J`` attribute, here emulated
    via a tiny namespace)."""

    fn: Callable[[np.ndarray], float]
    budget: EvaluationBudget | None = None
    weight: float = 1.0

    def __call__(self, z: np.ndarray):
        val = self.fn(z)
        if self.budget is not None:
            self.budget.spend(self.weight)
        return val


def as_J(result) -> float:
    """Coerce an evaluator's return value (float or an object with ``.J``)
    to a plain float cost, used by ``genetic.py``/``trajectory.py``/
    ``hybrid.py`` so both toy float evaluators and ``ArchitectureEvaluator``
    work interchangeably."""
    return float(getattr(result, "J", result))


# ---------------------------------------------------------------------------
# Memetic final retrain, as a replacement for an ad hoc "N random lambda_0
# seeds, keep the one with lowest final EP cost" brute-force retrain of an
# already-selected architecture. This belongs here rather than in
# ArchitectureEvaluator because the
# per-candidate path used inside the GA/SA/hybrid search loop is meant to
# stay cheap and simple (many candidates, low fidelity); this function is
# specifically the more expensive, more reliable FINAL retrain of one
# already-chosen architecture, so it is a sibling entry point, not a mode of
# ArchitectureEvaluator.
# ---------------------------------------------------------------------------


def train_architecture_memetic(
    spec: topo.TopologySpec,
    z_or_masks: np.ndarray | dict,
    X: np.ndarray,
    y: np.ndarray,
    memetic_config: MemeticConfig | None = None,
    recipe: EPRecipe | None = None,
) -> tuple[dict, EvalResult]:
    """Train lambda for a FIXED architecture via ``memetic.MemeticOptimizer``
    instead of a single plain EP run (or a brute-force multi-seed loop),
    honestly evaluated on the full ``(X, y)`` at the end (see
    ``MemeticOptimizer.run``'s final full-dataset reevaluation).

    ``z_or_masks`` is either a binary edge vector ``z`` over ``spec``'s
    E_max (decoded via ``topo.z_to_masks``) or an already-built mask dict
    (``mask_ih``/``mask_io``/``mask_ho``/``mask_hh``/``mask_oo``) -- the
    latter lets a caller skip re-deriving masks from ``z`` when it already
    has them (e.g. straight from a GA/SA search result).

    Returns ``(best_P, EvalResult)``: ``EvalResult`` mirrors
    ``ArchitectureEvaluator``'s contract (same fields, ``fidelity="memetic"``)
    so this can be dropped into any place that already consumes
    ``EvalResult`` (reporting, comparison against a brute-force baseline,
    etc.), with ``EvalResult.params`` set to the memetic winner's ``P`` and
    an extra ``.J`` equal to the final full-dataset loss (mu1/mu2/mu3
    architecture penalties are not re-applied here: the architecture itself
    is fixed and already chosen, only lambda is being retrained).
    """
    if isinstance(z_or_masks, dict):
        masks = z_or_masks
        z = None  # not reconstructed from masks; EvalResult.z/n_edges are best-effort (see below)
    else:
        z = np.asarray(z_or_masks)
        masks = topo.z_to_masks(spec, z)

    use_hh = bool(np.any(masks.get("mask_hh"))) if masks.get("mask_hh") is not None else False
    use_oo = bool(np.any(masks.get("mask_oo"))) if masks.get("mask_oo") is not None else False

    cfg = memetic_config if memetic_config is not None else MemeticConfig()
    rec = recipe if recipe is not None else EPRecipe()

    optimizer = MemeticOptimizer(
        n_in=spec.n_in, n_h=spec.n_h, n_out=spec.n_out, X=X, y=y,
        config=cfg, recipe=rec, masks=masks, use_hh=use_hh, use_oo=use_oo,
    )
    result: MemeticResult = optimizer.run()

    arch = topo.decode(spec, z) if z is not None else None
    if z is not None:
        n_edges = int(z.sum())
    else:
        # Best-effort edge count straight from masks: IH/HO/IO are directed
        # (n_in,n_h)-style blocks (no double counting), HH/OO are symmetric
        # (i,j) and (j,i) both set for one undirected edge, so halved.
        n_edges = 0
        for key in ("mask_ih", "mask_io", "mask_ho"):
            m = masks.get(key)
            if m is not None:
                n_edges += int(np.count_nonzero(m))
        for key in ("mask_hh", "mask_oo"):
            m = masks.get(key)
            if m is not None:
                n_edges += int(np.count_nonzero(m)) // 2

    eval_result = EvalResult(
        z=z if z is not None else np.zeros(spec.n_emax, dtype=np.int8),
        architecture=arch,
        fidelity="memetic",
        loss=result.best_loss,
        accuracy=result.best_accuracy,
        n_edges=n_edges,
        spectral_margin_inv=0.0,
        relax_time=float(rec.steps_free),
        J=result.best_loss,
        params=result.best_P,
    )
    return result.best_P, eval_result
