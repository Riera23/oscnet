"""Invariant: is_feasible correctly flags degree/connectivity violations,
repair always produces a feasible architecture, repair never removes edges
(so it never reduces existing connectivity/degree further), and random z
repaired 50+ times always yields a feasible result (A_fact membership)."""

from __future__ import annotations

import numpy as np

from oscnet.optimization import topology as T


def test_isolated_node_violates_min_degree():
    spec = T.build_emax(2, 2, 1)
    # No edges at all: every node has degree 0 < delta_min=1.
    arch = T.Architecture(spec=spec, edges=frozenset())
    ok, violations = T.is_feasible(arch, delta_min=1)
    assert not ok
    assert any(v.startswith("degree_min:") for v in violations)


def test_disconnected_io_flagged():
    spec = T.build_emax(2, 2, 1)
    # H0 wired to I0 and O0, but I1 dangles onto H1 which reaches nothing else.
    edges = frozenset({(("I", 0), ("H", 0)), (("H", 0), ("O", 0)), (("I", 1), ("H", 1))})
    arch = T.Architecture(spec=spec, edges=edges)
    ok, violations = T.is_feasible(arch, delta_min=0)
    assert not ok
    assert "io_connectivity" in violations


def test_fully_connected_star_is_feasible():
    spec = T.build_emax(2, 2, 1)
    edges = frozenset({
        (("I", 0), ("H", 0)), (("I", 1), ("H", 0)),
        (("H", 0), ("H", 1)), (("H", 1), ("O", 0)), (("H", 0), ("O", 0)),
    })
    arch = T.Architecture(spec=spec, edges=edges)
    ok, violations = T.is_feasible(arch, delta_max=5, delta_min=1)
    assert ok, violations


def test_degree_max_violation_flagged():
    spec = T.build_emax(4, 4, 3)
    # H0 connects to all 4 inputs -> degree 4, flag if delta_max=2.
    edges = frozenset({(("I", i), ("H", 0)) for i in range(4)})
    arch = T.Architecture(spec=spec, edges=edges)
    ok, violations = T.is_feasible(arch, delta_max=2, delta_min=0)
    assert not ok
    assert any(v.startswith("degree_max:") for v in violations)


def test_repair_yields_feasible_architecture():
    rng = np.random.default_rng(0)
    spec = T.build_emax(2, 2, 1)
    arch = T.Architecture(spec=spec, edges=frozenset())
    repaired = T.repair(arch, rng, delta_max=4, delta_min=1)
    ok, violations = T.is_feasible(repaired, delta_max=4, delta_min=1)
    assert ok, violations


def test_repair_never_removes_edges_present_before_repair():
    rng = np.random.default_rng(0)
    spec = T.build_emax(4, 4, 3)
    # A minimal connected-but-degree-deficient graph.
    edges = frozenset({(("I", 0), ("H", 0)), (("H", 0), ("O", 0))})
    arch = T.Architecture(spec=spec, edges=edges)
    repaired = T.repair(arch, rng, delta_max=6, delta_min=2)
    assert edges.issubset(repaired.edges)


def test_repair_property_many_random_trials():
    rng = np.random.default_rng(42)
    spec = T.build_emax(4, 4, 3)
    n_trials = 60
    n_ok = 0
    for _ in range(n_trials):
        z = (rng.random(spec.n_emax) < 0.25).astype(np.int8)
        arch = T.decode(spec, z)
        repaired = T.repair(arch, rng, delta_max=6, delta_min=1)
        ok, violations = T.is_feasible(repaired, delta_max=6, delta_min=1)
        assert ok, (z, violations)
        n_ok += 1
    assert n_ok == n_trials


def test_random_feasible_z_is_always_feasible():
    rng = np.random.default_rng(7)
    spec = T.build_emax(2, 2, 1)
    for _ in range(50):
        z = T.random_feasible_z(spec, rng, rho0=0.3, delta_max=4, delta_min=1)
        arch = T.decode(spec, z)
        ok, violations = T.is_feasible(arch, delta_max=4, delta_min=1)
        assert ok, violations
