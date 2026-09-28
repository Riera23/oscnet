"""Generic tripartite oscillator network trained by Equilibrium Propagation.

Numerical counterpart of the architecture family used in A3.1 (XOR), A4.1
(Iris) and A4.2 (MNIST): ``N_in`` clamped input phases, ``N_h`` free hidden
oscillators, ``N_out`` free output oscillators, all-to-all I-H / I-O / H-O
coupling (symmetric weights, no I-I / H-H / O-O edges) plus a bias coupling
of every free oscillator to a fixed ground reference ``theta_0 = 0``
(Def. 2.1 of A3.2, beta=1). Setting ``N_h=1, N_out=1`` recovers exactly the
XOR network of A3.1; ``N_h=1, N_out=3`` the Iris network of A4.1;
``N_h=12, N_out in {5, 10}`` the MNIST-M network of A4.2.

Readout: the binary absolute rule of A3.1 when ``N_out == 1`` (class 1 iff
``cos(theta_o) < 0``), and the M-rail one-hot rule of A4.1/A4.2
(``argmax_k cos(theta_o_k)``, target phase 0 for the true class and pi for
every other) when ``N_out > 1``.

Everything is batched over samples and integrated with a fixed-step RK4 (the
shared ``core.integrators.rk4_step`` primitive, stepped in plain numpy), so a
full training epoch over an entire dataset is a handful of vectorized array
operations -- this is what makes running genuine Equilibrium Propagation (not
a hand-simulated proxy) tractable up to the ~1800-sample MNIST substitute
used in A4.2.

Relation to ``core.models.KuramotoModel`` (see ``tests/test_general_ep_core_equivalence.py``):
``rhs``/``energy`` below are *not* an independent rederivation of the
coupling law -- they are the exact same ``dtheta_i/dt = omega_i + sum_j
K_ij sin(theta_j - theta_i)`` / ``E = -sum_{i<j} K_ij cos(theta_i-theta_j)``
convention as ``KuramotoModel(alpha=0.0)``, specialized to a network with
some oscillators held fixed (clamped inputs, a ground reference at
theta=0 for the bias terms, and -- only during the nudge phase -- virtual
target oscillators at the label phase) rather than symbolically encoded as
zero-outgoing-row entries of one big dense ``K``. They are kept as a
separate hand-written batched implementation rather than going through
``OscillatorNetwork``/CasADi because that dense ``N x N`` symbolic
formalism has no notion of "clamped" oscillators and would force each
training sample to pay for the full ``O(N^2)`` symbolic graph on every one
of the thousands of relaxations a single architecture-search run performs
(see ``optimization/evaluation.py``); the equivalence test above is what
keeps this fast path honest against the validated core convention instead
of letting it silently drift, which is the actual risk a shared vector
field would protect against.

Corner degeneracy (relevant whenever some inputs are clamped exactly to
``{0, pi}``, e.g. XOR): ``theta = 0`` is an *exact* stationary point of the
free dynamics regardless of the weights, because every pairwise term is
``sin(k*pi) = 0``. Relaxation therefore starts from a small fixed offset
(``theta_h = 0.1``, ``theta_o = -0.1``) rather than exactly 0, breaking that
degeneracy without adding stochasticity.

Architecture-search extension (A5.2 Def. `arquitectura`, Eq.
`emax-tripartito`, Eq. `energia-general-52`)
-----------------------------------------------------------------------------
A5.1/A3.1-A4.2 fixed the topology E to all-to-all I-H / I-O / H-O blocks
(no H-H, no O-O). A5.2 treats E itself as a search variable over the
tripartite admissible superset E_max = C(V_H,2) u (V_I x V_H) u (V_H x V_O)
u C(V_O,2) u (V_I x V_O) of Eq. `emax-tripartito`. To let
``oscnet.optimization`` evaluate arbitrary sparse subgraphs of E_max without
changing this module's array shapes across candidates (which would break
the "one declarative shape reused for any topology of a given N_I,N_h,N_O"
design, and would prevent warm-starting/comparing across generations), two
backward-compatible extensions are added:

1. Optional symmetric ``W_hh``/``W_oo`` blocks (zero diagonal, no
   self-coupling), gated by ``use_hh``/``use_oo`` (default ``False``,
   mirroring the existing ``use_io`` flag), contributing the extra terms of
   Eq. `energia-general-52` to ``rhs``/``energy`` only when enabled, and
   updated analogously to ``W_ih``/``W_ho`` by ``ep_update`` when
   ``update_hh``/``update_oo`` is set.
2. An optional boolean edge mask per block (``mask_ih``, ``mask_io``,
   ``mask_ho``, ``mask_hh``, ``mask_oo``; ``None`` means "dense/all-to-all",
   i.e. exactly the previous behaviour). A masked-out entry is forced to
   stay exactly zero through both ``rhs`` (the corresponding W is multiplied
   by its mask before use) and ``ep_update`` (the update delta itself is
   masked before being added, so a zeroed entry can never drift away from
   zero). This is what lets ``oscnet.optimization.topology.z_to_masks`` turn
   a binary architecture vector ``z`` into an evaluable network: dense W
   arrays of fixed shape (N_h, N_out fixed per search) plus a sparsity mask,
   rather than ragged per-architecture arrays.

Every new parameter defaults to the prior behaviour (``use_hh=False``,
``use_oo=False``, all masks ``None``), so existing call sites (the XOR/Iris/
MNIST notebook, in particular) keep working unmodified and numerically
identical -- verified by ``tests/test_general_ep_extension.py``.
"""

