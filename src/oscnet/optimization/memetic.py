"""Memetic scheme (A5.1 Sec. `hibrido`, "Formalizacion teorica de la
arquitectura elegida: esquema (B), memetico") -- the FIRST implementation
of this scheme. A5.1 formalizes it in full (representation, objective,
local-search/EP role, metaheuristic role, exploration/exploitation split,
cost, parallelization, elitism/monotonicity) but explicitly defers its
implementation and empirical evaluation to A5.2 (Sec. "Estatus del
esquema": "no se han ejecutado experimentos... Su implementacion y
evaluacion empirica se difieren explicitamente a A5.2"). This module is
that deferred implementation.

Scope, per the text's own restriction (subsection "Formalizacion teorica...",
"Representacion de una solucion"): the topology E is FIXED in this scheme --
it is NOT explored here (that is ``oscnet.optimization.genetic``'s job, over
z). ``MemeticOptimizer`` optimizes the *continuous* parameters
lambda=(K,b) -- here, a full ``general_ep``-style parameter dict P -- for one
fixed architecture, using a population of P's cooperating via EP (local
search / exploitation) + selection/crossover/mutation (exploration).

What is implemented, matching the text's own division of labor exactly:

- **Representacion**: each individual is a complete ``general_ep`` parameter
  dict P=(W_ih, W_io, W_ho, W_hh, W_oo, b_h, b_o) for a fixed (n_in, n_h,
  n_out) and fixed sparsity masks (optional, A5.2 extension) -- ``N_pop``
  such individuals.
- **Que queda a cargo de EP**: ``E_EP`` epochs of ``general_ep.train_epoch``
  (free+nudged relaxation) per individual, on a minibatch of the dataset --
  EP itself is reused verbatim, never reimplemented.
- **Que queda a cargo de la metaheuristica**: tournament selection over
  L-bar evaluated via ``general_ep.evaluate``'s free-phase relaxation (no
  extra nudged relaxation needed for selection, per the text), arithmetic
  crossover, additive-Gaussian mutation with a decreasing-scale schedule,
  elitism.
- **Simetria**: W_hh/W_oo (when active) are full symmetric zero-diagonal
  matrices in ``general_ep``'s P (see ``general_ep._symmetric_zero_diag``,
  used in ``rhs``/``ep_update``/``energy``). Crossover and mutation on these
  blocks only ever draw one random value per *unordered* pair (upper
  triangle) and mirror it to the lower triangle, so K_ij=K_ji is preserved
  by construction, never merely repaired after the fact.
- **Enmascarado**: architecture masks (``mask_ih``/``mask_io``/``mask_ho``/
  ``mask_hh``/``mask_oo``, A5.2 extension) are re-applied after every
  crossover and mutation step, mirroring the masking discipline
  ``general_ep._apply_mask`` already established for ``init_params``/
  ``ep_update`` -- a masked-out (architecturally absent) entry can never be
  reactivated by a genetic operator.
- **Presupuesto**: total EP epochs actually spent, plus the nominal
  N_pop*E_EP*G_max cost the text's own "Costo computacional" paragraph
  describes (an upper bound assuming the whole population is retrained every
  generation), so a caller can compare this scheme against a plain
  single-individual EP baseline on equal footing.
- **Reproducibilidad**: a single ``numpy.random.Generator`` seeded from
  ``MemeticConfig.seed``; no global ``np.random`` state is touched.

Design decisions not literally fixed by the text (see cambios.md for the
full rationale, dated alongside this module's introduction):

1. **Crossover type**: arithmetic (per-coordinate convex combination), not
   uniform swap -- chosen because it composes naturally with the symmetry
   requirement above (a convex combination of two symmetric matrices, using
   the *same* coefficient for entry (i,j) and (j,i), is itself symmetric by
   construction, with no separate repair step needed).
2. **Mutation/temperature schedule**: geometric decay of the mutation sigma
   from ``sigma0`` (generation 0) to ``sigma_min`` (generation ``g_max``).
3. **Elitism freezes elites completely** (excluded from EP local search too,
   not just from crossover/mutation, between the generation they become
   elite and the one after): this is what makes
   ``min_p Lbar(lambda_t^(p))`` *deterministically* non-increasing in t (an
   elite's recorded loss can never be revisited by a possibly-unlucky
   minibatch EP step), mirroring exactly how ``genetic.PopulationOptimizer``
   guarantees fitness monotonicity (elites are copied with their fitness,
   never re-evaluated).
4. **EP is applied once, at the moment an individual is created** (initial
   random init, or freshly produced by crossover+mutation), rather than to
   the whole population every generation: functionally equivalent under (3)
   (a frozen elite would gain nothing from further EP anyway) and cheaper,
   since already-EP-refined parents are not redundantly retrained on every
   generation they happen to be selected as a tournament parent.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from oscnet.experiments import general_ep as ep

# ---------------------------------------------------------------------------
# EP recipe (dataset-tuned EP hyperparameters, reused verbatim per epoch)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EPRecipe:
    """The EP hyperparameters used for every local-search epoch (Sec.
    `hiperparametros`'s eta/beta schedule, here held fixed for simplicity --
    see cambios.md)."""

    eta: float = 0.5
    beta: float = 0.2
    t_free: tuple[float, float] = (0.0, 8.0)
    t_nudge: tuple[float, float] = (0.0, 4.0)
    steps_free: int = 60
    steps_nudge: int = 30
    use_io: bool = True


# ---------------------------------------------------------------------------
# Config / result dataclasses
# ---------------------------------------------------------------------------


@dataclass
class MemeticConfig:
    n_pop: int = 10
    n_elite: int = 2
    e_ep: int = 2  # E_EP: EP epochs of local search per individual, at birth
    g_max: int = 20
    tournament_k: int = 3
    p_crossover: float = 0.9
    mutation_rate: float = 0.1  # fraction of coordinates perturbed per block
    sigma0: float = 0.2
    sigma_min: float = 0.01
    minibatch_size: int | None = None  # None = use the whole dataset every time
    init_scale: float = 0.5
    seed: int = 0


@dataclass
class MemeticGenerationRecord:
    generation: int
    best_loss: float
    mean_loss: float
    total_ep_epochs: int  # cumulative, actual


@dataclass
class MemeticResult:
    best_P: dict
    best_loss: float
    best_accuracy: float
    history: list[MemeticGenerationRecord] = field(default_factory=list)
    final_population: list[dict] = field(default_factory=list)
    final_losses: np.ndarray | None = None
    total_ep_epochs: int = 0  # actually spent (this module's design, see cambios.md point 4)
    nominal_ep_epochs: int = 0  # N_pop * E_EP * G_max, the text's own worst-case formula


# ---------------------------------------------------------------------------
# Block bookkeeping: which P-dict blocks are symmetric/zero-diagonal, and
# their corresponding mask key (A5.2 extension)
# ---------------------------------------------------------------------------

_SYMMETRIC_BLOCKS = {"W_hh", "W_oo"}
_ALL_BLOCKS = ("W_ih", "W_io", "W_ho", "b_h", "b_o", "W_hh", "W_oo")
_MASK_KEY = {"W_ih": "mask_ih", "W_io": "mask_io", "W_ho": "mask_ho", "W_hh": "mask_hh", "W_oo": "mask_oo"}


def _apply_masks(P: dict, masks: dict | None) -> None:
    """In-place: zero out masked-off entries of every block that has a mask
    (mirrors ``general_ep._apply_mask``'s discipline)."""
    if not masks:
        return
    for key, mask_key in _MASK_KEY.items():
        m = masks.get(mask_key)
        if m is not None:
            P[key] = P[key] * m


def _copy_P(P: dict) -> dict:
    return {k: v.copy() for k, v in P.items()}


# ---------------------------------------------------------------------------
# Crossover (arithmetic, per-coordinate; symmetric blocks drawn on the upper
# triangle and mirrored so K_ij=K_ji is preserved by construction)
# ---------------------------------------------------------------------------


def _crossover_block(a: np.ndarray, b: np.ndarray, rng: np.random.Generator, symmetric: bool) -> tuple[np.ndarray, np.ndarray]:
    if symmetric:
        n = a.shape[0]
        alpha = np.zeros_like(a)
        iu = np.triu_indices(n, k=1)
        alpha[iu] = rng.random(len(iu[0]))
        alpha = alpha + alpha.T
    else:
        alpha = rng.random(a.shape)
    c1 = alpha * a + (1.0 - alpha) * b
    c2 = alpha * b + (1.0 - alpha) * a
    return c1, c2


def crossover(P1: dict, P2: dict, rng: np.random.Generator, p_crossover: float, masks: dict | None = None) -> tuple[dict, dict]:
    """Arithmetic crossover over every block of the parameter dict (design
    decision 1, see module docstring). With probability ``1-p_crossover`` the
    parents are passed through unchanged (copies)."""
    if rng.random() >= p_crossover:
        return _copy_P(P1), _copy_P(P2)
    c1, c2 = {}, {}
    for key in _ALL_BLOCKS:
        c1[key], c2[key] = _crossover_block(P1[key], P2[key], rng, key in _SYMMETRIC_BLOCKS)
    _apply_masks(c1, masks)
    _apply_masks(c2, masks)
    return c1, c2


# ---------------------------------------------------------------------------
# Mutation (additive Gaussian on a random coordinate subset; symmetric blocks
# perturbed only on the upper triangle, mirrored, keeping the zero diagonal)
# ---------------------------------------------------------------------------


def _mutate_block(a: np.ndarray, rng: np.random.Generator, rate: float, sigma: float, symmetric: bool) -> np.ndarray:
    if symmetric:
        n = a.shape[0]
        iu = np.triu_indices(n, k=1)
        m = len(iu[0])
        flip = rng.random(m) < rate
        noise_vals = rng.normal(scale=sigma, size=m) * flip
        noise = np.zeros_like(a)
        noise[iu] = noise_vals
        noise = noise + noise.T
    else:
        flip = rng.random(a.shape) < rate
        noise = rng.normal(scale=sigma, size=a.shape) * flip
    return a + noise


def mutate(P: dict, rng: np.random.Generator, rate: float, sigma: float, masks: dict | None = None) -> dict:
    """Additive Gaussian mutation over every block (design decision 2:
    sigma decreases geometrically across generations, see ``MemeticOptimizer``)."""
    child = {}
    for key in _ALL_BLOCKS:
        child[key] = _mutate_block(P[key], rng, rate, sigma, key in _SYMMETRIC_BLOCKS)
    _apply_masks(child, masks)
    return child


# ---------------------------------------------------------------------------
# Optimizer
# ---------------------------------------------------------------------------


@dataclass
class MemeticOptimizer:
    """A5.1 scheme (B), memetic EP+population training of lambda for one
    FIXED architecture. See module docstring for the exact scope and design
    decisions."""

    n_in: int
    n_h: int
    n_out: int
    X: np.ndarray
    y: np.ndarray
    config: MemeticConfig = field(default_factory=MemeticConfig)
    recipe: EPRecipe = field(default_factory=EPRecipe)
    masks: dict | None = None  # mask_ih/io/ho/hh/oo (None entries = dense)
    use_hh: bool = False
    use_oo: bool = False

    def __post_init__(self) -> None:
        self.rng = np.random.default_rng(self.config.seed)

    # -- helpers -----------------------------------------------------------

    def _minibatch(self) -> tuple[np.ndarray, np.ndarray]:
        n = self.X.shape[0]
        size = self.config.minibatch_size
        if size is None or size >= n:
            return self.X, self.y
        idx = self.rng.choice(n, size=size, replace=False)
        return self.X[idx], self.y[idx]

    def _mask_kwargs(self) -> dict:
        return self.masks if self.masks else {
            "mask_ih": None, "mask_io": None, "mask_ho": None, "mask_hh": None, "mask_oo": None,
        }

    def _local_search(self, P: dict) -> int:
        """E_EP epochs of ``general_ep.train_epoch`` on a fresh minibatch,
        in place. Returns the number of epochs actually run."""
        rec = self.recipe
        mask_kwargs = self._mask_kwargs()
        for _ in range(self.config.e_ep):
            X_mb, y_mb = self._minibatch()
            ep.train_epoch(
                X_mb, y_mb, P, self.n_h, self.n_out,
                eta=rec.eta, beta=rec.beta, t_free=rec.t_free, t_nudge=rec.t_nudge,
                steps_free=rec.steps_free, steps_nudge=rec.steps_nudge,
                use_io=rec.use_io, update_hh=self.use_hh, update_oo=self.use_oo,
                **mask_kwargs,
            )
        return self.config.e_ep

    def _loss(self, P: dict, X: np.ndarray, y: np.ndarray) -> tuple[float, float]:
        """L-bar (mean 1-cos(theta_o*-target)) and accuracy, via EP's own
        free-phase relaxation (no nudged phase needed for selection, per the
        text)."""
        acc, _, _, theta_o = ep.evaluate(X, y, P, self.n_h, self.n_out, t_span=self.recipe.t_free, n_steps=self.recipe.steps_free)
        Y = ep.target_phase(y, self.n_out)
        loss = float(np.mean(np.sum(1 - np.cos(theta_o - Y), axis=1)))
        return loss, acc

    def _tournament(self, losses: np.ndarray) -> int:
        """Minimizing tournament: returns the index of the LOWEST-loss
        individual among ``tournament_k`` random draws."""
        k = min(self.config.tournament_k, len(losses))
        idx = self.rng.choice(len(losses), size=k, replace=False)
        return int(idx[np.argmin(losses[idx])])

    def _sigma(self, gen: int) -> float:
        cfg = self.config
        if cfg.g_max <= 1 or cfg.sigma0 <= 0:
            return cfg.sigma0
        frac = min(1.0, gen / cfg.g_max)
        ratio = cfg.sigma_min / cfg.sigma0 if cfg.sigma0 > 0 else 0.0
        return cfg.sigma0 * (ratio ** frac)

    def _init_individual(self, seed: int) -> dict:
        return ep.init_params(
            self.n_in, self.n_h, self.n_out, scale=self.config.init_scale, seed=seed,
            use_io=self.recipe.use_io, use_hh=self.use_hh, use_oo=self.use_oo,
            **self._mask_kwargs(),
        )

    # -- main loop -----------------------------------------------------------

    def run(self) -> MemeticResult:
        cfg = self.config
        total_epochs = 0

        # Initial population: each individual undergoes E_EP epochs of local
        # search "at birth" (design decision 4).
        pop: list[dict] = []
        for p in range(cfg.n_pop):
            P = self._init_individual(seed=int(self.rng.integers(0, 2**31 - 1)))
            total_epochs += self._local_search(P)
            pop.append(P)
        losses = np.array([self._loss(P, self.X, self.y)[0] for P in pop])

        history = [MemeticGenerationRecord(
            generation=0, best_loss=float(np.min(losses)), mean_loss=float(np.mean(losses)),
            total_ep_epochs=total_epochs,
        )]

        for gen in range(1, cfg.g_max + 1):
            order = np.argsort(losses)
            elite_idx = order[: cfg.n_elite]
            new_pop = [_copy_P(pop[i]) for i in elite_idx]
            new_losses = [float(losses[i]) for i in elite_idx]

            sigma = self._sigma(gen)
            while len(new_pop) < cfg.n_pop:
                i1 = self._tournament(losses)
                i2 = self._tournament(losses)
                c1, c2 = crossover(pop[i1], pop[i2], self.rng, cfg.p_crossover, self.masks)
                c1 = mutate(c1, self.rng, cfg.mutation_rate, sigma, self.masks)
                c2 = mutate(c2, self.rng, cfg.mutation_rate, sigma, self.masks)
                for c in (c1, c2):
                    if len(new_pop) >= cfg.n_pop:
                        break
                    total_epochs += self._local_search(c)
                    loss_c, _ = self._loss(c, self.X, self.y)
                    new_pop.append(c)
                    new_losses.append(loss_c)

            pop = new_pop[: cfg.n_pop]
            losses = np.array(new_losses[: cfg.n_pop])

            history.append(MemeticGenerationRecord(
                generation=gen, best_loss=float(np.min(losses)), mean_loss=float(np.mean(losses)),
                total_ep_epochs=total_epochs,
            ))

        best_idx = int(np.argmin(losses))
        best_P = pop[best_idx]
        best_loss, best_acc = self._loss(best_P, self.X, self.y)

        nominal = cfg.n_pop * cfg.e_ep * cfg.g_max

        return MemeticResult(
            best_P=best_P, best_loss=best_loss, best_accuracy=best_acc,
            history=history, final_population=pop, final_losses=losses,
            total_ep_epochs=total_epochs, nominal_ep_epochs=nominal,
        )
