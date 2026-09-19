# Auditoría técnica exhaustiva — Actividad 2 (A2.1 solver numérico / A2.2 framework de simulación)

> Este documento ES la auditoría solicitada (no un plan de implementación). No se ha modificado código ni documentación. Está pensado como insumo para tu propia revisión manual.

---

## 1. Diagnóstico general

A2.1 y A2.2 están **implementadas y funcionalmente sólidas como infraestructura numérica**, con una arquitectura más rigurosa de lo típico para un TFG (doble backend adaptativo CasADi/CVODES + scipy `solve_ivp`, RK4 fijo aislado en `step_analysis.py` para análisis de error, tests de conservación, de orden de convergencia y de acuerdo entre integradores). Sin embargo, hay **una discontinuidad estructural crítica**: la infraestructura de A2 (`core/integrators.py`, `OscillatorNetwork.solve()`) **no es la que efectivamente usan** las Actividades 3–5 (XOR, Iris, MNIST, EP, optimización de topología). Ese trabajo corre sobre un integrador RK4 de paso fijo **completamente distinto e independiente**, escrito a mano en `experiments/general_ep.py`, que no comparte código ni validación con A2.1.

Además, **no existen `actividad_2_1.tex` / `actividad_2_2.tex`**: A2 es la única actividad completada (1, 3, 4, 5, 6 sí tienen `.tex`) sin documento teórico propio. El `docs/estado_proyecto_y_cronograma.md` la marca como "Completo" citando solo código y un `INFORME_TECNICO.md`, mientras el propio cronograma programa la redacción del capítulo de Metodología (que cubriría A2.1/A2.2) para una fecha posterior — es decir, el proyecto se autocalifica "completo" sin haber redactado ni auditado teóricamente la actividad.

Hay además **dos discrepancias matemáticas concretas** entre `actividad_1_1.tex` (fundamento teórico) y el código de `core/models.py` que deben verificarse antes de aceptar cualquier resultado que dependa de la normalización o del signo de acoplamiento.

---

## 2. A2.1 — Solver numérico

### Corrección matemática

- Ecuación Kuramoto implementada en `core/models.py::KuramotoModel.build_vector_field`:
  `dθ_i/dt = ω_i + (1/N) Σ_j K_ij sin(θ_j − θ_i + α)`
- `actividad_1_1.tex` define dos formas:
  - Forma general (ponderada, no mean-field): `dθ_i/dt = ω_i + Σ_j K_ij sin(θ_j − θ_i)` — **sin 1/N**.
  - Forma Sakaguchi-Kuramoto: `dθ_i/dt = ω_i + (K/N) Σ_j sin(θ_j − θ_i − α)` — nota el signo **`−α`**.
- **[CRÍTICO] Discrepancia de normalización**: el código divide siempre por `N`, incluso para topologías no mean-field (`ring`, `erdos_renyi`, `K` arbitraria). El documento define la forma general **sin** `1/N`. Si la intención teórica de la tesina es que `K_ij` absoluto (no promediado) determine el acoplamiento en topologías dispersas, el código actual **subestima el acoplamiento efectivo en un factor N** para redes no completas. Esto afecta directamente la interpretación de cualquier resultado de sincronización o de entrenamiento que dependa de la magnitud de `K`.
- **[IMPORTANTE] Discrepancia de signo en α**: el código usa `+α` en `phase_diff = θ_j − θ_i + α`; el documento define Sakaguchi-Kuramoto con `−α`. Son convenciones equivalentes bajo `α → −α`, pero si en A3/A4 se reutiliza un valor de `α` calculado desde la teoría (documento) y se inyecta en el código, el resultado tendrá el signo de frustración invertido.
- La energía `E(θ) = −Σ K_ij cos(θ_i−θ_j) / (2N)` en `KuramotoModel.energy()` sí coincide en signo con la derivada en `actividad_1_1.tex` (`dE/dθ_i = (K/N)Σ_j sin(θ_i−θ_j)`), pero hereda la misma normalización por `N` cuestionada arriba, y solo está definida (con `validate_params`) para `α=0` y `K` simétrica — restricción razonable pero que limita su uso como certificado de estabilidad en el caso general con frustración o `K` asimétrica.
- Stuart-Landau (`dz_i/dt = (λ+iω_i−|z_i|²)z_i + (μ/N)Σ_j K_ij(z_j−z_i)`) **sí coincide exactamente** con `actividad_1_1.tex` (ecuación `eq:sl_red`), incluida la normalización `1/N`. Aquí no hay discrepancia.

