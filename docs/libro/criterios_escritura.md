# Criterios de escritura para auditar y corregir la tesina

Cada criterio es una regla verificable, con un ejemplo breve (Mal / Bien) y su fuente. Las fuentes son los libros de `docs/escritura_tesina/` (Higham, Halmos, Audin, Day, Eco, Wolfe, Hernández, Pérez Ortiz), las guías propias (`pautas_escritura.md` = PE, `guia_estilo.md` = GE, `auditoria_redaccion.md` §7 = AR7) y las decisiones vigentes del autor (DA). «Norma» marca reglas del español que los libros no tratan y que se agregan por uso general. Las secciones están ordenadas por área; dentro de cada una, los criterios son independientes.

## 1. Estructura de la tesis

**1.1. Algo que decir y un lector concreto.** Cada capítulo responde una pregunta fijada de antemano, y la tesis se escribe para un lector no especialista que no vio el trabajo. Si un capítulo trata dos temas, se divide; si no tiene tema, se elimina.
Mal: un capítulo de resultados que además presenta métodos nuevos. Bien: métodos en el capítulo 3, resultados en el 4. [Halmos §2–3; Ewing; Eco V.1; Wolfe «Nadie sabe más que Ud.»]

**1.2. Título de sección que prueba la sección.** Cada sección tiene un título descriptivo corto; si no se halla título, la sección carece de objeto único y se parte o se funde. Los títulos no llevan fórmulas ni punto final. [Halmos §6; Audin 2.1; Hernández §4; Pérez Ortiz «Títulos»]
Mal: «Algunas consideraciones». Bien: «Exactitud frente a densidad de la red».

**1.3. Apertura de capítulo y de sección.** Se abre situando el propósito en el plan global y con el objeto de estudio. No se abre con «Esta sección…», «En esta sección se…» ni con una lista de notación o definiciones (DA). [PE B; GE; AR7.3; Higham §6.8]
Mal: «En esta sección se describe la simulación.» Bien: «La simulación integra las ecuaciones de fase con paso adaptativo.»

**1.4. Cierre con síntesis, sin metatexto.** El capítulo cierra con lo aportado, no con una limitación ni con una promesa. La síntesis va al final, no a mitad. [PE B; AR7.3; Higham §6.12]
Mal: «Queda mucho por hacer.» Bien: «El capítulo fijó la convención de acoplamiento y la métrica de exactitud que usan los dos siguientes.»

**1.5. Introducción: problema, pregunta, método, resultado.** Debe decir qué pregunta se responde, por qué importa, qué se sabía, qué método se usa y qué se obtuvo, sin adelantar el relato como suspenso. La primera oración lleva contenido, no generalidades («Las redes de osciladores son ubicuas»). Se cierra con un plan por contenido, no con la lista de títulos. [Audin 2.4; Day cap. 7; Higham §6.8; Hernández §4]
Mal: «El objetivo de este trabajo es mejorar el resultado de [17].» Bien: «El enunciado de [17] vale para redes completas; aquí se verifica para topologías dispersas.»

**1.6. Resumen autónomo.** Un párrafo, en pretérito para lo hecho, con objetivo, método, resultados con cifra y conclusión. Sin citas numéricas, sin ecuaciones desplegadas, sin información que no esté en el cuerpo, sin «En este trabajo…». Se escribe al final. [Day cap. 6; Higham §6.6; Hernández §4]
Mal: «Se presenta una comparación de métodos.» Bien: «La exactitud fue de 0,92 con 48 osciladores frente a 0,88 del modelo de referencia.»

**1.7. Objetivos en prosa.** El objetivo general va en infinitivo y articula los específicos en prosa continua, no en viñetas (DA). [PE B; AR7.2]

**1.8. Conclusiones que no repiten.** Las conclusiones ofrecen otro punto de vista: limitaciones, alcance, trabajo futuro. No copian frases de la introducción. Se afirman con la misma seguridad que los resultados las respaldan. [Higham §6.12; Day cap. 10; Eco V.6]
Mal: «Parece que los datos podrían sugerir quizá…» Bien: «La exactitud aumentó con la densidad hasta 0,3 y luego se estancó.»

**1.9. Autocontención de la tesis.** Los métodos y los datos propios se describen con detalle suficiente para repetirlos; no se remite a un artículo lo que el lector necesita para seguir. Se definen los términos clave aunque sean estándar en la subdisciplina si hay autores que los usan distinto. [Higham §9.2; Wolfe «¿Cuán detallada?»; Eco V.1]

**1.10. Cuerpo y apéndices.** El cuerpo tiene narrativa, fundamentos, método, experimentos centrales y conclusiones; los apéndices, demostraciones extensas, parámetros, semillas, código y tablas completas. Todo apéndice se cita desde el cuerpo, se llama «apéndice» (no «sección») y nada esencial vive solo en él. [PE E; GE; AR7.8; Higham §6.14; Eco VI.3]

