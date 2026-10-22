# Objetivo de aporte científico (más allá de la recopilación) — 2026-10-17

Definido explícitamente para no quedar en una recopilación de técnicas
existentes, con miras a un paper posterior. Decidido junto con el usuario
tras el diagnóstico de `.claude/auditoria_unificado_2026-10-17.md`.

## Lo que ya tenemos y no es aporte por sí solo

La librería `oscnet` consolidada (integrador único, clamped units, EP
dentro del núcleo, esquema de búsqueda unificado) es **infraestructura**,
no el aporte científico en sí. Permite hacer ciencia; no es la ciencia.

## Objetivo alcanzable (núcleo del aporte, 2 semanas)

**Título de trabajo**: *"Trainable sparsity in Equilibrium-Propagation-trained
Kuramoto oscillator networks: a Pareto characterization and why naive
weight-space proxies fail to find it."*

Dos hallazgos ya obtenidos que son el punto de partida:

1. **Caracterización empírica de la frontera de Pareto densidad-vs-accuracy**:
   en MNIST-5, 45% de densidad alcanza 70.7% de exactitud (vs. 73.7-75.3%
   denso) — a solo 3-4.6 puntos con menos de la mitad de las conexiones
   (`.claude/auditoria_unificado_2026-10-17.md`).
2. **Hallazgo metodológico negativo, cuantificado**: un proxy barato de
   calidad de arquitectura (recocido simulado directo sobre los pesos
   continuos, sin entrenar por EP) tiene correlación de Spearman ≈ 0.004
   (p=0.988) con la exactitud real bajo EP completo — estadísticamente
   indistinguible de ruido — mientras que la densidad sola correlaciona a
   0.714 (p=0.004). Esto es una lección metodológica transferible a
   cualquier búsqueda de arquitectura en sistemas de aprendizaje basados en
   energía, no específica de este proyecto.

**Qué falta para que esto sea un aporte sólido, no un punto suelto**:

- Repetir el barrido de densidad en **al menos 2-3 problemas de distinta
  complejidad** (XOR, Iris, MNIST-5), con **varias semillas por punto**
  (no una corrida única), para tener barras de error reales.
- Responder explícitamente: ¿el punto de quiebre de densidad (dónde
  empieza a caer la exactitud) escala con la complejidad del problema
  (número de clases, dimensionalidad de entrada)?
- Dejar asentado con evidencia que el proxy de pesos no sirve como
  heurística barata, y evaluar si **alguna otra señal barata sí
  correlaciona** (candidato natural: el margen espectral nominal de
  `structural_prefilter`, ya implementado) — convertiría el hallazgo
  negativo en uno constructivo (una heurística barata que sí funciona).

## Objetivo ambicioso (extensión, si el tiempo alcanza)

Agregar el eje de modelo físico: **¿Sakaguchi-Kuramoto (alpha≠0) entrena
mejor, peor o igual que Kuramoto puro bajo EP, para la misma arquitectura?**
Barato de responder (`KuramotoModel(alpha=...)` ya soporta esto, `general_ep`
ya acepta `model=` intercambiable desde la Sección 2 de la consolidación) y
nadie lo corrió todavía. Si el resultado no es trivial, suma un segundo eje
real al aporte: no solo "cuánto se puede podar", sino "qué tan sensible es
el resultado al modelo físico de oscilador elegido".

## Simulación física: sustrato RLC (decidido 2026-10-17)

Sustrato elegido: red de osciladores RLC activos (tanque LC + resistencia
negativa tipo van der Pol, autosostenidos), acoplados resistivamente (o
reactivamente para el eje Sakaguchi). Derivación: circuito → Stuart-Landau
(promediado/escalas múltiples) → límite Kuramoto puro (relajación rápida de
amplitud, `lambda` grande) — **se trabaja en Kuramoto, no Stuart-Landau**,
para que la comparación con Sakaguchi-Kuramoto sea directa (ambos son
`KuramotoModel(alpha=...)`, ya soportado por `general_ep` desde la
consolidación, sin generalizar nada nuevo). El ángulo de fase de la
impedancia de acoplamiento (resistiva=0, reactiva≠0) da origen físico a
`alpha`.

