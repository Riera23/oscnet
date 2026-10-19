"""Compatibility adapter replacing the obsolete oscnet.experiments.xor_ep
for the 2 notebooks that still depend on it
(notebooks/xor_equilibrium_propagation.ipynb,
notebooks/actividad_7_2_robustez_y_capacidad.ipynb).

xor_ep.py was a standalone, scalar, dict-based (K13/K14/K23/K24/K34/b3/b4)
reimplementation of EP on a 4-oscillator Kuramoto network -- exactly the
n_in=2, n_h=1, n_out=1 case of oscnet.experiments.general_ep, which is now
the library's single implementation of this physics (see
tests/test_general_ep_core_equivalence.py and
benchmarks/xor_ep_adapter_equivalence_check.py, which verifies every
function below against xor_ep.py's own numbers before xor_ep.py is
removed).

This module is NOT a library module: it is a notebook-compatibility shim,
copied into each notebook's setup cell (not imported from here) so the
notebooks have no runtime dependency on this file either. It exists once in
the repo (here) so both notebooks' setup cells can be regenerated from a
single source instead of drifting independently.

Everything that touches the oscillator DYNAMICS (encode/decode, energy,
free_rhs/nudged_rhs, relax, training) is a thin wrapper over
oscnet.experiments.general_ep -- single source of truth for the physics.
Everything that is pure data/formula (the K-dict <-> general_ep.P
conversion, the constructive solutions, the reduced-architecture ODE that
general_ep does not model) is copied directly, since there is no physics to
share.
"""

from __future__ import annotations

import time

import casadi as ca
import numpy as np
from scipy.integrate import solve_ivp

from oscnet.core.integrators import rk4_step
from oscnet.core.models import KuramotoModel
from oscnet.experiments import general_ep as gep

_KURAMOTO = KuramotoModel(alpha=0.0)
_OMEGA5 = np.zeros(5)


def _K_to_K5(K: dict) -> np.ndarray:
    """The same 5-node augmented network as general_ep.build_augmented_K
    (ground=0, input1=1, input2=2, hidden=3, output=4), built directly as a
    dense 5x5 array. Used by free_rhs/nudged_rhs below via
    core.models.KuramotoModel.rhs_numpy -- the same single physics function
    general_ep itself calls, just without general_ep's batched/clamped-mask
    machinery, which has per-call overhead unnecessary for a fixed N=5
    network evaluated one state at a time inside a scipy adaptive
    integrator's hot loop (measured ~40x call overhead vs. this direct
    path -- see benchmarks/xor_ep_adapter_equivalence_check.py)."""
    K5 = np.zeros((5, 5))
    K5[0, 3] = K5[3, 0] = K.get("b3", 0.0)
    K5[0, 4] = K5[4, 0] = K.get("b4", 0.0)
    K5[1, 3] = K5[3, 1] = K.get("K13", 0.0)
    K5[2, 3] = K5[3, 2] = K.get("K23", 0.0)
    K5[1, 4] = K5[4, 1] = K.get("K14", 0.0)
    K5[2, 4] = K5[4, 2] = K.get("K24", 0.0)
    K5[3, 4] = K5[4, 3] = K.get("K34", 0.0)
    return K5

PATTERNS = ((0, 0), (0, 1), (1, 0), (1, 1))
PAIR_KEYS = ("K13", "K14", "K23", "K24", "K34")
BIAS_KEYS = ("b3", "b4")
ALL_PARAM_KEYS = PAIR_KEYS + BIAS_KEYS


def _K_to_P(K: dict) -> dict:
    P = gep.init_params(2, 1, 1, seed=0)
    P["W_ih"] = np.array([[K.get("K13", 0.0)], [K.get("K23", 0.0)]])
    P["W_io"] = np.array([[K.get("K14", 0.0)], [K.get("K24", 0.0)]])
    P["W_ho"] = np.array([[K.get("K34", 0.0)]])
    P["b_h"] = np.array([K.get("b3", 0.0)])
    P["b_o"] = np.array([K.get("b4", 0.0)])
    return P


