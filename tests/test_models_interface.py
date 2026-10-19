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


def test_stuart_landau_coupling_is_normalized_by_N():
    """Deliberate, documented convention difference from KuramotoModel:
    Stuart-Landau's diffusive coupling IS divided by N (standard diffusive-
    coupling normalization for amplitude-phase oscillator networks), unlike
    Kuramoto's absolute per-edge K_ij (see
    test_kuramoto_general_coupling_not_normalized_by_N and the scale-
    convention note in StuartLandauModel's docstring). Regression test
    locking in this decision so it is not "fixed" by accident later."""
    rng_K = np.array([[0.0, 1.0, 1.0], [1.0, 0.0, 1.0], [1.0, 1.0, 0.0]])
    omega = np.zeros(3)
    x = np.array([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])  # z0=1, z1=z2=0

    model = StuartLandauModel(lam=1.0, mu=0.6)
    f = model.rhs_numpy(x, rng_K, omega, N=3)

    # Closed form for oscillator 0 (re component): dz0/dt real part =
    # (lam - |z0|^2)*re0 + (mu/N) * sum_j K_0j (re_j - re_0), omega=0.
    local_re0 = (model.lam - 1.0) * 1.0
    coupling_re0 = (model.mu / 3) * ((0.0 - 1.0) + (0.0 - 1.0))  # j=1,2 both re_j=0, re_0=1
    assert f[0] == pytest.approx(local_re0 + coupling_re0, abs=1e-12)


def test_stuart_landau_energy_always_undefined():
    model = StuartLandauModel(lam=1.0, mu=0.5)
    K_sym = np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], dtype=float)
    with pytest.raises(ValueError):
        model.validate_params(K_sym, require_energy=True)


def test_kuramoto_alpha_sign_convention_matches_thesis():
    """Sakaguchi-Kuramoto phase lag must enter as
    sin(theta_j - theta_i - alpha) (actividad_1_1.tex convention), not
    sin(theta_j - theta_i + alpha). Regression test for the sign fix."""
    N = 2
    x = ca.SX.sym("x", N)
    K = ca.SX.sym("K", N, N)
    omega = ca.SX.sym("omega", N)

    alpha = 0.4
    model = KuramotoModel(alpha=alpha)
    f = ca.Function("f", [x, K, omega], [model.build_vector_field(x, K, omega, N)])

    Kn = np.array([[0.0, 1.0], [1.0, 0.0]])
    xn = np.array([0.0, 0.0])
    on = np.array([0.0, 0.0])

    got = np.asarray(f(xn, Kn, on)).ravel()
    # theta_i = theta_j = 0 here, so coupling[0] = sin(0 - 0 - alpha) = -sin(alpha).
    expected = np.array([-np.sin(alpha), -np.sin(alpha)])
    np.testing.assert_allclose(got, expected, atol=1e-12)


def test_kuramoto_general_coupling_not_normalized_by_N():
    """K_ij is an absolute per-edge coupling strength: the general
    (non-mean-field) coupling term must NOT divide by N (actividad_1_1.tex,
    eq:kuramoto_general). Regression test for the normalization fix."""
    N = 4
    x = ca.SX.sym("x", N)
    K = ca.SX.sym("K", N, N)
    omega = ca.SX.sym("omega", N)

    model = KuramotoModel(alpha=0.0)
    f = ca.Function("f", [x, K, omega], [model.build_vector_field(x, K, omega, N)])

    # Oscillator 0 coupled to all others with K_ij=1; all phases equal to 0
    # except oscillator 0 at pi/2, so sin(theta_j - theta_0) = sin(-pi/2) = -1
    # for each of the 3 neighbors -> coupling[0] should be exactly -3, not -3/N.
    Kn = np.zeros((N, N))
    Kn[0, 1:] = 1.0
    Kn[1:, 0] = 1.0
    xn = np.array([np.pi / 2, 0.0, 0.0, 0.0])
    on = np.zeros(N)

    got = np.asarray(f(xn, Kn, on)).ravel()
    assert got[0] == pytest.approx(-3.0)
