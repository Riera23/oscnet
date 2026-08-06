"""XOR-as-phase-synchronization, trained by Equilibrium Propagation.

Direct numerical instantiation of the analytical development in
``docs/actividad_3_1.tex`` (A3.1): a 4-oscillator Kuramoto-type network with
two clamped input phases (theta1, theta2), one free hidden oscillator
(theta3) and one free output oscillator (theta4), trained with the
contrastive Hebbian rule derived there as the beta -> 0 limit of Equilibrium
Propagation (Eq. "regla_hebbiana").

Bias / ground oscillator (post-hoc correction, see the notebook's Section 7
diagnosis and A3.1's amended Proposicion "existencia_solucion_con_sesgo"):
the original energy (Eq. energia_xor) is a *pure pairwise coupling* energy
``-sum_{i<j} K_ij cos(theta_i - theta_j)`` among oscillators that are all
either clamped-per-pattern or free. Such an energy is exactly invariant
under the global shift ``theta -> theta + pi`` (since cos is pi-periodic in
that shift), which forces the free-phase equilibrium's decoded output to
flip between patterns related by that shift -- in particular between
(x1,x2)=(0,0) and (1,1), which XOR requires to have the *same* output. No
choice of K_ij (with any number of purely-relative hidden couplings) can
evade this. The fix is a bias term ``-b_i cos(theta_i - theta_0)`` for the
hidden/output units, with theta_0 = 0 a *fixed* ground reference that does
NOT participate in the per-pattern clamping -- exactly the local-field term
``b_i`` present in the general Hopfield-type energy of A1.2 (Eq. 11) that
A3.1 had silently dropped when specializing to phase variables. This module
represents bias as two extra dict keys ``"b3"``, ``"b4"`` (coupling of
theta3, theta4 to the fixed ground phase 0); every function below defaults
them to 0.0 when absent, so old (bias-free, structurally-incomplete) calls
still run -- which is exactly what the notebook's diagnostic section uses
to reproduce the flawed construction before applying the fix.

This module intentionally does NOT go through ``oscnet.core.OscillatorNetwork``:
that abstraction has no notion of clamped units yet (see its module
docstrings), and the reduced 2-state free-variable system (theta3, theta4)
with theta1, theta2 as fixed parameters -- exactly Eqs. (dtheta3)-(dtheta4)
of A3.1 -- is simple enough to integrate directly with scipy/CasADi without
paying for the general N-oscillator symbolic machinery.
"""

from __future__ import annotations

from dataclasses import dataclass
import time

import numpy as np
from scipy.integrate import solve_ivp

try:
    import casadi as ca
except ImportError:  # pragma: no cover - casadi is a core dependency
    ca = None

# ---------------------------------------------------------------------------
# Phase encoding (Definicion 1 / Eq. codificacion_fase of A3.1)
# ---------------------------------------------------------------------------

MU = {0: 0.0, 1: np.pi}
PAIR_KEYS = ("K13", "K14", "K23", "K24", "K34")
BIAS_KEYS = ("b3", "b4")
ALL_PARAM_KEYS = PAIR_KEYS + BIAS_KEYS
PATTERNS = ((0, 0), (0, 1), (1, 0), (1, 1))


def encode(bit: int) -> float:
    """Antipodal phase encoding mu(0)=0, mu(1)=pi."""
    return MU[int(bit)]


def xor(x1: int, x2: int) -> int:
    return int(x1) ^ int(x2)


def wrap(theta: np.ndarray) -> np.ndarray:
    """Wrap to (-pi, pi]."""
    return (theta + np.pi) % (2 * np.pi) - np.pi


def decode(theta: float) -> int:
    """Inverse of ``encode`` under the nearest-antipodal-point rule."""
    return int(np.abs(wrap(np.asarray(theta))) > np.pi / 2)


def decode_grid(theta4_grid: np.ndarray) -> np.ndarray:
    """Vectorized ``decode`` for an array of theta4 values (0/1 int array)."""
    w = (theta4_grid + np.pi) % (2 * np.pi) - np.pi
    return (np.abs(w) > np.pi / 2).astype(int)


def _parse_key(key: str) -> tuple[int, int]:
    """"K13" -> (1,3); "b3" -> (3,0), the bias/ground-oscillator convention
    (theta_0 == 0 fixed, not clamped per-pattern) used throughout training
    and margin analysis."""
    if key.startswith("b"):
        return int(key[1]), 0
    return int(key[1]), int(key[2])


