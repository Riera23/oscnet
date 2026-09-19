"""Layered/sequential architecture search -- a real EXTENSION of A5.2's
tripartite model (see ``cambios.md``, entry "Estructura en capas multiples",
2026-09-08). Not derived from ``docs/actividad_5_2.tex``, which defines a
single tripartite partition V_I u V_H u V_O (Def. `arquitectura`, Eq.
`emax-tripartito`): this module adds a *parallel*, strictly additive
representation for I -> H_1 -> ... -> H_L -> O sequential chains where both
the number of hidden layers L and each layer's width are search variables.
It does not touch, alter, or depend on ``topology.py``'s flat
``TopologySpec``/``Architecture`` at all -- both coexist.

Encoding ("supernet + activity mask", per cambios.md): fix external capacity
hyperparameters ``l_max`` (max number of hidden layers) and ``n_h_max`` (max
width per layer) -- NOT searched, just bounds on the fixed-length genotype,
exactly like plain ``n_h`` bounds the flat model. A candidate's genotype is
then three fixed-length parts (``LayeredGenotype``):

1. ``layer_active in {0,1}^l_max``     -- which potential layer slots exist.
2. ``node_active in {0,1}^(l_max,n_h_max)`` -- which nodes exist per slot.
3. ``z in {0,1}^|E_max_layered|``      -- edge bits over intra-layer blocks
   (one H_l-H_l per slot), strictly-consecutive inter-hidden blocks
   (H_l-H_{l+1} for adjacent slots only, never a skip), and a direct
   I-H_l / H_l-O block per slot (see the "any entry/any exit" deviation
   documented in ``LayeredTopologySpec.__post_init__`` and in cambios.md --
   needed so variable depth L stays functional; a single fixed I-H_0 and
   H_{l_max-1}-O anchor would force full activation of every slot whenever
   L_max>1). No O-O, no I-I, no flat-model I-O skip block.

An edge bit is only "live" (actually wired into the network) if z_e=1 AND
both endpoint nodes are present (I/O nodes always present; H node (l,h)
present iff layer l is active AND node h is active within it) -- raw bits
for absent endpoints are kept (not cleared) so GA mutation/crossover can
"remember" them across generations, mirroring Def. `codificacion-mixta`'s
K_ij rationale, but they are always masked to zero when building masks for
``general_ep``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from typing import Iterable

import numpy as np

from oscnet.experiments import general_ep as ep

from .evaluation import EvaluationBudget, FidelityConfig, STANDARD

Node = tuple  # ("I", i) | ("O", o) | ("H", layer, h)
Edge = tuple[Node, Node]


def _canon(e: Edge) -> Edge:
    a, b = e
    return (a, b) if a <= b else (b, a)


# ---------------------------------------------------------------------------
# Spec: fixed capacities (l_max, n_h_max) and the derived E_max_layered
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LayeredTopologySpec:
    n_in: int
    n_out: int
    l_max: int
    n_h_max: int
    edges: tuple[Edge, ...] = field(init=False, repr=False, compare=False)
    block_slices: dict[str, tuple[int, int]] = field(init=False, repr=False, compare=False)
    block_order: tuple[str, ...] = field(init=False, repr=False, compare=False)
    intra_blocks: tuple[str, ...] = field(init=False, repr=False, compare=False)
    inter_blocks: tuple[str, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if self.l_max < 1:
            raise ValueError("l_max must be >= 1")
        edges: list[Edge] = []
        slices: dict[str, tuple[int, int]] = {}

        def block(name: str, pairs: Iterable[Edge]) -> None:
            start = len(edges)
            edges.extend(_canon(e) for e in pairs)
            slices[name] = (start, len(edges))

        intra_blocks = []
        for l in range(self.l_max):
            name = f"INTRA{l}"
            intra_blocks.append(name)
            block(name, (((("H", l, i), ("H", l, j))) for i, j in combinations(range(self.n_h_max), 2)))

        # Inter-layer blocks. Deviation from the literal "L_max+1 blocks,
        # I only anchors slot 0, O only anchors slot L_max-1" phrasing --
        # documented in cambios.md ("Estructura en capas multiples"): with
        # a SINGLE fixed I-H_0 block and a single fixed H_{Lmax-1}-O block,
        # any layer_active configuration that does not activate *every*
        # slot from 0 to l_max-1 severs I-O connectivity entirely (deviating
        # slots in the middle, or dropping either literal endpoint slot,
        # leaves no route at all since only the two fixed anchor blocks
        # touch I/O) -- which would force full activation after repair and
        # make ``layer_active`` numerically inert. To keep variable depth L
        # actually functional, every potential slot gets its own direct
        # I-H_l and H_l-O block (an "any entry/any exit" supernet), while
        # hidden-to-hidden propagation stays strictly consecutive (only
        # H_l-H_{l+1} for adjacent l, never a skip) -- "solo consecutivas"
        # is preserved for the hidden chain itself, which is what the
        # no-skip-connections requirement is actually about.
        inter_blocks = []
        for l in range(self.l_max):
            name = f"IH{l}"
            inter_blocks.append(name)
            block(name, ((("I", i), ("H", l, h)) for i in range(self.n_in) for h in range(self.n_h_max)))
        for l in range(self.l_max - 1):
            name = f"HH{l}_{l + 1}"
            inter_blocks.append(name)
            block(name, ((("H", l, i), ("H", l + 1, j)) for i in range(self.n_h_max) for j in range(self.n_h_max)))
        for l in range(self.l_max):
            name = f"HO{l}"
            inter_blocks.append(name)
            block(name, ((("H", l, h), ("O", o)) for h in range(self.n_h_max) for o in range(self.n_out)))

        object.__setattr__(self, "edges", tuple(edges))
        object.__setattr__(self, "block_slices", slices)
        object.__setattr__(self, "intra_blocks", tuple(intra_blocks))
        object.__setattr__(self, "inter_blocks", tuple(inter_blocks))
        object.__setattr__(self, "block_order", tuple(intra_blocks) + tuple(inter_blocks))

    @property
    def n_emax(self) -> int:
        return len(self.edges)

    @property
    def n_h_flat(self) -> int:
        """Flattened hidden-node capacity l_max*n_h_max -- the size of the
        single ``theta_h`` layer ``general_ep`` is given (option (a) of the
        wiring decision in cambios.md)."""
        return self.l_max * self.n_h_max

    def h_offset(self, l: int) -> int:
        """Flattened index offset of layer slot ``l``'s first node."""
        return l * self.n_h_max

    def edge_index(self) -> dict[Edge, int]:
        return {_canon(e): k for k, e in enumerate(self.edges)}

    # ---- genotype geometry (for pack/unpack and GA crossover units) ------

    @property
    def n_layer_active(self) -> int:
        return self.l_max

    @property
    def n_node_active(self) -> int:
        return self.l_max * self.n_h_max

    @property
    def n_geno(self) -> int:
        """Total length of the flat packed genotype (layer_active +
        node_active + z)."""
        return self.n_layer_active + self.n_node_active + self.n_emax

    def geno_block_slices(self) -> dict[str, tuple[int, int]]:
        """All crossover units over the FLAT packed genotype: 1 layer_active
        block, l_max node_active blocks (one per slot), l_max intra edge
        blocks, l_max+1 inter edge blocks -- 3*l_max+2 blocks total."""
        slices: dict[str, tuple[int, int]] = {}
        pos = 0
        slices["LAYER_ACTIVE"] = (pos, pos + self.n_layer_active)
        pos += self.n_layer_active
        for l in range(self.l_max):
            slices[f"NODE_ACTIVE{l}"] = (pos, pos + self.n_h_max)
            pos += self.n_h_max
        for name in self.block_order:
            s, e = self.block_slices[name]
            slices[name] = (pos + s, pos + e)
        return slices

    def geno_block_order(self) -> tuple[str, ...]:
        return ("LAYER_ACTIVE",) + tuple(f"NODE_ACTIVE{l}" for l in range(self.l_max)) + self.block_order