**1.11. Pendientes.** Lo no resuelto se marca únicamente como `[pendiente: …]` con lo que falta; nunca queda una cifra inventada ni «[dato pendiente]» en la versión entregada (DA, AR7.2). [Halmos §9: decir el estatus de cada afirmación]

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

**2.6. Referencias a ecuaciones con nombre.** Una referencia a una fórmula lleva una palabra que la describa; se evita «la ecuación (7)» sola y «Eq.». Una desigualdad no se llama ecuación. [Higham §3.9 («Good Samaritan Rule»); Halmos §15]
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

**3.7. Palabras o símbolos.** Se usa símbolo si la palabra es engorrosa o hace falta precisión; palabra si no ocupa más espacio. En prosa, ∀, ∃, ⇒ se sustituyen por «para todo», «existe», «entonces». No se comienza una oración con un símbolo ni se separan dos expresiones con solo una coma. [Higham §3.6, §3.9; Halmos §16; Audin ejercicios]
Mal: «Dado que ε > 0, δ > 0 existe.» Bien: «Dado ε > 0, existe δ > 0.»

**3.8. Lectura verbal constante.** Un mismo símbolo se lee siempre igual (∈ como «está en»; «para x en A, tenemos x ∈ B»). [Halmos §16]

**3.9. Paralelismo.** Fórmulas y enunciados semejantes se escriben igual; se evita invertir el orden de factores o variar palabras sin motivo (variación elegante). [Higham §3.8, §4.15]

## 4. Ecuaciones

**4.1. Puntuación gramatical.** Las ecuaciones desplegadas son parte de la oración: coma o punto dentro del entorno, en redonda. Una ecuación recuadrada lleva la puntuación dentro. [PE C; Pérez Ortiz «Fórmulas»; Halmos §16; Higham §3.9]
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

**5.10. El texto comenta, no copia.** Una cifra de la tabla no se repite en el texto salvo que se interprete; se remite con `\ref` («la tabla 3 da…»). [Hernández §4; Wolfe; Higham §6.10; PE D]

**5.11. Cada cifra es trazable.** Aparece igual en texto, tablas y apéndices, con el mismo número de decimales y con fuente en el repositorio (GE; AR7.4). [Higham §6.16 («cuidar los números»)]

**5.12. Magnitudes con unidad.** «rad», «Hz», «s», con espacio fino entre cifra y unidad; sistema SI, sin unidades anglosajonas. [AR7.4; Pérez Ortiz «Conversiones»]

## 6. Citas y bibliografía

**6.1. Toda idea ajena lleva cita.** Lo que no es conocimiento general ni resultado propio se cita, y el texto distingue lo previo de lo propio. Citar es abonar con testigos: autor, obra, página o teorema, verificable. [PE D; Eco V.3 (reglas 4, 10); Wolfe «Ponga en claro lo suyo»; Audin 2.4.4]

**6.2. Nombrar sin cita es una falta.** Si se menciona a un autor, va con `\cite`. Una cita por idea, sin acumular ni repetir en frases consecutivas. [AR7.7; Higham §6.11]
Mal: «Según Kuramoto el modelo se sincroniza.» Bien: «Según Kuramoto [3], el modelo se sincroniza.»

**6.3. Posición de la cita.** La cita no interrumpe la oración: «Este método resultó inestable [17]». Se prueba borrándola. Con cita numérica se nombra al autor si el aporte es más que de pasada. [Higham §6.11; Audin 2.3.6]
Mal: «Esto fue abordado por [5].» Bien: «Esto fue abordado por Jones [5].»

**6.4. Peso de la cita.** Al usar un resultado ajeno, se dice cuán profundo es y con precisión (capítulo, página, teorema). Si no se pudo verificar en la fuente, no se atribuye. [Higham §6.11; Eco V.3 reglas 7, 9]

**6.5. Sistema único.** Numérico, por orden de aparición (`unsrt`), uniforme; números ordenados dentro del corchete. [AR7.7; GE; Higham §6.11]

**6.6. Fuente verificada.** No se inventa ni se completa de memoria. Se copia el dato de la fuente original, con todas las iniciales y el título sin alterar; si es de segunda mano, «citado en». [Higham §6.15; Hernández §8; Eco VI.2]

**6.7. Cada entrada citada y cada cita con entrada.** Se borran las entradas no citadas; se revisan las pendientes (`bib_dudosas.txt`, `bib_pendientes`). [Hernández §7; Higham §6.15; AR7.7]

**6.8. Formato de entradas.** Iniciales separadas por espacio; solo la primera palabra del título en mayúscula si se cita en español; topónimos en español; sin punto en abreviaturas de unidades; en la lista las páginas completas («244–248»). [Pérez Ortiz «Bibliografías», «Mayúsculas», «Números»]

**6.9. Citas textuales y paráfrasis.** La cita literal va entre comillas con fuente; la paráfrasis cambia estructura, no solo palabras. Un enunciado ajeno puede copiarse literal si se cita. [Eco V.3.2; Higham §6.16; Wolfe]

