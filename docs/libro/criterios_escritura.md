# Criterios de escritura para auditar y corregir la tesina

Cada criterio es una regla verificable, con un ejemplo breve (Mal / Bien) y su fuente. Las fuentes son los libros de `docs/escritura_tesina/` (Higham, Halmos, Audin, Day, Eco, Wolfe, Hernández, Pérez Ortiz), las guías propias (`pautas_escritura.md` = PE, `guia_estilo.md` = GE, `auditoria_redaccion.md` §7 = AR7) y las decisiones vigentes del autor (DA). «Norma» marca reglas del español que los libros no tratan y que se agregan por uso general. Las secciones están ordenadas por área; dentro de cada una, los criterios son independientes.

## 0. Reglas de la guía de estudio (mandan sobre todas las demás)

Fuente: `docs/escritura_tesina/guia-estudio-trabajo-final.md` (G§ = sección de la guía). Por decisión del autor, estas reglas prevalecen sobre cualquier criterio de las secciones 1 a 9 que las contradiga; las reglas viejas en conflicto se corrigieron abajo y se marcan «(ajustada a G…)». La marca «Lint» indica que `lint_tex.py` la revisa.

### 0.1. Título y resumen

**G1. Título descriptivo de 10 a 15 palabras.** Sintetiza el contenido con el menor número de palabras, entre 10 y 15, y contiene los descriptores con los que se indizaría (osciladores acoplados, clasificación). [G§3.1.1]
Mal: «Redes de osciladores» (3 palabras, sin descriptores). Bien: «Modelado e implementación de redes de osciladores acoplados para la resolución de problemas de clasificación» (15).

**G2. Título sin muletillas.** Sin «Estudios sobre», «Contribución al conocimiento de», «Observaciones acerca de», abreviaturas no estándar ni marcas. [G§3.1.1]
Mal: «Estudios sobre redes de osciladores y EP». Bien: «Redes de osciladores acoplados entrenadas con Equilibrium Propagation».

**G3. Título no afirmativo.** No es una oración con verbo conjugado que afirme la conclusión; se cuida el orden de palabras para evitar ambigüedad (gerundios). [G§3.1.1]
Mal: «EP resuelve XOR con osciladores». Bien: «Resolución de XOR con osciladores acoplados entrenados con EP».

**G4. Resumen en un párrafo de 150 a 250 palabras.** Condensa, en ese orden, objetivo principal, métodos esenciales, resultados con cifras y conclusión principal. Se cuentan las palabras. [G§3.1.2] Lint: cuenta palabras de `00_resumen.tex`.
Mal: tres párrafos de 320 palabras sin cifra. Bien: un párrafo de 220 palabras con «0,848» y «0,906».

**G5. Resumen en pretérito.** Sintetiza una investigación concluida. [G§3.1.2, §4.1]
Mal: «Este trabajo estudia…». Bien: «Se entrenaron redes…»; «La exactitud fue…».

**G6. Resumen autónomo.** Sin citas bibliográficas, sin llamadas a figuras, tablas o secciones y sin abreviaturas no definidas en el propio resumen. [G§3.1.2] Lint: `\cite`, `\ref` en el resumen.
Mal: «…como en [12] (tabla 4.1); la SVM…». Bien: «…una máquina de vectores de soporte…».

**G7. Palabras clave.** De 3 a 8 términos, ordenados de lo general (disciplina) a lo específico (caso). [G§3.1.2]
Mal: «XOR, osciladores, aprendizaje». Bien: «aprendizaje automático; sistemas dinámicos; osciladores acoplados; modelo de Kuramoto; Equilibrium Propagation; clasificación».

### 0.2. Introducción, objetivos e hipótesis

**G8. Los cinco pasos de la introducción.** En este orden: 1) naturaleza y alcance del problema; 2) literatura pertinente (estado del arte); 3) hipótesis y fundamento racional; 4) método elegido y por qué; 5) resultados y conclusiones principales. [G§3.1.3]
Mal: introducción que termina en la pregunta. Bien: introducción que termina con los resultados principales y la organización del libro.

**G9. Sin final sorpresa.** Los resultados principales se anticipan en la introducción, con cifras; solo los que existen. [G§3.1.3]
Mal: «Los resultados se verán en el capítulo 4.» Bien: «EP alcanzó 0,848 en Iris, 0,104 por debajo del perceptrón de igual topología.»

**G10. Introducción en presente.** Presente para el problema y el conocimiento consolidado; pretérito solo para el anticipo de lo hecho. [G§3.1.3, §4.1]
Mal: «Kuramoto propuso que la sincronización ocurría…» (para un hecho vigente). Bien: «En el modelo de Kuramoto, la sincronización ocurre por encima de un acoplamiento crítico.»

**G11. Hipótesis explícita.** Se enuncia en la introducción como proposición afirmativa, precisa y contrastable con los datos. [G§2.3]
Mal: «Se espera explorar si EP funciona.» Bien: «En Iris, la exactitud media de EP es menor que la del perceptrón de igual topología, con diferencia significativa tras la corrección de Holm.»

**G12. Objetivo general y objetivos específicos.** Se distinguen: el general es la meta; los específicos, los pasos para alcanzarla. [G§2.3]
Mal: una lista de seis objetivos sin jerarquía. Bien: «El objetivo general es… Los objetivos específicos son: …».

**G13. Verbos precisos en los objetivos.** Infinitivos de acción cognitiva o evaluativa: evaluar, determinar, analizar, comparar, sintetizar; no «estudiar» ni «examinar». [G§2.3] Lint: «estudiar»/«examinar» en `01c_propuesta.tex`.
Mal: «Estudiar el modelo…». Bien: «Determinar las condiciones de equilibrio del modelo…».

**G14. Estado del arte crítico, con brechas.** No es una lista enciclopédica: evalúa aportes y contradicciones y señala el vacío que el trabajo llena. [G§2.3]
Mal: «A propuso X. B propuso Y. C propuso Z.» Bien: «A y B evaluaron EP solo por exactitud; ninguno lo comparó de forma pareada con un perceptrón de igual tamaño.»

**G15. Índice como hipótesis de trabajo.** La estructura de capítulos responde a la pregunta y se ajusta si los datos lo exigen; cada capítulo tiene un objeto. [G§2.2]
Mal: un capítulo «Otros resultados». Bien: capítulos ordenados según la pregunta: fundamentos, métodos, resultados, conclusiones.

