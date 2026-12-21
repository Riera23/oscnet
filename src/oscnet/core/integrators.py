"""Unified integrator interface for ``oscnet``.

Design decision (single integration path): ``solve()`` evaluates each
model's ``rhs_numpy`` (plain numpy, closed-form -- see ``core.models``)
through ``scipy.integrate.solve_ivp`` (``RK45`` by default; ``Radau``/
``LSODA`` available), an adaptive embedded Runge-Kutta/BDF controller with a
proven error-control guarantee. This replaced an earlier two-backend setup
("casadi" vs "scipy") that was never actually a choice between two
*implementations* of the dynamics: the old "scipy" path evaluated the same
CasADi-built symbolic ``Function`` per step, so it paid CasADi's dense
``O(N^2)`` symbolic-dispatch cost without getting anything from it (measured
independently: CasADi's build cost dominates wall time by ~86x over a
native numpy RHS at N=500). A hand-rolled adaptive Runge-Kutta was
considered and rejected: ``scipy``'s ``RK45`` already is an adaptive
embedded method with tested error control, so reimplementing one would only
risk being worse, not better.

CasADi is kept, deliberately scoped down, for the two things ``rhs_numpy``
does not give for free: exact algorithmic differentiation
(``core.step_analysis.jacobian_spectral_radius``,
``observables.energy_derivative_analytical``). ``method="casadi"`` remains
available on ``solve()`` purely as an independent cross-check against the
numpy path (see ``tests/test_cross_integrator_agreement.py``), not as the
recommended or default integration backend.

The fixed-step RK4 primitive (``rk4_step``) is not a general-purpose
alternative to the adaptive path above; it is kept only where a fixed step
is actually the right tool: batched multi-sample relaxation (many short
integrations run together as one vectorized numpy operation, where
per-sample adaptive stepping would prevent batching) and the fixed-step
analysis in ``core.step_analysis.optimal_fixed_h`` (which by construction
studies a fixed-step method).

diffrax/JAX is not a ``solve()`` backend at all: it is used only in
``benchmarks/`` as an independent third implementation for comparison, to
avoid maintaining a second traced/symbolic implementation of every model
for a benefit (JIT-compiled large-N throughput) this library does not need
in its default numpy path.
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


def build_clamped_rhs(
    model, N: int, clamped_mask: np.ndarray
) -> tuple[ca.Function, np.ndarray, np.ndarray]:
    """Build a CasADi ``Function`` for the vector field restricted to the
    free (non-clamped) subset of the state, given a per-oscillator boolean
    ``clamped_mask`` (shape ``(N,)``).

    The clamped oscillators (inputs held at an externally supplied phase, a
    grounded reference, or a nudge-phase target) are not a different kind of
    dynamics: ``model.build_vector_field`` is evaluated on the *full* state
    exactly as for an unclamped network, with the clamped entries supplied
    as an extra input (``x_clamped``) instead of being part of the
    integrated state; only the rows of the vector field corresponding to
    free oscillators are returned. See ``OscillatorModel.clamped_state_indices``
    for how clamped oscillators map to state-vector indices.

    Returns ``(fn, free_idx, clamped_idx)`` where ``fn`` has signature
    ``fn(x_free, x_clamped, K_flat, omega) -> xdot_free``, and ``free_idx``/
    ``clamped_idx`` are the state-vector index arrays used to scatter/gather
    between the full state and this split representation.
    """
    state_dim = model.state_dim(N)
    clamped_idx = model.clamped_state_indices(N, clamped_mask)
    free_idx = np.setdiff1d(np.arange(state_dim), clamped_idx)

    x_free = ca.SX.sym("x_free", len(free_idx))
    x_clamped = ca.SX.sym("x_clamped", len(clamped_idx))
    K = ca.SX.sym("K", N, N)
    omega = ca.SX.sym("omega", N)

    x_full = ca.SX.zeros(state_dim, 1)
    if len(free_idx):
        x_full[free_idx] = x_free
    if len(clamped_idx):
        x_full[clamped_idx] = x_clamped

    f_expr = model.build_vector_field(x_full, K, omega, N)
    f_free = f_expr[free_idx]

    K_flat = ca.SX.sym("K_flat", N * N)
    f_free_p = ca.substitute(f_free, ca.vec(K), K_flat)
    fn = ca.Function(
        "rhs_clamped", [x_free, x_clamped, K_flat, omega], [f_free_p],
        ["x_free", "x_clamped", "K_flat", "omega"], ["xdot_free"],
    )
    return fn, free_idx, clamped_idx


def get_rhs_numpy_clamped(model, N: int, K: np.ndarray, omega: np.ndarray, clamped_mask: np.ndarray, x_clamped: np.ndarray):
    """Plain ``f(t, x_free) -> ndarray`` callable integrating only the free
    subset of the state, with ``x_clamped`` (values at the clamped indices,
    constant for the duration of one ``solve()`` call) held fixed.

    Built directly from ``model.rhs_numpy`` (scatter free+clamped into the
    full state, evaluate, gather the free rows) -- the numpy counterpart of
    ``build_clamped_rhs``, which stays CasADi-based purely as the
    independent cross-check for this path (see
    ``tests/test_clamped_units.py``), not as something this function calls.
    """
    state_dim = model.state_dim(N)
    clamped_idx = model.clamped_state_indices(N, clamped_mask)
    free_idx = np.setdiff1d(np.arange(state_dim), clamped_idx)
    x_clamped = np.asarray(x_clamped, dtype=float).reshape(len(clamped_idx))

    def f(t, x_free):
        x_full = np.empty(state_dim)
        if len(free_idx):
            x_full[free_idx] = x_free
        if len(clamped_idx):
            x_full[clamped_idx] = x_clamped
        f_full = model.rhs_numpy(x_full, K, omega, N)
        return f_full[free_idx]

    return f, free_idx, clamped_idx


def get_rhs_numpy_batched_clamped(
    model, N: int, K: np.ndarray, omega: np.ndarray, clamped_mask: np.ndarray, x_clamped: np.ndarray
):
    """Batched counterpart of ``get_rhs_numpy_clamped``: integrates ``B``
    independent free states sharing the same ``K``/``omega``/clamped-index
    set, with per-sample clamped values (``x_clamped`` shape ``(B,
    n_clamped)``, or ``(n_clamped,)`` to broadcast the same clamped value to
    every sample -- e.g. a ground reference held at 0 for the whole batch).

    This is the primitive behind ``experiments.general_ep``'s batched
    relaxation: a full training minibatch is integrated as one vectorized
    numpy operation via ``core.integrators.rk4_step``, rather than one
    ``solve()`` call per sample.

    Returns ``(f, free_idx, clamped_idx)`` where ``f(x_free) -> xdot_free``,
    ``x_free``/``xdot_free`` of shape ``(B, len(free_idx))``.
    """
    state_dim = model.state_dim(N)
    clamped_idx = model.clamped_state_indices(N, clamped_mask)
    free_idx = np.setdiff1d(np.arange(state_dim), clamped_idx)
    x_clamped = np.asarray(x_clamped, dtype=float)

    def f(x_free: np.ndarray) -> np.ndarray:
        B = x_free.shape[0]
        x_full = np.empty((B, state_dim))
        if len(free_idx):
            x_full[:, free_idx] = x_free
        if len(clamped_idx):
            xc = x_clamped if x_clamped.ndim == 2 else np.broadcast_to(x_clamped, (B, len(clamped_idx)))
            x_full[:, clamped_idx] = xc
        f_full = model.rhs_numpy_batched(x_full, K, omega, N)
        return f_full[:, free_idx]

    return f, free_idx, clamped_idx


def get_rhs_numpy_batched_clamped_sparse(
    model, N: int, K: np.ndarray, omega: np.ndarray, clamped_mask: np.ndarray, x_clamped: np.ndarray
):
    """Sparse-edge counterpart of ``get_rhs_numpy_batched_clamped``, for a
    mostly-zero ``K`` (e.g. a small tripartite architecture embedded in a
    much larger augmented network -- see ``experiments.general_ep``, whose
    many short relaxations are exactly this workload). Builds the edge list
    once (``core.models.edges_from_dense_K``) and evaluates every step via
    ``model.rhs_numpy_batched_sparse`` (``O(B*E)``) instead of
    ``rhs_numpy_batched``'s dense ``O(B*N^2)``. Must agree exactly with
    ``get_rhs_numpy_batched_clamped`` for the same ``K`` -- see
    ``tests/test_clamped_units.py``.
    """
    from .models import edge_scatter_matrix, edges_from_dense_K

    state_dim = model.state_dim(N)
    clamped_idx = model.clamped_state_indices(N, clamped_mask)
    free_idx = np.setdiff1d(np.arange(state_dim), clamped_idx)
    x_clamped = np.asarray(x_clamped, dtype=float)
    edge_i, edge_j, edge_w = edges_from_dense_K(K)
    scatter = edge_scatter_matrix(edge_i, N)  # built once, reused every step

    def f(x_free: np.ndarray) -> np.ndarray:
        B = x_free.shape[0]
        x_full = np.empty((B, state_dim))
        if len(free_idx):
            x_full[:, free_idx] = x_free
        if len(clamped_idx):
            xc = x_clamped if x_clamped.ndim == 2 else np.broadcast_to(x_clamped, (B, len(clamped_idx)))
            x_full[:, clamped_idx] = xc
        f_full = model.rhs_numpy_batched_sparse(x_full, edge_i, edge_j, edge_w, omega, N, scatter=scatter)
        return f_full[:, free_idx]

    return f, free_idx, clamped_idx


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
    ``experiments.general_ep.relax``) -- previously each hand-rolled its
    own copy of the k1..k4 algebra independently. Extracting it here does
    not change any numerics (the arithmetic is identical), it only removes
    the duplication.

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
    evaluated via the model's native ``rhs_numpy`` (no CasADi dispatch --
    see module docstring for why this, not a CasADi-evaluated expression,
    is the default integration path). Used by ``solve_scipy`` and by
    ``core.step_analysis`` for accepted-step-trace extraction and RK4
    fixed-step integration.
    """
    model = network.model
    K = network.K
    omega = network.omega
    N = network.N

    def f(t, x):
        return model.rhs_numpy(x, K, omega, N)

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


