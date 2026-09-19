# Estado del proyecto y cronograma final (2 semanas)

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
