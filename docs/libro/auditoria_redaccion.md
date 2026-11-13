# Auditoría de redacción del libro

Alcance: `docs/libro/` (resumen, caps. 1 a 5, apéndices A, B y C, tabla de símbolos, portada). Se revisaron ortografía y gramática, tiempos verbales, registro, estilo generado, anglicismos, cohesión, remisiones, formato de cifras y ecuaciones, y la separación cuerpo / apéndices.

Criterios: `docs/pautas_escritura.md` y `docs/libro/guia_estilo.md` (leídos completos por todos los agentes). Algunos agentes consultaron además los PDF de `docs/escritura_tesina/` (Pérez Ortiz sobre cursiva en términos extranjeros; Halmos sobre «sino»). Ningún hallazgo depende de una norma externa que no esté en las dos guías.

Estado: solo lectura. No se modificó ningún archivo del libro. Las decisiones se toman por ID en la columna «Decisión».

Severidad: **alta** = confunde el sentido, afirma como hecho lo pendiente o contradice otra parte; **media** = rompe una norma o deja ambigüedad; **baja** = pulido.

Nota de numeración: cada bloque tiene su prefijo (RB1 a RB6). Los IDs no se repiten entre bloques.

**Criterio sobre el montaje físico y los datos pendientes.** El montaje físico de XOR y sus mediciones se completan antes de entregar el trabajo, y el cierre del trabajo depende de ellos. Por eso el texto se escribe en el estado final que tendrá al entregarse, y los marcadores «[dato pendiente]» son huecos que se llenan con el dato real. Los hallazgos que dependen de ese estado no son errores del borrador: se tratan como **puntos de cierre** (ver la sección 9). Lo que sí sigue siendo error, y se corrige ahora, es cualquier cifra o resultado que se presente como medido sin tener salida que lo respalde.

Relación con la auditoría de contenido: varios hallazgos de redacción reflejan problemas de contenido ya señalados allí (montaje físico, cifras de MNIST-5, símbolos sobrecargados). Se referencian en la columna «Ver» cuando corresponde.

---

## 1. Resumen, introducción y capítulo 1 (RB1)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB1-001 | 00_resumen:1 | alta | tiempo verbal | «decodificó los cuatro patrones con exactitud [dato pendiente]»: afirma como hecho lo pendiente. Completar el dato o pasar a condicional. | R-01 | |
| RB1-002 | 00_resumen:10 (abstract) | alta | tiempo verbal | Igual que RB1-001 en inglés («decoding the four patterns with [figure pending] accuracy»). | R-01 | |
| RB1-003 | 01c:28 | alta | sentido | «se los aplicó a tres problemas»: son cuatro (XOR, Iris y dos subconjuntos de MNIST). | | |
| RB1-004 | 01c:42 vs 00_resumen:1 | alta | cohesión | MNIST-5 en circuito: «una muestra» frente a «cuatro de cinco». Unificar tras confirmar la cifra. | C1-08 | |
| RB1-005 | 01c:10 | media | formato | El objetivo general está en pasado; pautas (B) piden infinitivo: «Modelar, entrenar y validar…». | | |
| RB1-006 | 01c:28 | media | registro | «se extiende por asunción a Iris y a MNIST»: calco, y presenta la extensión como validación lograda. Reformular como suposición explícita. | | |
| RB1-007 | 01c:48 | media | tiempo verbal | «Este capítulo revisó…»: presente («revisa») como el resto del párrafo. | | |
| RB1-008 | 01c:52 | media | remisión | «en la sección~\ref{ap:resultados}»: es un apéndice. Usar «apéndice». | | |
| RB1-009 | 01c:50 | baja | gramática | «sección~\ref{cap:metodologia}--\ref{cap:modelado}»: plural («secciones»). | | |
| RB1-010 | 01c:40 | baja | léxico | «ablaciones» es calco del inglés. Usar «estudios de supresión de componentes» o marcar en cursiva. | | |
| RB1-011 | 01c:10 | baja | sentido | OE6 «redactar el documento final» es una tarea, no un objetivo. Quitarlo. | | |
| RB1-012 | 01a:5 | media | cita | \cite{csaba2020} atribuido a «un sistema óptico»: la fuente es de osciladores acoplados. Verificar la cita. | | |
| RB1-013 | 01a:11 | baja | cohesión | «La pregunta que organiza el trabajo, entonces, es si…»: «entonces» sin función. | | |
| RB1-014 | 01a:7 | baja | precisión | «la red hace lo mismo que una red de Hopfield»: es analogía de estructura. Usar «opera de forma análoga». | | |
| RB1-015 | 01_introduccion:5 | baja | léxico | «el estado del arte que precisa la brecha»: «que delimita la brecha». | | |
| RB1-016 | 01b:7 | baja | estilo | «Esta sección recorre cuatro líneas…»: apertura prohibida por la guía. Abrir con el contenido. | | |
| RB1-017 | 01b:16 | media | cita | «En neurociencia la reducción de fase tiene una motivación directa»: afirmación sin cita. Agregar la fuente. | | |
| RB1-018 | 01b:23 | media | afirmación absoluta | «ninguna ajusta los acoplamientos…»: universal no verificable. Acotar a «en la búsqueda bibliográfica de este trabajo». | | |
| RB1-019 | 01b:30 | media | cita | «Bengio y Fischer» sin \cite. Agregarla. | | |
| RB1-020 | 01b:48 | media | afirmación absoluta | «pero nunca las cuatro a la vez»: la frase siguiente ya lo acota. Quitar «nunca». | | |
| RB1-021 | 01b:14, 01b:28, 01c:42 vs 01a:7 | baja | terminología | «desfasaje» frente a «desfase». Usar una sola forma («desfase»). | | |

---

