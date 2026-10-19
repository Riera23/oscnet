# Auditoría: por qué el esquema unificado de búsqueda no funciona, y plan de continuación — 2026-10-17

Contexto: durante la Sección 3 del plan de consolidación de `oscnet`
(`optimization/unified.py`, un pipeline de 5 etapas que reemplaza
GA/SA/híbrido/memético por un único esquema), la primera corrida real sobre
MNIST-5 dio 28.0% de exactitud en test — peor que el GA viejo (31-38.7%,
`.claude/auditoria_A5_2026-09-20.md`) y muy por debajo del 74.7% de la red
densa todos-con-todos. Esta auditoría diagnostica la causa raíz con
evidencia cuantitativa, audita el estado general del proyecto, y propone un
plan de continuación hasta iniciar las simulaciones físicas de sustrato.

## 1. Causa raíz, confirmada cuantitativamente

**Hipótesis probada**: el evaluador barato de la Etapa 2 (`SAProxyEvaluator`
/ `weight_sa_search`, un recocido simulado directo sobre los pesos
continuos, pensado como proxy económico de "qué tan buena podría ser esta
arquitectura bajo EP real") **no tiene ninguna señal útil**.

Experimento (`/tmp/diag2_proxy_correlation.py`, 14 arquitecturas muestreadas
a distintas densidades sobre MNIST-5 real, comparando el score del proxy
contra el resultado de una corrida EP real corta de cada una):

| Métrica | Correlación de Spearman con accuracy real | p-valor |
|---|---:|---:|
| `proxy_accuracy` vs. `accuracy_real` | **0.004** | 0.988 |
| `-proxy_loss` vs. `accuracy_real` | -0.349 | 0.221 |
| `n_edges` (densidad) vs. `accuracy_real` | **0.714** | 0.004 |

El proxy es **estadísticamente indistinguible de ruido** respecto a la
exactitud real. La densidad sola (sin ningún proxy) predice la exactitud
real mucho mejor que todo el aparato de SA que construí. Esto significa que
el GA de la Etapa 1-3, guiado por ese proxy, navegaba esencialmente a
ciegas, mientras la penalización `mu1` (densidad) sí tenía un efecto neto
real: empujar sistemáticamente hacia menos aristas, sin ninguna señal de
calidad que lo contrarreste.

**Confirmación por un segundo experimento** (`/tmp/diag1_dense_seed.py`,
sembrando la población inicial del GA con `rho0=0.9` en vez de `rho0=0.3`):

| `rho0` inicial | Densidad final | Accuracy test |
|---:|---:|---:|
| 0.3 (default) | 28% (295/1050 aristas) | 28.0% |
| 0.9 | 91% (956/1050 aristas) | 48.3% |

Arrancar casi denso ayuda mucho (28%→48.3%) simplemente porque, al no haber
señal de calidad real, quedarse cerca de la densidad inicial es mejor que
dejar que el proxy (ruido) decida qué podar. Pero incluso así, **48.3%
coincide casi exactamente con el 48.7% que la auditoría de septiembre ya
había encontrado por otro camino** (arranque tibio + prefiltro + presupuesto
4x sobre el GA/evaluador *viejo*, sin este proxy). Esto es evidencia fuerte
de que el techo ~48% no es un bug de mi implementación particular — es una
propiedad estructural de intentar buscar+entrenar con presupuesto acotado
contra una sola corrida EP de 70 épocas sobre el grafo denso completo.

### Corrección aplicada y verificada

Se reemplazó `SAProxyEvaluator` por `ArchitectureEvaluator`/
`LayeredArchitectureEvaluator` (EP real, fidelidad barata tipo
`FAST_MNIST`) como señal de la Etapa 2, vía un nuevo método
`TopologyBackend.real_evaluator(...)` (`use_sa_proxy=True` deja el proxy
viejo disponible solo para comparación, no como default). El `P` que semilla
la Etapa 4 memética ahora sale de una evaluación EP real, no de SA.

**Re-corrida sobre MNIST-5, mismo punto de partida (`rho0=0.3`), mismo
presupuesto de tiempo (~280s)**:

| Evaluador de la Etapa 2 | Densidad final | Accuracy test |
|---|---:|---:|
| Proxy SA (roto) | 28% | 28.0% |
| **EP real (`FAST_MNIST`), corregido** | 29% | **49.0%** |

+21 puntos de accuracy a densidad prácticamente idéntica, mismo tiempo de
cómputo — confirma que el problema era enteramente la calidad de la señal
de evaluación, no el resto del pipeline. Este número (49.0% @ 29%
densidad) ya es comparable al mejor resultado histórico documentado
(48.7% @ 33% densidad, auditoría de septiembre, lograda por un camino
distinto con 4x más presupuesto).

**Corrida de presupuesto grande** (900 evaluaciones máximas, orden de
magnitud de la "Corrida 3" de septiembre; GA de 25 individuos x 50
generaciones, memético de 6 individuos x 5 generaciones, fine-tune final de
70 épocas por candidato — igualando el presupuesto del baseline denso para
que la comparación final sea justa): 51 generaciones corridas (detenida por
estancamiento, 564 de 900 de presupuesto usado), **70.7% de accuracy en
test con 45% de densidad (469/1050 aristas)** — a solo 3-4.6 puntos del
baseline denso completo (73.7-75.3%), usando **menos de la mitad** de las
conexiones. Este es, por un margen amplio, el mejor punto de Pareto
densidad-vs-accuracy encontrado hasta ahora para MNIST-5, superando tanto
el 58.0% del esquema memético puro de septiembre como el 48.7% de la mejor
búsqueda de topología anterior.

**Puntos de Pareto para la tesina** (MNIST-5, N_in=30 tras PCA):

| Densidad | Accuracy test | Método |
|---:|---:|---|
| 100% (todos-con-todos) | 73.7-75.3% | EP puro, sin búsqueda |
| **45%** | **70.7%** | Esquema unificado, evaluador EP real, presupuesto grande |
| 33% | 48.7% | GA viejo (septiembre, arranque tibio + prefiltro) |
| 29% | 49.0% | Esquema unificado, evaluador EP real, presupuesto chico |
| ~100% (memético puro) | 58.0% | Esquema memético solo, sin búsqueda de topología |

### Conclusión de diseño

El proxy SA sobre pesos, tal como lo diseñé, **no debe usarse como señal de
ranking de arquitecturas**. No es un problema de calibración (más
iteraciones de SA, otra temperatura) — es un desajuste estructural: una
búsqueda local barata de 40 iteraciones sobre un espacio de ~1050 pesos no
se parece en nada a la dinámica real de aprendizaje por EP (regla
Hebbiana simétrica de dos fases), así que no hay razón a priori para que
prediga lo mismo, y los datos confirman que no lo hace.

**Redefinición necesaria de la Etapa 2**: reemplazar `SAProxyEvaluator` por
evaluación EP real pero barata (`evaluation.ArchitectureEvaluator` con una
fidelidad tipo `FAST_MNIST` ya definida en
`examples/mnist5_architecture_search.py` — pocas épocas, submuestra, no el
preset `FAST` genérico calibrado para XOR/Iris que ya se sabe demasiado
ruidoso a esta escala), usando `SuccessiveHalvingEvaluator` (ya existe,
testeado) para promover progresivamente a mayor fidelidad. El peso
entrenado por esa evaluación real (no un `P` de SA) es el que debe sembrar
el refinamiento memético de la Etapa 4 — esto además simplifica el pipeline
(se elimina una etapa completa, no se agrega complejidad).

**El rol legítimo de `weight_sa_search`**, si se mantiene, pasa a ser otro:
no ranking de arquitecturas, sino eventualmente una fase de pre-entrenamiento
barata de PESOS para una arquitectura YA elegida, antes del fine-tune EP
final — un uso mucho más acotado que el que le di. Evaluar si vale la pena
mantenerlo con ese rol o retirarlo, una vez re-corrida la búsqueda con el
evaluador corregido.

## 2. Auditoría general del proyecto (2026-10-17)

### 2.1 Núcleo de la librería (`core/`, `observables/`) — consolidado y verificado

Integrador único (numpy+scipy por defecto, CasADi degradado a validación
cruzada), clamped units nativas, `energy()`/`dE/dt` con precondiciones
explícitas. Sin pendientes abiertos. 198 tests pasan.

### 2.2 Equilibrium Propagation (`experiments/general_ep.py`) — consolidado

Migrado a `core` vía red aumentada + clamped units, equivalencia numérica
exacta verificada contra el comportamiento previo, formato continuo
(`relax_continuous`) diseñado e implementado (aunque sin una regla de
actualización continua todavía — ver `cambios.md`/conversación). Verificado
a escala real: XOR 100%, Iris 89.3%/86.8% (train/test), MNIST-5 75.3% —
los tres coinciden con los valores históricos documentados.

**Pendiente, confirmado otra vez en esta sesión**: `experiments/xor_ep.py`
sigue siendo dependencia de 2 notebooks con contenido analítico denso
(existencia/márgenes de solución, robustez/capacidad) que no se migraron
mecánicamente — decisión consciente tomada en sesión anterior, no un
olvido.

### 2.3 Optimización (`optimization/`) — el punto débil real del proyecto

- `topology.py`/`genetic.py`/`trajectory.py`: correctos, bien testeados, sin
  bugs de implementación (confirmado por la auditoría de septiembre Y por
  esta).
- `evaluation.py`: `mu1/mu2/mu3` ahora calibrados empíricamente (ver sesión
  anterior), con un bug real corregido (`spectral_margin_inv` capado, antes
  podía ser `inf`).
- `unified.py`: **la Etapa 2 (proxy SA) está rota como señal de ranking**
  (Sección 1 de este documento) — es el hallazgo central de hoy. El resto
  del pipeline (GA/memético/fine-tune, backends plano/en capas) funciona
  mecánicamente bien, el problema es específicamente qué evaluador
  alimenta al GA.
- `aco.py`/`abc.py`: re-testeados con el evaluador corregido (EP real,
  mismo presupuesto de 25 evaluaciones cada uno) sobre MNIST-5: GA
  J=1.418, **ABC J=1.435 (competitivo, diferencia marginal)**, ACO J=1.964
  (claramente peor, más denso, más lento). A diferencia de la comparación
  sintética anterior (donde GA ganaba por paliza a los tres), con señal
  real **ABC es una alternativa viable a GA**; ACO sigue siendo el más
  débil de los tres — la implementación actual de `aco.py` tiene un
  problema real de convergencia prematura, no era solo el landscape
  sintético el que lo perjudicaba.
- **Techo empírico actual para MNIST-5 disperso**: ~48-49% de exactitud en
  test con ~90% de densidad, muy lejos del 74.7% denso. Esto ha sido
  encontrado independientemente dos veces (auditoría de septiembre, y hoy)
  por caminos distintos — es un resultado real del problema, no un
  artefacto de una implementación específica. **Pregunta abierta de fondo**
  que había quedado planteada en septiembre y sigue sin resolver: ¿el
  objetivo de A5.2 es que la arquitectura dispersa *iguale* a la densa, o
  es encontrar la red más chica posible con una caída de exactitud
  *moderada y aceptable* como argumento de eficiencia para implementación
  en sustrato físico (A6)? Esto cambia completamente qué cuenta como
  éxito, y hoy no está decidido.

### 2.4 Sustratos físicos (`substrates/`) — construido, no ejercitado en profundidad

`cmos_relaxation.py` (441 líneas), `memristor.py`, `noise.py`, `mapping.py`,
`io_params.py` — 25 tests pasan. Existe `examples/substrate_cmos_relaxation_experiment.py`
como punto de partida. Esto es exactamente lo que el objetivo de hoy llama
"iniciar simulaciones físicas" — la infraestructura ya existe (construida
en sesiones de septiembre, A6.1/A6.2), lo que falta es *correrla en serio*
y documentar resultados (el punto 4.2.5 de
`docs/estado_proyecto_y_cronograma.md`: "A7.1, la parte de análisis de
datos ya existentes" sigue pendiente, sin requerir validación externa).

### 2.5 Documentación y tesina

`docs/estado_proyecto_y_cronograma.md` (última actualización 2026-09-20) ya
tiene un relevamiento completo actividad-por-actividad y un cronograma de
cierre. La parte teórica (A1.1-A6.1) está auditada y corregida. Lo que ha
cambiado desde esa fecha hasta hoy es sustancial para los capítulos de
Metodología/Resultados: integrador único, clamped units, EP migrado,
esquema de búsqueda unificado (con este hallazgo de hoy incluido), y ahora
hace falta re-escribir la sección de A5.1/A5.2 de la tesina con el
diagnóstico real, no optimista.

## 3. Plan de continuación (hoy)

Objetivo explícito del usuario: cerrar la parte teórica y computacional,
iniciar las simulaciones físicas, avanzar fuerte en la escritura de la
tesina. Orden propuesto:

### Paso 1 — Corregir el evaluador de la Etapa 2 y re-correr MNIST-5

Reemplazar `SAProxyEvaluator` por `ArchitectureEvaluator` (fidelidad tipo
`FAST_MNIST`) + `SuccessiveHalvingEvaluator` como señal de la Etapa 2;
sembrar la Etapa 4 (memético) con el `P` ya entrenado por esa evaluación
real, no por SA. Re-correr la búsqueda sobre MNIST-5 con esta corrección y
reportar el resultado honesto (puede seguir sin superar el 74.7% — reportar
igual, es el punto de este ejercicio). Actualizar tests de `unified.py`
para reflejar el nuevo diseño.

### Paso 2 — Cerrar la pregunta de objetivo de A5.1/A5.2

Discutir con el usuario (marcado explícitamente para "discutir luego" por
el propio usuario): ¿éxito = igualar la red densa, o éxito = red dispersa
con caída moderada como argumento de eficiencia para A6? Esto determina
cómo se redacta el capítulo de resultados de A5.1/A5.2 en la tesina.

### Paso 3 — Cierre computacional final (Sección 7 del plan de consolidación)

- Verificación final: nada en `src/oscnet/` depende de código fuera del
  paquete.
- Re-probar ACO/ABC contra el evaluador corregido (no contra el proxy roto).
- Dejar documentado, no necesariamente resuelto hoy: migración de
  `xor_ep.py` + sus 2 notebooks (trabajo de verificación numérica profunda,
  ver sesión anterior).

### Paso 4 — Iniciar simulaciones físicas (A6.1/A6.2)

Correr `examples/substrate_cmos_relaxation_experiment.py` de punta a punta,
extenderlo si hace falta para cubrir energía/latencia/robustez al ruido
(los cuatro ejes que pide A7.1), y dejar un documento de resultados
(`docs/actividad_7_1.tex` o notebook equivalente) con la comparación
simulado-vs-sustrato — la parte de A7.1 que **no** depende de terceros
(la validación con especialistas del Instituto Balseiro queda
explícitamente fuera, como ya se había decidido en septiembre).

### Paso 5 — Avanzar la tesina

Con los resultados reales de los pasos 1-4 en mano (no antes, para no tener
que reescribir), actualizar/redactar los capítulos de Metodología y
Resultados de la tesina incorporando: el integrador único y su
justificación cuantitativa, EP consolidado dentro de la librería, el
hallazgo honesto de A5.1/A5.2 (techo ~48% disperso vs. 74.7% denso, con el
diagnóstico de causa raíz de este documento), y los resultados de
simulación física del Paso 4.

## 4. Pendientes acumulados (estado al cierre de los Pasos 1-3, 2026-10-17)

- ~~Calibración de `mu1`/`mu2`/`mu3`~~ — resuelto (sesión anterior).
- ~~Validación A/B de warm-start~~ — resuelto (sesión anterior).
- ~~Etapa 2 del esquema unificado~~ — **resuelto hoy**: proxy SA reemplazado por EP real barato (`real_evaluator`), verificado +21 puntos de accuracy a igual densidad/tiempo en MNIST-5 (28.0%→49.0%).
- ~~Objetivo de éxito de A5.1/A5.2~~ — **decidido con el usuario**: reportar la curva completa densidad-vs-accuracy (Pareto), sin un único criterio de éxito fijo. Primer punto de Pareto disponible: (29% densidad, 49.0%) vs. (100%, 73.7-75.3%).
- ~~ACO/ABC sobre el problema real~~ — **resuelto hoy**: ABC competitivo con GA bajo el evaluador corregido; ACO confirmado más débil (no es artefacto del landscape sintético).
  **Corroborado 2026-10-19** (`benchmarks/aco_abc_real_evaluator.py`, 5
  semillas, presupuesto de 300 evaluaciones a fidelidad FAST, dos tamaños):
  en XOR (2,2,1) los tres quedan prácticamente empatados (fitness medio
  -0.266 a -0.267, diferencias dentro de 1 desvío estándar); en el tamaño
  tipo Iris (4,4,3) **ABC gana con claridad** (fitness medio -0.362 frente a
  -0.419 de GA y -0.450 de ACO) y con mucha menor varianza (std 0.006 vs.
  0.063-0.068). Confirma, con otro problema y otra fidelidad, que ABC es al
  menos tan bueno como GA sobre el evaluador real y que ACO es el más débil
  de los tres — cierra definitivamente el pendiente de la consolidación.
  Pendiente de decisión de diseño (no bloqueante): si conviene promover ABC
  a motor por defecto de `unified.run_unified_search` en vez de GA.
- ~~Migración de `xor_ep.py` + 2 notebooks~~ — **resuelto**: adaptador (`benchmarks/xor_ep_adapter.py`) construido sobre `general_ep`/`core.models.KuramotoModel` (física real, no reimplementada), verificado función por función contra `xor_ep.py` original (`benchmarks/xor_ep_adapter_equivalence_check.py`, incluido el lazo de entrenamiento completo, CasADi, RK4 fijo, y Langevin — todos coinciden exactamente o casi exactamente donde el integrador difiere). Encontrado y corregido en el camino: el primer intento del adaptador era ~44x más lento por llamada que el original (pasaba por la maquinaria completa de `general_ep.rhs` en vez de construir la matriz 5x5 directamente), causando timeout en una celda Monte Carlo del notebook 2 — corregido usando `core.models.KuramotoModel.rhs_numpy` directamente (sigue siendo la física real, sin el overhead de la maquinaria batcheada/clamped innecesaria para N=5). Ambos notebooks ejecutados de punta a punta sin errores, resultados verificados contra los valores históricos documentados. `experiments/xor_ep.py` eliminado.
- **Pasos 4 (simulaciones físicas de sustrato) y 5 (tesina)** — explícitamente pospuestos por el usuario para discutir después.
- ~~Corrida de presupuesto grande~~ — **resuelto**: 900 evaluaciones máximas (51 generaciones, estancamiento), **70.7% de accuracy en test a 45% de densidad** — el mejor punto de Pareto encontrado hasta ahora, a solo 3-4.6 puntos del baseline denso (73.7-75.3%) con menos de la mitad de las conexiones. Ver tabla de Pareto arriba.
- **Nuevo, abierto**: no se investigó por qué las 3 arquitecturas top-K de la corrida grande convergieron a exactamente la misma (469 aristas, mismo accuracy) — sugiere que la diversidad de la población GA colapsó hacia el final de las 51 generaciones. No bloquea el resultado, pero vale la pena revisar si se busca exprimir más el punto de Pareto.
