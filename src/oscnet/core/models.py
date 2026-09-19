"""Symbolic (CasADi) definitions of coupled-oscillator models.

Design notes (see the project's technical report, decision #2, for the full
discussion):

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

Extensibility note (see report, decision #9): a future Equilibrium
Propagation implementation (out of scope here, planned as A5.1 in the
project) will need a subset of "clamped" oscillators whose phase is fixed
externally rather than integrated. Nothing here assumes all oscillators are
free -- ``build_vector_field`` takes the full state and parameters as plain
arrays/symbols parameterized by N, so adding a clamped-index mask later is
an additive change, not a rewrite of this module.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import casadi as ca
import numpy as np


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


class KuramotoModel(OscillatorModel):
    """Kuramoto / Sakaguchi-Kuramoto phase model.

        dtheta_i/dt = omega_i + sum_j K_ij * sin(theta_j - theta_i - alpha)

    ``K_ij`` is the *absolute* per-edge coupling strength (not mean-field
    normalized): unlike the classical all-to-all Kuramoto model, this general
    form does not divide by ``N``, so ``K_ij`` has the same effective weight
    regardless of network size or topology (see thesis actividad_1_1,
    eq:kuramoto_general). Callers who want the classical mean-field scaling
    for an all-to-all network should pre-divide ``K`` by ``N`` themselves.

    ``alpha == 0`` recovers the standard Kuramoto model; ``alpha != 0`` is
    the Sakaguchi-Kuramoto generalization (phase lag ``-alpha``, matching the
    thesis convention). Both share this single class since they have
    identical state space and Jacobian structure -- alpha is just another
    parameter, not a different model.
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
