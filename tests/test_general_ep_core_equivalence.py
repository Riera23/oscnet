"""Regression test: `experiments.general_ep`'s hand-written batched
(rhs, energy) are the exact same absolute-per-edge Kuramoto convention as
`core.models.KuramotoModel(alpha=0.0)`, specialized to a network with some
oscillators held fixed (clamped inputs, a ground reference at theta=0 for
the bias terms, and a virtual target oscillator for the beta-nudge term)
rather than symbolically encoded as zero-outgoing-row entries of one dense
`K`. See `general_ep.py`'s module docstring for why the two are kept as
separate implementations (performance) instead of one going through the
other; this test is what keeps that split honest.

Construction: an oscillator held fixed only needs its own row of `K` to be
zero (so `dtheta/dt = omega + row . sin(...) = 0`); `build_vector_field`'s
row `i` depends only on row `i`, so mirroring a fixed oscillator's column
entries into its own row for a *different* evaluation (as done here to get
a fully symmetric `K`, which also makes `KuramotoModel.energy()`
well-defined) does not change any other row's derivative. The augmented
network below is therefore free to use one symmetric `K` covering every
edge `general_ep` uses (I-H, I-O, H-O, ground-H/O bias, H-H, O-O) for both
checks at once.
"""

from __future__ import annotations

import casadi as ca
import numpy as np
import pytest

from oscnet.core.integrators import get_rhs_numpy
from oscnet.core.models import KuramotoModel
from oscnet.core.network import OscillatorNetwork
from oscnet.experiments import general_ep as gep


def _augmented_K(P: dict, n_in: int, n_h: int, n_out: int):
    """Symmetric augmented coupling matrix (ground, inputs, hidden,
    outputs) whose hidden/output rows reproduce exactly the edges
    `general_ep.rhs`/`general_ep.energy` sum over."""
    N = 1 + n_in + n_h + n_out
    g, i0 = 0, 1
    h0 = i0 + n_in
    o0 = h0 + n_h
    K = np.zeros((N, N))

    def sym(a: int, b: int, w: float) -> None:
        K[a, b] = w
        K[b, a] = w

    for h in range(n_h):
        sym(g, h0 + h, P["b_h"][h])
    for k in range(n_out):
        sym(g, o0 + k, P["b_o"][k])
    for i in range(n_in):
        for h in range(n_h):
            sym(i0 + i, h0 + h, P["W_ih"][i, h])
    for i in range(n_in):
        for k in range(n_out):
            sym(i0 + i, o0 + k, P["W_io"][i, k])
    for h in range(n_h):
        for k in range(n_out):
            sym(h0 + h, o0 + k, P["W_ho"][h, k])
    W_hh = P.get("W_hh")
    if W_hh is not None:
        for h1 in range(n_h):
            for h2 in range(n_h):
                if h1 != h2:
                    K[h0 + h1, h0 + h2] = W_hh[h1, h2]
    W_oo = P.get("W_oo")
    if W_oo is not None:
        for k1 in range(n_out):
            for k2 in range(n_out):
                if k1 != k2:
                    K[o0 + k1, o0 + k2] = W_oo[k1, k2]
    return K, (g, i0, h0, o0, N)


def _pack_theta(theta_in, theta_h, theta_o, idx) -> np.ndarray:
    _, i0, h0, o0, N = idx
    theta_full = np.zeros(N)
    theta_full[i0 : i0 + theta_in.shape[1]] = theta_in[0]
    theta_full[h0 : h0 + theta_h.shape[1]] = theta_h[0]
    theta_full[o0 : o0 + theta_o.shape[1]] = theta_o[0]
    return theta_full


def _energy_via_core(K: np.ndarray, theta_full: np.ndarray) -> float:
    N = K.shape[0]
    model = KuramotoModel(alpha=0.0)
    x = ca.SX.sym("x", N)
    K_sym = ca.SX.sym("K", N, N)
    e_expr = model.energy(x, K_sym, N)
    f = ca.Function("E", [x, K_sym], [e_expr])
    return float(f(theta_full, K))


