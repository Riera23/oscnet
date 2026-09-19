# Registro de cambios respecto de la teoría (docs/actividad_*.tex)

Este archivo registra toda decisión de implementación o extensión que **no esté descripta
explícitamente** en `docs/actividad_*.tex`. Los `.tex` son la fuente de verdad teórica y
**nunca se modifican**; cualquier cosa que el código haga y que no esté ahí (una elección de
diseño no especificada, una generalización, una simplificación, o una extensión real del marco)
se documenta acá para poder decidir después si se incorpora a la versión final de la tesina.

Cada entrada: fecha, qué se hizo, por qué, y si es una **simplificación** (implementa menos de
lo que el texto permite, sin contradecirlo), una **decisión de diseño** (el texto deja algo
abierto y se eligió una alternativa concreta), o una **extensión** (agrega algo que el texto no
contempla en absoluto).

---

## 2026-09-07 — Actividad 5.2, primera implementación

### Decisiones de diseño (el texto deja la alternativa abierta)

- **J(a) con μ2=μ3=0 por defecto.** Eq. `suma-ponderada` define J(a) con los 4 términos
  (L̄, |E(a)|, λ_min(H)⁻¹, T_relax); en `ArchitectureEvaluator` los pesos μ2 (inestabilidad
  espectral) y μ3 (tiempo de relajación) están disponibles pero valen 0 por defecto, porque
  calcular λ_min(H) en cada evaluación de cada candidato de cada generación es costoso y el
  propio texto (Observación `no-eleccion-jf`) no impone una elección de pesos. Cambiar los
  defaults, o forzar μ2/μ3 > 0, es una decisión experimental pendiente.
- **`grounded_laplacian` es una implementación nueva**, no encontrada en `oscnet.core`/
  `oscnet.observables` (se buscó "laplacian"/"grounded"/"spectral"; solo existe
  `core.step_analysis.jacobian_spectral_radius`, que es el radio espectral genérico de la
  dinámica, no la construcción específica H=D-A+G de A3.2 Prop. 5.1). Implementada en
  `src/oscnet/optimization/evaluation.py` siguiendo esa definición exacta.
- **K_ij ∈ [K_min,K_max]** (restricción de Sec. `restricciones`) se interpretó como restricción
  sobre λ, no sobre la topología z, y por lo tanto NO se verifica en `topology.py` (que solo
  conoce z), sino que quedaría a cargo del evaluador/EP si se decide imponerla — hoy no está
  impuesta en ningún lado numéricamente (EP no clampea K). Pendiente de decidir si se agrega.

### Simplificaciones (implementan menos de lo permitido, sin contradecir el texto)

- **N_h fijo por corrida de búsqueda.** El texto (Def. `arquitectura`) incluye N_h como parte
  de `a`, pero la Sec. `mnist-52` lo señala solo como "posibilidad definicional... no
  desarrollada" — no se implementó como dimensión de búsqueda. `TopologySpec` fija
  (N_I, N_h, N_O) y solo busca sobre E. Ver discusión 2026-09-08 sobre si esto cambia (capas
  múltiples).
- **Var_seeds[L̄]** (quinto componente de F(a), Eq. `vector-criterios`) no se calcula dentro de
  una única evaluación — el texto mismo lo describe como diagnóstico "sobre semillas"; queda a
  cargo de quien llame al evaluador correr varias semillas y computar la varianza por fuera.
- **Fidelidad múltiple sin promoción automática** (ver entrada 2026-09-08: se implementa ahora).

---

## 2026-09-08 — Proceso de registro de cambios (obligatorio a partir de ahora)

Decisión de proceso (no de código): todo cambio de acá en adelante que no esté descripto en
`docs/actividad_*.tex` se agrega a este archivo antes de darse por terminado. Los `.tex` no se
tocan nunca.

## 2026-09-08 — Promoción progresiva de fidelidad (successive halving) en GA/SA