def build_layered_emax(n_in: int, n_out: int, l_max: int, n_h_max: int) -> LayeredTopologySpec:
    return LayeredTopologySpec(n_in=n_in, n_out=n_out, l_max=l_max, n_h_max=n_h_max)


# ---------------------------------------------------------------------------
# Genotype: (layer_active, node_active, z) and flat pack/unpack
# ---------------------------------------------------------------------------


@dataclass
class LayeredGenotype:
    layer_active: np.ndarray  # bool (l_max,)
    node_active: np.ndarray  # bool (l_max, n_h_max)
    z: np.ndarray  # int8 (n_emax,) raw edge bits (unmasked)

    def copy(self) -> "LayeredGenotype":
        return LayeredGenotype(self.layer_active.copy(), self.node_active.copy(), self.z.copy())


def pack(spec: LayeredTopologySpec, geno: LayeredGenotype) -> np.ndarray:
    """Flatten (layer_active, node_active, z) into one 1-D int8 array, in
    the fixed order layer_active | node_active.flatten() | z -- used as the
    opaque "z" GA/SA operate on."""
    return np.concatenate([
        geno.layer_active.astype(np.int8),
        geno.node_active.astype(np.int8).flatten(),
        geno.z.astype(np.int8),
    ])


def unpack(spec: LayeredTopologySpec, flat: np.ndarray) -> LayeredGenotype:
    if len(flat) != spec.n_geno:
        raise ValueError(f"flat genotype has length {len(flat)}, expected {spec.n_geno}")
    a = spec.n_layer_active
    b = a + spec.n_node_active
    layer_active = flat[:a].astype(bool)
    node_active = flat[a:b].astype(bool).reshape(spec.l_max, spec.n_h_max)
    z = flat[b:].astype(np.int8)
    return LayeredGenotype(layer_active=layer_active, node_active=node_active, z=z)


