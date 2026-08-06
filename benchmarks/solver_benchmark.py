"""A2.1 solver benchmark: CasADi/CVODES vs. scipy (RK45/Radau/LSODA) vs.
diffrax (JAX), with quantitative wall-time, error, invariant-conservation,
and stiff-vs-weak-coupling comparisons. See report/INFORME_TECNICO.md for
the narrative discussion of these results.

Scoping decisions made explicit here (see report for full justification):

- Wall time is swept over N in {10, 50, 100, 500} for all three backends
  (using the library's own get_rhs_numpy for scipy, i.e. scipy is measured
  exactly as a user of ``OscillatorNetwork.solve(method="scipy")`` would
  experience it -- built on top of the same CasADi-evaluated vector field
  as the "casadi" backend, NOT a hand-optimized numpy RHS). N=2000 is run
  for scipy and diffrax only:
    * CasADi's dense symbolic build/Jacobian setup does not finish in
      reasonable time at N=2000 on this machine (extrapolating from the
      N=500 measurement below), consistent with the O(N^2) expression-graph
      construction cost discussed in the report (decision #8) -- it is
      skipped rather than left to run indefinitely.
    * For N=2000, scipy is run with a hand-vectorized *plain numpy* RHS
      (not the library's CasADi-backed one) to show what a fair
      array-based implementation can achieve -- see the "RHS evaluation
      cost" section below for why this distinction matters and is reported
      honestly rather than glossed over.
- The high-precision reference (scipy Radau, rtol=atol=1e-12) is only
  computed at N in {10, 50, 100}: at N=500 it already takes ~40s at N=100
  and scales badly, so global-error curves stop at N=100 (explicitly
  logged, not silently dropped -- see "no silent caps" below).
"""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.core.integrators import get_rhs_numpy
from oscnet.experiments.jax_models import solve_diffrax_kuramoto

OUT_DIR = Path(__file__).parent / "results"
OUT_DIR.mkdir(exist_ok=True)

N_GRID = [10, 50, 100, 500]
# Radau/LSODA are implicit and scipy estimates their Jacobian numerically
# (N extra RHS evaluations per Jacobian update, each paying the same
# per-call CasADi dispatch cost as every other RHS eval here) -- this
# compounds badly and N=500 does not finish in under 40s (measured: killed
# by an explicit timeout during development). Capped at N=100 for the
# implicit scipy methods; logged explicitly below, not silently dropped.
N_GRID_IMPLICIT = [10, 50, 100]
N_EXTRA = [2000]
N_REFERENCE = [10, 50, 100]  # tight-tolerance reference only computed here
T_SPAN = (0, 10)
N_TEVAL = 50
SEED = 0


def make_network(N, K_scale=1.0, seed=SEED):
    rng = np.random.default_rng(seed)
    model = KuramotoModel(alpha=0.0)
    omega = rng.normal(size=N)
    net = OscillatorNetwork.all_to_all(N, K=K_scale, omega=omega, model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)
    return net, x0


def numpy_vectorized_rhs(K, omega, N):
    """Hand-vectorized plain-numpy RHS (no CasADi involved at all), used
    only for the N=2000 scipy data point -- see module docstring."""

    def f(t, theta):
        diff = theta[None, :] - theta[:, None]
        return omega + np.sum(K * np.sin(diff), axis=1) / N

    return f


def time_it(fn):
    t0 = time.perf_counter()
    result = fn()
    return result, time.perf_counter() - t0


def run_wall_time_sweep():
    rows = []
    t_eval = np.linspace(*T_SPAN, N_TEVAL)

    for N in N_GRID:
        net, x0 = make_network(N)

        res, dt = time_it(lambda: net.solve(x0, T_SPAN, t_eval=t_eval, method="casadi", rtol=1e-8, atol=1e-10))
        rows.append({"N": N, "backend": "casadi", "wall_time_s": dt})
        print(f"[wall-time] N={N:5d} casadi           {dt:8.3f}s")

        methods = ["RK45"] if N not in N_GRID_IMPLICIT else ["RK45", "Radau", "LSODA"]
        for scipy_method in methods:
            res, dt = time_it(
                lambda m=scipy_method: net.solve(
                    x0, T_SPAN, t_eval=t_eval, method="scipy", scipy_method=m, rtol=1e-8, atol=1e-10
                )
            )
            rows.append({"N": N, "backend": f"scipy:{scipy_method}", "wall_time_s": dt})
            print(f"[wall-time] N={N:5d} scipy:{scipy_method:<9s} {dt:8.3f}s")
        if N not in N_GRID_IMPLICIT:
            print(f"[wall-time] N={N:5d} scipy:Radau/LSODA SKIPPED (implicit Jacobian "
                  f"estimation cost explodes at this N -- see report limitations)")

        _, dt = time_it(
            lambda: solve_diffrax_kuramoto(net.K, net.omega, x0, T_SPAN, t_eval)
        )
        rows.append({"N": N, "backend": "diffrax", "wall_time_s": dt})
        print(f"[wall-time] N={N:5d} diffrax          {dt:8.3f}s (incl. jit)")

    for N in N_EXTRA:
        net, x0 = make_network(N)
        f = numpy_vectorized_rhs(net.K, net.omega, N)
        _, dt = time_it(
            lambda: solve_ivp(f, T_SPAN, x0, method="RK45", t_eval=t_eval, rtol=1e-8, atol=1e-10)
        )
        rows.append({"N": N, "backend": "scipy:RK45 (numpy RHS)", "wall_time_s": dt})
        print(f"[wall-time] N={N:5d} scipy:RK45(numpy) {dt:8.3f}s  <- CasADi skipped, see limitations")

        _, dt = time_it(
            lambda: solve_diffrax_kuramoto(net.K, net.omega, x0, T_SPAN, t_eval)
        )
        rows.append({"N": N, "backend": "diffrax", "wall_time_s": dt})
        print(f"[wall-time] N={N:5d} diffrax          {dt:8.3f}s  <- CasADi skipped, see limitations")

    return rows


