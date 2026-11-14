"""Figuras de la solucion explicita de XOR (con sesgo, kappa=1): paisaje de energia, relajacion libre del patron (1,0),
tolerancia al desajuste de fase de entrada y efecto de la amortiguacion (segundo orden).

La fase de entrada se lee de resultados/RLC_XOR_EXPLICITA_FASE_ENTRADA; el resto se recalcula con las mismas
funciones y parametros de xor_solucion_explicita_robustez.py (K = constructive_K(1), x0 = (0,05; -0,05)).
Uso: python -I figuras_xor_explicita.py
Salida: docs/libro/figuras/fig_07_xor_paisaje.png, fig_07_xor_relajacion.png, fig_07_robustez_fase_entrada.png, fig_07_amortiguacion.png
"""
import json
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "benchmarks"))
import estilo_figuras as ef  # noqa: E402
from estilo_figuras import plt, AZUL, NARANJA, ROJO, GRIS, RAIZ  # noqa: E402
import xor_ep_adapter as xor_ep  # noqa: E402
from xor_solucion_explicita_robustez import relax_damped  # noqa: E402

K1 = xor_ep.constructive_K(kappa=1.0)
PI = np.pi


def fig_paisaje():
    fig, axs = plt.subplots(2, 2, figsize=(8.6, 7.4))
    for ax, (x1, x2) in zip(axs.ravel(), xor_ep.PATTERNS):
        g, T3, T4, E = xor_ep.energy_landscape(xor_ep.encode(x1), xor_ep.encode(x2), K1, n=200)
        ax.grid(False)
        im = ax.pcolormesh(g, g, E.T, cmap=ef.MAPA, shading="auto")
        i, j = np.unravel_index(np.argmin(E), E.shape)
        ax.plot(g[i], g[j], marker="*", ms=17, mfc="red", mec="white", mew=0.9, ls="", clip_on=False, zorder=5, label="Mínimo global")
        for yy in (-PI / 2, PI / 2):
            ax.axhline(yy, color="white", ls="--", lw=1, alpha=0.8)
        ax.set_xlim(-PI, PI)
        ax.set_ylim(-PI, PI)
        ax.set_title(rf"$(x_1,x_2)=({x1},{x2})$, salida {xor_ep.xor(x1, x2)}")
        ax.set_xlabel(r"$\theta_3$ (rad)")
        ax.set_ylabel(r"$\theta_4$ (rad)")
        ef.coma(ax, x=True, y=True)
        ax.legend(loc="upper right", fontsize=8)
        cb = fig.colorbar(im, ax=ax, shrink=0.85)
        cb.set_label(r"Energía $E$")
        cb.ax.yaxis.set_major_formatter(ef.FORMATO_ES)
    fig.tight_layout()
    ef.guardar(fig, "fig_07_xor_paisaje.png")


def fig_relajacion():
    t1, t2 = xor_ep.encode(1), xor_ep.encode(0)
    r = xor_ep.relax(t1, t2, K1, x0=(0.3, -0.2), t_span=(0, 25), method="RK45", rtol=1e-10, atol=1e-12,
                     t_eval=np.linspace(0, 25, 400))
    E = np.array([xor_ep.energy(a, b, t1, t2, K1) for a, b in zip(r.theta3, r.theta4)])
    ref = json.loads((RAIZ / "experimentos/resultados/RLC_XOR_EXPLICITA_RELAJACION/resumen.json").read_text())["energia_patron_1_0"]
    assert abs(E[0] - ref["E_inicial"]) < 1e-6 and abs(E[-1] - ref["E_final"]) < 1e-6, (E[0], E[-1], ref)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 3.7))
    a1.plot(r.t, r.theta3, color=AZUL, label=r"$\theta_3$ (oscilador oculto)")
    a1.plot(r.t, r.theta4, color=NARANJA, label=r"$\theta_4$ (oscilador de salida)")
    a1.axhline(PI, color=GRIS, ls="--", lw=1.2, label=r"Fase objetivo de $\theta_4$ ($\pi$)")
    a1.set_xlabel("Tiempo (unidades arbitrarias)")
    a1.set_ylabel("Fase (rad)")
    a1.set_ylim(-3.4, 5.4)
    a1.legend(loc="upper right", fontsize=8.5)
    a2.plot(r.t, E, color=AZUL)
    a2.set_xlabel("Tiempo (unidades arbitrarias)")
    a2.set_ylabel(r"Energía $E(t)$")
    ef.coma(a1, a2)
    fig.tight_layout()
    ef.guardar(fig, "fig_07_xor_relajacion.png")


def fig_fase_entrada():
    d = json.loads((RAIZ / "experimentos/resultados/RLC_XOR_EXPLICITA_FASE_ENTRADA/resumen.json").read_text())
    x = [f["delta"] for f in d["exactitud"]]
    y = [f["exactitud"] for f in d["exactitud"]]
    fig, ax = plt.subplots(figsize=(6.2, 3.9))
    ax.plot(x, y, "o-", color=AZUL, ms=4.5)
    ax.set_xlabel(r"Error máximo de fase de entrada $\delta_{\max}$ (rad)")
    ax.set_ylabel("Exactitud en XOR")
    ax.set_ylim(0.6, 1.02)
    ef.coma(ax, x=True)
    ef.guardar(fig, "fig_07_robustez_fase_entrada.png")
    return list(zip(x, y))


def fig_amortiguacion():
    x1, x2 = 1, 0
    gammas = [0.3, 1.0, 2.0, 6.0]
    fig, ax = plt.subplots(figsize=(6.4, 3.9))
    for g, c in zip(gammas, [AZUL, NARANJA, "#2a9d5c", ROJO]):
        _, _, traj = relax_damped(xor_ep.encode(x1), xor_ep.encode(x2), K1, gamma=g, t_span=(0.0, 40.0), h=0.01, record=True)
        ts = np.linspace(0.0, 40.0, len(traj))
        ax.plot(ts, traj[:, 1], color=c, label=r"$\gamma=" + f"{g:g}".replace(".", "{,}") + "$")
    ax.axhline(PI, color=GRIS, ls="--", lw=1.2, label=r"Fase objetivo ($\pi$)")
    ax.set_xlabel("Tiempo (unidades arbitrarias)")
    ax.set_ylabel(r"Fase de salida $\theta_4(t)$ (rad)")
    ax.set_ylim(-4.2, 3.6)
    ef.coma(ax)
    ax.legend(loc="center right", fontsize=8.5)
    ef.guardar(fig, "fig_07_amortiguacion.png")


if __name__ == "__main__":
    fig_paisaje()
    fig_relajacion()
    print(fig_fase_entrada())
    fig_amortiguacion()
