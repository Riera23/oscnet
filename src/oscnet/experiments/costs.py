"""Output costs for Equilibrium Propagation on the circle.

Two costs compare an output phase ``theta`` with its target ``y`` through ``d = theta - y``:

* ``"cosine"``: ``C = 1 - cos d``. Its nudging force, ``-beta * sin d``, is the coupling of the output
  to a clamped target oscillator, so it can be built into a physical network of oscillators. The force
  vanishes at ``d = pi``: an output opposite its target is barely corrected.
* ``"log"``: ``C = -ln(1 + eps + cos d)``, the cost of Wang et al. (2024) with a term ``eps > 0`` that
  keeps it finite at ``d = pi``. Its force, ``-beta * sin d / (1 + eps + cos d)``, is much larger near
  ``d = pi`` (its slope there is ``1/eps``), which moves the outputs away from the opposite phase.

Every function takes the array module (``numpy`` or ``torch``) implicitly through its arguments'
``sin``/``cos``, so the same code serves the NumPy and the PyTorch relaxations.
"""
from __future__ import annotations

import numpy as np

COSTS = ("cosine", "log")
DEFAULT_COST = "cosine"
DEFAULT_EPS = 0.1


def check_cost(cost: str, eps: float) -> None:
    if cost not in COSTS:
        raise ValueError(f"cost must be one of {COSTS}, got {cost!r}")
    if cost == "log" and not eps > 0:
        raise ValueError(f"the log cost needs eps > 0, got {eps!r}")


def _sin_cos(d):
    try:
        import torch

        if isinstance(d, torch.Tensor):
            return torch.sin(d), torch.cos(d)
    except ImportError:  # pragma: no cover - torch is optional for this module
        pass
    return np.sin(d), np.cos(d)


def force_profile(d, cost: str = DEFAULT_COST, eps: float = DEFAULT_EPS):
    """``dC/dd``: the nudging force on an output is ``-beta * W * force_profile(d)``."""
    s, c = _sin_cos(d)
    if cost == "cosine":
        return s
    return s / (1.0 + eps + c)


def cost_value(theta_o, Y, W=None, cost: str = DEFAULT_COST, eps: float = DEFAULT_EPS) -> float:
    """Mean over samples of the (optionally weighted) cost summed over outputs, as a float."""
    d = np.asarray(theta_o) - np.asarray(Y)
    c = np.cos(d)
    per = 1.0 - c if cost == "cosine" else -np.log(1.0 + eps + c)
    if W is not None:
        per = np.asarray(W) * per
    return float(np.mean(np.sum(per, axis=1)))
