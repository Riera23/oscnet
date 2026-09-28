"""Unified integrator interface: CasADi/CVODES and scipy backends.

See the project's technical report for the full comparison (A2.1). Summary
of the design decisions encoded here:

- CasADi's ``integrator()`` with the CVODES (SUNDIALS) plugin is the default
  ("casadi"), because it gives adaptive-step BDF/Adams integration *and*
  exact algorithmic differentiation of the vector field for free (used by
  ``core.step_analysis`` for exact Jacobians/spectral radii, and reusable
  later for gradient-based K_ij optimization).
- scipy's ``solve_ivp`` (RK45/Radau/LSODA) is the second first-class
  backend, used both as an independent cross-check and because its
  accepted-step trace (``sol.t``) is the basis of the step-size analysis in
  ``core.step_analysis`` (CVODES does not expose that trace through
  CasADi's Python API -- see report decision #4).
- diffrax/JAX is deliberately **not** a first-class backend here (report
  decision #1): it is used only in ``benchmarks/solver_benchmark.py`` as an
  independent implementation for comparison, to avoid maintaining two
  parallel symbolic/traced implementations of every model.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import casadi as ca
import numpy as np
from scipy.integrate import solve_ivp


@dataclass
class SolveResult:
    """Container for an integrated trajectory, backend-agnostic."""

    t: np.ndarray            # shape (T,)
    x: np.ndarray            # shape (state_dim, T)
    network: Any              # the OscillatorNetwork that was solved
    method: str
    info: dict = field(default_factory=dict)  # backend-specific diagnostics

    def unpack(self) -> dict[str, np.ndarray]:
        """Physical observables (theta, or z/r/theta for Stuart-Landau),
        via the network's model. See ``OscillatorModel.unpack``.
        """
        return self.network.model.unpack(self.x, self.network.N)


def _flat_K(K: np.ndarray) -> np.ndarray:
    """Column-major flatten matching CasADi's default vec() convention."""
    return np.asarray(K, dtype=float).reshape(-1, order="F")


def build_casadi_rhs(model, N: int) -> tuple[ca.Function, ca.SX, ca.SX, ca.SX]:
    """Build a plain CasADi ``Function`` for the vector field
    ``f(x, K_flat, omega)``, reusable across integrator construction and
    Jacobian queries (``core.step_analysis``).
    """
    state_dim = model.state_dim(N)
    x = ca.SX.sym("x", state_dim)
    K = ca.SX.sym("K", N, N)
    omega = ca.SX.sym("omega", N)
    f_expr = model.build_vector_field(x, K, omega, N)
    K_flat = ca.SX.sym("K_flat", N * N)
    f_expr_flat_p = ca.substitute(f_expr, ca.vec(K), K_flat)
    rhs = ca.Function("rhs", [x, K_flat, omega], [f_expr_flat_p], ["x", "K_flat", "omega"], ["xdot"])
    return rhs, x, K, omega


def build_casadi_integrator(
    model,
    N: int,
    t_grid: np.ndarray,
    rtol: float = 1e-8,
    atol: float = 1e-10,
) -> ca.Function:
    """Build a CasADi CVODES integrator that outputs the state at every
    point of ``t_grid`` (``t_grid[0]`` is treated as t0).
    """
    rhs, x, K, omega = build_casadi_rhs(model, N)
    p = ca.vertcat(ca.SX.sym("K_flat", N * N), ca.SX.sym("omega", N))
    K_flat_sym = p[: N * N]
    omega_sym = p[N * N :]
    ode = rhs(x, K_flat_sym, omega_sym)
    dae = {"x": x, "p": p, "ode": ode}
    opts = {"abstol": atol, "reltol": rtol}
    t_grid = np.asarray(t_grid, dtype=float)
    return ca.integrator("F", "cvodes", dae, float(t_grid[0]), list(t_grid), opts)


def solve_casadi(
    network,
    x0: np.ndarray,
    t_span: tuple[float, float],
    t_eval: np.ndarray | None = None,
    rtol: float = 1e-8,
    atol: float = 1e-10,
    n_default_points: int = 200,
) -> SolveResult:
    if t_eval is None:
        t_eval = np.linspace(t_span[0], t_span[1], n_default_points)
    t_eval = np.asarray(t_eval, dtype=float)

    F = build_casadi_integrator(network.model, network.N, t_eval, rtol=rtol, atol=atol)
    p = np.concatenate([_flat_K(network.K), network.omega])
    res = F(x0=np.asarray(x0, dtype=float), p=p)
    # CasADi's grid integrator returns all requested points (incl. t0) in "xf"
    # stacked as columns when output_t0=True.
    xf = np.array(res["xf"])
    if xf.shape[1] == len(t_eval) - 1:
        # Some CasADi versions exclude t0 from "xf" even with output_t0; prepend it.
        xf = np.concatenate([np.asarray(x0, dtype=float).reshape(-1, 1), xf], axis=1)
    stats = F.stats()
    return SolveResult(
        t=t_eval,
        x=xf,
        network=network,
        method="casadi",
        info={"nsteps": stats.get("nsteps"), "stats": stats},
    )