# ---------------------------------------------------------------------------
# Energy (Eq. energia_xor, amended with bias) and vector field
# ---------------------------------------------------------------------------

def energy(theta3: float, theta4: float, theta1: float, theta2: float, K: dict) -> float:
    th = {1: theta1, 2: theta2, 3: theta3, 4: theta4}
    pairs = ((1, 3), (1, 4), (2, 3), (2, 4), (3, 4))
    e = -sum(K[f"K{i}{j}"] * np.cos(th[i] - th[j]) for i, j in pairs)
    e -= K.get("b3", 0.0) * np.cos(theta3) + K.get("b4", 0.0) * np.cos(theta4)
    return e


def free_rhs(theta1: float, theta2: float, K: dict, state) -> list[float]:
    theta3, theta4 = state
    dtheta3 = (
        K["K13"] * np.sin(theta1 - theta3)
        + K["K23"] * np.sin(theta2 - theta3)
        + K["K34"] * np.sin(theta4 - theta3)
        - K.get("b3", 0.0) * np.sin(theta3)
    )
    dtheta4 = (
        K["K14"] * np.sin(theta1 - theta4)
        + K["K24"] * np.sin(theta2 - theta4)
        + K["K34"] * np.sin(theta3 - theta4)
        - K.get("b4", 0.0) * np.sin(theta4)
    )
    return [dtheta3, dtheta4]


def nudged_rhs(theta1: float, theta2: float, K: dict, beta: float, y: float, state) -> list[float]:
    dtheta3, dtheta4 = free_rhs(theta1, theta2, K, state)
    dtheta4 = dtheta4 - beta * np.sin(state[1] - y)
    return [dtheta3, dtheta4]


def free_rhs_reduced(theta1: float, theta2: float, K14: float, K24: float, theta4: float) -> float:
    """Vector field of the *reduced* (no hidden unit) architecture, Eq. dtheta4_reducida.

    NOTE: adding a bias term here does not help (see A3.1's Proposicion
    `no_separable`, whose closed-form argument only relies on the free
    equilibrium being a *linear* threshold sign(K14 s1 + K24 s2 [+ b4]) of
    (s1, s2) -- a bias term is just one more constant added to that linear
    combination, and XOR is still not linearly separable in (s1, s2).
    A hidden unit is genuinely required; a ground/bias oscillator alone is
    not a substitute for it.
    """
    return K14 * np.sin(theta1 - theta4) + K24 * np.sin(theta2 - theta4)


def energy_landscape(theta1: float, theta2: float, K: dict, n: int = 200):
    """Dense (theta3, theta4) energy grid for a fixed pattern, for
    visualization and for the corner/margin diagnostics below."""
    grid = np.linspace(-np.pi, np.pi, n, endpoint=False)
    T3, T4 = np.meshgrid(grid, grid, indexing="ij")
    E = -(
        K["K13"] * np.cos(theta1 - T3) + K["K23"] * np.cos(theta2 - T3)
        + K["K14"] * np.cos(theta1 - T4) + K["K24"] * np.cos(theta2 - T4)
        + K["K34"] * np.cos(T3 - T4)
        + K.get("b3", 0.0) * np.cos(T3) + K.get("b4", 0.0) * np.cos(T4)
    )
    return grid, T3, T4, E


def margin_report(K: dict, n: int = 200) -> list[dict]:
    """For each XOR pattern, the energy gap between the best
    correctly-decoded (theta3, theta4) grid point and the best
    incorrectly-decoded one, evaluated on the true continuous energy
    landscape -- NOT the 4-corner-only proxy used in the tex's original
    (flawed) proof of Proposicion "existencia_solucion" (see the notebook's
    diagnosis: the corner-only proxy cannot certify a strict-margin
    solution even in principle, by an exact closed-form argument, so this
    continuous version is the one that actually matters).

    A pattern with ``margin <= 0`` means the *global* energy minimum for
    that pattern does not decode to the correct XOR bit (or is exactly tied
    with a wrong-decoding point) -- i.e. K (and bias) does not solve XOR at
    that pattern, even before any relaxation-dynamics/reachability question
    is asked.
    """
    rows = []
    for x1, x2 in PATTERNS:
        theta1, theta2 = encode(x1), encode(x2)
        target = xor(x1, x2)
        _, _, T4, E = energy_landscape(theta1, theta2, K, n=n)
        dec = decode_grid(T4)
        e_correct = E[dec == target].min()
        e_wrong = E[dec != target].min()
        rows.append(
            {
                "x1": x1, "x2": x2, "target": target,
                "e_correct": float(e_correct), "e_wrong": float(e_wrong),
                "margin": float(e_wrong - e_correct),
                "global_min_correct": bool(e_correct == E.min()),
            }
        )
    return rows


