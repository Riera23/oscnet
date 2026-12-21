import numpy as np

from oscnet import OscillatorNetwork, StuartLandauModel


def test_state_dim_is_2N():
    model = StuartLandauModel(lam=1.0, mu=0.5)
    assert model.state_dim(5) == 10


def test_unpack_roundtrip_recovers_r_and_phi():
    N = 4
    model = StuartLandauModel(lam=1.0, mu=0.5)
    rng = np.random.default_rng(0)
    r = rng.uniform(0.1, 2.0, N)
    phi = rng.uniform(-np.pi, np.pi, N)
    re = r * np.cos(phi)
    im = r * np.sin(phi)
    x = np.concatenate([re, im]).reshape(-1, 1)  # single time point, shape (2N, 1)

    out = model.unpack(x, N)
    np.testing.assert_allclose(out["r"][:, 0], r, atol=1e-10)
    np.testing.assert_allclose(np.angle(np.exp(1j * out["phi"][:, 0])), np.angle(np.exp(1j * phi)), atol=1e-10)


def test_stuart_landau_solve_produces_2N_dim_trajectory():
    N = 3
    model = StuartLandauModel(lam=1.0, mu=0.3)
    omega = np.array([1.0, 1.1, 0.9])
    net = OscillatorNetwork.all_to_all(N, K=1.0, omega=omega, model=model)
    rng = np.random.default_rng(1)
    x0 = rng.normal(scale=0.5, size=2 * N)

    res = net.solve(x0, (0, 5), method="casadi")
    assert res.x.shape[0] == 2 * N

    obs = res.unpack()
    assert obs["r"].shape == (N, res.x.shape[1])
    assert obs["theta"].shape == (N, res.x.shape[1])
