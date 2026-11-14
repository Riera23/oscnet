"""Figuras del capitulo de integracion numerica: tiempo de pared de cada integrador en funcion de N y paso aceptado
por el controlador adaptativo de RK45 en funcion del tiempo para varias coherencias iniciales r(0).

- tiempo_vs_N: lee benchmarks/results/solver_benchmark_results.json (clave wall_time).
- paso_vs_tiempo: repite la parte A de benchmarks/step_analysis_report.py (N=30, K=3 con el campo dividido por N, omega=0, semilla 1, t en [0,15],
  rtol=1e-8, atol=1e-10) y verifica que r(0) logrado y el paso medio coincidan con los de step_analysis_results.json.
Uso: python -I figuras_integradores.py
Salida: docs/libro/figuras/fig_05_tiempo_vs_N.png, fig_05_paso_vs_tiempo.png
"""
import json
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "benchmarks"))
import estilo_figuras as ef  # noqa: E402
from estilo_figuras import plt, RAIZ  # noqa: E402

BENCH = RAIZ / "benchmarks" / "results"
NOMBRES = {"casadi": "CasADi/CVODES", "scipy:RK45": "SciPy RK45", "scipy:Radau": "SciPy Radau", "scipy:LSODA": "SciPy LSODA",
           "diffrax": "diffrax (Dopri5)", "scipy:RK45 (numpy RHS)": "RK45, campo en NumPy"}


def tiempo_vs_N():
    filas = json.loads((BENCH / "solver_benchmark_results.json").read_text())["wall_time"]
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for i, b in enumerate(["casadi", "scipy:RK45", "scipy:Radau", "scipy:LSODA", "diffrax"]):
        pts = sorted((f["N"], f["wall_time_s"]) for f in filas if f["backend"] == b)
        ax.plot(*zip(*pts), "o-", color=ef.CICLO[i], label=NOMBRES[b])
    pts = [(f["N"], f["wall_time_s"]) for f in filas if f["backend"] == "scipy:RK45 (numpy RHS)"]
    ax.plot(*zip(*pts), "s", color=ef.MARRON, ms=7, label=NOMBRES["scipy:RK45 (numpy RHS)"])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(r"Número de osciladores $N$")
    ax.set_ylabel("Tiempo de ejecución (s)")
    ax.legend(loc="lower right")
    ef.guardar(fig, "fig_05_tiempo_vs_N.png")


def paso_vs_tiempo():
    import step_analysis_report as sa
    from oscnet import KuramotoModel
    from oscnet.core.integrators import get_rhs_numpy
    from oscnet.core.step_analysis import accepted_step_trace
    ref = json.loads((BENCH / "step_analysis_results.json").read_text())["step_vs_r0"]
    N, K = 30, 3.0
    # los resultados guardados usan el campo dividido por N (K_ij = K/N), como la prueba de integradores
    net, rng = sa.make_network(N, K / N, omega_scale=0.0, seed=1)
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for r0, fila in zip([0.0, 0.2, 0.4, 0.6, 0.8, 0.95], ref):
        theta0 = sa.sample_theta0(N, r0, rng)
        r_log = sa.achieved_r0(theta0)
        assert abs(r_log - fila["r0_achieved"]) < 1e-9, (r_log, fila["r0_achieved"])
        t, h = accepted_step_trace(get_rhs_numpy(net), theta0, (0, 15), scipy_method="RK45", rtol=1e-8, atol=1e-10)
        assert abs(np.mean(h) - fila["mean_h"]) < 1e-9, (np.mean(h), fila["mean_h"])
        ax.plot(t[1:], h, marker=".", ms=2.5, lw=1.5, label=rf"$r(0)\approx{r_log:.2f}$".replace(".", "{,}"))
    ax.set_xlabel("Tiempo (unidades arbitrarias)")
    ax.set_ylabel("Paso de integración aceptado $h$")
    ax.legend(loc="upper left", fontsize=8.5)
    ef.coma(ax)
    ef.guardar(fig, "fig_05_paso_vs_tiempo.png")


if __name__ == "__main__":
    tiempo_vs_N()
    paso_vs_tiempo()