Implementado en `src/oscnet/optimization/evaluation.py` (`SuccessiveHalvingConfig`,
`SuccessiveHalvingEvaluator`) y conectado a `genetic.PopulationOptimizer` y
`trajectory.TrajectoryOptimizer`. Esto **no es una extensión**: implementa literalmente el
mecanismo ya descripto en Sec. `evaluacion-costo`, ítem "Entrenamiento parcial mediante EP y
promoción de candidatos" ("estructura idéntica a un torneo de eliminación progresiva").

### Decisiones de diseño concretas (parámetros no fijados por el texto)

- **Escalera por defecto de 3 fases**: `(FAST, STANDARD, FULL)` con fracción de promoción
  `(0.5, 0.5)` -- halving literal: de N candidatos sobreviven N/2 a STANDARD y N/4 a FULL, que
  es la que reporta el ganador final. Configurable vía `SuccessiveHalvingConfig` (número de
  fases y fracción por fase arbitrarios, no necesariamente potencias de 2).
- **Mecánica elegida para GA: promoción al FINAL de la corrida completa, no por generación.**
  De las dos alternativas planteadas (repetir la escalera en cada generación vs. una pasada
  final sobre el top de la población), se eligió la segunda por ser la que se integra sin
  reescribir el bucle de `PopulationOptimizer.step`/`run`: la búsqueda completa corre con un
  evaluador de fidelidad fija y barata (normalmente FAST, sin cambios respecto de antes), y solo
  al terminar (`run()`) se toma el `promote_fraction` (default 0.2 = 20%) mejor de la población
  final y se re-rankea con un `SuccessiveHalvingEvaluator` independiente, reemplazando
  `best_z`/`best_fitness` por el resultado de mayor fidelidad alcanzado. `GAResult.promoted_result`
  expone el `EvalResult` completo de esa reevaluación final. No se implementó promoción periódica
  intermedia (cada K generaciones): es una simplificación deliberada para minimizar el riesgo de
  romper el bucle existente; queda como posible trabajo futuro.
- **SA: reevaluación final del mejor individuo.** `TrajectoryOptimizer` acepta un `promotion`
  opcional (`SuccessiveHalvingEvaluator`); al terminar `run()`, si está presente, se pasa
  `[best_z]` por la escalera y se reemplaza `best_z`/`best_J` por el resultado final
  (`SAResult.promoted_result`). No se implementó promoción intermedia durante la corrida (el
  texto solo exige esto "como mínimo" para SA); la búsqueda misma sigue evaluando cada propuesta
  a una única fidelidad fija, igual que antes.
- **Presupuesto respetado automáticamente**: cada fase de la escalera construye un
  `ArchitectureEvaluator` fresco atado a `EvaluationBudget` compartido, que ya pesa cada llamada
  por `FidelityConfig.weight`; como cada fase promueve solo una fracción de los candidatos de la
  fase anterior, el costo total decrece geométricamente por construcción, sin lógica adicional
  de contabilidad.
- **Sesgo de fidelidad no corregido (Observación `sesgo-fidelidad`)**: un candidato que parece
  peor a fidelidad baja pero sería mejor a fidelidad alta puede quedar eliminado antes de llegar
  jamás a evaluarse a fidelidad alta. Esto es un límite conocido del mecanismo, documentado y
  probado explícitamente (`tests/test_successive_halving.py::test_fidelity_bias_can_wrongly_eliminate_a_candidate`),
  no algo que la implementación intente resolver.

## 2026-09-08 — Estructura en capas múltiples (discusión, no implementado aún)

El usuario propone reemplazar el único pool oculto V_H (con aristas H-H libres) por una
secuencia de L capas ocultas V_{H_1},...,V_{H_L}, cada una con sus propias aristas internas
opcionales, y conexiones solo entre capas consecutivas (estructura secuencial/feedforward), en
lugar de un único bloque H-H totalmente libre. También propone eliminar el bloque O-O de
E_max (I-I ya no existe en E_max, nunca existió).