**G16. Justificación del método.** Se explica por qué se eligió cada técnica frente a las alternativas, incluido el análisis estadístico (prueba, nivel α, programa). [G§2.4]
Mal: «Se usó la prueba de Wilcoxon.» Bien: «Se usó la prueba de rangos con signo de Wilcoxon, que no supone normalidad de las diferencias, con α = 0,05.»

### 0.3. Métodos, resultados, discusión y conclusiones

**G17. Métodos en pretérito y reproducibles.** Cantidades exactas, procedimientos, estadísticos e instrumentos con detalle para repetir el experimento. [G§3.1.4]
Mal: «Se entrena con una tasa adecuada.» Bien: «Se entrenó con tasa 0,05 durante 300 épocas y 20 semillas.»

**G18. Subtítulos paralelos entre métodos y resultados.** Los subtítulos del capítulo de métodos coinciden con los del capítulo de resultados. [G§3.1.4]
Mal: métodos «Sustrato físico» y resultados «Circuito y montaje». Bien: «Simulación de circuito» en ambos.

**G19. Métodos sin resultados.** En métodos no aparece ningún dato obtenido en los experimentos. [G§3.1.4]
Mal: «Se entrenó con 30 semillas y la media fue 0,848.» Bien: «Se entrenó con 30 semillas.» (la media, en resultados).

**G20. Resultados en pretérito, con datos procesados.** Medias, intervalos, proporciones; no listados de corridas. [G§3.1.5]
Mal: «La semilla 0 dio 0,85, la 1 dio 0,84, …». Bien: «La exactitud media fue 0,848 (IC 95 %: 0,814 a 0,882; 30 semillas).»

**G21. El texto no repite las tablas.** Resalta la tendencia o el dato relevante y remite a la tabla o figura entre paréntesis; no copia cifras ni empieza con «La tabla X muestra…». [G§3.1.5]
Mal: «La tabla 4.6 muestra que MLP-top obtuvo 0,953, MLP-par 0,960, RL 0,954…». Bien: «Todos los métodos superaron a EP en Iris (tabla 4.6).»

**G22. Tabla o figura según el dato.** Tabla para valores exactos e independientes; figura para tendencias e iteraciones. [G§3.1.5]
Mal: una tabla de 300 épocas de exactitud. Bien: una figura de exactitud por época.

**G23. Discusión con los cinco componentes.** 1) principios, relaciones y generalizaciones que muestran los resultados; 2) excepciones, faltas de correlación y puntos no resueltos; 3) concordancia o no con la literatura; 4) consecuencias teóricas y aplicaciones; 5) conclusiones claras. [G§3.1.6]
Mal: discusión sin ninguna cita. Bien: «La exactitud de 0,906 en MNIST-5 queda por debajo del 97,77 % que reportan Rageau y Grollier (2025) en MNIST, con una red y una codificación distintas.»

**G24. La discusión no recapitula.** Expone lo que los resultados significan; no repite las cifras de resultados sin interpretarlas. [G§3.1.6]
Mal: un párrafo que repite la tabla de exactitud. Bien: «La distancia con los perceptrones no se debe a la topología: el perceptrón de igual topología resolvió XOR en las 20 semillas.»

**G25. Excepciones a la vista; sin técnica del calamar.** Los datos que contradicen la hipótesis se dicen con la misma claridad; no se esconden tras jerga ni palabrería. [G§3.1.6]
Mal: «En ciertos regímenes, la dinámica presenta comportamientos que ameritan un análisis ulterior.» Bien: «H6 se rechazó: con el 10 % de los datos la diferencia con el perceptrón fue mayor.»

**G26. Conclusiones derivadas de los resultados.** Confirman o rechazan cada hipótesis con los datos; sin elucubraciones sin evidencia. [G§3.1.7]
Mal: «El enfoque promete superar a las redes convencionales.» Bien: «H2 se confirmó: diferencia de 0,104 (IC 95 %: 0,069 a 0,140), p de Holm 2·10⁻⁵.»

### 0.4. Estilo

**G27. Tiempos verbales.** Presente: conocimiento consolidado, literatura, lo que muestran tablas y figuras. Pretérito: trabajo propio (resumen, métodos, resultados). [G§4.1]
Mal: «Se entrena la red y la exactitud es 0,848.» Bien: «Se entrenó la red y la exactitud fue 0,848; la tabla 4.2 muestra la dispersión.»

**G28. Voz activa.** Se prefiere sujeto y verbo activo a la pasiva con «ser» y a la pasiva imprecisa. [G§4.2] Lint: «fue/fueron/es/son … por».
Mal: «La exactitud fue alcanzada por la SVM.» Bien: «La SVM alcanzó la exactitud más alta.»

**G29. Primera persona.** El plural modesto («elegimos», «interpretamos») solo para decisiones de diseño o interpretaciones críticas propias; nunca «nosotros» mayestático; en lo demás, impersonal o activa con sujeto real. [G§4.2]
Mal: «Nosotros entrenamos las redes y nosotros observamos…». Bien: «Elegimos la lectura por fase porque…»; «Se entrenaron las redes».

**G30. Sustantivos abstractos a verbos.** [G§4.2]
Mal: «Se llevó a cabo la realización del entrenamiento.» Bien: «Se entrenó.»

**G31. Sin jerga.** Usar (no utilizar, emplear), hacer (no realizar, efectuar), comenzar (no dar principio, iniciar), antes (no previamente a), ahora (no en la coyuntura actual). [G§4.2] Lint.
Mal: «Se utilizó el método y se realizó la búsqueda previamente a la prueba.» Bien: «Se usó el método e hizo la búsqueda antes de la prueba.»

### 0.5. Notación y matemática

**G32. Ninguna notación superflua.** Solo se introducen símbolos que se reusan; no se nombra lo que no vuelve a citarse. [G§4.3.1]
Mal: «Sea $M$ la matriz de pesos» y $M$ no vuelve a aparecer. Bien: «la matriz de pesos» en palabras.

**G33. Armonía alfabética.** Notación coherente con la disciplina: griegas minúsculas para escalares, latinas minúsculas en negrita para vectores, latinas mayúsculas para matrices. [G§4.3.2]
Mal: $a$ para la matriz de acoplamiento y $\mathbf{K}$ para un escalar. Bien: $K$ matriz, $\kappa$ escalar, $\btheta$ vector.