# ---------------------------------------------------------------------------
# Relaxation (free and nudged phases)
# ---------------------------------------------------------------------------

@dataclass
class RelaxResult:
    t: np.ndarray
    theta3: np.ndarray
    theta4: np.ndarray
    method: str
    wall_time: float
    info: dict


def relax(
    theta1: float,
    theta2: float,
    K: dict,
    x0=(0.05, -0.05),
    t_span=(0.0, 60.0),
    method: str = "RK45",
    beta: float = 0.0,
    y: float | None = None,
    rtol: float = 1e-9,
    atol: float = 1e-11,
    t_eval: np.ndarray | None = None,
    max_step: float = np.inf,
) -> RelaxResult:
    """Integrate the relaxation dynamics with a scipy ``solve_ivp`` backend.

    ``method`` is any ``scipy.integrate.solve_ivp`` method name
    ("RK45", "RK23", "DOP853", "Radau", "BDF", "LSODA"), or the special
    value ``"RK4-fixed"`` for the manual fixed-step integrator below, used
    for the step-size sensitivity study (Section 4 of the notebook).
    """
    if beta != 0.0:
        f = lambda t, s: nudged_rhs(theta1, theta2, K, beta, y, s)
    else:
        f = lambda t, s: free_rhs(theta1, theta2, K, s)

    t_start = time.perf_counter()
    if method == "RK4-fixed":
        h = max_step if np.isfinite(max_step) else (t_span[1] - t_span[0]) / 2000
        ts, xs = rk4_fixed(f, x0, t_span, h)
        wall = time.perf_counter() - t_start
        return RelaxResult(ts, xs[:, 0], xs[:, 1], method, wall, {"h": h, "nsteps": len(ts) - 1})

    sol = solve_ivp(
        f,
        t_span,
        list(x0),
        method=method,
        rtol=rtol,
        atol=atol,
        t_eval=t_eval,
        max_step=max_step,
        dense_output=False,
    )
    wall = time.perf_counter() - t_start
    if not sol.success:
        raise RuntimeError(f"solve_ivp failed ({method}): {sol.message}")
    return RelaxResult(
        sol.t, sol.y[0], sol.y[1], method, wall, {"nfev": sol.nfev, "njev": getattr(sol, "njev", None)}
    )


def rk4_fixed(f, x0, t_span, h: float):
    """Explicit fixed-step RK4, used for the step-size (h) sensitivity study."""
    t0, tf = t_span
    n = max(1, int(np.ceil((tf - t0) / h)))
    ts = t0 + h * np.arange(n + 1)
    xs = np.zeros((n + 1, 2))
    xs[0] = x0
    x = np.array(x0, dtype=float)
    for k in range(n):
        t = ts[k]
        k1 = np.array(f(t, x))
        k2 = np.array(f(t + h / 2, x + h / 2 * k1))
        k3 = np.array(f(t + h / 2, x + h / 2 * k2))
        k4 = np.array(f(t + h, x + h * k3))
        x = x + (h / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)
        xs[k + 1] = x
    return ts, xs


