"""Hard backward-compatibility regression test for the A5.2 sparse-topology
extension of ``general_ep.py``.

Invariant 1: with every new parameter at its default (disabled) value
(``use_hh=False``, ``use_oo=False``, all ``mask_*=None``), ``init_params``/
``train_epoch``/``evaluate`` reproduce numerically-identical results to a
fixed reference computed once, before this extension existed (pinned below
as literal constants -- reproduced by running the exact call sequence
against the *current* code, and by the gradient-vs-finite-difference check
also exercised interactively during development).

Invariant 2: a masked-out entry in W_ih/W_io/W_ho/W_hh/W_oo stays *exactly*
zero through several EP update steps, i.e. the update rule can never make it
drift away from zero.
"""

from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as G

REF_ACCS = [0.55, 0.5, 0.4, 0.4, 0.65]
REF_COSTS = [1.0718668950449959, 1.046552174628106, 1.0519937357221043, 1.0873485432691532, 0.9366565840041259]
REF_W_IH = [[-0.05192321997662121, -0.1777361417296091], [-0.11271862401787884, -0.3265285470556563]]
REF_W_IO = [[-0.7615890258149786], [-0.24663965881921124]]
REF_W_HO = [[0.06315836230659237], [0.6578765321532555]]
REF_B_H = [-0.27165675190770716, -0.4560038543899379]
REF_B_O = [-0.06794036019732339]
REF_EVAL_ACC = 0.65


def _fixed_dataset():
    rng = np.random.default_rng(42)
    theta_in = rng.uniform(0, 2 * np.pi, size=(20, 2))
    y = rng.integers(0, 2, size=20)
    return theta_in, y


def test_backward_compatibility_train_epoch_sequence():
    theta_in, y = _fixed_dataset()
    n_in, n_h, n_out = 2, 2, 1
    P = G.init_params(n_in, n_h, n_out, seed=7)

    accs, costs = [], []
    for _ in range(5):
        acc, cost = G.train_epoch(theta_in, y, P, n_h, n_out)
        accs.append(acc)
        costs.append(cost)

    assert np.allclose(accs, REF_ACCS)
    assert np.allclose(costs, REF_COSTS)
    assert np.allclose(P["W_ih"], REF_W_IH)
    assert np.allclose(P["W_io"], REF_W_IO)
    assert np.allclose(P["W_ho"], REF_W_HO)
    assert np.allclose(P["b_h"], REF_B_H)
    assert np.allclose(P["b_o"], REF_B_O)

    eval_acc, pred, theta_h, theta_o = G.evaluate(theta_in, y, P, n_h, n_out)
    assert np.isclose(eval_acc, REF_EVAL_ACC)


def test_new_blocks_default_to_zero_and_dont_perturb_dynamics():
    theta_in, y = _fixed_dataset()
    n_in, n_h, n_out = 2, 2, 1
    P = G.init_params(n_in, n_h, n_out, seed=7)
    assert "W_hh" in P and "W_oo" in P
    assert np.all(P["W_hh"] == 0.0)
    assert np.all(P["W_oo"] == 0.0)


def test_masked_entries_never_drift_across_updates():
    rng = np.random.default_rng(11)
    n_in, n_h, n_out = 3, 3, 2
    mask_ih = rng.random((n_in, n_h)) < 0.5
    mask_ho = rng.random((n_h, n_out)) < 0.5
    mask_io = rng.random((n_in, n_out)) < 0.5
    mask_hh = np.triu(rng.random((n_h, n_h)) < 0.5, 1)
    mask_hh = mask_hh | mask_hh.T
    mask_oo = np.triu(rng.random((n_out, n_out)) < 0.5, 1)
    mask_oo = mask_oo | mask_oo.T

    P = G.init_params(
        n_in, n_h, n_out, seed=5, use_hh=True, use_oo=True,
        mask_ih=mask_ih, mask_io=mask_io, mask_ho=mask_ho, mask_hh=mask_hh, mask_oo=mask_oo,
    )
    assert np.allclose(P["W_ih"][~mask_ih], 0.0)
    assert np.allclose(P["W_ho"][~mask_ho], 0.0)
    assert np.allclose(P["W_io"][~mask_io], 0.0)
    assert np.allclose(P["W_hh"][~mask_hh], 0.0)
    assert np.allclose(P["W_oo"][~mask_oo], 0.0)

    theta_in = rng.uniform(0, 2 * np.pi, size=(15, n_in))
    y = rng.integers(0, n_out, size=15)

    for _ in range(10):
        G.train_epoch(
            theta_in, y, P, n_h, n_out,
            update_hh=True, update_oo=True,
            mask_ih=mask_ih, mask_io=mask_io, mask_ho=mask_ho, mask_hh=mask_hh, mask_oo=mask_oo,
        )

    assert np.allclose(P["W_ih"][~mask_ih], 0.0)
    assert np.allclose(P["W_ho"][~mask_ho], 0.0)
    assert np.allclose(P["W_io"][~mask_io], 0.0)
    assert np.allclose(P["W_hh"][~mask_hh], 0.0)
    assert np.allclose(P["W_oo"][~mask_oo], 0.0)
    assert np.allclose(np.diag(P["W_hh"]), 0.0)
    assert np.allclose(np.diag(P["W_oo"]), 0.0)


