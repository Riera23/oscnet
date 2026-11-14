"""Figuras del sustrato RLC (libro, seccion de software, barridos de XOR): sensibilidad a la dispersion de
frecuencias sigma_omega, desfasaje de Sakaguchi con n_h=3 y paisaje energetico de la red entrenada.

Lee experimentos/resultados/RLC_BARRIDO_SIGMA_OMEGA, RLC_BARRIDO_ALPHA_NH3 y RLC_VALIDACION_XOR.
Las barras de error son el desvio muestral (n-1) guardado en los JSON (campo desvio_muestral).
Uso: python -I figuras_rlc_barridos.py
Salida: docs/libro/figuras/fig_08_rlc_sensibilidad_omega.png, fig_08_rlc_sakaguchi_nh3.png, fig_08_rlc_paisaje_energetico.png
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilo_figuras as ef  # noqa: E402
from estilo_figuras import plt, AZUL, ROJO, RAIZ  # noqa: E402

RES = RAIZ / "experimentos" / "resultados"


def cargar(nombre):
    return json.loads((RES / nombre / "resumen.json").read_text())


def fig_sensibilidad_omega():
    filas = cargar("RLC_BARRIDO_SIGMA_OMEGA")["filas"]
    x = [f["valor"] for f in filas]
    m = [f["media"] for f in filas]
    s = [f["desvio_muestral"] for f in filas]
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.errorbar(x, m, yerr=s, fmt="o-", color=AZUL, capsize=4, elinewidth=1.4)
    ax.set_xscale("symlog", linthresh=0.1, linscale=0.6)
    ax.set_xlim(-0.03, 14)
    ax.set_xticks([0, 0.1, 0.5, 1, 5, 10])
    ax.set_xticklabels(["0", "0,1", "0,5", "1", "5", "10"])
    ax.minorticks_off()
    ax.set_ylim(0.3, 1.05)
    ef.coma(ax)
    ax.set_xlabel(r"Dispersión de frecuencia natural $\sigma_\omega$")
    ax.set_ylabel("Exactitud en XOR\n(media ± desviación estándar)")
    ef.guardar(fig, "fig_08_rlc_sensibilidad_omega.png")
    return m, s


def fig_sakaguchi_nh3():
    filas = cargar("RLC_BARRIDO_ALPHA_NH3")["filas"]
    a = [f["valor"] for f in filas]
    m = [f["media"] for f in filas]
    s = [f["desvio_muestral"] for f in filas]
    fr = [f["fraccion_exactitud_1"] for f in filas]
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.errorbar(a, m, yerr=s, fmt="o-", color=AZUL, capsize=4, elinewidth=1.4)
    ax.set_xlabel(r"Desfasaje de Sakaguchi $\alpha$")
    ax.set_ylabel("Exactitud en XOR\n(media ± desviación estándar)", color=AZUL)
    ax.tick_params(axis="y", colors=AZUL)
    ax.set_ylim(0.3, 1.05)
    ax.set_xticks(a)
    ef.coma(ax, x=True)
    ax2 = ax.twinx()
    ax2.spines["right"].set_visible(True)
    ax2.grid(False)
    ax2.plot(a, fr, "s--", color=ROJO)
    ax2.set_ylabel("Fracción de semillas con\nexactitud perfecta", color=ROJO)
    ax2.tick_params(axis="y", colors=ROJO)
    ax2.set_ylim(-0.02, 0.35)
    ef.coma(ax2)
    ef.guardar(fig, "fig_08_rlc_sakaguchi_nh3.png")
    return m, s, fr


def fig_paisaje():
    d = cargar("RLC_VALIDACION_XOR")
    z = np.load(RES / "RLC_VALIDACION_XOR" / "paisaje_energia.npz")
    th, E = z["theta"], z["E"]  # E[patron, theta_o (fila), theta_h (columna)]
    pat = d["paisaje"]["por_patron"]
    vmin, vmax = E.min(), E.max()
    fig, axs = plt.subplots(1, 4, figsize=(12.5, 3.7), sharey=True)
    for k, ax in enumerate(axs):
        ax.grid(False)
        cs = ax.contourf(th, th, E[k], levels=30, cmap=ef.MAPA, vmin=vmin, vmax=vmax)
        eq = np.angle(np.exp(1j * np.array(pat[k]["equilibrio_libre"])))
        ax.plot(eq[0], eq[1], marker="*", ms=17, mfc="red", mec="white", mew=0.9, ls="", clip_on=False, zorder=5,
                label="Equilibrio libre")
        a, b = pat[k]["patron"]
        ax.set_title(rf"Patrón $({a},{b})$, salida {pat[k]['objetivo']}")
        ax.set_xlabel(r"$\theta_h$ (rad)")
        ax.set_xlim(-np.pi, np.pi)
        ax.set_ylim(-np.pi, np.pi)
        ef.coma(ax, x=True, y=True)
    axs[0].set_ylabel(r"$\theta_o$ (rad)")
    axs[0].legend(loc="upper left", fontsize=8.5)
    fig.subplots_adjust(right=0.9, wspace=0.12)
    cax = fig.add_axes([0.925, 0.17, 0.012, 0.66])
    cb = fig.colorbar(cs, cax=cax)
    cb.set_label(r"Energía $E$")
    cb.ax.yaxis.set_major_formatter(ef.FORMATO_ES)
    ef.guardar(fig, "fig_08_rlc_paisaje_energetico.png")


if __name__ == "__main__":
    print(fig_sensibilidad_omega())
    print(fig_sakaguchi_nh3())
    fig_paisaje()
