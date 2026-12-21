"""MOEA/D over layered architectures (``optimization.moead_layers``): decoding and repair, objectives,
the weight lattice, the archive, the hypervolume and a short search with a synthetic evaluator."""

from __future__ import annotations

import numpy as np
import pytest

from oscnet.optimization import moead_layers as ml

SPACE = ml.LayeredSpace(n_in=4, n_out=3, L_max=4, W_max=4)


def test_dimensions():
    assert SPACE.NH == 16 and SPACE.D_EDGES == 124 and SPACE.D == 140


@pytest.mark.parametrize("seed", range(5))
def test_decoded_architectures_are_feasible(seed):
    rng = np.random.default_rng(seed)
    for _ in range(300):
        arch = SPACE.decode(SPACE.random_genotype(rng))
        assert SPACE.feasible(arch)
        layers = arch.a.reshape(SPACE.L_max, SPACE.W_max).any(axis=1)
        assert layers[:arch.L].all() and not layers[arch.L:].any()      # contiguous layers
        assert np.array_equal(arch.Mhh, arch.Mhh.T)                       # symmetric hidden couplings


def test_empty_genotype_uses_fallback():
    arch = SPACE.decode(np.zeros(SPACE.D))
    assert arch.L == 1 and arch.n_nodos == 1 and arch.Mih[0, 0] and arch.Mho[0].all()


def test_flat_network_decodes_and_counts_parameters():
    x = np.zeros(SPACE.D)
    x[0] = 1.0                                   # one oscillator in layer 1
    x[SPACE.NH:SPACE.NH + SPACE.N_IH].reshape(4, 4)[:, 0] = 1.0          # every input -> it
    o = SPACE.NH + SPACE.N_IH + SPACE.N_HH
    x[o:o + SPACE.N_HO].reshape(4, 4, 3)[0, 0, :] = 1.0                  # it -> every output
    x[o + SPACE.N_HO:] = 1.0                                             # direct input -> output
    arch = SPACE.decode(x)
    assert (arch.L, arch.n_nodos, arch.n_aristas) == (1, 1, 19)
    assert arch.n_params(3) == 23                                        # the 4/1/3 network of Iris
    n_h, masks = arch.masks()
    assert n_h == 1 and masks["mask_ih"].shape == (4, 1) and masks["mask_io"].all()


def test_objectives_in_unit_interval():
    arch = SPACE.decode(np.full(SPACE.D, 0.9))
    f = SPACE.objectives(arch, 0.8)
    assert f[0] == pytest.approx(0.2) and all(0 < v <= 1 for v in f)


def test_simplex_weights():
    lam = ml.simplex_weights(8)
    assert lam.shape == (45, 3) and np.allclose(lam.sum(axis=1), 1.0, atol=1e-5)


def test_archive_keeps_only_non_dominated():
    arc = []
    for f in [(0.5, 0.5, 0.5), (0.4, 0.6, 0.5), (0.3, 0.3, 0.3), (0.3, 0.3, 0.3), (0.9, 0.1, 0.9)]:
        arc = ml.update_archive(arc, {"f": f})
    assert sorted(s["f"] for s in arc) == [(0.3, 0.3, 0.3), (0.9, 0.1, 0.9)]


def test_hypervolume():
    assert ml.hypervolume_2d([(0.5, 0.5)]) == pytest.approx(0.25)
    assert ml.hypervolume_3d([(0.5, 0.5, 0.5)]) == pytest.approx(0.125)
    assert ml.hypervolume_3d([(0.5, 0.5, 0.5), (0.2, 0.9, 0.9)]) > 0.125


def _evaluador(archs):
    return [0.5 + 0.4 * np.tanh(0.05 * a.n_aristas) - 0.03 * a.L for a in archs]


@pytest.mark.parametrize("schedule", [False, True])
def test_search_improves_and_resumes(schedule):
    cfg = ml.MOEADLayersConfig(size_weight=0.25, schedule=schedule)
    full = ml.LayeredMOEAD(SPACE, _evaluador, cfg, seed=0).run(4)
    assert full.evaluations == 45 + 4 * 30
    assert all(b >= a - 1e-12 for a, b in zip(full.history, full.history[1:]))   # archive HV never drops
    states = []
    ml.LayeredMOEAD(SPACE, _evaluador, cfg, seed=0).run(2, on_generation=lambda s: states.append(s))
    resumed = ml.LayeredMOEAD(SPACE, _evaluador, cfg, seed=0).run(4, state=states[-1])
    # Resuming draws a fresh order of subproblems (as the thesis search did), so it continues the run
    # from the saved population and archive rather than replaying the uninterrupted one.
    assert resumed.generation == 4 and resumed.evaluations == full.evaluations and len(resumed.history) == 4
    front = ml.LayeredMOEAD.front(full)
    assert front and all(0 <= p["acc_validacion"] <= 1 for p in front)
