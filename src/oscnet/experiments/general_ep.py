"""Generic tripartite oscillator network trained by Equilibrium Propagation.

A tripartite architecture of ``N_in`` clamped input phases, ``N_h`` free
hidden oscillators and ``N_out`` free output oscillators, with I-H / I-O /
H-O coupling (optionally H-H / O-O too, see "Sparse topology support"
below) plus a bias coupling of every free oscillator to a fixed ground
reference ``theta_0 = 0``.

Readout: the binary absolute rule when ``N_out == 1`` (class 1 iff
``cos(theta_o) < 0``), and the M-rail one-hot rule
(``argmax_k cos(theta_o_k)``, target phase 0 for the true class and pi for
every other) when ``N_out > 1``.

Relation to ``core.models`` -- single source of truth for the dynamics:
every relaxation here is literally a clamped solve of an
``OscillatorModel`` (``KuramotoModel(alpha=0.0)`` by default, passed as
``model=`` and swappable), not an independent rederivation of the coupling
law. The tripartite network plus its ground reference and (during the
nudge phase) its virtual per-output target oscillators are all assembled
into one augmented coupling matrix ``K`` (see ``build_augmented_K``), with
inputs/ground/targets marked clamped (``core.models.OscillatorModel.
clamped_state_indices``) and the free hidden/output oscillators integrated
via ``core.integrators.get_rhs_numpy_batched_clamped`` + the shared
``rk4_step`` primitive, batched over an entire training minibatch as one
vectorized numpy computation. ``tests/test_general_ep_core_equivalence.py``
locks in that this augmented-``K`` construction reproduces the exact
``dtheta_i/dt = omega_i + sum_j K_ij sin(theta_j - theta_i)`` /
``E = -sum_{i<j} K_ij cos(theta_i-theta_j)`` convention of
``KuramotoModel(alpha=0.0)``, including the nudge term (a virtual
oscillator clamped at the target phase, coupled with weight ``beta``).
Because the dynamics are parameterized by ``model``, swapping in a
different ``OscillatorModel`` (different phase-lag ``alpha``, or a model
with its own damping/amplitude dynamics) changes what Equilibrium
Propagation trains against without touching this module's training logic
(``ep_update``, ``train_epoch``, readout) at all.

Corner degeneracy (relevant whenever some inputs are clamped exactly to
``{0, pi}``, e.g. XOR): ``theta = 0`` is an *exact* stationary point of the
free dynamics regardless of the weights, because every pairwise term is
``sin(k*pi) = 0``. Relaxation therefore starts from a small fixed offset
(``theta_h = 0.1``, ``theta_o = -0.1``) rather than exactly 0, breaking that
degeneracy without adding stochasticity.

``train_epoch`` re-derives this offset from scratch every epoch (it does
not warm-start the free phase from the previous epoch's equilibrium, even
though EP's quasi-static weight updates would make that a plausible
compute-saving optimization). This was measured, not assumed:
``benchmarks/warmstart_ab_test.py`` found warm-starting the free phase
consistently *worse* on XOR (30 seeds, 150 epochs) -- 36.7% of cold-start
runs reach 100% accuracy vs. 23.3% of warm-started ones, with lower mean
accuracy throughout. The fixed-offset restart every epoch likely acts as a
mild, deterministic escape from the corner degeneracy above; warm-starting
from an already-imperfect equilibrium instead compounds on it. Kept as the
default based on this result, not changed.

Sparse topology support
------------------------
The tripartite coupling need not be dense I-H/I-O/H-O: two extensions
support arbitrary sparse topologies over the same five-block structure
(I-H, I-O, H-O, H-H, O-O), used by ``oscnet.optimization`` for architecture
search.

1. Optional symmetric ``W_hh``/``W_oo`` blocks (zero diagonal, no
   self-coupling), gated by ``use_hh``/``use_oo`` (default ``False``,
   mirroring the existing ``use_io`` flag), contributing the extra coupling
   terms to ``rhs``/``energy`` only when enabled, and updated analogously
   to ``W_ih``/``W_ho`` by ``ep_update`` when ``update_hh``/``update_oo`` is
   set.
2. An optional boolean edge mask per block (``mask_ih``, ``mask_io``,
   ``mask_ho``, ``mask_hh``, ``mask_oo``; ``None`` means "dense/all-to-all",
   i.e. the previous behaviour). A masked-out entry is forced to stay
   exactly zero through both ``rhs`` (the corresponding W is multiplied by
   its mask before use) and ``ep_update`` (the update delta itself is
   masked before being added, so a zeroed entry can never drift away from
   zero). This is what lets ``oscnet.optimization.topology.z_to_masks`` turn
   a binary architecture vector ``z`` into an evaluable network: dense W
   arrays of fixed shape plus a sparsity mask, rather than ragged
   per-architecture arrays.

Every such parameter defaults to the prior behaviour (``use_hh=False``,
``use_oo=False``, all masks ``None``), so existing call sites keep working
unmodified and numerically identical -- verified by
``tests/test_general_ep_extension.py``.
"""