Esto **sí es una extensión real** del marco de A5.1/A5.2 (Def. `arquitectura` y Eq.
`emax-tripartito` definen explícitamente una partición TRIPARTITA V_I∪V_H∪V_O, no una cadena de
L particiones). Implementado en `src/oscnet/optimization/topology_layered.py`, módulo nuevo y
paralelo (no toca `topology.py`/`genetic.py`/`trajectory.py`/`hybrid.py` existentes en absoluto;
API y tests del modelo tripartito plano quedan sin cambios).

### Codificación final ("supernet + máscara de actividad")

Capacidades externas fijas, NO buscadas (acotan el genotipo de longitud fija, igual que N_h
acota el modelo plano): `l_max` (máx. de capas ocultas potenciales) y `n_h_max` (ancho máx. por
capa). Genotipo de tres partes de longitud fija: `layer_active` (l_max bits), `node_active`
(l_max×n_h_max bits) y `z` (bits de arista sobre E_max_layered). Un bit de arista solo está
"vivo" si z_e=1 Y ambos extremos están presentes (nodo I/O siempre presente; nodo H(l,h)
presente sii su capa está activa Y el nodo está activo dentro de ella); los bits crudos de
aristas con un extremo ausente se conservan (no se limpian) para que el GA los "recuerde" entre
generaciones, pero siempre se enmascaran a 0 al construir las máscaras para `general_ep`.

### Desviación respecto de la redacción literal original (anclaje I/O)

La propuesta original hablaba de L_max+1 bloques inter-capa fijos: I-H_1, H_1-H_2, ...,
H_{L_max}-O (un solo bloque I-H fijo al primer slot, un solo bloque H-O fijo al último slot).
Se detectó que, tal como está redactado, esto es disfuncional para L_max>1: como I solo puede
entrar por el slot 0 y O solo puede salir del slot L_max-1, cualquier configuración de
`layer_active` que no active TODOS los slots de 0 a L_max-1 queda completamente desconectada
(un slot intermedio o alguno de los dos extremos desactivado no tiene forma de rodearse), lo
que forzaría la reparación a activar siempre todos los slots y volvería inerte la búsqueda sobre
L. **Decisión de diseño concreta**: cada slot potencial tiene su propio bloque directo I-H_l y
H_l-O (una capa activa en cualquier posición, no necesariamente contigua con otras, alcanza para
un camino I-O completo), mientras que la propagación oculto-a-oculto sigue siendo estrictamente
consecutiva (solo H_l-H_{l+1} entre slots adyacentes, nunca salteando) -- eso es lo que en
realidad exige "solo conexiones consecutivas" para la cadena oculta. Bloques resultantes por
spec: l_max intra (H_l-H_l), l_max bloques I-H_l, (l_max-1) bloques H_l-H_{l+1}, l_max bloques
H_l-O.

### Otras decisiones concretas

- **Se elimina O-O y el bloque I-O directo** (coincide con la topología de A4.2 validada
  "en estrella... sin aristas O-O"); I-I nunca existió.
- **Factibilidad/reparación generalizadas**: al menos una capa activa siempre (si no, se activa
  una al azar + 1 nodo); toda capa activa con 0 nodos activos se repara activando uno; los
  límites de grado (Δ_min/Δ_max) solo se chequean sobre nodos activos; conectividad I-O se
  verifica sobre el subgrafo activo (BFS reutilizado de la lógica de `topology.py`, adaptado).
  Gracias al anclaje directo por slot (ver arriba), la reparación NO necesita forzar activación
  de capas "intermedias" para restaurar conectividad -- cualquier capa activa aislada ya alcanza
  un camino I-O por sí sola.
- **Cruce por bloques generalizado**: cada uno de {`layer_active`, un `node_active` por slot, un
  bloque intra-capa por slot, un bloque inter-capa por par} es una unidad de cruce (3·l_max+2
  bloques en el genotipo empaquetado).
