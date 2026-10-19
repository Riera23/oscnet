"""Symbolic (CasADi) definitions of coupled-oscillator models.

Design notes:

- A single abstract interface (:class:`OscillatorModel`) is shared by
  phase-only models (Kuramoto / Sakaguchi-Kuramoto) and the amplitude-phase
  Stuart-Landau model, so that ``core.integrators`` and ``observables.*`` can
  stay model-agnostic: they only need ``state_dim``, ``build_vector_field``
  and ``unpack``.
- Kuramoto and Sakaguchi-Kuramoto are **one class** (``KuramotoModel``)
  parameterized by the phase-lag ``alpha``: they share the same state space
  and Jacobian structure, and forking a second class for a one-parameter
  difference would only duplicate code.
- CasADi has no native complex dtype, so Stuart-Landau's complex state
  ``z_i in C`` is represented as a real vector of length ``2N``:
  ``x = [Re(z_1..z_N), Im(z_1..z_N)]`` (concatenated blocks, not
  interleaved -- this keeps the coupling term a plain block matmul instead
  of requiring interleaved slicing).
- ``energy()`` (the gradient-flow potential ``E`` with ``dtheta/dt = -grad E
  + omega``) is only mathematically defined for phase models with
  ``alpha == 0`` and symmetric ``K``. Callers must not silently assume it
  exists; ``energy()`` returns ``None`` when the preconditions do not hold,
  and ``validate_params`` raises if asked to enforce them.

Clamped oscillators: a "clamped" unit (an input held at an externally
supplied phase, a grounded reference, or a training target during a nudge
phase) is not a separate concept from a free oscillator -- it is the same
``K``/``omega`` system with some rows/columns, and simply not integrated.
``build_vector_field`` always returns the dynamics for the *full* N-node
system (free and clamped alike); ``OscillatorModel.clamped_state_indices``
below maps a boolean per-oscillator mask to the indices of the state vector
that a clamped run should treat as externally supplied rather than
integrated (see ``core.integrators.build_clamped_rhs``, which does the
actual splitting). A model only needs to override
``clamped_state_indices`` if its state is not a simple concatenation of
per-oscillator blocks of uniform width (the default here already covers
both ``KuramotoModel`` and ``StuartLandauModel``).
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import casadi as ca
import numpy as np


def edges_from_dense_K(K: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Nonzero-edge list ``(edge_i, edge_j, edge_w)`` of a dense coupling
    matrix ``K``, listing both directions of every edge (matching ``K``'s
    symmetric convention) -- the input format
    ``OscillatorModel.rhs_numpy_batched_sparse`` expects. Intended to be
    computed once per fixed topology and reused across repeated relaxations
    of the same network, not rebuilt on every RHS evaluation.
    """
    edge_i, edge_j = np.nonzero(K)
    edge_w = K[edge_i, edge_j]
    return edge_i, edge_j, edge_w


def edge_scatter_matrix(edge_i: np.ndarray, N: int):
    """Sparse ``(N, E)`` matrix scattering per-edge contributions to their
    target oscillator (``scatter[i, e] = 1`` iff ``edge_i[e] == i``), used
    by ``OscillatorModel.rhs_numpy_batched_sparse``. Depends only on
    ``edge_i``/``N`` (not on edge weights or the current state), so it
    should be built once per fixed topology and reused across every
    relaxation step, not rebuilt per RHS evaluation.
    """
    import scipy.sparse as sp

    E = len(edge_i)
    return sp.csr_matrix((np.ones(E), (edge_i, np.arange(E))), shape=(N, E))