from __future__ import annotations

import numpy as np

from oscnet.core.integrators import (
    get_rhs_numpy_batched_clamped,
    get_rhs_numpy_batched_clamped_sparse,
    rk4_step,
)
from oscnet.core.models import KuramotoModel, OscillatorModel
from oscnet.experiments.costs import DEFAULT_COST, DEFAULT_EPS, check_cost, cost_value, force_profile

DEFAULT_MODEL: OscillatorModel = KuramotoModel(alpha=0.0)

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------


def _symmetric_zero_diag(rng: np.random.Generator, n: int, scale: float) -> np.ndarray:
    """A symmetric (n, n) matrix, zero diagonal (no self-coupling), random
    upper triangle mirrored to the lower one."""
    M = rng.normal(scale=scale, size=(n, n))
    M = np.triu(M, k=1)
    M = M + M.T
    return M


def _apply_mask(W: np.ndarray | None, mask: np.ndarray | None) -> np.ndarray | None:
    """Zero out entries where ``mask`` is False. ``mask=None`` is a no-op
    (dense/all-to-all)."""
    if W is None or mask is None:
        return W
    return W * mask


def init_params(
    n_in: int,
    n_h: int,
    n_out: int,
    scale: float = 0.5,
    seed: int = 0,
    use_io: bool = True,
    use_hh: bool = False,
    use_oo: bool = False,
    mask_ih: np.ndarray | None = None,
    mask_io: np.ndarray | None = None,
    mask_ho: np.ndarray | None = None,
    mask_hh: np.ndarray | None = None,
    mask_oo: np.ndarray | None = None,
) -> dict:
    """Small random initialization for (W_ih, W_io, W_ho, b_h, b_o), plus
    optional sparse-topology blocks (W_hh, W_oo) -- see module docstring.

    ``use_io=False`` removes the direct I-O edges: ``W_io`` is fixed at zero
    and excluded from training (see ``ep_update``), so every input-to-output
    influence is forced through the hidden layer (I-H-O only) -- an ablation
    for testing whether a direct input-output path is necessary for a given
    task.

    ``use_hh``/``use_oo`` (default ``False``) add symmetric zero-diagonal
    ``W_hh``/``W_oo`` blocks (H-H / O-O edges). ``mask_*`` (default
    ``None`` = dense/all-to-all) are boolean arrays of the same shape as the
    corresponding W block; masked-out entries are zeroed here and kept at
    zero by ``rhs``/``ep_update``.
    """
    rng = np.random.default_rng(seed)
    P = {
        "W_ih": rng.normal(scale=scale, size=(n_in, n_h)),
        "W_io": rng.normal(scale=scale, size=(n_in, n_out)) if use_io else np.zeros((n_in, n_out)),
        "W_ho": rng.normal(scale=scale, size=(n_h, n_out)),
        "b_h": rng.normal(scale=scale, size=(n_h,)),
        "b_o": rng.normal(scale=scale, size=(n_out,)),
        "W_hh": _symmetric_zero_diag(rng, n_h, scale) if use_hh else np.zeros((n_h, n_h)),
        "W_oo": _symmetric_zero_diag(rng, n_out, scale) if use_oo else np.zeros((n_out, n_out)),
    }
    P["W_ih"] = _apply_mask(P["W_ih"], mask_ih)
    P["W_io"] = _apply_mask(P["W_io"], mask_io)
    P["W_ho"] = _apply_mask(P["W_ho"], mask_ho)
    P["W_hh"] = _apply_mask(P["W_hh"], mask_hh)
    P["W_oo"] = _apply_mask(P["W_oo"], mask_oo)
    return P


