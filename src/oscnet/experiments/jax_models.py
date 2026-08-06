"""Independent JAX/diffrax implementation of the Kuramoto vector field, used
**only** by ``benchmarks/solver_benchmark.py`` for a third-alternative
comparison against the CasADi and scipy backends.

This is deliberately NOT wired into ``core.models``/``core.integrators``
(report decision #1): maintaining two parallel symbolic/traced
implementations of every model (Kuramoto, Sakaguchi-Kuramoto,
Stuart-Landau) inside the library core would be an ongoing maintenance tax
for a research library with a single primary author, for a backend that is
used here only to gather comparison data, not offered as an interchangeable
``solve()`` option. If autodiff-through-solve becomes a real requirement in
future work (optimizing K_ij via EP or otherwise), this module is the
natural starting point for a first-class diffrax adapter.

Requires the ``bench`` extra (``pip install -e .[bench]``).
"""

from __future__ import annotations

import numpy as np


def kuramoto_rhs_jax(alpha: float = 0.0):
    """Return a JAX-jittable ``f(t, x, args) -> xdot`` for diffrax, where
    ``args = (K, omega, N)``. Mirrors ``KuramotoModel.build_vector_field``
    exactly (same math, independent implementation -- see module docstring
    for why this is not shared code with ``core.models.KuramotoModel``).
    """
    import jax
    import jax.numpy as jnp

    def f(t, x, args):
        K, omega, N = args
        theta = x
        # phase_diff[i, j] = theta_j - theta_i + alpha
        phase_diff = theta[None, :] - theta[:, None] + alpha
        coupling = jnp.sum(K * jnp.sin(phase_diff), axis=1) / N
        return omega + coupling

    return jax.jit(f)


def solve_diffrax_kuramoto(
    K: np.ndarray,
    omega: np.ndarray,
    x0: np.ndarray,
    t_span: tuple[float, float],
    t_eval: np.ndarray,
    alpha: float = 0.0,
    rtol: float = 1e-8,
    atol: float = 1e-10,
):
    """Solve the Kuramoto/Sakaguchi-Kuramoto ODE with diffrax (Dopri5,
    adaptive step), returning a numpy array of shape ``(N, len(t_eval))``.
    """
    import jax.numpy as jnp
    import diffrax

    N = len(omega)
    f = kuramoto_rhs_jax(alpha)
    term = diffrax.ODETerm(lambda t, x, args: f(t, x, args))
    solver = diffrax.Dopri5()
    stepsize_controller = diffrax.PIDController(rtol=rtol, atol=atol)
    saveat = diffrax.SaveAt(ts=jnp.asarray(t_eval))

    sol = diffrax.diffeqsolve(
        term,
        solver,
        t0=t_span[0],
        t1=t_span[1],
        dt0=None,
        y0=jnp.asarray(x0),
        args=(jnp.asarray(K), jnp.asarray(omega), N),
        saveat=saveat,
        stepsize_controller=stepsize_controller,
        max_steps=10_000_000,
    )
    return np.asarray(sol.ys).T