## 2. Fundamentos, capítulo 2 (RB2)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB2-001 | 02:5, 02b:14, 02b:316 | baja | anglicismo | «Equilibrium Propagation» sin cursiva en la primera aparición de cada capítulo. Usar \emph. | | |
| RB2-002 | 02:5 | baja | remisión | \ref{cap:entrenamiento} apunta a una sección distinta de la que usa 02b (\ref{sec:c6-ep}). Unificar. | | |
| RB2-003 | 02a:37 | baja | gramática | «una única solución $x(t)$ al menos en un intervalo finito»: falta la coma y el participio («definida al menos…»). | | |
| RB2-004 | 02a:63 | baja | registro | «considérese el flujo»: impersonal con «se». Usar «se considera el flujo». | | |
| RB2-005 | 02a:78, 02a:86 | media | formato | \label{subsec:descenso} y \label{subsec:linealizacion} quedan fuera de su encabezado: el \ref devuelve el número de sección anterior. Mover cada etiqueta. | | |
| RB2-006 | 02a:114 | baja | anglicismo | «desaceleración crítica, \emph{critical slowing down}»: usar un solo término castellano. | | |
| RB2-007 | 02a:166, 02b:283 | baja | ortografía | «observación» en minúscula frente a «Observación» con mayúscula. Uniformar. | | |
| RB2-008 | 02a:260–261 | media | cohesión | «se precisa como $a\gg\mu$ en la sección de Stuart--Landau más abajo»: remisión sin \ref. Y $a$, $\mu$ aparecen antes de definirse. | | |
| RB2-009 | 02a:297 | media | símbolo | $\bar\omega$ aparece sin definir; «se toma media nula» es elíptico. Definir $\bar\omega$ en el párrafo. | | |
| RB2-010 | 02a:297, 02a:431, 02a:456 | media | símbolo | $\varphi_i$ denota el marco rotante en 297 y la fase de Stuart--Landau en 431. Reservar $\varphi_i$ para Stuart--Landau y usar $\tilde\theta_i$ en 297. La frase de 02a:5 que dice que la notación no cambia debe corregirse. | | |
| RB2-011 | 02a:431–434 | media | definición | $a$ aparece en la ecuación sin definirse. Agregar «donde $a$ es el parámetro de bifurcación». | | |
| RB2-012 | 02a:480–483 | media | sintaxis | «tanto como perturbación… como entrenando desde cero»: sintaxis cruzada. Usar «tanto si se trata de… como si se entrena…». | | |
| RB2-013 | 02a:417 | baja | registro | «como heurística» con «de todos modos»: tono coloquial. | | |
| RB2-014 | 02a:418–419 | media | remisión | «el capítulo de resultados»: usar \ref{cap:experimentos}. | | |
| RB2-015 | 02a:444–445 | baja | tiempo verbal | «El trabajo opera…»: «Este trabajo opera…». | | |
| RB2-016 | 02a:377 | baja | terminología | «gaussiana de desvío $\sigma$»: «desviación típica». | | |
| RB2-017 | 02a:583–584 | alta | sentido | «ningún equilibrio es definido positivo sobre el toro»: lo definida positiva es la hessiana, no el equilibrio. | | |
| RB2-018 | 02a:591, 02a:615, 02c | alta | símbolo | $G$ designa el grafo (591), la matriz diagonal de conexiones a tierra (615) y los sesgos en 02c. Reservar $G$ para una sola cosa. | | |
| RB2-019 | 02a:545–553 | media | definición | $\btheta_F$ y $\btheta_I$ no se definen en la energía. Agregar la definición tras la ecuación. | | |
| RB2-020 | 02a:625–626 | baja | remisión | «descrito más arriba en esta sección (“Simetría de fase global”)»: metatexto. Usar \ref. | | |
| RB2-021 | 02a:641 | baja | símbolo | $\ell_m$ frente a $\ell_k$ fijado en 02a:18. Usar $\ell_k$. | | |
| RB2-022 | 02a:666–667 | baja | registro | «o sea de los pesos»: «es decir, de los pesos». | | |
| RB2-023 | 02a:677 | alta | sentido | «la capacidad acotada: los patrones almacenables crecen linealmente»: «acotada» se lee como cota superior y dice lo contrario. Usar «limitada». | | |
| RB2-024 | 02a:537–538 | baja | símbolo | $x$ es la variable de estado (32) y el dato de entrada (538). Usar $\xi$ para la entrada. | | |
| RB2-025 | 02a (final) | media | cierre | El capítulo termina sin síntesis; la síntesis aparece solo en 02b. Agregar un párrafo de cierre sin metatexto. | | |
| RB2-026 | 02b:9, 02b:352 | baja | acrónimo | «retropropagación (BP)» se define dos veces. En 352 usar solo «BP». | | |
| RB2-027 | 02b:147, 157, 286 vs 178, 02a:557 | media | término | «sesgo» designa el sesgo de estimación ($O(\beta)$) y los parámetros $b_i$. Llamar «sesgo de estimación» al primero. | | |
| RB2-028 | 02b:147–150 | baja | estilo | Oración con paréntesis múltiples. Dividir. | | |
| RB2-029 | 02b:167–168 | media | tiempo verbal | «que es el que se usa en los experimentos de este trabajo»: pretérito («se empleó»). | | |
| RB2-030 | 02b:263–264 | media | tiempo verbal | «Los experimentos de este trabajo usan la versión…»: «emplearon». | | |
| RB2-031 | 02b:347 | media | tiempo verbal | «La implementación usa β finito… y no verifica la definitud»: pretérito («empleó», «no verificó»). | | |
| RB2-032 | 02b:297–301 | media | sintaxis | «con relajación truncada, el régimen real de las simulaciones, no están cubiertas»: concordancia ambigua. Reescribir la oración. | | |
| RB2-033 | 02b:308, 312–327 | media | estructura | La «Síntesis de la formulación» está a mitad de capítulo; el anuncio «lo que sigue aquí es…» es metatexto. Mover la síntesis al final o renombrarla. | | |
| RB2-034 | 02b:250, 263 | baja | remisión | \ref{cap:metodologia} es un capítulo, no una sección: «El capítulo…». | | |
| RB2-035 | 02b:354 | media | sintaxis | «difieren en el entrenamiento, en si el sustrato podría ejecutarlo»: reescribir para que el objeto sea claro. | | |
| RB2-036 | 02b:349 | baja | registro | «Interesa para una realización física, donde…». | | |
| RB2-037 | 02b:356–359 | baja | registro | «qué tan bien se sostiene» y «qué tanto ayuda»: «en qué medida». | | |
| RB2-038 | 02c:5–6 | baja | estilo | «Esta sección describe el esquema adoptado…»: apertura prohibida. | | |
| RB2-039 | 02c:11 | baja | sintaxis | «una conexión directa de la entrada y hacia la salida en cada capa»: ambigua. | | |
| RB2-040 | 02c:11 | baja | estilo | Oración de más de 90 palabras. Partir en dos. | | |
| RB2-041 | 02c:15 | baja | redundancia | «a lo sumo un máximo $\Delta_{\max}$»: «no supera». | | |
| RB2-042 | 02c:27 | baja | gramática | «con que se entrenó»: «con la que». | | |
| RB2-043 | 02c:29 | alta | símbolo | $z$ aparece sin definirse. Usar el símbolo ya definido o definirlo. | | |
| RB2-044 | 02c:31 | baja | ambigüedad | «salvo la que cruza el umbral»: agregar «del presupuesto». | | |
| RB2-045 | 02c:33 | media | sintaxis | Oración con dos cláusulas unidas por coma. Partir en dos. | | |
| RB2-046 | 02c:39 | baja | remisión | «descrito más arriba en esta sección» y «como se definió más arriba»: usar \ref. | | |
| RB2-047 | 02c:39 | baja | ambigüedad | «ubica junto al anterior»: el antecedente no es claro. Nombrarlo. | | |
| RB2-048 | 02c:39, 6, 22, 31 | baja | símbolo | $\rho_0$ choca con $\rho$ (02a:519). $\mu_{1..3}$ choca con $\mu$ de Stuart--Landau. Cambiar uno de cada par. | | |
| RB2-049 | 02c:41 | alta | sentido | «$5L_{\max}-1$ unidades de cruce» seguido de una enumeración que suma $5L_{\max}$. Corregir a $5L_{\max}$. | E-01 | |
| RB2-050 | 02c:41 | baja | sintaxis | «se eligió sobre el cruce por coordenada»: «frente al». | | |
| RB2-051 | 02c:41 | baja | sintaxis | «con $n_{\mathrm{geno}}$ la longitud…»: «siendo». | | |
| RB2-052 | 02c:41 | baja | estilo | Párrafo con enumeración de seis bloques entre paréntesis. Pasar a lista o tabla. | | |
| RB2-053 | 02c:43–46 | media | cohesión | La variante NSGA-II se describe como parte del esquema, pero 02c:25 dice que no lo es. Reformular. | | |
| RB2-054 | 02c:25 | baja | estilo | «Esta última sí se implementó»: el «sí» enfático roza el registro informal. | | |

---