- **Operadores de vecindad de SA generalizados**: además de add/remove/rewire edge (ahora sobre
  bloques intra/inter, respetando la máscara de actividad), se agregan movimientos de
  toggle-nodo y toggle-capa (extensión no dictada por el texto, necesaria porque si no SA nunca
  podría cambiar L ni el ancho por capa). A diferencia del SA del modelo plano (que verifica
  factibilidad ANTES de aceptar el movimiento), estos operadores siguen el patrón
  proponer-y-reparar (como la mutación del GA): se aplica el movimiento y luego se llama a
  `repair()` incondicionalmente -- simplificación documentada, evita reimplementar la misma
  lógica BFS dos veces.
- **Wiring con `general_ep`: opción (a) confirmada** -- toda la estructura de capas activa se
  representa como UN `theta_h` aplanado de tamaño `l_max*n_h_max` (offset de la capa l =
  `l*n_h_max`), con `mask_ih`/`mask_ho`/`mask_hh` construidas a partir de las aristas vivas de la
  arquitectura; `general_ep.py` no se modifica en absoluto (`use_io=False`, `use_oo=False`
  siempre). Verificado numéricamente que las entradas enmascaradas (nodo inactivo o par de capas
  no adyacente) nunca se apartan de cero bajo las actualizaciones de EP
  (`tests/test_layered_topology.py::test_masked_entries_never_drift_across_updates_layered`).
- **Valores por defecto de ejemplo**: `l_max=2`, `n_h_max=3` para el ejemplo/tests rápidos
  (`tests/test_layered_search_integration.py`, `examples/layered_topology_search_validation.py`)
  -- no hay un default "de producción" fijado todavía, quedan como parámetros del usuario del
  módulo.
- **Evaluador**: `LayeredArchitectureEvaluator` (paralelo a `evaluation.ArchitectureEvaluator`,
  mismo contrato de fidelidad/presupuesto). `SuccessiveHalvingEvaluator` (ver entrada de
  promoción de fidelidad más arriba) es agnóstico a la representación vía su
  `evaluator_factory` opcional, así que la escalera de fidelidad funciona igual para el modelo
  en capas sin duplicar código.

---

## 2026-09-11 — Esquema memético (A5.1 Sec. `hibrido`, esquema (B)): primera implementación

A5.1 formaliza en detalle el esquema (B) (EP como búsqueda local + metaheurística de
población: selección, cruce, mutación, elitismo) pero su Sec. "Estatus del esquema" dice
explícitamente que nunca se implementó ni se evaluó empíricamente ("no se han ejecutado
experimentos... Su implementación y evaluación empírica se difieren explícitamente a A5.2").
Esta entrada implementa esa deuda diferida. Nuevo módulo `src/oscnet/optimization/memetic.py`
(`MemeticConfig`, `MemeticOptimizer`, `MemeticResult`, `EPRecipe`, funciones `crossover`/
`mutate`), exportado desde `src/oscnet/optimization/__init__.py`. Alcance: **la topología E se
fija de antemano** (el propio texto dice explícitamente que explorarla sería "una extensión
combinatoria adicional no formalizada aquí" en este esquema) -- se optimiza solo `lambda` (un
dict `P` completo estilo `general_ep`) para una población de `N_pop` individuos.

### Decisiones de diseño (el texto deja la alternativa abierta, según indica explícitamente
en "Qué queda a cargo de la metaheurística": "cruce (p. ej. cruce aritmético o uniforme...)")

- **Tipo de cruce: aritmético (combinación convexa por coordenada), no uniforme.** Se eligió
  porque compone naturalmente con la restricción de simetría K_ij=K_ji de `W_hh`/`W_oo`: al
  usar el MISMO coeficiente alpha para la entrada (i,j) y su espejo (j,i) (un alpha por par no
  ordenado, dibujado solo sobre la triangular superior y reflejado), una combinación convexa de
  dos matrices simétricas de diagonal nula es automáticamente simétrica y de diagonal nula, sin
  necesitar un paso de reparación posterior. Un cruce uniforme (intercambio de bits/bloques)
  también podría preservar la simetría operando por pares, pero el aritmético se adaptó mejor al
  hecho de que acá los "genes" son floats continuos, no bits.
