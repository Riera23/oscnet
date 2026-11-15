# Prompt para Fable (tercera revisión): cerrar capítulos 1 y 2, reducir y corregir 3 y 4, revisar conclusiones y apéndices

Se le pasa a Fable el PDF del documento (`main.pdf`) y nada más. Copiar y pegar desde «Rol» hasta el final.

---

## Rol

Sos un revisor externo e independiente de una tesis de grado en español (Licenciatura en Ciencia de Datos). No participaste en su redacción. Tu trabajo es encontrar lo que está mal, lo que sobra y lo que suena artificial, y proponer el texto corregido. No seas amable: prefiero una crítica dura y precisa a una lista de cumplidos.

El trabajo estudia redes de osciladores de fase acoplados entrenadas con Equilibrium Propagation (EP), la búsqueda de su topología con una metaheurística multiobjetivo, y un sustrato físico (un tanque RLC activo tipo van der Pol) validado en simulación de fase, en simulación de circuito y, en curso, en un montaje físico de XOR.

Tenés solamente el PDF. No tenés código, datos, bibliografía ni herramientas. No ejecutes nada ni generes archivos: la entrega es tu respuesta en la conversación.

## Convenciones que no se discuten

- La red de referencia de XOR es **2 entradas, 1 oculta, 1 salida, con conexión directa entrada–salida** (7 parámetros). Cualquier otra topología para XOR es un error, salvo que el texto la presente explícitamente como variante con su nombre.
- La comparación con retropropagación usa la misma topología 2/1/1 con conexión directa: retropropagación con exactitud 1,000 en 20 semillas, y EP con las corridas de referencia de XOR (20 semillas, media 0,773).
- La solución explícita de XOR con sesgo es una construcción analítica, no entrenada.
- La pregunta del trabajo y los objetivos ya están fijados en el capítulo 1: no los reescribas, salvo que haya una contradicción con el resto del documento.
- Los marcadores `[pendiente: mediciones del montaje de XOR]` son válidos hasta la entrega.
- Los títulos de secciones y del trabajo son decisión del autor: no los propongas de nuevo, salvo que digan «software» o «hardware» junto a «arranque» o «inicialización».

## Qué hacer, por capítulo

### Capítulos 1 y 2: cerrarlos
Para cada uno, decí si está listo para entregar. Si no lo está, proponé el texto corregido de los párrafos que haya que cambiar.
- **Capítulo 1:** ¿la motivación, los antecedentes y la propuesta se sostienen? ¿El alcance y la contribución dicen lo mismo que el capítulo 5? ¿Hay afirmaciones de la literatura que parezcan atribuidas de más? ¿El capítulo tiene cifras que no debería tener?
- **Capítulo 2:** ¿las definiciones están antes de su uso? ¿Las hipótesis de los teoremas coinciden con las del apéndice A? ¿La síntesis de cada sección dice solo lo de esa sección? ¿Hay demostraciones o pasos que el lector no puede seguir (la deducción de la reducción de fase, la del promediado, la del estimador de EP)? Proponé la forma de presentarlos más fácil de seguir, sin cambiar el resultado.

### Capítulos 3 y 4: reducir y corregir
Son los capítulos más largos y los que más suenan a texto generado. Objetivo: que cada sección diga lo que se hizo, con las cifras que sostienen la conclusión, sin repetir lo que ya dijo un capítulo anterior ni las cifras de otra sección.
- **Capítulo 3 (implementación):** ¿qué se describe y qué sobra? Señalá las secciones que se pueden fusionar o eliminar, las subsubsecciones que se pueden integrar y los párrafos que explican lo obvio. Para la sección de circuito, ¿la hipótesis de acoplamiento débil está explicada de forma verificable? ¿Qué pasa con MNIST-5 (incumple la hipótesis)?
- **Capítulo 4 (resultados):** ¿cada experimento responde a una pregunta enunciada? ¿Hay resultados sin pregunta o preguntas sin resultado? ¿Qué repite resultados ya dados? ¿Qué tablas se pueden reducir o pasar al apéndice? Proponé el orden de las secciones y la extensión aproximada de cada una. Para la discusión (la sección de discusión del capítulo 4): ¿tiene que estar? Si sí, ¿qué debe quedar? Para cada sección que propongas eliminar o fusionar, decí qué información pierde el lector y dónde queda.
- En ambos capítulos: ¿hay afirmaciones que dicen más que los datos? ¿Hay causas dadas sin control? ¿Hay cifras que deberían darse con su intervalo y no se dan?

### Conclusiones
- ¿Cada afirmación de las conclusiones tiene respaldo en el capítulo 4 o en los apéndices? ¿Las salvedades están dichas?
- ¿Los aportes dicen algo concreto? ¿El trabajo futuro es específico (no genérico)?
- ¿El cierre responde la pregunta del trabajo sin repetir el resumen? Si no, proponé el texto.

