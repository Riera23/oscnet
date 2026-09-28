# Estado del proyecto y cronograma final (2 semanas)

> **Actualización 2026-09-20** (ver `## 4. Actualización 2026-09-20` al final
> del documento para el detalle): el riesgo de control de versiones de la
> Sección 1.2 quedó **resuelto** (todo commiteado, `git status` limpio desde
> el inicio de esta sesión). Se cerró además el hallazgo crítico de A2.1/A2.2
> (integrador propio de `general_ep.py`), se escribieron
> `docs/actividad_2_1.tex`/`actividad_2_2.tex` (faltaban por completo), se
> hizo la primera corrida real de A5.1/A5.2 sobre MNIST-5 (nunca se había
> corrido), y se agregó `docs/justificacion_ep_vs_bp.tex`. El resto de esta
> sección (1-3) es el relevamiento original del 2026-09-14 y se mantiene sin
> tocar como referencia histórica; la lista vigente de pendientes está en la
> Sección 4.

Fecha de este relevamiento: 2026-09-14. Cubre el estado de `oscnet` tras la auditoría teórica completa (A1.1-A6.1, `auditoria_teorica.md`) y un inventario exhaustivo del código, tests, notebooks y control de versiones.

---

## 1. Dónde estamos

### 1.1 Cobertura por actividad (informe.tex, OE1-OE6, A1.1-A8.2)

| Actividad | Documento teórico | Código/tests/notebook | Estado |
|---|---|---|---|
| A1.1 Kuramoto/extensiones | ✅ auditado y corregido | ✅ `core/models.py` | **Completo** |
| A1.2 Equilibrium Propagation | ✅ auditado y corregido | ✅ `experiments/xor_ep.py`, `general_ep.py` | **Completo** |
| A2.1 Solver ODE | — (no tiene .tex propio en el informe) | ✅ `core/integrators.py`, `step_analysis.py`, `benchmarks/`, `report/INFORME_TECNICO.md` | **Completo** |
| A2.2 Entorno de simulación | — | ✅ `core/network.py`, `observables/`, paquete completo | **Completo** |
| A3.1 XOR | ✅ auditado y corregido | ✅ `experiments/xor_ep.py`, notebook §1 | **Completo** |
| A3.2 Catálogo de arquitecturas | ✅ auditado y corregido | ✅ reutilizado en `general_ep.py` | **Completo** |
| A3.3 EP formal sobre $(\mathbb{S}^1)^N$ | ✅ auditado y corregido | — (sin script dedicado, es desarrollo teórico) | **Completo** (teórico) |
| A4.1 Iris multiclase | ✅ auditado y corregido | ✅ `general_ep.py`, notebook §2, `optimization/evaluation.py` | **Completo** |
| A4.2 MNIST exploratorio | ✅ auditado y corregido | ✅ notebook §3-4 (5 y 10 clases, con ablación) | **Completo** |
| A5.1 Optimización por gradiente/memético | ✅ auditado y corregido | ✅ `optimization/memetic.py` + tests | **Completo, pero SIN COMMITEAR** |
| A5.2 Metaheurísticas de topología | ✅ auditado y corregido | ✅ `optimization/{topology,evaluation,genetic,trajectory,hybrid}.py` + 10+ tests | **Completo** (commiteado, con cambios post-commit sin commitear) |
| A6.1 Selección de sustrato físico | ✅ auditado y corregido | ✅ `substrates/{cmos_relaxation,memristor,mapping,noise,io_params}.py` | **Completo, pero SIN COMMITEAR** |
| A6.2 Réplica experimental en sustrato | ⚠️ **existe (`actividad_6_2.tex`, 520 líneas) pero NO fue parte de la auditoría** (el pedido original cubría hasta A6.1) | ✅ `examples/substrate_cmos_relaxation_experiment.py`, tests de sustrato | **Implementado, documento sin auditar, sin commitear** |
| A7.1 Comparación cuantitativa sim-vs-hardware + validación con especialistas | ❌ nada | ❌ nada | **No iniciado** |
| A8.1 Redacción de la tesina final | ❌ solo existe `informe.tex` (plan) e `INFORME_TECNICO.md` (nota técnica parcial de A2.1) — ninguno es la tesina | ❌ | **No iniciado** |
| A8.2 Difusión/publicación | ❌ nada | ❌ nada | **No iniciado** |