def count_params(n_in: int, n_h: int, n_out: int, use_io: bool = True, use_hh: bool = False, use_oo: bool = False) -> int:
    """Total number of trainable parameters: I-H + [I-O] + H-O + biases +
    [H-H] + [O-O] (bracketed blocks only when enabled). With
    ``use_io=False`` the (fixed-zero, untrained) I-O block is excluded.
    ``use_hh``/``use_oo`` add the ``(n_h choose 2)``/``(n_out choose 2)``
    H-H/O-O degrees of freedom."""
    from math import comb

    io = n_in * n_out if use_io else 0
    hh = comb(n_h, 2) if use_hh else 0
    oo = comb(n_out, 2) if use_oo else 0
    return n_in * n_h + io + n_h * n_out + n_h + n_out + hh + oo


def weight_norms(P: dict) -> dict:
    """Frobenius/L2 norm of each parameter block, for tracking training."""
    return {k: float(np.linalg.norm(v)) for k, v in P.items()}


# ---------------------------------------------------------------------------
# Augmented network: ground + inputs + hidden + outputs [+ nudge targets]
# ---------------------------------------------------------------------------


def _node_layout(n_in: int, n_h: int, n_out: int, use_target: bool) -> tuple[int, int, int, int, int | None, int]:
    """Index offsets (ground, inputs, hidden, outputs, [targets]) into the
    augmented state -- see ``build_augmented_K``."""
    g = 0
    i0 = g + 1
    h0 = i0 + n_in
    o0 = h0 + n_h
    if use_target:
        t0 = o0 + n_out
        N = t0 + n_out
    else:
        t0 = None
        N = o0 + n_out
    return g, i0, h0, o0, t0, N


def build_augmented_K(P: dict, n_in: int, n_h: int, n_out: int, beta: float = 0.0):
    """Symmetric coupling matrix over (ground, inputs, hidden, outputs,
    [virtual nudge targets if ``beta != 0``]) encoding every edge this
    module trains: the bias-to-ground block, I-H/I-O/H-O, optional H-H/O-O,
    and (during the nudge phase) each output's own target edge with weight
    ``beta``. This is the exact augmented network
    ``tests/test_general_ep_core_equivalence.py`` validates against
    ``core.models.KuramotoModel`` -- see module docstring.

    Returns ``(K, layout)`` with ``layout = (g, i0, h0, o0, t0, N)``.
    """
    use_target = beta != 0.0
    g, i0, h0, o0, t0, N = _node_layout(n_in, n_h, n_out, use_target)
    K = np.zeros((N, N))

    K[g, h0 : h0 + n_h] = P["b_h"]
    K[h0 : h0 + n_h, g] = P["b_h"]
    K[g, o0 : o0 + n_out] = P["b_o"]
    K[o0 : o0 + n_out, g] = P["b_o"]

    K[i0 : i0 + n_in, h0 : h0 + n_h] = P["W_ih"]
    K[h0 : h0 + n_h, i0 : i0 + n_in] = P["W_ih"].T
    K[i0 : i0 + n_in, o0 : o0 + n_out] = P["W_io"]
    K[o0 : o0 + n_out, i0 : i0 + n_in] = P["W_io"].T
    K[h0 : h0 + n_h, o0 : o0 + n_out] = P["W_ho"]
    K[o0 : o0 + n_out, h0 : h0 + n_h] = P["W_ho"].T

    W_hh = P.get("W_hh")
    if W_hh is not None and np.any(W_hh):
        K[h0 : h0 + n_h, h0 : h0 + n_h] = W_hh
    W_oo = P.get("W_oo")
    if W_oo is not None and np.any(W_oo):
        K[o0 : o0 + n_out, o0 : o0 + n_out] = W_oo

    if use_target:
        idx = np.arange(n_out)
        K[o0 + idx, t0 + idx] = beta
        K[t0 + idx, o0 + idx] = beta

    return K, (g, i0, h0, o0, t0, N)


def _clamped_mask_and_values(theta_in: np.ndarray, y, layout, beta: float) -> tuple[np.ndarray, np.ndarray]:
    """Boolean clamped mask and per-sample clamped values (ground=0,
    inputs=theta_in, [targets=y]) over the augmented state of ``layout``
    (see ``build_augmented_K``), in the ascending index order
    ``get_rhs_numpy_batched_clamped`` expects."""
    g, i0, h0, o0, t0, N = layout
    use_target = beta != 0.0
    n_in = theta_in.shape[1]
    B = theta_in.shape[0]

    mask = np.zeros(N, dtype=bool)
    mask[g] = True
    mask[i0 : i0 + n_in] = True
    cols = [np.zeros((B, 1)), theta_in]
    if use_target:
        n_out = y.shape[1]
        mask[t0 : t0 + n_out] = True
        cols.append(y)
    return mask, np.concatenate(cols, axis=1)