## 3. Implementación, capítulo 3 (RB3)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB3-001 | 03_implementacion:5 | baja | registro | «Este capítulo describe lo que se hizo»: «presenta el trabajo realizado». | | |
| RB3-002 | 03a:9 vs 03a:361 | alta | estado | «no se midió ningún sistema físico» frente a «OE5 en simulación y en el montaje físico de XOR». Indicar que el montaje está construido sin mediciones, o que está pendiente. | R-01 | |
| RB3-003 | 03a:396–398 | alta | estructura | Falta el encabezado de sección de modelado; la referencia de 03a:7 apunta a la subsección equivocada. Insertar encabezado. | | |
| RB3-004 | 03a:218, 244, 292, 330 | alta | cohesión | Minilotes: la jerárquica usa minilotes de 200, pero otros tres pasajes dicen lote completo o «no hay minilotes». Verificar el código y unificar. | S-06 | |
| RB3-005 | 03a:119 | alta | cifra | «desvío entre 0,4 y 0,9»: la tabla da 0,9; 0,7; 0,5; 0,5. Corregir a «entre 0,5 y 0,9». | S-05 | |
| RB3-006 | 03a:188 | alta | sobregeneralización | «Todas las redes llevan sesgo, ya que sin él la lectura absoluta no puede resolver XOR»: no vale fuera del régimen de la proposición. Acotar. | | |
| RB3-007 | 03a:92–93 | media | puntuación | Ecuación seguida de «y el costo es…»: falta la coma tras \end{cases}. | | |
| RB3-008 | 03a:101–102 | media | puntuación | Ecuación seguida de «La lectura es absoluta:»: puntuar la ecuación. | | |
| RB3-009 | 03a:114 | media | gramática | «el oscilador de referencia… al que se acoplan… todos los osciladores»: ambigua. Separar con comas. | | |
| RB3-010 | 03a:37 | media | anglicismo | «(\emph{whitening})»: dar el término castellano («blanqueo») y el original entre paréntesis. | | |
| RB3-011 | 03a:235 | media | afirmación no medida | «la variabilidad por partición, que es mayor»: no se midió. Decir que no se estimó y puede ser mayor. | | |
| RB3-012 | 03a:240 | media | cifra | «dos órdenes de magnitud por debajo»: η=0,02 frente a 0,6–1,5 es de 30 a 75 veces menor. | S-10 | |
| RB3-013 | 03a:394 | media | exactitud | «MNIST con entrada reducida por PCA»: la jerárquica usa promediado en bloques. Citar ambos. | | |
| RB3-014 | 03a:433 vs 494 | alta | cohesión técnica | Se dice que el RK de paso fijo evalúa CasADi, y que el de análisis del paso es numpy. Aclarar qué integrador usa cada etapa. | | |
| RB3-015 | 03a:172 | media | lógica | «El oscilador de tierra está en todas las redes por una simetría de la energía»: la simetría motiva el sesgo, no obliga al oscilador. Unificar «tierra»/«referencia». | | |
| RB3-016 | 03a:179, 183 | baja | símbolo | φ y D sin definir en ese párrafo. Definirlas o remitir a la ecuación. | | |
| RB3-017 | 03a:188 | baja | cifra | «tres decisiones»: la tercera es una alternativa no usada. | | |
| RB3-018 | 03a:264, 398; 03b:1, 3, 106, 114 | media | estilo | Aperturas «Esta sección…» en seis lugares, prohibidas por la guía. Reescribir con el objeto como sujeto. | | |
| RB3-019 | 03a:325 | baja | término | «Esquinas degeneradas del toro»: definir «toro» en la primera mención. | | |
| RB3-020 | 03a:339 | baja | símbolo | $J(a)$ aparece sin definir en el bloque. Remitir a su definición. | | |
| RB3-021 | 03a:410, 471 | baja | metatexto | «una auditoría contra el capítulo teórico detectó…»: describir la acción sin narrar el proceso. $x(t)$ en 471 no está definido. | | |
| RB3-022 | 03a:433 | baja | gramática | «se eligió por la diferenciación exacta, que aprovechan…»: relativo ambiguo. | | |
| RB3-023 | 03a:225, 138 | baja | formato | «semillas de $0$ a $11$»; «entre $0{,}3$ y $2$»: números de un dígito en letras. | | |
| RB3-024 | 03a:437, 455 | media | tiempo verbal | Resultados propios en presente («tarda», «crece», «pasa»): pretérito. | | |
| RB3-025 | 03a:448 | media | afirmación | «Lo que no cambia es la conclusión sobre la escala»: el texto admite que no se repitió la prueba completa. Acotar. | S-11 | |
| RB3-026 | 03a:457–462 | media | figura | Leyenda con rótulos en inglés y nota «tal como se generó la figura». Regenerar en español. | | |
| RB3-027 | 03a:455 | baja | estilo | «de modo que el resultado es el esperable»: explicar el motivo físico. | | |
| RB3-028 | 03a:464 | media | sobregeneralización | «la heterogeneidad afecta la rigidez acumulada»: con tres semillas y una red, «sugiere». | | |
| RB3-029 | 03a:464 | baja | unidad | «con dispersión $4$»: falta la unidad. | | |
| RB3-030 | 03a:487 | baja | estilo | «no hay un único punto de verdad»: jerga. Reformular. | | |
| RB3-031 | 03a:501 | media | gramática | Falta el verbo en la frase de cierre («…y el análisis del paso, que el paso fijo óptimo…»). Completar. | | |
| RB3-032 | 03b:3, 44, 76 | media | cita | EP, Sakaguchi--Kuramoto y la ecuación de Kuramoto en primera aparición sin \cite. Agregar \cite{scellier2017}, \cite{sakaguchi1986}, \cite{kuramoto1984}. | | |
| RB3-033 | 03b:1, 108 | baja | estilo | Rayas en «no es si puede oscilar --eso lo hacen…-- sino». Usar comas. | | |
| RB3-034 | 03b:10, 114 | alta | cifra | «siete familias» frente a nueve filas en la tabla. Corregir a «nueve» o explicar la agrupación. | S-03 | |
| RB3-035 | 03b:34 | alta | coherencia con tabla | «en todas las familias revisadas, los pesos se programan mediante un lazo externo»: la tabla dice «fija», «intrínseca» y «limitada» para tres de ellas. Acotar. | | |
| RB3-036 | 03b:36 | media | vaguedad | «transferencia incorrecta de los pesos entrenados»: describir el fallo o citarlo. | | |
| RB3-037 | 03b:36 vs tabla | media | coherencia | «conductancia siempre positiva» frente a «signo parcial» en la tabla. Unificar. | | |
| RB3-038 | 03b:59–64 | alta | ecuación | «x₀² = 3g₁/g₃»: la derivación da g₁/(3g₃). Coincide con S-01 de contenido. | S-01 | |
| RB3-039 | 03b:86 | media | anglicismo | «clampeadas», «injection locking», «tierra o sesgo», «de amplitud bastante mayor». Usar «fijadas», «enganche por inyección», «referencia o sesgo», «mayor». | | |
| RB3-040 | 03b:101 | alta | estado | «Esta es la cantidad que el montaje de dos osciladores mide directamente»: el montaje no tiene resultados. Usar futuro o condicional. | R-01 | |
| RB3-041 | 03b:108 | alta | estado | «Las mediciones completas sobre esos circuitos… están en la sección»: son simulaciones de netlists, no mediciones. Quitar «completas» y «mediciones». | R-01 | |
| RB3-042 | 03b:108 | media | formato | Rutas de archivo (\texttt{docs/spice/…}) en el cuerpo; «chequear»; «netlists» sin cursiva. Trasladar rutas a nota o apéndice. | | |
| RB3-043 | 03b:110, 114 | alta | estado | «se repitió el mismo plan… (\textbf{[dato pendiente]})» y «el montaje físico de XOR… ya están hechos»: pendiente presentado como hecho. | R-01 | |
| RB3-044 | 03b:110 | alta | marcas | «\textbf{[Pendiente]} decidir…» y «\textbf{[dato pendiente]}»: notas de trabajo dentro del cuerpo. Sacarlas. | | |
| RB3-045 | 03b:114 | media | sobregeneralización | «por ser el único que admite una reducción de fase cerrada»: acotar a los revisados en la tabla. | | |
| RB3-046 | 03b:3, 44, 86 | baja | terminología | «tanque RLC activo», «tanque LC con resistencia negativa», «tierra o sesgo». Unificar a «tanque LC activo» y «oscilador de referencia». | | |

