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

Everything is batched over samples and integrated with a fixed-step RK4 in
plain numpy, so a full training epoch over an entire dataset is a handful of
vectorized array operations -- this is what makes running genuine
Equilibrium Propagation (not a hand-simulated proxy) tractable up to the
~1800-sample MNIST substitute used in A4.2.

Corner degeneracy (relevant whenever some inputs are clamped exactly to
``{0, pi}``, e.g. XOR): ``theta = 0`` is an *exact* stationary point of the
free dynamics regardless of the weights, because every pairwise term is
``sin(k*pi) = 0``. Relaxation therefore starts from a small fixed offset
(``theta_h = 0.1``, ``theta_o = -0.1``) rather than exactly 0, breaking that
degeneracy without adding stochasticity.
"""

from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------------------
# Parameters
# ---------------------------------------------------------------------------


def init_params(n_in: int, n_h: int, n_out: int, scale: float = 0.5, seed: int = 0, use_io: bool = True) -> dict:
    """Small random initialization for (W_ih, W_io, W_ho, b_h, b_o).

    ``use_io=False`` removes the direct I-O edges of Def. `arq-iris`/Eq.
    `C-mnist` (the "vía directa" of A4.1 Sec. `oculta`/A4.2 Prop.
    `no-separable-cita`): ``W_io`` is fixed at zero and excluded from
    training (see ``ep_update``), so every input-to-output influence is
    forced through the hidden layer (I-H-O only).
    """
    rng = np.random.default_rng(seed)
    return {
        "W_ih": rng.normal(scale=scale, size=(n_in, n_h)),
        "W_io": rng.normal(scale=scale, size=(n_in, n_out)) if use_io else np.zeros((n_in, n_out)),
        "W_ho": rng.normal(scale=scale, size=(n_h, n_out)),
        "b_h": rng.normal(scale=scale, size=(n_h,)),
        "b_o": rng.normal(scale=scale, size=(n_out,)),
    }


def count_params(n_in: int, n_h: int, n_out: int, use_io: bool = True) -> int:
    """dim(theta_param) = |C| + beta|B| (A3.2 Def. 2.1; A4.2 Eq. P-general).
    With ``use_io=False`` the (fixed-zero, untrained) I-O block is excluded."""
    io = n_in * n_out if use_io else 0
    return n_in * n_h + io + n_h * n_out + n_h + n_out


def weight_norms(P: dict) -> dict:
    """Frobenius/L2 norm of each parameter block, for tracking training."""
    return {k: float(np.linalg.norm(v)) for k, v in P.items()}


# ---------------------------------------------------------------------------
# Dynamics: dtheta/dt = -dE/dtheta (Eq. dtheta-h / dtheta-ok of A4.1, A4.2)
# ---------------------------------------------------------------------------


def rhs(theta_in, theta_h, theta_o, P, beta: float = 0.0, y=None):
    """Batched vector field. Shapes: theta_in (B,N_in), theta_h (B,N_h),
    theta_o (B,N_out). Returns (dtheta_h, dtheta_o), same shapes as
    (theta_h, theta_o)."""
    W_ih, W_io, W_ho = P["W_ih"], P["W_io"], P["W_ho"]
    b_h, b_o = P["b_h"], P["b_o"]

    diff_ih = theta_in[:, :, None] - theta_h[:, None, :]
    term1_h = np.einsum("ih,bih->bh", W_ih, np.sin(diff_ih))
    diff_ho_h = theta_o[:, None, :] - theta_h[:, :, None]
    term2_h = np.einsum("hk,bhk->bh", W_ho, np.sin(diff_ho_h))
    dtheta_h = term1_h + term2_h - b_h[None, :] * np.sin(theta_h)

    diff_io = theta_in[:, :, None] - theta_o[:, None, :]
    term1_o = np.einsum("ik,bik->bk", W_io, np.sin(diff_io))
    diff_ho_o = theta_h[:, :, None] - theta_o[:, None, :]
    term2_o = np.einsum("hk,bhk->bk", W_ho, np.sin(diff_ho_o))
    dtheta_o = term1_o + term2_o - b_o[None, :] * np.sin(theta_o)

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

    def f(th, to):
        return rhs(theta_in, th, to, P, beta=beta, y=y)

    for _ in range(n_steps):
        k1h, k1o = f(theta_h, theta_o)
        k2h, k2o = f(theta_h + h / 2 * k1h, theta_o + h / 2 * k1o)
        k3h, k3o = f(theta_h + h / 2 * k2h, theta_o + h / 2 * k2o)
        k4h, k4o = f(theta_h + h * k3h, theta_o + h * k3o)
        theta_h = theta_h + (h / 6) * (k1h + 2 * k2h + 2 * k3h + k4h)
        theta_o = theta_o + (h / 6) * (k1o + 2 * k2o + 2 * k3o + k4o)
        if record:
            traj_h.append(theta_h.copy())
            traj_o.append(theta_o.copy())

    if record:
        return theta_h, theta_o, np.stack(traj_h), np.stack(traj_o)
    return theta_h, theta_o


# ---------------------------------------------------------------------------
# Equilibrium Propagation update (Eq. regla_hebbiana of A3.1, regla-ep-mnist
# of A4.2), symmetric two-sided estimator (cancels the O(beta) bias of the
# one-sided rule; Scellier & Bengio 2017)
# ---------------------------------------------------------------------------


def ep_update(theta_in, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P: dict, eta: float, beta: float,
              update_io: bool = True) -> None:
    """In-place symmetric EP update: Delta lambda = (eta/2beta)[cos(+) - cos(-)].

    ``update_io=False`` skips the ``W_io`` update, keeping it fixed at
    whatever ``init_params`` set it to (zero, for the no-direct-I-O ablation)."""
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
    P["W_ih"] += scale * dW_ih
    P["W_ho"] += scale * dW_ho
    P["b_h"] += scale * db_h
    P["b_o"] += scale * db_o

    if update_io:
        diff_io_p = theta_in[:, :, None] - theta_o_p[:, None, :]
        diff_io_m = theta_in[:, :, None] - theta_o_m[:, None, :]
        dW_io = (np.cos(diff_io_p) - np.cos(diff_io_m)).mean(axis=0)
        P["W_io"] += scale * dW_io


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
) -> tuple[float, float]:
    """One epoch of full-batch Equilibrium Propagation: free phase, two
    nudged phases (+-beta), EP update. Returns (train accuracy, mean cost)
    evaluated at the free equilibrium *before* the update. ``use_io=False``
    keeps the direct I-O block fixed at zero (see ``init_params``/``ep_update``)."""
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
    ep_update(theta_in, theta_h_p, theta_o_p, theta_h_m, theta_o_m, P, eta, beta, update_io=use_io)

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
    """Batched energy E (Eq. energia-iris of A4.1), per sample."""
    diff_ih = theta_in[:, :, None] - theta_h[:, None, :]
    e_ih = -np.einsum("ih,bih->b", P["W_ih"], np.cos(diff_ih))
    diff_io = theta_in[:, :, None] - theta_o[:, None, :]
    e_io = -np.einsum("ik,bik->b", P["W_io"], np.cos(diff_io))
    diff_ho = theta_h[:, :, None] - theta_o[:, None, :]
    e_ho = -np.einsum("hk,bhk->b", P["W_ho"], np.cos(diff_ho))
    e_bias = -(P["b_h"][None, :] * np.cos(theta_h)).sum(axis=1) - (P["b_o"][None, :] * np.cos(theta_o)).sum(axis=1)
    return e_ih + e_io + e_ho + e_bias
