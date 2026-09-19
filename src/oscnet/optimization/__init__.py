"""Architecture/topology search for oscillator networks (A5.2).

Where A5.1 (``oscnet.experiments.general_ep``) optimizes the *continuous*
parameters lambda=(K,b) of a *fixed* topology via Equilibrium Propagation,
this package optimizes the *discrete* topology/architecture a=(E(a), N_h)
itself (Def. `arquitectura`), treating EP as an inner-level black box that
produces lambda*(a) for each candidate a (the bilevel problem of Eq.
`problema-anidado`). Architecture search here fixes N_I, N_h, N_O and
searches over which edges E(a) exist within the tripartite admissible
superset E_max (Eq. `emax-tripartito`); it never touches lambda directly.

Modules
-------
``topology``    E_max construction, binary encode/decode, feasibility
                (A_fact) and repair, the add/remove/rewire-edge neighborhood
                operators.
``evaluation``  Multi-fidelity evaluator: decodes z -> masks -> calls
                ``general_ep`` to obtain lambda*(a) -> scalarizes into
                J(a) (Eq. `suma-ponderada`); shared ``EvaluationBudget``.
``genetic``     ``PopulationOptimizer`` (GA): tournament selection, block
                crossover, bit-flip mutation + repair, elitism, diversity.
``trajectory``  ``TrajectoryOptimizer`` (SA): add/remove/rewire moves,
                Metropolis acceptance, geometric cooling.
``hybrid``      ``HybridOptimizer``: Scheme A (GA then SA refinement) and
                Scheme B (SA interleaved every few GA generations), both
                built on the GA/SA public API above (no reimplementation).

Minimal usage
-------------
::

    import numpy as np
    from oscnet.optimization import (
        build_emax, ArchitectureEvaluator, FAST, EvaluationBudget,
        GAConfig, PopulationOptimizer, SAConfig, TrajectoryOptimizer,
        HybridConfig, HybridOptimizer,
    )

    spec = build_emax(n_in=2, n_h=2, n_out=1)          # XOR-sized E_max
    budget = EvaluationBudget(max_evals=200)
    evaluator = ArchitectureEvaluator(spec, X, y, fidelity=FAST, budget=budget)

    ga = PopulationOptimizer(spec, evaluator, GAConfig(pop_size=12, g_max=10, seed=0))
    ga_result = ga.run()

    sa = TrajectoryOptimizer(spec, evaluator, SAConfig(max_iters=100, seed=0))
    sa_result = sa.run()

    hybrid = HybridOptimizer(spec, evaluator, GAConfig(pop_size=12, g_max=10),
                              SAConfig(max_iters=20), HybridConfig(scheme="B"))
    hybrid_result = hybrid.run()

    best = evaluator(ga_result.best_z)  # re-evaluate the winner, inspect best.J

Picking a fidelity: use ``FAST`` for GA/SA inner-loop search (few EP epochs,
small subsample, short relaxation -- cheap but noisy), ``STANDARD`` for
promoting/refining shortlisted candidates, and ``FULL`` only for the final
reported evaluation of the winning architecture (Sec. `evaluacion-costo`);
never compare architectures found under different fidelities without a
final common-fidelity pass, per that section's explicit warning.
"""

from __future__ import annotations

from .evaluation import (
    FAST,
    FIDELITIES,
    FULL,
    STANDARD,
    ArchitectureEvaluator,
    CountingEvaluator,
    EvalResult,
    EvaluationBudget,
    FidelityConfig,
    SuccessiveHalvingConfig,
    SuccessiveHalvingEvaluator,
    as_J,
    free_to_full_K,
    grounded_laplacian,
    spectral_margin,
    structural_prefilter,
    train_architecture_memetic,
)
from .genetic import GAConfig, GAResult, GenerationRecord, PopulationOptimizer
from .hybrid import HybridConfig, HybridOptimizer, HybridResult
from .memetic import (
    EPRecipe,
    MemeticConfig,
    MemeticGenerationRecord,
    MemeticOptimizer,
    MemeticResult,
    crossover as memetic_crossover,
    mutate as memetic_mutate,
)
from .topology import (
    Architecture,
    TopologySpec,
    add_edge,
    build_emax,
    decode,
    encode,
    is_feasible,
    random_architecture,
    random_feasible_z,
    remove_edge,
    repair,
    rewire_edge,
    z_to_masks,
)
from .trajectory import SAConfig, SAResult, SAStepRecord, TrajectoryOptimizer, metropolis_accept
from .topology_layered import (
    LayeredArchitecture,
    LayeredArchitectureEvaluator,
    LayeredEvalResult,
    LayeredGAResult,
    LayeredGenotype,
    LayeredPopulationOptimizer,
    LayeredSAResult,
    LayeredTopologySpec,
    LayeredTrajectoryOptimizer,
    build_layered_emax,
)
from . import topology_layered

__all__ = [
    "Architecture", "TopologySpec", "build_emax", "encode", "decode",
    "is_feasible", "repair", "random_architecture", "random_feasible_z",
    "add_edge", "remove_edge", "rewire_edge", "z_to_masks",
    "FidelityConfig", "FAST", "STANDARD", "FULL", "FIDELITIES",
    "ArchitectureEvaluator", "CountingEvaluator", "EvalResult",
    "EvaluationBudget", "as_J", "grounded_laplacian", "spectral_margin",
    "free_to_full_K", "SuccessiveHalvingConfig", "SuccessiveHalvingEvaluator",
    "structural_prefilter", "train_architecture_memetic",
    "GAConfig", "GAResult", "GenerationRecord", "PopulationOptimizer",
    "SAConfig", "SAResult", "SAStepRecord", "TrajectoryOptimizer", "metropolis_accept",
    "HybridConfig", "HybridOptimizer", "HybridResult",
    "EPRecipe", "MemeticConfig", "MemeticGenerationRecord", "MemeticOptimizer",
    "MemeticResult", "memetic_crossover", "memetic_mutate",
    "LayeredArchitecture", "LayeredArchitectureEvaluator", "LayeredEvalResult",
    "LayeredGAResult", "LayeredGenotype", "LayeredPopulationOptimizer",
    "LayeredSAResult", "LayeredTopologySpec", "LayeredTrajectoryOptimizer",
    "build_layered_emax", "topology_layered",
]