---

## 4. Resultados, capítulo 4 (RB4)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB4-001 | 04_resultados:5 | alta | estado | «los resultados del montaje físico» y «contrasta lo simulado con lo implementado»: el montaje no tiene datos. Escribir en condicional. | R-01 | |
| RB4-002 | 04_resultados:5 vs 04a:9 | media | cohesión | Tablas completas en «el apéndice~\ref{ap:parametros}» aquí y en \ref{ap:resultados} en 04a. Unificar. | | |
| RB4-003 | 04a:7 | media | cohesión | Enumeración «de XOR a MNIST» omite Iris y la validación RLC. Corregir. | | |
| RB4-004 | 04a:9, 75, 97, 122, 186, 290, 304 | media | remisión | «en la sección~\ref{ap:resultados}»: son apéndices. Cambiar a «apéndice». | | |
| RB4-005 | 04a:96, 75, 89, 304, 363, 380, 387 | media | formato | Números de un dígito con numeral («$4$ entradas», «$2$ de $12$», «$3/8$», «$0$ de $30$»): en letras y en prosa. | | |
| RB4-006 | 04a:89 vs 177 | alta | sentido | «la limitación es de capacidad y no del mecanismo»; más abajo se dice que no se investigó la causa. Atenuar. | | |
| RB4-007 | 04a:218 | alta | comparación inválida | Búsqueda por capas comparada con «misma receta» (80 épocas, η=1,2 frente a 20 épocas, η=0,5). No es la misma receta. | | |
| RB4-008 | 04a:216, 145 | media | sobrecaracterización | «no es un efecto de la penalización sino de una señal ruidosa»: un experimento de control. Atenuar a «sugiere». | | |
| RB4-009 | 04a:304 | alta | contradicción | «Con la mejor semilla, XOR y XNOR son… las funciones con tasa más baja»: la mejor semilla llega a 1,00. Reformular como tasa de éxito. | | |
| RB4-010 | 04a:304 | media | estilo | «el síntoma más visible de que ambas requieren…»: prudencia («compatible con»). | | |
| RB4-011 | 04a:371 | media | criterio | «las dieciséis se resolvieron con exactitud perfecta»: indicar que es la mejor de las treinta semillas. | R-21 | |
| RB4-012 | 04a:371, 451 | media | causalidad | «Hicieron falta varias decenas de semillas porque…» y «de ahí que…»: explicaciones no contrastadas. Usar «sugiere». | | |
| RB4-013 | 04a:375 | media | registro | «De acá en más», «Acá la pregunta es otra», título «Una aclaración de método»: rioplatense coloquial. Corregir. | | |
| RB4-014 | 04a:380 vs 421 | media | coherencia | «se reporta solo media y desviación» frente a la fracción que llega a 1,0 en 421. Acotar a la arquitectura mínima. | | |
| RB4-015 | 04a:417 | media | generalización | «decreció de forma monótona, sin excepciones, para cualquier patrón»: solo cuatro patrones de una red. | | |
| RB4-016 | 04a:421 | media | sobrecaracterización | «Esto confirmó… que perder la estructura tuvo un costo medible»: «sugiere». | | |
| RB4-017 | 04a:387 | baja | estilo | Contraste retórico con «un esquema que tolera dispersión hasta un punto». Eliminar. | | |
| RB4-018 | 04a:122 | media | cifra | 0,880 − 0,747 = 0,133: corregir a 0,13. | R-05 | |
| RB4-019 | 04a:108 | baja | formato | «La diferencia de 0,010 son tres imágenes»; «77,00 %» frente a la tabla con un decimal. | | |
| RB4-020 | 04a:207 | baja | cifra | «0,563 en vez de 0,74»: 0,737 en la misma red (209). | G-03 | |
| RB4-021 | 04a:179 | media | sentido numérico | La diferencia de 0,085 se compara con un semiancho de 0,04, pero hay dos medidas: el criterio es la suma, 0,08. | | |
| RB4-022 | 04a:177, 179 | media | repetición | Valores de tab:c7-sin-io repetidos en el texto. Remitir a la tabla y dejar la lectura. | | |
| RB4-023 | 04a:304 | media | repetición | Valores de tab:c7-booleanas repetidos. Remitir. | | |
| RB4-024 | 04a:380, 387 | media | repetición | Valores de tab:c8-rlc-omega repetidos. Remitir. | | |
| RB4-025 | 04a:419 | baja | repetición | Valores de tab:c8-rlc-sakaguchi repetidos. Remitir. | | |
| RB4-026 | 04a:286 | media | código de tarea | Nombres de cuaderno y script con código de tarea en el cuerpo. La guía los prohíbe. Usar nombres descriptivos y mover rutas a nota. | | |
| RB4-027 | 04a:96 | baja | precisión | «tomadas por versicolor»: «clasificadas como». | | |
| RB4-028 | 04a:159 | baja | gramática | «de modo que toda influencia… pasa»: subjuntivo «pase». | | |
| RB4-029 | 04a:254 | baja | gramática | «resultó de 0,26 rad»: «fue». | | |
| RB4-030 | 04a:318–320 | media | cifra | Reejecución 0,580 y 0,730 frente a 0,575 y 0,735 en la misma red. Aclarar cuál es cuál. | R-07 | |
| RB4-031 | 04a:391, 432, 399–402 | baja | formato | «vs.» en títulos; guion en rangos. Usar «frente a» y guion largo. | | |
| RB4-032 | 04a:304 vs 296 | baja | formato | «1,00» frente a «1,000» en la misma tabla. Unificar. | | |
| RB4-033 | 04a:108, 145, 186, 318 | media | formato | Separador de miles inconsistente entre pautas (desde cinco dígitos) y guía. Decidir una regla. | | |
| RB4-034 | 04a:7, 9 | baja | término | «reejecutar», «reejecución» (más de veinte veces). Usar «nueva ejecución». | | |
| RB4-035 | 04a:216–218 | baja | estilo | Paréntesis anidados. Separar en oraciones. | | |
| RB4-036 | 04b:7 | alta | estado | «en un montaje físico construido para la red XOR»: sin datos. Mismo caso que RB4-001. | R-01 | |
| RB4-037 | 04b:7 | media | sobrecaracterización | «se decidió no construirlo y asumir, a condición de que XOR confirme…»: decisión condicionada a un pendiente. Reformular. | | |
| RB4-038 | 04b:12 | alta | concepto | «período libre medido de 1 005,17 Hz»: es una frecuencia. Corregir en 04b:12 y 04b:116. | | |
| RB4-039 | 04b:17 | media | ambigüedad | «Se armaron dos tanques»: son simulaciones. Decir «se simularon». | | |
| RB4-040 | 04b:19 | media | sobrecaracterización | «la proporcionalidad que predice $K_c=|\Delta\omega|/2$»: solo se verifica la proporcionalidad. | | |
| RB4-041 | 04b:64, 67–73 | alta | estado y metatexto | Montaje presentado como construido, instrucción de edición («Reemplazar lo siguiente…») y seis marcas «[pendiente]». Reescribir y sacar las marcas. | R-01 | |
| RB4-042 | 04b:73 | media | sentido | El contraste con especialistas es una tarea futura, no un ítem de protocolo. Moverlo a conclusiones en futuro. | | |
| RB4-043 | 04b:79 | media | sentido | «solo cambian los pesos, no la topología ni los componentes»: los resistores se recalculan. Corregir. | | |
| RB4-044 | 04b:79 | media | anglicismo | «vecinos clampeados»: «fijados». | | |
| RB4-045 | 04b:79 | media | formato | «De $200$ semillas… $7$ (AND) y $10$ (OR)»: en letras. | | |
| RB4-046 | 04b:101 | media | término | «arquitecturas igualmente correctas»: son soluciones (pesos) de una misma arquitectura. | | |
| RB4-047 | 04b:42, 101, 106, 111 | media | formato | «($4/4$)», «(3/4)», «($3/3$)», «($4/5$)»: en prosa. | | |
| RB4-048 | 04b:101 | baja | claridad | «el resultado pasó a ser perfecto en los dos casos»: no se dice el resultado de OR con el primer criterio. Explicitar. | | |
| RB4-049 | 04b:111 | alta | cifra | MNIST-5 «software 0,717» no coincide con 0,747 / 0,737 de 04a. | G-02 | |
| RB4-050 | 04b:111 | baja | redundancia | «clasificó cuatro de las cinco muestras… coincidiendo»: reformular. | | |
| RB4-051 | 04b:116 | alta | magnitud | «la impedancia que cada fuente debe entregar»: es corriente (8 mA). Corregir en las dos ocurrencias. | | |
| RB4-052 | 04b:116 | alta | estado | «Sobre esa base se construyó un montaje físico… cuyos resultados completan esta sección»: pendiente como hecho. | R-01 | |
| RB4-053 | 04b:7, 64, 116 | media | ubicación | Rutas del repo y valores de componentes en el cuerpo. Mover la tabla de valores a un apéndice. | | |
| RB4-054 | 04b:70 | baja | gramática | «con la misma tabla que la~\ref{tab:c8-hw-xor}»: «misma estructura que la tabla». | | |
| RB4-055 | 04b:93 | baja | formato | «$-0{,}00$» y «$+3{,}14$» en una tabla: escribir «0,00» y «π». | | |
| RB4-056 | 04c:1 | alta | texto de trabajo | El archivo es una instrucción de redacción («[Sección a completar…]»). Quitarlo del libro o dejar una nota de estado. | R-01 | |
| RB4-057 | varios (04a:216; 04b:79) | baja | estilo | Cuatro niveles de paréntesis en una frase. Separar oraciones. | | |
| RB4-058 | 04a:9 vs 108 | baja | cohesión | «Toda exactitud se calculó con una sola semilla» y cifras con 30 o 12. El texto ya lo acota; revisar que cada cifra cumpla. | | |

