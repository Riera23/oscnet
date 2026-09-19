"""Architecture/topology encoding, feasibility and neighborhood operators.

Implements A5.2 Sec. 1 ("Planteamiento del problema de diseno arquitectonico")
and Sec. 2 ("Codificacion de arquitecturas"):

- ``TopologySpec`` + ``build_emax``: the tripartite admissible edge superset
  E_max of Eq. `emax-tripartito` (five blocks H-H, I-H, H-O, O-O, I-O, in that
  fixed order) and its cardinality Eq. `cardinalidad-emax`.
- ``encode``/``decode``: the binary encoding of Def. `codificacion-binaria`,
  ``decode(encode(a)) == a`` for any topology that is a subgraph of E_max.
- ``is_feasible``/``repair``: the feasibility set A_fact of Sec.
  "Restricciones fisicas y estructurales" (no self-loops -- guaranteed by
  construction of E_max, never actually violated --, symmetry -- guaranteed
  by storing one bit per *unordered* edge --, I-O connectivity, degree bounds
  Delta_min/Delta_max). The K_ij in [K_min, K_max] constraint of that section
  concerns the continuous parameters lambda, not the discrete topology z, and
  is therefore enforced where lambda lives (``general_ep`` / the evaluator),
  not here -- documented simplification, not an omission.
- ``add_edge``/``remove_edge``/``rewire_edge``: the three neighborhood
  operators of Sec. "Metaheuristica de trayectoria" (Eq. `vecindad-general`),
  used directly by both the SA trajectory search (``trajectory.py``) and,
  structurally, by GA bit-flip mutation (``genetic.py``).

Deliberately pure numpy/stdlib (BFS via a small adjacency-list helper): this
module runs inside the hot loop of GA/SA, so no hard networkx dependency is
introduced here (networkx stays an optional ``viz`` extra used only for
diagnostics elsewhere in the repo, per ``core/network.py``'s convention).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from typing import Iterable

import numpy as np

# ---------------------------------------------------------------------------
# E_max construction (Eq. emax-tripartito / Eq. cardinalidad-emax)
# ---------------------------------------------------------------------------

# Fixed block order, matching the order in which Eq. emax-tripartito lists
# the five admissible edge classes: H-H, I-H, H-O, O-O, I-O. This is also the
# order used by block crossover (Eq. cruce-bloques).
BLOCK_ORDER: tuple[str, ...] = ("HH", "IH", "HO", "OO", "IO")

# A node is identified globally as (partition, local_index), partition in
# {"I", "H", "O"}. Edges are stored as a pair of such node ids (order within
# the pair does not matter, symmetry is implicit).
Node = tuple[str, int]
Edge = tuple[Node, Node]


@dataclass(frozen=True)
class TopologySpec:
    """Fixed problem dimensions (N_I, N_h, N_O) and the derived E_max.

    ``N_h`` is treated as fixed per Sec. `mnist-52`'s remark that varying
    N_h is a definitional possibility not developed as a search dimension
    here (stretch goal, not required); architecture search targets E for
    fixed (N_I, N_h, N_O), exactly the "vector binario z" primary
    representation the spec commits to (Sec. `codificacion`, closing
    paragraph).
    """

    n_in: int
    n_h: int
    n_out: int
    edges: tuple[Edge, ...] = field(init=False, repr=False, compare=False)
    block_slices: dict[str, tuple[int, int]] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        edges: list[Edge] = []
        slices: dict[str, tuple[int, int]] = {}

        def block(name: str, pairs: Iterable[Edge]) -> None:
            start = len(edges)
            # Store every edge pre-canonicalised (see _canon) so that
            # ``spec.edges`` and ``Architecture.edges`` always agree on
            # representation -- decode() must not have to re-canonicalise.
            edges.extend(_canon(e) for e in pairs)
            slices[name] = (start, len(edges))

        block("HH", (((("H", i), ("H", j))) for i, j in combinations(range(self.n_h), 2)))
        block("IH", ((("I", i), ("H", h)) for i in range(self.n_in) for h in range(self.n_h)))
        block("HO", ((("H", h), ("O", o)) for h in range(self.n_h) for o in range(self.n_out)))
        block("OO", (((("O", i), ("O", j))) for i, j in combinations(range(self.n_out), 2)))
        block("IO", ((("I", i), ("O", o)) for i in range(self.n_in) for o in range(self.n_out)))

        object.__setattr__(self, "edges", tuple(edges))
        object.__setattr__(self, "block_slices", slices)

    @property
    def n_emax(self) -> int:
        """|E_max| per Eq. cardinalidad-emax."""
        return len(self.edges)

    @property
    def all_nodes(self) -> tuple[Node, ...]:
        return (
            tuple(("I", i) for i in range(self.n_in))
            + tuple(("H", h) for h in range(self.n_h))
            + tuple(("O", o) for o in range(self.n_out))
        )

    def edge_index(self) -> dict[Edge, int]:
        """Map each (unordered, canonicalised) edge to its bit index."""
        idx = {}
        for k, e in enumerate(self.edges):
            idx[_canon(e)] = k
        return idx

    def expected_n_emax(self) -> int:
        """Closed form of Eq. cardinalidad-emax, independent of ``edges``."""
        from math import comb

        return (
            comb(self.n_h, 2)
            + self.n_in * self.n_h
            + self.n_h * self.n_out
            + comb(self.n_out, 2)
            + self.n_in * self.n_out
        )


def _canon(e: Edge) -> Edge:
    a, b = e
    return (a, b) if a <= b else (b, a)


def build_emax(n_in: int, n_h: int, n_out: int) -> TopologySpec:
    """Convenience constructor; see ``TopologySpec``."""
    return TopologySpec(n_in=n_in, n_h=n_h, n_out=n_out)


# ---------------------------------------------------------------------------
# Architecture: a subset of E_max
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Architecture:
    """A concrete topology a=(E(a), N_h) for fixed (N_I, N_h, N_O).

    ``edges`` is a frozenset of canonicalised edges, always a subset of
    ``spec.edges``. Equality/hashing follow directly from the frozen
    dataclass + frozenset semantics (two architectures are equal iff same
    spec and same edge set).
    """

    spec: TopologySpec
    edges: frozenset[Edge]

    def n_edges(self) -> int:
        return len(self.edges)

    def degree(self, node: Node) -> int:
        return sum(1 for (a, b) in self.edges if a == node or b == node)

    def degrees(self) -> dict[Node, int]:
        deg = {n: 0 for n in self.spec.all_nodes}
        for a, b in self.edges:
            deg[a] += 1
            deg[b] += 1
        return deg

    def adjacency(self) -> dict[Node, set[Node]]:
        adj: dict[Node, set[Node]] = {n: set() for n in self.spec.all_nodes}
        for a, b in self.edges:
            adj[a].add(b)
            adj[b].add(a)
        return adj


# ---------------------------------------------------------------------------
# encode / decode (Def. codificacion-binaria)
# ---------------------------------------------------------------------------


def encode(arch: Architecture) -> np.ndarray:
    """z_e = 1[e in E(a)], in the fixed E_max order (Eq. encode-binario)."""
    z = np.zeros(arch.spec.n_emax, dtype=np.int8)
    idx = arch.spec.edge_index()
    for e in arch.edges:
        z[idx[_canon(e)]] = 1
    return z


def decode(spec: TopologySpec, z: np.ndarray) -> Architecture:
    """a=(E(a), N_h) with E(a)={e in E_max : z_e=1} (Eq. decode-binario)."""
    if len(z) != spec.n_emax:
        raise ValueError(f"z has length {len(z)}, expected {spec.n_emax}")
    edges = frozenset(spec.edges[k] for k in range(spec.n_emax) if z[k])
    return Architecture(spec=spec, edges=edges)


# ---------------------------------------------------------------------------
# Feasibility (Sec. restricciones) and repair
# ---------------------------------------------------------------------------


def _reachable(adj: dict[Node, set[Node]], sources: Iterable[Node]) -> set[Node]:
    seen: set[Node] = set(sources)
    stack = list(seen)
    while stack:
        u = stack.pop()
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def io_connectivity_ok(arch: Architecture) -> bool:
    """Every input node has a path to every output node (Sec. restricciones)."""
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


def is_feasible(
    arch: Architecture,
    delta_max: int | None = None,
    delta_min: int = 1,
    delta_min_h: int | None = None,
) -> tuple[bool, list[str]]:
    """Check A_fact membership. Returns (ok, list of violated constraint names).

    Self-loops and asymmetry cannot occur by construction of ``Architecture``
    (edges are drawn from E_max, which never contains {i,i}, and are stored
    as an unordered frozenset), so only degree bounds and I-O connectivity
    are actually checked here.

    ``delta_min_h`` (default ``None`` = disabled, reproducing prior
    behaviour exactly) is an EXTENSION beyond Sec. `restricciones`'s generic
    Delta_min (A5.2 does not itself distinguish a per-partition minimum
    degree): a separate, typically stricter minimum in-degree/aggregation
    requirement applying only to ``H``-partition nodes, motivated by the
    empirical finding (see cambios.md) that a hidden oscillator with only
    one neighbor never aggregates information from more than one source and
    is therefore representationally inert for any interaction-requiring
    task, even though it trivially satisfies the generic ``delta_min>=1``
    dead-oscillator exclusion. When set, it is checked *in addition to* (not
    instead of) ``delta_min`` -- a hidden node must satisfy
    ``max(delta_min, delta_min_h)`` in effect, since both violations are
    accumulated independently and either one alone marks the node infeasible.
    """
    violations: list[str] = []
    degrees = arch.degrees()
    for node, d in degrees.items():
        if d < delta_min:
            violations.append(f"degree_min:{node}")
        if delta_max is not None and d > delta_max:
            violations.append(f"degree_max:{node}")
        if delta_min_h is not None and node[0] == "H" and d < delta_min_h:
            violations.append(f"degree_min_h:{node}")
    if not io_connectivity_ok(arch):
        violations.append("io_connectivity")
    return (len(violations) == 0, violations)


def repair(
    arch: Architecture,
    rng: np.random.Generator,
    delta_max: int | None = None,
    delta_min: int = 1,
    delta_min_h: int | None = None,
    max_attempts: int = 10_000,
) -> Architecture:
    """Add minimal edges to restore I-O connectivity and/or minimum degree.

    Never removes edges (repair only *adds*, per Sec. poblacion:
    "individuos infactibles ... se reparan agregando aristas minimas ...
    en lugar de descartarse"), so it never reduces connectivity further.
    Excess-degree (delta_max) violations, which repair-by-addition cannot
    fix, are resolved by removing a random *non-bridge* excess edge at the
    offending node (documented deviation: the spec only prescribes repair
    for connectivity/min-degree; capping delta_max requires removal, done
    carefully so as to never break I-O connectivity).

    ``delta_min_h`` (default ``None``, see ``is_feasible``) is repaired the
    same way as a generic min-degree violation (add edges touching the
    starved hidden node) -- passing ``None`` reproduces today's exact
    behaviour (no regression to existing callers/tests).
    """
    edges = set(arch.edges)
    spec = arch.spec
    all_edges = list(spec.edges)

    def current() -> Architecture:
        return Architecture(spec=spec, edges=frozenset(edges))

    attempts = 0
    while attempts < max_attempts:
        attempts += 1
        a = current()
        ok, violations = is_feasible(a, delta_max=delta_max, delta_min=delta_min, delta_min_h=delta_min_h)
        if ok:
            return a

        # Fix min-degree / connectivity violations by adding an edge.
        deg_min_violations = [v for v in violations if v.startswith("degree_min:") or v.startswith("degree_min_h:")]
        conn_violation = "io_connectivity" in violations
        deg_max_violations = [v for v in violations if v.startswith("degree_max:")]

        added = False
        if deg_min_violations or conn_violation:
            candidates = [e for e in all_edges if _canon(e) not in edges]
            rng.shuffle(candidates)
            target_nodes = None
            if deg_min_violations:
                target_nodes = {_parse_node(v.split(":", 1)[1]) for v in deg_min_violations}
            for e in candidates:
                u, v = e
                if delta_max is not None:
                    deg = a.degrees()
                    if deg[u] >= delta_max or deg[v] >= delta_max:
                        continue
                if target_nodes is not None and not (u in target_nodes or v in target_nodes):
                    # Prefer edges touching a starved node first; fall back
                    # below if none exist.
                    continue
                edges.add(_canon(e))
                added = True
                break
            if not added and (deg_min_violations or conn_violation):
                for e in candidates:
                    u, v = e
                    if delta_max is not None:
                        deg = a.degrees()
                        if deg[u] >= delta_max or deg[v] >= delta_max:
                            continue
                    edges.add(_canon(e))
                    added = True
                    break
        elif deg_max_violations:
            node = _parse_node(deg_max_violations[0].split(":", 1)[1])
            incident = [e for e in edges if e[0] == node or e[1] == node]
            rng.shuffle(incident)
            for e in incident:
                trial = edges - {e}
                trial_arch = Architecture(spec=spec, edges=frozenset(trial))
                if io_connectivity_ok(trial_arch):
                    edges = trial
                    added = True
                    break
        if not added:
            # Cannot make further progress (E_max exhausted); return best effort.
            return current()
    return current()


def _parse_node(s: str) -> Node:
    # s looks like "('H', 2)" (str() of a tuple) -- reconstruct without eval.
    s = s.strip("()")
    part, idx = s.split(",")
    return (part.strip().strip("'\""), int(idx.strip()))


def random_architecture(spec: TopologySpec, rng: np.random.Generator, rho0: float = 0.3) -> Architecture:
    """z_e ~ Bernoulli(rho0) i.i.d. (Sec. poblacion, "Inicializacion")."""
    z = (rng.random(spec.n_emax) < rho0).astype(np.int8)
    return decode(spec, z)


def random_feasible_z(
    spec: TopologySpec,
    rng: np.random.Generator,
    rho0: float = 0.3,
    delta_max: int | None = None,
    delta_min: int = 1,
    delta_min_h: int | None = None,
) -> np.ndarray:
    arch = random_architecture(spec, rng, rho0=rho0)
    arch = repair(arch, rng, delta_max=delta_max, delta_min=delta_min, delta_min_h=delta_min_h)
    return encode(arch)


# ---------------------------------------------------------------------------
# Masks for general_ep (turns z into the sparse-block masks it now accepts)
# ---------------------------------------------------------------------------


def z_to_masks(spec: TopologySpec, z: np.ndarray) -> dict[str, np.ndarray]:
    """Build boolean masks (mask_ih, mask_io, mask_ho, mask_hh, mask_oo) for
    ``general_ep`` from a binary edge vector ``z`` over E_max.

    Shapes match the corresponding W blocks of ``general_ep.init_params``:
    mask_ih (n_in,n_h), mask_io (n_in,n_out), mask_ho (n_h,n_out),
    mask_hh/mask_oo (n_h,n_h)/(n_out,n_out) symmetric with zero diagonal.
    """
    n_in, n_h, n_out = spec.n_in, spec.n_h, spec.n_out
    mask_ih = np.zeros((n_in, n_h), dtype=bool)
    mask_io = np.zeros((n_in, n_out), dtype=bool)
    mask_ho = np.zeros((n_h, n_out), dtype=bool)
    mask_hh = np.zeros((n_h, n_h), dtype=bool)
    mask_oo = np.zeros((n_out, n_out), dtype=bool)

    # NOTE: ``_canon`` sorts each edge's endpoints lexicographically by
    # (partition, index), and "H" < "I" < "O" as strings -- so an I-H edge is
    # stored as ((H,h),(I,i)), the REVERSE of the order it was generated in
    # by ``block(...)`` above. Unpacking positionally (assuming the first
    # endpoint is always the I/H/H/O/I side for IH/HO/OO/IO respectively)
    # silently mislabels I<->H indices for every IH edge, which only stayed
    # invisible while every test/example happened to use n_in == n_h. Fixed
    # by reading each endpoint's partition tag explicitly instead of
    # trusting positional order.
    start, end = spec.block_slices["HH"]
    for k in range(start, end):
        (_, i), (_, j) = spec.edges[k]
        if z[k]:
            mask_hh[i, j] = mask_hh[j, i] = True
    start, end = spec.block_slices["IH"]
    for k in range(start, end):
        a, b = spec.edges[k]
        if z[k]:
            i = a[1] if a[0] == "I" else b[1]
            h = a[1] if a[0] == "H" else b[1]
            mask_ih[i, h] = True
    start, end = spec.block_slices["HO"]
    for k in range(start, end):
        a, b = spec.edges[k]
        if z[k]:
            h = a[1] if a[0] == "H" else b[1]
            o = a[1] if a[0] == "O" else b[1]
            mask_ho[h, o] = True
    start, end = spec.block_slices["OO"]
    for k in range(start, end):
        (_, i), (_, j) = spec.edges[k]
        if z[k]:
            mask_oo[i, j] = mask_oo[j, i] = True
    start, end = spec.block_slices["IO"]
    for k in range(start, end):
        a, b = spec.edges[k]
        if z[k]:
            i = a[1] if a[0] == "I" else b[1]
            o = a[1] if a[0] == "O" else b[1]
            mask_io[i, o] = True

    return {"mask_ih": mask_ih, "mask_io": mask_io, "mask_ho": mask_ho, "mask_hh": mask_hh, "mask_oo": mask_oo}


# ---------------------------------------------------------------------------
# Neighborhood operators (Sec. trayectoria, Eq. vecindad-general)
# ---------------------------------------------------------------------------


def add_edge(
    arch: Architecture,
    rng: np.random.Generator,
    delta_max: int | None = None,
) -> Architecture | None:
    """N_add(z): flip one absent bit to 1. Returns None if no feasible
    absent edge exists (e.g. E_max exhausted or all candidates violate
    delta_max)."""
    candidates = [e for e in arch.spec.edges if _canon(e) not in arch.edges]
    if delta_max is not None:
        deg = arch.degrees()
        candidates = [e for e in candidates if deg[e[0]] < delta_max and deg[e[1]] < delta_max]
    if not candidates:
        return None
    idx = rng.integers(0, len(candidates))
    e = candidates[idx]
    return Architecture(spec=arch.spec, edges=arch.edges | {_canon(e)})


def remove_edge(
    arch: Architecture,
    rng: np.random.Generator,
    delta_min: int = 1,
    protect_bridges: bool = True,
) -> Architecture | None:
    """N_rem(z): flip one present bit to 0, rejecting (per Sec. trayectoria)
    any edge whose removal would break I-O connectivity (a "bridge") or
    drop either endpoint below delta_min. Returns None if no edge in the
    current architecture may be removed."""
    candidates = list(arch.edges)
    rng.shuffle(candidates)
    deg = arch.degrees()
    for e in candidates:
        u, v = e
        if deg[u] <= delta_min or deg[v] <= delta_min:
            continue
        trial_edges = arch.edges - {e}
        trial = Architecture(spec=arch.spec, edges=trial_edges)
        if protect_bridges and not io_connectivity_ok(trial):
            continue
        return trial
    return None


def rewire_edge(
    arch: Architecture,
    rng: np.random.Generator,
    delta_max: int | None = None,
    delta_min: int = 1,
    protect_bridges: bool = True,
    max_attempts: int = 50,
) -> Architecture | None:
    """rem(e) o add(e'): removes one existing edge and adds one absent edge,
    holding |E(a)| exactly constant. Returns None if no feasible combination
    is found within ``max_attempts``."""
    for _ in range(max_attempts):
        removed = remove_edge(arch, rng, delta_min=delta_min, protect_bridges=protect_bridges)
        if removed is None:
            return None
        added = add_edge(removed, rng, delta_max=delta_max)
        if added is None:
            continue
        if added.n_edges() == arch.n_edges():
            return added
    return None