**G34. Ecuaciones puntuadas.** Las ecuaciones desplegadas llevan coma, punto o punto y coma como parte de la oración. [G§4.3.3] Lint.
Mal: `\[ E = -\sum K_{ij}\cos(\theta_i-\theta_j) \]` al final de la oración. Bien: el mismo con punto final dentro.

**G35. Ninguna oración empieza con un símbolo.** [G§4.3.4] Lint.
Mal: «$K$ es simétrica.» Bien: «La matriz $K$ es simétrica.»

**G36. Regla del Buen Samaritano.** Toda remisión a una ecuación o resultado lleva una palabra que lo describa. [G§4.3.5] Lint: `\eqref` sin palabra descriptiva previa.
Mal: «De \eqref{eq:x} y \eqref{eq:y}». Bien: «De la energía \eqref{eq:x} y del estimador \eqref{eq:y}».

**G37. Demostraciones hacia adelante.** Sin constantes mágicas al comienzo; el argumento se desarrolla en el orden en que se construye. [G§4.3.6]
Mal: «Sea $\delta=(\epsilon/3M^2)^{1/2}$.» Bien: «Se acota el término … y se elige $\delta$ para que la cota sea menor que $\epsilon$.»

### 0.6. Citas

**G38. Sistema autor-fecha.** En ciencias exactas, cita con apellido y año: `\citet` cuando el autor es parte de la oración, `\citep` entre paréntesis (natbib, `plainnat-es`). [G§5.1] Lint: `\cite{` sin `t`/`p`.
Mal: «Kuramoto [3] propuso…». Bien: «\citet{kuramoto1984} propuso…» → «Kuramoto (1984) propuso…».

**G39. Fuentes primarias.** Se cita la fuente original en su edición más acreditada; «citado por» solo si no hay acceso, y se declara. [G§1.4]
Mal: atribuir a Kuramoto un resultado leído solo en una revisión, sin declararlo. Bien: «Kuramoto (1984), citado por Acebrón y col. (2005)», si no se accedió al original.

**G40. Las diez reglas de Eco.** 1) fuentes primarias con amplitud razonable; 2) literatura crítica solo si corrobora; no citar perogrulladas; 3) citar implica compartir la idea salvo comentario crítico; 4) autor y fuente reconocibles; 5) edición crítica o más acreditada; 6) lengua original en citas literarias, traducción si solo aporta datos; 7) remisión inequívoca, sin *op. cit.* confusos; 8) hasta tres líneas entre comillas, más largas en bloque sangrado sin comillas; 9) exactitud literal, elipsis con «[…]», agregados entre corchetes; 10) poder exhibir siempre la fuente. Paráfrasis: reescritura propia con cita; cambiar solo palabras es plagio. [G§5.2]
Mal: una cita de cinco líneas entre comillas en el párrafo. Bien: la misma en bloque `quote`, sin comillas.

### 0.7. Reglas de contenido del autor (asociadas a esta versión)

**G41. Alcance: simulación de circuito, sin realización física.** No se menciona montaje, construcción, mediciones sobre un dispositivo, el Instituto de Física del Litoral ni resultados pendientes de medición; no hay marcadores `[pendiente: …]`. La red de XOR con resistores comerciales se llama «red de XOR con valores comerciales»; los pesos se trasladan a un «modelo de circuito». [DA] Lint: «pendiente», «montaje», «IFIS», «Instituto de Física», «implementación física», «sustrato físico».
Mal: «la red del montaje». Bien: «la red de XOR con valores comerciales».

**G42. Sin motivación por consumo ni por lo que no se mide.** No se motiva el trabajo por eficiencia energética, consumo, tamaño de modelos o latencia, ni se mencionan magnitudes que el trabajo no mide. La función de energía de los modelos basados en energía es contenido técnico y sí se nombra. [DA] Lint: «consumo», «eficiencia energética», «latencia».
Mal: «La ventaja de consumo de estos dispositivos…». Bien: «Estos clasificadores calculan relajando un sistema dinámico; falta saber cómo se comparan con un perceptrón.»

**G43. Comparaciones con métricas, sin veredicto.** Se informan diferencias, intervalos y pruebas; no se usa «competitivo» ni un umbral fijo de equivalencia; juzga el lector. [DA] Lint: «competitiv».
Mal: «EP es competitivo con el MLP.» Bien: «EP quedó 0,040 por debajo del MLP de igual topología en MNIST-5 (IC 95 %: 0,032 a 0,049).»

**G44. Alcance de la comparación.** La comparación abarca un MLP de igual topología, un MLP de igual número de parámetros, regresión logística, SVM y bosque aleatorio; las redes profundas quedan fuera, y ninguna frase sugiere una comparación con ellas. [DA]
Mal: «EP queda lejos del estado del arte de las redes convolucionales.» Bien: «Las redes profundas quedan fuera del alcance de la comparación.»

**G45. Enmiendas declaradas.** La Enmienda 2 del protocolo (EP con la configuración de referencia, decidida después de ver los resultados) se declara con esa franqueza; las cifras de EP con la configuración elegida por la búsqueda (0,843 y 0,905) aparecen solo en el análisis de sensibilidad y en la descripción de la enmienda. [DA; G§3.1.6 (no ocultar datos)]
Mal: omitir que la asignación se decidió tras ver resultados. Bien: «Esta asignación se decidió después de ver los resultados y quedó registrada como enmienda.»

## 1. Estructura de la tesis

**1.1. Algo que decir y un lector concreto.** Cada capítulo responde una pregunta fijada de antemano, y la tesis se escribe para un lector no especialista que no vio el trabajo. Si un capítulo trata dos temas, se divide; si no tiene tema, se elimina.
Mal: un capítulo de resultados que además presenta métodos nuevos. Bien: métodos en el capítulo 3, resultados en el 4. [Halmos §2–3; Ewing; Eco V.1; Wolfe «Nadie sabe más que Ud.»]

**1.2. Título de sección que prueba la sección.** Cada sección tiene un título descriptivo corto; si no se halla título, la sección carece de objeto único y se parte o se funde. Los títulos no llevan fórmulas ni punto final. [Halmos §6; Audin 2.1; Hernández §4; Pérez Ortiz «Títulos»]
Mal: «Algunas consideraciones». Bien: «Exactitud frente a densidad de la red».