---

## 5. Discusión y conclusiones, caps. 4d y 5 (RB5)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB5-001 | 04d:7 | baja | estilo | «Esta sección los interpreta con una regla»; enumeración de ocho bloques repetida del índice. Reducir. | | |
| RB5-002 | 04d:12 | media | cifra | «superó con claridad el azar en los tres problemas» enumera cuatro. Aclarar «(XOR, Iris y MNIST, este último en dos variantes)». | | |
| RB5-003 | 04d:14 vs 05:20, 04d:108 | alta | contradicción | «no se midió ningún dispositivo físico» frente a un montaje que «decodificó los cuatro patrones». Reconciliar. | R-01 | |
| RB5-004 | 04d:91 vs 05:18 | alta | contradicción | El OE4 incluye $\omega_i$ en 04d y no en 05. Verificar el enunciado real del OE4 y alinear. | | |
| RB5-005 | 04d:40 | media | cita | «por debajo de lo que reportan las redes convencionales»: sin cifra ni referencia. Citar o acotar. | | |
| RB5-006 | 04d:40 | baja | anglicismo | «punto a punto»: «punto por punto». | | |
| RB5-007 | 04d:47 | media | lógica | «Por eso la reducción impone un techo a 30 componentes»: con 100 componentes la exactitud sube. Corregir. | | |
| RB5-008 | 04d:53 | baja | formato | «de tipo el ganador se lleva todo cuando»: término entre comillas. | | |
| RB5-009 | 04d:53 | media | cita | «es el modo de falla típico»: generalización sin cita ni número de casos. Citar o rebajar. | | |
| RB5-010 | 04d:57 vs 64 | media | cohesión | «en el límite del ruido» (diferencia 0,10) frente al criterio de 0,05 del mismo capítulo. Hacerlos coherentes. | | |
| RB5-011 | 04d:62, 71 | media | metatexto | «la auditoría previa», «La auditoría halló»: describir sin nombrar el proceso. | | |
| RB5-012 | 04d:73 | media | registro | «muestra que con un presupuesto corto…»: una semilla y una partición. Usar «sugiere». | | |
| RB5-013 | 04d:73 | baja | estilo | «el panorama es otro»: «el resultado cambia». | | |
| RB5-014 | 04d:38, 77 | baja | registro | «no dice nada sobre»: coloquial. Usar «no permite estimar». | | |
| RB5-015 | 04d:86 | media | tiempo verbal | Presenta como propiedad probada la invariancia de la lectura diferencial, que no se ensayó. Acotar. | | |
| RB5-016 | 04d:93 | media | cifra | «más de dos órdenes de magnitud» en η: factor 75. Corregir. | S-10 | |
| RB5-017 | 04d:95 | media | gramática | «Eso fija la escala de K pero deja pendiente que…»: reescribir. | | |
| RB5-018 | 04d:104 | baja | léxico | «con mucha cola» → «cola pesada». | | |
| RB5-019 | 04d:104 | baja | claridad | «una mezcla faltante en los índices»: describir el error exacto. | | |
| RB5-020 | 04d:112 | media | anglicismo | «proxy de fidelidad reducida»: «indicador indirecto». | | |
| RB5-021 | 04d:117 | media | gramática | «por eso se leyeron con una sola salvedad común:» seguido de cuatro elementos. Corregir a «cuatro». | | |
| RB5-022 | 04d:108 | baja | gramática | «se redujo con PCA con parámetros ajustados»: coma tras «PCA». | | |
| RB5-023 | 04d:31 vs 05:22 | baja | terminología | «transporte de la transpuesta de los pesos» frente a «sin transposición». Unificar. | | |
| RB5-024 | 04d:75 | baja | claridad | «sesgo de promoción sucesiva»: «selección sucesiva». | | |
| RB5-025 | 05:7 | baja | formato | «El objetivo general fue modelar…»: infinitivo. | RB1-005 | |
| RB5-026 | 05:7 | baja | remisión | «su sección~\ref{cap:discusion}»: verificar si es capítulo. | | |
| RB5-027 | 05:16 | alta | pendiente como dato | «en MNIST-10 al mejor valor de prueba… [dato pendiente]»: completar con 0,26 (cifra del capítulo de experimentos) o marcar el estado. | | |
| RB5-028 | 05:16 | media | cifra | MNIST-5 con 0,737 y 0,857 sin indicar corrida; 04d usa 0,747. Indicar corrida. | C1-01 | |
| RB5-029 | 05:16 | baja | formato | «treinta componentes» frente a «$30$ componentes». Unificar. | | |
| RB5-030 | 05:20 | alta | pendiente como resultado | «Cumplido para XOR» y «decodificó… [dato pendiente]». El OE5 no puede darse por cumplido sin el dato. | R-01 | |
| RB5-031 | 05:27 | alta | pendiente como resultado | «el montaje físico de XOR decodificó los cuatro patrones [dato pendiente]». Quitar «decodificó». | R-01 | |
| RB5-032 | 05:32 | alta | pendiente como validación | «y por un montaje físico de XOR» en la lista de validaciones hechas. | R-01 | |
| RB5-033 | 05:27 vs 05:20, 05:29 | media | repetición | Lista de cifras repetida casi literal. Dejar el detalle en 05:20 y remitir. | | |
| RB5-034 | 05:22 | baja | gramática | «exactitud 1 en ocho semillas de ocho»: «en las ocho semillas». | | |
| RB5-035 | 05:22 | media | estado | «La redacción del documento… se cumplió»: está en curso. Reformular o quitar del OE6. | | |
| RB5-036 | 05:37 | media | cohesión | Decisión metodológica dentro de Trabajo futuro. Pasarla a conclusiones o formularla como propuesta condicional. | | |
| RB5-037 | 05:37 | baja | léxico | «agnosticismo del desarrollo frente al sustrato»: «independencia». | | |
| RB5-038 | 05:37 | baja | gramática | «de los revisados y descartados en esa sección»: «de los descartados». | | |
| RB5-039 | 05:41 | media | remisión | «la sección~\ref{ap:ep-continuo}»: es un apéndice. | | |
| RB5-040 | 05:41 | baja | redundancia | «MNIST completo y con más clases»: MNIST ya tiene diez clases. Quitar. | | |
| RB5-041 | 05:43 | media | formato | «continua --por ejemplo…--, leyendo»: rayas con espacios mal formadas. Usar comas. | | |
| RB5-042 | 05:43 | baja | gramática | «en vez de con la regla»: «en lugar de la regla». | | |
| RB5-043 | 05:45 | media | cierre | El último párrafo del libro termina en una limitación, no en síntesis. Cerrar con síntesis de aportes. | | |
| RB5-044 | 05:24 | baja | gramática | «no a los tres problemas por igual»: «no se extendió por igual». | | |

