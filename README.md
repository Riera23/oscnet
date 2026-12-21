# oscnet

A Python library for networks of coupled oscillators (Kuramoto,
Sakaguchi-Kuramoto, Stuart-Landau), built as reusable numerical
infrastructure for oscillator-based neuromorphic computing: synchronization
studies, Ising/Max-Cut-style problem encodings, and training coupled
oscillator networks by Equilibrium Propagation (EP), including both the
discrete (free/nudge) and continuous-time formulations, with architecture
search over the network topology.

## Installation

Requires Python >= 3.10.

```bash
pip install -e .            # core: numpy, scipy, casadi
pip install -e .[viz]        # + networkx, matplotlib (topologies, plots)
pip install -e .[torch]      # + PyTorch (batched relaxation on CPU/GPU, experiments/ep_torch.py)
pip install -e .[examples]   # + scikit-learn (examples/iris_ep.py)
pip install -e .[dev]        # + pytest
```

To run the tests with every optional backend:

```bash
pip install -e .[viz,torch,dev]
```

## Minimal usage

```python
import numpy as np
from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.observables.order_parameter import order_parameter

model = KuramotoModel(alpha=0.0)  # alpha != 0 -> Sakaguchi-Kuramoto (phase lag -alpha)
net = OscillatorNetwork.all_to_all(N=10, K=3.0, omega=np.random.normal(size=10), model=model)

x0 = np.random.uniform(-np.pi, np.pi, 10)
result = net.solve(x0, t_span=(0, 20))  # default: adaptive numpy-RHS integration

theta = result.unpack()["theta"]       # (N, T)
r, psi = order_parameter(theta)        # Kuramoto order parameter
```

**`K_ij` convention** (Kuramoto/Sakaguchi-Kuramoto): `K_ij` is the
**absolute per-edge** coupling strength, not a mean-field constant -- unlike
the classical all-to-all Kuramoto model, this general form does **not**
divide by `N`, so `K_ij` has the same effective weight regardless of
network size or topology. Callers who want the classical mean-field scaling
for an all-to-all network should divide `K` by `N` explicitly before
passing it. The Sakaguchi-Kuramoto phase-lag sign is `-alpha`
(`sin(theta_j - theta_i - alpha)`). Note: `StuartLandauModel`'s diffusive
coupling *does* divide by `N` (the standard convention for that model) --
the two models are deliberately not on the same coupling scale; see
`core/models.py` for the full rationale.

Stuart-Landau uses the same interface (`OscillatorNetwork`/`solve`/
`unpack`), with real state of dimension `2N` (`Re`/`Im` concatenated) and
observables `"z"`, `"r"`, `"theta"`:

```python
from oscnet import StuartLandauModel

model = StuartLandauModel(lam=1.0, mu=0.5)
net = OscillatorNetwork.all_to_all(N=5, K=1.0, omega=np.ones(5), model=model)
x0 = np.random.normal(scale=0.5, size=2 * 5)
result = net.solve(x0, t_span=(0, 30))
r = result.unpack()["r"]
```

### Clamped units

Any oscillator can be held at an externally supplied phase instead of being
integrated -- the same mechanism covers fixed inputs, a grounded reference,
or a training target, since all three are just "one more row/column of
`K`/`omega` that doesn't integrate":

```python
clamped_mask = np.array([True, True, False, False])   # oscillators 0, 1 clamped
x_clamped = np.array([0.0, np.pi])                      # their fixed phases
x0_free = np.array([0.1, -0.1])                          # free oscillators 2, 3

result = net.solve_clamped(x0_free, clamped_mask, x_clamped, t_span=(0, 10))
theta = result.unpack()["theta"]   # full (N, T) trajectory; clamped rows are constant
```

### Equilibrium Propagation

`oscnet.experiments.general_ep` trains a tripartite (input/hidden/output)
oscillator network by EP, built entirely on the clamped-units mechanism
above (ground reference and nudge target are clamped oscillators in one
augmented `K`, not special-cased formulas) -- see the module docstring for
the exact construction. Both the standard discrete two-phase protocol and a
continuous-time nudge are supported:

```python
from oscnet.experiments import general_ep as ep

P = ep.init_params(n_in=2, n_h=4, n_out=1, seed=0)
acc, cost = ep.train_epoch(X, y, P, n_h=4, n_out=1, eta=0.5, beta=0.2)   # discrete free+nudge

# Continuous-time alternative: one trajectory with a time-varying nudge
# strength beta(t), instead of two separate discrete relaxations.
theta_h, theta_o = ep.relax_continuous(
    X, P, n_h=4, n_out=1, beta_fn=lambda t: 0.6 * min(1.0, t / 4.0), y=Y, t_span=(0, 12),
)
```