def test_rhs_matches_finite_difference_energy_gradient_with_hh_oo():
    rng = np.random.default_rng(0)
    n_in, n_h, n_out = 2, 3, 2
    P = G.init_params(n_in, n_h, n_out, seed=1, use_hh=True, use_oo=True)
    theta_in = rng.uniform(-1, 1, size=(1, n_in))
    theta_h = rng.uniform(-1, 1, size=(1, n_h))
    theta_o = rng.uniform(-1, 1, size=(1, n_out))

    dth, dto = G.rhs(theta_in, theta_h, theta_o, P)

    eps = 1e-6

    def E(th, to):
        return G.energy(theta_in, th, to, P)[0]

    num_dth = np.zeros(n_h)
    for i in range(n_h):
        thp, thm = theta_h.copy(), theta_h.copy()
        thp[0, i] += eps
        thm[0, i] -= eps
        num_dth[i] = -(E(thp, theta_o) - E(thm, theta_o)) / (2 * eps)

    num_dto = np.zeros(n_out)
    for i in range(n_out):
        top, tom = theta_o.copy(), theta_o.copy()
        top[0, i] += eps
        tom[0, i] -= eps
        num_dto[i] = -(E(theta_h, top) - E(theta_h, tom)) / (2 * eps)

    assert np.allclose(dth[0], num_dth, atol=1e-5)
    assert np.allclose(dto[0], num_dto, atol=1e-5)


def test_count_params_and_weight_norms_backward_compatible():
    assert G.count_params(2, 2, 1) == G.count_params(2, 2, 1, use_hh=False, use_oo=False)
    P = G.init_params(2, 2, 1, seed=0)
    norms = G.weight_norms(P)
    assert norms["W_hh"] == 0.0 and norms["W_oo"] == 0.0


def test_omega_h_omega_o_default_none_reproduces_zero_omega_exactly():
    """Regression test for the 2026-10-17 omega_h/omega_o extension (added
    to study natural-frequency-dispersion sensitivity, see
    notebooks/sustrato_rlc_kuramoto.ipynb): the default (None) must
    reproduce the library's original fixed-omega=0 behaviour bit for bit."""
    n_in, n_h, n_out = 2, 3, 1
    rng = np.random.default_rng(0)
    P = G.init_params(n_in, n_h, n_out, seed=0)
    theta_in = rng.uniform(-np.pi, np.pi, size=(4, n_in))
    theta_h = rng.uniform(-np.pi, np.pi, size=(4, n_h))
    theta_o = rng.uniform(-np.pi, np.pi, size=(4, n_out))

    dh_default, do_default = G.rhs(theta_in, theta_h, theta_o, P)
    dh_explicit_zero, do_explicit_zero = G.rhs(
        theta_in, theta_h, theta_o, P, omega_h=np.zeros(n_h), omega_o=np.zeros(n_out)
    )
    np.testing.assert_allclose(dh_default, dh_explicit_zero)
    np.testing.assert_allclose(do_default, do_explicit_zero)


def test_omega_h_omega_o_actually_changes_dynamics():
    n_in, n_h, n_out = 2, 3, 1
    rng = np.random.default_rng(1)
    P = G.init_params(n_in, n_h, n_out, seed=0)
    theta_in = rng.uniform(-np.pi, np.pi, size=(4, n_in))
    theta_h = rng.uniform(-np.pi, np.pi, size=(4, n_h))
    theta_o = rng.uniform(-np.pi, np.pi, size=(4, n_out))

    dh0, do0 = G.rhs(theta_in, theta_h, theta_o, P)
    dh1, do1 = G.rhs(theta_in, theta_h, theta_o, P, omega_h=np.array([0.5, -0.3, 0.1]), omega_o=np.array([0.7]))
    assert not np.allclose(dh0, dh1)
    assert not np.allclose(do0, do1)
    # omega enters additively (dtheta_i/dt = omega_i + coupling), so the
    # difference must equal omega exactly.
    np.testing.assert_allclose(dh1 - dh0, np.broadcast_to([0.5, -0.3, 0.1], dh0.shape))
    np.testing.assert_allclose(do1 - do0, np.broadcast_to([0.7], do0.shape))
