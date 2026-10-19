import casadi as ca
import numpy as np

from oscnet import KuramotoModel, OscillatorNetwork, StuartLandauModel
from oscnet.core.integrators import (
    build_casadi_rhs,
    build_clamped_rhs,
    get_rhs_numpy_batched_clamped,
    get_rhs_numpy_clamped,
)


def test_clamped_state_indices_kuramoto():
    model = KuramotoModel(alpha=0.0)
    mask = np.array([True, False, True, False])
    idx = model.clamped_state_indices(4, mask)
    np.testing.assert_array_equal(np.sort(idx), [0, 2])


def test_clamped_state_indices_stuart_landau_two_blocks():
    model = StuartLandauModel(lam=1.0, mu=0.5)
    mask = np.array([True, False, False])
    idx = model.clamped_state_indices(3, mask)
    # Oscillator 0 clamped -> state indices 0 (Re block) and 3 (Im block, N=3).
    np.testing.assert_array_equal(np.sort(idx), [0, 3])


def test_clamped_rows_stay_constant_kuramoto():
    N = 4
    K = np.ones((N, N)) - np.eye(N)
    omega = np.zeros(N)
    net = OscillatorNetwork(N, K, omega, KuramotoModel(alpha=0.0))

    clamped_mask = np.array([True, True, False, False])
    x_clamped = np.array([0.0, np.pi])
    x0_free = np.array([0.1, -0.1])

    res = net.solve_clamped(
        x0_free, clamped_mask, x_clamped, t_span=(0, 10), t_eval=np.linspace(0, 10, 20)
    )
    theta = res.unpack()["theta"]
    assert np.allclose(theta[0], 0.0)
    assert np.allclose(theta[1], np.pi)
    # Free oscillators must actually evolve (not frozen at their IC).
    assert not np.allclose(theta[2], theta[2, 0])


def test_clamped_equivalent_to_unclamped_free_dynamics():
    """A clamped solve with clamped_mask all False must reproduce the plain
    (unclamped) solve exactly -- clamping nothing is a no-op."""
    N = 3
    K = np.array([[0, 1.0, 0.5], [1.0, 0, 0.8], [0.5, 0.8, 0]])
    omega = np.array([0.1, -0.2, 0.3])
    net = OscillatorNetwork(N, K, omega, KuramotoModel(alpha=0.0))

    x0 = np.array([0.0, 1.0, -0.5])
    t_eval = np.linspace(0, 5, 30)

    ref = net.solve(x0, t_span=(0, 5), t_eval=t_eval, method="scipy")
    clamped = net.solve_clamped(
        x0, np.zeros(N, dtype=bool), np.zeros(0), t_span=(0, 5), t_eval=t_eval
    )
    np.testing.assert_allclose(ref.x, clamped.x, atol=1e-10)


def test_build_clamped_rhs_shapes():
    model = KuramotoModel(alpha=0.0)
    N = 5
    mask = np.array([True, False, False, True, False])
    fn, free_idx, clamped_idx = build_clamped_rhs(model, N, mask)
    assert len(free_idx) == 3
    assert len(clamped_idx) == 2
    assert set(free_idx) | set(clamped_idx) == set(range(N))