def _build_omega(layout, n_h: int, n_out: int, omega_h=None, omega_o=None) -> np.ndarray:
    """Natural-frequency vector over the augmented network: zero on every
    clamped node (ground/inputs/[target] -- they do not integrate, so a
    frequency there is meaningless), ``omega_h``/``omega_o`` (default zero,
    reproducing the library's original fixed-omega=0 behaviour exactly) on
    the free hidden/output blocks. Needed to study frequency-mismatch
    sensitivity (natural-frequency dispersion between physical oscillators
    in a real substrate) -- general_ep hardcoded omega=0 everywhere until
    this was added."""
    g, i0, h0, o0, t0, N = layout
    omega = np.zeros(N)
    if omega_h is not None:
        omega[h0 : h0 + n_h] = omega_h
    if omega_o is not None:
        omega[o0 : o0 + n_out] = omega_o
    return omega


# ---------------------------------------------------------------------------
# Dynamics: clamped relaxation of `model` over the augmented network above
# ---------------------------------------------------------------------------


def rhs(theta_in, theta_h, theta_o, P, beta: float = 0.0, y=None, model: OscillatorModel = DEFAULT_MODEL,
        omega_h=None, omega_o=None):
    """Batched vector field for the free (hidden/output) oscillators, built
    from ``model`` over the augmented network of ``build_augmented_K`` --
    see module docstring. Shapes: theta_in (B,N_in), theta_h (B,N_h),
    theta_o (B,N_out). Returns (dtheta_h, dtheta_o), same shapes as
    (theta_h, theta_o). ``omega_h``/``omega_o`` (default ``None`` = zero,
    the library's original behaviour) are per-oscillator natural
    frequencies for the free hidden/output units -- see ``_build_omega``."""
    n_h, n_out = theta_h.shape[1], theta_o.shape[1]
    K, layout = build_augmented_K(P, theta_in.shape[1], n_h, n_out, beta=beta)
    mask, x_clamped = _clamped_mask_and_values(theta_in, y, layout, beta)
    N = layout[-1]
    omega = _build_omega(layout, n_h, n_out, omega_h, omega_o)
    f, _, _ = get_rhs_numpy_batched_clamped(model, N, K, omega, mask, x_clamped)
    dx_free = f(np.concatenate([theta_h, theta_o], axis=1))
    return dx_free[:, :n_h], dx_free[:, n_h:]


def relax(
    theta_in,
    P: dict,
    n_h: int,
    n_out: int,
    t_span: tuple[float, float] = (0.0, 8.0),
    n_steps: int = 60,
    beta: float = 0.0,
    y=None,
    theta_h0=None,
    theta_o0=None,
    record: bool = False,
    model: OscillatorModel = DEFAULT_MODEL,
    omega_h=None,
    omega_o=None,
    cost: str = DEFAULT_COST,
    eps: float = DEFAULT_EPS,
):
    """Fixed-step RK4 relaxation of the free (``beta=0``) or nudged
    (``beta!=0``) dynamics, batched over samples: a clamped relaxation of
    ``model`` (default ``KuramotoModel(alpha=0.0)``) over the augmented
    network of ``build_augmented_K``, stepped via the shared
    ``core.integrators.rk4_step`` primitive. The augmented ``K``/mask/
    clamped-values are built once per call and reused across every RK4
    substep (unlike calling ``rhs`` in a loop, which would rebuild them
    redundantly). With ``record=True`` also returns the full
    ``(n_steps+1, B, n_h/n_out)`` phase trajectories. ``omega_h``/
    ``omega_o`` -- see ``rhs``/``_build_omega``. ``cost`` (``"cosine"`` or ``"log"``) and ``eps``
    select the output cost of a nudged relaxation (see ``oscnet.experiments.costs``); the cosine cost
    is the coupling to the clamped target, and the log cost adds the difference of the two forces."""
    check_cost(cost, eps)
    B = theta_in.shape[0]
    t0, tf = t_span
    h = (tf - t0) / n_steps
    theta_h = np.full((B, n_h), 0.1) if theta_h0 is None else theta_h0.copy()
    theta_o = np.full((B, n_out), -0.1) if theta_o0 is None else theta_o0.copy()

    K, layout = build_augmented_K(P, theta_in.shape[1], n_h, n_out, beta=beta)
    mask, x_clamped = _clamped_mask_and_values(theta_in, y, layout, beta)
    N = layout[-1]
    omega = _build_omega(layout, n_h, n_out, omega_h, omega_o)
    # The augmented network is mostly zero (a handful of tripartite blocks
    # inside a much larger ground+input+[target] padded K): the sparse-edge
    # path avoids paying for the dense (B, N, N) coupling tensor on every
    # one of the many RK4 substeps a relaxation runs -- see
    # get_rhs_numpy_batched_clamped_sparse's docstring and
    # tests/test_clamped_units.py for its equivalence to the dense path.
    f, _, _ = get_rhs_numpy_batched_clamped_sparse(model, N, K, omega, mask, x_clamped)
    if beta != 0.0 and cost != "cosine":
        f_cos = f

        def f(x):
            dx = np.array(f_cos(x), copy=True)
            d = x[:, n_h:] - y
            dx[:, n_h:] -= beta * (force_profile(d, cost, eps) - np.sin(d))
            return dx

    traj_h = [theta_h.copy()] if record else None
    traj_o = [theta_o.copy()] if record else None

    x_free = np.concatenate([theta_h, theta_o], axis=1)
    for _ in range(n_steps):
        x_free = rk4_step(f, x_free, h)
        if record:
            traj_h.append(x_free[:, :n_h].copy())
            traj_o.append(x_free[:, n_h:].copy())
    theta_h, theta_o = x_free[:, :n_h], x_free[:, n_h:]

    if record:
        return theta_h, theta_o, np.stack(traj_h), np.stack(traj_o)
    return theta_h, theta_o