### Implementación

- Tres backends: CasADi/CVODES (adaptativo, BDF/Adams vía SUNDIALS, `abstol`/`reltol` configurables, backend por defecto), scipy `solve_ivp` (RK45/Radau/LSODA, adaptativo), y `step_analysis.rk4_fixed_step` (RK4 clásico de paso fijo, usado solo para análisis de error, no como integrador de producción).
- Los tres comparten una única fuente de verdad para el RHS: la expresión simbólica CasADi se evalúa vía `get_rhs_numpy()` tanto para scipy como para el RK4 de `step_analysis`. Esto es una buena práctica — evita divergencia entre "la ecuación documentada" y "la ecuación resuelta" en al menos dos de los tres caminos.
- `rtol=1e-8`, `atol=1e-10` como default, expuestos como parámetros en toda la cadena de llamada (`OscillatorNetwork.solve` → `integrators.solve` → backends). Razonable para osciladores.
- `t_span`/`t_eval` completamente parametrizables; sin malla por defecto oculta salvo el fallback de 200 puntos linspace en CasADi cuando no se da `t_eval`.

### Validación

- Existe comparación entre métodos: `test_cross_integrator_agreement.py` (CasADi vs scipy RK45/Radau, error < 1e-4/1e-3).
- Existe verificación de cantidades conservadas: `test_energy_conservation.py` (centroide de fase conservado para K simétrica y ω=0; energía no creciente), `test_energy_derivative.py` (dE/dt analítico vs diferencias finitas).
- Existe verificación de orden de convergencia: `test_optimal_fixed_h.py` comprueba que `h_optimal(ε) ~ ε^{1/4}` (orden teórico de RK4), usando como referencia un scipy Radau de tolerancia muy ajustada — **no una solución analítica cerrada**.
- Existe una validación semi-analítica: `test_two_oscillator_sync_threshold.py` deriva a mano el umbral crítico de sincronización N=2 (`K_c = |ω1−ω2|`) y verifica que el código reproduce esa frontera — es la prueba más cercana a "solución conocida", pero valida un **umbral**, no una trayectoria `x(t)` cerrada.

### Problemas

- **[IMPORTANTE] No hay ningún test contra una solución analítica cerrada de `x(t)`.** Ni siquiera el caso trivial de un oscilador aislado (`θ(t) = θ0 + ωt`) o de una red totalmente desacoplada (`K=0`, cada oscilador evoluciona independientemente) está comprobado explícitamente. Esto es justamente uno de los casos que pediste verificar y no existe.
- **[CRÍTICO / a verificar]** Las dos discrepancias matemáticas señaladas arriba (normalización `1/N` en el caso general, signo de `α`) — deben resolverse contra la intención teórica real antes de dar por válida cualquier magnitud de acoplamiento reportada en A3–A6.
- **[MEJORA]** El RK4 fijo de `step_analysis.py` es una herramienta de análisis (para hallar `h_optimal`), no el integrador que efectivamente se usa en simulaciones "de producción" dentro de `core/`. Esto es coherente con el enunciado de A2.1 (que pide "RK4 **y** métodos adaptativos", no necesariamente que RK4 sea el integrador principal), pero conviene dejarlo explícito en la futura `actividad_2_1.tex` para que no se lea como que RK4 es el método operativo.

### Tests faltantes