class OscillatorModel(ABC):
    """Common interface for coupled-oscillator vector fields.

    Subclasses build a CasADi symbolic expression for the right-hand side
    of the ODE ``dx/dt = f(x; K, omega)`` for a network of ``N`` oscillators,
    declaratively parameterized by ``N`` (i.e. the same symbolic graph shape
    is reused for any ``K``/``omega`` of matching size -- no per-instance
    retracing).
    """

    @abstractmethod
    def state_dim(self, N: int) -> int:
        """Dimension of the state vector ``x`` for a network of size N."""

    @abstractmethod
    def build_vector_field(
        self, x: ca.SX, K: ca.SX, omega: ca.SX, N: int
    ) -> ca.SX:
        """Symbolic RHS ``f(x, K, omega)`` of ``dx/dt = f(x, K, omega)``.

        Parameters
        ----------
        x : casadi.SX
            Symbolic state vector, shape ``(state_dim(N), 1)``.
        K : casadi.SX
            Symbolic dense coupling matrix, shape ``(N, N)``.
        omega : casadi.SX
            Symbolic natural-frequency vector, shape ``(N, 1)``.
        N : int
            Number of oscillators.

        Returns
        -------
        casadi.SX
            Symbolic vector field, shape ``(state_dim(N), 1)``.
        """

    @abstractmethod
    def rhs_numpy(self, x: np.ndarray, K: np.ndarray, omega: np.ndarray, N: int) -> np.ndarray:
        """Pure-numpy evaluation of the same vector field as
        ``build_vector_field`` (closed-form, not a symbolic substitution of
        it). This is the primary path used by ``core.integrators.solve()``
        -- see that module for why a single native-numpy implementation,
        not a CasADi-evaluated one, is the default integration backend.
        ``build_vector_field`` and ``rhs_numpy`` must agree exactly (see
        ``tests/test_models_interface.py``'s cross-check); CasADi's
        symbolic form is kept only for the handful of call sites that need
        exact algorithmic differentiation (``core.step_analysis``,
        ``observables.energy``).
        """

    @abstractmethod
    def rhs_numpy_batched(self, x: np.ndarray, K: np.ndarray, omega: np.ndarray, N: int) -> np.ndarray:
        """Batched counterpart of ``rhs_numpy``: ``x`` has shape
        ``(B, state_dim(N))`` (B independent states sharing the same
        ``K``/``omega``), returns the same shape. Used by workloads that run
        many short relaxations of the same network concurrently (e.g.
        Equilibrium Propagation over a minibatch, see
        ``experiments.general_ep``), where vectorizing over the batch
        dimension matters more than per-sample adaptive stepping -- hence
        fixed-step integration (``core.integrators.rk4_step``) rather than
        ``solve()``. Must agree with ``rhs_numpy`` at ``B=1`` (see
        ``tests/test_models_interface.py``).
        """

    @abstractmethod
    def unpack(self, traj: np.ndarray, N: int) -> dict[str, np.ndarray]:
        """Convert a raw ``(state_dim(N), T)`` trajectory into physical
        observables (at minimum a ``"theta"`` phase array of shape
        ``(N, T)``, used by ``observables.order_parameter``/``synchrony``).
        """

    def energy(self, x: ca.SX, K: ca.SX, N: int) -> ca.SX | None:
        """Symbolic gradient-flow energy ``E(x)``, or ``None`` if undefined
        for this model (default: undefined; overridden by models where it
        makes sense).
        """
        return None

    def validate_params(
        self, K: np.ndarray, alpha: float | None = None, *, require_energy: bool = False
    ) -> None:
        """Raise ``ValueError`` if ``require_energy`` is set but the energy
        formulation's preconditions (``alpha == 0``, symmetric ``K``) do not
        hold. Checked eagerly at construction time rather than silently
        returning wrong gradients later.
        """
        if not require_energy:
            return
        if alpha is not None and alpha != 0.0:
            raise ValueError(
                "energy() is only defined for alpha == 0 (symmetric phase "
                f"gradient flow); got alpha={alpha!r}."
            )
        if not np.allclose(K, K.T):
            raise ValueError(
                "energy() is only defined for symmetric K_ij; the supplied "
                "coupling matrix is not symmetric."
            )

    def clamped_state_indices(self, N: int, clamped_mask: np.ndarray) -> np.ndarray:
        """State-vector indices held externally fixed for a given
        per-oscillator ``clamped_mask`` (boolean, shape ``(N,)``).

        Default implementation assumes the state is a concatenation of
        ``state_dim(N) // N`` blocks of width ``N`` in oscillator order
        (true for both ``KuramotoModel``, one block, and
        ``StuartLandauModel``, two blocks: Re/Im) -- a clamped oscillator
        ``i`` fixes index ``i`` in every block. Override only if a model's
        state layout does not fit this pattern.
        """
        clamped_mask = np.asarray(clamped_mask, dtype=bool)
        if clamped_mask.shape != (N,):
            raise ValueError(f"clamped_mask must have shape ({N},), got {clamped_mask.shape}")
        state_dim = self.state_dim(N)
        if state_dim % N != 0:
            raise ValueError(
                f"default clamped_state_indices assumes state_dim(N) is a "
                f"multiple of N; got state_dim={state_dim}, N={N}. Override "
                f"clamped_state_indices for this model."
            )
        n_blocks = state_dim // N
        local_idx = np.nonzero(clamped_mask)[0]
        return np.concatenate([local_idx + b * N for b in range(n_blocks)]).astype(int)