Because the dynamics are parameterized by a `model=` argument (default
`KuramotoModel(alpha=0.0)`), training against a different phase model
(Sakaguchi-Kuramoto, Stuart-Landau) is a matter of passing a different
`OscillatorModel`, not rewriting the training loop.

The output cost of the nudged phases is selected with `cost=` in
`relax`, `train_epoch` and the PyTorch `ep_torch.relax_nudge_t`/`epoca_t`
(`oscnet.experiments.costs`):

```python
acc, cost = ep.train_epoch(X, y, P, n_h=4, n_out=1, cost="cosine")          # 1 - cos d (default)
acc, cost = ep.train_epoch(X, y, P, n_h=4, n_out=1, cost="log", eps=0.1)    # -ln(1 + eps + cos d)
```

The cosine cost is the coupling of each output to a clamped target
oscillator, so it can be built into a physical network; its force vanishes
when an output is opposite its target. The logarithmic cost (Wang et al.,
2024, with `eps` added to keep it finite at `d = pi`) keeps a large force
there, which helps training escape that configuration.

### Architecture search

`oscnet.optimization` searches the architecture of an EP network.
`topology` encodes a flat tripartite network as a binary edge mask, and
`moead_layers` searches layered architectures (number of hidden layers,
oscillators per layer and connection density) with a three-objective
MOEA/D: validation accuracy, number of couplings and number of hidden
oscillators. The evaluation of each candidate (EP training) is supplied by
the caller:

```python
from oscnet.optimization import LayeredSpace, LayeredMOEAD, MOEADLayersConfig

def evaluate(archs):          # one validation accuracy per architecture
    return [train_and_validate(a) for a in archs]

space = LayeredSpace(n_in=4, n_out=3, L_max=4, W_max=4)
search = LayeredMOEAD(space, evaluate, MOEADLayersConfig(), seed=0)
state = search.run(generations=30)   # state.archive: non-dominated architectures
```

## Architecture

```
src/oscnet/
  core/
    models.py          # OscillatorModel (ABC), KuramotoModel, StuartLandauModel;
                        #   rhs_numpy/rhs_numpy_batched[_sparse] (the default integration
                        #   path, see "Integrator" below); clamped_state_indices
    network.py          # OscillatorNetwork (topologies: all-to-all, ring, ER, networkx);
                        #   solve() / solve_clamped()
    integrators.py       # solve() dispatch; rk4_step() shared fixed-step primitive;
                        #   build_clamped_rhs / get_rhs_numpy_batched[_clamped][_sparse]
    step_analysis.py    # spectral radius (exact AD), adaptive-step trace, h_optimal search
  observables/
    order_parameter.py  # r(t), psi(t)
    energy.py            # E(theta(t)), dE/dt (analytical + FD cross-check)
    synchrony.py          # phase-locking detection, phase clustering
  experiments/
    general_ep.py         # generic tripartite EP, built on core's clamped units;
                        #   relax() (discrete) and relax_continuous() (continuous nudge)
    ep_torch.py           # batched PyTorch RK4 relaxation (CPU/GPU) with the same EP rule;
                        #   the relaxation used to train the networks of the thesis
    costs.py              # output costs: cosine (1 - cos d) and logarithmic (-ln(1 + eps + cos d))
  optimization/
    topology.py           # flat tripartite E_max, binary encoding, feasibility/repair,
                        #   add/remove/rewire-edge operators
    moead_layers.py        # three-objective MOEA/D over layered architectures (accuracy, couplings,
                        #   hidden oscillators); the architecture search of the thesis
tests/         # pytest -- see "Tests" below
examples/      # iris_ep.py: train and evaluate a 4/1/3 network on Iris with EP
```

## Design decisions