1. Oscilador aislado (`N=1` o `K=0`): comparar contra `θ(t) = θ0 + ωt` (Kuramoto) y contra la solución cerrada del oscilador de Stuart-Landau desacoplado (círculo límite `|z|=√λ` para `λ>0`, decaimiento a 0 para `λ<0`).
2. Red totalmente desacoplada (`K=0`, N>1): cada componente debe evolucionar independientemente sin acoplamiento cruzado — detecta bugs de broadcasting en la construcción de `K`.
3. Test explícito de la normalización `1/N` vs. no normalización, ejecutando el mismo sistema con ambas convenciones y verificando cuál coincide con `actividad_1_1.tex` una vez resuelta la discrepancia.
4. Test de refinamiento de paso para el RK4 fijo: verificar numéricamente el orden 4 (pendiente log-log de error vs. h) contra una solución analítica, no solo contra una referencia numérica de alta precisión (complementa a `test_optimal_fixed_h.py`, que ya hace algo similar pero con referencia numérica).
5. Test de estabilidad numérica para N grande (cientos/miles de osciladores) — no se encontró evidencia de tests de escala en la exploración.

---

## 3. A2.2 — Framework

### Arquitectura

- Separación limpia: `core/` (modelo + integradores + análisis de paso), `observables/` (orden de parámetro, energía, detección de sincronía), `experiments/` (EP para XOR/Iris/MNIST — **paralelo e independiente de `core/`**), `optimization/` (búsqueda de topología/hiperparámetros), `substrates/` (mapeo a sustrato físico, nuevo/sin trackear).
- `OscillatorModel` es una ABC bien definida (`build_vector_field`, `unpack`, `energy` opcional), con dos implementaciones (Kuramoto, Stuart-Landau) — extensible a nuevas dinámicas sin tocar el integrador.
- **[CRÍTICO]** La separación arquitectónica es limpia *dentro de* `core/`, pero **`experiments/general_ep.py` no usa `core/integrators.py` en absoluto**. Es un RK4 de paso fijo, en NumPy puro, reimplementado independientemente ("Everything is batched over samples and integrated with a fixed-step RK4 in plain numpy"). Esto significa que toda la validación de A2.1 (acuerdo entre integradores, conservación de energía, orden de convergencia) **no cubre** el código que realmente entrena XOR/Iris/MNIST y que alimenta la función de fitness de la optimización de topología (`evaluation.py` → `general_ep.train_epoch`/`evaluate`).

### Reproducibilidad

- `OscillatorNetwork.ring()` fija `seed=0` de forma **hardcodeada**, sin parámetro para sobrescribirlo — inconsistente con `erdos_renyi(seed=None)`, que sí lo expone.
- El notebook fija `RNG_SEED = 0` globalmente y lo propaga a `train_test_split`, `PCA`, submuestreo — correcto. La búsqueda XOR sobre 12 semillas (`for seed in range(12)`, quedándose con la de menor costo final) está documentada como intencional en el propio notebook (no oculta), pero es una forma de selección de semilla que debe declararse explícitamente en el texto de la tesina si se reporta ese resultado como representativo.
- `pyproject.toml`: solo cotas inferiores (`>=`), sin límite superior, sin lockfile. **`scikit-learn` no está declarado como dependencia** en ningún extra, pese a ser usado extensivamente en el notebook (`train_test_split`, `PCA`, `fetch_openml`, `load_iris`, `classification_report`) — un tercero no podría reproducir el notebook solo con `pip install oscnet[...]`.

### Escalabilidad

- `OscillatorNetwork` densifica `K` siempre (`_densify()`), documentado como O(N²), apto hasta "algunos miles" de N — decisión consciente y razonable para el alcance de la tesina, no un descuido.
- No se encontró evidencia de tests de rendimiento/escala para N grande.

### Calidad del software científico

- Buen nivel de documentación inline (docstrings de módulo explican decisiones de diseño — CasADi vs scipy vs diffrax, densidad de K, precondiciones de `energy()`) — pero esa documentación **vive solo en el código**, no en un documento teórico auditable (`actividad_2_1.tex`/`actividad_2_2.tex` no existen).
- `README.md` presenta benchmarks (N=500: CasADi 405s vs scipy 69s vs diffrax 4.7s, "~86x más lento que diffrax") — útil pero no reproducido en `docs/`.
- `genetic.py`/`memetic.py` documentan explícitamente el manejo de semillas vía `numpy.random.Generator` inyectado (sin tocar estado global) — buena práctica, contrasta con el `seed=0` hardcodeado en `ring()`.