def relax_casadi(
    theta1: float,
    theta2: float,
    K: dict,
    x0=(0.05, -0.05),
    t_span=(0.0, 60.0),
    t_eval: np.ndarray | None = None,
    rtol: float = 1e-10,
    atol: float = 1e-12,
) -> RelaxResult:
    """Same free-phase relaxation, integrated with CasADi's CVODES backend
    (independent implementation, used as a cross-check against scipy)."""
    if ca is None:  # pragma: no cover
        raise ImportError("casadi is required for relax_casadi")
    if t_eval is None:
        t_eval = np.linspace(t_span[0], t_span[1], 400)
    x = ca.SX.sym("x", 2)
    theta3, theta4 = x[0], x[1]
    b3, b4 = K.get("b3", 0.0), K.get("b4", 0.0)
    dtheta3 = (K["K13"] * ca.sin(theta1 - theta3) + K["K23"] * ca.sin(theta2 - theta3)
               + K["K34"] * ca.sin(theta4 - theta3) - b3 * ca.sin(theta3))
    dtheta4 = (K["K14"] * ca.sin(theta1 - theta4) + K["K24"] * ca.sin(theta2 - theta4)
               + K["K34"] * ca.sin(theta3 - theta4) - b4 * ca.sin(theta4))
    ode = ca.vertcat(dtheta3, dtheta4)
    dae = {"x": x, "ode": ode}
    opts = {"abstol": atol, "reltol": rtol}
    t_start = time.perf_counter()
    F = ca.integrator("F", "cvodes", dae, float(t_eval[0]), list(t_eval), opts)
    res = F(x0=list(x0))
    xf = np.array(res["xf"])
    if xf.shape[1] == len(t_eval) - 1:
        xf = np.concatenate([np.asarray(x0, dtype=float).reshape(-1, 1), xf], axis=1)
    wall = time.perf_counter() - t_start
    stats = F.stats()
    return RelaxResult(t_eval, xf[0], xf[1], "casadi:cvodes", wall, {"nsteps": stats.get("nsteps")})


# ---------------------------------------------------------------------------
# Equilibrium Propagation training (Eq. regla_hebbiana, extended to bias)
# ---------------------------------------------------------------------------

def init_K(kappa: float = 1.0, rng: np.random.Generator | None = None, with_bias: bool = True) -> dict:
    """Small random initialization around 0 (NOT the constructive solution
    K* -- training must find it, or an equivalent solution, from scratch).
    Includes the bias keys ``b3``, ``b4`` by default; pass
    ``with_bias=False`` to reproduce the original (structurally incomplete,
    bias-free) parameterization used in the notebook's diagnostic section.
    """
    if rng is None:
        rng = np.random.default_rng(0)
    keys = ALL_PARAM_KEYS if with_bias else PAIR_KEYS
    return {k: kappa * rng.normal(scale=0.5) for k in keys}


def constructive_K_naive(kappa: float = 1.5) -> dict:
    """The ORIGINAL (flawed) constructive solution from A3.1's first version
    of Proposicion "existencia_solucion" (AND-then-XOR-via-de-Morgan wiring,
    no bias). Kept only for the notebook's diagnostic section: it gives an
    exact energy tie (margin = 0) on the mixed patterns (0,1)/(1,0) for
    every kappa -- see ``margin_report`` -- because with K13=K23 and
    K14=K24, the mixed-pattern energy does not depend on theta1, theta2 at
    all, and separately, the whole family (any hidden units, no bias) is
    provably unable to give (0,0) and (1,1) the same decoded output
    simultaneously (global theta -> theta+pi invariance of a pure pairwise
    cosine energy). Use ``constructive_K`` for a solution that actually
    works.
    """
    return {"K13": kappa, "K23": kappa, "K34": -kappa, "K14": kappa, "K24": kappa}


def constructive_K(kappa: float = 1.0) -> dict:
    """A verified constructive solution INCLUDING the bias/ground-oscillator
    correction (Proposicion "existencia_solucion_con_sesgo"): the ground
    reference theta_0=0 breaks the theta -> theta+pi invariance that made
    ``constructive_K_naive`` structurally unable to solve XOR regardless of
    kappa. Confirmed (``margin_report``) to give a strictly positive energy
    margin on all 4 patterns for every kappa > 0, and confirmed dynamically
    reachable by ``relax`` from a fixed generic initial condition.
    """
    return {
        "K13": 3.0 * kappa, "K23": 3.0 * kappa,
        "K14": 1.0 * kappa, "K24": 1.0 * kappa,
        "K34": -2.0 * kappa,
        "b3": 2.0 * kappa, "b4": 1.0 * kappa,
    }


def free_equilibrium(theta1, theta2, K, x0=(0.05, -0.05), t_span=(0.0, 60.0), method="RK45", **kw):
    r = relax(theta1, theta2, K, x0=x0, t_span=t_span, method=method, **kw)
    return r.theta3[-1], r.theta4[-1]