# ---------------------------------------------------------------------------
# Architecture: genotype + masking logic (active subgraph)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LayeredArchitecture:
    spec: LayeredTopologySpec
    genotype: LayeredGenotype

    def active_layers(self) -> list[int]:
        return [l for l in range(self.spec.l_max) if self.genotype.layer_active[l]]

    def active_nodes(self, l: int) -> list[int]:
        if not self.genotype.layer_active[l]:
            return []
        return [h for h in range(self.spec.n_h_max) if self.genotype.node_active[l, h]]

    def is_present(self, node: Node) -> bool:
        if node[0] in ("I", "O"):
            return True
        _, l, h = node
        return bool(self.genotype.layer_active[l]) and bool(self.genotype.node_active[l, h])

    def present_nodes(self) -> list[Node]:
        nodes = [("I", i) for i in range(self.spec.n_in)]
        for l in self.active_layers():
            nodes += [("H", l, h) for h in self.active_nodes(l)]
        nodes += [("O", o) for o in range(self.spec.n_out)]
        return nodes

    def live_edges(self) -> frozenset[Edge]:
        edges = set()
        for k, e in enumerate(self.spec.edges):
            if self.genotype.z[k] and self.is_present(e[0]) and self.is_present(e[1]):
                edges.add(e)
        return frozenset(edges)

    def n_edges(self) -> int:
        return len(self.live_edges())

    def n_layers(self) -> int:
        return len(self.active_layers())

    def adjacency(self) -> dict[Node, set[Node]]:
        nodes = self.present_nodes()
        adj: dict[Node, set[Node]] = {n: set() for n in nodes}
        for a, b in self.live_edges():
            adj[a].add(b)
            adj[b].add(a)
        return adj

    def degrees(self) -> dict[Node, int]:
        adj = self.adjacency()
        return {n: len(v) for n, v in adj.items()}


def decode(spec: LayeredTopologySpec, flat: np.ndarray) -> LayeredArchitecture:
    return LayeredArchitecture(spec=spec, genotype=unpack(spec, flat))


def encode(arch: LayeredArchitecture) -> np.ndarray:
    return pack(arch.spec, arch.genotype)


# ---------------------------------------------------------------------------
# Feasibility and repair
# ---------------------------------------------------------------------------


def _reachable(adj: dict[Node, set[Node]], sources: Iterable[Node]) -> set[Node]:
    seen = set(sources) & set(adj.keys())
    stack = list(seen)
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def io_connectivity_ok(arch: LayeredArchitecture) -> bool:
    adj = arch.adjacency()
    n_in, n_out = arch.spec.n_in, arch.spec.n_out
    if n_in == 0 or n_out == 0:
        return True
    outputs = {("O", o) for o in range(n_out)}
    for i in range(n_in):
        reach = _reachable(adj, [("I", i)])
        if not outputs.issubset(reach):
            return False
    return True


