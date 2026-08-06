"""Adaptive and fixed step-size analysis (A2.1.2).

Scope and design decisions (see report for full discussion):

- **Jacobian / spectral radius**: computed via CasADi's exact algorithmic
  differentiation of the vector field (``casadi.jacobian``), not finite
  differences. This is the one place CasADi's AD is used in this module.
- **Accepted-step trace h(t)**: extracted from scipy's ``solve_ivp`` (its
  ``sol.t`` *is* the accepted-step sequence when called without
  ``t_eval``/``dense_output``). CVODES's internal step sequence is not
  exposed through CasADi's Python ``integrator()`` API -- only aggregate
  stats (``nsteps`` etc.) are available via ``.stats()`` -- so this module
  does not attempt to reconstruct it from CasADi; scipy is the sole source
  of the step trace, and CasADi is restricted to the Jacobian/spectral-radius
  role above (report decision #4).
- **Fixed-step reference**: a hand-rolled RK4 (``rk4_fixed_step``) is the
  method under test in ``optimal_fixed_h``'s bisection search; the
  high-precision reference trajectory it is compared against should be
  produced by scipy's Radau at very tight tolerance (rtol=atol~1e-12) --
  see ``benchmarks/step_analysis_report.py`` for where that reference is
  built and cross-checked once against CasADi CVODES (report decision #5).
"""

from __future__ import annotations

from typing import Callable

import numpy as np
from scipy.integrate import solve_ivp

from .integrators import build_casadi_rhs, get_rhs_numpy, _flat_K


def jacobian_spectral_radius(model, network, x0: np.ndarray) -> float:
    """Exact spectral radius of ``df/dx`` at ``x0``, via CasADi AD.

    This is the "local rigidity" measure used to test the hypothesis that
    the adaptive integrator's step size shrinks where the Jacobian's
    spectral radius is large (steep/curved vector field) and grows where it
    is small (flat vector field, e.g. near full synchronization).
    """
    import casadi as ca

    rhs, x, K, omega = build_casadi_rhs(model, network.N)
    K_flat_sym = ca.SX.sym("K_flat", network.N * network.N)
    f_of_x = rhs(x, K_flat_sym, omega)
    J_sym = ca.jacobian(f_of_x, x)
    J_fn = ca.Function("J", [x, K_flat_sym, omega], [J_sym])
    J = np.asarray(J_fn(x0, _flat_K(network.K), network.omega))
    eigvals = np.linalg.eigvals(J)
    return float(np.max(np.abs(eigvals)))


def accepted_step_trace(
    rhs_numpy_fn: Callable,
    x0: np.ndarray,
    t_span: tuple[float, float],
    scipy_method: str = "RK45",
    rtol: float = 1e-8,
    atol: float = 1e-10,
) -> tuple[np.ndarray, np.ndarray]:
    """Return ``(t, h)`` where ``t`` are the accepted internal integration
    times and ``h = diff(t)`` the accepted step sizes, as chosen by scipy's
    adaptive step-size controller (no ``t_eval`` => native step grid).
    """
    sol = solve_ivp(
        rhs_numpy_fn, t_span, np.asarray(x0, dtype=float),
        method=scipy_method, rtol=rtol, atol=atol,
    )
    if not sol.success:
        raise RuntimeError(f"scipy.solve_ivp failed: {sol.message}")
    t = sol.t
    h = np.diff(t)
    return t, h


