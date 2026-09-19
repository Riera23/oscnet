"""Physical-substrate simulation for A6.2 (experimental follow-up to the
A6.1 theoretical substrate survey/selection).

Selected candidates (A6.1 Sec. "Seleccion de candidatos"):

- ``cmos_relaxation``: CMOS/RC relaxation oscillators (op-amp Schmitt-trigger
  astable multivibrator), the primary experimental platform.
- ``memristor``: memristive coupling element, a secondary/bounded
  exploration line specifically for physically-local weight updates.

VO2 oscillators were selected only *conditionally* on device access via
sinc(i)/Instituto Balseiro (A6.1 Sec. "Seleccion de candidatos"); with no
such access confirmed for this activity, they are not implemented here --
documented as a limitation (A6.2 Sec. 11), not silently dropped.
"""