def is_feasible(arch: LayeredArchitecture, delta_max: int | None = None, delta_min: int = 1) -> tuple[bool, list[str]]:
    violations: list[str] = []
    if not arch.active_layers():
        violations.append("no_active_layer")
        return False, violations
    for l in arch.active_layers():
        if not arch.active_nodes(l):
            violations.append(f"empty_layer:{l}")
    if violations:
        return False, violations
    degrees = arch.degrees()
    for node, d in degrees.items():
        if d < delta_min:
            violations.append(f"degree_min:{node}")
        if delta_max is not None and d > delta_max:
            violations.append(f"degree_max:{node}")
    if not io_connectivity_ok(arch):
        violations.append("io_connectivity")
    return (len(violations) == 0, violations)


def repair(
    arch: LayeredArchitecture,
    rng: np.random.Generator,
    delta_max: int | None = None,
    delta_min: int = 1,
    max_attempts: int = 5000,
) -> LayeredArchitecture:
    """Repairs, in order:

    1. No active layer at all -> activate one random layer + one random node
       in it (spec requirement: at least one hidden layer always active).
    2. Any active layer with zero active nodes -> activate one random node.
    3. Broken I-O connectivity / degree_min violations -> add minimal live
       edges (mirrors ``topology.repair``'s approach): flip an absent z bit
       whose endpoints are (now) both present. Since every slot has its own
       direct I-H_l/H_l-O block (see ``LayeredTopologySpec.__post_init__``),
       a single active layer -- at any slot position, not necessarily
       contiguous with others -- is always enough to restore a full I-O
       path; no forced activation of "gap" layers is needed.
    4. degree_max violations -> remove a non-bridge live edge.
    """
    geno = arch.genotype.copy()
    spec = arch.spec

    def cur() -> LayeredArchitecture:
        return LayeredArchitecture(spec=spec, genotype=geno)

    a = cur()
    if not a.active_layers():
        l0 = int(rng.integers(0, spec.l_max))
        geno.layer_active[l0] = True
        h0 = int(rng.integers(0, spec.n_h_max))
        geno.node_active[l0, h0] = True
        a = cur()

    for l in a.active_layers():
        if not a.active_nodes(l):
            h0 = int(rng.integers(0, spec.n_h_max))
            geno.node_active[l, h0] = True
    a = cur()

    idx = spec.edge_index()

    def set_bit_for(e: Edge, on: bool) -> None:
        geno.z[idx[_canon(e)]] = 1 if on else 0

    attempts = 0
    while attempts < max_attempts:
        attempts += 1
        a = cur()
        ok, violations = is_feasible(a, delta_max=delta_max, delta_min=delta_min)
        if ok:
            return a

        if any(v.startswith("no_active_layer") or v.startswith("empty_layer") for v in violations):
            # Should not happen after the steps above, but guard anyway.
            break

        deg_min_violations = [v for v in violations if v.startswith("degree_min:")]
        conn_violation = "io_connectivity" in violations
        deg_max_violations = [v for v in violations if v.startswith("degree_max:")]

        added = False
        if deg_min_violations or conn_violation:
            present = set(a.present_nodes())
            candidates = [
                e for e in spec.edges
                if e[0] in present and e[1] in present and not geno.z[idx[_canon(e)]]
            ]
            rng.shuffle(candidates)
            for e in candidates:
                u, v = e
                if delta_max is not None:
                    deg = a.degrees()
                    if deg.get(u, 0) >= delta_max or deg.get(v, 0) >= delta_max:
                        continue
                set_bit_for(e, True)
                added = True
                break
        elif deg_max_violations:
            node = _parse_layered_node(deg_max_violations[0].split(":", 1)[1])
            incident = [e for e in a.live_edges() if e[0] == node or e[1] == node]
            rng.shuffle(incident)
            for e in incident:
                trial_z = geno.z.copy()
                trial_z[idx[_canon(e)]] = 0
                trial = LayeredArchitecture(spec=spec, genotype=LayeredGenotype(geno.layer_active, geno.node_active, trial_z))
                if io_connectivity_ok(trial):
                    geno.z = trial_z
                    added = True
                    break
        if not added:
            break
    return cur()