def solve_scipy_clamped(
    network,
    x0_free: np.ndarray,
    clamped_mask: np.ndarray,
    x_clamped: np.ndarray,
    t_span: tuple[float, float],
    t_eval: np.ndarray | None = None,
    scipy_method: str = "RK45",
    rtol: float = 1e-8,
    atol: float = 1e-10,
) -> SolveResult:
    """Integrate only the free subset of ``network``'s state, with the
    clamped oscillators (per ``clamped_mask``) held fixed at ``x_clamped``
    for the duration of the solve. The returned ``SolveResult.x`` is
    reconstructed to the *full* ``state_dim(N)`` (free rows integrated,
    clamped rows constant), so ``.unpack()`` works exactly as for an
    unclamped solve. Only the scipy backend supports clamped units today
    (CasADi's dense symbolic construction is not a good fit for the many
    short relaxations a clamped/EP-style workload runs -- see
    ``core.integrators`` module docstring).
    """
    f, free_idx, clamped_idx = get_rhs_numpy_clamped(
        network.model, network.N, network.K, network.omega, clamped_mask, x_clamped
    )
    sol = solve_ivp(
        f, t_span, np.asarray(x0_free, dtype=float),
        method=scipy_method, t_eval=t_eval, rtol=rtol, atol=atol, dense_output=False,
    )
    if not sol.success:
        raise RuntimeError(f"scipy.solve_ivp failed: {sol.message}")

    state_dim = network.model.state_dim(network.N)
    T = sol.y.shape[1]
    x_full = np.zeros((state_dim, T))
    if len(free_idx):
        x_full[free_idx, :] = sol.y
    if len(clamped_idx):
        x_full[clamped_idx, :] = np.asarray(x_clamped, dtype=float).reshape(-1, 1)

    return SolveResult(
        t=sol.t, x=x_full, network=network, method=f"scipy:{scipy_method}:clamped",
        info={"nfev": sol.nfev, "free_idx": free_idx, "clamped_idx": clamped_idx},
    )


def solve(
    network,
    x0: np.ndarray,
    t_span: tuple[float, float],
    t_eval: np.ndarray | None = None,
    method: str = "scipy",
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
