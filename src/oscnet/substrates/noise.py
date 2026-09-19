"""Physically-justified non-idealities for the CMOS/RC relaxation-oscillator
substrate (A6.2 Sec. 6). Each function below corresponds to a concrete,
named physical cause -- not an arbitrary perturbation added to produce a
plot:

- ``component_tolerance``: commercial resistors/capacitors have a
  manufacturing tolerance (e.g. 1%/5%/10%), which disperses the natural
  frequency of nominally-identical oscillators (Sec. 6, "dispersion de
  parametros", "variacion de frecuencias naturales").
- ``calibration_mismatch``: a digitally-programmed coupling cell realizes
  ``W_ij`` and ``W_ji`` as two physically distinct current-DAC channels (one
  per direction); nothing in the hardware forces them equal, so the
  ``K_ij = K_ji`` symmetry required for an energy function to exist
  (A6.1 Sec. "Limitaciones", the "simetria ... condicion de fabricacion, no
  solo de diseno" remark) is a calibration target, not an automatic
  guarantee (Sec. 6, "errores en los acoplamientos").
- ``quantize``: any digitally-programmed weight is stored with finite
  resolution (an ``n``-bit DAC), which is a real limitation of precision,
  not simulation noise (Sec. 6, "limitaciones de precision").
- ``initial_condition_jitter``: bench power-up transients give each
  capacitor a slightly different initial voltage (Sec. 6, "perturbaciones de
  las condiciones iniciales").
"""

from __future__ import annotations

import numpy as np


def component_tolerance(nominal: np.ndarray, tolerance: float, rng: np.random.Generator) -> np.ndarray:
    """Independent uniform deviation of +-``tolerance`` fraction around each
    nominal value (standard way manufacturers specify R/C tolerance, e.g.
    ``tolerance=0.05`` for a 5% resistor)."""
    factors = 1.0 + rng.uniform(-tolerance, tolerance, size=np.shape(nominal))
    return nominal * factors


def calibration_mismatch(W: np.ndarray, mismatch: float, rng: np.random.Generator) -> np.ndarray:
    """Perturb the off-diagonal entries of a symmetric weight matrix
    independently per direction by +-``mismatch`` fraction, breaking exact
    ``W_ij = W_ji`` the way two independently-programmed current-DAC
    channels would. Returns the *asymmetric* matrix actually realized in
    hardware (callers that need a single scalar per link should average or
    otherwise reconcile it; the point of this function is to expose the
    asymmetry, not hide it)."""
    factors = 1.0 + rng.uniform(-mismatch, mismatch, size=W.shape)
    return W * factors


def quantize(W: np.ndarray, n_bits: int, w_max: float) -> np.ndarray:
    """Round ``W`` to the nearest representable level of a signed
    ``n_bits``-bit DAC with full-scale range ``+-w_max``."""
    levels = 2**n_bits - 1
    step = 2 * w_max / levels
    return np.clip(np.round(W / step) * step, -w_max, w_max)


def initial_condition_jitter(V0: np.ndarray, sigma: float, rng: np.random.Generator) -> np.ndarray:
    """Additive Gaussian jitter (std ``sigma``, volts) on capacitor
    power-up initial conditions."""
    return V0 + rng.normal(scale=sigma, size=np.shape(V0))