**1.3. Apertura de capítulo y de sección.** Se abre situando el propósito en el plan global y con el objeto de estudio. No se abre con «Esta sección…», «En esta sección se…» ni con una lista de notación o definiciones (DA). [PE B; GE; AR7.3; Higham §6.8]
Mal: «En esta sección se describe la simulación.» Bien: «La simulación integra las ecuaciones de fase con paso adaptativo.»

**1.4. Cierre con síntesis, sin metatexto.** El capítulo cierra con lo aportado, no con una limitación ni con una promesa. La síntesis va al final, no a mitad. [PE B; AR7.3; Higham §6.12]
Mal: «Queda mucho por hacer.» Bien: «El capítulo fijó la convención de acoplamiento y la métrica de exactitud que usan los dos siguientes.»

**1.5. Introducción: problema, pregunta, método, resultado (ajustada a G8–G11).** Sigue los cinco pasos de G8. Debe decir qué pregunta se responde, por qué importa, qué se sabía, qué método se usa y qué se obtuvo, sin adelantar el relato como suspenso. La primera oración lleva contenido, no generalidades («Las redes de osciladores son ubicuas»). Se cierra con un plan por contenido, no con la lista de títulos. [Audin 2.4; Day cap. 7; Higham §6.8; Hernández §4]
Mal: «El objetivo de este trabajo es mejorar el resultado de [17].» Bien: «El enunciado de [17] vale para redes completas; aquí se verifica para topologías dispersas.»

**1.6. Resumen autónomo (ajustada a G4–G7).** Un párrafo de 150 a 250 palabras, en pretérito, con objetivo, método, resultados con cifra y conclusión. Sin citas numéricas, sin ecuaciones desplegadas, sin información que no esté en el cuerpo, sin «En este trabajo…». Se escribe al final. [Day cap. 6; Higham §6.6; Hernández §4]
Mal: «Se presenta una comparación de métodos.» Bien: «La exactitud fue de 0,92 con 48 osciladores frente a 0,88 del modelo de referencia.»

**1.7. Objetivos (ajustada a G12–G13).** El objetivo general va en infinitivo y se distingue de los específicos, que pueden ir numerados para marcar la secuencia; verbos precisos (evaluar, determinar, analizar, comparar, sintetizar). [G§2.3; PE B; AR7.2]

**1.8. Conclusiones que no repiten.** Las conclusiones ofrecen otro punto de vista: limitaciones, alcance, trabajo futuro. No copian frases de la introducción. Se afirman con la misma seguridad que los resultados las respaldan. [Higham §6.12; Day cap. 10; Eco V.6]
Mal: «Parece que los datos podrían sugerir quizá…» Bien: «La exactitud aumentó con la densidad hasta 0,3 y luego se estancó.»

**1.9. Autocontención de la tesis.** Los métodos y los datos propios se describen con detalle suficiente para repetirlos; no se remite a un artículo lo que el lector necesita para seguir. Se definen los términos clave aunque sean estándar en la subdisciplina si hay autores que los usan distinto. [Higham §9.2; Wolfe «¿Cuán detallada?»; Eco V.1]

**1.10. Cuerpo y apéndices.** El cuerpo tiene narrativa, fundamentos, método, experimentos centrales y conclusiones; los apéndices, demostraciones extensas, parámetros, semillas, código y tablas completas. Todo apéndice se cita desde el cuerpo, se llama «apéndice» (no «sección») y nada esencial vive solo en él. [PE E; GE; AR7.8; Higham §6.14; Eco VI.3]

**1.11. Sin pendientes (ajustada a G41).** El libro no contiene marcadores `[pendiente: …]` ni cifras por completar: lo que no se hizo se declara como no hecho o como trabajo futuro, en una oración. [DA; Halmos §9: decir el estatus de cada afirmación]

**1.12. Una sola ruta de lectura.** Sin repeticiones entre capítulos: lo definido una vez se remite con `\ref`. Sin material de relleno ni resultados colaterales no relacionados con la pregunta. [Higham §6.2; Hernández §3; Day cap. 9]

## 2. Redacción matemática

**2.1. Enunciado corto, sin razonamiento.** Un teorema o proposición es una hipótesis y una conclusión. Si tiene más de unas cuatro hipótesis o conclusiones, se divide. No contiene «podemos suponer», «sin pérdida de generalidad» ni referencias internas del tipo «la propiedad 2.3». [Audin 2.3.10; Halmos §10; Higham §3.1]
Mal: «Sea… Luego podemos suponer que… Entonces…» Bien: «Si K es simétrica y α = 0, entonces E decrece a lo largo de las trayectorias.»

**2.2. Enunciar antes de demostrar; sin teorema colgante.** Se dice qué se va a probar antes de la demostración y el enunciado no se deja sin nombre ni se anuncia al final con «hemos probado el teorema 2». [Halmos §10; Higham §6.16]

**2.3. Motivar, enunciar, comentar, demostrar.** Orden: motivación breve, enunciado en palabras en lo posible, comentario sobre hipótesis, demostración. Del ejemplo concreto al caso general. [Audin 2.3.7; Higham §3.3; Halmos §10]

**2.4. Lema, proposición, teorema, corolario.** Teorema solo para resultados principales; lema para auxiliares; corolario para consecuencias directas. Ante la duda, lema. No se marca teorema todo. [Higham §3.1]
Mal: «Teorema 3» para una desigualdad auxiliar. Bien: «Lema 3».

**2.5. Demostración legible, no codificada.** Se desgranan las etapas en frases; las cadenas de igualdades se acompañan de palabras que digan qué se hizo en cada paso. Se señala el paso clave y lo que se omite («un cálculo directo da…»). No se escribe «evidente» ni «es fácil ver» sin haberlo verificado. Cálculos engorrosos se declaran como tales y se llevan al apéndice. [Audin 2.3.15; Halmos §9, §15; Higham §3.2]
Mal: «Demostración. Por 3.3.2, 2.4.6 y 2.7.8.» Bien: «Como X es conexo (proposición 3.2.2) y f continua, f(X) es conexo (teorema 2.4.6).»

**2.6. Referencias a ecuaciones con nombre (ver G36).** Una referencia a una fórmula lleva una palabra que la describa; se evita «la ecuación (7)» sola y «Eq.». Una desigualdad no se llama ecuación. [Higham §3.9 («Good Samaritan Rule»); Halmos §15]
Mal: «De (3.14) y (2.9)». Bien: «De la recurrencia (3.14) y la desigualdad (2.9)».