def _parse_layered_node(s: str) -> Node:
    s = s.strip("()")
    parts = [p.strip().strip("'\"") for p in s.split(",")]
    if parts[0] == "H":
        return ("H", int(parts[1]), int(parts[2]))
    return (parts[0], int(parts[1]))


def random_genotype(spec: LayeredTopologySpec, rng: np.random.Generator, rho0: float = 0.3, p_layer: float = 0.6, p_node: float = 0.6) -> LayeredGenotype:
    layer_active = rng.random(spec.l_max) < p_layer
    node_active = rng.random((spec.l_max, spec.n_h_max)) < p_node
    z = (rng.random(spec.n_emax) < rho0).astype(np.int8)
    return LayeredGenotype(layer_active=layer_active, node_active=node_active, z=z)


def random_feasible_flat(
    spec: LayeredTopologySpec, rng: np.random.Generator, rho0: float = 0.3,
    delta_max: int | None = None, delta_min: int = 1,
) -> np.ndarray:
    geno = random_genotype(spec, rng, rho0=rho0)
    arch = LayeredArchitecture(spec=spec, genotype=geno)
    arch = repair(arch, rng, delta_max=delta_max, delta_min=delta_min)
    return encode(arch)


# ---------------------------------------------------------------------------
# Masks for general_ep: flatten the layered chain into ONE theta_h of size
# l_max*n_h_max (wiring decision (a) of cambios.md) -- W_ih/W_ho/W_hh built
# as block-structured masked matrices over that flattened space; the mask
# only ever sets bits for (a) live intra-layer edges within a slot's own
# offset range, and (b) live inter-layer edges between *adjacent* slots'
# offset ranges, so ``general_ep``'s existing single-hidden-layer dynamics
# reproduce the sequential-consecutive-only chain with zero changes to
# general_ep.py itself. use_io=False, use_oo=False always (dropped blocks).
# ---------------------------------------------------------------------------


def z_to_masks(spec: LayeredTopologySpec, flat: np.ndarray) -> dict[str, np.ndarray]:
    arch = decode(spec, flat)
    n_flat = spec.n_h_flat
    mask_ih = np.zeros((spec.n_in, n_flat), dtype=bool)
    mask_ho = np.zeros((n_flat, spec.n_out), dtype=bool)
    mask_hh = np.zeros((n_flat, n_flat), dtype=bool)

    for e in arch.live_edges():
        u, v = e
        if {u[0], v[0]} == {"I", "H"}:
            i_node = u if u[0] == "I" else v
            h_node = u if u[0] == "H" else v
            i = i_node[1]
            l, h = h_node[1], h_node[2]
            mask_ih[i, spec.h_offset(l) + h] = True
        elif {u[0], v[0]} == {"H", "O"}:
            h_node = u if u[0] == "H" else v
            o_node = u if u[0] == "O" else v
            l, h = h_node[1], h_node[2]
            o = o_node[1]
            mask_ho[spec.h_offset(l) + h, o] = True
        elif u[0] == "H" and v[0] == "H":
            l1, h1 = u[1], u[2]
            l2, h2 = v[1], v[2]
            f1, f2 = spec.h_offset(l1) + h1, spec.h_offset(l2) + h2
            mask_hh[f1, f2] = mask_hh[f2, f1] = True
        else:
            raise AssertionError(f"unexpected live edge block for {e}")
    return {"mask_ih": mask_ih, "mask_ho": mask_ho, "mask_hh": mask_hh}


# ---------------------------------------------------------------------------
# Neighborhood operators (SA): add/remove/rewire edge (over live-relevant
# bits) plus activity-toggle moves (toggle a node, toggle a layer) -- the
# latter are an EXTENSION beyond ``topology.py``'s operator set, needed here
# because otherwise SA could never change L or per-layer width at all (see
# cambios.md). Unlike ``topology.py``'s pre-check-before-accept style, these
# operators propose-then-repair (repair() restores feasibility
# unconditionally afterward) -- a documented simplification, since
# pre-checking feasibility of an activity toggle would require re-deriving
# the same BFS logic ``repair`` already does.
# ---------------------------------------------------------------------------