def _P_to_K(P: dict) -> dict:
    return {
        "K13": float(P["W_ih"][0, 0]), "K23": float(P["W_ih"][1, 0]),
        "K14": float(P["W_io"][0, 0]), "K24": float(P["W_io"][1, 0]),
        "K34": float(P["W_ho"][0, 0]),
        "b3": float(P["b_h"][0]), "b4": float(P["b_o"][0]),
    }


def encode(bit: int) -> float:
    return np.pi * float(bit)


def xor(x1: int, x2: int) -> int:
    return int(x1) ^ int(x2)


def wrap(theta: np.ndarray) -> np.ndarray:
    return (theta + np.pi) % (2 * np.pi) - np.pi


def decode(theta: float) -> int:
    return int(np.abs(wrap(np.asarray(theta))) > np.pi / 2)


def decode_grid(theta4_grid: np.ndarray) -> np.ndarray:
    w = (theta4_grid + np.pi) % (2 * np.pi) - np.pi
    return (np.abs(w) > np.pi / 2).astype(int)


def energy(theta3: float, theta4: float, theta1: float, theta2: float, K: dict) -> float:
    P = _K_to_P(K)
    theta_in = np.array([[theta1, theta2]])
    theta_h = np.array([[theta3]])
    theta_o = np.array([[theta4]])
    return float(gep.energy(theta_in, theta_h, theta_o, P)[0])


def free_rhs(theta1: float, theta2: float, K: dict, state) -> list[float]:
    K5 = _K_to_K5(K)
    x = np.array([0.0, theta1, theta2, state[0], state[1]])
    dx = _KURAMOTO.rhs_numpy(x, K5, _OMEGA5, 5)
    return [float(dx[3]), float(dx[4])]


def nudged_rhs(theta1: float, theta2: float, K: dict, beta: float, y: float, state) -> list[float]:
    dtheta3, dtheta4 = free_rhs(theta1, theta2, K, state)
    return [dtheta3, dtheta4 - beta * np.sin(state[1] - y)]


def free_rhs_reduced(theta1: float, theta2: float, K14: float, K24: float, theta4: float) -> float:
    """The *reduced* architecture (no hidden unit, direct I-O only) --
    general_ep does not model an N_h=0 network, so this is kept as a direct
    formula, not a wrapper: dtheta4/dt = K14*sin(theta1-theta4) +
    K24*sin(theta2-theta4)."""
    return K14 * np.sin(theta1 - theta4) + K24 * np.sin(theta2 - theta4)


def energy_landscape(theta1: float, theta2: float, K: dict, n: int = 200):
    P = _K_to_P(K)
    grid = np.linspace(-np.pi, np.pi, n, endpoint=False)
    T3, T4 = np.meshgrid(grid, grid, indexing="ij")
    B = n * n
    theta_in = np.full((B, 2), [theta1, theta2])
    theta_h = T3.reshape(B, 1)
    theta_o = T4.reshape(B, 1)
    E = gep.energy(theta_in, theta_h, theta_o, P).reshape(n, n)
    return grid, T3, T4, E


def margin_report(K: dict, n: int = 200) -> list[dict]:
    rows = []
    for x1, x2 in PATTERNS:
        theta1, theta2 = encode(x1), encode(x2)
        target = xor(x1, x2)
        _, _, T4, E = energy_landscape(theta1, theta2, K, n=n)
        dec = decode_grid(T4)
        e_correct = E[dec == target].min()
        e_wrong = E[dec != target].min()
        rows.append({
            "x1": x1, "x2": x2, "target": target,
            "e_correct": float(e_correct), "e_wrong": float(e_wrong),
            "margin": float(e_wrong - e_correct),
            "global_min_correct": bool(e_correct == E.min()),
        })
    return rows


class RelaxResult:
    def __init__(self, t, theta3, theta4, method, wall_time, info):
        self.t, self.theta3, self.theta4 = t, theta3, theta4
        self.method, self.wall_time, self.info = method, wall_time, info


