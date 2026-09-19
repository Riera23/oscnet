# Handoff — oscnet — 2026-09-19

Este archivo resume el estado del proyecto para continuar en otra máquina. Léelo junto con:
- `docs/estado_proyecto_y_cronograma.md` (estado general por actividad)
- `.claude/auditoria_A2_2026-09-15.md` (auditoría completa de A2.1/A2.2 + plan de correcciones ejecutado en esta sesión — copiado al repo para que viaje entre máquinas)

## 1. Qué se hizo en la última sesión (auditoría + hardening de A2.1/A2.2)

Se auditó exhaustivamente la Actividad 2 (solver numérico + framework de simulación, `src/oscnet/core/`) y se corrigieron los hallazgos críticos/importantes confirmados por el usuario:

### Cambios de código ya aplicados (sin commitear)
- **`src/oscnet/core/models.py`** — `KuramotoModel`:
  - Se **eliminó la normalización `1/N`** del acoplamiento general: `dtheta_i/dt = omega_i + sum_j K_ij sin(theta_j - theta_i - alpha)`. Antes dividía por `N` siempre; ahora `K_ij` es fuerza de acoplamiento absoluta por vecino (alineado con `actividad_1_1.tex`, ecuación general `eq:kuramoto_general`).
  - Se **corrigió el signo de `alpha`**: de `+alpha` a `-alpha` (convención Sakaguchi-Kuramoto de la tesis).
  - `energy()` actualizada para no dividir por `N` (antes `/(2N)`, ahora `/2`), consistente con el cambio de arriba.
  - **Stuart-Landau NO se tocó** — su ecuación ya coincidía exactamente con `actividad_1_1.tex` (con `1/N`), no había discrepancia.
- **`src/oscnet/observables/energy.py`** — `energy_trajectory()` tenía su propia fórmula de energía **hardcodeada e independiente** de `KuramotoModel.energy()` (bug de duplicación descubierto durante el hardening, no estaba en la auditoría original). Se corrigió de `/(2*N)` a `/2` para mantenerla sincronizada.
- **`src/oscnet/core/network.py`**:
  - `OscillatorNetwork.ring()` ya no hardcodea `seed=0` internamente sin poder overridearlo — ahora `seed: int | None = 0` es parámetro (default preserva comportamiento anterior).
  - `__init__` valida `N > 0` y que `omega` tenga tamaño `N` (antes fallaba con errores crípticos más abajo).
  - `solve()` valida `method in {"casadi","scipy"}`, `t_span` con `tf > t0`, y que `x0` tenga la dimensión esperada por `model.state_dim(N)`.

### Tests corregidos por el cambio de convención (consecuencia esperada y documentada en el plan)
- `tests/test_two_oscillator_sync_threshold.py`: el umbral crítico analítico `K_c = |omega1-omega2|` pasó a `K_c = |omega1-omega2| / 2` (re-derivado a mano en el docstring del archivo) porque el acoplamiento efectivo para N=2 se duplicó al quitar el `1/N`.
- `tests/test_energy_derivative.py`: pasó a estar en verde automáticamente al corregir `energy_trajectory()` (ver arriba).

### Tests nuevos agregados
- `tests/test_analytical_uncoupled.py` — **el hallazgo más importante de la auditoría original**: no existía ningún test contra solución analítica cerrada. Ahora hay: oscilador Kuramoto aislado (`theta(t)=theta0+omega*t`), red Kuramoto totalmente desacoplada (`K=0`, N=5), oscilador Stuart-Landau aislado convergiendo al ciclo límite `|z|=sqrt(lambda)` (supercrítico) y decayendo a 0 (subcrítico).
- `tests/test_models_interface.py` — se agregaron 2 tests de regresión: `test_kuramoto_alpha_sign_convention_matches_thesis` y `test_kuramoto_general_coupling_not_normalized_by_N`, para que la convención no vuelva a divergir silenciosamente.
- `tests/test_network_input_validation.py` — cubre la validación de entradas nueva (omega mal dimensionado, N<=0, method desconocido, t_span inválido, x0 mal dimensionado, `ring(seed=...)`).
- `tests/test_solver_scaling_smoke.py` — smoke test de escala (N=50, N=200) verificando que la trayectoria sea finita (no benchmark formal, solo detecta blow-up numérico).

### Estado de la suite
Corrida completa antes del fix: **162 passed, 2 failed** (`test_energy_derivative::test_analytical_and_finite_diff_dEdt_agree` y `test_two_oscillator_sync_threshold::test_drifts_below_threshold`, ambos causados por el cambio de normalización). Se corrigieron ambos módulos de test. **Corrida completa final confirmada: `pytest tests/ -q` → 164 passed, 0 failed (101.6s).** El hardening de A2 (sección 1 de este documento) queda cerrado y verificado en verde.

## 2. Hallazgo crítico NO resuelto — pendiente de decisión de alcance mayor