**2.7. Ejemplos con propósito.** Cada ejemplo ilustra a la vez el interés y el método; el primero es el mejor. Los contraejemplos se anuncian o se dan. [Audin 2.3.16; Halmos §4; Higham §3.3]

**2.8. Estatus honesto de cada afirmación.** Decir si se probó, se citó, se verificó numéricamente o se conjetura. Una verificación numérica no se llama demostración. [Halmos §9; Higham §3.1 (conjetura)]
Mal: «Se demostró que converge» (solo se simuló). Bien: «Se verificó numéricamente que converge en 200 de 200 realizaciones.»

**2.9. Definiciones mínimas, en su lugar de uso.** Se define lo que se usa más de una vez, en el punto de primer uso, en cursiva el término definido. En definiciones, «si» equivale a «si y solo si». [Higham §3.4; Halmos §14; Audin 2.2]
Mal: lista de definiciones al inicio del capítulo. Bien: «Una red es *conexa* si hay un camino entre cada par de nodos.»

**2.10. Sin símbolos ni supuestos irrelevantes.** No nombrar un objeto que no se vuelve a usar; no agregar hipótesis que no se emplean. [Halmos §10, §15; Higham §3.9 («otiose symbols»)]
Mal: «Sea f una función continua en el compacto; f es acotada.» Bien: «Toda función continua sobre un compacto es acotada.»

**2.11. Orden lógico.** Cada resultado usa solo lo ya establecido; sin referencias hacia adelante no anunciadas. [Halmos §4, §15]

## 3. Notación y símbolos

**3.1. Un símbolo, un significado.** Un símbolo tiene un único significado en toda la tesina (DA). Antes de introducir uno se consulta la tabla de símbolos. [Halmos §5; Higham §3.5; PE C]
Mal: *K* para ganancia de acoplamiento y para constante de resorte. Bien: *K_ij* acoplamiento y *k_e* rigidez.

**3.2. Definir antes o justo después del primer uso.** Todo símbolo se define en la oración donde aparece o la siguiente. Se refrescan con una palabra los símbolos que no aparecieron en varias páginas. [PE B; Higham §3.4]
Mal: «…con β fijo.» (β no definido). Bien: «…con la inversa de la temperatura β fija.»

**3.3. Nomenclatura estándar y convención de acoplamiento.** Se respetan convenciones del área (ε pequeño, i, j, k enteros, π, e constantes). La convención de acoplamiento es fija: `\dot\theta_i = \omega_i + \sum_j K_{ij}\sin(\theta_j-\theta_i-\alpha)`, sin 1/N y con −α; la normalización 1/N se introduce explícitamente cuando se tratan campos medios (GE; AR7.5). [Halmos §5; Higham §3.5; Audin 2.2]

**3.4. Letras congeladas y alfabeto planificado.** No usar una letra reservada para otra cosa (no `i` como índice si es imaginaria; no `z` de contador si hay números complejos). Antes de escribir se arma una tabla de alfabetos: escalares, vectores, matrices, conjuntos. [Halmos §5; Higham §3.9; Audin 2.2]

**3.5. Letras redondas y cursivas.** Variables en cursiva; funciones estándar, constantes, subíndices de texto y unidades en redonda (`\sin`, `\lim`, `\mathrm{ext}`, `\mathrm{d}`). Nombres de varias letras en redonda. [PE C; GE; Pérez Ortiz «Fórmulas»; Higham §3.9]
Mal: *sin θ*, *E_ext*. Bien: sin θ, *E*<sub>ext</sub>.

**3.6. Símbolos distinguibles.** No usar pares casi iguales (sombrero y tilde, X y X̃ para objetos distintos). No superíndice asterisco para óptimo si ya denota conjugado. [Higham §3.5]

**3.7. Palabras o símbolos (ver G35).** Se usa símbolo si la palabra es engorrosa o hace falta precisión; palabra si no ocupa más espacio. En prosa, ∀, ∃, ⇒ se sustituyen por «para todo», «existe», «entonces». No se comienza una oración con un símbolo ni se separan dos expresiones con solo una coma. [Higham §3.6, §3.9; Halmos §16; Audin ejercicios]
Mal: «Dado que ε > 0, δ > 0 existe.» Bien: «Dado ε > 0, existe δ > 0.»

**3.8. Lectura verbal constante.** Un mismo símbolo se lee siempre igual (∈ como «está en»; «para x en A, tenemos x ∈ B»). [Halmos §16]

**3.9. Paralelismo.** Fórmulas y enunciados semejantes se escriben igual; se evita invertir el orden de factores o variar palabras sin motivo (variación elegante). [Higham §3.8, §4.15]

## 4. Ecuaciones

**4.1. Puntuación gramatical (ver G34).** Las ecuaciones desplegadas son parte de la oración: coma o punto dentro del entorno, en redonda. Una ecuación recuadrada lleva la puntuación dentro. [PE C; Pérez Ortiz «Fórmulas»; Halmos §16; Higham §3.9]
Mal: `\dot\theta = \omega` sin punto al final de la frase. Bien: `\dot\theta = \omega.`

**4.2. Qué se despliega.** Se despliega lo que se numera, no cabe en línea o merece atención; lo demás va en línea. Solo se numeran las ecuaciones a las que se remite. [Higham §3.7; Halmos §16]

**4.3. Cortes de línea.** Antes de un operador binario en fórmula desplegada; después de relación u operador en línea. No dividir una fórmula entre páginas. Ecuaciones centradas. [Higham §3.7; Pérez Ortiz «Fórmulas»]

**4.5. Escribir hacia adelante.** Las deducciones se leen en el sentido de construcción («Dada ε, sea δ = …») solo si es inevitable; mejor desarrollar hacia adelante y explicar. [Halmos §15]

## 5. Experimentos, resultados, tablas y figuras

**5.1. Pregunta, diseño, resultado.** Cada experimento enuncia qué pregunta responde, con qué sistema, con qué condiciones; el resultado lleva cifra. El texto reporta lo hecho, no lo que habría convenido hacer. [Higham §6.9; Day cap. 8–9; Hernández §4]
Mal: «Se observó una mejora clara.» Bien: «La exactitud pasó de 0,71 a 0,86 al duplicar N (cinco semillas).»

