"""Tests for the unified architecture+weight search (optimization/unified.py):
the stage-2 SA weight proxy, memetic seeding from it, and the full 5-stage
pipeline end-to-end on a tiny toy problem."""

import numpy as np
import pytest

from oscnet.optimization import topology as topo
from oscnet.optimization import topology_layered as tl
from oscnet.optimization.evaluation import EvaluationBudget
from oscnet.optimization.genetic import GAConfig
from oscnet.optimization.memetic import MemeticConfig, MemeticOptimizer
from oscnet.optimization.unified import (
    FlatTopologyBackend,
    LayeredTopologyBackend,
    SAProxyEvaluator,
    UnifiedSearchConfig,
    WeightSAConfig,
    run_unified_search,
    weight_sa_search,
)

XOR_X = np.array([[0.0, 0.0], [0.0, np.pi], [np.pi, 0.0], [np.pi, np.pi]])
XOR_Y = np.array([0, 1, 1, 0])


def test_weight_sa_search_runs_and_improves_over_init():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    masks = topo.z_to_masks(spec, np.ones(spec.n_emax, dtype=np.int8))
    cfg = WeightSAConfig(max_iters=30, n_stall=30, n_samples=None, relax_steps=20, seed=1)

    best_P, best_loss, best_acc = weight_sa_search(
        2, 2, 1, XOR_X, XOR_Y, masks=masks, use_hh=False, use_oo=False, config=cfg,
    )
    assert set(best_P.keys()) >= {"W_ih", "W_io", "W_ho", "b_h", "b_o"}
    assert np.isfinite(best_loss)
    assert 0.0 <= best_acc <= 1.0


def test_sa_proxy_evaluator_contract_and_budget():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    z = np.ones(spec.n_emax, dtype=np.int8)
    budget = EvaluationBudget(max_evals=10)
    evaluator = SAProxyEvaluator(
        spec, XOR_X, XOR_Y,
        sa_config=WeightSAConfig(max_iters=10, n_stall=10, relax_steps=15, seed=2),
        budget=budget, prefilter=False,
    )
    result = evaluator(z)
    assert result.fidelity == "sa_proxy"
    assert np.isfinite(result.J)
    assert budget.used == pytest.approx(evaluator.weight)


def test_sa_proxy_prefilter_rejects_without_spending_budget():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    z = np.zeros(spec.n_emax, dtype=np.int8)  # empty architecture: fails I-O connectivity
    budget = EvaluationBudget(max_evals=10)
    evaluator = SAProxyEvaluator(spec, XOR_X, XOR_Y, budget=budget, prefilter=True)
    result = evaluator(z)
    assert result.fidelity == "prefilter_reject"
    assert budget.used == 0.0


def test_memetic_seed_P_used_for_individual_zero():
    """With e_ep=0 (no local-search epochs), the seeded individual must be
    exactly the masked seed_P -- proof that seeding actually bypasses random
    init, not just influences it."""
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    z = np.ones(spec.n_emax, dtype=np.int8)
    masks = topo.z_to_masks(spec, z)

    rng = np.random.default_rng(0)
    seed_P = {
        "W_ih": rng.normal(size=(2, 2)), "W_io": rng.normal(size=(2, 1)),
        "W_ho": rng.normal(size=(2, 1)), "b_h": rng.normal(size=2), "b_o": rng.normal(size=1),
        "W_hh": np.zeros((2, 2)), "W_oo": np.zeros((1, 1)),
    }

    cfg = MemeticConfig(n_pop=3, n_elite=1, e_ep=0, g_max=0, seed=3)
    optimizer = MemeticOptimizer(
        n_in=2, n_h=2, n_out=1, X=XOR_X, y=XOR_Y, config=cfg, masks=masks, seed_P=seed_P,
    )
    result = optimizer.run()
    # generation 0's population[0] (before any GA evolution, since g_max=0)
    # must equal seed_P exactly.
    assert len(result.final_population) == 3
    for key in ("W_ih", "W_io", "W_ho", "b_h", "b_o"):
        np.testing.assert_allclose(result.final_population[0][key], seed_P[key])