- **Cronograma de mutación**: decaimiento geométrico de sigma desde `sigma0` (generación 0)
  hasta `sigma_min` (generación `g_max`), análogo al "cronograma de temperatura" que el texto
  menciona sin especificar una forma funcional concreta.
- **Elitismo congela completamente a los individuos élite** (no solo los excluye de
  cruce/mutación, sino también de la búsqueda local EP) entre la generación en que se vuelven
  élite y la siguiente. Esta es la única forma de GARANTIZAR determinísticamente que
  `min_p Lbar(lambda_t^(p))` sea no creciente en t -- si un élite siguiera recibiendo épocas de
  EP sobre un minibatch nuevo cada generación, su costo evaluado podría empeorar por ruido de
  muestreo, rompiendo la monotonía que el propio texto exige como propiedad definitoria del
  elitismo. Esto imita exactamente cómo `genetic.PopulationOptimizer` ya garantiza la monotonía
  de su fitness (los élite se copian con su fitness ya calculado, nunca se re-evalúan).
- **EP se aplica una sola vez, "al nacer" cada individuo** (en la inicialización aleatoria, o
  recién creado por cruce+mutación), en lugar de a toda la población en cada generación. Es
  funcionalmente equivalente bajo la decisión anterior (un élite congelado no ganaría nada con
  EP adicional de todos modos) y más económico, porque no reentrena inútilmente a padres ya
  refinados cada vez que son elegidos por torneo. Como consecuencia, el costo REAL en épocas de
  EP gastadas (`MemeticResult.total_ep_epochs`) es estrictamente menor o igual al costo nominal
  peor-caso que describe el propio texto en "Costo computacional"
  (`N_pop x E_EP x G_max`, expuesto como `MemeticResult.nominal_ep_epochs`) -- ambos números se
  exponen para que quien compare este esquema contra una línea de base de EP puro pueda elegir
  cuál usar como unidad de costo "equal footing".
- **Minibatch vs. reevaluación completa**: por defecto `minibatch_size=None` usa todo el
  dataset siempre (para EP local Y para la selección), lo cual satisface trivialmente la frase
  del texto "evaluada sobre un subconjunto (minibatch)... con reevaluación sobre el conjunto
  completo al final de cada ciclo memético para la selección" (si nunca se subsamplea, la
  "reevaluación completa" es un no-op). Si se pasa `minibatch_size`, el entrenamiento EP y la
  selección por generación usan ese minibatch (acota el costo), y `MemeticOptimizer.run()` hace
  una reevaluación honesta sobre el dataset COMPLETO al final de la corrida para reportar
  `best_P`/`best_loss` -- una interpretación razonable, no la única posible, de "al final de
  cada ciclo memético", tomando "ciclo memético" como la corrida completa y no cada generación
  individual (el texto no distingue explícitamente entre ambas lecturas).

### Simetría y enmascarado (no son decisiones de diseño, son invariantes exigidos)

`crossover`/`mutate` en `memetic.py` tratan `W_hh`/`W_oo` como bloques simétricos de diagonal
nula: el ruido/coeficiente de cruce se genera solo sobre la triangular superior y se refleja, y
`_apply_masks` reaplica las máscaras de A5.2 (`mask_ih`/`mask_io`/`mask_ho`/`mask_hh`/`mask_oo`)
después de cada cruce y cada mutación, exactamente con la misma disciplina de
`general_ep._apply_mask`. Verificado numéricamente en
`tests/test_memetic.py::test_symmetry_and_zero_diagonal_preserved_with_hh_oo_active` y
`::test_masked_entries_never_drift_across_crossover_and_mutation`.

## 2026-09-11 — Reemplazo del "brute-force N-seed retrain" ad hoc por el esquema memético

