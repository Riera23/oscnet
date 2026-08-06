"""Parameter sweeps (K, omega, N, topology) with optional joblib parallelism.

Each grid point runs an independent ``OscillatorNetwork.solve()`` +
observable computation; joblib parallelizes across grid points (scipy
backend recommended for parallel sweeps, since each worker builds its own
small CasADi graph otherwise -- fine for a handful of workers, but the
dense O(N^2) symbolic build cost from report decision #3/#8 is paid per
worker, so very large sweeps at large N should prefer method="scipy").
"""

from __future__ import annotations

import itertools
from typing import Callable

import numpy as np

try:
    from joblib import Parallel, delayed
except ImportError:  # pragma: no cover - optional dependency
    Parallel = None
    delayed = None


def sweep(
    network_factory: Callable[..., tuple],
    param_grid: dict[str, np.ndarray],
    t_span: tuple[float, float],
    observable_fns: dict[str, Callable],
    n_jobs: int = 1,
    method: str = "scipy",
    **solve_kwargs,
) -> list[dict]:
    """Run ``network_factory(**params) -> (network, x0)`` over the Cartesian
    product of ``param_grid``, solve each, and evaluate ``observable_fns``
    (a dict of ``name -> fn(SolveResult) -> value``) on each result.

    Parameters
    ----------
    network_factory : callable
        Given one combination of parameter values (as keyword args matching
        ``param_grid``'s keys), returns ``(OscillatorNetwork, x0)``.
    param_grid : dict[str, ndarray]
        Parameter name -> array of values to sweep over.
    t_span : (t0, tf)
    observable_fns : dict[str, callable]
        Each callable receives the ``SolveResult`` and returns a scalar (or
        array) to record.
    n_jobs : int
        Passed to joblib's ``Parallel`` (1 = sequential, -1 = all cores).
    method : str
        Integrator backend passed to ``network.solve()``.

    Returns
    -------
    list[dict]
        One dict per grid point: the parameter values plus each observable.
    """
    keys = list(param_grid.keys())
    combos = list(itertools.product(*(param_grid[k] for k in keys)))

    def _run(combo):
        params = dict(zip(keys, combo))
        network, x0 = network_factory(**params)
        result = network.solve(x0, t_span, method=method, **solve_kwargs)
        row = dict(params)
        for name, fn in observable_fns.items():
            row[name] = fn(result)
        return row

    if n_jobs != 1 and Parallel is not None:
        rows = Parallel(n_jobs=n_jobs)(delayed(_run)(c) for c in combos)
    else:
        rows = [_run(c) for c in combos]
    return rows
