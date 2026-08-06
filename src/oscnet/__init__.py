"""oscnet: coupled oscillator networks (Kuramoto, Sakaguchi-Kuramoto,
Stuart-Landau) for neuromorphic-computing research.
"""

from .core.models import KuramotoModel, StuartLandauModel, OscillatorModel
from .core.network import OscillatorNetwork
from .core.integrators import SolveResult

__all__ = [
    "OscillatorModel",
    "KuramotoModel",
    "StuartLandauModel",
    "OscillatorNetwork",
    "SolveResult",
]

__version__ = "0.1.0"