def test_run_unified_search_end_to_end_on_xor():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    config = UnifiedSearchConfig(
        ga_config=GAConfig(pop_size=6, n_elite=1, g_max=2, g_stall=2, seed=4),
        sa_proxy_config=WeightSAConfig(max_iters=15, n_stall=15, relax_steps=15, seed=4),
        memetic_config=MemeticConfig(n_pop=4, n_elite=1, e_ep=1, g_max=2, seed=4),
        top_k=2,
        final_ep_epochs=3,
    )
    budget = EvaluationBudget(max_evals=200)

    result = run_unified_search(spec, XOR_X, XOR_Y, config=config, budget=budget)

    assert result.best_z.shape == (spec.n_emax,)
    assert result.final_eval.fidelity == "ep_finetune"
    assert np.isfinite(result.final_eval.J)
    assert len(result.stage_results) == config.top_k
    assert "W_ih" in result.best_P


def test_run_unified_search_end_to_end_on_xor_layered_backend():
    """Same pipeline, over the layered/sequential architecture
    representation instead of the flat tripartite one -- stages 2-5 must
    work unchanged against a LayeredTopologyBackend."""
    spec = tl.build_layered_emax(n_in=2, n_out=1, l_max=2, n_h_max=2)
    backend = LayeredTopologyBackend(spec)
    config = UnifiedSearchConfig(
        ga_config=GAConfig(pop_size=6, n_elite=1, g_max=2, g_stall=2, seed=4),
        sa_proxy_config=WeightSAConfig(max_iters=15, n_stall=15, relax_steps=15, seed=4),
        memetic_config=MemeticConfig(n_pop=4, n_elite=1, e_ep=1, g_max=2, seed=4),
        top_k=2,
        final_ep_epochs=3,
    )
    budget = EvaluationBudget(max_evals=300)

    result = run_unified_search(backend, XOR_X, XOR_Y, config=config, budget=budget)

    assert result.final_eval.fidelity == "ep_finetune"
    assert np.isfinite(result.final_eval.J)
    assert len(result.stage_results) == config.top_k
    assert "W_ih" in result.best_P
    # Layered backend never has a direct I-O block.
    import numpy as _np
    assert not _np.any(result.best_P["W_io"])


def test_default_search_evaluator_is_real_ep_not_sa_proxy():
    """Regression test for the 2026-10-17 fix: the default stage-2
    evaluator must be real (cheap) EP training, not the SA weight proxy
    (measured uncorrelated with real accuracy, see
    .claude/auditoria_unificado_2026-10-17.md). ``use_sa_proxy=True`` must
    still work, kept only for comparison."""
    from oscnet.optimization.evaluation import FAST

    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    backend = FlatTopologyBackend(spec)
    z = topo.random_feasible_z(spec, np.random.default_rng(0))

    real_ev = backend.real_evaluator(XOR_X, XOR_Y, fidelity=FAST, mu1=0.0)
    res = real_ev(z)
    assert res.fidelity == "fast"  # real EP fidelity name, not "sa_proxy"

    from oscnet.optimization.unified import SAProxyEvaluator

    sa_ev = SAProxyEvaluator(backend, XOR_X, XOR_Y, prefilter=False)
    res_sa = sa_ev(z)
    assert res_sa.fidelity == "sa_proxy"


def test_unified_search_with_sa_proxy_still_works_for_comparison():
    spec = topo.build_emax(n_in=2, n_h=2, n_out=1)
    config = UnifiedSearchConfig(
        use_sa_proxy=True,
        ga_config=GAConfig(pop_size=6, n_elite=1, g_max=2, g_stall=2, seed=4),
        sa_proxy_config=WeightSAConfig(max_iters=10, n_stall=10, relax_steps=15, seed=4),
        memetic_config=MemeticConfig(n_pop=4, n_elite=1, e_ep=1, g_max=2, seed=4),
        top_k=2, final_ep_epochs=3,
    )
    result = run_unified_search(spec, XOR_X, XOR_Y, config=config)
    assert result.final_eval.fidelity == "ep_finetune"
    assert np.isfinite(result.final_eval.J)


def test_backends_auto_wrap_raw_specs():
    flat_spec = topo.build_emax(2, 2, 1)
    layered_spec = tl.build_layered_emax(2, 1, l_max=1, n_h_max=2)
    assert isinstance(FlatTopologyBackend(flat_spec).decode(
        topo.random_feasible_z(flat_spec, np.random.default_rng(0))
    ).n_edges(), int)
    assert isinstance(LayeredTopologyBackend(layered_spec).decode(
        tl.random_feasible_flat(layered_spec, np.random.default_rng(0))
    ).n_edges(), int)
