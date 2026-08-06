"""OscillatorNetwork densifies scipy.sparse/networkx K before the CasADi
symbolic build (report decision #3). This validates that decision doesn't
silently change the dynamics: dense ndarray, scipy.sparse, and networkx
constructions of the *same* topology must produce identical trajectories.
"""

import numpy as np
import scipy.sparse as sp
import networkx as nx

from oscnet import OscillatorNetwork, KuramotoModel


def test_dense_and_scipy_sparse_K_give_identical_trajectories():
    N = 6
    rng = np.random.default_rng(21)
    graph = nx.erdos_renyi_graph(N, 0.5, seed=1)
    Kdense = 1.5 * nx.to_numpy_array(graph, dtype=float)
    Ksparse = sp.csr_matrix(Kdense)

    model = KuramotoModel(alpha=0.0)
    omega = rng.normal(size=N)
    x0 = rng.uniform(-np.pi, np.pi, N)

    net_dense = OscillatorNetwork(N, Kdense, omega=omega, model=model)
    net_sparse = OscillatorNetwork(N, Ksparse, omega=omega, model=model)

    assert np.array_equal(net_dense.K, net_sparse.K)

    res_dense = net_dense.solve(x0, (0, 10), method="casadi")
    res_sparse = net_sparse.solve(x0, (0, 10), method="casadi")
    np.testing.assert_allclose(res_dense.x, res_sparse.x, atol=1e-10)


def test_dense_and_networkx_graph_K_give_identical_trajectories():
    N = 5
    rng = np.random.default_rng(22)
    graph = nx.erdos_renyi_graph(N, 0.6, seed=2)
    for u, v in graph.edges():
        graph[u][v]["weight"] = 1.0
    Kdense = nx.to_numpy_array(graph, weight="weight", dtype=float)

    model = KuramotoModel(alpha=0.0)
    omega = rng.normal(size=N)
    x0 = rng.uniform(-np.pi, np.pi, N)

    net_dense = OscillatorNetwork(N, Kdense, omega=omega, model=model)
    net_graph = OscillatorNetwork(N, graph, omega=omega, model=model)

    np.testing.assert_allclose(net_dense.K, net_graph.K)

    res_dense = net_dense.solve(x0, (0, 10), method="casadi")
    res_graph = net_graph.solve(x0, (0, 10), method="casadi")
    np.testing.assert_allclose(res_dense.x, res_graph.x, atol=1e-10)