def _rk4_step_nonautonomous(f, t: float, x: np.ndarray, h: float) -> np.ndarray:
    """Classic RK4 for a NON-autonomous ``dx/dt = f(t, x)``, local to
    ``relax_continuous``: ``core.integrators.rk4_step`` is the shared
    primitive everywhere else in the library, but it is intentionally
    autonomous-only (``f(x)``, no explicit ``t``), and threading a
    time-varying nudge through its 4 stages needs ``f`` evaluated at
    ``t``, ``t+h/2``, ``t+h/2``, ``t+h`` -- not the same ``t`` for all
    four (which would silently degrade to a piecewise-constant
    approximation of the schedule over each step). Not a duplicate
    integrator in the sense the rest of the library avoids: it is the same
    RK4 formula, generalized to the one place here that genuinely needs
    time-dependence.
    """
    k1 = f(t, x)
    k2 = f(t + h / 2, x + (h / 2) * k1)
    k3 = f(t + h / 2, x + (h / 2) * k2)
    k4 = f(t + h, x + h * k3)
    return x + (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4)


def relax_continuous(
    theta_in,
    P: dict,
    n_h: int,
    n_out: int,
    beta_fn,
    y=None,
    t_span: tuple[float, float] = (0.0, 12.0),
    n_steps: int = 90,
    theta_h0=None,
    theta_o0=None,
    record: bool = False,
    model: OscillatorModel = DEFAULT_MODEL,
):
    """Continuous-time Equilibrium Propagation: ONE relaxation with a
    time-varying nudge strength ``beta_fn(t) -> float`` on the virtual
    per-output target oscillators (clamped at ``y``), instead of two
    separate discrete-phase ``relax()`` calls with a hard restart between
    them (the sequential free-then-nudge protocol ``train_epoch`` uses).

    This matters physically, not just numerically: a real oscillator
    substrate cannot be instantaneously reset between a "free" and a
    "nudged" configuration the way a simulation restarting ``relax()`` can
    -- any physical realization of EP needs the nudge to turn on as a
    continuous function of time within one uninterrupted trajectory. This
    function is that continuous trajectory; it does not by itself define a
    new weight-update rule -- a caller samples the returned/recorded
    trajectory at the times it needs (e.g. a "before nudge" and "after
    nudge" pair) and applies whatever update rule it wants, exactly as
    ``train_epoch`` does today by calling ``relax`` twice.

    Backward-compatibility, made explicit by two exact equivalences (see
    ``tests/test_general_ep_continuous.py``):

    - ``beta_fn`` identically ``0`` over ``t_span`` reproduces
      ``relax(..., beta=0.0)`` exactly (no target coupling at all).
    - A *constant* ``beta_fn`` reproduces ``relax(..., beta=const,
      theta_h0=.., theta_o0=..)`` exactly: a constant nudge strength is
      precisely the discrete nudge phase's dynamics, just expressed through
      this more general time-varying mechanism instead of being hardcoded
      as a fixed parameter.

    A genuinely time-varying ``beta_fn`` (e.g. a ramp from 0 to a target
    strength) is the new capability this function adds -- it is not merely
    a pair of existing calls rewritten with different syntax.
    """
    B = theta_in.shape[0]
    n_in = theta_in.shape[1]
    t0, tf = t_span
    h = (tf - t0) / n_steps
    theta_h = np.full((B, n_h), 0.1) if theta_h0 is None else theta_h0.copy()
    theta_o = np.full((B, n_out), -0.1) if theta_o0 is None else theta_o0.copy()
    y_for_mask = y if y is not None else np.zeros((B, n_out))

    # Build the augmented network once, with a unit placeholder target-edge
    # weight to fix the sparsity pattern; beta_fn(t) then only overwrites
    # those specific edge weights at every substep, not the whole network.
    K, layout = build_augmented_K(P, n_in, n_h, n_out, beta=1.0)
    _, _, _, _, t0_node, N = layout
    mask, x_clamped = _clamped_mask_and_values(theta_in, y_for_mask, layout, beta=1.0)

    from oscnet.core.models import edge_scatter_matrix, edges_from_dense_K

    edge_i, edge_j, edge_w_base = edges_from_dense_K(K)
    scatter = edge_scatter_matrix(edge_i, N)
    target_edge_pos = np.flatnonzero((edge_i >= t0_node) | (edge_j >= t0_node))

    clamped_idx = model.clamped_state_indices(N, mask)
    free_idx = np.setdiff1d(np.arange(N), clamped_idx)
    omega = np.zeros(N)

    def f(t: float, x_free: np.ndarray) -> np.ndarray:
        edge_w = edge_w_base.copy()
        edge_w[target_edge_pos] = beta_fn(t)
        B_ = x_free.shape[0]
        x_full = np.empty((B_, N))
        x_full[:, free_idx] = x_free
        x_full[:, clamped_idx] = x_clamped
        f_full = model.rhs_numpy_batched_sparse(x_full, edge_i, edge_j, edge_w, omega, N, scatter=scatter)
        return f_full[:, free_idx]

    traj_h = [theta_h.copy()] if record else None
    traj_o = [theta_o.copy()] if record else None

    x_free = np.concatenate([theta_h, theta_o], axis=1)
    t = t0
    for _ in range(n_steps):
        x_free = _rk4_step_nonautonomous(f, t, x_free, h)
        t += h
        if record:
            traj_h.append(x_free[:, :n_h].copy())
            traj_o.append(x_free[:, n_h:].copy())
    theta_h, theta_o = x_free[:, :n_h], x_free[:, n_h:]

    if record:
        return theta_h, theta_o, np.stack(traj_h), np.stack(traj_o)
    return theta_h, theta_o