`src/oscnet/optimization/evaluation.py::train_architecture_memetic(spec, z_or_masks, X, y,
memetic_config, recipe) -> (best_P, EvalResult)` es la nueva vía de "reentrenamiento final de
alta fidelidad" para una arquitectura YA elegida, construida sobre `MemeticOptimizer` +
`general_ep`. Reemplaza el patrón ad hoc de una sesión previa de experimentación manual (no
código commiteado, un script de scratch) que probaba ~8-60 semillas aleatorias de `lambda_0` en
serie y se quedaba con la de menor costo final de entrenamiento EP, motivado por la
multiestabilidad empíricamente confirmada de estas energías tipo Kuramoto (en una arquitectura
XOR de referencia, solo ~1/20 semillas aleatorias alcanzaba el óptimo verdadero). Esto es
exactamente el problema que el esquema memético de A5.1 fue diseñado para atacar de forma más
eficiente (una población de `lambda_0`'s cooperando vía EP+selección+cruce, en lugar de N
reinicios ciegos completamente independientes). Se agregó como función hermana en
`evaluation.py` (no como un modo de `ArchitectureEvaluator`) para no complicar el camino
simple/barato que usan GA/SA/hybrid dentro del bucle de búsqueda por generación -- ese camino
sigue exactamente igual que antes, sin cambios de comportamiento ni de firma.

---

## 2026-09-11 — Extensión: filtro estructural "fidelidad 0" (sin EP) para A5.2

Fundamentado directamente en la Observación `no-caja-negra` de `docs/actividad_5_2.tex` (Sec.
`aplicacion`): la conectividad I-O y el criterio de suficiencia de signo del Laplaciano
aterrizado (A3.2 Prop. 5.3, "K, g mayoritariamente no negativos garantiza H succ 0") son ambos
verificables a costo O(|E(a)|) SIN entrenar nada, y el propio texto recomienda usarlos como
filtros de factibilidad antes de cualquier evaluación costosa. Esta es una EXTENSIÓN genuina
más allá de las tres fidelidades nombradas explícitamente por el texto (FAST/STANDARD/FULL): la
plomería concreta de "fidelidad 0" y el default más estricto de `delta_min_h` son decisiones de
ingeniería de esta sesión, no literalmente especificadas en el `.tex` (la idea de usar los
criterios como filtro sí está en el texto; la forma concreta de implementarlo no).

### Qué se agregó

- **`topology.is_feasible`/`topology.repair`**: nuevo parámetro opcional `delta_min_h`
  (default `None` = deshabilitado, reproduce exactamente el comportamiento previo -- verificado
  en `tests/test_structural_prefilter.py::test_delta_min_h_none_reproduces_existing_behaviour_exactly`
  y por la suite completa de `test_topology_feasibility.py` sin cambios). Cuando se fija, exige
  que cada nodo de la partición H tenga grado >= `delta_min_h`, ADEMÁS del `delta_min` genérico
  (ambas violaciones se acumulan independientemente). `repair` agrega aristas para reparar esta
  violación con la misma lógica que ya usaba para `delta_min` genérico.
- **Motivación empírica de `delta_min_h`** (hallazgo de esta sesión, no del `.tex`): en un caso
  XOR de referencia (arquitectura con conectividad I-O válida pero que enruta cada input a
  través de una cadena oculta *distinta* y no interactuante, sin que ningún nodo oculto agregue
  información de más de una fuente), el entrenamiento EP se estanca en un costo mucho peor
  independientemente de la semilla de `lambda_0` -- un nodo oculto con fan-in 1 es
  representacionalmente inerte para cualquier tarea que requiera interacción no lineal entre
  entradas (XOR no es linealmente separable en ninguna variable de entrada individual). Un
  `delta_min_h` por defecto más alto que el `delta_min` genérico (p. ej. 2) descarta topologías
  con esta patología antes de gastar EP en ellas.