### 1.2 Riesgo crítico: control de versiones

- El repositorio tiene solo **4 commits** en total (5-ago, y tres concentrados el 4-8 sept), y la rama `main` local está **1 commit adelante de `origin/main`, sin pushear**.
- **Todo lo implementado para A5.1 (memético), A6.1/A6.2 (sustratos físicos), la extensión de topología en capas, y varios tests asociados están en el árbol de trabajo pero jamás fueron commiteados** (aparecen como `??` en `git status`). Si se pierde el directorio de trabajo local antes de commitear, se pierde ese trabajo completo.
- Además, `docs/actividad_1_1.tex` a `actividad_4_2.tex` y `auditoria_teorica.md` están modificados sin commitear (las correcciones de esta sesión), junto con cambios en `notebooks/xor_iris_mnist_ep.ipynb` y varios módulos de `optimization/`.

**Esto es la tarea de mayor prioridad y menor costo de todo el cronograma: hacer commit y push de todo lo pendiente antes de seguir avanzando.**

### 1.3 Estado de la documentación teórica

Los 10 archivos `actividad_1_1.tex` a `actividad_6_1.tex` fueron auditados exhaustivamente (64 hallazgos originales + ~30 en una segunda ronda de verificación), y **todos los hallazgos críticos y no críticos quedaron corregidos** (ver `docs/auditoria_teorica.md`). Queda pendiente:
- Verificar que los 10 archivos compilen realmente en LaTeX (no se hizo una compilación real durante la auditoría, solo verificación de balance de entornos `\begin`/`\end`).
- **Auditar `actividad_6_2.tex`**, que no estuvo en el alcance original de la auditoría.

---

## 2. Qué falta (lista de tareas, sin fechas)

1. **Higiene de repositorio**: commitear y pushear todo el trabajo pendiente (A5.1, A6.1, A6.2, topología en capas, correcciones de auditoría).
2. **Compilación real** de los 10 (11, con A6.2) documentos `.tex` en LaTeX, para detectar errores de sintaxis introducidos por las ediciones de texto libre de la auditoría.
3. **Auditoría de `actividad_6_2.tex`** con el mismo rigor que el resto (no se hizo hasta ahora).
4. **A7.1 — Comparación cuantitativa simulado-vs-hardware**: ya existe la base de datos experimental parcial (tests de sustrato, `substrate_cmos_relaxation_experiment.py`), pero falta el documento de análisis comparativo formal (energía, latencia, robustez al ruido, exactitud) y, según el informe original, una instancia de validación con especialistas (esto depende de terceros — el codirector/Instituto Balseiro —, es la tarea de mayor riesgo de cronograma por no estar bajo control directo).
5. **A8.1 — Redacción de la tesina final**: integrar todo el material ya existente (A1.1-A7.1, resultados de notebooks/benchmarks, la comparación oscilador-vs-red-neuronal-convencional que pide el objetivo general) en un documento único de tesina, con estructura de tesis (introducción, marco teórico, metodología, resultados, discusión, conclusiones). Es, por lejos, la tarea de mayor volumen del cronograma.
6. **Presentaciones**: al menos dos son previsibles — (a) una presentación de avance/defensa interna para el director/codirector, y (b) una presentación de defensa final de la tesina. Ninguna existe todavía.
7. **A8.2 — Difusión/publicación** (opcional/de menor prioridad dado el plazo): más allá del alcance realista de 2 semanas salvo que se trate de una difusión mínima (p.ej. subir el repositorio a un estado público, un README ejecutivo). Se incluye en el cronograma solo como tarea de cierre de bajo costo, no como publicación formal.