@pytest.mark.parametrize("use_hh,use_oo", [(False, False), (True, True)])
def test_general_ep_rhs_matches_core_kuramoto(use_hh, use_oo):
    n_in, n_h, n_out = 3, 4, 2
    rng = np.random.default_rng(42)
    P = gep.init_params(n_in, n_h, n_out, seed=1, use_io=True, use_hh=use_hh, use_oo=use_oo)
    theta_in = rng.uniform(-np.pi, np.pi, size=(1, n_in))
    theta_h = rng.uniform(-np.pi, np.pi, size=(1, n_h))
    theta_o = rng.uniform(-np.pi, np.pi, size=(1, n_out))

    dtheta_h, dtheta_o = gep.rhs(theta_in, theta_h, theta_o, P, beta=0.0)

    K, idx = _augmented_K(P, n_in, n_h, n_out)
    _, _, h0, o0, N = idx
    theta_full = _pack_theta(theta_in, theta_h, theta_o, idx)

    network = OscillatorNetwork(N, K, np.zeros(N), KuramotoModel(alpha=0.0))
    dtheta_full = get_rhs_numpy(network)(0.0, theta_full)

    np.testing.assert_allclose(dtheta_full[h0 : h0 + n_h], dtheta_h[0], atol=1e-10)
    np.testing.assert_allclose(dtheta_full[o0 : o0 + n_out], dtheta_o[0], atol=1e-10)


@pytest.mark.parametrize("use_hh,use_oo", [(False, False), (True, True)])
def test_general_ep_energy_matches_core_kuramoto(use_hh, use_oo):
    n_in, n_h, n_out = 3, 4, 2
    rng = np.random.default_rng(7)
    P = gep.init_params(n_in, n_h, n_out, seed=2, use_io=True, use_hh=use_hh, use_oo=use_oo)
    theta_in = rng.uniform(-np.pi, np.pi, size=(1, n_in))
    theta_h = rng.uniform(-np.pi, np.pi, size=(1, n_h))
    theta_o = rng.uniform(-np.pi, np.pi, size=(1, n_out))

    e_gep = float(gep.energy(theta_in, theta_h, theta_o, P)[0])

    K, idx = _augmented_K(P, n_in, n_h, n_out)
    theta_full = _pack_theta(theta_in, theta_h, theta_o, idx)
    e_core = _energy_via_core(K, theta_full)

    assert e_gep == pytest.approx(e_core, abs=1e-8)


def test_general_ep_beta_nudge_is_a_virtual_target_kuramoto_edge():
    """The nudge term `-beta*sin(theta_o - y)` in `rhs` is exactly the
    Kuramoto coupling to a virtual oscillator clamped at phase `y` with
    edge weight `beta`: `K*sin(theta_target - theta_o) = beta*sin(y - theta_o)
    = -beta*sin(theta_o - y)`."""
    n_in, n_h, n_out = 2, 3, 2
    rng = np.random.default_rng(3)
    P = gep.init_params(n_in, n_h, n_out, seed=3)
    theta_in = rng.uniform(-np.pi, np.pi, size=(1, n_in))
    theta_h = rng.uniform(-np.pi, np.pi, size=(1, n_h))
    theta_o = rng.uniform(-np.pi, np.pi, size=(1, n_out))
    beta = 0.37
    y = rng.uniform(-np.pi, np.pi, size=(1, n_out))

    _, dtheta_o_nudged = gep.rhs(theta_in, theta_h, theta_o, P, beta=beta, y=y)
    _, dtheta_o_free = gep.rhs(theta_in, theta_h, theta_o, P, beta=0.0)
    extra = dtheta_o_nudged - dtheta_o_free

    virtual_edge_contribution = beta * np.sin(y - theta_o)
    np.testing.assert_allclose(extra, virtual_edge_contribution, atol=1e-12)