---

## 4. Compatibilidad con A3–A5

Este es el hallazgo más importante de la auditoría:

- **XOR, Iris, MNIST (notebook) y toda la optimización de topología (`genetic.py`, `memetic.py`, `hybrid.py`, `topology.py`, `topology_layered.py`) dependen de `experiments/general_ep.py`, no de `core/integrators.py`.** El "solver numérico validado" de A2.1 (CasADi/CVODES + scipy adaptativo, con tests de conservación y convergencia) **no es el motor que produce los resultados reportados en A3–A5**.
- Esto no invalida necesariamente los resultados de A3–A5 (el RK4 de `general_ep.py` puede ser correcto), pero sí invalida la narrativa de que A2 es "la infraestructura numérica que sostiene" esas actividades, tal como se plantea en el enunciado que me diste. En la tesina actual son **dos implementaciones paralelas y no cruzadas**.
- `evaluation.py` (A5.2) sí ejecuta relajaciones EP reales (free/nudge) con fidelidad reducida (`FAST`/`STANDARD`/`FULL`: menos épocas/pasos), no atajos falsos — pero toda esa fidelidad se mide en pasos de RK4 fijo de `general_ep.py`, sin control de tolerancia adaptativa ni verificación cruzada contra el backend de A2.1.
- Implicación para EP futuro y sustrato físico: si eventualmente se quiere comparar el comportamiento del sustrato físico (`substrates/`) con una referencia numérica "de alta confianza", la referencia natural sería el backend adaptativo de A2.1 (mejor controlado en error), pero actualmente `substrates/cmos_relaxation.py` y sus experimentos parecen apoyarse también en `general_ep`, no en `core/integrators.py` (a confirmar con lectura directa de `substrates/`, no cubierta en profundidad por esta exploración).

---

## 5. Problemas críticos

1. **[CRÍTICO]** Discrepancia de normalización `1/N` entre la ecuación general de `actividad_1_1.tex` (sin `1/N`) y `KuramotoModel` (con `1/N` siempre) — afecta la magnitud efectiva de acoplamiento en todas las topologías no completas.
2. **[CRÍTICO]** `core/integrators.py` (A2.1, validado) y `experiments/general_ep.py` (usado realmente en A3–A5) son dos integradores RK4 independientes y no cruzados. La validación de A2.1 no cubre el código que produce los resultados de XOR/Iris/MNIST/optimización.
3. **[IMPORTANTE]** Signo de `α` invertido entre documento (`−α`) y código (`+α`) en Sakaguchi-Kuramoto.
4. **[IMPORTANTE]** No existen `actividad_2_1.tex`/`actividad_2_2.tex`; A2 se declara "Completo" sin redacción ni auditoría teórica propia.
5. **[IMPORTANTE]** Ausencia total de tests contra solución analítica cerrada (oscilador aislado, red desacoplada).

---

## 6. Tests que deberían agregarse

- Oscilador aislado vs. solución analítica `θ(t)=θ0+ωt` (Kuramoto) y círculo límite de Stuart-Landau desacoplado.
- Red con `K=0` (desacoplamiento total) para descartar broadcasting incorrecto.
- Test de orden 4 de RK4 contra solución analítica (no solo contra referencia numérica de alta precisión).
- Test cruzado explícito entre `core/integrators.py` y el RK4 de `experiments/general_ep.py` sobre el mismo sistema reducido, para cuantificar cuánto divergen dos implementaciones que actualmente nunca se comparan.
- Test de escala (tiempo/memoria) para N creciente, aunque sea un smoke test de complejidad, no un benchmark formal.
- Test que fije la convención de signo de `α` y de normalización `1/N`, una vez resuelta la discrepancia con la teoría, para que no vuelva a divergir silenciosamente.

---

## 7. Lista priorizada de correcciones

