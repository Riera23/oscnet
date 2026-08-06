import numpy as np
import networkx as nx

from oscnet import OscillatorNetwork, KuramotoModel


def _model_and_omega(N, seed=0):
    rng = np.random.default_rng(seed)
    return KuramotoModel(alpha=0.0), rng.normal(size=N)


def test_all_to_all_has_uniform_offdiagonal_K():
    N = 5
    model, omega = _model_and_omega(N)
    net = OscillatorNetwork.all_to_all(N, K=2.5, omega=omega, model=model)
    off_diag = net.K[~np.eye(N, dtype=bool)]
    np.testing.assert_allclose(off_diag, 2.5)
    np.testing.assert_allclose(np.diag(net.K), 0.0)
    assert net.topology == "all-to-all"
    assert net.is_symmetric()


def test_ring_topology_matches_watts_strogatz_base_lattice():
    N = 8
    model, omega = _model_and_omega(N)
    k_neighbors = 2
    net = OscillatorNetwork.ring(N, k_neighbors=k_neighbors, K=1.0, omega=omega, model=model)
    expected_graph = nx.watts_strogatz_graph(N, 2 * k_neighbors, p=0.0, seed=0)
    expected_K = nx.to_numpy_array(expected_graph, dtype=float)
    np.testing.assert_allclose(net.K, expected_K)
    assert net.topology == "ring"
    # Each node has exactly 2*k_neighbors neighbors in a ring lattice.
    assert np.all(np.sum(net.K > 0, axis=1) == 2 * k_neighbors)


def test_erdos_renyi_reproducible_with_seed():
    N = 10
    model, omega = _model_and_omega(N)
    net1 = OscillatorNetwork.erdos_renyi(N, p=0.4, K=1.0, omega=omega, model=model, seed=5)
    net2 = OscillatorNetwork.erdos_renyi(N, p=0.4, K=1.0, omega=omega, model=model, seed=5)
    np.testing.assert_array_equal(net1.K, net2.K)
    assert net1.topology == "er"


def test_from_networkx_uses_weight_attribute():
    graph = nx.Graph()
    graph.add_nodes_from(range(4))
    graph.add_edge(0, 1, weight=3.0)
    graph.add_edge(1, 2, weight=1.5)
    model, omega = _model_and_omega(4)
    net = OscillatorNetwork.from_networkx(graph, omega=omega, model=model)
    assert net.K[0, 1] == net.K[1, 0] == 3.0
    assert net.K[1, 2] == net.K[2, 1] == 1.5
    assert net.K[0, 2] == 0.0
