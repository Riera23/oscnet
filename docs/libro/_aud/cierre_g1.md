# Cierre grupo 1 (capítulos 1, 2 y 5; resumen; rigor de 02a y 02b)

Archivos tocados: capitulos/00_resumen.tex, 01a_motivacion.tex, 01b_estado_arte.tex, 01c_propuesta.tex, 02_fundamentos.tex, 02a_modelos_osciladores.tex, 02b_equilibrium_propagation.tex, 02c_metaheuristicas.tex, 05_conclusiones.tex; referencias.bib (dos entradas nuevas: fenichel1971, lusternik1934).

## Rigor y demostraciones (02a, 02b)

| ID | Estado | Verificación y cambio |
|---|---|---|
| R-01 Convergencia a punto crítico (2.1.1.3, 2.1.6.1) | Aplicado | Verificado: la frase «por la analiticidad de E, a un punto crítico (sección 2.1.6.1)» remite a la propia subsección. Se reemplazó por «si ese conjunto es discreto, la convergencia es a un único punto crítico» (argumento de conjunto ω conexo). No se agregó Łojasiewicz. La frase «a un único punto si estos son aislados» de 2.1.1.3 es correcta y se dejó. |
| R-02 Promediado (2.14) | Aplicado (parte de 2.14) | Verificado: «hiperbólico» se usaba como «hessiana no singular», válido solo en gradiente. Ahora: «sin autovalores de parte real nula; en el caso gradiente, hessiana no singular». El «+O(ε²)» se mantiene en la ecuación; la frase que lo llamaba «resto del promediado» dice ahora «resto del campo de fase a orden ε» (alternativa del hallazgo). A.2.2 queda para el apéndice. |
| R-03 Stuart–Landau (2.28) | Aplicado | Verificado: «la persistencia de la variedad» sin cita. Ahora: «teorema de persistencia de variedades normalmente hiperbólicas \cite{fenichel1971}». Entrada agregada a referencias.bib. Falta la cita en A.3 (ver cierre_pendiente_otros.md). |
| R-04 Corolario 2.2.3 / A.1.2 | Aplicado (2.2.3) | Verificado: el corolario supone equilibrios exactos. Se agregó la remisión a sec:limitaciones (2.2.4) para el horizonte finito, y la cita Lusternik–Schnirelmann \cite{lusternik1934} para la existencia de varios puntos críticos en el toro (entrada agregada a referencias.bib). A.1.2 queda para el apéndice. |
| R-05 Teorema de imposibilidad (A.4.2) y F-08 en 2.1.7.3 | Aplicado (2.1.7.3) | Verificado: la definición «autodual» (Dec(θ+π1)=1−Dec(θ)) es la que el contraejemplo cos θ=0 invalida. Se reemplazó por la condición del enunciado corregido: Dec(φ)+Dec(φ+π1) ≤ 1 para todo φ, y «ninguna decodificación de ese tipo resuelve XOR». Usado en 00_resumen, 01c y 05 con la misma formulación. A.4.2 y 3.1.3 quedan pendientes (cierre_pendiente_otros.md). |
| R-06 Tchebycheff (2.3.5, 02c) | No aplicado | Verificado: quitar «siempre que p* sea cota inferior» cambia el resultado. Contraejemplo: p*=(3,3), A=(0,0), B=(2,2), pesos (1/2,1/2). g(A)=1,5 y g(B)=0,5, así que el minimizador B está dominado por A. La condición sí es necesaria; el texto se dejó como estaba. El siguiente párrafo («El mínimo observado solo aproxima esa cota») es consistente con ella. |
| R-07 Sección 2.1.9 «Cómputo con sistemas de energía» (02a) | Aplicado | Estaba vacía. Se borró la sección y su etiqueta, y se quitó la remisión a ella en la frase sobre bloqueos parciales de fase (sec:computo era su única referencia). |
| 2.2.5 coma antes de mayúscula | Aplicado | «…es una relajación, En principio…» → «…es una relajación; en principio…». |
| E-09 Síntesis del capítulo 2 (02c) | Aplicado | Se borró «Síntesis del capítulo» de 02c, que repetía el capítulo. No hay otra síntesis en 2.x. |
| 2.2.6 / 2.3.9 síntesis de sección | No aplica | No existen en 02a, 02b ni 02c. |
| «Referencias de la síntesis: lo que sigue» | No aplica | La frase no aparece en los capítulos 1, 2 ni 5. |
| Hoja de ruta / apertura del capítulo 2 | Aplicado | Se mantuvo la descripción en la hoja de ruta (01_introduccion) y se redujo la apertura de 02_fundamentos a «Este capítulo presenta la teoría que usan los capítulos siguientes.» |

## Capítulo 1

