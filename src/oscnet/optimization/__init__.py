"""Architecture search for oscillator networks.

Where ``oscnet.experiments.general_ep`` trains the continuous parameters
(K, b) of a fixed topology with Equilibrium Propagation, this package
searches the discrete architecture itself, using EP training as the inner
evaluation of each candidate.

Modules
-------
``topology``      E_max construction for a flat tripartite network, binary
                  encode/decode, feasibility and repair, and the
                  add/remove/rewire-edge neighbourhood operators.
``moead_layers``  Layered architecture representation (``LayeredSpace``,
                  ``LayeredArch``) and the multi-objective search
                  ``LayeredMOEAD`` (MOEA/D with Tchebycheff decomposition),
                  plus its helpers: weight vectors, neighbourhoods,
                  Pareto archive, hypervolume and polynomial mutation.
"""

from __future__ import annotations

from . import moead_layers, topology
from .moead_layers import (
    LayeredArch,
    LayeredMOEAD,
    LayeredSpace,
    MOEADLayersConfig,
    MOEADLayersState,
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

__all__ = [
    "topology", "moead_layers",
    "Architecture", "TopologySpec", "build_emax", "encode", "decode",
    "is_feasible", "repair", "random_architecture", "random_feasible_z",
    "add_edge", "remove_edge", "rewire_edge", "z_to_masks",
    "LayeredArch", "LayeredSpace", "LayeredMOEAD",
    "MOEADLayersConfig", "MOEADLayersState",
]
