"""The PyTorch relaxation used for training (``experiments.ep_torch``) integrates the same dynamics as
the library's reference model.

Two checks on a 4/1/3 network with an input-output shortcut (the Iris network of the thesis), for the
free phase (beta = 0) and for both nudged phases (beta = +-0.4):

1. Against ``general_ep.relax``, the NumPy RK4 over ``KuramotoModel(alpha=0)``: same integrator and
   step, so the final phases agree to round-off.
2. Against ``scipy.integrate.solve_ivp`` (DOP853, tight tolerances) applied to the vector field
   ``general_ep.rhs``: an independent integrator, so the agreement is limited by the RK4 step error.
"""

from __future__ import annotations

import numpy as np
import pytest
from scipy.integrate import solve_ivp

torch = pytest.importorskip("torch")

from oscnet.experiments import ep_torch as et  # noqa: E402
from oscnet.experiments import general_ep as gep  # noqa: E402

N_IN, N_H, N_OUT = 4, 1, 3
T, STEP = 20.0, 0.05


@pytest.fixture(scope="module")
def caso():
    rng = np.random.default_rng(0)
    P = gep.init_params(N_IN, N_H, N_OUT, seed=0, scale=0.7, use_io=True, use_hh=False, use_oo=False)
    X = rng.uniform(0.0, np.pi, size=(6, N_IN))
    y = rng.integers(0, N_OUT, size=6)
    th0 = rng.uniform(-np.pi, np.pi, size=(6, N_H))
    to0 = rng.uniform(-np.pi, np.pi, size=(6, N_OUT))
    return P, X, y, th0, to0


def _torch(P, X, y, th0, to0, beta):
    Y = gep.target_phase(y, N_OUT)
    W = np.ones_like(Y)
    th, to = et.relax_nudge_t(X, P, N_OUT, th0, to0, Y, W, beta, T, STEP)
    return th.cpu().numpy(), to.cpu().numpy()


@pytest.mark.parametrize("beta", [0.0, 0.4, -0.4])
def test_torch_matches_library_rk4(caso, beta):
    P, X, y, th0, to0 = caso
    th_t, to_t = _torch(P, X, y, th0, to0, beta)
    th_r, to_r = gep.relax(X, P, N_H, N_OUT, t_span=(0.0, T), n_steps=int(round(T / STEP)), beta=beta,
                           y=gep.target_phase(y, N_OUT) if beta != 0.0 else None, theta_h0=th0, theta_o0=to0)
    np.testing.assert_allclose(th_t, th_r, atol=1e-10)
    np.testing.assert_allclose(to_t, to_r, atol=1e-10)


@pytest.mark.parametrize("beta", [0.0, 0.4, -0.4])
def test_torch_matches_scipy(caso, beta):
    P, X, y, th0, to0 = caso
    th_t, to_t = _torch(P, X, y, th0, to0, beta)
    B = X.shape[0]

    def f(_t, z):
        zh, zo = z[: B * N_H].reshape(B, N_H), z[B * N_H:].reshape(B, N_OUT)
        dh, do = gep.rhs(X, zh, zo, P, beta=beta, y=gep.target_phase(y, N_OUT) if beta != 0.0 else None)
        return np.concatenate([dh.ravel(), do.ravel()])

    sol = solve_ivp(f, (0.0, T), np.concatenate([th0.ravel(), to0.ravel()]), method="DOP853",
                    rtol=1e-11, atol=1e-12)
    assert sol.success
    z = sol.y[:, -1]
    np.testing.assert_allclose(th_t, z[: B * N_H].reshape(B, N_H), atol=1e-6)
    np.testing.assert_allclose(to_t, z[B * N_H:].reshape(B, N_OUT), atol=1e-6)