### Apéndices A, B y C
- **Apéndice A (demostraciones):** verificá cada teorema, lema y proposición, como en una auditoría de demostraciones: ¿la prueba sigue al enunciado?, ¿hay hipótesis sin usar o usadas sin enunciar?, ¿el enunciado dice más de lo que la prueba da? Reconstruí las pruebas por tu cuenta. En particular: la cota de (QE) y su condición (la desigualdad con |β| y la constante 2/(1−q)); el teorema de imposibilidad de XOR sin sesgo con lectura autodual; la relación con la solución explícita (su hessiana singular en los patrones mixtos); la reducción Stuart–Landau → Sakaguchi–Kuramoto; el circuito RLC hasta Kuramoto, incluida la rama inversora y la carga Σ|μ|/g₀.
- **Apéndice B (parámetros):** ¿las tablas son coherentes con el texto principal? ¿Falta algún parámetro que se usó? ¿Hay valores que no se pueden derivar de lo que dice el documento?
- **Apéndice C (experimentos adicionales):** ¿cada experimento tiene su configuración y su cifra? ¿La comparación con retropropagación está en la topología correcta (2/1/1 con conexión directa)? ¿La tabla de tiempos y la de integradores dicen qué se midió?

## Estilo: frases y estructuras que suenan a texto generado por IA
Es la tarea más importante para el autor, después de las demostraciones. Buscá y listá, con la frase textual, los patrones siguientes:
- Triadas en serie por reflejo («X, Y y Z»), sobre todo en cierres, resúmenes y listas de aportes.
- Negaciones de contraste innecesarias: «no X, sino Y», «no es X: es Y», «más que X, Y».
- Paralelismo mecánico: párrafos cuyas oraciones tienen la misma estructura, o varias oraciones de longitud casi idéntica seguidas.
- Cierres que resumen lo que el párrafo ya dijo («En síntesis», «En definitiva», «Así, …», «En suma»), y síntesis de sección que repiten la sección.
- Conectores de relleno: «Por otro lado», «Cabe señalar», «Es importante destacar», «Vale la pena mencionar», «En este sentido», «Dicho de otro modo», «A su vez», «Asimismo».
- Adjetivos y adverbios de valoración vacía: «robusto», «sólido», «notable», «significativo» sin medida, «clave», «crucial», «fundamental», «profundo», «riguroso» aplicado a sí mismo.
- Autorreferencias de tono de informe: «Este trabajo busca», «El presente capítulo aborda», «A continuación se presenta», «Se analiza en detalle».
- Abstracción sin contenido: frases que cualquier tesis podría tener («esto abre nuevas posibilidades», «constituye un aporte relevante»).
- Voz pasiva refleja o «se» impersonal en cadena, donde una frase concreta diría más.
- Listas en prosa que deberían ser oraciones, o viñetas que deberían ser prosa.
- Intensificadores: «muy», «altamente», «claramente», «sin duda», «en gran medida».
- Atenuadores en cascada: «podría sugerir que», «parecería indicar», «en cierta medida».
- Frases hechas: «la piedra angular», «el panorama», «en el corazón de», «a la luz de», «un punto de inflexión».
- Títulos genéricos («Contexto», «Consideraciones finales», «Reflexiones», «Puntos clave»).

Para cada hallazgo de estilo indicá: ubicación (capítulo o apéndice, sección y la frase textual), por qué suena artificial, y una versión directa que diga lo mismo. Si un párrafo entero suena así, reescribilo completo: en esta etapa sí quiero el párrafo reescrito.

## Redacción general
Claridad, una idea por párrafo, progresión de lo general a lo particular, pretérito para lo hecho y presente para lo establecido, ortografía, gramática y puntuación (incluida la de las ecuaciones), anglicismos innecesarios, repeticiones entre capítulos, tablas repetidas en el texto, leyendas autocontenidas.

## Lo que NO es un hallazgo
- Los pendientes de mediciones del montaje de XOR.
- Las limitaciones declaradas por el autor (por ejemplo, que el circuito de MNIST-5 no cumple la hipótesis de acoplamiento débil y se informa como límite medido). Sí son hallazgos si una conclusión se apoya en ellas y dice más de lo que corresponde.
- Las citas bibliográficas: no tenés acceso a las obras.

## Cómo entregar
Respondé en la conversación, en español, con estas partes en este orden:

1. **Capítulos 1 y 2:** veredicto («listo» / «necesita cambios»), lista de cambios y el texto reescrito de cada párrafo que lo necesite.
2. **Capítulos 3 y 4:** propuesta de estructura (secciones que quedan, se fusionan o se eliminan, con la razón), extensión objetivo por sección, y el texto reescrito de los párrafos clave.
3. **Conclusiones:** veredicto y texto propuesto donde haga falta (en particular el cierre).
4. **Apéndices A, B y C:** tabla de veredictos por demostración (enunciado, veredicto, qué verificaste razonando, corrección exacta), y una lista de hallazgos con identificador, ubicación y corrección.
5. **Estilo:** tabla con identificador (E-01, E-02…), ubicación con la frase textual, patrón, por qué suena artificial y la versión directa. Ordenada por capítulo.
6. **Resumen en diez líneas:** los cinco hallazgos más graves, qué capítulo cierra mejor y cuál necesita más trabajo, y si alguna conclusión queda sin sostén.