def run_error_vs_reference():
    rows = []
    t_eval = np.linspace(*T_SPAN, N_TEVAL)

    for N in N_REFERENCE:
        net, x0 = make_network(N)
        rhs = get_rhs_numpy(net)

        ref = solve_ivp(rhs, T_SPAN, x0, method="Radau", t_eval=t_eval, rtol=1e-12, atol=1e-12)

        res_c = net.solve(x0, T_SPAN, t_eval=t_eval, method="casadi", rtol=1e-8, atol=1e-10)
        err_c = float(np.max(np.abs(res_c.x - ref.y)))
        rows.append({"N": N, "backend": "casadi", "max_error_vs_ref": err_c})

        for scipy_method in ["RK45", "Radau", "LSODA"]:
            res_s = net.solve(
                x0, T_SPAN, t_eval=t_eval, method="scipy", scipy_method=scipy_method, rtol=1e-8, atol=1e-10
            )
            err_s = float(np.max(np.abs(res_s.x - ref.y)))
            rows.append({"N": N, "backend": f"scipy:{scipy_method}", "max_error_vs_ref": err_s})

        traj_jax = solve_diffrax_kuramoto(net.K, net.omega, x0, T_SPAN, t_eval, rtol=1e-8, atol=1e-10)
        err_j = float(np.max(np.abs(traj_jax - ref.y)))
        rows.append({"N": N, "backend": "diffrax", "max_error_vs_ref": err_j})

        print(f"[error]     N={N:5d} casadi={err_c:.2e} diffrax={err_j:.2e}")

    print(
        f"[error] Global-error curves stop at N={N_REFERENCE[-1]} -- the "
        f"rtol=atol=1e-12 Radau reference already costs ~40s to compute at "
        f"N=100 and scales badly; N=500/2000 reference points are not "
        f"computed (explicitly logged here, not silently dropped)."
    )
    return rows


def run_casadi_cvodes_cross_check():
    """Cross-check the scipy Radau (1e-12) reference against CasADi CVODES
    at the same tight tolerance, once, for a single small N (report
    decision #5: two independent implicit solvers agreeing at tight
    tolerance is much stronger evidence of correctness than two
    invocations of the same solver family)."""
    N = 10
    net, x0 = make_network(N)
    t_eval = np.linspace(*T_SPAN, N_TEVAL)
    rhs = get_rhs_numpy(net)

    ref_scipy = solve_ivp(rhs, T_SPAN, x0, method="Radau", t_eval=t_eval, rtol=1e-12, atol=1e-12)
    res_casadi = net.solve(x0, T_SPAN, t_eval=t_eval, method="casadi", rtol=1e-12, atol=1e-12)

    err = float(np.max(np.abs(ref_scipy.y - res_casadi.x)))
    print(f"[cross-check] scipy Radau(1e-12) vs CasADi CVODES(1e-12) at N={N}: max diff = {err:.3e}")
    return {"N": N, "scipy_radau_vs_casadi_cvodes_1e-12": err}