---

## 3. Cronograma de 2 semanas (14 días, desde 2026-09-14)

Supuestos explícitos: (a) se prioriza tener una tesina completa y defendible por sobre la difusión externa; (b) la validación con especialistas de A7.1 depende de agenda de terceros y se agenda temprano para no bloquear el resto; (c) no se plantean tareas nuevas de investigación (todo el desarrollo teórico y de código ya existe) — el cronograma es de **integración, redacción y cierre**, no de investigación nueva.

### Semana 1 — Consolidación técnica + arranque de la tesina

| Día | Fecha | Tareas |
|---|---|---|
| **1** | Lun 14/09 | Commit + push de todo lo pendiente (repo). Compilación real de los 11 `.tex` en LaTeX; corregir errores de sintaxis si aparecen. Auditoría rápida de `actividad_6_2.tex` (mismo formato que el resto). **Contactar al codirector/Instituto Balseiro para agendar la validación con especialistas de A7.1 dentro de esta ventana de 2 semanas** (bloqueante externo, agendar ya). |
| **2** | Mar 15/09 | Ejecutar/organizar los resultados de A6.2 (réplica experimental en sustrato) que falten para tener el set de datos completo: energía, latencia, robustez al ruido, exactitud, comparando simulación vs. sustrato CMOS/RC. |
| **3** | Mié 16/09 | Redactar el análisis comparativo de A7.1 (documento nuevo, p.ej. `docs/actividad_7_1.tex`) a partir de los datos del día 2 y de los benchmarks ya existentes (`report/INFORME_TECNICO.md`, `benchmarks/`). |
| **4** | Jue 17/09 | Definir el índice/esqueleto completo de la tesina (A8.1): capítulos, mapeo explícito de qué contenido de cada actividad va en qué capítulo. Redactar Introducción y Motivación (reutilizando y expandiendo `informe.tex`). |
| **5** | Vie 18/09 | Redactar el capítulo de Marco Teórico completo, integrando A1.1, A1.2, A3.1-A3.3 (ya corregidos y listos para reutilizar casi verbatim, dado que la auditoría ya garantizó su rigor). |
| **6** | Sáb 19/09 | Redactar el capítulo de Metodología: A2.1/A2.2 (solver, entorno de simulación), A3.2 (arquitecturas), A5.1/A5.2 (optimización), A6.1 (selección de sustrato). |
| **7** | Dom 20/09 | Día de buffer/revisión. Si no hizo falta como buffer: avanzar en el capítulo de Resultados (XOR, Iris — A3.1/A4.1). |

### Semana 2 — Resultados, presentaciones y cierre

| Día | Fecha | Tareas |
|---|---|---|
| **8** | Lun 21/09 | Capítulo de Resultados: MNIST (A4.2) y comparación de metaheurísticas/optimización (A5.1/A5.2), con las figuras ya generadas en el notebook y en `examples/`. |
| **9** | Mar 22/09 | Capítulo de Resultados: implementación física (A6.1/A6.2) y comparación cuantitativa simulado-vs-hardware (A7.1) — si la validación con especialistas agendada el día 1 ya ocurrió, incorporar sus observaciones aquí; si no, dejar marcada la sección para actualizar. |
| **10** | Mié 23/09 | Capítulo de Discusión y Conclusiones: síntesis crítica oscilador-vs-red-neuronal-convencional (objetivo general del informe), limitaciones honestas (muchas ya identificadas explícitamente en la propia auditoría teórica: alcance del teorema de imposibilidad, límites de la Master Stability Function, etc.), trabajo futuro. |
| **11** | Jue 24/09 | Primera revisión integral de la tesina completa (coherencia entre capítulos, formato, bibliografía unificada). Empezar el armado de la presentación de defensa (estructura y slides principales). |
| **12** | Vie 25/09 | Terminar la presentación de defensa (slides, figuras reutilizadas de la tesina, guion de exposición). Si corresponde una presentación de avance separada para el director/codirector, prepararla también (puede ser una versión reducida de la misma). |
| **13** | Sáb 26/09 | Revisión final de la tesina completa (ortografía, referencias cruzadas, consistencia de notación entre capítulos — reutilizar los criterios de la auditoría teórica). Ensayo de la presentación. |
| **14** | Dom 27/09 | Buffer final / cierre: incorporar correcciones de última hora, commit+push final, y tarea de difusión mínima de A8.2 si el tiempo lo permite (p.ej. dejar el repositorio en estado presentable con un README ejecutivo actualizado). |