---

## 6. Apéndices A, B y C, y tabla de símbolos (RB6)

### 6.1. Apéndice A (deducciones)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB6-001 | ap_ded:38 | baja | tiempo verbal | «Para la primera se usó que»: presente en pasos de prueba, como en las líneas vecinas. | | |
| RB6-002 | ap_ded:58–60 | media | gramática | «son transpuestos de un escalar: coinciden»: reescribir. | | |
| RB6-003 | ap_ded:79, 422 | media | cita | «LaSalle asegura…» sin \cite. Agregar \cite{lasalle1976}. | | |
| RB6-004 | ap_ded:61 | media | símbolo | $\Phi$ no está definido en el apéndice ni en la tabla. | | |
| RB6-005 | ap_ded:112 | baja | formato | «(Sección~\ref{…})»: minúscula. | | |
| RB6-006 | ap_ded:127–128 | media | registro | «que es el punto que importa»: «que es el caso que interesa». | | |
| RB6-007 | ap_ded:345–348 | baja | estilo | Paréntesis con una alternativa. Oración aparte. | | |
| RB6-008 | ap_ded:387–388 | baja | estilo | Paréntesis con «por ejemplo». Separar. | | |
| RB6-009 | ap_ded:395 | baja | estilo | «Esta sección formula Equilibrium Propagation»: apertura prohibida. | | |
| RB6-010 | ap_ded:391, 395 | baja | anglicismo | Equilibrium Propagation sin cursiva en la primera aparición del apéndice. | RB2-001 | |
| RB6-011 | ap_ded:426–427 | media | cohesión | «la detención completa entre ambos»: referente ambiguo. Reformular. | | |
| RB6-012 | ap_ded:415–517 | media | término | «nudged», «nudging»: usar «perturbada», «perturbación de salida», como en ap_parametros. | | |
| RB6-013 | ap_ded:490 | alta | símbolo | $\varepsilon:=\eta/\beta$ choca con otros usos de ε. Elegir otro símbolo. | RB6-063 | |
| RB6-014 | ap_ded:503 | baja | registro | «ataca el sesgo»: «reduce». | | |
| RB6-015 | ap_ded:503 | baja | notación | $\beta_t\to0$: el subíndice t se confunde con el tiempo. Usar $\beta_k$. | | |
| RB6-016 | ap_ded:513–517 | media | tiempo verbal | «se integra», «se usa»: lo ejecutado en pretérito; la configuración por defecto puede quedar en presente. | | |
| RB6-017 | ap_ded:525 | media | unidad | «$0{,}1$ en las ocultas»: falta la unidad (rad). | | |
| RB6-018 | ap_ded:531–537 | baja | cohesión | «las dos primeras exigencias» sin nombrarlas. Nombrar. | | |

### 6.2. Apéndice B (parámetros)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB6-019 | ap_par:1 | baja | estilo | «la simétrica de dos lados»: «simétrica, con las fases perturbadas en +β y −β». | | |
| RB6-020 | ap_par:1 vs ap_ded:525 | baja | cohesión | Cifra de condición inicial repetida. Dejarla en un solo lugar. | | |
| RB6-021 | ap_par:8, 15, 17, 86, 97, 99, 141 | media | formato | Números de un dígito con numeral en prosa y tablas. Fijar convención. | | |
| RB6-022 | ap_par:17 | baja | anglicismo | «PCA con \emph{whitening}»: «blanqueo». | RB3-010 | |
| RB6-023 | ap_par:16–17 | media | cita | Iris y MNIST sin \cite. Agregar \cite{fisher1936} y \cite{lecun1998}. | | |
| RB6-024 | ap_par:30 | media | autocontención | «salvo la indicada de MNIST-10»: decir el valor de η en la leyenda. | | |
| RB6-025 | ap_par:41–43 | baja | autocontención | «con conexión directa, η igual»: decir el valor. | | |
| RB6-026 | ap_par:35 | baja | autocontención | Encabezado sin unidades ni nombre del par $(T; n)$. | | |
| RB6-027 | ap_par:55 | baja | autocontención | Número de parámetros sin distinguir con y sin sesgo. | | |
| RB6-028 | ap_par:66 | baja | unidad | «condición inicial $0{,}1$»: rad. | | |
| RB6-029 | ap_par:68 | baja | unidad | «$\sigma=0{,}08$»: indicar unidad. | | |
| RB6-030 | ap_par:78, 99 | media | registro | «en los guiones», «en cada guion»: «en los scripts». | | |
| RB6-031 | ap_par:86, 99 | baja | registro | «de fábrica»: «por defecto», término que usa el resto del libro. | | |
| RB6-032 | ap_par:87 | baja | autocontención | «con siembra»: aclarar en la celda. | | |
| RB6-033 | ap_par:113 | baja | precisión | «límite exacto por bisección»: «frontera de éxito». «exactitud 1»: «igual a 1». | | |
| RB6-034 | ap_par:130 | alta | código de tarea | «notebooks/actividad_7_2_…» en el cuerpo del apéndice. Renombrar el archivo y citar la ruta nueva. | RB4-026 | |
| RB6-035 | ap_par:131 | baja | cohesión | «en ambas»: «en ambas redes». | | |
| RB6-036 | ap_par:141 | baja | término | «tasa $0{,}5$»: «tasa de aprendizaje». | | |
| RB6-037 | ap_par:141, 237 | baja | cohesión | «la tabla del apéndice~\ref{ap:parametros}» dentro del mismo apéndice. Quitar. | | |
| RB6-038 | ap_par:147 | media | estilo | «banco de pruebas»: «prueba comparativa». | | |
| RB6-039 | ap_par:147; 151, 168 | alta | autocontención | El texto dice «campo dividido por N, previo a la corrección», pero las leyendas no lo dicen. Añadirlo a ambas. | A-20 | |
| RB6-040 | ap_par:151 | baja | ortografía | «numpy»: «NumPy». | | |
| RB6-041 | ap_par:181 | baja | gramática | «el de acoplamiento fuerte… 289 pasos»: verbo principal. | | |
| RB6-042 | ap_par:185, 202, 220 | media | notación | «coherencia inicial 0,3», «r(0)», «r₀»: uniformar. | | |
| RB6-043 | ap_par:258 | media | autocontención | «Red con conexión directa y 30 componentes, con 100 componentes…»: enumerar columnas. | | |
| RB6-044 | ap_par:304 | baja | calque | «Una semilla se cuenta como exitosa»: «Se considera exitosa». | | |
| RB6-045 | ap_par:393 | baja | notación | $L_{\max}=2$ choca con el laplaciano $L$. Usar $c_{\max}$. | | |
| RB6-046 | ap_par:415 | media | cita | NSGA-II sin \cite. Agregar \cite{deb2002nsga2}. | | |
| RB6-047 | ap_par:415 | baja | calque | «con el agregado de que»: reformular. | | |
| RB6-048 | ap_par:413 | baja | repetición | Valores de la tabla repetidos en el texto. Remitir. | | |
| RB6-049 | ap_par:420–440 | media | proceso interno | «reejecución», «auditoría previa», encabezado «Prueba (auditoría)»: son proceso del autor. Usar «nueva ejecución» y «corrida anterior». | | |

