"""A2.1.2 step-size analysis: how does the adaptive integrator's effective
step size h(t) depend on the initial coherence r(0) and on the exact
spectral radius of the Jacobian at theta(0)? And how does the optimal
fixed step h_optimal(r0, ||K||) behave, and scale with N?

Methodology (see report and core/step_analysis.py docstring for the full
rationale):

- h(t) traces come from scipy's solve_ivp accepted-step sequence (CasADi's
  CVODES does not expose this through its Python API -- CasADi is used only
  for the exact Jacobian/spectral radius below).
- Initial conditions with a prescribed coherence r(0) are sampled from a
  von Mises distribution whose concentration kappa is chosen (by root-
  finding on r(kappa) = I1(kappa)/I0(kappa)) so that the *expected* order
  parameter matches the target r0; finite-N fluctuations mean the
  *achieved* r0 is reported alongside the target, not assumed equal.
- The 2D h_optimal(r0, ||K||) heatmap and the N-scaling sweep use small N
  (10-20) and a modest grid to keep total runtime reasonable -- each grid
  point requires a tight-tolerance reference solve plus a bisection search
  over fixed-step RK4 solves. Grid size is logged explicitly below (no
  silent coverage cap).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
from scipy.special import i0e, i1e
from scipy.optimize import brentq

from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.core.integrators import get_rhs_numpy
from oscnet.core.step_analysis import (
    jacobian_spectral_radius,
    accepted_step_trace,
    sweep_r0_K_heatmap,
)

OUT_DIR = Path(__file__).parent / "results"
OUT_DIR.mkdir(exist_ok=True)


def _von_mises_A(kappa: float) -> float:
    if kappa < 1e-8:
        return kappa / 2
    return i1e(kappa) / i0e(kappa)


def kappa_for_r0(r0: float) -> float:
    """Von Mises concentration whose mean resultant length is r0."""
    if r0 < 1e-6:
        return 0.0
    if r0 > 0.9999:
        return 1e4
    return brentq(lambda k: _von_mises_A(k) - r0, 1e-8, 1e4)


def sample_theta0(N: int, r0: float, rng: np.random.Generator) -> np.ndarray:
    kappa = kappa_for_r0(r0)
    if kappa == 0.0:
        return rng.uniform(-np.pi, np.pi, N)
    return rng.vonmises(0.0, kappa, size=N)


def achieved_r0(theta0: np.ndarray) -> float:
    return float(np.abs(np.mean(np.exp(1j * theta0))))


def make_network(N: int, K: float, omega_scale: float = 0.0, seed: int = 0):
    rng = np.random.default_rng(seed)
    model = KuramotoModel(alpha=0.0)
    omega = rng.normal(scale=omega_scale, size=N)
    net = OscillatorNetwork.all_to_all(N, K=K, omega=omega, model=model)
    return net, rng


def part_a_step_vs_r0_and_spectral_radius():
    """h(t) traces and mean-h vs r0 / vs spectral radius."""
    N = 30
    K = 3.0
    r0_values = [0.0, 0.2, 0.4, 0.6, 0.8, 0.95]
    model = KuramotoModel(alpha=0.0)
    net, rng = make_network(N, K, omega_scale=0.0, seed=1)

    fig_t, ax_t = plt.subplots(figsize=(6, 4.5))
    rows = []
    for r0 in r0_values:
        theta0 = sample_theta0(N, r0, rng)
        r0_actual = achieved_r0(theta0)

        rhs = get_rhs_numpy(net)
        t, h = accepted_step_trace(rhs, theta0, (0, 15), scipy_method="RK45", rtol=1e-8, atol=1e-10)
        rho = jacobian_spectral_radius(model, net, theta0)

        ax_t.plot(t[1:], h, marker=".", markersize=2, label=f"r0~{r0_actual:.2f}")
        rows.append(
            {
                "r0_target": r0,
                "r0_achieved": r0_actual,
                "mean_h": float(np.mean(h)),
                "median_h": float(np.median(h)),
                "spectral_radius": rho,
            }
        )
        print(f"[step-vs-r0] r0_target={r0:.2f} r0_achieved={r0_actual:.3f} "
              f"mean_h={np.mean(h):.4f} spectral_radius={rho:.3f}")

    ax_t.set_xlabel("t")
    ax_t.set_ylabel("accepted step h")
    ax_t.set_title(f"h(t) vs initial coherence r(0), N={N}, K={K}")
    ax_t.legend(fontsize=7)
    fig_t.tight_layout()
    fig_t.savefig(OUT_DIR / "step_h_vs_t_by_r0.png", dpi=120)
    plt.close(fig_t)

    fig2, (axr, axj) = plt.subplots(1, 2, figsize=(10, 4))
    r0s = [row["r0_achieved"] for row in rows]
    means = [row["mean_h"] for row in rows]
    rhos = [row["spectral_radius"] for row in rows]

    axr.plot(r0s, means, marker="o")
    axr.set_xlabel("achieved r(0)")
    axr.set_ylabel("mean accepted h")
    axr.set_title("mean h vs initial coherence")

    axj.plot(rhos, means, marker="o")
    axj.set_xlabel("spectral radius of J=df/dtheta at theta(0)")
    axj.set_ylabel("mean accepted h")
    axj.set_title("mean h vs local Jacobian spectral radius")
    axj.set_xscale("log")
    axj.set_yscale("log")

    fig2.tight_layout()
    fig2.savefig(OUT_DIR / "step_h_vs_r0_and_spectral_radius.png", dpi=120)
    plt.close(fig2)

    return rows


def part_b_heatmap():
    """2D heatmap of h_optimal(r0, ||K||); N kept small (10) to bound the
    total cost of this grid (each cell = 1 tight reference solve + a
    bisection search over fixed-step RK4 solves)."""
    N = 10
    r0_values = np.array([0.0, 0.3, 0.6, 0.9])
    K_values = np.array([0.5, 2.0, 5.0, 10.0])
    print(f"[heatmap] grid: {len(r0_values)} x {len(K_values)} = "
          f"{len(r0_values) * len(K_values)} points, N={N} (kept small -- "
          f"see module docstring for why)")

    rng = np.random.default_rng(2)

    def network_factory(r0, K):
        model = KuramotoModel(alpha=0.0)
        net = OscillatorNetwork.all_to_all(N, K=K, omega=np.zeros(N), model=model)
        theta0 = sample_theta0(N, r0, rng)
        return net, theta0

    heatmap = sweep_r0_K_heatmap(
        network_factory,
        r0_values,
        K_values,
        t_span=(0, 5),
        epsilon=1e-4,
        h_bracket=(1e-3, 0.3),
        reference_rtol=1e-11,
        reference_atol=1e-11,
    )

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(
        heatmap, origin="lower", aspect="auto",
        extent=[K_values[0], K_values[-1], r0_values[0], r0_values[-1]],
    )
    ax.set_xlabel("||K|| (uniform all-to-all K)")
    ax.set_ylabel("initial coherence r(0) (target)")
    ax.set_title(f"h_optimal(r0, K), N={N}, eps=1e-4")
    fig.colorbar(im, ax=ax, label="h_optimal")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "h_optimal_heatmap.png", dpi=120)
    plt.close(fig)

    return {
        "N": N,
        "r0_values": r0_values.tolist(),
        "K_values": K_values.tolist(),
        "h_optimal": heatmap.tolist(),
    }


def part_c_scaling_with_N():
    """h_optimal vs N at fixed r0, K -- and vs lambda_max(J) using the same
    runs, to see whether h_optimal tracks N directly or tracks the
    spectral radius (which itself depends on N and K)."""
    from oscnet.core.step_analysis import optimal_fixed_h

    r0 = 0.3
    K = 3.0
    N_values = [5, 10, 20, 40]
    epsilon = 1e-4
    rows = []

    rng = np.random.default_rng(3)
    model = KuramotoModel(alpha=0.0)
    for N in N_values:
        net = OscillatorNetwork.all_to_all(N, K=K, omega=np.zeros(N), model=model)
        theta0 = sample_theta0(N, r0, rng)
        rhs = get_rhs_numpy(net)

        from scipy.integrate import solve_ivp

        ref = solve_ivp(rhs, (0, 5), theta0, method="Radau", rtol=1e-11, atol=1e-11, dense_output=True)
        h_opt = optimal_fixed_h(rhs, theta0, (0, 5), ref.sol, epsilon, h_bracket=(1e-3, 0.3))
        rho = jacobian_spectral_radius(model, net, theta0)
        rows.append({"N": N, "h_optimal": h_opt, "spectral_radius": rho})
        print(f"[scaling] N={N:4d} h_optimal={h_opt:.4f} spectral_radius={rho:.3f}")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    Ns = [r["N"] for r in rows]
    hs = [r["h_optimal"] for r in rows]
    rhos = [r["spectral_radius"] for r in rows]

    ax1.plot(Ns, hs, marker="o")
    ax1.set_xlabel("N")
    ax1.set_ylabel("h_optimal")
    ax1.set_title(f"h_optimal vs N (r0={r0}, K={K})")

    ax2.plot(rhos, hs, marker="o")
    ax2.set_xlabel("spectral radius lambda_max(J)")
    ax2.set_ylabel("h_optimal")
    ax2.set_title("h_optimal vs spectral radius")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "h_optimal_scaling_with_N.png", dpi=120)
    plt.close(fig)

    return rows


def part_d_omega_dispersion():
    """h_optimal vs. frequency heterogeneity, at fixed K and r0.

    Parts A-C above all held omega=0 (identical natural frequencies) and
    only varied initial coherence r0, coupling K, and N. This leaves open
    whether frequency *detuning* (not just coupling strength or initial
    coherence) makes the system locally stiffer. Averaged over a few seeds
    per point, since Part C showed single-realization noise can dominate
    the trend at this grid resolution.
    """
    from scipy.integrate import solve_ivp

    from oscnet.core.step_analysis import optimal_fixed_h

    N = 10
    K = 3.0
    r0 = 0.3
    omega_dispersion_values = [0.0, 0.5, 1.0, 2.0, 4.0]
    epsilon = 1e-4
    n_seeds = 3
    model = KuramotoModel(alpha=0.0)
    rows = []

    for omega_scale in omega_dispersion_values:
        h_opts, rhos = [], []
        for seed in range(n_seeds):
            rng = np.random.default_rng(1000 + seed)
            omega = rng.normal(scale=omega_scale, size=N)
            net = OscillatorNetwork.all_to_all(N, K=K, omega=omega, model=model)
            theta0 = sample_theta0(N, r0, rng)
            rhs = get_rhs_numpy(net)

            ref = solve_ivp(rhs, (0, 5), theta0, method="Radau", rtol=1e-11, atol=1e-11, dense_output=True)
            h_opt = optimal_fixed_h(rhs, theta0, (0, 5), ref.sol, epsilon, h_bracket=(1e-3, 0.3))
            rho = jacobian_spectral_radius(model, net, theta0)
            h_opts.append(h_opt)
            rhos.append(rho)

        row = {
            "omega_dispersion": omega_scale,
            "h_optimal_mean": float(np.mean(h_opts)),
            "h_optimal_std": float(np.std(h_opts)),
            "h_optimal_values": h_opts,
            "spectral_radius_mean": float(np.mean(rhos)),
        }
        rows.append(row)
        print(
            f"[omega-dispersion] scale={omega_scale:.2f} "
            f"h_opt_mean={row['h_optimal_mean']:.4f} +- {row['h_optimal_std']:.4f}  "
            f"rho_mean={row['spectral_radius_mean']:.3f}  (n_seeds={n_seeds})"
        )

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    scales = [r["omega_dispersion"] for r in rows]
    means = [r["h_optimal_mean"] for r in rows]
    stds = [r["h_optimal_std"] for r in rows]
    rhos = [r["spectral_radius_mean"] for r in rows]

    ax1.errorbar(scales, means, yerr=stds, marker="o", capsize=3)
    ax1.set_xlabel("dispersión de omega (std)")
    ax1.set_ylabel("h_optimal (media +- std sobre semillas)")
    ax1.set_title(f"h_optimal vs dispersión de omega (K={K}, r0={r0}, N={N})")

    ax2.plot(scales, rhos, marker="o")
    ax2.set_xlabel("dispersión de omega (std)")
    ax2.set_ylabel("radio espectral medio en theta(0)")
    ax2.set_title("radio espectral vs dispersión de omega")

    fig.tight_layout()
    fig.savefig(OUT_DIR / "h_optimal_vs_omega_dispersion.png", dpi=120)
    plt.close(fig)

    return rows


def part_e_omega_K_heatmap():
    """2D heatmap of h_optimal over (omega_dispersion, K), at fixed r0.

    Reuses sweep_r0_K_heatmap's generic (param1, param2) grid machinery --
    here param1 is omega_dispersion rather than r0. Single seed per cell
    (like Part B's r0-vs-K heatmap), so read this as a qualitative map, not
    a statistically averaged one -- see Part D above for the seed-averaged
    1D slice at K=3.0.
    """
    N = 10
    r0 = 0.3  # fixed target initial coherence
    omega_dispersion_values = np.array([0.0, 1.0, 2.0, 4.0])
    K_values = np.array([0.5, 2.0, 5.0, 10.0])
    print(
        f"[omega-K heatmap] grid: {len(omega_dispersion_values)} x {len(K_values)} = "
        f"{len(omega_dispersion_values) * len(K_values)} points, N={N}, r0={r0} "
        f"(single seed per cell -- see docstring)"
    )

    rng = np.random.default_rng(4)

    def network_factory(omega_scale, K):
        model = KuramotoModel(alpha=0.0)
        omega = rng.normal(scale=omega_scale, size=N)
        net = OscillatorNetwork.all_to_all(N, K=K, omega=omega, model=model)
        theta0 = sample_theta0(N, r0, rng)
        return net, theta0

    heatmap = sweep_r0_K_heatmap(
        network_factory,
        omega_dispersion_values,
        K_values,
        t_span=(0, 5),
        epsilon=1e-4,
        h_bracket=(1e-3, 0.3),
        reference_rtol=1e-11,
        reference_atol=1e-11,
    )

    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(
        heatmap, origin="lower", aspect="auto",
        extent=[K_values[0], K_values[-1], omega_dispersion_values[0], omega_dispersion_values[-1]],
    )
    ax.set_xlabel("||K|| (uniform all-to-all K)")
    ax.set_ylabel("dispersión de omega (std)")
    ax.set_title(f"h_optimal(omega_dispersion, K), N={N}, r0={r0}, eps=1e-4")
    fig.colorbar(im, ax=ax, label="h_optimal")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "h_optimal_heatmap_omega_vs_K.png", dpi=120)
    plt.close(fig)

    return {
        "N": N,
        "r0": r0,
        "omega_dispersion_values": omega_dispersion_values.tolist(),
        "K_values": K_values.tolist(),
        "h_optimal": heatmap.tolist(),
    }


def main():
    print("=== Part A: h(t) vs r(0) and spectral radius ===")
    rows_a = part_a_step_vs_r0_and_spectral_radius()

    print("\n=== Part B: 2D heatmap h_optimal(r0, K) ===")
    result_b = part_b_heatmap()

    print("\n=== Part C: h_optimal scaling with N ===")
    rows_c = part_c_scaling_with_N()

    print("\n=== Part D: h_optimal vs omega dispersion (seed-averaged) ===")
    rows_d = part_d_omega_dispersion()

    print("\n=== Part E: 2D heatmap h_optimal(omega_dispersion, K) ===")
    result_e = part_e_omega_K_heatmap()

    results = {
        "step_vs_r0": rows_a,
        "heatmap": result_b,
        "scaling_with_N": rows_c,
        "omega_dispersion": rows_d,
        "omega_K_heatmap": result_e,
    }
    with open(OUT_DIR / "step_analysis_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved results to {OUT_DIR}/step_analysis_results.json and PNGs.")


if __name__ == "__main__":
    main()
