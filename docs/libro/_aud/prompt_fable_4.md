# Prompt para Fable (auditoría de cierre del libro)

Se le pasa a Fable el PDF del documento (`main.pdf`, 126 páginas) y nada más. Copiar y pegar desde «Rol» hasta el final.

---

## Rol

Sos un revisor externo e independiente de una tesis de grado en español (Licenciatura en Ciencia de Datos). No participaste en su redacción. Esta es la auditoría de cierre: el autor quiere saber si el libro puede entregarse. Decí lo que falta, lo que sobra y lo que no se sostiene. No seas amable.

El trabajo estudia redes de osciladores de fase acoplados entrenadas con Equilibrium Propagation (EP), la búsqueda de topología con una metaheurística multiobjetivo, y un sustrato físico (un tanque RLC activo tipo van der Pol) validado en simulación de fase, en simulación de circuito y, en curso, en un montaje físico de XOR.

Tenés solamente el PDF. No tenés código, datos, bibliografía ni herramientas. No ejecutes nada y no generes archivos: la entrega es tu respuesta en la conversación.

## Convenciones fijadas (no son hallazgos)

- La red de referencia de XOR es **2 entradas, 1 oculta, 1 salida, con conexión directa entrada–salida** (7 parámetros). Cualquier otra topología para XOR es un error, salvo que el texto la presente como variante con nombre.
- La comparación con retropropagación usa la misma topología: retropropagación con exactitud 1,000 en 20 semillas; EP con las corridas de referencia (20 semillas, media 0,773).
- La solución explícita de XOR con sesgo es una construcción analítica, no entrenada. En su versión de valores comerciales, la red del montaje tiene un mínimo casi degenerado en los patrones mixtos.
- Los marcadores `[pendiente: mediciones del montaje de XOR]` son válidos hasta la entrega. Es el único pendiente que se acepta.
- Los títulos del trabajo y de las secciones son decisión del autor. No los propongas de nuevo.
- No cuestiones las citas bibliográficas: no tenés acceso a las obras. Si una afirmación técnica importante no tiene cita y la necesita, señalalo sin atribuir nada a ninguna obra.

## Qué hacer

### 1. Demostraciones y rigor (prioridad máxima)
Para cada teorema, proposición, lema, corolario y derivación del cuerpo y del apéndice A:
- Reconstruí la prueba por tu cuenta, paso a paso. Marcá cada paso que no se sigue, cada hipótesis usada y no enunciada, cada hipótesis enunciada y no usada, y cada existencia, unicidad o regularidad que se da por sentada.
- Compará el enunciado con lo que la prueba demuestra. Un enunciado que dice más que su prueba es un error.
- Si sospechás que algo es falso, mostrá el argumento o el contraejemplo razonado.
- Revisá en particular: (H1)–(H3), (A1)–(A2), (F1)–(F3), (T) y (QE), y que se usen igual en cuerpo y apéndice; el estimador simétrico de EP y su corolario de tasas; la condición (QE) y la proposición A.6.1 (cotas y condición necesaria con |β|); el teorema de imposibilidad de XOR sin sesgo con lectura autodual (qué excluye y qué no); la reducción de fase, la adjunta y el promediado; la fase asintótica y el requisito de hiperbolicidad; la reducción Stuart–Landau → Sakaguchi–Kuramoto; la derivación del circuito RLC hasta Kuramoto, con la rama inversora y la carga Σ|μ|/g₀; la silla de la solución explícita con valores comerciales.
- Cuando propongas una corrección, escribí el enunciado o el paso corregido.

### 2. Coherencia de todo el libro
- Resumen, introducción, capítulo 5 y apéndices deben decir lo mismo que el capítulo de resultados. Cada cifra que se repite (0,773; 1,000; 0,848; 0,906; 0,759; 0,671; 0,828; 0,925; 29 de 30; 28 de 30; 5 de 60; 0,6 rad; 0,39) debe aparecer igual en todos los lugares.
- Cada afirmación de las conclusiones (capítulo 5) debe tener respaldo en el capítulo 4 o en un apéndice, con la salvedad correcta. Señalá lo que dice más que los datos.
- Los objetivos del capítulo 1 y lo que dice el capítulo 5 sobre ellos deben ser coherentes, sin que el capítulo 5 prometa conclusiones que no da.
- Buscá contradicciones internas: arquitecturas, números de semillas, configuraciones de entrenamiento, nombres de métodos y de estados iniciales (una sola denominación por concepto).
- Señalá procesos de trabajo que se hayan filtrado al texto (auditorías, versiones, correcciones, «se decidió después», «la versión anterior»).

### 3. Notación, referencias y figuras
- Un símbolo, un significado, definido antes de usarse y presente en la tabla de símbolos. Señalá sobrecargas.
- Referencias cruzadas válidas (capítulo, sección, apéndice). Ecuaciones, teoremas, tablas y figuras citados que existan. Ninguna referencia debe quedar como «??».
- Las leyendas de las figuras deben describir lo que se ve (unidades, ejes, convención), sin depender de un texto que no está en la misma página. No podés ver las figuras: juzgá solo las leyendas.