1. **[CRÍTICO]** Decidir y documentar la convención correcta de normalización (`1/N` sí/no) para la forma general de Kuramoto, y alinear `actividad_1_1.tex` con `core/models.py` (o corregir el código). Revisar si esto cambia magnitudes de `K` reportadas en A3–A6.
2. **[CRÍTICO]** Decidir qué integrador es la referencia autoritativa para A3–A6: o bien documentar explícitamente que `general_ep.py` es un integrador independiente y justificar por qué no reutiliza `core/integrators.py`, o migrar/cruzar-validar ambos.
3. **[IMPORTANTE]** Resolver el signo de `α` (documento vs. código) y dejar constancia de la convención elegida.
4. **[IMPORTANTE]** Redactar `actividad_2_1.tex`/`actividad_2_2.tex` (o al menos la sección de Metodología ya planificada) antes de dar A2 por auditada teóricamente — actualmente `auditoria_teorica.md` no cubre A2 porque no hay `.tex` que auditar.
5. **[IMPORTANTE]** Agregar tests de solución analítica cerrada (sección 6).
6. **[MEJORA]** Exponer `seed` en `OscillatorNetwork.ring()` en vez de hardcodear `seed=0`.
7. **[MEJORA]** Declarar `scikit-learn` como dependencia explícita (y fijar cotas superiores o lockfile) en `pyproject.toml`.
8. **[OPCIONAL]** Documentar en el notebook/tesina, de forma explícita y visible (no solo en un comentario), la selección de semilla sobre 12 corridas para XOR, con la justificación ya dada en el notebook.
9. **[OPCIONAL]** Agregar smoke test de escala (N grande) para detectar regresiones de rendimiento a futuro.

---

*Nota metodológica: esta auditoría se basó en exploración de código y documentación vía agentes de búsqueda; no se leyó línea por línea la totalidad de `src/oscnet/substrates/`. La suite completa (`pytest tests/ -q`) se ejecutó y terminó en 147 tests pasados, 0 fallos (203.6s) — confirma que la validación existente de A2.1 (conservación, acuerdo entre integradores, orden de convergencia) está efectivamente en verde; no cambia el hallazgo de que falta un test contra solución analítica cerrada.*

---

# 8. Plan de implementación — formalización de `oscnet` como librería publicable

## Contexto

El usuario pidió, a partir de esta auditoría, ir más allá del diagnóstico: **formalizar `core/` (A2.1/A2.2) como una librería robusta, independiente y de calidad publicable**, que incorpore las correcciones de la sección 7, y que pueda importarse desde otro código, parametrizarse y ejecutarse directamente (API estable, sin sorpresas de convención de signos/normalización, con tests de referencia analítica). El foco de este plan es **solo `core/` + `observables/`** (el alcance real de A2.1/A2.2): no se toca `experiments/general_ep.py` ni `optimization/` ni `substrates/` salvo para dejar documentada su relación con `core/` — decidir si se migran a usar `core/integrators.py` es una decisión de alcance mayor (afecta A3–A6) que excede A2 y debe quedar fuera de este trabajo salvo que el usuario lo pida explícitamente después.

## Alcance de las correcciones a incorporar

