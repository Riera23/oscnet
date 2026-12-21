"""``OscillatorNetwork``: N, coupling matrix, natural frequencies, model, topology.

Design note: ``K`` is **dense internally**. It may be supplied as a dense
ndarray, a ``scipy.sparse`` matrix, or a ``networkx.Graph``, but it is
densified here before use. This used to be a harder scalability limit when
``solve()``'s default path built a CasADi symbolic graph from ``K``
(``O(N^2)`` *construction* cost, dominating wall time well before the
integration itself at N in the low hundreds) -- with the default path now a
closed-form numpy RHS (see ``core.integrators``), a dense ``K`` is only an
``O(N^2)`` memory/compute cost per RHS evaluation, which numpy handles
comfortably into the low thousands. A genuinely sparse-aware RHS (summing
only over an edge list, skipping the zero entries) would still scale
better for very large, very sparse networks, but is not implemented here;
densifying remains correct for every topology this library actually
exercises in practice.

Clamped units are supported (``OscillatorNetwork.solve_clamped``, see
``core.models.OscillatorModel.clamped_state_indices`` and
``core.integrators.build_clamped_rhs``/``get_rhs_numpy_clamped``): a
clamped oscillator is still a node in ``K``/``omega``, just excluded from
the integrated state.
"""

from __future__ import annotations

from typing import Any, Callable

import numpy as np

from .models import OscillatorModel

try:
    import scipy.sparse as sp
except ImportError:  # pragma: no cover - scipy is a core dependency
    sp = None

try:
    import networkx as nx
except ImportError:  # pragma: no cover - optional dependency
    nx = None


def _densify(K: Any, N: int) -> np.ndarray:
    """Convert dense ndarray / scipy.sparse / networkx.Graph to a dense
    (N, N) float ndarray. See module docstring for the scope rationale."""
    if nx is not None and isinstance(K, nx.Graph):
        K = nx.to_numpy_array(K, weight="weight", dtype=float)
    elif sp is not None and sp.issparse(K):
        K = np.asarray(K.todense(), dtype=float)
    else:
        K = np.asarray(K, dtype=float)
    if K.shape != (N, N):
        raise ValueError(f"K must have shape ({N}, {N}), got {K.shape}")
    return K


