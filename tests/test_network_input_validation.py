"""OscillatorNetwork/solve() must fail loudly on malformed inputs -- library
consumers should get a clear ValueError, not a raw CasADi/shape-mismatch
traceback."""

import numpy as np
import pytest

from oscnet import KuramotoModel, OscillatorNetwork


def _net(N=3):
    return OscillatorNetwork.all_to_all(N, K=1.0, omega=np.zeros(N), model=KuramotoModel())


def test_omega_length_mismatch_raises():
    with pytest.raises(ValueError):
        OscillatorNetwork(
            N=3, K=np.zeros((3, 3)), omega=np.zeros(2), model=KuramotoModel()
        )


def test_nonpositive_N_raises():
    with pytest.raises(ValueError):
        OscillatorNetwork(N=0, K=np.zeros((0, 0)), omega=np.zeros(0), model=KuramotoModel())


def test_unknown_method_raises():
    net = _net()
    with pytest.raises(ValueError):
        net.solve(np.zeros(3), (0.0, 1.0), method="not-a-backend")


def test_invalid_t_span_raises():
    net = _net()
    with pytest.raises(ValueError):
        net.solve(np.zeros(3), (1.0, 1.0), method="casadi")
    with pytest.raises(ValueError):
        net.solve(np.zeros(3), (1.0, 0.0), method="casadi")


def test_x0_dimension_mismatch_raises():
    net = _net(N=3)
    with pytest.raises(ValueError):
        net.solve(np.zeros(2), (0.0, 1.0), method="casadi")


def test_ring_seed_is_configurable_and_reproducible():
    net1 = OscillatorNetwork.ring(10, 2, K=1.0, omega=np.zeros(10), model=KuramotoModel(), seed=1)
    net2 = OscillatorNetwork.ring(10, 2, K=1.0, omega=np.zeros(10), model=KuramotoModel(), seed=1)
    net3 = OscillatorNetwork.ring(10, 2, K=1.0, omega=np.zeros(10), model=KuramotoModel(), seed=2)
    np.testing.assert_array_equal(net1.K, net2.K)
    # p=0.0 means the base lattice is deterministic regardless of seed, so
    # this mainly checks the parameter is accepted and wired through without
    # raising -- not that different seeds must produce different K.
    assert net3.K.shape == net1.K.shape