1. **Resolver la normalización `1/N`** (Hallazgo crítico #1) — **decisión confirmada por el usuario: quitar el `1/N` en el caso general de topología K_ij arbitraria**, dejando `K_ij` como fuerza de acoplamiento absoluta por vecino. Esto implica modificar `core/models.py::KuramotoModel.build_vector_field` y `.energy()` para eliminar la división por `N` (o convertirla en opcional/no-default), y **revisar cualquier resultado ya obtenido en A3–A6 que dependa de la magnitud de `K` en topologías no completas** (ring, erdos_renyi, K arbitraria), ya que el acoplamiento efectivo cambiará en un factor N. `actividad_1_1.tex` ya está alineado con esta convención, no requiere cambios.
2. **Resolver el signo de `α`** (Hallazgo importante #3) — **decisión confirmada: usar `−α`** (como `actividad_1_1.tex`). Implica cambiar `phase_diff = θ_j − θ_i + self.alpha` a `− self.alpha` en `KuramotoModel.build_vector_field`, y agregar un test de regresión que fije el signo.
3. **Tests de solución analítica cerrada** (Hallazgo importante #5 / sección 6): oscilador aislado (Kuramoto: `θ(t)=θ0+ωt`; Stuart-Landau: círculo límite/decaimiento), red totalmente desacoplada `K=0`.
4. **Reproducibilidad**: quitar el `seed=0` hardcodeado de `OscillatorNetwork.ring()`, exponerlo como parámetro con default explícito documentado.
5. **Empaquetado**: declarar `scikit-learn` si `core`/`observables` llegaran a depender de él (a confirmar; si es solo el notebook, dejarlo fuera de `core` y documentarlo), fijar cotas superiores razonables o un lockfile (`uv.lock`/`requirements-lock.txt`) para reproducibilidad.
6. **API pública estable**: revisar `src/oscnet/__init__.py` y `core/__init__.py` para exponer un namespace limpio y documentado (`from oscnet import OscillatorNetwork, KuramotoModel, StuartLandauModel, solve`), con type hints completos y docstrings de nivel "librería" (parámetros, unidades, shape de arrays, excepciones) en las funciones públicas de `core/network.py`, `core/models.py`, `core/integrators.py`.
7. **Validación de entradas**: asegurar que errores de uso típicos de una librería de terceros (dimensiones de `K`/`omega` inconsistentes con `N`, `t_span` inválido, `method` desconocido) levanten excepciones claras en vez de fallar silenciosamente o con trazas de CasADi poco legibles.
8. **Documentación de la actividad**: redactar `docs/actividad_2_1.tex` y `docs/actividad_2_2.tex` reflejando la implementación final (incluida la convención de normalización/signo decidida), para cerrar el hallazgo importante #4.
9. **Test de escala**: smoke test de tiempo/memoria para N creciente (ya listado en sección 6).

## Pasos de implementación

1. ~~Alinear convención teórica~~ — **ya decidido**: sin `1/N` en el caso general, `−α` en Sakaguchi-Kuramoto.
2. **Corregir `core/models.py`**: eliminar el `1/N` en `KuramotoModel.build_vector_field` (coupling general) y en `.energy()`, cambiar `+alpha` a `−alpha`, actualizar docstrings con la ecuación exacta. Verificar si Stuart-Landau debe conservar su `1/N` (su ecuación en `actividad_1_1.tex` sí lo incluye — no se toca) o si aplica el mismo criterio; a confirmar contra el documento antes de tocarlo (no se identificó discrepancia en Stuart-Landau en la auditoría, por lo que se deja igual salvo hallazgo nuevo).
3. **Corregir `core/network.py`**: exponer `seed` en `ring()`.
4. **Endurecer validación de entradas** en `OscillatorNetwork.__init__`, `network.solve()`, y `integrators.solve()` (chequeo de shapes, `method` válido, `t_span` ordenado).
5. **Agregar tests nuevos** en `tests/`: `test_analytical_uncoupled.py` (oscilador aislado + red desacoplada, Kuramoto y Stuart-Landau), `test_alpha_sign_convention.py` o extender `test_models_interface.py`, `test_normalization_convention.py`, smoke test de escala.
6. **Actualizar `pyproject.toml`**: cotas de versión, confirmar/objetar dependencia de `scikit-learn` según corresponda al alcance de `core`.
7. **Redactar `docs/actividad_2_1.tex` y `docs/actividad_2_2.tex`** reflejando la implementación final y citando los tests de validación existentes (cross-integrador, conservación, convergencia, analíticos nuevos).
8. **Actualizar `README.md`** si cambia la API pública o la convención de normalización.
9. **Correr `pytest tests/ -q` completo** y confirmar 0 fallos antes de cerrar.

## Verificación

- Suite completa en verde (`pytest tests/ -q`), incluidos los tests nuevos.
- Import limpio desde un script externo al paquete (`from oscnet import OscillatorNetwork, KuramotoModel; net = OscillatorNetwork.all_to_all(...); net.solve(...)`) sin necesidad de tocar internals.
- Revisión manual del usuario de la convención de normalización/signo elegida, reflejada consistentemente en código + `actividad_2_1.tex` + `actividad_1_1.tex` (si este último requiere ajuste de nomenclatura).
