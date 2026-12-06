# Hallazgos de la pasada según la guía de estudio (rama version-guia, paso 1)

Reglas: `criterios_escritura.md`, sección 0 (G1–G45). Las líneas son las del archivo antes de la corrección (lint inicial en `_aud/lint_guia.txt`, 168 hallazgos; lint final en `_aud/lint_final.txt`, 0). «Varias» indica un patrón corregido en todo el archivo.

## Capítulos 0, 1 y 5 (reescritos en la etapa D)

| Archivo | Línea | Regla | Problema | Corrección |
|---|---|---|---|---|
| main.tex | 76 | G1, G41 | Título de 17 palabras con «implementación en software y hardware». | «Modelado e implementación de redes de osciladores acoplados para la resolución de problemas de clasificación» (15; decisión del autor). |
| 00_resumen.tex | 1–5 | G4, G5, G42 | Tres párrafos; presente («estudia»); motivación por el costo de las redes profundas; «se implementó una red en un sistema físico». | Un párrafo de 246 palabras en pretérito: objetivo, métodos, cifras (0,773; 0,848; 0,906; 0,759; 0,104; 0,040; 0,068; 0,828; 0,925) y conclusión; sin citas ni remisiones. |
| 00_resumen.tex | 8 | G7 | Cinco palabras clave sin orden de lo general a lo específico. | Seis, de «aprendizaje automático» a «comparación de clasificadores». |
| 01a_motivacion.tex | 3 | G42 | Motivación por costo de modelos y conjuntos de datos y «ventaja de consumo». | Motivación por la comparación estadística de clasificadores basados en energía entrenados con regla local frente a un MLP. |
| 01a_motivacion.tex | 9 | G41 | «se construyó un montaje de XOR». | Eliminado. |
| 01b_estado_arte.tex | 3, 11, 13 | G14, G41 | Cuarta línea sobre dispositivos físicos; objetivo de «llevar la red a un dispositivo»; brecha formulada como ausencia de EP en un sustrato físico. | Tres líneas con sus brechas; brecha nueva: Wang y col. y Rageau y Grollier informan exactitud sin comparación pareada con MLP ni clásicos ni tolerancia; se quitó el párrafo de familias de dispositivos. |
| 01c_propuesta.tex | 3–12 | G11, G12, G13 | Sin hipótesis; objetivos con «Estudiar», «Trasladar … a un sustrato físico»; comparación solo «estructural» y con un perceptrón en XOR. | Hipótesis general y H1–H8; objetivo general y seis específicos con verbos precisos; objetivo 6 = comparación estadística con MLP-top, MLP-par, RL, SVM y BA. |
| 01c_propuesta.tex | 14 | G9, G41, G42, G44 | Sin anticipo de resultados; «el montaje físico se limita…»; consumo como hipótesis del área. | Párrafos de método y su justificación, anticipo de resultados con cifras de resumen.json y alcance: redes profundas fuera, sin realización física. |
| 05_conclusiones.tex | 6, 16 | G26, G41 | Sin contraste de hipótesis; montaje de XOR; «red del montaje». | Sección «Contraste de las hipótesis» con la tabla H1–H8 (rechazadas con igual visibilidad), salvedad del criterio de H5, margen mínimo de H7 y Enmienda 2; conclusiones sin montaje. |
| 05_conclusiones.tex | 32, 34, 40 | G41 | Trabajo futuro «implementado en un sustrato físico», «otros sustratos», «aprendizaje en el sustrato». | Comparación con redes mayores, criterio bilateral de tolerancia, EP en tiempo continuo, entrenamiento con la dinámica del circuito simulado. |

## Capítulo 2

| Archivo | Línea | Regla | Problema | Corrección |
|---|---|---|---|---|
| 02a_modelos_osciladores.tex | 52 | G36 | «El error de \eqref{eq:promediado}», «un equilibrio de \eqref{…}». | «de la ecuación promediada \eqref{…}». |
| 02a_modelos_osciladores.tex | 54 | G38 | «el desfase que Sakaguchi y Kuramoto agregaron \citep». | «que \citet{sakaguchi1986} agregaron». |
| 02a2_red.tex | 69 | G36 | «se cumple \eqref{eq:ap-hpi}». | «se cumple la correspondencia \eqref{…}». |
| 02b_equilibrium_propagation.tex | 7, 86 | G38 | «de Scellier y Bengio \citep», «Wang, Wanjura y Marquardt estudiaron … \citep». | \citet. |
| 02b_equilibrium_propagation.tex | 52, 64, 68 | G36 | «de \eqref{eq:parametros}», «siguen \eqref{…}», «como en \eqref{…} y \eqref{…}». | «la definición», «la dinámica libre», «la energía de la red» y «el costo». |
| 02b_equilibrium_propagation.tex | 88, 104, 106 | G41 | «en un sustrato físico», «asimetrías de fabricación», «lo que el sustrato necesita». | «en un circuito», «asimetrías de los componentes», «lo que un circuito necesita». |

