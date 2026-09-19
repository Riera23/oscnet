"""Tests for the layered/sequential architecture search extension
(``oscnet.optimization.topology_layered``) -- an additive extension beyond
A5.2's tripartite model (see cambios.md, "Estructura en capas multiples").
Covers: encode/decode round-trip, feasibility/repair for the three-part
genotype, and the masking-never-drifts regression when wired into
``general_ep`` via the flattened single-``theta_h`` approach.
"""

from __future__ import annotations

import numpy as np

from oscnet.experiments import general_ep as G
from oscnet.optimization import topology_layered as tl


def _spec(l_max=3, n_h_max=4, n_in=2, n_out=1):
    return tl.build_layered_emax(n_in=n_in, n_out=n_out, l_max=l_max, n_h_max=n_h_max)


def test_encode_decode_roundtrip():
    spec = _spec()
    rng = np.random.default_rng(0)
    geno = tl.random_genotype(spec, rng)
    flat = tl.pack(spec, geno)
    assert flat.shape == (spec.n_geno,)
    geno2 = tl.unpack(spec, flat)
    assert np.array_equal(geno.layer_active, geno2.layer_active)
    assert np.array_equal(geno.node_active, geno2.node_active)
    assert np.array_equal(geno.z, geno2.z)

    arch = tl.LayeredArchitecture(spec=spec, genotype=geno)
    flat2 = tl.encode(arch)
    assert np.array_equal(flat, flat2)
    arch2 = tl.decode(spec, flat2)
    assert np.array_equal(arch.genotype.layer_active, arch2.genotype.layer_active)
    assert np.array_equal(arch.genotype.node_active, arch2.genotype.node_active)
    assert np.array_equal(arch.genotype.z, arch2.genotype.z)


def test_all_inactive_layers_is_repaired():
    spec = _spec()
    rng = np.random.default_rng(0)
    geno = tl.LayeredGenotype(
        layer_active=np.zeros(spec.l_max, dtype=bool),
        node_active=np.zeros((spec.l_max, spec.n_h_max), dtype=bool),
        z=np.zeros(spec.n_emax, dtype=np.int8),
    )
    arch = tl.LayeredArchitecture(spec=spec, genotype=geno)
    ok, violations = tl.is_feasible(arch)
    assert not ok
    assert "no_active_layer" in violations

    repaired = tl.repair(arch, rng)
    assert len(repaired.active_layers()) >= 1
    ok, _ = tl.is_feasible(repaired)
    assert ok


def test_active_layer_with_zero_nodes_is_repaired():
    spec = _spec()
    rng = np.random.default_rng(1)
    layer_active = np.zeros(spec.l_max, dtype=bool)
    layer_active[1] = True
    geno = tl.LayeredGenotype(
        layer_active=layer_active,
        node_active=np.zeros((spec.l_max, spec.n_h_max), dtype=bool),
        z=np.zeros(spec.n_emax, dtype=np.int8),
    )
    arch = tl.LayeredArchitecture(spec=spec, genotype=geno)
    ok, violations = tl.is_feasible(arch)
    assert not ok
    assert any(v.startswith("empty_layer") for v in violations)

    repaired = tl.repair(arch, rng)
    assert len(repaired.active_nodes(1)) >= 1 or repaired.active_layers() != [1]
    ok, _ = tl.is_feasible(repaired)
    assert ok


def test_broken_connectivity_is_repaired():
    spec = _spec(l_max=2, n_h_max=3)
    rng = np.random.default_rng(2)
    layer_active = np.array([True, True])
    node_active = np.ones((2, 3), dtype=bool)
    z = np.zeros(spec.n_emax, dtype=np.int8)  # no edges at all -> disconnected
    geno = tl.LayeredGenotype(layer_active=layer_active, node_active=node_active, z=z)
    arch = tl.LayeredArchitecture(spec=spec, genotype=geno)
    ok, violations = tl.is_feasible(arch, delta_min=0)
    assert not ok
    assert "io_connectivity" in violations

    repaired = tl.repair(arch, rng, delta_min=0)
    ok, violations = tl.is_feasible(repaired, delta_min=0)
    assert ok, violations


def test_degree_bounds_checked_only_on_active_nodes():
    spec = _spec(l_max=2, n_h_max=4, n_in=1)
    rng = np.random.default_rng(3)
    # Only layer 0, node 0 active; a lot of inactive nodes with degree 0
    # must NOT count as delta_min violations.
    layer_active = np.array([True, False])
    node_active = np.zeros((2, 4), dtype=bool)
    node_active[0, 0] = True
    z = np.zeros(spec.n_emax, dtype=np.int8)
    idx = spec.edge_index()
    z[idx[tl._canon((("I", 0), ("H", 0, 0)))]] = 1
    z[idx[tl._canon((("H", 0, 0), ("O", 0)))]] = 1
    geno = tl.LayeredGenotype(layer_active=layer_active, node_active=node_active, z=z)
    arch = tl.LayeredArchitecture(spec=spec, genotype=geno)
    ok, violations = tl.is_feasible(arch, delta_min=1)
    assert ok, violations
    assert arch.n_layers() == 1


def test_masked_entries_never_drift_across_updates_layered():
    """Regression analogous to test_general_ep_extension.py's, but through
    the layered flattened-theta_h wiring: masked-out (inactive-node or
    non-adjacent-layer) entries in W_ih/W_ho/W_hh must stay exactly zero."""
    spec = _spec(l_max=3, n_h_max=3, n_in=3, n_out=2)
    rng = np.random.default_rng(11)
    flat = tl.random_feasible_flat(spec, rng, delta_max=6, delta_min=1)
    masks = tl.z_to_masks(spec, flat)
    n_h = spec.n_h_flat

    P = G.init_params(
        spec.n_in, n_h, spec.n_out, seed=5, use_io=False, use_hh=True, use_oo=False,
        mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
    )
    assert np.allclose(P["W_ih"][~masks["mask_ih"]], 0.0)
    assert np.allclose(P["W_ho"][~masks["mask_ho"]], 0.0)
    assert np.allclose(P["W_hh"][~masks["mask_hh"]], 0.0)

    theta_in = rng.uniform(0, 2 * np.pi, size=(15, spec.n_in))
    y = rng.integers(0, spec.n_out, size=15)
    for _ in range(10):
        G.train_epoch(
            theta_in, y, P, n_h, spec.n_out,
            use_io=False, update_hh=True, update_oo=False,
            mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
        )

    assert np.allclose(P["W_ih"][~masks["mask_ih"]], 0.0)
    assert np.allclose(P["W_ho"][~masks["mask_ho"]], 0.0)
    assert np.allclose(P["W_hh"][~masks["mask_hh"]], 0.0)
    assert np.allclose(np.diag(P["W_hh"]), 0.0)

    # Also check that non-adjacent-layer H-H entries (which have no edge at
    # all in E_max_layered, adjacent or not) are structurally excluded: any
    # (l1,l2) pair with |l1-l2|>=2 must be entirely False in mask_hh.
    for l1 in range(spec.l_max):
        for l2 in range(spec.l_max):
            if abs(l1 - l2) >= 2:
                lo1, hi1 = spec.h_offset(l1), spec.h_offset(l1) + spec.n_h_max
                lo2, hi2 = spec.h_offset(l2), spec.h_offset(l2) + spec.n_h_max
                assert not masks["mask_hh"][lo1:hi1, lo2:hi2].any()
