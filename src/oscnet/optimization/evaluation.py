"""Architecture evaluator: J(a) via the bilevel EP integration of A5.2.

Implements:

- Sec. "Funcion de evaluacion de una arquitectura" (Eq. `vector-criterios`,
  Eq. `suma-ponderada`): the multicriterion vector F(a) and its weighted-sum
  scalarization J(a) = Lbar(a,lambda*(a)) + mu1|E(a)| + mu2*lambda_min(H)^-1
  + mu3*T_relax(a), adopted as the "formulacion de trabajo" (Observacion
  `no-eleccion-jf`). Seed-variance (the fifth F(a) component) is left to the
  caller running the evaluator across multiple seeds -- it is expensive and
  the spec explicitly frames it as a diagnostic computed "sobre semillas",
  not part of a single evaluation.
- Sec. `evaluacion-costo` ("Evaluacion rapida de arquitecturas: fidelidad
  multiple"): three fidelity presets (FAST/STANDARD/FULL), tagged on every
  result.
- Sec. `integracion-ep` (Eq. `problema-anidado`): lambda*(a) is obtained by
  calling the existing ``oscnet.experiments.general_ep`` machinery
  (``init_params``, ``train_epoch``, ``evaluate``) -- EP itself is never
  reimplemented here.
- The "presupuesto de evaluaciones" (evaluations budget) shared across
  GA/SA/hybrid (outer instructions Sec. 9-10).

Spectral margin: A3.2 Prop. 5.1 / A4.1 Prop. 6.1 define the grounded
Laplacian H = D - A + G for a *fixed* all-to-all tripartite topology. No
existing helper in ``oscnet.core``/``oscnet.observables`` builds H for an
arbitrary sparse subgraph with an explicit ground-coupling vector (searched
via ``grep`` for "laplacian"/"grounded"/"spectral" -- only
``core.step_analysis.jacobian_spectral_radius`` exists, which is a generic
CasADi Jacobian spectral radius of the *dynamics*, not this specific
D-A+G construction), so ``grounded_laplacian`` below is a new minimal
implementation local to this package, not a duplication of anything found.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable

import numpy as np

from oscnet.experiments import general_ep as ep

from . import topology as topo

# ---------------------------------------------------------------------------
# Evaluation budget (outer Sec. 9/10, "Presupuesto de evaluaciones")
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
# Grounded Laplacian / spectral margin (A3.2 Prop. 5.1, A4.1 Prop. 6.1)
# ---------------------------------------------------------------------------


def grounded_laplacian(K: np.ndarray, ground_mask: np.ndarray | None = None, g: np.ndarray | None = None) -> np.ndarray:
    """H = D - A + G for a weighted adjacency ``K`` (symmetric, zero diagonal).

    D = diag(sum_j |K_ij|) (degree by absolute coupling strength), A = K
    (weighted adjacency), G = diag(g) the ground-coupling vector (e.g. the
    bias ``b_i`` of Eq. `energia-general-52`, zero for nodes without a
    ground term such as clamped inputs). ``ground_mask``, if given, zeroes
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
    """lambda_min(H), the spectral margin of Eq. `vector-criterios`."""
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
# Result dataclass: raw components kept separate (outer Sec. 9)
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
    the scalarized J(a) (Eq. `suma-ponderada`) plus every raw component.

    Increments ``budget`` (if given) by ``fidelity.weight`` on every call and
    raises nothing when the budget is already exhausted -- callers (GA/SA/
    hybrid) are expected to check ``budget.exhausted()`` themselves *before*
    calling, so the last call that crosses the threshold still completes
    (simplifies bookkeeping without ever silently skipping an evaluation the
    caller explicitly requested).
    """

    spec: topo.TopologySpec
    X: np.ndarray  # (n_samples, n_in) inputs
    y: np.ndarray  # (n_samples,) integer labels
    fidelity: FidelityConfig = STANDARD
    mu1: float = 0.01  # edge-count penalty weight
    mu2: float = 0.0  # spectral-margin^-1 penalty weight (default off, expensive)
    mu3: float = 0.0  # relax-time penalty weight (default off)
    seed: int = 0
    budget: EvaluationBudget | None = None
    use_io: bool = True
    eta: float = 0.5
    beta: float = 0.2

    def __call__(self, z: np.ndarray) -> EvalResult:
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
            spectral_inv = 1.0 / lam_min if lam_min > 1e-12 else float("inf")

        relax_time = float(self.fidelity.steps_free)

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