class KuramotoModel(OscillatorModel):
    """Kuramoto / Sakaguchi-Kuramoto phase model.

        dtheta_i/dt = omega_i + sum_j K_ij * sin(theta_j - theta_i - alpha)

    ``K_ij`` is the *absolute* per-edge coupling strength (not mean-field
    normalized): unlike the classical all-to-all Kuramoto model, this general
    form does not divide by ``N``, so ``K_ij`` has the same effective weight
    regardless of network size or topology. Callers who want the classical
    mean-field scaling for an all-to-all network should pre-divide ``K`` by
    ``N`` themselves.

    ``alpha == 0`` recovers the standard Kuramoto model; ``alpha != 0`` is
    the Sakaguchi-Kuramoto generalization (phase lag ``-alpha``). Both share
    this single class since they have identical state space and Jacobian
    structure -- alpha is just another parameter, not a different model.
    """

    def __init__(self, alpha: float = 0.0):
        self.alpha = float(alpha)

    def state_dim(self, N: int) -> int:
        return N

    def build_vector_field(self, x: ca.SX, K: ca.SX, omega: ca.SX, N: int) -> ca.SX:
        theta = x
        # phase_diff[i, j] = theta_j - theta_i (-alpha), as an (N, N) matrix.
        theta_i = ca.repmat(theta, 1, N)      # theta_i[i, j] = theta[i], constant along j
        theta_j = ca.repmat(theta.T, N, 1)    # theta_j[i, j] = theta[j], constant along i
        phase_diff = theta_j - theta_i - self.alpha
        coupling = ca.sum2(K * ca.sin(phase_diff))
        return omega + coupling

    def rhs_numpy(self, x: np.ndarray, K: np.ndarray, omega: np.ndarray, N: int) -> np.ndarray:
        theta = x
        # diff[i, j] = theta_j - theta_i - alpha, matching build_vector_field.
        diff = theta[None, :] - theta[:, None] - self.alpha
        return omega + np.sum(K * np.sin(diff), axis=1)

    def rhs_numpy_batched(self, x: np.ndarray, K: np.ndarray, omega: np.ndarray, N: int) -> np.ndarray:
        theta = x  # (B, N)
        diff = theta[:, None, :] - theta[:, :, None] - self.alpha  # (B, N, N), [b,i,j]=theta_j-theta_i-alpha
        coupling = np.einsum("ij,bij->bi", K, np.sin(diff))
        return omega[None, :] + coupling

    def rhs_numpy_batched_sparse(
        self,
        x: np.ndarray,
        edge_i: np.ndarray,
        edge_j: np.ndarray,
        edge_w: np.ndarray,
        omega: np.ndarray,
        N: int,
        scatter=None,
    ) -> np.ndarray:
        """Batched RHS exploiting a known-nonzero edge list of ``K``
        directly, instead of ``rhs_numpy_batched``'s dense ``(B, N, N)``
        coupling tensor. For a mostly-zero ``K`` (e.g. a tripartite
        architecture with a handful of blocks inside a much larger
        augmented network -- see ``experiments.general_ep``), building that
        dense tensor wastes most of its entries on zero blocks; this method
        sums only over the given edges, at a cost of ``O(B*E)`` instead of
        ``O(B*N^2)``.

        ``edge_i``/``edge_j``/``edge_w`` (each length ``E``) must list
        *both* directions of every undirected edge (``(i,j,K_ij)`` and
        ``(j,i,K_ji)``), matching ``K``'s symmetric convention -- see
        ``edges_from_dense_K`` to build them from a dense ``K`` once.

        ``scatter`` is the sparse ``(N, E)`` edge-to-oscillator scatter
        matrix built from ``edge_i`` (see ``edge_scatter_matrix``); it
        depends only on ``edge_i``/``N``, not on the current state, so a
        caller running many relaxations of the same (fixed-topology)
        network should build it once with ``edge_scatter_matrix`` and pass
        it in on every call, instead of leaving this method to rebuild it
        every time (the default, ``None``, rebuilds it -- correct but
        wasteful in a hot loop).

        Must agree exactly with ``rhs_numpy_batched`` for the same (dense)
        ``K`` -- see ``tests/test_models_interface.py``.
        """
        if scatter is None:
            scatter = edge_scatter_matrix(edge_i, N)

        theta = x  # (B, N)
        diff = theta[:, edge_j] - theta[:, edge_i] - self.alpha  # (B, E)
        contrib = edge_w[None, :] * np.sin(diff)  # (B, E)
        # scatter[i, e] = 1 if edge e targets oscillator i -- summing
        # contrib over e per row of `scatter` is exactly sum_j K_ij sin(...).
        coupling = (scatter @ contrib.T).T  # (B, N)
        return omega[None, :] + np.asarray(coupling)

    def unpack(self, traj: np.ndarray, N: int) -> dict[str, np.ndarray]:
        return {"theta": traj}

    def energy(self, x: ca.SX, K: ca.SX, N: int) -> ca.SX | None:
        if self.alpha != 0.0:
            return None
        theta = x
        theta_i = ca.repmat(theta, 1, N)
        theta_j = ca.repmat(theta.T, N, 1)
        phase_diff = theta_j - theta_i
        return -ca.sum1(ca.sum2(K * ca.cos(phase_diff))) / 2

    def validate_params(
        self, K: np.ndarray, alpha: float | None = None, *, require_energy: bool = False
    ) -> None:
        super().validate_params(K, self.alpha if alpha is None else alpha, require_energy=require_energy)