def toggle_node(geno: LayeredGenotype, rng: np.random.Generator) -> LayeredGenotype:
    g = geno.copy()
    l = int(rng.integers(0, g.node_active.shape[0]))
    h = int(rng.integers(0, g.node_active.shape[1]))
    g.node_active[l, h] = not g.node_active[l, h]
    return g


def toggle_layer(geno: LayeredGenotype, rng: np.random.Generator) -> LayeredGenotype:
    g = geno.copy()
    l = int(rng.integers(0, g.layer_active.shape[0]))
    g.layer_active[l] = not g.layer_active[l]
    return g


def flip_edge(geno: LayeredGenotype, rng: np.random.Generator) -> LayeredGenotype:
    g = geno.copy()
    k = int(rng.integers(0, len(g.z)))
    g.z[k] = 1 - g.z[k]
    return g


def propose_neighbor(
    spec: LayeredTopologySpec, flat: np.ndarray, rng: np.random.Generator,
    delta_max: int | None = None, delta_min: int = 1,
    p_edge: float = 0.6, p_node: float = 0.2, p_layer: float = 0.2,
) -> np.ndarray:
    """One SA proposal: pick an edge-flip or an activity-toggle move
    (weighted by ``p_edge``/``p_node``/``p_layer``), apply it, then repair
    to restore feasibility (see module docstring on the propose-then-repair
    choice)."""
    geno = unpack(spec, flat)
    weights = np.array([p_edge, p_node, p_layer], dtype=float)
    weights = weights / weights.sum()
    move = rng.choice(3, p=weights)
    if move == 0:
        new_geno = flip_edge(geno, rng)
    elif move == 1:
        new_geno = toggle_node(geno, rng)
    else:
        new_geno = toggle_layer(geno, rng)
    arch = LayeredArchitecture(spec=spec, genotype=new_geno)
    arch = repair(arch, rng, delta_max=delta_max, delta_min=delta_min)
    return encode(arch)


# ---------------------------------------------------------------------------
# GA-style block crossover + mutation over the flat packed genotype
# ---------------------------------------------------------------------------


def block_crossover(spec: LayeredTopologySpec, flat1: np.ndarray, flat2: np.ndarray, rng: np.random.Generator, p_c: float) -> tuple[np.ndarray, np.ndarray]:
    """Eq. `cruce-bloques` generalized: each of the 3*l_max+2 crossover
    units (layer_active, one node_active per slot, one intra edge block per
    slot, one inter edge block per adjacent pair) is inherited whole from
    one parent or the other."""
    c1, c2 = flat1.copy(), flat2.copy()
    if rng.random() >= p_c:
        return c1, c2
    slices = spec.geno_block_slices()
    for name in spec.geno_block_order():
        start, end = slices[name]
        if rng.random() < 0.5:
            c1[start:end], c2[start:end] = flat2[start:end].copy(), flat1[start:end].copy()
    return c1, c2


def mutate(
    spec: LayeredTopologySpec, flat: np.ndarray, rng: np.random.Generator, p_m: float,
    delta_max: int | None = None, delta_min: int = 1,
) -> np.ndarray:
    flips = rng.random(spec.n_geno) < p_m
    if not flips.any():
        return flat
    flat2 = flat.copy()
    flat2[flips] = 1 - flat2[flips]
    arch = decode(spec, flat2)
    arch = repair(arch, rng, delta_max=delta_max, delta_min=delta_min)
    return encode(arch)


# ---------------------------------------------------------------------------
# Evaluator: bilevel J(a) via general_ep, wired through the flattened
# theta_h masks above. Mirrors ``evaluation.ArchitectureEvaluator`` (same
# fidelity/budget contract, same J = loss + mu1*|E(a)|) but decodes the
# 3-part layered genotype instead of the flat tripartite one, and always
# calls ``general_ep`` with ``use_io=False, use_oo=False`` (both blocks are
# absent from this representation by design).
# ---------------------------------------------------------------------------


@dataclass
class LayeredEvalResult:
    flat: np.ndarray
    architecture: LayeredArchitecture
    fidelity: str
    loss: float
    accuracy: float
    n_edges: int
    n_layers: int
    J: float
    params: dict = field(repr=False, default_factory=dict)


