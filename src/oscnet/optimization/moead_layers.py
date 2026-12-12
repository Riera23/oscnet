"""MOEA/D over layered oscillator-network architectures, with three objectives.

This is the architecture search of the thesis (Iris, section "Optimización de la arquitectura de la red"),
written independently of how an architecture is trained: the caller supplies ``evaluate(archs) -> accuracies``.

Search space (``LayeredSpace``)
    ``n_in`` inputs, up to ``L_max`` hidden layers of up to ``W_max`` oscillators each, ``n_out`` outputs.
    Couplings may join the inputs to the first layer, consecutive layers, the last active layer to the
    outputs, and the inputs directly to the outputs. A genotype is a vector in ``[0, 1]^D`` with one
    component per potential hidden oscillator and per potential coupling; a component >= 0.5 is "present".

Decoding and repair (``LayeredSpace.decode``)
    1. Active layers must be contiguous from the first one; layers after a gap are switched off.
    2. Hidden oscillators without an incoming or an outgoing coupling are switched off, until stable.
       If no hidden oscillator is left, a minimal fallback is used (one oscillator fed by input 0 and
       connected to every output).
    3. Every output must be reachable from an input; otherwise the direct coupling input 0 -> output is added.

Objectives (all minimized, in ``[0, 1]``)
    ``1 - validation accuracy``, the fraction of couplings present and the fraction of hidden oscillators
    present, both relative to the maximum of the space.

Algorithm (``LayeredMOEAD``)
    Tchebycheff decomposition over simplex-lattice weight vectors, neighbourhoods of size ``T``,
    DE/rand/1/bin crossover and polynomial mutation, ``M`` offspring per generation evaluated as one batch,
    at most ``n_r`` replacements per offspring, and an external archive of non-dominated solutions whose
    3-D hypervolume is recorded every generation. ``size_weight < 1`` scales the two size objectives inside
    Tchebycheff only (the archive and the hypervolume use the unscaled objectives), which gives priority to
    accuracy. With ``schedule=True`` the probability of drawing parents from the neighbourhood grows from 0.5
    to 0.95 and the replacement cap falls from 4 to 1 along the run, and the initial population is
    stratified by depth.

Reference: Q. Zhang and H. Li, "MOEA/D: A multiobjective evolutionary algorithm based on decomposition",
IEEE Transactions on Evolutionary Computation 11(6), 2007.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Sequence

import numpy as np

LAMBDA_MIN = 1e-6


# --------------------------------------------------------------------------- architectures
@dataclass
class LayeredArch:
    """A decoded architecture. Masks are boolean; hidden oscillators are numbered layer by layer
    (oscillator ``k`` of layer ``l`` is ``l * W_max + k``)."""

    a: np.ndarray    # (L_max*W_max,) active hidden oscillators
    Mih: np.ndarray  # (n_in, L_max*W_max) input -> first layer
    Mhh: np.ndarray  # (L_max*W_max, L_max*W_max) symmetric, consecutive layers only
    Mho: np.ndarray  # (L_max*W_max, n_out) last active layer -> output
    Mio: np.ndarray  # (n_in, n_out) direct input -> output
    L: int           # depth (number of active layers)

    @property
    def n_aristas(self) -> int:
        return int(self.Mih.sum() + self.Mho.sum() + self.Mio.sum() + np.triu(self.Mhh, 1).sum())

    @property
    def n_nodos(self) -> int:
        return int(self.a.sum())

    n_couplings = n_aristas
    n_hidden = n_nodos

    def describe(self, W_max: int) -> dict:
        widths = [int(self.a[l * W_max:(l + 1) * W_max].sum()) for l in range(self.L)]
        return {"profundidad": self.L, "anchos": widths, "aristas": self.n_aristas, "osciladores_ocultos": self.n_nodos}

    def n_params(self, n_out: int) -> int:
        """Trainable parameters of the network: couplings, one bias per hidden oscillator and per output."""
        return self.n_aristas + self.n_nodos + n_out

    def masks(self) -> tuple[int, dict]:
        """``(n_h, masks)`` for ``experiments.general_ep``, with the active hidden oscillators compacted."""
        idx = np.flatnonzero(self.a)
        n_h = len(idx)
        return n_h, {"mask_ih": self.Mih[:, idx].copy(), "mask_io": self.Mio.copy(),
                     "mask_ho": self.Mho[idx, :].copy(), "mask_hh": self.Mhh[np.ix_(idx, idx)].copy()}


class LayeredSpace:
    """The space of layered architectures and its genotype encoding (see the module docstring)."""

    def __init__(self, n_in: int, n_out: int, L_max: int = 4, W_max: int = 4):
        self.n_in, self.n_out, self.L_max, self.W_max = n_in, n_out, L_max, W_max
        self.NH = L_max * W_max
        self.N_IH = n_in * W_max
        self.N_HH = (L_max - 1) * W_max * W_max
        self.N_HO = L_max * W_max * n_out
        self.N_IO = n_in * n_out
        self.D_EDGES = self.N_IH + self.N_HH + self.N_HO + self.N_IO
        self.D = self.NH + self.D_EDGES

    def _layer(self, l: int) -> slice:
        return slice(l * self.W_max, (l + 1) * self.W_max)

    def _depth(self, a: np.ndarray) -> int:
        layers = a.any(axis=1)
        L = 0
        while L < self.L_max and layers[L]:
            L += 1
        return L

    def _masks(self, a, L, zIH, zHH, zHO, zIO):
        W, NH = self.W_max, self.NH
        Mih = np.zeros((self.n_in, NH), dtype=bool)
        Mih[:, :W] = zIH & a[0][None, :]
        Mhh = np.zeros((NH, NH), dtype=bool)
        for l in range(L - 1):
            Mhh[l * W:(l + 1) * W, (l + 1) * W:(l + 2) * W] = zHH[l] & a[l][:, None] & a[l + 1][None, :]
        Mhh = Mhh | Mhh.T
        Mho = np.zeros((NH, self.n_out), dtype=bool)
        Mho[(L - 1) * W:L * W] = zHO[L - 1] & a[L - 1][:, None]
        return Mih, Mhh, Mho, zIO.copy()

    def decode(self, x: np.ndarray) -> LayeredArch:
        W, NH, Lm = self.W_max, self.NH, self.L_max
        a = (x[:NH] >= 0.5).reshape(Lm, W).copy()
        zIH = (x[NH:NH + self.N_IH] >= 0.5).reshape(self.n_in, W)
        o = NH + self.N_IH
        zHH = (x[o:o + self.N_HH] >= 0.5).reshape(Lm - 1, W, W)
        o += self.N_HH
        zHO = (x[o:o + self.N_HO] >= 0.5).reshape(Lm, W, self.n_out)
        o += self.N_HO
        zIO = (x[o:o + self.N_IO] >= 0.5).reshape(self.n_in, self.n_out)
        fallback = False
        for _ in range(4 * NH):
            L = self._depth(a)
            if L == 0:
                fallback = True
                break
            a[L:, :] = False
            Mih, Mhh, Mho, Mio = self._masks(a, L, zIH, zHH, zHO, zIO)
            has_in = np.zeros(NH, dtype=bool)
            has_in[:W] = Mih.any(axis=0)[:W]
            for l in range(1, L):
                has_in[self._layer(l)] = Mhh[self._layer(l - 1)][:, self._layer(l)].any(axis=0)
            has_out = np.zeros(NH, dtype=bool)
            for l in range(L - 1):
                has_out[self._layer(l)] = Mhh[self._layer(l)][:, self._layer(l + 1)].any(axis=1)
            has_out[self._layer(L - 1)] = Mho[self._layer(L - 1)].any(axis=1)
            new = a.reshape(-1) & has_in & has_out
            if np.array_equal(new, a.reshape(-1)):
                break
            a = new.reshape(Lm, W)
        else:
            fallback = True
        if fallback:
            a = np.zeros((Lm, W), dtype=bool)
            a[0, 0] = True
            L = 1
            zIH = np.zeros((self.n_in, W), dtype=bool)
            zIH[0, 0] = True
            zHO = np.zeros((Lm, W, self.n_out), dtype=bool)
            zHO[0, 0, :] = True
            zHH = np.zeros((Lm - 1, W, W), dtype=bool)
            Mih, Mhh, Mho, Mio = self._masks(a, L, zIH, zHH, zHO, zIO)
        arch = LayeredArch(a=a.reshape(-1).copy(), Mih=Mih, Mhh=Mhh, Mho=Mho, Mio=Mio, L=L)
        reach = self.reachable_outputs(arch)
        for k in range(self.n_out):
            if not reach[k]:
                arch.Mio[0, k] = True
        return arch

    def reachable_outputs(self, arch: LayeredArch) -> np.ndarray:
        W, NH = self.W_max, self.NH
        layer = np.zeros(NH, dtype=bool)
        if arch.L >= 1:
            layer[:W] = arch.a[:W] & arch.Mih.any(axis=0)[:W]
        for l in range(1, arch.L):
            prev, cur = self._layer(l - 1), self._layer(l)
            layer[cur] = arch.a[cur] & (arch.Mhh[prev][:, cur].T @ layer[prev] > 0)
        out = arch.Mio.any(axis=0)
        if arch.L >= 1:
            last = self._layer(arch.L - 1)
            out = out | ((arch.Mho[last].T @ layer[last].astype(int)) > 0)
        return out

    def feasible(self, arch: LayeredArch) -> bool:
        return bool(self.reachable_outputs(arch).all()) and arch.L >= 1 and arch.n_nodos >= 1

    def random_genotype(self, rng: np.random.Generator) -> np.ndarray:
        return rng.uniform(0.0, 1.0, self.D)

    def objectives(self, arch: LayeredArch, accuracy: float) -> tuple[float, float, float]:
        return (1.0 - accuracy, arch.n_aristas / self.D_EDGES, arch.n_nodos / self.NH)

    def stratified_population(self, rng: np.random.Generator, N: int) -> np.ndarray:
        """``N`` genotypes with about ``N / L_max`` networks of each depth (rejection sampling)."""
        quota = {L: N // self.L_max for L in range(2, self.L_max + 1)}
        quota[1] = N - sum(quota.values())
        groups = {L: [] for L in quota}
        while any(len(groups[L]) < quota[L] for L in quota):
            x = self.random_genotype(rng)
            L = self.decode(x).L
            if len(groups[L]) < quota[L]:
                groups[L].append(x)
        xs = [x for L in sorted(groups) for x in groups[L]]
        return np.stack([xs[i] for i in rng.permutation(N)])


# --------------------------------------------------------------------------- MOEA/D helpers
def simplex_weights(H: int) -> np.ndarray:
    """Three-objective weight vectors on the simplex lattice with ``H`` divisions."""
    v = [(i / H, j / H, (H - i - j) / H) for i in range(H + 1) for j in range(H + 1 - i)]
    return np.maximum(np.array(v), LAMBDA_MIN)


def neighbourhoods(lam: np.ndarray, T: int) -> np.ndarray:
    Dm = np.linalg.norm(lam[:, None, :] - lam[None, :, :], axis=2)
    return np.argsort(Dm, axis=1)[:, :T]


def tchebycheff(f, lam, z_star) -> float:
    return float(np.max(lam * np.abs(np.asarray(f) - np.asarray(z_star))))


def dominates(a: Sequence[float], b: Sequence[float]) -> bool:
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def update_archive(archive: list[dict], new: dict) -> list[dict]:
    """Insert ``new`` (a dict with key ``"f"``) unless it is dominated or duplicated; drop what it dominates."""
    if any(dominates(s["f"], new["f"]) or s["f"] == new["f"] for s in archive):
        return archive
    return [s for s in archive if not dominates(new["f"], s["f"])] + [new]


def hypervolume_2d(points, ref=(1.0, 1.0)) -> float:
    pts = sorted({tuple(p) for p in points if p[0] < ref[0] and p[1] < ref[1]})
    nd, best = [], float("inf")
    for f1, f2 in pts:
        if f2 < best:
            nd.append((f1, f2))
            best = f2
    area, f2p = 0.0, ref[1]
    for f1, f2 in nd:
        area += (ref[0] - f1) * (f2p - f2)
        f2p = f2
    return area


def hypervolume_3d(points, ref=(1.0, 1.0, 1.0)) -> float:
    """Exact hypervolume by slices in the third objective (adequate for small fronts)."""
    pts = [p for p in points if all(c < r for c, r in zip(p, ref))]
    if not pts:
        return 0.0
    zs = sorted({p[2] for p in pts} | {ref[2]})
    vol = 0.0
    for k in range(len(zs) - 1):
        cut = [(p[0], p[1]) for p in pts if p[2] <= zs[k]]
        vol += hypervolume_2d(cut, ref[:2]) * (zs[k + 1] - zs[k])
    return vol


def polynomial_mutation(y: np.ndarray, rng: np.random.Generator, eta_m: float = 20.0) -> np.ndarray:
    y = y.copy()
    D = len(y)
    for i in np.where(rng.random(D) < 1.0 / D)[0]:
        u = rng.random()
        if u < 0.5:
            y[i] = y[i] + ((2 * u) ** (1 / (eta_m + 1)) - 1) * y[i]
        else:
            y[i] = y[i] + (1 - (2 * (1 - u)) ** (1 / (eta_m + 1))) * (1 - y[i])
    return np.clip(y, 0.0, 1.0)


# --------------------------------------------------------------------------- the search
@dataclass
class MOEADLayersConfig:
    H: int = 8                 # simplex divisions: (H+1)(H+2)/2 subproblems (45 with H=8)
    T: int = 10                # neighbourhood size
    delta: float = 0.9         # probability of drawing parents from the neighbourhood
    n_r: int = 2               # maximum replacements per offspring
    F: float = 0.5             # DE scale factor
    CR: float = 1.0            # DE crossover rate
    eta_m: float = 20.0        # polynomial mutation index
    M: int = 30                # offspring per generation (one evaluation batch)
    size_weight: float = 1.0   # scale of the two size objectives inside Tchebycheff
    schedule: bool = False     # exploration early, exploitation late (see module docstring)


@dataclass
class MOEADLayersState:
    X: np.ndarray
    A: list
    F: list
    z_star: np.ndarray
    archive: list
    history: list = field(default_factory=list)
    generation: int = 0
    evaluations: int = 0
    rng_state: dict | None = None


class LayeredMOEAD:
    """Three-objective MOEA/D over a ``LayeredSpace``. ``evaluate(archs)`` returns one validation accuracy
    per architecture; it receives whole batches so that the caller can train them in parallel."""

    def __init__(self, space: LayeredSpace, evaluate: Callable[[list[LayeredArch]], Sequence[float]],
                 config: MOEADLayersConfig | None = None, seed: int = 0):
        self.space, self.evaluate = space, evaluate
        self.cfg = config or MOEADLayersConfig()
        self.rng = np.random.default_rng(seed)
        self.lam = simplex_weights(self.cfg.H)
        self.N = len(self.lam)
        self.B = neighbourhoods(self.lam, self.cfg.T)
        self.scale = np.array([1.0, self.cfg.size_weight, self.cfg.size_weight])

    def _g(self, f, k, z_star) -> float:
        return tchebycheff(np.asarray(f) * self.scale, self.lam[k], np.asarray(z_star) * self.scale)

    def _record(self, arch, f, x):
        return {"f": f, "x": x, "desc": arch.describe(self.space.W_max)}

    def initialize(self) -> MOEADLayersState:
        sp, rng = self.space, self.rng
        X = sp.stratified_population(rng, self.N) if self.cfg.schedule else np.stack(
            [sp.random_genotype(rng) for _ in range(self.N)])
        A = [sp.decode(x) for x in X]
        F = [sp.objectives(a, e) for a, e in zip(A, self.evaluate(A))]
        archive = []
        for a, f in zip(A, F):
            archive = update_archive(archive, self._record(a, f, None))
        return MOEADLayersState(X=X, A=A, F=F, z_star=np.min(np.array(F), axis=0), archive=archive,
                                evaluations=self.N, rng_state=rng.bit_generator.state)

    def run(self, generations: int, state: MOEADLayersState | None = None,
            on_generation: Callable[[MOEADLayersState], None] | None = None) -> MOEADLayersState:
        """Run until ``generations`` (counting those already in ``state``, which allows resuming)."""
        cfg, sp, rng, N = self.cfg, self.space, self.rng, self.N
        if state is None:
            state = self.initialize()
            if on_generation:
                on_generation(state)
        else:
            rng.bit_generator.state = state.rng_state
        queue = list(rng.permutation(N))
        for gen in range(state.generation, generations):
            if len(queue) < cfg.M:
                queue += list(rng.permutation(N))
            sub = [queue.pop() for _ in range(cfg.M)]
            frac = gen / max(generations - 1, 1)
            delta = 0.5 + 0.45 * frac if cfg.schedule else cfg.delta
            n_r = int(round(4 - 3 * frac)) if cfg.schedule else cfg.n_r
            children, parents = [], []
            for j in sub:
                pool = self.B[j] if rng.random() < delta else np.arange(N)
                r1, r2, r3 = rng.choice(pool, size=3, replace=len(pool) < 3)
                v = state.X[r1] + cfg.F * (state.X[r2] - state.X[r3])
                y = np.clip(np.where(rng.random(sp.D) < cfg.CR, v, state.X[j]), 0.0, 1.0)
                children.append(polynomial_mutation(y, rng, cfg.eta_m))
                parents.append(j)
            A_c = [sp.decode(y) for y in children]
            F_c = [sp.objectives(a, e) for a, e in zip(A_c, self.evaluate(A_c))]
            state.evaluations += cfg.M
            for y, a, f in zip(children, A_c, F_c):
                state.z_star = np.minimum(state.z_star, f)
                state.archive = update_archive(state.archive, self._record(a, f, y))
            for idx in rng.permutation(cfg.M):
                y, a, f, j = children[idx], A_c[idx], F_c[idx], parents[idx]
                replaced = 0
                for k in rng.permutation(self.B[j]):
                    if replaced >= n_r:
                        break
                    if self._g(f, k, state.z_star) <= self._g(state.F[k], k, state.z_star):
                        state.X[k], state.A[k], state.F[k] = y, a, f
                        replaced += 1
            state.history.append(hypervolume_3d([s["f"] for s in state.archive]))
            state.generation = gen + 1
            state.rng_state = rng.bit_generator.state
            if on_generation:
                on_generation(state)
        return state

    @staticmethod
    def front(state: MOEADLayersState) -> list[dict]:
        """The archive sorted by number of couplings, with the validation accuracy of each architecture."""
        return [{"acc_validacion": 1 - s["f"][0], "f": list(s["f"]), **s["desc"]}
                for s in sorted(state.archive, key=lambda s: s["f"][1])]