**5.2. Reproducibilidad.** Reportar semillas, número de realizaciones, paso de integración, tolerancias, tipo de números aleatorios y hardware relevante; los parámetros completos van al apéndice. [Higham §6.9; Hernández §4 (aparatos); Wolfe §4]

**5.3. Métricas normalizadas y verificadas.** Errores relativos o normalizados, no valores dependientes de escala. Si se mide velocidad, se demuestra que el resultado es correcto. Las comparaciones se hacen entre métodos con la misma métrica y las mismas condiciones. [Higham §6.9]

**5.4. Datos representativos, no todos.** Se presentan resultados que informan, no cada corrida. Se incluyen también los resultados negativos y los que no encajan. [Day cap. 9; Hernández §3 (imprecisiones); Higham §6.9]
Mal: tabla con 100 corridas idénticas. Bien: media ± desvío sobre las 100.

**5.5. Hechos separados de interpretación y conjetura.** Resultados en capítulo o bloque de resultados; interpretación en la discusión; especulación marcada. Una cifra no se extrapola más allá del rango medido. [Higham §6.9; Day cap. 10; Hernández §4]

**5.6. Discusión que relaciona.** Señala principios y relaciones, excepciones y puntos sin resolver, concordancia con la literatura, consecuencias. No recapitula los resultados. [Day cap. 10]

**5.7. Tabla solo si hace falta.** No hay tabla para pocos datos; se resume en una oración. Se usan los dígitos significativos justos, unidades en el encabezado, sin columnas idénticas, comparaciones en columnas, pocas líneas (`booktabs`). [Day cap. 13; Higham §6.10; PE D; AR7.6]
Mal: `0,123456`. Bien: `0,12`.

**5.8. Figura solo si hace falta, y legible.** Se elige gráfico si importa la tendencia y tabla si importan los números. Ejes con magnitud y unidad, texto en español, leyenda legible, curvas distinguibles sin color solamente. [Day cap. 14; Higham §6.10; AR7.6]

**5.9. Leyenda autocontenida.** Condición, unidad, convención, fuente y significado de las marcas, de modo que se entienda sin leer el texto. Termina con punto. [PE D; GE; Pérez Ortiz «Puntos»; Day cap. 13–14]

**5.10. El texto comenta, no copia (ajustada a G21).** Una cifra de la tabla no se repite en el texto salvo que se interprete; se remite entre paréntesis («(tabla 3)»), no con «la tabla 3 muestra que…». [Hernández §4; Wolfe; Higham §6.10; PE D]

**5.11. Cada cifra es trazable.** Aparece igual en texto, tablas y apéndices, con el mismo número de decimales y con fuente en el repositorio (GE; AR7.4). [Higham §6.16 («cuidar los números»)]

**5.12. Magnitudes con unidad.** «rad», «Hz», «s», con espacio fino entre cifra y unidad; sistema SI, sin unidades anglosajonas. [AR7.4; Pérez Ortiz «Conversiones»]

## 6. Citas y bibliografía

**6.1. Toda idea ajena lleva cita.** Lo que no es conocimiento general ni resultado propio se cita, y el texto distingue lo previo de lo propio. Citar es abonar con testigos: autor, obra, página o teorema, verificable. [PE D; Eco V.3 (reglas 4, 10); Wolfe «Ponga en claro lo suyo»; Audin 2.4.4]

**6.2. Nombrar sin cita es una falta.** Si se menciona a un autor, va con `\citet`. Una cita por idea, sin acumular ni repetir en frases consecutivas. [AR7.7; Higham §6.11]
Mal: «Según Kuramoto el modelo se sincroniza.» Bien: «Según \citet{kuramoto1984}, el modelo se sincroniza.»

**6.3. Posición de la cita (ajustada a G38).** La cita parentética (`\citep`) no interrumpe la oración: «Este método resultó inestable (Jones, 2001)». Si el autor es sujeto, `\citet`. [Higham §6.11; Audin 2.3.6]
Mal: «Esto fue abordado por (Jones, 2001).» Bien: «Jones (2001) abordó esto.»

**6.4. Peso de la cita.** Al usar un resultado ajeno, se dice cuán profundo es y con precisión (capítulo, página, teorema). Si no se pudo verificar en la fuente, no se atribuye. [Higham §6.11; Eco V.3 reglas 7, 9]

**6.5. Sistema único (ajustada a G38).** Autor-fecha con natbib (`\citet`, `\citep`) y estilo `plainnat-es`, lista alfabética; ningún `\cite` numérico. [G§5.1; AR7.7; Higham §6.11]

**6.6. Fuente verificada.** No se inventa ni se completa de memoria. Se copia el dato de la fuente original, con todas las iniciales y el título sin alterar; si es de segunda mano, «citado en». [Higham §6.15; Hernández §8; Eco VI.2]

**6.7. Cada entrada citada y cada cita con entrada.** Se borran las entradas no citadas; se revisan las pendientes (`bib_dudosas.txt`, `bib_pendientes`). [Hernández §7; Higham §6.15; AR7.7]

**6.8. Formato de entradas.** Iniciales separadas por espacio; solo la primera palabra del título en mayúscula si se cita en español; topónimos en español; sin punto en abreviaturas de unidades; en la lista las páginas completas («244–248»). [Pérez Ortiz «Bibliografías», «Mayúsculas», «Números»]

**6.9. Citas textuales y paráfrasis.** La cita literal va entre comillas con fuente; la paráfrasis cambia estructura, no solo palabras. Un enunciado ajeno puede copiarse literal si se cita. [Eco V.3.2; Higham §6.16; Wolfe]

**6.10. Autores en el texto.** Solo por apellido, sin títulos ni adjetivos; ortografía correcta y en español los nombres clásicos. [Hernández §2.6; Audin 2.3.6]
Mal: «el ilustre Dr. Kuramoto». Bien: «Kuramoto (1984)».

## 7. Estilo científico en español

### 7.1. Voz y registro

**7.1.1. Impersonal con «se» o activa (ajustada a G28–G29).** «Se implementó», «la SVM alcanzó»; sin «yo»; plural modesto solo para decisiones de diseño o interpretaciones propias; nunca «nosotros» mayestático. Una excepción deliberada es «hagamos» o «veamos» con el sentido de autor y lector. «Este trabajo» es admisible como sujeto en la comparación final. [PE A; GE; AR7.1; Hernández §2.6; Pérez Ortiz «Impersonal»; Halmos §12; Audin 2.3.6]