| ID | Estado | Verificación y cambio |
|---|---|---|
| Apertura | No era error | La pregunta disparadora aparece una vez en 01_introduccion; la pregunta específica del párrafo siguiente la precisa. No hay repetición literal. |
| Hoja de ruta | Aplicado | Ver arriba (02_fundamentos). |
| 1.3.1 lista de seis | Aplicado | Pasado a enumerate de seis ítems, sin cambiar contenido. |
| Consumo | Aplicado | Salvedad quitada de 1.1 (01a). Queda en 1.3.2 (01c) y en 4.4.5 (no tocado). |
| 1.3.3 contribución en lista | Aplicado | Factores como (1) a (5). |
| «Cuatro líneas… por separado» | Aplicado | «avanzaron casi sin contacto». |
| «Este trabajo toma el modelo…» | Aplicado | «El modelo y el algoritmo son los publicados. El trabajo mide tres cosas que esos artículos no miden: …». |
| Resumen | Aplicado | Reescrito con voz directa y una lista de cifras clave. Se agregaron la fragilidad a tolerancias (5 de 60 sorteos con lectura a 3 s), el corrimiento de 0,6 rad, la normalización de Iris (diferencia de 0,011) y la frase de la causa no aislada. Verificado en experimentos/resultados/MC_TOLERANCIAS_XOR_3S/mc_tolerancias_xor_3s.json (ok = 5, sorteos = 60, tstop 3 s, tol_R 0,01, tol_C 0,05) y en anexos/ap_experimentos.tex (normalización: 0,838 frente a 0,848, diferencia −0,011). |
| 1.3.3 candidato de 12 aristas | Aplicado | «igualó a la plana» → «no se distinguió de la plana (0,872 frente a 0,862; diferencia 0,011; IC 95 % de −0,051 a 0,072)», con identificación con datos de prueba. Cifras de 04a_software.tex, línea de la búsqueda de Iris. |
| 1.3.3 «pruebas automáticas» | Aplicado | Agregado: la relajación por lotes de PyTorch no tiene prueba automática de equivalencia. |
| 1.3.3 «verificada numéricamente» | Aplicado | Se cambió por «con márgenes calculados en forma cerrada», en línea con C.6 (el apéndice debe derivarlo; ver pendientes). |
| 1.2.5 «ausencia de antecedentes» | No aplica | No aparece en 01b. La frase existente ya dice «No se halló, en la búsqueda bibliográfica de este trabajo». |
| 1.3.3 lista de casos del teorema | No aplica | Ya no está en 01c. |

## Capítulo 5

| ID | Estado | Verificación y cambio |
|---|---|---|
| Párrafo inicial y 5.1 (XOR 0,773, «aprende los cuatro») | Aplicado | Reescrito con el texto propuesto, corregido: «una semilla de 20 alcanzó exactitud de entrenamiento completa, y 17 quedaron en el nivel de 0,75» (conteo de 04a_software.tex, sección XOR). El texto propuesto «EP no la encontró en 19 de 20 semillas» no se pudo verificar, así que no se usó. |
| Límite «depende del problema y del entrenamiento» | Aplicado | Quitado. |
| Teorema de imposibilidad en 5.1 | Aplicado | Con la condición del enunciado corregido (ver R-05). |
| Fidelidad | Aplicado | Reescrito como causa no aislada, con 5 de 60 y MNIST-5 con carga 1,7 y 29 de 30 (cifras verificadas en 03b y en el JSON de tolerancias). |
| Contribuciones 5.2 frente a 1.3.3 | Aplicado | Aportes: solución explícita, prueba condicional, identidad del estimador, derivación RLC, imperfecciones y no negatividad, arquitectura espacial, oscnet. El algoritmo MOEA/D no está en la lista porque 1.3.3 no lo incluye como contribución. Se agregó la oración sobre la prueba de equivalencia de la relajación por lotes. |
| 5.2 «Queda preparada para su publicación» | Aplicado | «Queda para su publicación.» |
| Aportes en forma de lista corta | Aplicado | enumerate de siete ítems, sin resultados numéricos. |
| Trabajo futuro 5.3 | Aplicado | «Sin implementar EP continuo no se sabe si funciona en un sustrato físico.»; «Falta saber qué sustrato tolera la regla de EP y cuál no.» |
| Cierre 5.4 | Aplicado | Texto propuesto, con el pendiente en la forma exacta \textbf{[pendiente: mediciones del montaje de XOR]}. |
| Objetivos 5 y 6 sin conclusión | Aplicado | 5.1 agrega el párrafo de imperfecciones (sin medida de tolerancia por 18 de 20 redes sin resolver XOR) y el perceptrón de 6 (ya en 5.1). |

## Estilo (en mis archivos)

| ID | Estado | Nota |
|---|---|---|
| Síntesis repetidas | Aplicado | Solo había una en mis capítulos (02c). |
| Consumo | Aplicado | Ver arriba. |
| «Por eso» ×11, «de modo que» ×18, «se» en cadena, «Una hipótesis es» | No aplicado en 1, 2 ni 5 | En mis archivos quedan pocas ocurrencias y no afectan el contenido. Se revisan en la pasada global. |
| Sobrecargas de símbolos (c, ω, etc.) | No aplicado | Requiere decisión global de notación y cambios en 3 y 4. En mis capítulos 2.x usa c para el acoplamiento de Stuart–Landau; en 3.2.4 c es la carga. Queda para la pasada global. |

## Balance

Llaves y entornos balanceados en todos los archivos tocados (script de conteo sobre el fuente, sin compilar). Etiquetas referenciadas: sec:limitaciones, teo:imposibilidad, ap:ep-continuo, sec:c1-computo y cap:estado-arte, existentes. No se compiló en el directorio del libro.
