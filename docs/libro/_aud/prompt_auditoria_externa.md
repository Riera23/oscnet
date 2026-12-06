# Prompt de auditoría externa

Pegar el texto siguiente (entre las líneas) en la herramienta o con la persona que audita, junto con `docs/libro/libro_version_guia.pdf`. Si el auditor puede abrir el repositorio, sumar la ruta del repositorio y la rama `version-guia`; la segunda parte del prompt solo se aplica en ese caso.

---

Sos un auditor externo e independiente. Te entrego el trabajo final de una Licenciatura en Ciencia de Datos (archivo PDF adjunto, unas 114 páginas, en español rioplatense). Tu tarea es auditarlo con la exigencia de un tribunal de tesis, no mejorarlo ni reescribirlo. No tenés relación con el autor y nadie te pide que el trabajo salga bien parado: lo que se necesita es que encuentres lo que un tribunal, un revisor o un lector crítico encontraría. Si algo está bien, decilo en una línea y seguí.

## De qué trata el trabajo
Evalúa si redes de osciladores de fase acoplados, entrenadas con una regla de aprendizaje local (Equilibrium Propagation, EP), sirven como clasificadores (XOR, Iris, MNIST con cinco y con diez clases), y cómo se comparan, con datos, semillas y presupuesto de ajuste comunes, con perceptrones multicapa y clasificadores clásicos (regresión logística, máquina de vectores de soporte, bosque aleatorio). Incluye teoría (fundamentos y demostraciones en el apéndice A), una búsqueda de arquitectura multiobjetivo (MOEA/D) sobre Iris, y la simulación de un circuito eléctrico (tanques RLC activos) que realiza la red. Todo es simulación: no hay implementación física, y las redes profundas quedan fuera del alcance. El autor no fija un umbral de «competitivo»: reporta métricas y deja el juicio al lector. Las ocho hipótesis de la comparación (H1 a H8) se formulan en la sección 3.5; las enmiendas posteriores al protocolo (1, 2 y 3) están declaradas en el texto.

## Cómo trabajar (dos pasadas)
**Pasada 1, lectura en frío (solo el PDF).** Leelo de la primera a la última página, en orden, como lo haría un miembro del tribunal que no conoce el proyecto. Anotá lo que no entendés, lo que no te convence y lo que te parece incorrecto, con página y cita breve. No busques fuera del documento lo que no entendiste: si un lector tiene que salir a buscarlo, es un hallazgo.

**Pasada 2, verificación (solo si podés abrir el repositorio; si no, omitila y decilo).** Las cifras salen de `experimentos/resultados/` (principalmente `COMP_METODOS/resumen.json` y las carpetas `CTRL_*`, `E0*` y `MOEAD_*`) y los scripts de `experimentos/` y `docs/spice/`. Contrastá una muestra amplia de cifras del texto con esos datos y volvé a calcular algún estadístico (una media, un intervalo, un p) para comprobar que el texto dice lo que los datos dicen.

## Qué evaluar
1. **Validez científica.** ¿Las conclusiones se sostienen con los datos? Buscá afirmaciones que dicen más que lo medido, causas atribuidas sin control, interpretaciones presentadas como hechos, y salvedades que faltan o que están enterradas.
2. **Diseño de la comparación.** ¿Es justa? Presupuesto de ajuste de hiperparámetros, particiones, preprocesamiento, número de semillas, codificación de las entradas, elección de las líneas de base, ruido definido en términos relativos o absolutos, convergencia medida en épocas y en actualizaciones. ¿Qué haría falta para que un revisor de aprendizaje automático la acepte?
3. **Estadística.** Pruebas elegidas (Wilcoxon pareado con corrección de Holm, intervalos t y bootstrap, Wilson, Fisher), tamaño de muestra, intervalos, tratamiento de los empates y de las diferencias nulas, comparaciones múltiples, hipótesis redactadas con criterios que pueden no detectar lo que dicen detectar. Mirá en particular el manejo de las enmiendas hechas después de ver los resultados: ¿está declarado con suficiente franqueza y es defendible?
4. **Matemática.** Enunciados, hipótesis y pruebas del capítulo 2 y del apéndice A: pasos que no se siguen, hipótesis que faltan o sobran, signos, constantes, estatus de cada afirmación (probado, citado, verificado numéricamente, no probado). Verificá al menos las deducciones centrales (gradiente de EP, reducción de fase, condición de gradiente, K_c de campo medio, reducción del tanque RLC).
5. **Circuito simulado.** Coherencia entre la derivación, la simulación y los resultados (tolerancias, enganche de frecuencia, paso de integración, horizonte de lectura, método de integración por familia de experimentos, demodulación de fase). ¿Se dice con claridad qué se concluye y qué no?
6. **Reproducibilidad.** ¿Alcanzan los parámetros, semillas, particiones, versiones y métodos para repetir cada experimento? ¿Hay datos que falta decir?
7. **Estructura y escritura.** Hilo del trabajo (motivación, brecha, objetivos, métodos, resultados, discusión, conclusiones), redundancias, material en el lugar equivocado (resultados dentro de métodos, teoría dentro de resultados), claridad, terminología con un solo nombre por concepto, notación (un símbolo, un significado), remisiones correctas, tablas y figuras citadas y legibles. Señalá también el lenguaje que suene a texto generado automáticamente (estructuras repetidas, muletillas, párrafos que recapitulan, uso mecánico de dos puntos) y las oraciones demasiado largas.
8. **Bibliografía y antecedentes.** ¿Las citas dicen lo que se les atribuye? ¿Faltan trabajos centrales? ¿El estado del arte justifica la brecha que dice llenar o la exagera? Verificá en la fuente las cifras de la literatura que el texto compara con las propias.
9. **Cumplimiento de las normas del propio trabajo.** Que no se mencione realización física, consumo energético, latencia ni comparación con redes profundas como si se hubiera hecho; que las cifras sean las mismas en todos los capítulos; que el resumen cuente el trabajo completo; que los objetivos tengan resultado y cierre.

## Qué NO hacer
- No reescribas secciones ni propongas rehacer el trabajo con otros experimentos salvo que sea indispensable para sostener una conclusión; decí qué faltaría y por qué.
- No repitas como hallazgos las decisiones que el texto ya declara (alcance sin implementación física, ausencia de umbral de «competitivo», redes profundas fuera de alcance, las tres enmiendas). Sí podés opinar sobre si están bien defendidas.
- No elogies en general ni resumas el trabajo. No rellenes: si no encontraste nada en una categoría, escribilo.

## Cómo entregar
1. **Veredicto global** en un párrafo: qué sostiene el trabajo, qué no, y si un tribunal lo aprobaría tal como está, con cambios menores, con cambios mayores o no.
2. **Los diez cambios más importantes**, ordenados por gravedad.
3. **Hallazgos**, en una tabla con estas columnas: n.º, gravedad (crítico, importante, menor), categoría (de las nueve de arriba), ubicación (página y sección), cita breve, por qué importa, corrección propuesta y si es «segura» (errata, remisión, redacción) o «requiere decisión del autor» (contenido o interpretación).
4. **Preguntas para el autor** que un tribunal haría en la defensa (hasta quince), con la respuesta que el texto ya permite dar o la que falta.
5. **Lo que está bien** y no conviene tocar (una lista corta).
6. **Límites de tu auditoría:** qué no pudiste revisar y por qué (por ejemplo, si no accediste al repositorio).

Sé específico: ubicá cada hallazgo, citá el texto y justificá con una cuenta, un dato o una fuente cuando afirmes que algo está mal. Si no estás seguro, decí qué te falta para estarlo. No inventes cifras ni referencias.

---