Notebook (`notebooks/sustrato_rlc_kuramoto.ipynb`, **completa, 19 celdas, 0 errores**):
1. Sistema físico (RLC activo tipo van der Pol). ✅
2. Ecuaciones (derivación circuito → Stuart-Landau → Kuramoto, `alpha` = ángulo de la impedancia de acoplamiento). ✅
3. Componentes (osciladores, pesos=conductancias, clamped=injection locking, tierra, entrenamiento=EP sin modificar). ✅
4. XOR (100%, 10 semillas) → las 16 funciones booleanas (16/16 al 100%) → Iris (train 0.893/test 0.868, coincide con el histórico), vía `general_ep`+`KuramotoModel`. ✅
5. Sensibilidad a dispersión de frecuencia natural: meseta de robustez hasta σ≈0.4, degrada en σ=0.8 — hallazgo genuino, verificado que no es un bug (confirmado con un caso de omega grande que sí cambia el entrenamiento). ✅
6. Por qué funciona: verificado directamente que `dE/dt≤0` durante toda la relajación libre (no solo citado). Por qué Sakaguchi se degrada: `KuramotoModel.energy()` devuelve `None` para `alpha≠0` — se pierde la estructura de gradiente-flujo de la que depende la justificación de EP; la degradación empírica es consistente con este argumento teórico. ✅
7. Comparación Sakaguchi-Kuramoto, 20 semillas por `alpha` (0.0 a 1.0): accuracy media y fracción al 100% caen con `alpha` creciente (no perfectamente monótono: repunte parcial y comportamiento bimodal en `alpha=1.0`), consistente con el argumento teórico del punto 6. ✅

**Hueco real encontrado y corregido en el camino**: `general_ep.train_epoch`/`evaluate` no propagaban `model=`/`omega_h`/`omega_o` (solo llegaban a `rhs`/`relax`) — corregido, con tests de regresión (`tests/test_general_ep_extension.py`), 202/202 tests pasan.

**Entregable adicional — hecho**: `docs/propuesta_sustrato_rlc.tex`, dirigido
a los experimentalistas (no a la tesina), con la derivación completa, los
resultados de simulación (figuras y tabla reales, generadas desde los datos
de la notebook: `docs/figuras_rlc/sensibilidad_omega.png`,
`docs/figuras_rlc/sakaguchi_sweep.png`) y un plan de banco incremental de 6
pasos (oscilador aislado → dos osciladores acoplados → red XOR con pesos
fijos → red XOR entrenada en banco → barrido de desajuste de frecuencia →
acoplamiento reactivo/Sakaguchi). Sintaxis verificada (entornos y llaves
balanceados); no se pudo compilar en esta máquina (no hay `pdflatex`
instalado) — pendiente de primer compile en Overleaf.

**Actualizado 2026-10-18** tras una segunda corrida del usuario en la
notebook (rangos más amplios: `sigma_omega` hasta 10, `alpha` con 300
épocas) — `.tex` actualizado con los números nuevos. De paso se aclaró por
qué `sigma_omega=0`/`alpha=0` no dan 100% de exactitud en esas secciones
aunque la Sección 4 sí llega al 100%: la Sección 4 reporta el mejor de 10
semillas (la pregunta ahí es "¿se puede resolver?"), mientras que las
secciones de sensibilidad/Sakaguchi reportan la media y la fracción al 100%
sobre *toda* la población de semillas sin quedarse con la mejor (la
pregunta ahí es "¿cómo cambia el comportamiento típico?") — no es una
inconsistencia, son preguntas distintas. Aclaración agregada explícitamente
en el `.tex` para que no quede ambigua para los experimentalistas.