# ---------------------------------------------------------------------------
# Equilibrium Propagation update: symmetric two-sided estimator (cancels the
# O(beta) bias of the one-sided rule; Scellier & Bengio 2017)
# ---------------------------------------------------------------------------


def ep_update(
    theta_in, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P: dict, eta: float, beta: float,
    update_io: bool = True,
    update_hh: bool = False,
    update_oo: bool = False,
    mask_ih: np.ndarray | None = None,
    mask_io: np.ndarray | None = None,
    mask_ho: np.ndarray | None = None,
    mask_hh: np.ndarray | None = None,
    mask_oo: np.ndarray | None = None,
) -> None:
    """In-place symmetric EP update: Delta lambda = (eta/2beta)[cos(+) - cos(-)].

    ``update_io=False`` skips the ``W_io`` update, keeping it fixed at
    whatever ``init_params`` set it to (zero, for the no-direct-I-O ablation).

    ``update_hh``/``update_oo`` (default ``False``) apply the analogous
    symmetric two-sided update to ``W_hh``/``W_oo`` when present.
    ``mask_*`` (default ``None`` = no masking, unchanged behaviour) are
    reapplied to each block's update delta *before* adding it to P, so a
    masked-out (architecturally absent) entry can never drift away from
    zero regardless of how many update steps are taken."""
    denom = 2 * beta

    diff_ih_p = theta_in[:, :, None] - theta_h_p[:, None, :]
    diff_ih_m = theta_in[:, :, None] - theta_h_m[:, None, :]
    dW_ih = (np.cos(diff_ih_p) - np.cos(diff_ih_m)).mean(axis=0)

    diff_ho_p = theta_h_p[:, :, None] - theta_o_p[:, None, :]
    diff_ho_m = theta_h_m[:, :, None] - theta_o_m[:, None, :]
    dW_ho = (np.cos(diff_ho_p) - np.cos(diff_ho_m)).mean(axis=0)

    db_h = (np.cos(theta_h_p) - np.cos(theta_h_m)).mean(axis=0)
    db_o = (np.cos(theta_o_p) - np.cos(theta_o_m)).mean(axis=0)

    scale = eta / denom
    P["W_ih"] += _apply_mask(scale * dW_ih, mask_ih)
    P["W_ho"] += _apply_mask(scale * dW_ho, mask_ho)
    P["b_h"] += scale * db_h
    P["b_o"] += scale * db_o

    if update_io:
        diff_io_p = theta_in[:, :, None] - theta_o_p[:, None, :]
        diff_io_m = theta_in[:, :, None] - theta_o_m[:, None, :]
        dW_io = (np.cos(diff_io_p) - np.cos(diff_io_m)).mean(axis=0)
        P["W_io"] += _apply_mask(scale * dW_io, mask_io)

    if update_hh and "W_hh" in P:
        diff_hh_p = theta_h_p[:, :, None] - theta_h_p[:, None, :]
        diff_hh_m = theta_h_m[:, :, None] - theta_h_m[:, None, :]
        dW_hh = (np.cos(diff_hh_p) - np.cos(diff_hh_m)).mean(axis=0)
        np.fill_diagonal(dW_hh, 0.0)
        P["W_hh"] += _apply_mask(scale * dW_hh, mask_hh)

    if update_oo and "W_oo" in P:
        diff_oo_p = theta_o_p[:, :, None] - theta_o_p[:, None, :]
        diff_oo_m = theta_o_m[:, :, None] - theta_o_m[:, None, :]
        dW_oo = (np.cos(diff_oo_p) - np.cos(diff_oo_m)).mean(axis=0)
        np.fill_diagonal(dW_oo, 0.0)
        P["W_oo"] += _apply_mask(scale * dW_oo, mask_oo)


