"""Estilo comun de las figuras del libro: tipografia, tamanos, paleta, coma decimal y utilidades.

Se importa desde los scripts de figuras (figuras_*.py). Sin titulo dentro de la figura: el pie del libro la describe.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

RAIZ = Path(__file__).resolve().parents[1]
FIGURAS = RAIZ / "docs" / "libro" / "figuras"

# Paleta categorica (apta para daltonismo, contraste suficiente sobre blanco)
AZUL, NARANJA, VERDE, ROJO, VIOLETA, MARRON = "#1f6fb4", "#e07b00", "#2a9d5c", "#c8372d", "#7b4fa3", "#8c564b"
CICLO = [AZUL, NARANJA, VERDE, ROJO, VIOLETA, MARRON]
GRIS = "#555555"
MAPA = "viridis"

matplotlib.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.labelsize": 10.5, "axes.titlesize": 10.5,
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9, "legend.framealpha": 0.92,
    "axes.prop_cycle": matplotlib.cycler(color=CICLO), "axes.grid": True, "grid.alpha": 0.3, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.8, "lines.markersize": 6,
    "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight", "mathtext.default": "regular",
    "axes.unicode_minus": True,
})


def _coma(x, _pos=None):
    s = f"{x:g}"
    return s.replace("-", "−").replace(".", ",")


FORMATO_ES = FuncFormatter(_coma)


def coma(*ejes, x=False, y=True):
    """Coma decimal en los ejes lineales indicados (por defecto solo el vertical)."""
    for ax in ejes:
        if x:
            ax.xaxis.set_major_formatter(FORMATO_ES)
        if y:
            ax.yaxis.set_major_formatter(FORMATO_ES)


def guardar(fig, nombre):
    destino = FIGURAS / nombre
    fig.savefig(destino)
    plt.close(fig)
    print("guardado", destino)