**Actualizado 2026-10-18 (corrección de arquitectura y reinterpretación)**: la
notebook usaba `n_h=4` en las Secciones 4/6/8 por error — la arquitectura
canónica del proyecto es `n_h=1` (dos entradas, una oculta, una salida).
Corregido. Con `n_h=1`, el primer intento (mismos hiperparámetros que antes)
dio resultados pobres: best-of-10 de XOR solo llegó a 0.75, no 1.0.
Diagnosticado: no es un bug, es el paisaje de mínimos locales ya documentado
en `tests/test_substrate_ep_training.py` para esta arquitectura mínima bajo
codificación antipodal (solo ~1/30 semillas sueltas alcanza el óptimo
global; el resto cae en mínimos discretos de exactitud 0.25/0.5/0.75).
Arreglado subiendo semillas (10→40 para el best-of de XOR, 20→30 para los
barridos) y usando `beta=0.35` en vez de 0.3 (valor ya validado en los tests
de A6.2) — con eso, XOR y las 16 funciones booleanas vuelven a resolverse al
100%.

Las Secciones 6 (dispersión de frecuencia) y 8 (Sakaguchi) usaban
`frac_100%` como métrica, que con esta arquitectura es ruido puro (tasa base
~3%, independiente de `sigma_omega`/`alpha`) — se reemplazó por
media+desviación estándar y un conteo de en qué mínimo local discreto cae
cada semilla. Con esa métrica corregida, ambas secciones cambian de
narrativa respecto a la primera corrida:

- **Dispersión de frecuencia**: la exactitud media \emph{sube} con
  `sigma_omega` (0.658→0.750) porque la dispersión saca a la población del
  peor mínimo local (0.5) y la concentra en el intermedio (0.75) — no porque
  mejore el acceso al óptimo global, que sigue siendo raro e insensible a
  `sigma_omega`. Es el hallazgo opuesto al de la corrida anterior
  ("tolera hasta un punto y después degrada").
- **Sakaguchi**: con 30 semillas por `alpha`, la exactitud media queda
  esencialmente plana (0.72-0.73 para `alpha>0`), sin la caída monótona que
  se veía antes con menos semillas. No contradice el argumento teórico (la
  estructura de gradiente sí desaparece para `alpha≠0`), pero esa pérdida de
  estructura no se traduce, con esta arquitectura y tamaño de muestra, en
  una caída de exactitud medible.

`docs/propuesta_sustrato_rlc.tex` y las dos figuras (`sensibilidad_omega.png`,
`sakaguchi_sweep.png`) actualizados con esta reinterpretación.

**Actualizado 2026-10-22**: se cerró la pregunta que había quedado abierta
sobre Sakaguchi con la arquitectura mínima (`n_h=1`), donde no se veía
caída de exactitud con `alpha` creciente porque el paisaje degenerado de
esa arquitectura dominaba la señal. Se repitió el barrido con `n_h=3`
(mismo protocolo, hiperparámetros ya validados para esa arquitectura, 30
semillas por valor de `alpha`): la tasa base de éxito sube de ~3% a ~27% en
`alpha=0`, y con ese margen sí aparece una caída monótona clara de la
fracción que llega al óptimo global (0,267 → 0 entre `alpha=0` y
`alpha=0,4-0,6`). Confirma que la pérdida de estructura de gradiente para
`alpha≠0` tiene un costo medible en la tasa de éxito del entrenamiento — la
ausencia de efecto con `n_h=1` era una limitación de esa arquitectura
específica, no una refutación del argumento teórico. Resultado documentado
en `docs/propuesta_sustrato_rlc.tex` (nueva Figura `sakaguchi_sweep_nh3.png`)
y en `notebooks/sustrato_rlc_kuramoto.ipynb` (apéndice nuevo).

## Explícitamente fuera de este objetivo

La implementación física real en sustrato (A6.2 en sentido experimental)
queda fuera de alcance de las próximas 2 semanas, por pedido explícito del
usuario — se aborda con simulación (ver `docs/simulacion_fisica_rlc.md`,
en progreso), no con hardware real, en esta etapa.