**6.10. Autores en el texto.** Solo por apellido, sin títulos ni adjetivos; ortografía correcta y en español los nombres clásicos. [Hernández §2.6; Audin 2.3.6]
Mal: «el ilustre Dr. Kuramoto». Bien: «Kuramoto [3]».

## 7. Estilo científico en español

### 7.1. Voz y registro

**7.1.1. Impersonal con «se».** «Se implementó», «se observa»; sin «yo»; el «nosotros» no se usa (DA, GE). Una excepción deliberada es «hagamos» o «veamos» con el sentido de autor y lector. «Este trabajo» es admisible como sujeto en la comparación final. [PE A; GE; AR7.1; Hernández §2.6; Pérez Ortiz «Impersonal»; Halmos §12; Audin 2.3.6]

**7.1.2. Evitar la pasiva con «ser».** «Se midió» o «el integrador resolvió», no «fue medido por». Evitar «estar siendo». [Audin 2.3.6; Day cap. 32; Pérez Ortiz «Voz pasiva»; Higham §4.4]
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

**7.2.4. Lo no hecho.** Se escribe como pendiente, en futuro o condicional, hasta que se realice (DA, AR7.2).

### 7.3. Léxico, anglicismos, términos

**7.3.1. Castellano si existe.** «Puesta al día» no *state of the art*; «exactitud» (*accuracy*); «prueba comparativa» o «referencia»; «descenso por gradiente»; «matriz de elementos», no «entradas»; «recta», no «línea»; «desfase»; «fijado»; «perturbación»; «punto por punto»; «enganche por inyección»; «en lugar de». Evitar «a nivel de» («en» o «a escala»). [PE A; GE; AR7.9; Audin 2.3.5; Pérez Ortiz «Extranjerismos»]

**7.3.2. Sin traducción consolidada, cursiva la primera vez.** *Equilibrium Propagation*, *whitening*, *solver*; después, redonda; o se reemplaza por una traducción con el original entre paréntesis. No hay guion tras «no» (*no determinista*). [GE; Pérez Ortiz «Cursiva», «Guion»; Hernández §2.7; Eco VI.1.2]

**7.3.3. Un término por concepto.** «Tanque LC activo», «oscilador de referencia», «fase perturbada»: no alternar sinónimos por variedad. Evitar también el eco de palabras de sentido distinto. [AR7.9; Higham §4.15, §4.20]
Mal: «el sistema… la red… el dispositivo… la plataforma» para lo mismo. Bien: «la red» siempre.

**7.3.4. Jerga evitable.** Terminología técnica sí, tras definirla; jerigonza no («utilizar» por «usar» si no hay motivo; «efectuar»). «Caso» y «con respecto a» suelen sobrar. [Day cap. 33; Hernández §3]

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
- Evitar «protocolo», «final» como versión (versión final, configuración final) y «robusto». Mal: «protocolo robusto». Bien: «procedimiento; error menor de 0,02 con 20 semillas». Los conceptos usan nombres descriptivos («procedimiento de entrenamiento», «versión entregada»).
- Sin «Esta sección…», «En esta sección…» como apertura.
- Pretérito para lo hecho y presente para lo establecido (7.2.1).
- Objetivos en prosa (1.7).
- Un símbolo, un significado (3.1).
- Pendientes únicamente como `[pendiente: …]` (1.11).
- Solo la configuración que vale: sin enmiendas ni corridas previas en el documento de resultados (memoria del autor).
- Sin mención a «auditoría», asistentes, «Actividad X.Y» ni códigos de tarea (7.1.6).
- «Apéndice» nunca «sección» para los anexos; «capítulo» y «sección» con la unidad correcta (1.10).

## 9. Lista de verificación por pasada

**Por párrafo.** 1) ¿Cada afirmación tiene cifra, sistema y condición, o cita? 2) ¿El tiempo distingue lo hecho de lo establecido y de lo pendiente? 3) ¿La cifra coincide con la fuente y con otras apariciones? 4) ¿Hay símbolo sin definir o con otro significado? 5) ¿Repite una tabla o figura que se puede remitir? 6) ¿Hay metatexto, frase prohibida, coloquialismo, gerundio de posterioridad o pasiva con «ser»? 7) ¿Remitir con `\ref` y con la palabra correcta (apéndice, sección, capítulo)? [AR7.11; Hernández §3 (lectura en voz alta)]

**Por capítulo.** Apertura sitúa el propósito; síntesis al final; cada sección tiene un objeto; no hay definiciones al comienzo sin uso; la matemática se lee en prosa; las figuras y tablas son necesarias y autocontenidas.

**Por documento.** Tabla de símbolos coherente; bibliografía completa y citada; pendientes resueltos o marcados; resumen escrito al final y consistente con las conclusiones; una persona ajena lee la introducción y las conclusiones. [Halmos §6 (reescribir en espiral); Wolfe; Higham §9.3]