**`experiments/general_ep.py` (usado por XOR/Iris/MNIST y por toda la optimización de topología en `optimization/`) tiene su propio integrador RK4 de paso fijo, escrito en NumPy puro, completamente independiente de `core/integrators.py`.** El solver validado de A2.1 (CasADi/CVODES + scipy adaptativo) **no es el que produce los resultados de A3-A5**. Esto no se tocó en esta sesión (decisión explícita: el alcance de A2 es solo `core/`+`observables/`; migrar `general_ep.py` a usar `core/integrators.py` es una decisión de alcance mayor que afecta A3-A6 y requiere decisión explícita del usuario). Ver punto 4 y 5 de "próximos pasos" del usuario — están directamente relacionados con esto.

## 3. Pendientes de la auditoría original NO ejecutados todavía (quedaron fuera del hardening de esta sesión, ver plan aprobado sección 8, pasos 6-8)

- **`pyproject.toml`**: sigue sin cotas superiores de versión / lockfile. `scikit-learn` sigue sin declararse (lo usa el notebook, no `core/`, así que se dejó fuera del scope de A2 deliberadamente — decidir si conviene declararlo igual en un extra `notebook`/`viz`).
- **`docs/actividad_2_1.tex` y `docs/actividad_2_2.tex` NO existen todavía** — siguen siendo el único hueco de documentación teórica entre las actividades completadas. El `README.md` y los docstrings de `core/` ya documentan las decisiones de diseño (backend CasADi vs scipy vs diffrax, K denso, precondiciones de `energy()`), pero falta trasladarlo a un `.tex` auditable con la convención de normalización/signo ya corregida.
- **`README.md`** no se actualizó todavía para reflejar el cambio de convención de `K_ij` (ya no es "mean-field normalizado", ahora es "fuerza absoluta por arista").
- **Revisar resultados ya obtenidos en A3-A6 que dependan de la magnitud de `K`** en topologías no completas (ring, erdos_renyi, K arbitraria) — el acoplamiento efectivo cambió en un factor N con la corrección de normalización. Esto es **solo relevante si esos resultados usan `core/integrators.py`**; dado el hallazgo de la sección 2, hay que verificar primero si realmente lo usan (probablemente no, ya que usan `general_ep.py`) — si no lo usan, este punto puede no aplicar en absoluto y hay que confirmarlo.

## 4. Próximos pasos anotados por el usuario (2026-09-19), en sus palabras, para ordenar el trabajo futuro

1. Cerrar una primera versión de OscNet como librería sólida (esto es continuación directa de lo hecho en esta sesión: pasos 6-8 del plan de la sección 3 arriba).
2. Ejemplo comparativo Backprop vs. Equilibrium Propagation: comparar matrices de pesos entrenadas por ambos métodos y **justificar en profundidad** (no solo "queremos estudiar el sistema físico") por qué se eligió EP sobre BP para la tesis — esta justificación se incorporará como pilar fundamental del texto de la tesis.
3. (En paralelo, fuera de estas sesiones) el usuario está redactando el informe final y revisando las demostraciones matemáticas.
4. Determinar qué falta para cerrar el proyecto, más allá de la implementación física real.
5. **Prioridad alta**: revisar de nuevo A5.1/A5.2 (heurísticas de optimización de K_ij y arquitecturas). **Nunca se cerró una arquitectura ni un accuracy decente para MNIST-5 ni MNIST-10** — tarea pendiente y prioritaria.
6. (En paralelo) el usuario está preparando una presentación para los experimentalistas (grupo de hardware/sustrato físico).

## 5. Notas de contexto que probablemente hagan falta en la otra máquina

- El repo NO tiene nada commiteado de esta sesión — todos los cambios están en el working tree (`git status` mostrará `core/models.py`, `core/network.py`, `observables/energy.py`, `tests/test_models_interface.py`, `tests/test_two_oscillator_sync_threshold.py` modificados, más los tests nuevos sin trackear). **Revisar y decidir si commitear antes de seguir editando**, para no mezclar el hardening de A2 con trabajo nuevo.
- Hay bastante trabajo ya en curso en el working tree que **no es de esta sesión** (ver `git status` original): `optimization/memetic.py`, `optimization/topology_layered.py`, `src/oscnet/substrates/` (nuevo, CMOS/memristor/noise), varios `tests/test_substrate_*`, `tests/test_layered_*`, `tests/test_memetic.py`, `examples/*substrate*`, y varios `docs/actividad_*.tex` nuevos/modificados (5.1, 5.2, 6.1, 6.2). Todo esto es pre-existente al inicio de esta sesión, no se tocó.
- El notebook `notebooks/xor_iris_mnist_ep.ipynb` usa `RNG_SEED=0` global, y para XOR hace una búsqueda sobre 12 semillas quedándose con la de menor costo final (documentado explícitamente en el propio notebook como forma de evitar mínimos locales espurios para N_h=1) — mencionar esto explícitamente en la tesis si se reporta ese resultado.