### 6.3. Apéndice C (bibliografía adicional)

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB6-050 | ap_ad:1 | baja | estilo | Justificación de la ubicación del apéndice. Eliminar. | | |
| RB6-051 | ap_ad:11 | media | gramática | «Una familia vecina… son las máquinas» (concordancia). | | |
| RB6-052 | ap_ad:11 | media | término | «la clasificación con variables continuas»: «la taxonomía de modelos». | | |
| RB6-053 | ap_ad:16 | media | gramática | «redes de osciladores basados en transiciones»: «basadas». | | |
| RB6-054 | ap_ad:16 | baja | tríada | «controladas, programadas y observadas». | | |
| RB6-055 | ap_ad:21 | media | dato sin condición | «equivale a la retropropagación bajo ciertas condiciones»: nombrar la condición. | | |
| RB6-056 | ap_ad:21–25 | baja | tiempo verbal | «obtuvieron», «mostraron», «formuló» frente a «describen». Criterio uniforme. | | |
| RB6-057 | ap_ad:25 | media | cita | «algo que ni una red biológica ni un circuito analógico implementan»: citar o reformular. | | |
| RB6-058 | ap_ad:30 | media | cita y dato | «su frecuencia natural depende de la temperatura»; «escalan a miles de nodos»; «requieren temperaturas criogénicas»: cifras y citas. | | |
| RB6-059 | ap_ad:30 | baja | adjetivo | «bien desarrollada». | | |
| RB6-060 | ap_ad:32 | baja | tono | «candidatos naturales para almacenar»: «candidatos». | | |
| RB6-061 | ap_ad:32 | baja | estilo | «consideran de modo análogo a los dispositivos magnéticos»: reformular. | | |

### 6.4. Tabla de símbolos y portada

| ID | Ubicación | Sev. | Tipo | Hallazgo y corrección propuesta | Ver | Decisión |
|---|---|---|---|---|---|---|
| RB6-062 | tab:37 | media | notación | $z$ choca con $z_i$ del apéndice. $a$ sin definir. Renombrar la topología. | | |
| RB6-063 | tab:23, 38; ap_ded:490; ap_ded:176–236; ap_par:185, 220 | alta | notación | ε con cuatro o cinco significados. Asignar uno y renombrar los demás. | G-11 | |
| RB6-064 | ap_ded, ap_par | media | notación | μ, σ, μ(x_i) y φ usados sin estar en la tabla o con dos significados. Definir o renombrar. | | |
| RB6-065 | tab:38 | media | registro | «parámetro chico de amortiguación»: «pequeño». | | |
| RB6-066 | tab:26, 38 | media | notación | $\lambda_a$ y $\lambda$ como ganancia del tanque. Renombrar la ganancia. | G-09 | |
| RB6-067 | tab:29–30 | media | cohesión | «Intensidad de nudging», «Equilibrios… nudged»: «perturbación». | RB6-012 | |
| RB6-068 | tab (faltantes) | media | notación | Faltan $h$, $T$, $n$, $\rho_0$, $\delta$, $G$, $\Phi$, $\sigma_0$, $\mu_k$, $a$, $R_i$. Completar lo que se usa más de una vez. | G-17 | |
| RB6-069 | tab:14 | baja | nomenclatura | «Peso absoluto de acoplamiento»: «Fuerza absoluta de acoplamiento». | | |
| RB6-070 | tab:32, 12 | baja | notación | $M$ como número de clases y $M_F$. Usar otro símbolo para las clases. | | |
| RB6-071 | main.tex:74 | media | gramática | «para resolución de problemas»: «para la resolución». | | |

---

## 7. Puntos generales de escritura

Esta sección es la referencia para cuando se cambie el texto. Resume las normas de `docs/pautas_escritura.md` y de `docs/libro/guia_estilo.md`, con los criterios que surgieron de esta auditoría. Donde una regla no está en las dos guías, se indica.

### 7.1. Registro y voz

- Impersonal con «se» («se implementó», «se observa»). No usar «yo» ni «nosotros». Para una comparación de cierre se admite «este trabajo» como sujeto.
- Sobriedad: sin exclamaciones, puntos suspensivos, adjetivos ponderativos («robusto» sin medida, «innovador», «poderoso»), ironía ni tono coloquial. El coloquialismo rioplatense («acá», «de acá en más», «no dice nada») no se usa en prosa.
- Límites y fracasos dichos con llaneza: «no se logró», «la exactitud fue de 0,387». Sin atenuadores en cascada y sin autoelogio.
- Ninguna mención a asistentes, prompts, generación automática, «auditoría», «códigos de tarea» («Actividad X.Y») ni a nombres de cuadernos con código de tarea. Los procesos internos se describen con nombres descriptivos («revisión del código», «corrida anterior»).
- Frases prohibidas por la guía: «es importante destacar/señalar», «cabe mencionar», «juega un papel crucial», «sinergia», «paradigma» sin necesidad, «profundizar», «sumergirse», «navegar», «en el mundo de», «en resumen» o «en conclusión» al cierre de párrafo, «innovador», «novedoso» sin referencia.

### 7.2. Tiempos verbales

- **Presente** para conocimiento establecido, bibliografía y descripción de lo que el modelo es («el modelo de Kuramoto describe…»).
- **Pretérito** para lo hecho en este trabajo: simulaciones, implementaciones, resultados propios («se implementó», «se obtuvo», «tardó 58 s»). Vale también para descripciones de lo que se usó en los experimentos: «se empleó», no «se usa».
- **Montaje físico y mediciones de hardware:** el texto se escribe en el estado final que tendrá al entregar (montaje construido, mediciones realizadas y citadas), y se llenan los huecos «[dato pendiente]» con el dato real. Mientras el dato no exista, no se escribe una cifra ni una conclusión que dependa de él. Antes de entregar, se revisa que ninguna frase contradiga los datos finales (por ejemplo, «no se midió ningún dispositivo físico»).
- **Experimentos y contrastes que aún no se hicieron:** se escriben en futuro o condicional, o como «queda pendiente», hasta que se realicen; después se pasan al pretérito con su cifra y su fuente.
- Un marcador «[dato pendiente]» no puede quedar en la versión entregada: se sustituye por la cifra con su fuente.
- **Presente** para describir figuras, tablas y la estructura del texto («la figura muestra», «la tabla da»).
- El objetivo general se enuncia en infinitivo («Modelar, entrenar y validar…»).

### 7.3. Aperturas, cierres y estructura

- No abrir la sección con «Esta sección…» ni «En esta sección se…». Abrir con el objeto: «El procedimiento de dos fases se programó así».
- Cada capítulo abre situando su propósito en el plan global y cierra con una síntesis de lo aportado. El cierre no termina en una limitación ni en una negación.
- La síntesis de un capítulo va al final del capítulo, no a mitad de camino.
- Metatexto y anuncios («lo que sigue aquí es…», «descrito más arriba en esta sección») se sustituyen por remisiones con \ref.
- Progresión general → particular. Cada símbolo se define antes o justo después de su primera aparición.