## Capítulo 3

| Archivo | Línea | Regla | Problema | Corrección |
|---|---|---|---|---|
| main.tex | 133–155 | G18 | Capítulo «Implementación»; «Sustrato físico: el tanque RLC activo y su circuito»; «Protocolo de comparación…». | «Métodos»; 3.1 Problemas, codificación y arquitecturas; 3.2 Entrenamiento con EP y evaluación; 3.3 Búsqueda de arquitectura con MOEA/D; 3.4 Simulación de circuito; 3.5 Comparación con otros métodos. |
| 03a_simulacion.tex | 25, 33, 49, 63 | G17, G27 | Procedimientos en presente («se usa», «se lee», «se sortean», «se normaliza»). | Pretérito. |
| 03a_simulacion.tex | 26, 34 | G34 | Ecuaciones desplegadas sin puntuación final. | Coma y punto. |
| 03a2_entrenamiento.tex | 20–51 | G17, G27 | Procedimientos en presente («se estima», «se integran», «se actualiza», «se eligen», «se registran», «se calcula»). | Pretérito; la descripción de la biblioteca queda en presente. |
| 03b_materiales_sistema_elegido.tex | 13–123 | G31 | «realizar», «realiza», «se realiza», «realizan» (ocho líneas). | «implementar», «implementa», «se obtiene». |
| 03b_materiales_sistema_elegido.tex | 13, 24 | G41 | «El sustrato debe…», «circuito simulado y construido». | «El modelo de circuito debe…», «circuito simulado». |
| 03b_materiales_sistema_elegido.tex | 55, 64, 123 | G41 | «red del montaje», «La red de XOR es la del montaje físico». | «red de XOR con valores comerciales»; frase eliminada. |
| 03b_materiales_sistema_elegido.tex | 129 | G41 | Construcción en el IFIS y mediciones sobre el montaje; Iris y MNIST-5 «sin montaje físico». | Reemplazado por la simulación con valores comerciales y tolerancias. |
| 03c_moead.tex | 21 | G36 | «el minimizador de~\eqref{eq:c6-tch}». | «de la función de Tchebycheff». |
| 03d_comparacion.tex | 15 | G11, G15 | Las hipótesis se enunciaban por primera vez en métodos. | Remite a las hipótesis de la sección 1.3 y conserva sus criterios. |

## Capítulo 4

| Archivo | Línea | Regla | Problema | Corrección |
|---|---|---|---|---|
| main.tex | 157–179 | G18, G23 | Secciones sin paralelo con métodos; MOEA/D dentro de «Iris y MNIST»; «Circuito y montaje físico»; discusión antes de la comparación. | 4.1 Entrenamiento con EP (4.1.1 XOR y funciones booleanas, 4.1.2 Iris y MNIST); 4.2 Búsqueda de arquitectura con MOEA/D (archivo nuevo 04a3_moead.tex); 4.3 Simulación de circuito; 4.4 Comparación con otros métodos; 4.5 Discusión. |
| 04_resultados.tex | 5 | G15 | Apertura sin la comparación. | Apertura con el orden paralelo a los métodos. |
| 04a2_iris_mnist.tex | 108 | G41 | «sustrato pasivo». | «circuito pasivo». |
| 04a_software.tex | 60, 68 | G41 | «Un sustrato real», «sustrato pasivo». | «Un circuito», «circuito pasivo». |
| 04a3_moead.tex | 8, 31 | G21 | Media, mediana y cifras de 300 épocas copiadas de la tabla de candidatos. | Tendencia con remisión entre paréntesis a la tabla. |
| 04b_hardware.tex | 2, 12, 33, 35, 39, 53, 55 | G41 | Título y etiqueta del montaje; «red del montaje»; «Un circuito fabricado…», «Cada sorteo es un circuito físico». | «red de XOR con valores comerciales»; tolerancias de componentes; etiqueta sin uso eliminada. |
| 04b_hardware.tex | 79 | G41 | Párrafo del montaje en el IFIS con el marcador `[pendiente: mediciones del montaje de XOR]`. | Eliminado. |
| 04b_hardware.tex | 13 | G36 | «del oscilador de van der Pol cúbico~\eqref{…}». | «de la ecuación de van der Pol cúbica». |
| 04b_hardware.tex | 56 | G21 | Exactitud con las dos inicializaciones copiada de la tabla. | Solo las cifras que se interpretan (0,828; 0,848; 0,925) y remisión. |
| 04e_comparacion.tex | 95 | G21, G26 | Párrafo que repetía las cifras de cada hipótesis (también en conclusiones). | Una oración con el recuento y remisión a la tabla de conclusiones. |
| 04e_comparacion.tex | 97 | G24 | Interpretación dentro de resultados. | Pasó, reescrita, a la discusión. |
| 04d_discusion.tex | todo | G23, G24, G25 | Discusión sin concordancia con la literatura ni consecuencias; sin la comparación; limitaciones con «eficiencia energética y latencia», «comparación solo en XOR» y «la del montaje». | Cinco componentes: relaciones (distancia de exactitud originada en el entrenamiento; tolerancia según el tipo de ruido), meseta de XOR y sesgo, circuito, frecuencias, excepciones (MLP-par en XOR, SVM con once muestras, H5, H7, MOEA/D), literatura (Wang y col.: 94,1 % frente a 95,0 % de un perceptrón; Rageau y Grollier: 97,77 % en MNIST; Scellier y Bengio), consecuencias, limitaciones (redes profundas fuera, Enmienda 2) y conclusión. |
| 04d_discusion.tex | 12 | G41 | «Por eso en el montaje se midieron L y C de cada tanque». | Consecuencia de diseño para el circuito simulado. |