def run_invariant_check():
    """Phase centroid sum_i theta_i must be conserved (up to numerical
    error) for symmetric K, omega=0 -- see tests/test_energy_conservation.py
    for the exact derivation of why."""
    N = 20
    rng = np.random.default_rng(1)
    A = rng.uniform(0, 2.0, size=(N, N))
    K = (A + A.T) / 2
    np.fill_diagonal(K, 0.0)
    model = KuramotoModel(alpha=0.0)
    net = OscillatorNetwork(N, K, omega=np.zeros(N), model=model)
    x0 = rng.uniform(-np.pi, np.pi, N)

    rows = []
    for method, kwargs in [("casadi", {}), ("scipy:RK45", {"method": "scipy", "scipy_method": "RK45"})]:
        solve_kwargs = kwargs if method != "casadi" else {"method": "casadi"}
        res = net.solve(x0, (0, 50), rtol=1e-10, atol=1e-12, **solve_kwargs)
        centroid = np.sum(res.x, axis=0)
        drift = float(np.max(np.abs(centroid - centroid[0])))
        rows.append({"backend": method, "phase_centroid_drift": drift})
        print(f"[invariant] {method:<12s} phase centroid drift = {drift:.3e}")
    return rows


def run_stiff_vs_weak_regime():
    """Compare solver step-count diagnostics near full synchronization
    (large K -> flat energy landscape near the attractor, but locally
    stiff during transient collapse) vs. weak coupling (incoherent,
    non-stiff) -- report decision context for the step_analysis module."""
    N = 50
    rng = np.random.default_rng(2)
    omega = rng.normal(scale=0.3, size=N)
    x0 = rng.uniform(-np.pi, np.pi, N)
    model = KuramotoModel(alpha=0.0)

    rows = []
    for label, K in [("weak (K=0.2)", 0.2), ("strong/near-sync (K=8.0)", 8.0)]:
        net = OscillatorNetwork.all_to_all(N, K=K, omega=omega, model=model)
        res_c = net.solve(x0, (0, 20), method="casadi", rtol=1e-8, atol=1e-10)
        res_s = net.solve(x0, (0, 20), method="scipy", scipy_method="RK45", rtol=1e-8, atol=1e-10)
        rows.append(
            {
                "regime": label,
                "casadi_nsteps": res_c.info.get("nsteps"),
                "scipy_nfev": res_s.info.get("nfev"),
            }
        )
        print(f"[stiffness] {label:<28s} casadi nsteps={res_c.info.get('nsteps')}  scipy nfev={res_s.info.get('nfev')}")
    return rows


def plot_wall_time(rows, path):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    backends = sorted(set(r["backend"] for r in rows))
    for backend in backends:
        pts = sorted([(r["N"], r["wall_time_s"]) for r in rows if r["backend"] == backend])
        if len(pts) < 2:
            ax.scatter(*zip(*pts), label=backend)
            continue
        Ns, ts = zip(*pts)
        ax.plot(Ns, ts, marker="o", label=backend)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("N")
    ax.set_ylabel("wall time (s)")
    ax.set_title("A2.1: wall time vs. N")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_error(rows, path):
    fig, ax = plt.subplots(figsize=(6, 4.5))
    backends = sorted(set(r["backend"] for r in rows))
    for backend in backends:
        pts = sorted([(r["N"], r["max_error_vs_ref"]) for r in rows if r["backend"] == backend])
        Ns, errs = zip(*pts)
        ax.plot(Ns, errs, marker="o", label=backend)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("N")
    ax.set_ylabel("max error vs. Radau(1e-12) reference")
    ax.set_title("A2.1: global error vs. N")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    print("=== Wall-time sweep ===")
    wall_time_rows = run_wall_time_sweep()

    print("\n=== Error vs. high-precision reference ===")
    error_rows = run_error_vs_reference()

    print("\n=== CasADi/CVODES vs scipy Radau cross-check (tight tolerance) ===")
    cross_check = run_casadi_cvodes_cross_check()

    print("\n=== Invariant conservation (symmetric K, omega=0) ===")
    invariant_rows = run_invariant_check()

    print("\n=== Stiff (near-sync) vs weak-coupling step-count diagnostics ===")
    stiffness_rows = run_stiff_vs_weak_regime()

    results = {
        "wall_time": wall_time_rows,
        "error_vs_reference": error_rows,
        "cross_check": cross_check,
        "invariants": invariant_rows,
        "stiffness": stiffness_rows,
        "notes": {
            "autodiff": (
                "CasADi: exact symbolic Jacobian/gradient available for free via "
                "casadi.jacobian/casadi.gradient on the same graph used for "
                "integration (used throughout core.step_analysis and "
                "observables.energy). diffrax/JAX: differentiable via jax.grad/"
                "jax.jacfwd through the independent JAX implementation in "
                "experiments/jax_models.py, including backprop through the ODE "
                "solve itself (not exercised numerically in this benchmark -- "
                "qualitative note only, per report decision #1)."
            )
        },
    }
    with open(OUT_DIR / "solver_benchmark_results.json", "w") as f:
        json.dump(results, f, indent=2)

    plot_wall_time(wall_time_rows, OUT_DIR / "wall_time_vs_N.png")
    plot_error(error_rows, OUT_DIR / "error_vs_N.png")

    print(f"\nSaved results to {OUT_DIR}/solver_benchmark_results.json and PNGs.")


if __name__ == "__main__":
    main()