def train_ep(
    K0: dict,
    eta: float = 0.2,
    beta: float = 0.1,
    epochs: int = 150,
    t_span_free=(0.0, 60.0),
    t_span_nudged=(0.0, 20.0),
    x0=(0.05, -0.05),
    method: str = "RK45",
    rtol: float = 1e-9,
    atol: float = 1e-11,
    patterns=PATTERNS,
    symmetric: bool = True,
) -> tuple[dict, dict]:
    """Two-phase (free / nudged) contrastive Hebbian training loop,
    implementing Eq. "regla_hebbiana" of A3.1 (extended to the bias/ground
    keys, whenever ``K0`` contains them), averaged over the four XOR
    patterns each epoch.

    ``symmetric=True`` uses the two-sided (``+beta``/``-beta``) variant of
    the nudged phase, ``Delta K_ij = (eta/2beta)[cos(th_i^+ - th_j^+) -
    cos(th_i^- - th_j^-)]``: this cancels the O(beta) bias of the one-sided
    estimator (Theorem "ep_fase" is only exact as beta -> 0) and is the
    variant recommended in practice (Scellier & Bengio 2017).
    """
    K = dict(K0)
    param_keys = [k for k in ALL_PARAM_KEYS if k in K]
    history = {"loss": [], "K": [], "accuracy": []}

    for _epoch in range(epochs):
        grads = {k: 0.0 for k in param_keys}
        loss = 0.0
        correct = 0
        for x1, x2 in patterns:
            theta1, theta2 = encode(x1), encode(x2)
            y = encode(xor(x1, x2))

            theta3_0, theta4_0 = free_equilibrium(
                theta1, theta2, K, x0=x0, t_span=t_span_free, method=method, rtol=rtol, atol=atol
            )
            th0 = {0: 0.0, 1: theta1, 2: theta2, 3: theta3_0, 4: theta4_0}

            r_plus = relax(
                theta1, theta2, K, x0=(theta3_0, theta4_0), t_span=t_span_nudged,
                method=method, beta=beta, y=y, rtol=rtol, atol=atol,
            )
            th_plus = {0: 0.0, 1: theta1, 2: theta2, 3: r_plus.theta3[-1], 4: r_plus.theta4[-1]}

            if symmetric:
                r_minus = relax(
                    theta1, theta2, K, x0=(theta3_0, theta4_0), t_span=t_span_nudged,
                    method=method, beta=-beta, y=y, rtol=rtol, atol=atol,
                )
                th_minus = {0: 0.0, 1: theta1, 2: theta2, 3: r_minus.theta3[-1], 4: r_minus.theta4[-1]}
                denom = 2 * beta
            else:
                th_minus = th0
                denom = beta

            for key in param_keys:
                i, j = _parse_key(key)
                grads[key] += np.cos(th_plus[i] - th_plus[j]) - np.cos(th_minus[i] - th_minus[j])

            loss += 1 - np.cos(theta4_0 - y)
            correct += int(decode(theta4_0) == xor(x1, x2))

        n_p = len(patterns)
        for key in param_keys:
            K[key] += (eta / denom) * grads[key] / n_p

        history["loss"].append(loss / n_p)
        history["accuracy"].append(correct / n_p)
        history["K"].append(dict(K))

    return K, history