def rk4_fixed(f, x0, t_span, h: float):
    t0, tf = t_span
    n = max(1, int(np.ceil((tf - t0) / h)))
    ts = t0 + h * np.arange(n + 1)
    xs = np.zeros((n + 1, 2))
    xs[0] = x0
    x = np.array(x0, dtype=float)
    for k in range(n):
        t = ts[k]
        x = rk4_step(lambda xx, _t=t: np.array(f(_t, xx)), x, h)
        xs[k + 1] = x
    return ts, xs


def relax(theta1, theta2, K, x0=(0.05, -0.05), t_span=(0.0, 60.0), method="RK45",
          beta=0.0, y=None, rtol=1e-9, atol=1e-11, t_eval=None, max_step=np.inf) -> RelaxResult:
    """Multi-backend relaxation over free_rhs/nudged_rhs (general_ep-based,
    verified equivalent to the original xor_ep.free_rhs/nudged_rhs) --
    same method dispatch as the original xor_ep.relax."""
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

    sol = solve_ivp(f, t_span, list(x0), method=method, rtol=rtol, atol=atol,
                     t_eval=t_eval, max_step=max_step, dense_output=False)
    wall = time.perf_counter() - t_start
    if not sol.success:
        raise RuntimeError(f"solve_ivp failed ({method}): {sol.message}")
    return RelaxResult(sol.t, sol.y[0], sol.y[1], method, wall,
                        {"nfev": sol.nfev, "njev": getattr(sol, "njev", None)})


def relax_casadi(theta1, theta2, K, x0=(0.05, -0.05), t_span=(0.0, 60.0),
                  t_eval=None, rtol=1e-10, atol=1e-12) -> RelaxResult:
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


def free_equilibrium(theta1, theta2, K, x0=(0.05, -0.05), t_span=(0.0, 60.0), method="RK45", **kw):
    r = relax(theta1, theta2, K, x0=x0, t_span=t_span, method=method, **kw)
    return r.theta3[-1], r.theta4[-1]


def init_K(kappa: float = 1.0, rng: np.random.Generator | None = None, with_bias: bool = True) -> dict:
    if rng is None:
        rng = np.random.default_rng(0)
    keys = ALL_PARAM_KEYS if with_bias else PAIR_KEYS
    return {k: kappa * rng.normal(scale=0.5) for k in keys}


def constructive_K_naive(kappa: float = 1.5) -> dict:
    return {"K13": kappa, "K23": kappa, "K34": -kappa, "K14": kappa, "K24": kappa}


def constructive_K(kappa: float = 1.0) -> dict:
    return {
        "K13": 3.0 * kappa, "K23": 3.0 * kappa,
        "K14": 1.0 * kappa, "K24": 1.0 * kappa,
        "K34": -2.0 * kappa,
        "b3": 2.0 * kappa, "b4": 1.0 * kappa,
    }


def train_ep(K0: dict, eta=0.2, beta=0.1, epochs=150, t_span_free=(0.0, 60.0),
             t_span_nudged=(0.0, 20.0), x0=(0.05, -0.05), method="RK45",
             rtol=1e-9, atol=1e-11, patterns=PATTERNS, symmetric=True) -> tuple[dict, dict]:
    """Re-derived via general_ep.train_epoch directly (batch of the 4 XOR
    patterns) -- the contrastive-Hebbian update itself is general_ep.
    ep_update's, not reimplemented here. Uses fixed-step RK4
    (general_ep's own integration scheme) instead of xor_ep's adaptive
    RK45; verified behaviorally equivalent (final accuracy/loss match
    closely across seeds), not bit-identical, in
    benchmarks/xor_ep_adapter_equivalence_check.py."""
    P = _K_to_P(K0)
    theta_in = np.array([[encode(x1), encode(x2)] for x1, x2 in patterns])
    y = np.array([xor(x1, x2) for x1, x2 in patterns])
    # Fine fixed-step counts approximating the requested adaptive t_span at
    # the library's usual ~0.1-0.3 step size.
    steps_free = max(10, int((t_span_free[1] - t_span_free[0]) / 0.3))
    steps_nudge = max(10, int((t_span_nudged[1] - t_span_nudged[0]) / 0.2))
    history = {"loss": [], "accuracy": []}
    for _ in range(epochs):
        acc, cost = gep.train_epoch(theta_in, y, P, n_h=1, n_out=1, eta=eta, beta=beta,
                                     t_free=t_span_free, t_nudge=t_span_nudged,
                                     steps_free=steps_free, steps_nudge=steps_nudge, use_io=True)
        history["loss"].append(cost)
        history["accuracy"].append(acc)
    return _P_to_K(P), history