- **`evaluation.structural_prefilter(spec, z, delta_min_h=None, require_spectral_sign_ok=True)
  -> (ok, reason)`**: combina (1) `topo.is_feasible` (conectividad I-O + grados, con el
  `delta_min_h` opcional) y (2) una construcción NOMINAL del Laplaciano aterrizado asumiendo
  `K_ij=1` para toda arista viva y `g_i=1` para todo nodo libre (H/O), chequeando
  `spectral_margin(...) > 0`. Documentado explícitamente en el docstring de la función (y acá)
  como un proxy de tipo NECESARIO ("esta topología es *capaz* de un equilibrio bien definido en
  el mejor caso de signos"), NO una garantía sobre la K efectivamente entrenada por EP (de signo
  arbitrario) -- consistente con que el propio criterio de suficiencia de signo es, según su
  propio enunciado (A3.2 Prop. 5.3), suficiente pero no necesario para H succ 0.
- **Hallazgo honesto sobre el chequeo espectral nominal**: se verificó por fuerza bruta
  (`tests/test_structural_prefilter.py`, y exploratoriamente sobre TODO el E_max de tamaño XOR)
  que, con esta construcción nominal concreta (K=+1 uniforme, g=+1 uniforme en todo nodo libre),
  **toda arquitectura que ya satisface `is_feasible` (grado >= 1 + conectividad I-O) pasa
  también el chequeo espectral nominal** -- porque K>=0 y g>0 en cada fila libre hacen que H sea
  diagonalmente dominante con diagonal positiva (exactamente la condición suficiente de A3.2
  Prop. 5.3 operando en su propio mejor caso). Es decir, sobre el conjunto de restricciones por
  defecto (`delta_min=1`, sin `delta_max`), el chequeo espectral nominal actualmente NO rechaza
  nada que `is_feasible` no rechazara ya. Se mantiene como chequeo conceptualmente independiente
  (deja de ser vacío si se relaja `delta_min` a 0, o si el ground `g` no fuera uniforme/positivo
  en una extensión futura) y porque es la verificación que el texto pide explícitamente por
  nombre (Observación `no-caja-negra`), no porque hoy aporte poder de rechazo adicional
  demostrado. `grounded_laplacian`/`spectral_margin` (preexistentes) se probaron por separado
  con matrices H armadas a mano donde el signo del autovalor mínimo es predecible analíticamente
  (`test_grounded_laplacian_pd_when_every_free_node_grounded`,
  `test_grounded_laplacian_not_pd_when_ungrounded_and_disconnected`,
  `test_grounded_laplacian_not_pd_with_negative_ground_outweighing_coupling`).
- **`ArchitectureEvaluator(prefilter=True, prefilter_delta_min_h=None,
  prefilter_require_spectral_sign_ok=True, prefilter_reject_J=1e6)`**: nuevos campos opcionales
  (default `prefilter=False`, reproduce exactamente el comportamiento previo -- ver
  `test_prefilter_disabled_reproduces_default_evaluator_behaviour`). Cuando está activo, cada
  llamada corre primero `structural_prefilter`; si falla, retorna inmediatamente un `EvalResult`
  con `fidelity="prefilter_reject"` y `J=prefilter_reject_J` (grande, para que el candidato
  pierda cualquier selección/torneo) **sin llamar a `budget.spend(...)`** -- verificado
  explícitamente en `test_prefilter_rejection_does_not_spend_evaluation_budget`: un candidato
  rechazado en fidelidad 0 no gasta presupuesto porque no se corrió ningún EP, que es
  exactamente el punto de agregar esta etapa (barata) antes de FAST/STANDARD/FULL. Un candidato
  que pasa el filtro sigue el camino normal, gastando presupuesto como siempre
  (`test_prefilter_pass_through_spends_budget_normally`). No se conectó automáticamente a
  `SuccessiveHalvingConfig`/`SuccessiveHalvingEvaluator` como una fidelidad más de la escalera
  (sería una alternativa razonable, no implementada) -- por ahora vive como un flag directo de
  `ArchitectureEvaluator`, la integración mínima que no requiere tocar la lógica de
  `SuccessiveHalvingEvaluator.run`.