# ---------------------------------------------------------------------------
# Readout: binary absolute rule for N_out=1, M-rail one-hot rule for N_out>1
# ---------------------------------------------------------------------------


def target_phase(y, n_out: int) -> np.ndarray:
    y = np.asarray(y)
    B = len(y)
    if n_out == 1:
        return (np.pi * y).reshape(B, 1).astype(float)
    Y = np.full((B, n_out), np.pi)
    Y[np.arange(B), y] = 0.0
    return Y


def decode(theta_o: np.ndarray) -> np.ndarray:
    if theta_o.shape[1] == 1:
        return (np.cos(theta_o[:, 0]) < 0).astype(int)
    return np.argmax(np.cos(theta_o), axis=1)


# ---------------------------------------------------------------------------
# Training / evaluation loop
# ---------------------------------------------------------------------------


def train_epoch(
    theta_in,
    y,
    P: dict,
    n_h: int,
    n_out: int,
    eta: float = 0.5,
    beta: float = 0.2,
    t_free: tuple[float, float] = (0.0, 8.0),
    t_nudge: tuple[float, float] = (0.0, 4.0),
    steps_free: int = 60,
    steps_nudge: int = 30,
    use_io: bool = True,
    update_hh: bool = False,
    update_oo: bool = False,
    mask_ih: np.ndarray | None = None,
    mask_io: np.ndarray | None = None,
    mask_ho: np.ndarray | None = None,
    mask_hh: np.ndarray | None = None,
    mask_oo: np.ndarray | None = None,
    model: OscillatorModel = DEFAULT_MODEL,
    omega_h=None,
    omega_o=None,
    cost: str = DEFAULT_COST,
    eps: float = DEFAULT_EPS,
) -> tuple[float, float]:
    """One epoch of full-batch Equilibrium Propagation: free phase, two
    nudged phases (+-beta), EP update. Returns (train accuracy, mean cost)
    evaluated at the free equilibrium *before* the update. ``use_io=False``
    keeps the direct I-O block fixed at zero (see ``init_params``/``ep_update``).
    ``update_hh``/``update_oo``/``mask_*`` are the sparse-topology extension
    (see module docstring); all default to the dense all-to-all behaviour.
    ``model`` is forwarded to every ``relax`` call -- this is what lets
    training actually run against a different ``OscillatorModel`` (e.g.
    ``KuramotoModel(alpha!=0)``) end to end, not just the single-relaxation
    ``rhs``/``relax`` primitives. ``omega_h``/``omega_o`` -- see ``rhs``. ``cost``/``eps`` select the
    output cost of the nudged phases and of the returned mean cost (see ``relax``)."""
    Y = target_phase(y, n_out)
    theta_h0, theta_o0 = relax(theta_in, P, n_h, n_out, t_span=t_free, n_steps=steps_free, model=model,
                                omega_h=omega_h, omega_o=omega_o)
    theta_h_p, theta_o_p = relax(
        theta_in, P, n_h, n_out, t_span=t_nudge, n_steps=steps_nudge,
        beta=beta, y=Y, theta_h0=theta_h0, theta_o0=theta_o0, model=model,
        omega_h=omega_h, omega_o=omega_o, cost=cost, eps=eps,
    )
    theta_h_m, theta_o_m = relax(
        theta_in, P, n_h, n_out, t_span=t_nudge, n_steps=steps_nudge,
        beta=-beta, y=Y, theta_h0=theta_h0, theta_o0=theta_o0, model=model,
        omega_h=omega_h, omega_o=omega_o, cost=cost, eps=eps,
    )
    ep_update(
        theta_in, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P, eta, beta,
        update_io=use_io, update_hh=update_hh, update_oo=update_oo,
        mask_ih=mask_ih, mask_io=mask_io, mask_ho=mask_ho, mask_hh=mask_hh, mask_oo=mask_oo,
    )

    pred = decode(theta_o0)
    acc = float((pred == y).mean())
    return acc, cost_value(theta_o0, Y, cost=cost, eps=eps)