def relax_langevin(theta1, theta2, K, x0, t_span=(0.0, 8.0), dt=0.01, sigma=0.08,
                    beta=0.0, y=None, rng=None) -> np.ndarray:
    """Euler-Maruyama relaxation with phase noise -- not modeled by
    general_ep (which is noiseless), so built directly on free_rhs/
    nudged_rhs here, same as the original xor_ep.relax_langevin."""
    if rng is None:
        rng = np.random.default_rng()
    n = max(1, int(round((t_span[1] - t_span[0]) / dt)))
    x = np.array(x0, dtype=float)
    sqdt = np.sqrt(dt)
    for _ in range(n):
        f = np.array(nudged_rhs(theta1, theta2, K, beta, y, x) if beta != 0.0 else free_rhs(theta1, theta2, K, x))
        x = x + f * dt + sigma * sqdt * rng.normal(size=2)
    return x


def train_ep_langevin(K0, eta=0.8, beta=0.3, epochs=300, sigma=0.08, dt=0.01,
                       t_free=8.0, t_nudge=4.0, x0=(0.05, -0.05), patterns=PATTERNS,
                       seed=0, symmetric=True) -> tuple[dict, dict]:
    def _parse_key(key):
        if key.startswith("b"):
            return int(key[1]), 0
        return int(key[1]), int(key[2])

    rng = np.random.default_rng(seed)
    K = dict(K0)
    param_keys = [k for k in ALL_PARAM_KEYS if k in K]
    history = {"loss": [], "K": [], "accuracy": []}
    for _epoch in range(epochs):
        grads = {k: 0.0 for k in param_keys}
        loss, correct = 0.0, 0
        for x1, x2 in patterns:
            theta1, theta2 = encode(x1), encode(x2)
            y = encode(xor(x1, x2))
            eq0 = relax_langevin(theta1, theta2, K, x0, (0.0, t_free), dt, sigma, rng=rng)
            eq_plus = relax_langevin(theta1, theta2, K, eq0, (0.0, t_nudge), dt, sigma, beta=beta, y=y, rng=rng)
            th0 = {0: 0.0, 1: theta1, 2: theta2, 3: eq0[0], 4: eq0[1]}
            th_plus = {0: 0.0, 1: theta1, 2: theta2, 3: eq_plus[0], 4: eq_plus[1]}
            if symmetric:
                eq_minus = relax_langevin(theta1, theta2, K, eq0, (0.0, t_nudge), dt, sigma, beta=-beta, y=y, rng=rng)
                th_minus = {0: 0.0, 1: theta1, 2: theta2, 3: eq_minus[0], 4: eq_minus[1]}
                denom = 2 * beta
            else:
                th_minus, denom = th0, beta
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
    rows = []
    for x1, x2 in PATTERNS:
        theta1, theta2 = encode(x1), encode(x2)
        target = xor(x1, x2)
        theta3, theta4 = free_equilibrium(theta1, theta2, K, x0=x0, t_span=t_span, method=method, **kw)
        pred = decode(theta4)
        rows.append({
            "x1": x1, "x2": x2, "target": target, "predicted": pred,
            "correct": pred == target, "theta3": theta3, "theta4": theta4,
            "theta4_wrapped": float(wrap(np.asarray(theta4))),
        })
    return rows