def rk4_step(f, x, h: float):
    """One classic (non-adaptive) 4-stage Runge-Kutta step for the
    autonomous system ``dx/dt = f(x)``.

    This is the single shared stepping primitive behind every fixed-step
    RK4 integrator in the library (``core.step_analysis.rk4_fixed_step``,
    ``experiments.general_ep.relax``, ``experiments.xor_ep.rk4_fixed``) --
    previously each hand-rolled its own copy of the k1..k4 algebra
    independently. Extracting it here does not change any numerics (the
    arithmetic is identical), it only removes the duplication.

    ``x`` may be a plain ndarray, or a tuple/list of ndarrays for callers
    that integrate a multi-block state without packing it into one flat
    vector (e.g. EP's coupled ``(theta_h, theta_o)`` pair) -- ``f`` must
    accept and return the same structure as ``x``.
    """
    if isinstance(x, (tuple, list)):
        def add(a, b, scale):
            return type(x)(ai + scale * bi for ai, bi in zip(a, b))

        k1 = f(x)
        k2 = f(add(x, k1, h / 2))
        k3 = f(add(x, k2, h / 2))
        k4 = f(add(x, k3, h))
        return type(x)(
            xi + (h / 6) * (k1i + 2 * k2i + 2 * k3i + k4i)
            for xi, k1i, k2i, k3i, k4i in zip(x, k1, k2, k3, k4)
        )
    k1 = f(x)
    k2 = f(x + (h / 2) * k1)
    k3 = f(x + (h / 2) * k2)
    k4 = f(x + h * k3)
    return x + (h / 6) * (k1 + 2 * k2 + 2 * k3 + k4)


def get_rhs_numpy(network):
    """Return a plain ``f(t, x) -> ndarray`` callable for ``network``,
    evaluated via the same CasADi-built expression used everywhere else
    (single source of truth for the vector field; see ``core.step_analysis``
    for its use in accepted-step-trace extraction and RK4 fixed-step
    integration).
    """
    rhs, _, _, _ = build_casadi_rhs(network.model, network.N)
    K_flat = _flat_K(network.K)
    omega = network.omega

    def f(t, x):
        return np.asarray(rhs(x, K_flat, omega)).ravel()

    return f


def solve_scipy(
    network,
    x0: np.ndarray,
    t_span: tuple[float, float],
    t_eval: np.ndarray | None = None,
    scipy_method: str = "RK45",
    rtol: float = 1e-8,
    atol: float = 1e-10,
) -> SolveResult:
    f = get_rhs_numpy(network)

    sol = solve_ivp(
        f,
        t_span,
        np.asarray(x0, dtype=float),
        method=scipy_method,
        t_eval=t_eval,
        rtol=rtol,
        atol=atol,
        dense_output=False,
    )
    if not sol.success:
        raise RuntimeError(f"scipy.solve_ivp failed: {sol.message}")
    return SolveResult(
        t=sol.t,
        x=sol.y,
        network=network,
        method=f"scipy:{scipy_method}",
        info={"nfev": sol.nfev, "njev": getattr(sol, "njev", None)},
    )


def solve(
    network,
    x0: np.ndarray,
    t_span: tuple[float, float],
    t_eval: np.ndarray | None = None,
    method: str = "casadi",
    scipy_method: str = "RK45",
    rtol: float = 1e-8,
    atol: float = 1e-10,
) -> SolveResult:
    """Dispatch to the requested backend. See module docstring."""
    if method == "casadi":
        return solve_casadi(network, x0, t_span, t_eval=t_eval, rtol=rtol, atol=atol)
    elif method == "scipy":
        return solve_scipy(
            network, x0, t_span, t_eval=t_eval, scipy_method=scipy_method, rtol=rtol, atol=atol
        )
    else:
        raise ValueError(f"Unknown method {method!r}; expected 'casadi' or 'scipy'")