- **Integrator**: `solve()`'s default path evaluates each model's
  `rhs_numpy` (closed-form numpy) through `scipy.integrate.solve_ivp`
  (`RK45` by default; `Radau`/`LSODA` available) -- an adaptive,
  error-controlled integrator with no symbolic construction cost. This
  replaced an earlier CasADi-default design: CasADi's dense symbolic
  construction measured ~86x slower than a native numpy RHS at N=500 (the
  construction cost, not the integration itself, dominates), and the
  library's old `"scipy"` path was not actually independent of that cost --
  it evaluated the same CasADi-built expression per step. CasADi is kept,
  deliberately scoped down, for the few places exact algorithmic
  differentiation earns its cost: `step_analysis.jacobian_spectral_radius`
  and `observables.energy_derivative_analytical`. `method="casadi"` remains
  available on `solve()` purely as an independent cross-check against the
  numpy path, not as the recommended backend.
- **Clamped units**: an oscillator with its phase held fixed externally
  (an input, a ground/bias reference, a training target) is not a special
  case -- it is any oscillator excluded from the integrated state while
  still coupling to the rest via `K`/`omega`
  (`OscillatorModel.clamped_state_indices`,
  `core.integrators.get_rhs_numpy[_batched]_clamped[_sparse]`). This is
  what lets `experiments.general_ep` be built directly on `core` instead of
  reimplementing Kuramoto-style coupling by hand.
- **Equilibrium Propagation**: `general_ep`'s augmented network (ground
  reference and nudge target as clamped oscillators in one `K`, alongside
  the tripartite input/hidden/output blocks) is exactly the
  `KuramotoModel(alpha=0.0)` convention, not an independent rederivation --
  `tests/test_general_ep_core_equivalence.py` locks this in. A sparse-edge
  evaluation path (`rhs_numpy_batched_sparse`) keeps the many short
  relaxations a training run or an architecture search performs close to
  the cost of a hand-specialized implementation, without duplicating the
  underlying physics.
- **`energy()`/`dE/dt`** are only defined for Kuramoto with `alpha=0` and
  symmetric `K` (the gradient-flow case); `None`/an explicit exception is
  returned in any other case, never assumed silently.
- **Dense `K`**: internally `K` is always densified (from an ndarray,
  `scipy.sparse`, or `networkx.Graph`). With the integrator now a native
  numpy RHS rather than a CasADi symbolic build, this is an `O(N^2)`
  memory/compute cost per evaluation (comfortable into the low thousands),
  not the harder symbolic-construction limit of the earlier CasADi-default
  design.

## Tests

```bash
pytest tests/ -v
```

The tests cover, among other things: the model-interface contract,
Stuart-Landau's real 2N state, closed-form analytical solutions (isolated
oscillator, fully decoupled network, Stuart-Landau limit cycle), the
2-oscillator analytical sync threshold (`K_c = |omega1-omega2| / 2`,
re-derived for this library's un-normalized `K_ij` convention), invariant
conservation (phase centroid, non-increasing energy), agreement between
analytical and finite-difference `dE/dt`, cross-validation between the
numpy and CasADi integration paths, dense/sparse `K` equivalence, clamped
units (numpy vs. CasADi cross-check, batched vs. single-sample), continuous
vs. discrete EP equivalence at the two limits where they coincide, networkx
topology construction, exact vs. finite-difference Jacobians, h_optimal
convergence order, synchrony detection, `OscillatorNetwork` input validation, and the formal equivalence between
tripartite EP (`experiments/general_ep.py`) and the `KuramotoModel`
convention over an augmented network (clamped inputs + ground oscillator +
virtual nudge target) -- see `tests/test_general_ep_core_equivalence.py`
-- and the agreement of the PyTorch relaxation (`experiments/ep_torch.py`)
with `general_ep.relax` and with `scipy.integrate.solve_ivp`, for the free
and both nudged phases (`tests/test_torch_relaxation.py`), and the two output
costs, their forces and the NumPy/PyTorch agreement of the logarithmic one
(`tests/test_costs.py`), and the layered MOEA/D: decoding and repair,
archive, hypervolume and a short search (`tests/test_moead_layers.py`). The
PyTorch tests are skipped when PyTorch is not installed.

## Known limitations

- Dense `K` construction: `O(N^2)` memory/compute per RHS evaluation,
  comfortable into the low thousands with the numpy-native default path
  (see "Design decisions" above); a genuinely sparse-edge-list evaluation
  would scale further for very large, very sparse networks but is not the
  default (`core.models.rhs_numpy_batched_sparse` exists for exactly this
  case in the batched/EP workload, but is not wired into `solve()`).
- `scipy`'s implicit methods (`Radau`/`LSODA`) are not benchmarked past
  N~100 here; they estimate their Jacobian numerically, which compounds
  with an already non-trivial RHS cost at larger N.

## License

MIT (see `LICENSE`).
