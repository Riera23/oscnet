# oscnet

Librería de investigación en Python para redes de osciladores acoplados
(Kuramoto, Sakaguchi-Kuramoto, Stuart-Landau), pensada como infraestructura
numérica reutilizable para computación neuromórfica (síntesis de problemas
tipo Ising/Max-Cut, estudios de sincronización, y trabajo futuro sobre
Equilibrium Propagation en osciladores -- ver `docs/`).

Este repositorio cubre las actividades **A2.1** (selección/implementación de
un solver numérico para EDOs acopladas) y **A2.2** (entorno de simulación
reutilizable) de un trabajo de investigación mayor; ver
`report/INFORME_TECNICO.md` para la justificación cuantitativa del solver y
`docs/` para el marco teórico completo (Kuramoto, Sakaguchi-Kuramoto,
Stuart-Landau, y Equilibrium Propagation).

## Instalación

Requiere Python >= 3.10.

```bash
pip install -e .            # núcleo: casadi, numpy, scipy
pip install -e .[viz]        # + networkx, matplotlib (topologías, gráficos)
pip install -e .[sweep]      # + joblib (sweeps paralelos)
pip install -e .[bench]      # + jax, diffrax, matplotlib, pandas (solo benchmarks)
pip install -e .[notebook]   # + scikit-learn, jupyter (notebooks/xor_iris_mnist_ep.ipynb)
pip install -e .[dev]        # + pytest
```

Para reproducir todo (tests, ejemplos, benchmarks, notebooks):

```bash
pip install -e .[viz,sweep,bench,notebook,dev]
```

## Uso mínimo

```python
import numpy as np
from oscnet import OscillatorNetwork, KuramotoModel
from oscnet.observables.order_parameter import order_parameter

model = KuramotoModel(alpha=0.0)  # alpha != 0 -> Sakaguchi-Kuramoto (fase -alpha)
net = OscillatorNetwork.all_to_all(N=10, K=3.0, omega=np.random.normal(size=10), model=model)

x0 = np.random.uniform(-np.pi, np.pi, 10)
result = net.solve(x0, t_span=(0, 20), method="casadi")  # o method="scipy"

theta = result.unpack()["theta"]       # (N, T)
r, psi = order_parameter(theta)        # parámetro de orden de Kuramoto
```

**Convención de `K_ij`** (Kuramoto/Sakaguchi-Kuramoto): `K_ij` es la fuerza de
acoplamiento **absoluta por arista**, no una constante mean-field -- a
diferencia del Kuramoto clásico "todos-con-todos", esta forma general **no
divide por `N`**, así que `K_ij` tiene el mismo peso efectivo sin importar el
tamaño de la red o su topología (ver `docs/actividad_1_1.tex`,
ec. `kuramoto_general`). Quien quiera la normalización mean-field clásica
para una red todos-con-todos debe dividir `K` por `N` explícitamente antes de
pasarlo. El signo de fase de Sakaguchi-Kuramoto es `-alpha`
(`sin(theta_j - theta_i - alpha)`).

Stuart-Landau usa la misma interfaz (`OscillatorNetwork`/`solve`/`unpack`),
con estado real de dimensión `2N` (`Re`/`Im` concatenados) y observables
`"z"`, `"r"`, `"theta"`:

```python
from oscnet import StuartLandauModel

model = StuartLandauModel(lam=1.0, mu=0.5)
net = OscillatorNetwork.all_to_all(N=5, K=1.0, omega=np.ones(5), model=model)
x0 = np.random.normal(scale=0.5, size=2 * 5)
result = net.solve(x0, t_span=(0, 30), method="scipy")
r = result.unpack()["r"]
```

Ver `examples/` para casos completos (2/3/4 osciladores, distintas
topologías, amplitude death en Stuart-Landau) y `experiments/sensitivity.py`
para barridos paramétricos.

## Arquitectura

```
src/oscnet/
  core/
    models.py         # OscillatorModel (ABC), KuramotoModel, StuartLandauModel
    network.py        # OscillatorNetwork (topologías: all-to-all, ring, ER, networkx)
    integrators.py     # solve() -- backends "casadi" (CVODES) y "scipy" (RK45/Radau/LSODA);
                        #   rk4_step() es el primitivo de paso fijo compartido por
                        #   step_analysis.py y experiments/{general_ep,xor_ep}.py
    step_analysis.py   # radio espectral (AD exacto), traza de paso adaptativo, RK4, h_óptimo
  observables/
    order_parameter.py # r(t), psi(t)
    energy.py           # E(theta(t)), dE/dt (analítico + FD de verificación)
    synchrony.py         # detección de phase-locking, clustering de fases
  experiments/
    sensitivity.py       # barridos de parámetros (joblib)
    jax_models.py         # SOLO para benchmark -- reimplementación JAX/diffrax independiente
    general_ep.py        # EP genérico tripartito (A3.1-A5.1); extendido en A5.2 con
                          #   bloques H-H/O-O opcionales + máscaras de arista por bloque
  optimization/    # A5.2: búsqueda de arquitectura/topología (variable discreta a),
                   # separada de la optimización continua de lambda=(K,b) por EP
    topology.py      # E_max tripartito, codificación binaria z, factibilidad/reparación,
                      #   operadores add/remove/rewire edge
    evaluation.py     # evaluador multi-fidelidad J(a) (llama a general_ep, nunca reimplementa EP)
    genetic.py        # AG poblacional sobre z (cruce por bloques, elitismo)
    trajectory.py      # recocido simulado sobre z (Metropolis, cronograma geométrico)
    hybrid.py          # esquemas híbridos A (post-proceso) y B (intercalado)
tests/         # pytest -- ver sección "Tests" abajo
examples/      # scripts reproducibles de redes pequeñas
benchmarks/    # A2.1 (solver_benchmark.py) y A2.1.2 (step_analysis_report.py)
report/        # informe técnico (A2.1 + A2.1.2)
docs/          # notas teóricas del proyecto (Kuramoto, Stuart-Landau, EP)
```