**7.1.2. Evitar la pasiva con «ser» (ver G28).** «Se midió» o «el integrador resolvió», no «fue medido por». Evitar «estar siendo». [Audin 2.3.6; Day cap. 32; Pérez Ortiz «Voz pasiva»; Higham §4.4]
Mal: «La señal fue procesada por el filtro.» Bien: «El filtro procesó la señal.»

**7.1.3. Sobriedad.** Sin exclamaciones, puntos suspensivos, ironía, metáfora ni adjetivos ponderativos; sin coloquialismos rioplatenses («acá», «de acá en más»). No se anuncia que algo es «interesante» ni «sorprendente»; se dice qué muestra. [PE A; AR7.1; Eco V.2; Hernández §2.6; Higham §4.5]

**7.1.4. Conciso y preciso.** Una palabra corta y concreta antes que una larga y abstracta; sin perífrasis («llevar a cabo» por «hacer», «debido al hecho de que» por «porque»). [Hernández §3; Day cap. 33; Higham §4.25]
Mal: «Se procedió a la realización de la integración.» Bien: «Se integró.»

**7.1.5. Seguridad sin ceremonia.** Los límites y fracasos se dicen llanamente («no se logró», «la exactitud fue de 0,387»); sin atenuadores en cascada («parece que podría quizá…») ni excusas («no estamos calificados»). [GE; AR7.1; Eco V.6; Hernández §3; Day cap. 10]

**7.1.6. Sin referencia a procesos internos.** Ninguna mención a asistentes, indicaciones, generación automática, auditorías ni códigos de tarea («Actividad X.Y»); usar descripciones («revisión del código», «corrida anterior») (GE, AR7.1).

### 7.2. Tiempos verbales

**7.2.1. Presente para lo establecido, pretérito para lo hecho.** Presente para conocimiento consolidado, bibliografía y descripción de lo que un modelo es; pretérito para simulaciones, implementaciones y resultados propios; Resumen, métodos y resultados en pretérito; introducción y marco teórico en presente. [Day cap. 32; PE A; GE; AR7.2; Higham §4.30]
Mal: «El modelo de Kuramoto describió…» / «Se obtiene 0,92 en la prueba.» Bien: «El modelo de Kuramoto describe…» / «Se obtuvo 0,92.»

**7.2.2. Presente para figuras, tablas y estructura.** «La figura muestra», «el capítulo 4 expone». Se prefiere el presente al futuro para remitir a otras partes («se prueba en el teorema 3», no «se probará»). [AR7.2; Higham §4.30]

**7.2.3. Excepciones.** Resultados de cálculos y estadísticas en presente («estos valores son mayores, lo que indica…»); atribuciones («Smith demostró que…»). [Day cap. 32]

**7.2.4. Lo no hecho (ajustada a G41).** Se dice en una oración que no se hizo («no se midió», «no se ensayó»), sin marcadores de pendiente.

### 7.3. Léxico, anglicismos, términos

**7.3.1. Castellano si existe.** «Puesta al día» no *state of the art*; «exactitud» (*accuracy*); «prueba comparativa» o «referencia»; «descenso por gradiente»; «matriz de elementos», no «entradas»; «recta», no «línea»; «desfase»; «fijado»; «perturbación»; «punto por punto»; «enganche por inyección»; «en lugar de». Evitar «a nivel de» («en» o «a escala»). [PE A; GE; AR7.9; Audin 2.3.5; Pérez Ortiz «Extranjerismos»]

**7.3.2. Sin traducción consolidada, cursiva la primera vez.** *Equilibrium Propagation*, *whitening*, *solver*; después, redonda; o se reemplaza por una traducción con el original entre paréntesis. No hay guion tras «no» (*no determinista*). [GE; Pérez Ortiz «Cursiva», «Guion»; Hernández §2.7; Eco VI.1.2]

**7.3.3. Un término por concepto.** «Tanque LC activo», «oscilador de referencia», «fase perturbada»: no alternar sinónimos por variedad. Evitar también el eco de palabras de sentido distinto. [AR7.9; Higham §4.15, §4.20]
Mal: «el sistema… la red… el dispositivo… la plataforma» para lo mismo. Bien: «la red» siempre.

**7.3.4. Jerga evitable (ver G31).** Terminología técnica sí, tras definirla; jerigonza no («utilizar» por «usar» si no hay motivo; «efectuar»). «Caso» y «con respecto a» suelen sobrar. [Day cap. 33; Hernández §3]

**7.3.5. Términos con doble sentido.** «Significativo» solo con sentido estadístico; «robusto», «alternativa», «variable» y «problema» solo con su sentido preciso. [Higham §4.20; Day cap. 32]

**7.3.6. Abreviaturas.** Término completo la primera vez con la sigla entre paréntesis; no abreviar «capítulo», «figura», «ecuación» en el texto; sin siglas en título ni resumen; «p. ej.» con espacio. [Pérez Ortiz «Abreviaturas»; Higham §4.2]

**7.3.7. Palabras y expresiones vacías.** Se suprimen «cabe destacar», «es importante señalar», «en el panorama actual», «juega un papel crucial», «un amplio abanico», «sinergia», «profundizar», «sumergirse», «navegar», «en el mundo de», «innovador», «novedoso» sin referencia, «poderoso», «en resumen» o «en conclusión» al cierre de párrafo. «Hay» o «Es» como apertura débil («Es interesante notar que») se reescribe. [GE; AR7.1; Higham §4.5, §4.25; Day cap. 33]
Mal: «Es importante destacar que la red converge.» Bien: «La red converge.»

### 7.4. Gramática y puntuación

**7.4.1. «Sino» y «si no».** «No… sino…» para contraste; «si no» para la condición negada. «No solo… sino también» una sola vez, no como muletilla. [AR7.10; GE] Norma.
Mal: «Si no converge sino diverge». Bien: «No converge, sino que diverge; si no converge, se reduce el paso.»

**7.4.2. Gerundio.** Solo simultaneidad o modo; no gerundio de posterioridad («se integró el sistema, obteniéndose…») ni cadenas; el sujeto implícito del gerundio es el de la oración. Se reescribe con «y se obtuvo». [Higham §4.13 (participio colgante); Norma RAE]
Mal: «Se simuló la red, obteniéndose 0,9.» Bien: «Se simuló la red y se obtuvo 0,9.»