@dataclass
class LayeredArchitectureEvaluator:
    spec: LayeredTopologySpec
    X: np.ndarray
    y: np.ndarray
    fidelity: FidelityConfig = STANDARD
    mu1: float = 0.01  # edge-count penalty weight
    mu1_layers: float = 0.0  # optional extra penalty on number of active layers
    seed: int = 0
    budget: EvaluationBudget | None = None
    eta: float = 0.5
    beta: float = 0.2

    def __call__(self, flat: np.ndarray) -> LayeredEvalResult:
        arch = decode(self.spec, flat)
        masks = z_to_masks(self.spec, flat)
        n_h = self.spec.n_h_flat

        rng = np.random.default_rng(self.seed)
        n_samples = self.X.shape[0]
        if self.fidelity.n_samples is not None and self.fidelity.n_samples < n_samples:
            idx = rng.choice(n_samples, size=self.fidelity.n_samples, replace=False)
        else:
            idx = np.arange(n_samples)
        X_sub, y_sub = self.X[idx], self.y[idx]

        P = ep.init_params(
            self.spec.n_in, n_h, self.spec.n_out, seed=self.seed,
            use_io=False, use_hh=True, use_oo=False,
            mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
        )

        for _ in range(self.fidelity.n_epochs):
            ep.train_epoch(
                X_sub, y_sub, P, n_h, self.spec.n_out,
                eta=self.eta, beta=self.beta,
                t_free=self.fidelity.t_free, t_nudge=self.fidelity.t_nudge,
                steps_free=self.fidelity.steps_free, steps_nudge=self.fidelity.steps_nudge,
                use_io=False, update_hh=True, update_oo=False,
                mask_ih=masks["mask_ih"], mask_ho=masks["mask_ho"], mask_hh=masks["mask_hh"],
            )
        eval_acc, _, _, _ = ep.evaluate(
            X_sub, y_sub, P, n_h, self.spec.n_out,
            t_span=self.fidelity.t_free, n_steps=self.fidelity.steps_free,
        )
        eval_loss = 1.0 - eval_acc

        n_edges = arch.n_edges()
        n_layers = arch.n_layers()
        J = eval_loss + self.mu1 * n_edges + self.mu1_layers * n_layers

        if self.budget is not None:
            self.budget.spend(self.fidelity.weight)

        return LayeredEvalResult(
            flat=flat.copy(), architecture=arch, fidelity=self.fidelity.name,
            loss=eval_loss, accuracy=eval_acc, n_edges=n_edges, n_layers=n_layers,
            J=J, params=P,
        )


def as_J(result) -> float:
    return float(getattr(result, "J", result))


# ---------------------------------------------------------------------------
# GA / SA drivers over the layered genotype -- thin, mostly-independent
# parallels of ``genetic.PopulationOptimizer``/``trajectory.TrajectoryOptimizer``
# (reusing their ``GAConfig``/``SAConfig`` dataclasses, which are already
# representation-agnostic: pop size, elitism, cooling schedule, etc. carry
# over unchanged) but built on this module's block_crossover/mutate/
# propose_neighbor instead of ``topology.py``'s. Kept separate rather than
# forcing a shared abstraction with the flat-model classes, per the task's
# explicit allowance ("a parallel, mostly-independent module is a perfectly
# acceptable outcome here").
# ---------------------------------------------------------------------------


@dataclass
class LayeredGAResult:
    best_flat: np.ndarray
    best_fitness: float
    history: list = field(default_factory=list)
    final_population: np.ndarray | None = None
    final_fitness: np.ndarray | None = None