## Decisiones de diseño (resumen -- ver `report/INFORME_TECNICO.md` para el detalle)

- **CasADi/CVODES** es el backend por defecto de `solve()`: da diferenciación
  algorítmica exacta del campo vectorial (usada en `step_analysis.py` para
  Jacobianos/radios espectrales exactos) además de paso adaptativo BDF/Adams.
  **scipy** (`RK45`/`Radau`/`LSODA`) es el segundo backend de primera clase,
  usado tanto como validación cruzada como fuente de la traza de pasos
  aceptados para el análisis de A2.1.2 (CVODES no expone esa traza por la API
  Python de CasADi). **diffrax/JAX** se usa solo en `benchmarks/` como tercera
  alternativa de comparación -- deliberadamente no es un backend de
  `solve()`, para no mantener dos implementaciones simbólicas paralelas de
  cada modelo.
- La construcción simbólica de CasADi es **densa únicamente**: `K` puede
  pasarse como `scipy.sparse` o `networkx.Graph`, pero se densifica antes del
  build. Documentado como límite de escalabilidad (~N ≤ 500-1000 para el
  camino denso de CasADi; ver benchmark).
- `energy()`/`dE/dt` solo están definidos para Kuramoto con `alpha=0` y `K`
  simétrica (el caso gradiente-flujo); se devuelve `None`/se lanza excepción
  explícitamente en cualquier otro caso, no se asume silenciosamente.

## Tests

```bash
pytest tests/ -v
```

34 archivos de test cubren, entre otras cosas: contrato de la interfaz de
modelos, estado real 2N de Stuart-Landau, soluciones analíticas cerradas
(oscilador aislado, red totalmente desacoplada, ciclo límite de
Stuart-Landau), umbral analítico de sincronización de 2 osciladores
(`K_c = |omega1-omega2| / 2`, re-derivado para la convención **sin**
normalización 1/N de esta librería -- ver nota de `K_ij` arriba),
conservación de invariantes (centroide de fase, energía no creciente),
acuerdo entre `dE/dt` analítico y por diferencias finitas, acuerdo cruzado
CasADi/scipy, equivalencia denso/disperso de K, construcción de topologías
via networkx, Jacobiano exacto vs. diferencias finitas, orden de
convergencia de la búsqueda de h_óptimo, detección de sincronización,
barridos paramétricos, validación de entradas de `OscillatorNetwork`, y
equivalencia formal entre el EP tripartito de `experiments/general_ep.py` y
la convención de `KuramotoModel` sobre una red aumentada (entradas fijas +
oscilador de tierra + blanco virtual del nudge) -- ver
`tests/test_general_ep_core_equivalence.py`.

## Benchmarks (A2.1 y A2.1.2)

```bash
python benchmarks/solver_benchmark.py       # A2.1: CasADi vs scipy vs diffrax
python benchmarks/step_analysis_report.py    # A2.1.2: h(t) vs r0, heatmap h_optimal(r0, ||K||)
```

Resultados (tablas, JSON, PNG) se guardan en `benchmarks/results/`. Ver
`report/INFORME_TECNICO.md` para la discusión completa.

**Resumen de resultados (N=500, `rtol=1e-8,atol=1e-10`)**:

| Backend            | Tiempo de cómputo | Error vs. referencia (N=100) |
|---------------------|--------------------:|--------------------------------:|
| CasADi/CVODES        | 405.1 s              | 3.1e-06                          |
| scipy RK45            | 68.9 s               | 1.2e-06                          |
| diffrax (JAX)          | 4.7 s                | 4.0e-05                          |

CasADi es ~86x más lento que diffrax a N=500 (construcción simbólica
densa O(N²) domina el costo, no la integración) -- por eso sigue siendo el
backend por defecto solo para N pequeño-a-moderado, donde su AD exacto
tiene más valor que su costo. Validación cruzada CasADi/CVODES vs. scipy
Radau a tolerancia estricta (rtol=atol=1e-12, N=10): diferencia máxima
9.3e-10. Ver `report/INFORME_TECNICO.md` §1 para la tabla completa
(N=10..2000) y §2 para el análisis de paso óptimo (A2.1.2).

## Limitaciones conocidas

- Construcción simbólica densa en CasADi: costo O(N²), impráctico más allá
  de N~500-1000 (ver benchmark de tiempos de build).
- El backend `"scipy"` de la librería reutiliza el campo vectorial evaluado
  por CasADi (una única fuente de verdad para la dinámica), por lo que a N
  grande hereda el mismo costo de evaluación por llamada que CasADi; un RHS
  vectorizado a mano en numpy puro escala considerablemente mejor a N~2000
  (ver benchmark) pero no es el camino usado internamente por `solve()`.
- `OscillatorNetwork`/`KuramotoModel` no tienen una API dedicada de unidades
  "clamped" (fases fijas externamente): `experiments/general_ep.py`
  consigue el mismo efecto con su propia implementación batcheada
  (osciladores clamped = fila de acoplamiento nula), probada formalmente
  equivalente a la convención de `KuramotoModel` (ver
  `tests/test_general_ep_core_equivalence.py`), pero mantenida separada por
  costo: la construcción simbólica densa O(N²) de CasADi no es viable para
  las miles de relajaciones por corrida que hace `optimization/` (A5.1/A5.2).
- diffrax/JAX no es un backend de `solve()`; solo se usa en `benchmarks/`.

## Licencia

MIT (ver `LICENSE`).