**7.4.3. Concordancia y antecedente.** Sujeto compuesto y «se» impersonal con el verbo correcto; el pronombre relativo con antecedente claro. El «que» definitorio sin coma, el explicativo con coma. Sin leísmo. [AR7.10; Audin 2.3.2; Higham §4.7, §4.20; Halmos §8]
Mal: «Se simuló la red con el integrador, el cual…» (¿red o integrador?). Bien: «Se simuló la red con el integrador, que…» con antecedente único.

**7.4.4. Coma.** No separa sujeto de predicado; no antes de «y», «o», «ni» con el mismo sujeto; sí alrededor de «es decir», «sin embargo», «por tanto». No usar coma donde va punto o punto y coma («Sea x, entonces…» es error). [Pérez Ortiz «Coma»; Higham §4.24; Audin 2.3.2]

**7.4.5. Paréntesis, rayas y dos puntos con moderación.** Sustituir por coma, otra oración o una frase aparte; no hay rayas con espacios; las rayas se cierran; sin guiones a la inglesa. No encadenar enumeraciones con «y» ni abusar de tríadas por ritmo. [AR7.10; GE; Pérez Ortiz «Guion largo»]

**7.4.6. Enumeraciones.** Elementos en forma paralela; en línea con a), b) y punto y coma; viñetas solo para listas reales (GE). [Higham §4.16; Pérez Ortiz «Punto y coma»]

**7.4.7. Párrafos.** Un párrafo, una idea; longitudes desiguales; frases cortas, sin períodos largos sin partir; repetir el sujeto antes que abusar de pronombres. [Higham §4.23; Eco V.2; Wolfe «El estilo»; Hernández §3]

**7.4.8. Tilde y ortografía.** «solo» sin tilde; monosílabos sin tilde; `lím`, `ínf`, `máx`, `mín` en redonda. [Pérez Ortiz «Acentuación», «Fórmulas»]

### 7.5. Cifras y formato

**7.5.1. Coma decimal; espacio fino en miles.** 0,14; `1\,200` solo desde cinco cifras (según PE: más de cuatro dígitos); años sin espacio. Entre PE y GE se aplica el umbral de PE. [PE C; Pérez Ortiz «Números»; AR7.4]

**7.5.2. Cifras y letras.** De un dígito en letras salvo con unidades o en tablas; «dos de doce»; ordinales: «1.º», «1.er»; décadas en letra. [PE C; Higham §4.21; Pérez Ortiz «Letras»]

**7.5.3. Porcentajes y unidades.** `38,7\,\%`; el símbolo de unidad con espacio fino y sin punto. Un decimal por magnitud, igual en todo el libro (AR7.4). [Pérez Ortiz «Cifras»]

### 7.6. Cursiva, comillas y otros signos

**7.6.1. Cursiva.** Términos extranjeros, definiciones (primera vez), títulos de libros y revistas; no para énfasis ni para ecuaciones. Negrita solo en títulos. [Hernández §2.7; Pérez Ortiz «Cursiva»; Eco VI.1.2; Higham §3.4]

**7.6.2. Comillas.** Latinas «…», inglesas para anidadas. Se evitan para énfasis; se prefiere la cursiva. Citas largas en bloque, sin comillas. [Pérez Ortiz «Comillas»; Eco VI.1.4]

**7.6.3. Mayúsculas.** Minúscula en referencias a partes («el capítulo 3», «el teorema 1.5» dentro de una oración corriente); sin mayúscula en nombres de disciplinas. [Pérez Ortiz «Mayúsculas»; Higham §6.16 admite mayúscula en referencias propias: se fija una convención y se mantiene]

**7.6.4. «Tabla» y «cuadro».** Se mantiene «tabla» por decisión del libro; se usa un único término en toda la tesina. [Pérez Ortiz «Tabla»; DA]

## 8. Decisiones vigentes del autor

Prohibiciones y reglas fijas, aplicables a todo el texto:
- No nombrar archivos, cuadernos, scripts ni rutas en el texto. Se describe el procedimiento; la trazabilidad va en un apéndice o en el repositorio. Mal: «según `experimento_3.ipynb`». Bien: «según la corrida de validación».
- Alcance: sin realización física (G41); sin motivación por consumo (G42); sin «competitivo» (G43); redes profundas fuera de la comparación (G44).
- Evitar «protocolo», «final» como versión (versión final, configuración final) y «robusto». Mal: «protocolo robusto». Bien: «procedimiento; error menor de 0,02 con 20 semillas». Los conceptos usan nombres descriptivos («procedimiento de entrenamiento», «versión entregada»).
- Sin «Esta sección…», «En esta sección…» como apertura.
- Pretérito para lo hecho y presente para lo establecido (7.2.1).
- Objetivos: general y específicos, con verbos precisos (1.7, G12–G13).
- Un símbolo, un significado (3.1).
- Ningún marcador de pendiente (1.11, G41).
- Solo la configuración que vale en los resultados; la única excepción es la Enmienda 2 del protocolo de comparación, que se declara (G45) junto con el análisis de sensibilidad.
- Sin mención a «auditoría», asistentes, «Actividad X.Y» ni códigos de tarea (7.1.6).
- «Apéndice» nunca «sección» para los anexos; «capítulo» y «sección» con la unidad correcta (1.10).

## 9. Lista de verificación por pasada

**Por párrafo.** 1) ¿Cada afirmación tiene cifra, sistema y condición, o cita? 2) ¿El tiempo distingue lo hecho de lo establecido? 3) ¿La cifra coincide con la fuente y con otras apariciones? 4) ¿Hay símbolo sin definir o con otro significado? 5) ¿Repite una tabla o figura que se puede remitir? 6) ¿Hay metatexto, frase prohibida, coloquialismo, gerundio de posterioridad o pasiva con «ser»? 7) ¿Remitir con `\ref` y con la palabra correcta (apéndice, sección, capítulo)? [AR7.11; Hernández §3 (lectura en voz alta)]

**Por capítulo.** Apertura sitúa el propósito; síntesis al final; cada sección tiene un objeto; no hay definiciones al comienzo sin uso; la matemática se lee en prosa; las figuras y tablas son necesarias y autocontenidas.

**Por documento.** Tabla de símbolos coherente; bibliografía completa y citada; sin marcadores de pendiente; resumen escrito al final y consistente con las conclusiones; una persona ajena lee la introducción y las conclusiones. [Halmos §6 (reescribir en espiral); Wolfe; Higham §9.3]
