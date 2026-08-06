import casadi as ca
import numpy as np
import pytest

from oscnet import KuramotoModel, StuartLandauModel


def test_kuramoto_state_dim():
    model = KuramotoModel(alpha=0.0)
    assert model.state_dim(7) == 7


def test_kuramoto_alpha_zero_and_nonzero_share_class():
    """Sakaguchi-Kuramoto (alpha != 0) is the same class as Kuramoto,
    parameterized by alpha -- not a separate model (report decision #2)."""
    N = 3
    x = ca.SX.sym("x", N)
    K = ca.SX.sym("K", N, N)
    omega = ca.SX.sym("omega", N)

    m0 = KuramotoModel(alpha=0.0)
    m_alpha = KuramotoModel(alpha=0.3)
    assert isinstance(m0, KuramotoModel) and isinstance(m_alpha, KuramotoModel)

    f0 = ca.Function("f0", [x, K, omega], [m0.build_vector_field(x, K, omega, N)])
    fa = ca.Function("fa", [x, K, omega], [m_alpha.build_vector_field(x, K, omega, N)])

    Kn = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    xn = np.array([0.1, 0.5, 1.2])
    on = np.array([0.0, 0.0, 0.0])
    # Different alpha must give different dynamics for a generic state.
    assert not np.allclose(np.asarray(f0(xn, Kn, on)), np.asarray(fa(xn, Kn, on)))


def test_kuramoto_energy_defined_only_for_alpha_zero():
    N = 3
    x = ca.SX.sym("x", N)
    K = ca.SX.sym("K", N, N)

    m0 = KuramotoModel(alpha=0.0)
    m_alpha = KuramotoModel(alpha=0.3)
    assert m0.energy(x, K, N) is not None
    assert m_alpha.energy(x, K, N) is None


def test_validate_params_raises_on_asymmetric_K_when_energy_required():
    model = KuramotoModel(alpha=0.0)
    K_asym = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], dtype=float)
    with pytest.raises(ValueError):
        model.validate_params(K_asym, require_energy=True)

    K_sym = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    model.validate_params(K_sym, require_energy=True)  # should not raise


def test_validate_params_raises_on_nonzero_alpha_when_energy_required():
    model = KuramotoModel(alpha=0.3)
    K_sym = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    with pytest.raises(ValueError):
        model.validate_params(K_sym, require_energy=True)


def test_stuart_landau_energy_always_undefined():
    model = StuartLandauModel(lam=1.0, mu=0.5)
    K_sym = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    with pytest.raises(ValueError):
        model.validate_params(K_sym, require_energy=True)
