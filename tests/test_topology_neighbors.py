"""Invariant: add_edge/remove_edge/rewire_edge change |E(a)| by exactly
+1/-1/0 respectively, never produce a self-loop or an inconsistent edge set,
remove_edge refuses to break I-O connectivity (bridge protection, tested on
a graph with a known bridge), and rewire_edge holds |E(a)| exactly constant."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T


def _bridge_architecture():
    spec = T.build_emax(2, 2, 1)
    # Only path from I to O goes through the H0-H1 bridge.
    edges = frozenset({
        (("I", 0), ("H", 0)), (("I", 1), ("H", 0)),
        (("H", 0), ("H", 1)), (("H", 1), ("O", 0)),
    })
    return T.Architecture(spec=spec, edges=edges)


def test_add_edge_increases_count_by_one():
    rng = np.random.default_rng(0)
    spec = T.build_emax(4, 4, 3)
    arch = T.random_architecture(spec, rng, rho0=0.3)
    arch = T.repair(arch, rng, delta_max=6, delta_min=1)
    n0 = arch.n_edges()
    added = T.add_edge(arch, rng, delta_max=6)
    assert added is not None
    assert added.n_edges() == n0 + 1
    for a, b in added.edges:
        assert a != b


def test_remove_edge_decreases_count_by_one_when_applicable():
    spec = T.build_emax(4, 4, 3)
    rng = np.random.default_rng(1)
    # Dense-ish graph so a non-bridge, non-min-degree edge exists.
    z = (rng.random(spec.n_emax) < 0.6).astype(np.int8)
    arch = T.repair(T.decode(spec, z), rng, delta_max=None, delta_min=2)
    n0 = arch.n_edges()
    removed = T.remove_edge(arch, rng, delta_min=1)
    assert removed is not None
    assert removed.n_edges() == n0 - 1
    for a, b in removed.edges:
        assert a != b


def test_remove_edge_protects_bridge():
    rng = np.random.default_rng(2)
    arch = _bridge_architecture()
    assert T.io_connectivity_ok(arch)
    bridge = (("H", 0), ("H", 1))
    for _ in range(100):
        result = T.remove_edge(arch, rng, delta_min=0, protect_bridges=True)
        if result is not None:
            assert bridge in result.edges  # bridge itself must never be the one removed
            assert T.io_connectivity_ok(result)


def test_remove_edge_returns_none_when_every_edge_is_protected():
    # A minimal tree: every edge is either a bridge or drops a node below
    # delta_min=1 (all leaves have degree 1) -> nothing removable.
    rng = np.random.default_rng(3)
    arch = _bridge_architecture()
    result = T.remove_edge(arch, rng, delta_min=1, protect_bridges=True)
    assert result is None


def test_rewire_edge_holds_edge_count_constant():
    spec = T.build_emax(4, 4, 3)
    rng = np.random.default_rng(4)
    z = (rng.random(spec.n_emax) < 0.4).astype(np.int8)
    arch = T.repair(T.decode(spec, z), rng, delta_max=8, delta_min=2)
    n0 = arch.n_edges()
    rewired = T.rewire_edge(arch, rng, delta_max=8, delta_min=1)
    if rewired is not None:
        assert rewired.n_edges() == n0
        for a, b in rewired.edges:
            assert a != b


def test_add_edge_returns_none_when_emax_exhausted():
    spec = T.build_emax(2, 2, 1)
    rng = np.random.default_rng(5)
    full = T.Architecture(spec=spec, edges=frozenset(spec.edges))
    assert T.add_edge(full, rng) is None


def test_neighbor_ops_never_produce_duplicate_or_asymmetric_state():
    # frozenset of canonical edges makes duplication/asymmetry structurally
    # impossible; verify edges stay a subset of E_max after many operator
    # applications in sequence.
    rng = np.random.default_rng(6)
    spec = T.build_emax(4, 4, 3)
    arch = T.random_architecture(spec, rng, rho0=0.3)
    arch = T.repair(arch, rng, delta_max=6, delta_min=1)
    emax_set = set(spec.edges)
    for _ in range(200):
        op = rng.integers(0, 3)
        if op == 0:
            nxt = T.add_edge(arch, rng, delta_max=6)
        elif op == 1:
            nxt = T.remove_edge(arch, rng, delta_min=1)
        else:
            nxt = T.rewire_edge(arch, rng, delta_max=6, delta_min=1)
        if nxt is not None:
            assert nxt.edges.issubset(emax_set)
            arch = nxt