class LayeredPopulationOptimizer:
    def __init__(self, spec: LayeredTopologySpec, evaluator, config, budget=None):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.budget = budget
        self.rng = np.random.default_rng(config.seed)
        self.p_m = config.p_mutation if config.p_mutation is not None else 1.0 / spec.n_geno

    def _eval(self, flat: np.ndarray) -> float:
        return as_J(self.evaluator(flat))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def init_population(self) -> np.ndarray:
        pop = np.zeros((self.config.pop_size, self.spec.n_geno), dtype=np.int8)
        for p in range(self.config.pop_size):
            pop[p] = random_feasible_flat(
                self.spec, self.rng, rho0=self.config.rho0,
                delta_max=self.config.delta_max, delta_min=self.config.delta_min,
            )
        return pop

    def _tournament(self, fitness: np.ndarray) -> int:
        idx = self.rng.choice(len(fitness), size=min(self.config.tournament_k, len(fitness)), replace=False)
        return int(idx[np.argmax(fitness[idx])])

    def step(self, pop: np.ndarray, fitness: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        cfg = self.config
        order = np.argsort(-fitness)
        elite_idx = order[: cfg.n_elite]
        new_pop = [pop[i].copy() for i in elite_idx]
        new_fit = [fitness[i] for i in elite_idx]

        while len(new_pop) < cfg.pop_size:
            i1, i2 = self._tournament(fitness), self._tournament(fitness)
            c1, c2 = block_crossover(self.spec, pop[i1], pop[i2], self.rng, cfg.p_crossover)
            c1 = mutate(self.spec, c1, self.rng, self.p_m, cfg.delta_max, cfg.delta_min)
            c2 = mutate(self.spec, c2, self.rng, self.p_m, cfg.delta_max, cfg.delta_min)
            for c in (c1, c2):
                if len(new_pop) >= cfg.pop_size:
                    break
                if self._budget_exhausted():
                    new_pop.append(c)
                    new_fit.append(-np.inf)
                    continue
                new_pop.append(c)
                new_fit.append(-self._eval(c))

        return np.array(new_pop[: cfg.pop_size], dtype=np.int8), np.array(new_fit[: cfg.pop_size], dtype=float)

    def run(self) -> LayeredGAResult:
        cfg = self.config
        pop = self.init_population()
        fitness = np.array([-self._eval(z) for z in pop])
        best_fitness = float(np.max(fitness))
        best_flat = pop[int(np.argmax(fitness))].copy()
        stall = 0
        history = [(0, best_fitness)]

        for gen in range(1, cfg.g_max + 1):
            if self._budget_exhausted():
                break
            pop, fitness = self.step(pop, fitness)
            gen_best = float(np.max(fitness))
            if gen_best > best_fitness:
                best_fitness = gen_best
                best_flat = pop[int(np.argmax(fitness))].copy()
                stall = 0
            else:
                stall += 1
            history.append((gen, best_fitness))
            if stall >= cfg.g_stall:
                break

        return LayeredGAResult(best_flat=best_flat, best_fitness=best_fitness, history=history,
                                final_population=pop, final_fitness=fitness)


@dataclass
class LayeredSAResult:
    best_flat: np.ndarray
    best_J: float
    history: list = field(default_factory=list)


class LayeredTrajectoryOptimizer:
    def __init__(self, spec: LayeredTopologySpec, evaluator, config, budget=None):
        self.spec = spec
        self.evaluator = evaluator
        self.config = config
        self.budget = budget
        self.rng = np.random.default_rng(config.seed)

    def _eval(self, flat: np.ndarray) -> float:
        return as_J(self.evaluator(flat))

    def _budget_exhausted(self) -> bool:
        return self.budget is not None and self.budget.exhausted()

    def run(self, flat0: np.ndarray | None = None) -> LayeredSAResult:
        cfg = self.config
        if flat0 is None:
            flat = random_feasible_flat(self.spec, self.rng, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
        else:
            flat = flat0.copy()

        J = self._eval(flat)
        best_flat, best_J = flat.copy(), J
        T = cfg.t0
        stall = 0
        history = []

        for it in range(cfg.max_iters):
            if T < cfg.t_min or stall >= cfg.n_stall or self._budget_exhausted():
                break
            prop = propose_neighbor(self.spec, flat, self.rng, delta_max=cfg.delta_max, delta_min=cfg.delta_min)
            J_prop = self._eval(prop)
            delta = J_prop - J
            accept = delta <= 0 or bool(self.rng.random() < np.exp(-delta / max(T, 1e-300)))
            if accept:
                flat, J = prop, J_prop
            if J < best_J:
                best_J = J
                best_flat = flat.copy()
                stall = 0
            else:
                stall += 1
            history.append((it, J, T, accept, best_J))
            T *= cfg.alpha

        return LayeredSAResult(best_flat=best_flat, best_J=best_J, history=history)