### Notas sobre el cronograma

- **El cuello de botella real no es de redacción sino de contenido faltante en A7.1**: si la validación con especialistas (agendada el día 1) no puede concretarse dentro de la ventana de 2 semanas por disponibilidad de terceros, esa sub-tarea de A7.1 debe marcarse explícitamente como pendiente en la tesina (sección "validación externa: en curso") en vez de bloquear el resto del cronograma.
- Los días 6-7 y 13-14 son los únicos con margen de buffer explícito; si algún capítulo de redacción se atrasa, absorberlo ahí antes que recortar la revisión final.
- Este cronograma asume dedicación completa (jornada de tesina) los 14 días, incluidos fines de semana; si la dedicación real es parcial, el cronograma debe re-escalarse proporcionalmente (por ejemplo, a 3-4 semanas con jornadas parciales) — avisar si ese es el caso para replanificar con esa restricción explícita.

---

## 4. Actualización 2026-09-20: qué falta para cerrar el proyecto (más allá de la implementación física real en el sustrato)

Relevamiento hecho a pedido explícito del usuario, después de una sesión que
cerró varios de los puntos que el cronograma del 2026-09-14 dejaba abiertos.
Excluye deliberadamente "construir/probar el sustrato físico real" (A6.2 en
su sentido experimental, A7.1's validación con especialistas) por pedido
explícito — eso es un esfuerzo aparte, con dependencias externas, no algo
que se resuelva en el código o los documentos de este repositorio.

### 4.1 Resuelto en esta sesión (2026-09-20)

- **Control de versiones**: el riesgo crítico de la Sección 1.2 (trabajo sin
  commitear) ya no existe -- `git status` estaba limpio al empezar esta
  sesión, y el commit `74c8748` ya integra A5.1/A5.2/A6.1/A6.2.
- **Hallazgo crítico de A2.1/A2.2** (integrador RK4 propio e independiente
  de `general_ep.py`): se extrajo un primitivo compartido
  (`core.integrators.rk4_step`), se refactorizaron `step_analysis.py`,
  `general_ep.py` y `xor_ep.py` para usarlo, y se agregó una prueba formal
  (`tests/test_general_ep_core_equivalence.py`) de que la física de
  `general_ep.py` siempre coincidió con la convención de `KuramotoModel`
  corregida -- no había bug de convención, solo duplicación de código, ya
  resuelta. 169 tests pasan.
- **`docs/actividad_2_1.tex` y `actividad_2_2.tex`**: no existían (el único
  hueco documental entre las actividades "completas"); se escribieron esta
  sesión, con estilo y estructura consistentes con el resto de `docs/`.
- **`pyproject.toml`/`README.md`**: cotas de versión, extra `notebook`
  (scikit-learn/jupyter), metadata, y corrección del texto sobre la
  convención de `K_ij` (README tenía la fórmula vieja de `K_c` y afirmaba
  la normalización 1/N que ya no existe).
- **Ejemplos usando la librería en vez de reimplementar**: los tres
  ejemplos que no dependían de `general_ep` ya usaban bien la librería;
  `examples/topology_search_validation.py` y
  `examples/substrate_cmos_relaxation_experiment.py` se verificaron
  funcionando después del refactor del integrador.
- **Ejemplo Backprop vs Equilibrium Propagation** (`examples/bp_vs_ep_xor.py`):
  MLP clásico (BP manual en NumPy) vs red de osciladores (EP vía
  `oscnet.experiments.general_ep`), misma arquitectura y mismos 17
  parámetros entrenables, ambos llegan a exactitud 1.00 en XOR.
- **`docs/justificacion_ep_vs_bp.tex`**: la justificación de fondo (no
  superficial) de por qué la tesina usa EP y no BP, apoyada en el teorema
  ya demostrado en `actividad_3_3.tex` más el argumento estructural
  (transporte de pesos, señal de error global) de por qué BP no es
  físicamente realizable en los sustratos de A6.1/A6.2 mientras que EP sí,
  con la evidencia empírica del punto anterior y sus limitaciones
  explícitas.
- **Primera corrida real de A5.1/A5.2 sobre MNIST-5** (nunca se había hecho):
  ver `.claude/auditoria_A5_2026-09-20.md` y
  `examples/mnist5_architecture_search.py`. Resultado honesto: 38.7% de
  exactitud en test con 32% de las aristas (mejoró desde 31% ajustando la
  fidelidad de evaluación), todavía lejos del 74.7% de la red completa.
  Diagnóstico y próximos pasos concretos documentados, no es un resultado
  cerrado.

### 4.2 Pendiente, con acción concreta posible en este repositorio

1. **Revisar y aprobar** `docs/actividad_2_1.tex`, `actividad_2_2.tex` y
   `docs/justificacion_ep_vs_bp.tex` (recién escritos, sin compilar en
   LaTeX real -- ver punto 2).
2. **Compilación real en LaTeX** de los ahora 13 documentos `.tex` de
   `docs/` (los 11 de la Sección 1.3 + los 2 nuevos de A2.1/A2.2): sigue
   sin hacerse (esta máquina tampoco tiene `pdflatex` instalado). Todo lo
   verificado hasta ahora es balance de `\begin`/`\end` y de llaves, no
   una compilación real -- puede haber errores de sintaxis no detectados.
3. **Auditar `actividad_6_2.tex`** con el mismo rigor que el resto (sigue
   sin auditarse, ver Sección 1.3).
4. **A5.1/A5.2, continuar la búsqueda de arquitectura**: la corrida de
   esta sesión es un primer punto de datos honesto, no un resultado
   cerrado. Los próximos pasos concretos (presupuesto mucho mayor corrido
   en background, inicialización tibia desde la red todos-con-todos,
   activar el prefiltro estructural, probar el esquema híbrido/memético)
   están en `.claude/auditoria_A5_2026-09-20.md` Sección 5. Recién después
   de esto tiene sentido escribir el capítulo de resultados de A5.1/A5.2
   que el cronograma original ubicaba en el Día 8.
5. **A7.1, la parte de análisis de datos ya existentes** (no la validación
   con especialistas, que depende de terceros): redactar el documento
   comparativo simulado-vs-sustrato a partir de lo que ya existe
   (`tests/test_substrate_*.py`,
   `examples/substrate_cmos_relaxation_experiment.py`,
   `report/INFORME_TECNICO.md`) es una tarea de escritura/análisis que sí
   se puede avanzar en este repositorio, independientemente de si la
   validación externa con especialistas ya se agendó o no.

### 4.3 Fuera del alcance de este repositorio (depende de terceros o es tarea del usuario)

- **A7.1, validación con especialistas** (Instituto Balseiro/codirector):
  depende de la agenda de terceros, no es algo que se resuelva con código
  o documentos.
- **A8.1, redacción de la tesina final**: el usuario ya indicó que la está
  escribiendo en paralelo fuera de estas sesiones.
- **Presentaciones** (avance interna y defensa final): el usuario ya
  indicó que las está preparando en paralelo fuera de estas sesiones.
- **A8.2, difusión/publicación**: de menor prioridad, no depende de nada
  de lo de arriba.
- **Implementación física real en el sustrato** (A6.2 en su sentido
  experimental): excluida explícitamente de este relevamiento por pedido
  del usuario.
