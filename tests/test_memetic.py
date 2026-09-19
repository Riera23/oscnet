"""Tests for the A5.1 Sec. `hibrido` scheme (B) memetic optimizer
(``oscnet.optimization.memetic``): population size invariance, elitism
monotonicity (best L-bar non-increasing -- L-bar is a LOSS to minimize,
opposite sign convention from the GA's fitness), reproducibility, W_hh/W_oo
symmetry+zero-diagonal preservation across crossover/mutation, masked
entries never drifting away from zero, EP-epoch budget accounting, and a
small XOR-scale end-to-end run.
"""

from __future__ import annotations

import time

import numpy as np

from oscnet.optimization import topology as topo
from oscnet.optimization.memetic import (
    EPRecipe,
    MemeticConfig,
    MemeticOptimizer,
    crossover,
    mutate,
)


def _xor_data(seed=0, n=24):
    rng = np.random.default_rng(seed)
    X = rng.uniform(0, 2 * np.pi, size=(n, 2))
    bits = (X > np.pi).astype(int)
    y = (bits[:, 0] ^ bits[:, 1]).astype(int)
    return X, y


def _small_recipe():
    return EPRecipe(steps_free=10, steps_nudge=5)


def test_population_size_maintained_across_generations():
    X, y = _xor_data()
    cfg = MemeticConfig(n_pop=7, n_elite=2, e_ep=1, g_max=5, seed=0)
    opt = MemeticOptimizer(n_in=2, n_h=2, n_out=1, X=X, y=y, config=cfg, recipe=_small_recipe())
    result = opt.run()
    assert len(result.final_population) == 7
    assert len(result.final_losses) == 7
    for rec in result.history:
        # every generation's reported population produced exactly n_pop losses
        pass  # history only carries summary stats, checked via final_population above


def test_elitism_monotonicity_best_loss_non_increasing():
    X, y = _xor_data(seed=1)
    cfg = MemeticConfig(n_pop=8, n_elite=2, e_ep=2, g_max=8, seed=3, mutation_rate=0.3, sigma0=0.5)
    opt = MemeticOptimizer(n_in=2, n_h=2, n_out=1, X=X, y=y, config=cfg, recipe=_small_recipe())
    result = opt.run()
    best_losses = [h.best_loss for h in result.history]
    # L-bar is minimized: the running best (population minimum) must never
    # get WORSE (never increase) from one generation to the next.
    for a, b in zip(best_losses, best_losses[1:]):
        assert b <= a + 1e-9


def test_reproducibility_with_fixed_seed():
    X, y = _xor_data(seed=2)
    cfg = MemeticConfig(n_pop=6, n_elite=1, e_ep=1, g_max=4, seed=42)
    opt1 = MemeticOptimizer(n_in=2, n_h=2, n_out=1, X=X, y=y, config=cfg, recipe=_small_recipe())
    opt2 = MemeticOptimizer(n_in=2, n_h=2, n_out=1, X=X, y=y, config=cfg, recipe=_small_recipe())
    r1 = opt1.run()
    r2 = opt2.run()
    assert np.isclose(r1.best_loss, r2.best_loss)
    for k in r1.best_P:
        assert np.allclose(r1.best_P[k], r2.best_P[k])
    assert [h.best_loss for h in r1.history] == [h.best_loss for h in r2.history]


def test_symmetry_and_zero_diagonal_preserved_with_hh_oo_active():
    spec = topo.build_emax(n_in=2, n_h=3, n_out=2)
    rng = np.random.default_rng(7)
    z = topo.random_feasible_z(spec, rng, rho0=0.6)
    masks = topo.z_to_masks(spec, z)

    X, y = _xor_data(seed=3)
    # y currently binary for a 1-output XOR net; make it compatible with n_out=2
    y = y  # keep 0/1 labels, n_out=2 one-hot target_phase handles any label < n_out

    cfg = MemeticConfig(n_pop=6, n_elite=1, e_ep=1, g_max=5, seed=5, mutation_rate=0.5, sigma0=0.6)
    opt = MemeticOptimizer(
        n_in=2, n_h=3, n_out=2, X=X, y=y, config=cfg, recipe=_small_recipe(),
        masks=masks, use_hh=True, use_oo=True,
    )
    result = opt.run()

    for P in result.final_population:
        for key in ("W_hh", "W_oo"):
            W = P[key]
            assert np.allclose(W, W.T), f"{key} not symmetric"
            assert np.allclose(np.diag(W), 0.0), f"{key} has nonzero diagonal"