class StuartLandauModel(OscillatorModel):
    """Stuart-Landau amplitude-phase oscillator network.

        dz_i/dt = (lam + i*omega_i - |z_i|^2) * z_i + (mu/N) * sum_j (z_j - z_i)

    with z_i in C. Reduces to Kuramoto via z_i = sqrt(lam) * exp(i theta_i)
    with K = |mu| * sqrt(lam), alpha = -arg(mu), in the lam -> infinity limit
    (fast amplitude relaxation onto the limit cycle).

    NOTE on scale convention: this model's diffusive coupling divides by
    ``N`` (``mu/N``), unlike ``KuramotoModel``'s absolute per-edge ``K_ij``
    (no ``1/N``, see that class's docstring) -- the two models do not share
    a coupling-scale convention today, so a ``K``/``mu`` tuned for one does
    not carry over to the other without rescaling. Not yet unified; treat
    deliberately, not by accident, until it is.

    State representation: CasADi has no complex dtype, so the state is the
    real vector ``x = [Re(z_1..z_N), Im(z_1..z_N)]`` (length 2N, blocks not
    interleaved).
    """

    def __init__(self, lam: float, mu: float):
        self.lam = float(lam)
        self.mu = float(mu)

    def state_dim(self, N: int) -> int:
        return 2 * N

    def build_vector_field(self, x: ca.SX, K: ca.SX, omega: ca.SX, N: int) -> ca.SX:
        re = x[:N]
        im = x[N:]
        r2 = re * re + im * im  # |z_i|^2, elementwise

        # Local Stuart-Landau term: (lam - |z_i|^2) * z_i + i * omega_i * z_i
        local_re = (self.lam - r2) * re - omega * im
        local_im = (self.lam - r2) * im + omega * re

        # Diffusive coupling (mu/N) * sum_j K_ij (z_j - z_i).
        # diff[i, j] = z_j - z_i; K plays the role of an (optionally
        # weighted) adjacency mask -- unweighted networks use K_ij in {0,1}.
        re_i = ca.repmat(re, 1, N)     # re_i[i, j] = re[i]
        im_i = ca.repmat(im, 1, N)
        re_j = ca.repmat(re.T, N, 1)   # re_j[i, j] = re[j]
        im_j = ca.repmat(im.T, N, 1)
        diff_re = re_j - re_i
        diff_im = im_j - im_i
        coupling_re = (self.mu / N) * ca.sum2(K * diff_re)
        coupling_im = (self.mu / N) * ca.sum2(K * diff_im)

        dre = local_re + coupling_re
        dim = local_im + coupling_im
        return ca.vertcat(dre, dim)

    def rhs_numpy(self, x: np.ndarray, K: np.ndarray, omega: np.ndarray, N: int) -> np.ndarray:
        re = x[:N]
        im = x[N:]
        r2 = re * re + im * im

        local_re = (self.lam - r2) * re - omega * im
        local_im = (self.lam - r2) * im + omega * re

        diff_re = re[None, :] - re[:, None]
        diff_im = im[None, :] - im[:, None]
        coupling_re = (self.mu / N) * np.sum(K * diff_re, axis=1)
        coupling_im = (self.mu / N) * np.sum(K * diff_im, axis=1)

        return np.concatenate([local_re + coupling_re, local_im + coupling_im])

    def rhs_numpy_batched(self, x: np.ndarray, K: np.ndarray, omega: np.ndarray, N: int) -> np.ndarray:
        re = x[:, :N]
        im = x[:, N:]
        r2 = re * re + im * im

        local_re = (self.lam - r2) * re - omega[None, :] * im
        local_im = (self.lam - r2) * im + omega[None, :] * re

        diff_re = re[:, None, :] - re[:, :, None]
        diff_im = im[:, None, :] - im[:, :, None]
        coupling_re = (self.mu / N) * np.einsum("ij,bij->bi", K, diff_re)
        coupling_im = (self.mu / N) * np.einsum("ij,bij->bi", K, diff_im)

        return np.concatenate([local_re + coupling_re, local_im + coupling_im], axis=1)

    def unpack(self, traj: np.ndarray, N: int) -> dict[str, np.ndarray]:
        re = traj[:N]
        im = traj[N:]
        z = re + 1j * im
        r = np.abs(z)
        phi = np.angle(z)
        return {"z": z, "r": r, "theta": phi, "phi": phi}

    def energy(self, x: ca.SX, K: ca.SX, N: int) -> ca.SX | None:
        # Not a symmetric-K phase-gradient-flow model in this parameterization.
        return None

    def validate_params(
        self, K: np.ndarray, alpha: float | None = None, *, require_energy: bool = False
    ) -> None:
        if require_energy:
            raise ValueError(
                "energy() is undefined for StuartLandauModel in this "
                "amplitude-phase parameterization."
            )