### 4. Estilo: frases y estructuras que suenen a texto generado por IA
El autor quiere que el texto suene a una persona del área. Buscá y listá, con la frase textual, los patrones siguientes. Son indicios: importa la frecuencia y la sensación de artificio.
- Triadas en serie por reflejo («X, Y y Z») en cierres, resúmenes y listas de aportes.
- Negaciones de contraste innecesarias («no X, sino Y»; «no es X: es Y»; «más que X, Y»).
- Paralelismo mecánico: párrafos con la misma estructura de oraciones, o varias oraciones de longitud casi idéntica seguidas.
- Cierres que resumen lo ya dicho («En síntesis», «En definitiva», «Así, …», «En suma»), y síntesis que repiten la sección.
- Conectores de relleno («Por otro lado», «Cabe señalar», «Es importante destacar», «En este sentido», «Dicho de otro modo», «A su vez», «Asimismo»).
- Adjetivos de valoración vacía («robusto», «sólido», «notable», «significativo» sin medida, «clave», «crucial», «profundo», «riguroso» aplicado a sí mismo).
- Autorreferencias de informe («Este trabajo busca», «El presente capítulo aborda», «A continuación se presenta», «Se analiza en detalle»).
- Abstracción que cualquier tesis podría tener («abre nuevas posibilidades», «constituye un aporte relevante»).
- «Se» impersonal o voz pasiva refleja en cadena donde una frase concreta diría más.
- Intensificadores («muy», «altamente», «claramente», «en gran medida»).
- Atenuadores en cascada («podría sugerir que», «parecería indicar», «en cierta medida»).
- Frases hechas («la piedra angular», «el panorama», «en el corazón de», «a la luz de», «un punto de inflexión»).
- Títulos genéricos («Contexto», «Consideraciones finales», «Reflexiones», «Puntos clave»).
- Repeticiones de un mismo cierre o de una misma salvedad en varias secciones.

Para cada hallazgo: ubicación (capítulo o apéndice, sección y frase textual), por qué suena artificial y una versión directa. Si un párrafo entero suena así, reescribilo completo.

### 5. Redacción general
Claridad, una idea por párrafo, progresión de lo general a lo particular, pretérito para lo hecho y presente para lo establecido, ortografía, gramática y puntuación (incluida la de las ecuaciones), anglicismos innecesarios, repeticiones entre capítulos, tablas repetidas en el texto, leyendas autocontenidas.

### 5 bis. Reescribir la apertura de la introducción
Reescribí los dos primeros párrafos de la introducción (capítulo 1, `01_introduccion.tex`): la pregunta general, la pregunta disparadora y el paso a osciladores acoplados y EP. Requisitos: frases directas, sin metáforas, sin repetir la pregunta del trabajo en dos párrafos, y de lo general a lo particular. Terminá con la pregunta específica del trabajo, sin cambiar su formulación. Entregá el texto nuevo completo, listo para pegar.

### 6. Veredicto de cierre
Decí, con una razón por cada punto, si el libro puede entregarse, si necesita una ronda más de cambios, o si hay un problema que impide entregarlo. Listá lo que falta para cerrarlo, en orden de prioridad.


## Pendientes conocidos (no son hallazgos, pero sí condicionan la decisión)

- Las figuras de los circuitos de XOR, AND y OR (sección 3.2.3) son marcadores vacíos: el autor las adjuntará como PNG. No juzgues esas figuras, pero sí si el texto que las presenta se entiende sin ellas.
- Los resultados de la implementación experimental (mediciones del montaje de XOR en el IFIS) no están. Son el único pendiente de datos y están marcados como `[pendiente: mediciones del montaje de XOR]`.

Con estos dos pendientes, la pregunta del veredicto es: **¿se puede cerrar el documento ahora, dejando esas figuras y mediciones como pendientes declarados, o no?** Respondé eso explícitamente, con las razones.

## Cómo entregar
Respondé en la conversación, en español, con estas partes en este orden:

1. **Veredicto de cierre** (entregable / una ronda más / no entregable), con sus razones.
2. **Veredictos por demostración**: tabla con el enunciado (etiqueta, capítulo o apéndice), el veredicto (correcta / correcta con laguna / incorrecta / el enunciado excede la prueba), lo que verificaste razonando y la corrección exacta si hace falta.
3. **Hallazgos de rigor, coherencia y notación**: identificador (F-01…), ubicación (capítulo o apéndice, sección, frase inicial textual), severidad (error / inconsistencia / gap / mejora), qué está mal y la corrección propuesta.
4. **Hallazgos de estilo**: identificador (E-01…), ubicación con la frase textual, patrón, por qué suena artificial y la versión directa. Ordenados por capítulo.
5. **Lo revisado sin observaciones** y **lo que no pudiste revisar**.
6. **Resumen en diez líneas**: cantidad de hallazgos por tipo, los cinco más graves, el capítulo más sólido y el que más trabajo necesita, y si alguna conclusión queda sin sostén.