def relax_langevin(
    theta1: float,
    theta2: float,
    K: dict,
    x0,
    t_span=(0.0, 8.0),
    dt: float = 0.01,
    sigma: float = 0.08,
    beta: float = 0.0,
    y: float | None = None,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Euler-Maruyama relaxation of the noisy phase dynamics
    ``dtheta = f(theta) dt + sigma dW``, i.e. the gradient flow perturbed by
    a small phase noise term.

    Rationale (see the discussion in the notebook, and A3.1's closing
    remark on "la robustez de los atractores frente a ruido... al vincular
    este resultado ... con una implementación en un sustrato físico
    concreto"): every corner of ``{0, pi}^2`` is an *exact* stationary
    point of the noiseless dynamics for *any* K (since every pairwise phase
    difference involved is then a multiple of pi, and sin(k*pi) = 0) --
    including corners that encode the *wrong* XOR bit. At such a point the
    cost gradient ``sin(theta4 - y)`` is *also* exactly zero (y is itself
    0 or pi), so a noiseless relaxation that has fully converged gives an
    exactly zero contrastive-Hebbian learning signal even when the
    prediction is wrong. Small phase noise breaks this exact degeneracy (a
    real oscillator never sits at a mathematically exact corner), restoring
    a genuine -- if noisy -- gradient signal for whichever patterns are
    still wrong.
    """
    if rng is None:
        rng = np.random.default_rng()
    n = max(1, int(round((t_span[1] - t_span[0]) / dt)))
    x = np.array(x0, dtype=float)
    sqdt = np.sqrt(dt)
    for _ in range(n):
        if beta != 0.0:
            f = np.array(nudged_rhs(theta1, theta2, K, beta, y, x))
        else:
            f = np.array(free_rhs(theta1, theta2, K, x))
        x = x + f * dt + sigma * sqdt * rng.normal(size=2)
    return x


def train_ep_langevin(
    K0: dict,
    eta: float = 0.8,
    beta: float = 0.3,
    epochs: int = 300,
    sigma: float = 0.08,
    dt: float = 0.01,
    t_free: float = 8.0,
    t_nudge: float = 4.0,
    x0=(0.05, -0.05),
    patterns=PATTERNS,
    seed: int = 0,
    symmetric: bool = True,
) -> tuple[dict, dict]:
    """Same contrastive Hebbian rule as ``train_ep``, but with noisy
    (Langevin) relaxation -- see ``relax_langevin`` for why this is needed
    in practice to escape the exact-corner degeneracy of the noiseless
    dynamics.
    """
    rng = np.random.default_rng(seed)
    K = dict(K0)
    param_keys = [k for k in ALL_PARAM_KEYS if k in K]
    history = {"loss": [], "K": [], "accuracy": []}

    for _epoch in range(epochs):
        grads = {k: 0.0 for k in param_keys}
        loss = 0.0
        correct = 0
        for x1, x2 in patterns:
            theta1, theta2 = encode(x1), encode(x2)
            y = encode(xor(x1, x2))

            eq0 = relax_langevin(theta1, theta2, K, x0, (0.0, t_free), dt, sigma, rng=rng)
            th0 = {0: 0.0, 1: theta1, 2: theta2, 3: eq0[0], 4: eq0[1]}

            eq_plus = relax_langevin(theta1, theta2, K, eq0, (0.0, t_nudge), dt, sigma, beta=beta, y=y, rng=rng)
            th_plus = {0: 0.0, 1: theta1, 2: theta2, 3: eq_plus[0], 4: eq_plus[1]}

            if symmetric:
                eq_minus = relax_langevin(theta1, theta2, K, eq0, (0.0, t_nudge), dt, sigma, beta=-beta, y=y, rng=rng)
                th_minus = {0: 0.0, 1: theta1, 2: theta2, 3: eq_minus[0], 4: eq_minus[1]}
                denom = 2 * beta
            else:
                th_minus = th0
                denom = beta

            for key in param_keys:
                i, j = _parse_key(key)
                grads[key] += np.cos(th_plus[i] - th_plus[j]) - np.cos(th_minus[i] - th_minus[j])

            loss += 1 - np.cos(eq0[1] - y)
            correct += int(decode(eq0[1]) == xor(x1, x2))

        n_p = len(patterns)
        for key in param_keys:
            K[key] += (eta / denom) * grads[key] / n_p

        history["loss"].append(loss / n_p)
        history["accuracy"].append(correct / n_p)
        history["K"].append(dict(K))

    return K, history


def evaluate(K: dict, x0=(0.05, -0.05), t_span=(0.0, 60.0), method="RK45", **kw) -> list[dict]:
    """Relax the free phase for all four patterns and report predicted vs
    target bit, phase error and final phases."""
    rows = []
    for x1, x2 in PATTERNS:
        theta1, theta2 = encode(x1), encode(x2)
        target = xor(x1, x2)
        theta3, theta4 = free_equilibrium(theta1, theta2, K, x0=x0, t_span=t_span, method=method, **kw)
        pred = decode(theta4)
        rows.append(
            {
                "x1": x1, "x2": x2, "target": target, "predicted": pred,
                "correct": pred == target, "theta3": theta3, "theta4": theta4,
                "theta4_wrapped": float(wrap(np.asarray(theta4))),
            }
        )
    return rows