### 7.4. Cifras y formato numérico

- Coma decimal: 0,14. Espacio fino para miles: 1\,200. **Convención pendiente de decisión:** las pautas (C) piden espacio fino solo en cifras de más de cuatro dígitos; la guía habla de espacio fino para miles sin umbral. Hasta decidir, aplicar la regla de las pautas.
- Números de un dígito en letras, salvo con unidades o en tablas. Razones en prosa: «dos de doce», «tres de ocho frente a ocho de ocho».
- Porcentajes con espacio fino: 38,7\,\%. Un decimal por magnitud, igual en texto, tablas y apéndices (ver la auditoría de contenido, G-21).
- Unidades siempre: «rad», «Hz», «s». No dejar un valor sin unidad cuando la tiene.
- Cada cifra del texto debe poder trazarse a una fuente del repositorio y coincidir en todas sus apariciones.

### 7.5. Ecuaciones

- Las ecuaciones desplegadas llevan puntuación gramatical: si la oración continúa, coma o punto dentro del entorno.
- Variables en cursiva; funciones estándar, subíndices de texto, constantes y unidades en redonda (\sin, \mathrm{ext}).
- Convención de acoplamiento fijada: \dot\theta_i = \omega_i + \sum_j K_{ij}\sin(\theta_j-\theta_i-\alpha), sin 1/N y con signo −α. La normalización 1/N se introduce explícitamente cuando se tratan campos medios.
- Un símbolo tiene un único significado en todo el libro. Antes de introducir uno, revisar la tabla de símbolos.

### 7.6. Tablas, figuras y leyendas

- Solo las figuras y tablas necesarias. Una tabla no se repite en el texto: el texto da la lectura y remite con \ref.
- Leyenda completa y autocontenida: condición, unidad, convención y fuente. Si un dato depende de la convención previa, la leyenda lo dice.
- Rótulos de figuras en el mismo idioma que el texto.
- Tablas con booktabs y etiqueta \label{tab:...}.

### 7.7. Citas

- Toda afirmación que no sea de conocimiento general ni resultado propio lleva cita. Una cita por idea, sin acumular.
- Nombrar a un autor en el texto sin \cite es una cita faltante.
- Sistema numérico uniforme, en orden de aparición (unsrt).
- No inventar referencias. Si la fuente no tiene la cifra o el alcance que se le atribuye, no se usa.
- Cada entrada de la bibliografía debe estar citada en algún lugar, o se elimina.

### 7.8. Cuerpo y apéndices

- El cuerpo tiene la narrativa, la fundamentación, el método, los experimentos centrales y las conclusiones.
- Los apéndices tienen demostraciones extensas, derivaciones largas, tablas numéricas completas, parámetros y configuraciones, código y especificaciones de componentes.
- Todo apéndice se cita desde el cuerpo y se nombra como «apéndice», nunca como «sección».
- Nada esencial vive solo en un apéndice.

### 7.9. Anglicismos y términos

- Términos sin traducción consolidada van en cursiva la primera vez: \emph{Equilibrium Propagation}, \emph{whitening} (o su traducción con el original entre paréntesis).
- Usar la forma castellana cuando existe: «desfase» (no «desfasaje»), «fijado» (no «clampeado»), «perturbación» (no «nudging»), «prueba comparativa» (no «benchmark»), «punto por punto» (no «punto a punto»), «cola pesada» (no «mucha cola»), «enganche por inyección» (no «injection locking»).
- Un término por concepto en todo el libro. «Tanque LC activo», «oscilador de referencia», «fase perturbada», «resistencia negativa».
- Calcos a evitar: «en vez de» (usar «en lugar de»), «por asunción» (usar «por suposición»), «ablaciones» (usar «supresión de componentes» o cursiva).

### 7.10. Léxico y gramática de uso frecuente

- «Sino» con «no… sino»; «si no» para la condición negada. No hay leísmo en el libro.
- Concordancia del sujeto con el verbo, especialmente con sujetos compuestos y con «se».
- Relativos con antecedente claro. Si hay duda, dividir la oración.
- Paréntesis y rayas en exceso: reemplazar por comas, dos oraciones o una frase aparte. Las rayas con espacio no se usan (salen mal en LaTeX).
- Dos puntos con moderación; no encadenar enumeraciones con «y» en cadena.
- Número de «sección» y «capítulo» con la unidad correcta según la etiqueta.

### 7.11. Lista de verificación antes de cerrar un párrafo

1. ¿Las afirmaciones tienen cifra, sistema y condición, o cita?
2. ¿El tiempo verbal distingue lo hecho en este trabajo de lo establecido y de lo pendiente?
3. ¿La cifra coincide con la de otras apariciones y con la fuente?
4. ¿Hay algún símbolo sin definir o con un significado nuevo?
5. ¿El párrafo repite una tabla o una figura que se puede remitir?
6. ¿Hay metatexto, apertura «Esta sección…», frase prohibida o coloquialismo?
7. ¿Las remisiones usan «apéndice», «sección», «capítulo» y \ref de forma correcta?

---

## 8. Conteo de hallazgos

## 9. Puntos de cierre antes de entregar

Estos hallazgos dependen del montaje físico y de sus mediciones, que se completan antes de entregar. No se corrigen ahora. Al cerrar el trabajo, cada uno se resuelve con el dato real o con la frase final, y se verifica que no quede ninguna frase en conflicto.

| ID | Ubicación | Qué hay que completar o revisar al entregar |
|---|---|---|
| RB1-001 | 00_resumen:1 | Completar la exactitud de decodificación del montaje. |
| RB1-002 | 00_resumen:10 | Lo mismo, en inglés. |
| RB3-002 | 03a:9 vs 03a:361 | Decidir si la frase «no se midió ningún sistema físico» se reemplaza por el estado final; hoy contradice el resto del texto. |
| RB3-040 | 03b:101 | Confirmar la cifra que mide el montaje de dos osciladores. |
| RB3-041 | 03b:108 | Distinguir en el texto final simulaciones de mediciones reales. |
| RB3-043 | 03b:110, 114 | Completar la validación del montaje según el plan. |
| RB3-044 | 03b:110 | Eliminar las marcas «[Pendiente]» y «[dato pendiente]» cuando estén completas. |
| RB4-001 | 04_resultados:5 | Completar la frase con los datos del montaje. |
| RB4-036 | 04b:7 | Igual que RB4-001. |
| RB4-041 | 04b:64–73 | Reemplazar la instrucción de edición y las seis marcas por los datos reales. Revisar la lista de contrastes con especialistas. |
| RB4-052 | 04b:116 | Completar la frase con los resultados del montaje. |
| RB4-056 | 04c:1 | Completar la sección de comparación con los datos reales, o quitarla si no se hace. |
| RB5-003 | 04d:14, 04d:108 | Eliminar la frase «no se midió ningún dispositivo físico» en la versión final. |
| RB5-027 | 05:16 | Completar el valor de MNIST-10 con su corrida. |
| RB5-030 | 05:20 | Confirmar que el OE5 se da por cumplido solo con el dato real. |
| RB5-031 | 05:27 | Confirmar la cifra de decodificación del montaje de XOR. |
| RB5-032 | 05:32 | Confirmar que el montaje figura en la lista de validaciones con su resultado. |

No se incluye un conteo por severidad: los totales no se verificaron fila por fila, y varios hallazgos se repiten entre bloques (el montaje físico aparece en RB1, RB3, RB4 y RB5). Cada bloque se conserva completo para que pueda revisarse por separado.