def rk4_fixed_step(
    rhs_numpy_fn: Callable,
    x0: np.ndarray,
    t_span: tuple[float, float],
    h: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Classic fixed-step RK4, hand-rolled as a low-level sanity-check
    integrator (and as the method under test for ``optimal_fixed_h``).
    Returns ``(t, x)`` with ``x`` of shape ``(state_dim, T)``.
    """
    t0, tf = t_span
    n_steps = max(1, int(np.ceil((tf - t0) / h)))
    t = t0 + h * np.arange(n_steps + 1)
    t[-1] = tf  # land exactly on tf even if h doesn't divide (tf - t0) evenly
    x = np.zeros((len(np.asarray(x0)), n_steps + 1))
    x[:, 0] = x0
    for i in range(n_steps):
        ti, xi = t[i], x[:, i]
        dt = t[i + 1] - ti
        k1 = rhs_numpy_fn(ti, xi)
        k2 = rhs_numpy_fn(ti + dt / 2, xi + dt / 2 * k1)
        k3 = rhs_numpy_fn(ti + dt / 2, xi + dt / 2 * k2)
        k4 = rhs_numpy_fn(ti + dt, xi + dt * k3)
        x[:, i + 1] = xi + (dt / 6) * (k1 + 2 * k2 + 2 * k3 + k4)
    return t, x


def _global_error(t: np.ndarray, x: np.ndarray, reference_fn: Callable) -> float:
    """Max-norm error between ``x`` (at times ``t``) and a reference
    trajectory, sampled at the same times via ``reference_fn(t) -> x_ref``.
    """
    x_ref = reference_fn(t)
    return float(np.max(np.abs(x - x_ref)))


def optimal_fixed_h(
    rhs_numpy_fn: Callable,
    x0: np.ndarray,
    t_span: tuple[float, float],
    reference_fn: Callable,
    epsilon: float,
    h_bracket: tuple[float, float],
    max_iter: int = 40,
) -> float:
    """Largest fixed step ``h`` (RK4) keeping the global error below
    ``epsilon`` relative to ``reference_fn`` (a callable returning the
    high-precision reference state at arbitrary query times), found by
    bisection over ``h_bracket = (h_min, h_max)``.

    Definition of "optimal" (explicit, per report decision #5): the largest
    h such that ``global_error(h) < epsilon``. Assumes error is monotonic
    (non-decreasing) in h over the bracket, which is the expected/typical
    behavior for a convergent fixed-step method -- not re-derived here.
    """
    h_min, h_max = h_bracket

    def error_at(h: float) -> float:
        t, x = rk4_fixed_step(rhs_numpy_fn, x0, t_span, h)
        return _global_error(t, x, reference_fn)

    if error_at(h_min) >= epsilon:
        # Even the smallest bracketed h fails; return h_min as the best
        # available answer rather than silently extrapolating below it.
        return h_min
    if error_at(h_max) < epsilon:
        # The whole bracket satisfies the tolerance; h_max is optimal within it.
        return h_max

    lo, hi = h_min, h_max
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        if error_at(mid) < epsilon:
            lo = mid
        else:
            hi = mid
        if (hi - lo) / hi < 1e-3:
            break
    return lo


def sweep_r0_K_heatmap(
    network_factory: Callable[[float, float], object],
    r0_values: np.ndarray,
    K_values: np.ndarray,
    t_span: tuple[float, float],
    epsilon: float,
    h_bracket: tuple[float, float],
    reference_scipy_method: str = "Radau",
    reference_rtol: float = 1e-12,
    reference_atol: float = 1e-12,
) -> np.ndarray:
    """2D sweep of h_optimal over initial coherence ``r0`` (order parameter
    at t=0) and coupling strength ``K``.

    ``network_factory(r0, K) -> (network, x0)`` must build an
    ``OscillatorNetwork`` and an initial condition whose order parameter is
    (approximately) ``r0``, with coupling scale ``K``.

    Returns an ``(len(r0_values), len(K_values))`` array of h_optimal.
    """
    heatmap = np.zeros((len(r0_values), len(K_values)))
    for i, r0 in enumerate(r0_values):
        for j, K in enumerate(K_values):
            network, x0 = network_factory(r0, K)
            rhs = get_rhs_numpy(network)

            ref_sol_cache: dict = {}

            def reference_fn(t_query, _network=network, _x0=x0, _cache=ref_sol_cache):
                if "sol" not in _cache:
                    from scipy.integrate import solve_ivp as _solve_ivp

                    _cache["sol"] = _solve_ivp(
                        get_rhs_numpy(_network), t_span, _x0,
                        method=reference_scipy_method,
                        rtol=reference_rtol, atol=reference_atol,
                        dense_output=True,
                    )
                return _cache["sol"].sol(t_query)

            heatmap[i, j] = optimal_fixed_h(
                rhs, x0, t_span, reference_fn, epsilon, h_bracket
            )
    return heatmap