class OscillatorNetwork:
    """A network of ``N`` coupled oscillators governed by ``model``.

    Parameters
    ----------
    N : int
        Number of oscillators.
    K : ndarray | scipy.sparse matrix | networkx.Graph
        Coupling matrix (or graph with a ``"weight"`` edge attribute),
        densified internally -- see module docstring.
    omega : ndarray
        Natural frequencies, shape ``(N,)``.
    model : OscillatorModel
        Model instance (``KuramotoModel`` or ``StuartLandauModel``).
    topology : str, optional
        Metadata tag describing how ``K`` was constructed
        (``"all-to-all"``, ``"ring"``, ``"random"``, ``"er"``, ``"custom"``).
        Purely informational -- does not affect the dynamics.
    """

    def __init__(
        self,
        N: int,
        K: Any,
        omega: np.ndarray,
        model: OscillatorModel,
        topology: str | None = None,
    ):
        if int(N) <= 0:
            raise ValueError(f"N must be a positive integer, got {N!r}")
        self.N = int(N)
        self.K = _densify(K, self.N)
        omega_arr = np.asarray(omega, dtype=float)
        if omega_arr.size != self.N:
            raise ValueError(
                f"omega must have {self.N} elements (one per oscillator), "
                f"got shape {omega_arr.shape}"
            )
        self.omega = omega_arr.reshape(self.N)
        self.model = model
        self.topology = topology or "custom"

    def is_symmetric(self, atol: float = 1e-12) -> bool:
        return bool(np.allclose(self.K, self.K.T, atol=atol))

    # ------------------------------------------------------------------
    # Topology constructors
    # ------------------------------------------------------------------

    @classmethod
    def all_to_all(
        cls,
        N: int,
        K: float,
        omega: np.ndarray,
        model: OscillatorModel,
    ) -> "OscillatorNetwork":
        """All-to-all network with uniform coupling strength ``K`` (K_ij=K
        for i != j, 0 on the diagonal)."""
        Kmat = K * (np.ones((N, N)) - np.eye(N))
        return cls(N, Kmat, omega, model, topology="all-to-all")

    @classmethod
    def ring(
        cls,
        N: int,
        k_neighbors: int,
        K: float,
        omega: np.ndarray,
        model: OscillatorModel,
        seed: int | None = 0,
    ) -> "OscillatorNetwork":
        """Ring lattice: each oscillator coupled to its ``k_neighbors``
        nearest neighbors on each side (a la Watts-Strogatz base lattice),
        with uniform coupling strength ``K``.

        ``p=0.0`` (no rewiring) makes the resulting topology deterministic
        given ``N``/``k_neighbors``; ``seed`` is exposed for parity with
        ``erdos_renyi`` and future ``p > 0`` use, and defaults to ``0`` to
        keep prior call sites reproducible without changes.
        """
        if nx is None:
            raise ImportError("networkx is required for OscillatorNetwork.ring")
        graph = nx.watts_strogatz_graph(N, 2 * k_neighbors, p=0.0, seed=seed)
        Kmat = K * nx.to_numpy_array(graph, dtype=float)
        return cls(N, Kmat, omega, model, topology="ring")

    @classmethod
    def erdos_renyi(
        cls,
        N: int,
        p: float,
        K: float,
        omega: np.ndarray,
        model: OscillatorModel,
        seed: int | None = None,
    ) -> "OscillatorNetwork":
        """Erdos-Renyi random graph G(N, p) with uniform coupling strength
        ``K`` on existing edges. ``seed`` makes the random topology
        reproducible.
        """
        if nx is None:
            raise ImportError("networkx is required for OscillatorNetwork.erdos_renyi")
        graph = nx.erdos_renyi_graph(N, p, seed=seed)
        Kmat = K * nx.to_numpy_array(graph, dtype=float)
        return cls(N, Kmat, omega, model, topology="er")

    @classmethod
    def from_networkx(
        cls,
        graph: "nx.Graph",
        omega: np.ndarray,
        model: OscillatorModel,
        weight_attr: str = "weight",
        default_weight: float = 1.0,
    ) -> "OscillatorNetwork":
        """Build a network from an arbitrary ``networkx.Graph``. Edge
        weights are read from ``weight_attr`` (defaulting to
        ``default_weight`` when absent); disconnected pairs get K_ij=0.
        """
        if nx is None:
            raise ImportError("networkx is required for OscillatorNetwork.from_networkx")
        N = graph.number_of_nodes()
        nodes = list(graph.nodes())
        index = {n: i for i, n in enumerate(nodes)}
        Kmat = np.zeros((N, N))
        for u, v, data in graph.edges(data=True):
            w = data.get(weight_attr, default_weight)
            i, j = index[u], index[v]
            Kmat[i, j] = w
            Kmat[j, i] = w
        return cls(N, Kmat, omega, model, topology="custom")

    # ------------------------------------------------------------------
    # Simulation
    # ------------------------------------------------------------------

    def solve(
        self,
        x0: np.ndarray,
        t_span: tuple[float, float],
        t_eval: np.ndarray | None = None,
        method: str = "scipy",
        scipy_method: str = "RK45",
        rtol: float = 1e-8,
        atol: float = 1e-10,
    ):
        """Integrate the network's dynamics from ``x0`` over ``t_span``.

        Parameters
        ----------
        x0 : ndarray
            Initial state, shape ``(model.state_dim(N),)``.
        t_span : (t0, tf)
        t_eval : ndarray, optional
            Output times to sample; if None, the solver's own grid is used
            for scipy, and a default 200-point grid for CasADi.
        method : {"scipy", "casadi"}
            Integrator backend. ``"scipy"`` (default) is the recommended
            path: adaptive integration of the model's native numpy RHS, no
            symbolic construction. ``"casadi"`` evaluates the same dynamics
            through a CasADi-built symbolic expression and is kept only as
            an independent cross-check (see ``core.integrators`` module
            docstring), not as a faster or more accurate alternative.
        scipy_method : str
            scipy.integrate.solve_ivp method, only used when method="scipy".
        rtol, atol : float
            Adaptive-step tolerances.

        Returns
        -------
        SolveResult
        """
        if method not in ("casadi", "scipy"):
            raise ValueError(f"method must be 'casadi' or 'scipy', got {method!r}")
        t0, tf = t_span
        if not tf > t0:
            raise ValueError(f"t_span=(t0, tf) must satisfy tf > t0, got {t_span!r}")
        x0_arr = np.asarray(x0, dtype=float)
        expected_dim = self.model.state_dim(self.N)
        if x0_arr.size != expected_dim:
            raise ValueError(
                f"x0 must have {expected_dim} elements for this model/N, "
                f"got shape {x0_arr.shape}"
            )

        from . import integrators  # local import to avoid a cycle at module load

        return integrators.solve(
            self,
            x0,
            t_span,
            t_eval=t_eval,
            method=method,
            scipy_method=scipy_method,
            rtol=rtol,
            atol=atol,
        )

    def solve_clamped(
        self,
        x0_free: np.ndarray,
        clamped_mask: np.ndarray,
        x_clamped: np.ndarray,
        t_span: tuple[float, float],
        t_eval: np.ndarray | None = None,
        scipy_method: str = "RK45",
        rtol: float = 1e-8,
        atol: float = 1e-10,
    ):
        """Integrate with a subset of oscillators clamped (phase held fixed
        at ``x_clamped`` rather than integrated) -- see
        ``core.integrators.solve_scipy_clamped`` and
        ``OscillatorModel.clamped_state_indices``. ``x0_free`` is the
        initial state of the free oscillators only; the returned
        ``SolveResult`` carries the reconstructed full-``N`` trajectory, so
        ``.unpack()`` behaves exactly as for an unclamped solve.
        """
        t0, tf = t_span
        if not tf > t0:
            raise ValueError(f"t_span=(t0, tf) must satisfy tf > t0, got {t_span!r}")

        from . import integrators

        return integrators.solve_scipy_clamped(
            self, x0_free, clamped_mask, x_clamped, t_span,
            t_eval=t_eval, scipy_method=scipy_method, rtol=rtol, atol=atol,
        )