def evaluate(theta_in, y, P: dict, n_h: int, n_out: int, t_span=(0.0, 8.0), n_steps: int = 60,
             model: OscillatorModel = DEFAULT_MODEL, omega_h=None, omega_o=None):
    """Relax the free phase and report (accuracy, predictions, theta_h*, theta_o*)."""
    theta_h, theta_o = relax(theta_in, P, n_h, n_out, t_span=t_span, n_steps=n_steps, model=model,
                              omega_h=omega_h, omega_o=omega_o)
    pred = decode(theta_o)
    return float((pred == y).mean()), pred, theta_h, theta_o


def energy(theta_in, theta_h, theta_o, P: dict) -> np.ndarray:
    """Batched energy E per sample (gradient-flow potential whose negative
    gradient is the ``rhs`` vector field). H-H/O-O contributions use a 1/2
    factor to avoid double-counting each unordered
    pair in the symmetric full-matrix ``W_hh``/``W_oo`` representation,
    consistent with the un-halved gradient used in ``rhs``/``ep_update``."""
    diff_ih = theta_in[:, :, None] - theta_h[:, None, :]
    e_ih = -np.einsum("ih,bih->b", P["W_ih"], np.cos(diff_ih))
    diff_io = theta_in[:, :, None] - theta_o[:, None, :]
    e_io = -np.einsum("ik,bik->b", P["W_io"], np.cos(diff_io))
    diff_ho = theta_h[:, :, None] - theta_o[:, None, :]
    e_ho = -np.einsum("hk,bhk->b", P["W_ho"], np.cos(diff_ho))
    e_bias = -(P["b_h"][None, :] * np.cos(theta_h)).sum(axis=1) - (P["b_o"][None, :] * np.cos(theta_o)).sum(axis=1)
    e_hh = np.zeros_like(e_ih)
    W_hh = P.get("W_hh")
    if W_hh is not None and np.any(W_hh):
        diff_hh = theta_h[:, :, None] - theta_h[:, None, :]
        e_hh = -0.5 * np.einsum("hk,bhk->b", W_hh, np.cos(diff_hh))
    e_oo = np.zeros_like(e_io)
    W_oo = P.get("W_oo")
    if W_oo is not None and np.any(W_oo):
        diff_oo = theta_o[:, :, None] - theta_o[:, None, :]
        e_oo = -0.5 * np.einsum("ok,bok->b", W_oo, np.cos(diff_oo))
    return e_ih + e_io + e_ho + e_bias + e_hh + e_oo
