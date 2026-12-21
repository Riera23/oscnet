"""Invariant: decode(encode(a)) == a for any subgraph of E_max, |E_max|
matches the closed-form Eq. cardinalidad-emax (and the spec's worked XOR/Iris
numbers, 9 and 49), architectures with the same edge set compare equal, and
no block of E_max ever contains a self-loop."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T


def test_emax_cardinality_xor():
    spec = T.build_emax(n_in=2, n_h=2, n_out=1)
    assert spec.n_emax == 9
    assert spec.n_emax == spec.expected_n_emax()


def test_emax_cardinality_iris():
    spec = T.build_emax(n_in=4, n_h=4, n_out=3)
    assert spec.n_emax == 49
    assert spec.n_emax == spec.expected_n_emax()


def test_emax_cardinality_formula_matches_construction_various_sizes():
    for n_in, n_h, n_out in [(1, 1, 1), (3, 5, 2), (0, 3, 3), (5, 0, 2), (2, 2, 0)]:
        spec = T.build_emax(n_in, n_h, n_out)
        assert spec.n_emax == spec.expected_n_emax()


def test_no_self_loops_in_emax():
    spec = T.build_emax(4, 4, 3)
    for a, b in spec.edges:
        assert a != b


def test_encode_decode_is_identity_on_random_subgraphs():
    rng = np.random.default_rng(0)
    spec = T.build_emax(4, 4, 3)
    for _ in range(50):
        z = (rng.random(spec.n_emax) < 0.4).astype(np.int8)
        arch = T.decode(spec, z)
        z2 = T.encode(arch)
        assert np.array_equal(z, z2)


def test_decode_encode_is_identity_on_architecture():
    rng = np.random.default_rng(1)
    spec = T.build_emax(2, 2, 1)
    for _ in range(30):
        arch = T.random_architecture(spec, rng, rho0=0.5)
        z = T.encode(arch)
        arch2 = T.decode(spec, z)
        assert arch == arch2


def test_architecture_equality_and_hashing():
    spec = T.build_emax(2, 2, 1)
    e1 = frozenset({spec.edges[0], spec.edges[1]})
    e2 = frozenset({spec.edges[1], spec.edges[0]})
    a1 = T.Architecture(spec=spec, edges=e1)
    a2 = T.Architecture(spec=spec, edges=e2)
    assert a1 == a2
    assert hash(a1) == hash(a2)
    s = {a1, a2}
    assert len(s) == 1


def test_architecture_inequality_different_edges():
    spec = T.build_emax(2, 2, 1)
    a1 = T.Architecture(spec=spec, edges=frozenset({spec.edges[0]}))
    a2 = T.Architecture(spec=spec, edges=frozenset({spec.edges[1]}))
    assert a1 != a2


def test_degree_and_edge_count_helpers():
    spec = T.build_emax(2, 2, 1)
    edges = frozenset({spec.edges[0], spec.edges[1]})
    arch = T.Architecture(spec=spec, edges=edges)
    assert arch.n_edges() == 2
    degs = arch.degrees()
    assert sum(degs.values()) == 2 * arch.n_edges()


def test_block_order_and_slices_partition_emax():
    spec = T.build_emax(4, 4, 3)
    covered = 0
    seen_ranges = []
    for name in T.BLOCK_ORDER:
        start, end = spec.block_slices[name]
        seen_ranges.append((start, end))
        covered += end - start
    assert covered == spec.n_emax
    # slices are contiguous and in BLOCK_ORDER order with no gaps/overlaps
    flat = sorted(seen_ranges)
    assert flat[0][0] == 0
    for (s1, e1), (s2, e2) in zip(flat, flat[1:]):
        assert e1 == s2
    assert flat[-1][1] == spec.n_emax