from __future__ import annotations

import numpy as np

from oscnet.core.integrators import rk4_step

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
    (dense/all-to-all, the pre-A5.2 default)."""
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
    optional (W_hh, W_oo) (A5.2 architecture-search extension, see module
    docstring).

    ``use_io=False`` removes the direct I-O edges of Def. `arq-iris`/Eq.
    `C-mnist` (the "vía directa" of A4.1 Sec. `oculta`/A4.2 Prop.
    `no-separable-cita`): ``W_io`` is fixed at zero and excluded from
    training (see ``ep_update``), so every input-to-output influence is
    forced through the hidden layer (I-H-O only).

    ``use_hh``/``use_oo`` (default ``False``, matching pre-A5.2 behaviour)
    add symmetric zero-diagonal ``W_hh``/``W_oo`` blocks (Eq.
    `emax-tripartito` H-H / O-O edges). ``mask_*`` (default ``None`` =
    dense/all-to-all, i.e. unchanged behaviour) are boolean arrays of the
    same shape as the corresponding W block; masked-out entries are zeroed
    here and kept at zero by ``rhs``/``ep_update``.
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
    """dim(theta_param) = |C| + beta|B| (A3.2 Def. 2.1; A4.2 Eq. P-general).
    With ``use_io=False`` the (fixed-zero, untrained) I-O block is excluded.
    ``use_hh``/``use_oo`` add the (n_h choose 2)/(n_out choose 2) H-H/O-O
    degrees of freedom of Eq. `emax-tripartito` (A5.2 extension)."""
    from math import comb

    io = n_in * n_out if use_io else 0
    hh = comb(n_h, 2) if use_hh else 0
    oo = comb(n_out, 2) if use_oo else 0
    return n_in * n_h + io + n_h * n_out + n_h + n_out + hh + oo


def weight_norms(P: dict) -> dict:
    """Frobenius/L2 norm of each parameter block, for tracking training."""
    return {k: float(np.linalg.norm(v)) for k, v in P.items()}


# ---------------------------------------------------------------------------
# Dynamics: dtheta/dt = -dE/dtheta (Eq. dtheta-h / dtheta-ok of A4.1, A4.2)
# ---------------------------------------------------------------------------


def rhs(theta_in, theta_h, theta_o, P, beta: float = 0.0, y=None):
    """Batched vector field. Shapes: theta_in (B,N_in), theta_h (B,N_h),
    theta_o (B,N_out). Returns (dtheta_h, dtheta_o), same shapes as
    (theta_h, theta_o).

    Includes the optional H-H/O-O terms of Eq. `energia-general-52` (A5.2
    extension) whenever ``P`` carries non-trivial ``W_hh``/``W_oo`` blocks
    (absent or all-zero is exactly the pre-A5.2 behaviour)."""
    W_ih, W_io, W_ho = P["W_ih"], P["W_io"], P["W_ho"]
    b_h, b_o = P["b_h"], P["b_o"]
    W_hh = P.get("W_hh")
    W_oo = P.get("W_oo")

    diff_ih = theta_in[:, :, None] - theta_h[:, None, :]
    term1_h = np.einsum("ih,bih->bh", W_ih, np.sin(diff_ih))
    diff_ho_h = theta_o[:, None, :] - theta_h[:, :, None]
    term2_h = np.einsum("hk,bhk->bh", W_ho, np.sin(diff_ho_h))
    dtheta_h = term1_h + term2_h - b_h[None, :] * np.sin(theta_h)
    if W_hh is not None and np.any(W_hh):
        diff_hh = theta_h[:, :, None] - theta_h[:, None, :]
        dtheta_h = dtheta_h - np.einsum("hk,bhk->bh", W_hh, np.sin(diff_hh))

    diff_io = theta_in[:, :, None] - theta_o[:, None, :]
    term1_o = np.einsum("ik,bik->bk", W_io, np.sin(diff_io))
    diff_ho_o = theta_h[:, :, None] - theta_o[:, None, :]
    term2_o = np.einsum("hk,bhk->bk", W_ho, np.sin(diff_ho_o))
    dtheta_o = term1_o + term2_o - b_o[None, :] * np.sin(theta_o)
    if W_oo is not None and np.any(W_oo):
        diff_oo = theta_o[:, :, None] - theta_o[:, None, :]
        dtheta_o = dtheta_o - np.einsum("ok,bok->bo", W_oo, np.sin(diff_oo))

    if beta != 0.0:
        dtheta_o = dtheta_o - beta * np.sin(theta_o - y)

    return dtheta_h, dtheta_o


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
):
    """Fixed-step RK4 relaxation of the free (``beta=0``) or nudged
    (``beta!=0``) dynamics, batched over samples. With ``record=True`` also
    returns the full (n_steps+1, B, n_h/n_out) phase trajectories."""
    B = theta_in.shape[0]
    t0, tf = t_span
    h = (tf - t0) / n_steps
    theta_h = np.full((B, n_h), 0.1) if theta_h0 is None else theta_h0.copy()
    theta_o = np.full((B, n_out), -0.1) if theta_o0 is None else theta_o0.copy()

    traj_h = [theta_h.copy()] if record else None
    traj_o = [theta_o.copy()] if record else None

    def f(state):
        return rhs(theta_in, state[0], state[1], P, beta=beta, y=y)

    state = (theta_h, theta_o)
    for _ in range(n_steps):
        state = rk4_step(f, state, h)
        if record:
            traj_h.append(state[0].copy())
            traj_o.append(state[1].copy())
    theta_h, theta_o = state

    if record:
        return theta_h, theta_o, np.stack(traj_h), np.stack(traj_o)
    return theta_h, theta_o


# ---------------------------------------------------------------------------
# Equilibrium Propagation update (Eq. regla_hebbiana of A3.1, regla-ep-mnist
# of A4.2), symmetric two-sided estimator (cancels the O(beta) bias of the
# one-sided rule; Scellier & Bengio 2017)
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

    ``update_hh``/``update_oo`` (A5.2 extension, default ``False``) apply the
    analogous symmetric two-sided update to ``W_hh``/``W_oo`` when present.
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
# Readout (A3.1 Def. codificacion for N_out=1; A4.1 Eq. score-def / A4.2 Eq.
# Nout-decision for N_out>1)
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
) -> tuple[float, float]:
    """One epoch of full-batch Equilibrium Propagation: free phase, two
    nudged phases (+-beta), EP update. Returns (train accuracy, mean cost)
    evaluated at the free equilibrium *before* the update. ``use_io=False``
    keeps the direct I-O block fixed at zero (see ``init_params``/``ep_update``).
    ``update_hh``/``update_oo``/``mask_*`` are the A5.2 sparse-topology
    extension (see module docstring); all default to the pre-A5.2 behaviour."""
    Y = target_phase(y, n_out)
    theta_h0, theta_o0 = relax(theta_in, P, n_h, n_out, t_span=t_free, n_steps=steps_free)
    theta_h_p, theta_o_p = relax(
        theta_in, P, n_h, n_out, t_span=t_nudge, n_steps=steps_nudge,
        beta=beta, y=Y, theta_h0=theta_h0, theta_o0=theta_o0,
    )
    theta_h_m, theta_o_m = relax(
        theta_in, P, n_h, n_out, t_span=t_nudge, n_steps=steps_nudge,
        beta=-beta, y=Y, theta_h0=theta_h0, theta_o0=theta_o0,
    )
    ep_update(
        theta_in, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P, eta, beta,
        update_io=use_io, update_hh=update_hh, update_oo=update_oo,
        mask_ih=mask_ih, mask_io=mask_io, mask_ho=mask_ho, mask_hh=mask_hh, mask_oo=mask_oo,
    )

    pred = decode(theta_o0)
    acc = float((pred == y).mean())
    cost = float(np.mean(np.sum(1 - np.cos(theta_o0 - Y), axis=1)))
    return acc, cost


def evaluate(theta_in, y, P: dict, n_h: int, n_out: int, t_span=(0.0, 8.0), n_steps: int = 60):
    """Relax the free phase and report (accuracy, predictions, theta_h*, theta_o*)."""
    theta_h, theta_o = relax(theta_in, P, n_h, n_out, t_span=t_span, n_steps=n_steps)
    pred = decode(theta_o)
    return float((pred == y).mean()), pred, theta_h, theta_o


def energy(theta_in, theta_h, theta_o, P: dict) -> np.ndarray:
    """Batched energy E (Eq. energia-iris of A4.1; Eq. `energia-general-52`
    of A5.2 once H-H/O-O terms are present), per sample. H-H/O-O
    contributions use a 1/2 factor to avoid double-counting each unordered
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