def test_numpy_clamped_matches_casadi_clamped_kuramoto():
    """Cross-check: the default numpy clamped RHS (get_rhs_numpy_clamped)
    must agree with the independent CasADi-built clamped RHS
    (build_clamped_rhs) -- see core.integrators module docstring for why
    CasADi is kept only as this kind of cross-validation tool now."""
    N = 5
    rng = np.random.default_rng(7)
    K = rng.uniform(0, 1.5, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = KuramotoModel(alpha=0.2)
    mask = np.array([True, False, False, True, False])

    fn, free_idx, clamped_idx = build_clamped_rhs(model, N, mask)
    x_free = rng.uniform(-np.pi, np.pi, len(free_idx))
    x_clamped = rng.uniform(-np.pi, np.pi, len(clamped_idx))
    K_flat = np.asarray(K, dtype=float).reshape(-1, order="F")
    expected = np.asarray(fn(x_free, x_clamped, K_flat, omega)).ravel()

    f_numpy, free_idx_np, clamped_idx_np = get_rhs_numpy_clamped(model, N, K, omega, mask, x_clamped)
    np.testing.assert_array_equal(free_idx, free_idx_np)
    np.testing.assert_array_equal(clamped_idx, clamped_idx_np)
    got = f_numpy(0.0, x_free)
    np.testing.assert_allclose(got, expected, atol=1e-12)


def test_rhs_numpy_matches_symbolic_kuramoto():
    N = 6
    rng = np.random.default_rng(3)
    K = rng.uniform(-1, 1, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = KuramotoModel(alpha=0.3)

    x = ca.SX.sym("x", N)
    Ksym = ca.SX.sym("K", N, N)
    osym = ca.SX.sym("omega", N)
    f_sym = ca.Function("f", [x, Ksym, osym], [model.build_vector_field(x, Ksym, osym, N)])

    theta = rng.uniform(-np.pi, np.pi, N)
    expected = np.asarray(f_sym(theta, K, omega)).ravel()
    got = model.rhs_numpy(theta, K, omega, N)
    np.testing.assert_allclose(got, expected, atol=1e-12)


def test_rhs_numpy_matches_symbolic_stuart_landau():
    N = 4
    rng = np.random.default_rng(4)
    K = rng.uniform(0, 1, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = StuartLandauModel(lam=1.0, mu=0.5)

    x = ca.SX.sym("x", 2 * N)
    Ksym = ca.SX.sym("K", N, N)
    osym = ca.SX.sym("omega", N)
    f_sym = ca.Function("f", [x, Ksym, osym], [model.build_vector_field(x, Ksym, osym, N)])

    state = rng.normal(scale=0.5, size=2 * N)
    expected = np.asarray(f_sym(state, K, omega)).ravel()
    got = model.rhs_numpy(state, K, omega, N)
    np.testing.assert_allclose(got, expected, atol=1e-12)


def test_rhs_numpy_batched_matches_single_at_B1():
    N = 5
    rng = np.random.default_rng(21)
    K = rng.uniform(-1, 1, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)

    for model in (KuramotoModel(alpha=0.25), StuartLandauModel(lam=1.0, mu=0.5)):
        x = rng.normal(size=model.state_dim(N))
        single = model.rhs_numpy(x, K, omega, N)
        batched = model.rhs_numpy_batched(x[None, :], K, omega, N)
        np.testing.assert_allclose(batched[0], single, atol=1e-12)


def test_batched_clamped_matches_single_clamped():
    N = 5
    rng = np.random.default_rng(22)
    K = rng.uniform(-1, 1, size=(N, N))
    np.fill_diagonal(K, 0.0)
    omega = rng.normal(size=N)
    model = KuramotoModel(alpha=0.0)
    mask = np.array([True, False, False, True, False])

    x_clamped_batch = rng.uniform(-np.pi, np.pi, size=(3, 2))
    f_batched, free_idx, clamped_idx = get_rhs_numpy_batched_clamped(model, N, K, omega, mask, x_clamped_batch)
    x_free_batch = rng.uniform(-np.pi, np.pi, size=(3, 3))
    got = f_batched(x_free_batch)

    for b in range(3):
        f_single, free_idx_s, clamped_idx_s = get_rhs_numpy_clamped(model, N, K, omega, mask, x_clamped_batch[b])
        expected = f_single(0.0, x_free_batch[b])
        np.testing.assert_allclose(got[b], expected, atol=1e-12)


def test_sparse_batched_matches_dense_batched_kuramoto():
    from oscnet.core.models import edges_from_dense_K

    N = 8
    rng = np.random.default_rng(31)
    K = rng.uniform(-1, 1, size=(N, N))
    np.fill_diagonal(K, 0.0)
    K[rng.random((N, N)) < 0.5] = 0.0  # make it genuinely sparse
    K = np.triu(K, 1)
    K = K + K.T
    omega = rng.normal(size=N)
    model = KuramotoModel(alpha=0.2)

    x = rng.uniform(-np.pi, np.pi, size=(6, N))
    dense = model.rhs_numpy_batched(x, K, omega, N)

    edge_i, edge_j, edge_w = edges_from_dense_K(K)
    sparse = model.rhs_numpy_batched_sparse(x, edge_i, edge_j, edge_w, omega, N)

    np.testing.assert_allclose(sparse, dense, atol=1e-12)