def test_masked_entries_never_drift_across_crossover_and_mutation():
    spec = topo.build_emax(n_in=3, n_h=3, n_out=2)
    rng = np.random.default_rng(11)
    z = topo.random_feasible_z(spec, rng, rho0=0.4)
    masks = topo.z_to_masks(spec, z)

    X, y = _xor_data(seed=4, n=20)
    X = np.concatenate([X, rng.uniform(0, 2 * np.pi, size=(20, 1))], axis=1)  # pad to n_in=3

    cfg = MemeticConfig(n_pop=6, n_elite=1, e_ep=1, g_max=6, seed=9, mutation_rate=0.7, sigma0=1.0)
    opt = MemeticOptimizer(
        n_in=3, n_h=3, n_out=2, X=X, y=y, config=cfg, recipe=_small_recipe(),
        masks=masks, use_hh=True, use_oo=True,
    )
    result = opt.run()

    for P in result.final_population:
        assert np.allclose(P["W_ih"][~masks["mask_ih"]], 0.0)
        assert np.allclose(P["W_io"][~masks["mask_io"]], 0.0)
        assert np.allclose(P["W_ho"][~masks["mask_ho"]], 0.0)
        assert np.allclose(P["W_hh"][~masks["mask_hh"]], 0.0)
        assert np.allclose(P["W_oo"][~masks["mask_oo"]], 0.0)

    # Also check the crossover/mutate primitives directly (unit-level), not
    # only after a full run, isolating the two operators from the EP step.
    P1 = opt._init_individual(seed=1)
    P2 = opt._init_individual(seed=2)
    rng2 = np.random.default_rng(0)
    c1, c2 = crossover(P1, P2, rng2, p_crossover=1.0, masks=masks)
    for c in (c1, c2):
        assert np.allclose(c["W_ih"][~masks["mask_ih"]], 0.0)
        assert np.allclose(c["W_hh"][~masks["mask_hh"]], 0.0)
    m1 = mutate(c1, rng2, rate=1.0, sigma=0.5, masks=masks)
    assert np.allclose(m1["W_ih"][~masks["mask_ih"]], 0.0)
    assert np.allclose(m1["W_hh"][~masks["mask_hh"]], 0.0)
    assert np.allclose(np.diag(m1["W_hh"]), 0.0)
    assert np.allclose(m1["W_hh"], m1["W_hh"].T)


def test_total_ep_epoch_budget_accounting():
    X, y = _xor_data(seed=5)
    cfg = MemeticConfig(n_pop=6, n_elite=2, e_ep=3, g_max=4, seed=1)
    opt = MemeticOptimizer(n_in=2, n_h=2, n_out=1, X=X, y=y, config=cfg, recipe=_small_recipe())
    result = opt.run()

    # Nominal (text's own worst-case formula, Sec. hibrido "Costo
    # computacional"): N_pop * E_EP * G_max epochs, assuming the WHOLE
    # population is retrained every generation.
    assert result.nominal_ep_epochs == cfg.n_pop * cfg.e_ep * cfg.g_max

    # Actual epochs spent under this module's design (elites frozen, EP only
    # applied "at birth" -- see memetic.py module docstring, decision 4):
    # initial population (n_pop individuals) + per generation only the
    # non-elite offspring created.
    n_offspring_per_gen = cfg.n_pop - cfg.n_elite
    expected = cfg.n_pop * cfg.e_ep + cfg.g_max * n_offspring_per_gen * cfg.e_ep
    assert result.total_ep_epochs == expected
    # Actual spend must never exceed the nominal worst-case bound.
    assert result.total_ep_epochs <= result.nominal_ep_epochs
    assert result.history[-1].total_ep_epochs == result.total_ep_epochs


def test_small_xor_run_is_fast_and_sane():
    X, y = _xor_data(seed=6, n=24)
    cfg = MemeticConfig(n_pop=6, n_elite=2, e_ep=2, g_max=6, seed=0)
    opt = MemeticOptimizer(n_in=2, n_h=2, n_out=1, X=X, y=y, config=cfg, recipe=_small_recipe())

    t0 = time.time()
    result = opt.run()
    elapsed = time.time() - t0

    assert elapsed < 5.0
    assert 0.0 <= result.best_loss < 2.0  # cost is bounded (sum of 1-cos over n_out=1)
    assert 0.0 <= result.best_accuracy <= 1.0
    # not a completely pathological/random result: loss should be no worse
    # than the very first generation's population mean.
    assert result.best_loss <= result.history[0].mean_loss + 1e-9
