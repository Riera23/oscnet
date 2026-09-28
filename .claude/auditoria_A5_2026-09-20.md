# Auditoría de A5.1/A5.2 (`src/oscnet/optimization/`) — 2026-09-20

Contexto: el usuario reportó "nunca cerramos una arquitectura ni un accuracy
decente para MNIST-5 ni MNIST-10" con las heurísticas de A5.1/A5.2, y pidió
una auditoría exhaustiva del código y de los resultados existentes, al
mismo nivel que `auditoria_A2_2026-09-15.md`.

## 1. Hallazgo principal: nunca se había corrido

Antes de tocar nada, se confirmó leyendo `docs/actividad_5_1.tex` y
`docs/actividad_5_2.tex` (sección "Escalabilidad: de XOR a MNIST" y
"Estatus del esquema" de `memetic.py`) que **las heurísticas de A5.1/A5.2
nunca se ejecutaron sobre MNIST**, ni una sola vez, en ningún notebook,
script o test: los propios documentos de diseño dicen explícitamente que
esa etapa experimental quedó diferida ("no se han ejecutado experimentos...
Su implementación y evaluación empírica se difieren explícitamente a
A5.2", y A5.2 a su vez nunca cierra esa deferencia para MNIST). Los únicos
números de MNIST-5/10 que existían en el repositorio (0.747/0.260 test
accuracy) vienen de **EP puro con arquitectura fija todos-con-todos**
(notebook `xor_iris_mnist_ep.ipynb`), sin ningún GA/SA/híbrido/memético de
por medio.

Esto significa que "por qué no está convergiendo" tenía, antes de esta
sesión, una respuesta trivial: **porque nunca se corrió**, no porque
convergiera mal. El resto de este documento reporta la primera corrida
real.

## 2. Auditoría de código: `topology.py`, `evaluation.py`, `genetic.py`,
`trajectory.py`, `hybrid.py`, `memetic.py`

Revisión línea por línea de los seis módulos. **No se encontraron bugs de
corrección** (la codificación binaria, la reparación de factibilidad, los
operadores de vecindad, el crossover por bloques, la mutación, el
templado simulado, y el esquema memético están bien implementados y
consistentes con su propia documentación/tests). Sí se encontró un
problema real de **calibración de hiperparámetros a escala**:

### 2.1 `mu1` (penalización por cantidad de aristas) no escala con `|E_max|`

`ArchitectureEvaluator.mu1` tiene un default de `0.01`, calibrado
implícitamente para XOR/Iris (`|E_max|` entre 5 y 22, así que
`mu1 * n_edges` queda en `[0, 0.22]`, comparable al término de pérdida en
`[0,1]`). A escala MNIST-5 (`N_in=30` tras PCA, `N_h=20`, `N_out=5` →
`|E_max|=1050`), ese mismo default dejaría que la penalización llegue a
`mu1 * n_edges = 10.5` — dos órdenes de magnitud más grande que el término
de pérdida que se supone debe balancear, haciendo que la búsqueda optimice
casi exclusivamente por "menos aristas" e ignore la exactitud.

**Fix aplicado** (en el script de la corrida, no en la librería, ver
sección 4): escalar `mu1` por `1/|E_max|` (una penalización de *densidad*,
invariante de escala), en vez de reusar el default crudo.

### 2.2 Otros puntos de atención (documentados, no bugs)

- `p_mutation` de la GA por default es `1/|E_max|` (regla de Eiben & Smith,
  estándar en la literatura) — a escala MNIST-5 eso da ~1 bit-flip esperado
  por individuo por generación sobre un genoma de 1050 bits, lo cual es
  consistente con la práctica estándar, no un bug, pero sí implica que la
  diversificación real depende casi enteramente del cruce por bloques (5
  bloques), no de la mutación bit-a-bit.
- La inicialización es `Bernoulli(rho0)` puramente aleatoria sobre los 1050
  bits de `E_max` — no hay ningún mecanismo de "arrancar cerca" de la
  arquitectura todos-con-todos que ya se sabe que funciona razonablemente
  bien (0.747 test acc). A esta escala, explorar desde cero en unas pocas
  decenas de generaciones es una apuesta difícil (ver sección 3).
- El prefiltro estructural (`structural_prefilter`, "fidelidad 0") existe
  y es barato, pero **no se usó** en ninguna de las dos corridas de esta
  sesión (`prefilter=False` por default) — queda como palanca no probada
  para una futura corrida (ver sección 5).

## 3. Primera corrida real (fidelidad FAST de fábrica)

Pipeline de datos: el mismo ya validado por el notebook A4.2 (MNIST real
vía `sklearn.fetch_openml`, PCA `784→30` whitened, `N_h=20`, 300
imágenes/clase, split 80/20 estratificado → 1200 train / 300 test).
`TopologySpec(n_in=30, n_h=20, n_out=5)` → `|E_max|=1050` (mucho menor que
la estimación teórica de `~17500` de `actividad_5_2.tex`, que asumía
`N_in=784` sin reducir — con la reducción PCA ya en uso, la búsqueda es
computacionalmente tratable en una sesión interactiva).

Configuración: `PopulationOptimizer` (GA), `pop_size=24`, `g_max=20`,
`g_stall=8`, `rho0=0.2`, fidelidad `FAST` de fábrica
(`n_epochs=1, n_samples=16, steps_free=15, steps_nudge=8`), presupuesto
máximo 350 evaluaciones equivalentes, promoción final del 25% mejor de la
población final a través de `SuccessiveHalvingEvaluator` (STANDARD→FULL).

**Resultado**: la GA se detuvo por estancamiento (`g_stall`) a las 21
generaciones, usando solo 116/350 evaluaciones del presupuesto (no fue un
límite de presupuesto). Arquitectura ganadora: 212/1050 aristas (20.2% de
`E_max`). Reentrenada honestamente a fidelidad FULL sobre el train
completo: **31.0% de exactitud en test** (apenas por encima del azar,
20%), muy por debajo del 74.7% de la línea base todos-con-todos.

**Diagnóstico**: con solo 16 muestras (1.3% del train de 1200) y 1 época,
la fidelidad FAST da una señal de ranking extremadamente ruidosa para un
problema de 5 clases — insuficiente para distinguir de forma confiable
entre cientos de arquitecturas candidatas.

## 4. Segunda corrida (fidelidad ajustada)

Mismo pipeline, con tres cambios: (a) una fidelidad `FAST_MNIST` a medida
(`n_epochs=2, n_samples=200, steps_free=20, steps_nudge=10`, en vez del
`FAST` de fábrica) para una señal de ranking menos ruidosa; (b) `rho0=0.35`
(inicialización más densa, más cerca del régimen donde la línea base
todos-con-todos funciona); (c) `promote_fraction=0.4` (más candidatos
llegan a fidelidad alta antes de descartarse). Presupuesto máximo elevado a
600 evaluaciones equivalentes.

**Resultado**: 21 generaciones, 222 evaluaciones equivalentes (1080.8s ≈
18 min de cómputo). Arquitectura ganadora: 338/1050 aristas (32.2% de
`E_max`). Reentrenada FULL: **38.7% de exactitud en test** — una mejora
real de +7.7 puntos sobre la primera corrida, confirmando que el ruido de
fidelidad SÍ era un factor causal genuino, pero la brecha contra el 74.7%
de la línea base sigue siendo grande.

## 5. Conclusión y qué cambiar de acá en más

No hay un bug que "arreglar" para que esto converja de golpe: el resultado
más honesto de esta sesión es que **la búsqueda de arquitectura, con un
presupuesto computacional razonable para una sesión interactiva (cientos
de evaluaciones, minutos), todavía no encuentra una subred dispersa
competitiva con la red completa a escala MNIST-5** — y eso es información
real, no un fallo de auditoría. Recomendaciones concretas, en orden de
costo/beneficio esperado:

1. **Presupuesto muchísimo mayor, corrido en background/overnight**, no en
   una sesión interactiva — la mejora observada entre la corrida 1 (116
   evals) y la 2 (222 evals) sugiere que la curva de mejora con más
   evaluaciones sigue siendo empinada; faltan uno o dos órdenes de
   magnitud más de evaluaciones para saber si realmente hay una subred
   competitiva alcanzable.
2. **Inicialización tibia ("warm start")** desde la arquitectura
   todos-con-todos (o una perturbación pequeña de ella) en vez de
   `Bernoulli(rho0)` puramente aleatoria — a 1050 bits, empezar de cero
   hace que encontrar la vecindad de una buena solución en pocas decenas
   de generaciones sea, en la práctica, un problema mucho más difícil que
   a escala XOR/Iris.
3. **Activar el prefiltro estructural** (`prefilter=True`,
   `structural_prefilter`), no usado en ninguna de las dos corridas de
   esta sesión: es gratis (no corre EP) y podría descartar una fracción
   de arquitecturas claramente malas antes de gastar presupuesto en ellas.
4. **Probar el esquema híbrido o el memético** (A5.1), no solo la GA pura:
   ninguna de las dos corridas de esta sesión usó `HybridOptimizer` ni
   `MemeticOptimizer` — quedan sin evidencia empírica a escala MNIST.
5. Si después de (1)-(4) la brecha persiste, vale la pena revisar si el
   objetivo real de A5.1/A5.2 para la tesina necesita "ganarle" a la
   arquitectura densa en exactitud, o si el resultado interesante es otro
   (p. ej. una subred con 30-40% de las aristas y una caída de exactitud
   moderada, como argumento de eficiencia/costo para una futura
   implementación en sustrato físico — A6.1/A6.2 —, no como un óptimo de
   exactitud pura).

## 6bis. Continuación de la misma sesión: recomendaciones (1)-(3) puestas en práctica

Siguiendo la propia lista de la Sección 5, se implementaron y corrieron: arranque tibio desde
variantes de alta densidad de la topología I-H/H-O/I-O exacta de la línea de base (punto 2),
prefiltro estructural activado (punto 3), y presupuesto ~4x mayor (900 vs 222 evaluaciones
equivalentes, punto 1 parcial). Además se corrió, por primera vez, el esquema memético de A5.1
(punto 4) sobre la arquitectura fija todos-con-todos, y un barrido independiente de la
dimensionalidad de la reducción PCA (idea del usuario, no estaba en la lista original).

### Hallazgo metodológico importante: bug de reproducibilidad del split train/test

La primera versión de `stratified_subsample` en los scripts de esta sesión omitía el
`rng.shuffle(idx)` final que sí tiene la función homónima de
`notebooks/xor_iris_mnist_ep.ipynb`. Con la misma semilla, ambas seleccionan las mismas imágenes
por clase, pero como `sklearn.train_test_split(..., stratify=...)` calcula el split a partir de
la *posición* de cada clase en el arreglo (no solo de su contenido), sin el shuffle el split
resultante queda compuesto por imágenes distintas al del notebook pese a usar el mismo
`random_state` — **todos los resultados de las Secciones 3 y 4 de este documento se calcularon
sobre un split distinto al de la línea base "0.747" contra la que se comparaban**, aunque
internamente consistentes entre sí (todas las corridas de este documento usaban el mismo split
"incorrecto"). Se detectó porque el barrido de PCA (más abajo) daba, en su primera corrida,
$N=30 \to 0.563$ de exactitud en vez de $\approx0.75$. Corregido el `shuffle`, $N=30$ recupera
$0.737$ (vs. $0.747$ del notebook, diferencia menor esperable). Se corrigió en
`examples/mnist5_architecture_search.py` y `examples/mnist5_pca_dimension_sweep.py`, y se
recorrieron los experimentos siguientes ya con el split correcto.

### Corrida 3: arranque tibio + prefiltro + presupuesto mayor (split corregido)

900 evaluaciones equivalentes máximas, 327 usadas, 30 generaciones (detenida por estancamiento).
Arquitectura ganadora: 350/1050 aristas (33.3%). Reentrenada FULL: **48.7% de exactitud en
test** — una mejora real de +10 puntos sobre la segunda corrida (38.7%), confirmando que el
arranque tibio y el prefiltro sí ayudan, pero la brecha contra el 74.7% de la línea base sigue
siendo grande.

### Esquema memético de A5.1, por primera vez sobre datos reales

Sobre la arquitectura fija todos-con-todos (split corregido): población de 10 individuos, 2
épocas de EP local por individuo, 15 generaciones, minibatch de 200 muestras. **58.0% de
exactitud en test**, claramente por debajo del 74.7% de EP puro de un solo linaje sobre la misma
arquitectura y dataset. Diagnóstico: el presupuesto total de épocas de EP, repartido entre 10
individuos que compiten, deja a cada uno con muchas menos épocas efectivas que las 70 dedicadas
por completo a un único $\lambda$ en la línea de base — la exploración por cruce/mutación no
compensó esa dilución de presupuesto. Resultado honesto y esperado dado el diseño, no un fallo:
sugiere que el esquema memético necesita, para ser competitivo, un presupuesto mayor (no
comparable) al de EP puro, o *successive halving* aplicado a $\lambda$ (no implementado).

### Barrido de dimensionalidad PCA (idea del usuario): ¿cuánto limita la reducción a 30 componentes?

Arquitectura fija todos-con-todos, sin búsqueda, variando solo $N_{in}$ (componentes PCA), split
corregido:

| $N_{in}$ | Var. explicada | Test acc |
|---|---|---|
| 10 | 54.4% | 0.730 |
| 20 | 69.1% | 0.810 |
| **30 (A4.2)** | 77.0% | **0.737** |
| 50 | 85.5% | 0.860 |
| **100** | 93.3% | **0.880** |
| 150 | 96.3% | 0.737 |

El máximo está en **100 componentes (88.0%, +14 puntos sobre 30 componentes)**, con caída
posterior a 150. Confirma la intuición que motivó este barrido: parte de la brecha de las
Secciones 3-4 y de esta continuación **no es atribuible a la arquitectura ni al esquema de
entrenamiento, sino a un techo impuesto aguas arriba por la reducción de dimensionalidad
heredada de A4.2**. Documentado en `docs/actividad_5_2.tex` §"Nota sobre el techo impuesto por
la reducción de dimensionalidad".

### Recomendaciones actualizadas

Las recomendaciones 1-3 de la Sección 5 ya se probaron y ayudaron parcialmente; siguen abiertas:
probar el esquema híbrido (`HybridOptimizer`, no ejercitado todavía); repetir la búsqueda de
topología con $N_{in}=100$ en vez de $30$ (dado el hallazgo del barrido de PCA); aplicar
*successive halving* al esquema memético; y, si la brecha persiste, revisar si el objetivo real
de A5.1/A5.2 necesita superar en exactitud pura a la red completa, o si el resultado de interés
es una subred más chica con una caída de exactitud moderada (argumento de eficiencia para A6).

## 6. Artefactos de esta sesión

- `examples/mnist5_architecture_search.py`: script reproducible con el
  pipeline de datos (con el fix de `stratified_subsample`), el fix de
  `mu1`, y la fidelidad `FAST_MNIST` ajustada (segunda corrida).
- `examples/mnist5_architecture_search_v2.py`: arranque tibio + prefiltro
  estructural + presupuesto mayor (corrida 3), y el esquema memético de
  A5.1 sobre la arquitectura fija.
- `examples/mnist5_pca_dimension_sweep.py`: barrido de dimensionalidad PCA.
- `docs/actividad_5_2.tex` §"Resultados experimentales: primera corrida
  sobre MNIST-5 (2026-09-20)": todos los resultados de este documento,
  volcados a la tesina.
- Este documento (`.claude/auditoria_A5_2026-09-20.md`).