## Apéndices, tabla de símbolos y bibliografía

| Archivo | Línea | Regla | Problema | Corrección |
|---|---|---|---|---|
| ap_deducciones.tex | 40–475 | G36 | 22 remisiones a ecuaciones sin palabra descriptiva. | Palabra descriptiva en cada una (la solución lineal, el modelo de Sakaguchi–Kuramoto, la condición de autoconsistencia, la igualdad cruzada, el estimador, la correspondencia, la condición, etc.). |
| ap_deducciones.tex | 314, 315, 341, 409, 410, 488, 489 | G35 | Ítems que empiezan con un símbolo. | «El toro», «El equilibrio», «Las funciones», «Patrón», «La condición», «Las condiciones». |
| ap_deducciones.tex | 282, 300 | G34 | Ecuaciones sin puntuación. | Coma final. |
| ap_deducciones.tex | 133 | G38 | «los resultados de Sakaguchi y Kuramoto … \citep». | \citet. |
| ap_deducciones.tex | 433, 483 | G41, G31 | «circuito simulado y construido»; «se realiza». | «circuito simulado»; «se obtiene». |
| ap_parametros.tex | 37, 87, 209 | G35 | Leyendas con oraciones que empiezan con un símbolo. | «El desvío $\sigma_0$…», «El horizonte $T$…», «El conjunto…», «Columnas: …», «El número de parámetros…». |
| ap_parametros.tex | 189, 223 | G41 | «red del montaje físico». | «red de XOR con valores comerciales». |
| ap_experimentos.tex | 67, 68, 316, 421, 498, 528 | G41 | «(red del montaje)», «sustrato pasivo», «sustrato adoptado», «sustrato RLC», «tanques LC reales». | Eliminado o «circuito». |
| tabla_simbolos.tex | varias | G32 | Símbolos usados una vez o ninguna: $\mathcal{B}(\Sigma)$, $\mathcal{Q}$, $\theta^{\pm}_i$, $\mathrm{tol}$, $c_i$, $N_{\mathrm{osc}}$, $\mathcal{A}$; $\theta_{\mathrm{r}}$ duplicado; $\mu_c$ y $\theta_{\mathrm{ini}}$ con otra grafía que el texto. | Filas eliminadas; grafía igual al texto ($\mu_{\mathrm{c}}$, $\btheta_{\mathrm{ini}}$); «sustrato RLC» → «circuito RLC». |
| tabla_simbolos.tex | 38 | G36 | «debe cumplir \eqref{eq:ap-dec}». | «la condición \eqref{…}». |
| main.tex, todos | — | G38 | Citas numéricas (`cite`, `unsrt`), 101 llamadas. | natbib autor-fecha (`round,authoryear`), estilo local `plainnat-es.bst` (plainnat con «y», «En», «págs.», «editores», «Informe técnico», sin coma serial); `\citet` donde el autor es sujeto, `\citep` en el resto. Todas las claves resuelven (`main.blg` sin advertencias). |
