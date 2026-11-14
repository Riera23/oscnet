# Aplicado, ronda 2, grupo 4 (04_resultados, 04a, 04b, 04c, 04d, tabla_simbolos)

Compilado en copia (scratchpad): sin errores, sin referencias indefinidas ni etiquetas duplicadas; `lint_tex.py` sin problemas en 04*. Etiqueta nueva: `subsec:c8-espacial-mnist10`, `subsec:c8-espacial-mnist5`, `sec:c9-omega`, `sec:c9-meseta`, `tab:c8-par`, `tab:c8-rlc-sakaguchi-nh3`. Etiquetas conservadas: `subsec:c7-mnist10` (ahora solo red plana), `subsec:c7-identidad-omega` (ahora subsección propia).

## X3 (reaud_redaccion_3)

| ID | Estado | Nota |
|---|---|---|
| X3-001 | aplicado | 04b síntesis y cuerpo: de 3 a 10 de 60 al horizonte de lectura; sin separar tolerancia de lectura anticipada. Se agregó columna de horizonte (0,6 s; 0,3 s; 0,3 s) a la tabla. |
| X3-002 | aplicado | 04d, mismo texto; el objeto se nombra «modelo de fase del sustrato RLC» y «circuito simulado en ngspice». |
| X3-003 | aplicado | «esta sección ... del modelo de fase». |
| X3-004 | aplicado | Apertura de 04a remite a `sec:rlc-resultados` y al apéndice de parámetros; la sección abre con tres preguntas. |
| X3-005 | aplicado | Plana y espacial separadas; espacial con diez clases en `subsec:c8-espacial-mnist10`; la plana remite a ella. |
| X3-006 | aplicado | Retitulado, «una sola», frase con 0,688 y remisión a la tabla. |
| X3-007 | aplicado | La frase del ruido pasó a la subsección del ruido y al primer párrafo de la síntesis. |
| X3-008 | aplicado | «teorema» en 04a y en 04d (todas las apariciones); «proposición» solo para `teo:invarianza-pi`. |
| X3-009 | aplicado | «apéndice~\ref{sec:c6-integracion}». |
| X3-010 | aplicado | 2 de 20, 0,10, Wilson 0,03 a 0,30. |
| X3-011 | no aplicado | Está en 05 (otro grupo). 04d queda coherente: las hipótesis explican la caída con diez clases. |
| X3-012 | aplicado | «media del mismo orden (0,903 frente a 0,906, sin comparación controlada)» en 04a (sección espacial, síntesis) y 04d. |
| X3-013 | aplicado | Redacción propuesta; intervalo escrito «de −0,043 a 0,003». |
| X3-014 | aplicado | Hipótesis condicionada a que la diferencia exista; cierre con síntesis (0,925 y 29 de 30). |
| X3-015 | aplicado | MNIST-5 resumido con remisión; se quitó «seis de las treinta semillas». |
| X3-016 | aplicado | Iris en 04b da las medias y remite a 04c; se quitó el caso de la semilla 0. |
| X3-017 | aplicado | Tabla `tab:c8-par` (umbral predicho, último enganchado, primero sin enganche). La «constante medida» se reescribió como μ_c obtenido con la diferencia de frecuencias medida frente a la nominal; ver duda 1. |
| X3-018 | aplicado | Verificado con los datos: la semilla 0 (0,937) es el máximo de las 30 semillas. |
| X3-019 | aplicado | Frase de representatividad; la frase de Iris pasó a la subsección del montaje. |
| X3-020 | aplicado | Sin «elección final»; la identificación con datos de prueba no es la elección. 04d: «identificada por el criterio de prueba». |
| X3-021 | aplicado | Párrafo reescrito; 04d no repite las cifras de la elegida salvo el intervalo (X3-031). |
| X3-022 | aplicado | Identidad de EP pasada a subsección propia tras el ruido; definición de «caso» (144 = 6 × 2 × 3 × 4 y 108 = 6 × 2 × 3 × 3, verificado); «pliegue» sustituido; párrafo partido. |
| X3-023 | aplicado | La ecuación de primer orden y el nodo anclado salieron de 04a: 04a remite al apéndice (sin duplicar la expansión) y la deducción del nodo anclado pasó a 04d, subsección `sec:c9-omega`. |
| X3-024 | aplicado | Se sacó la métrica de asentamiento «no válida»; queda la frase de que no se estimó. |
| X3-025 | aplicado | Tabla `tab:c8-rlc-sakaguchi-nh3` con las cifras de `RLC_BARRIDO_ALPHA_NH3/resumen.json`; p de Fisher y Holm recalculados (0,33/0,33; 0,0046/0,023; 0,0046/0,023; 0,026/0,077; 0,080/0,159). Los hiperparámetros de N_H=3 quedan en el texto porque ap_parametros no los tiene (no es mi archivo); ver duda 2. |
| X3-026 | aplicado | Con la salvedad del sorteo único de ω y la media 0,750 con desvío cero. |
| X3-027 | parcial | Se dijo qué se ve (la estrella en el borde de la grilla en los tres primeros paneles, mismo punto por periodicidad) y que no se contó el número de mínimos; no se inventó un conteo. `[h]` pasó a `[t]` y se agregó «en unidades del modelo» a la barra de color. |
| X3-028 | aplicado | Síntesis en cuatro párrafos; «la amortiguación cambió el camino hacia el equilibrio, no el equilibrio, por construcción». |
| X3-029 | aplicado | Párrafos 1 a 3 de 04d condensados; límites en Limitaciones y Validez. |
| X3-030 | aplicado | Párrafo partido y nueva subsección «Meseta de XOR y límites del procedimiento»; apertura propuesta; remisión a `sec:c1-motivacion`. |
| X3-031 | aplicado | Intervalo de Welch calculado con las 20 semillas: −0,196 a −0,030 (diferencia −0,113). |
| X3-032 | aplicado | Párrafo partido, salvedad del sorteo único, proyección no negativa con Iris. |
| X3-033 | aplicado | Apertura nueva; la regla de los intervalos queda una sola vez (en la apertura). |
| X3-034 | aplicado | |
| X3-035 | aplicado | Tres hipótesis (entrada, entrenamiento con η incluido, capacidad), no cuatro: η=12 se integró en la segunda para que el recuento coincida con el texto. |
| X3-036 | aplicado | Desvíos 0,092, 0,017, 0,017; «No hay registro de cómo se eligieron los demás valores». |
| X3-037 | aplicado | «rehizo». |
| X3-038 | aplicado | Partido por tema; sin «algunos casos»: «no se cuantificó cuántas relajaciones terminaron con la fase de salida en movimiento» (no hay dato de la corrida); sin la repetición de energía y velocidad. |
| X3-039 | aplicado | «modelo de fase del sustrato RLC» (04a, 04d) y «circuito simulado en ngspice». |
| X3-040 | no aplicado | Títulos en `main.tex` (fuera del grupo). Propuesta: «Simulaciones de fase», «Simulaciones de circuito y montaje físico», «Comparación entre el modelo de fase y el circuito». |
| X3-041 | aplicado | Uno a nueve en letras, diez o más en cifras, razones en cifras («2 de 20»). Se dejó «diez clases» como nombre fijo del problema (MNIST con diez clases) en todo el capítulo. |
| X3-042 | aplicado | «desfase». |
| X3-043 | aplicado | «enganche»; «convertidor de impedancia negativa (NIC)» en la primera aparición; 04c «convertidor». |
| X3-044 | aplicado | Todas las sustituciones propuestas (salvo «un perímetro» y «Esa medida es sobre Iris», que salieron al condensar). |
| X3-045 | aplicado | Apertura nueva de 04a; el segundo párrafo partido tras «aparte». |
| X3-046 | aplicado | |
| X3-047 | aplicado | |
| X3-048 | aplicado | Párrafo partido antes de la solución con sesgo; pie «compatible con la resolución de la grilla». |
| X3-049 | aplicado | |
| X3-050 | aplicado | |
| X3-051 | aplicado | |
| X3-052 | aplicado | Verificado con los datos: con α=0 las 30 exactitudes por semilla son idénticas a 250 y a 300 épocas (el barrido de σ_ω y el de α dan listas iguales; se repitió α=0 con 250 épocas y la configuración del barrido y salió igual). No es un duplicado; se explica en el texto. «Se contrastó un efecto» en vez de «se midió». |
| X3-053 | aplicado | |
| X3-054 | aplicado | Columna «Recuperación» en la tabla de reentrenamiento (valores de la fuente); se quitaron las cifras del texto; presentación de la subsección menciona XOR; se redujo la tercera mención de 0,841 frente a 0,848. |
| X3-055 | aplicado (verificado) | La media 0,838 y la diferencia −0,011 coinciden con ω_c=0,2 porque en ambos casos el total de aciertos es 955 de 1140 (0,8377); los experimentos son distintos (desvío 0,081 frente a 0,098; intervalo −0,030 a 0,009 frente a ±0,015). Cifras correctas; no se copió. Párrafo partido en tres temas; «intervalo t pareado». |
| X3-056 | aplicado | Párrafo partido, signo de la diferencia, definición del arranque de hardware con remisión. |
| X3-057 | aplicado | |
| X3-058 | parcial | Se quitó la frase sobre la norma de los bloques; no se pudo agregar marcas distintas a las curvas porque requiere regenerar la figura. |
| X3-059 | aplicado | R² > 0,9999; 0,26 rad (15°) una sola vez en el capítulo (el cuerpo lo da con grados, la síntesis solo en rad). |
| X3-060 | aplicado | |
| X3-061 | aplicado | Fórmula única del pendiente. |
| X3-062 | aplicado | |
| X3-063 | aplicado | Pretérito, y frase del oscilador de referencia con lectura autodual. |
| X3-064 | aplicado | |

## V1 (reaud_cifras)

| ID | Estado | Nota |
|---|---|---|
| V1-004 | aplicado | 04d: «Las frecuencias naturales no se optimizaron» sin la oración del OE4. |
| V1-006 | aplicado | 04a: (OM) eliminado; «condición de cuasiestacionariedad (QE) del apéndice~\ref{sec:b-condiciones}». |
| V1-008 | no aplicado | Está en 03b. |
| V1-009 | aplicado | 0,995 con la red plana y 0,990 con la espacial (04d, 04a). |
| V1-010 | aplicado | 04a, subsección del acoplamiento no negativo: Iris 0,613 frente a 0,862 con las mismas 20 semillas, con remisión al apéndice; 04d lo menciona. 05 no es mío. |
| V1-012 | aplicado | «apéndice~\ref{ap:experimentos}». |
| V1-013 | no aplica a mis archivos | La frase está en 05; en 04a no hay afirmación de verificación con ω=0. |
| V1-014 | aplicado | 04a usa ω_c (y ω_{c,máx}); tabla: filas ω y Δω reordenadas, Δω común eliminado, desplazamiento común ω_c, δω_i y Δω_12. ap_parametros ya usa ω_c. |
| V1-015 | aplicado | Fila ξ eliminada; δs agregado. |
| V1-016 | aplicado | Eliminadas las filas obsoletas; χ_k declarado. |
| V1-017 | aplicado | N_par, ϑ_r, m_ij agregados; ℓ_k eliminado (resuelve el conflicto con ℓ); M_E agregado. τ no se agregó porque no aparece ya en 03a ni en 02a; solo τ_0. |
| V1-018 | aplicado | ω, Ω, ω_ref, ω_c separados. |
| V1-019 | aplicado | La muestra normal pasó a ξ_i en 04a y tabla (g_i ya no se usa en otros archivos). |
| V1-020 | aplicado por decisión | Decisiones2: «sección» sirve para toda unidad bajo el capítulo; no se tocaron los \ref. |
| V1-021 | no aplica | Está en 03a. |
| V1-023 | aplicado | «desfase» |
| V1-024 | aplicado en 04c y 04d | Formato «de a a b» y «t pareado» en 04d; 03a y ap_parametros no son míos. |
| V1-025 | aplicado | 04d ya no repite el 97,77 %; remite a la sección de antecedentes. |
| V1-003, V1-005, V1-007, V1-011, V1-022 | no aplican | Otros archivos. |

## Q1 (reaud_rigor)

| ID | Estado | Nota |
|---|---|---|
| Q1-03 | aplicado | 04d: sin «ausencia de aristas entre salidas». |
| Q1-05 | aplicado | Teorema; alcance: lecturas autoduales, con la aclaración de que una lectura que no distingue θ de θ+π no queda excluida. |
| Q1-07 | aplicado en 04a | (OM) fuera y referencia a `sec:b-condiciones`; la fórmula de (QE) de 03a es de otro grupo. |
| Q1-16 | aplicado | Ver V1-015 a V1-019; Φ, M, ς, Ω y τ_0 coinciden con el apéndice actual (𝓜_E, ς perturbación). |
| Q1-17 | parcial | Tabla: ς es la perturbación y la semilla no lleva símbolo; M_E y Ω resueltos; Φ matriz fundamental y τ no se tocaron porque son de 02a y apéndice. |

## X2 (tabla de símbolos)

| ID | Estado | Nota |
|---|---|---|
| X2-009 | aplicado | N_par. |
| X2-034 | aplicado según decisiones2 | δω_i = ω_{0,i} − ω_ref en la tabla (decisiones2 prevalece sobre la propuesta del informe). |
| X2-035 | aplicado | Fila r_i eliminada. |
| X2-048, X2-049 | aplicado | «tanque», «tanque RLC activo» y «parámetro de la resistencia negativa». |
| X2-055 | aplicado según decisiones2 | ς es la perturbación; la semilla no tiene símbolo. |
| X2-056 | aplicado | Ω agregado como frecuencia del marco rotante. |
| X2-059 | aplicado | «corrimiento global» y fila τ_0. |
| X2-063 | aplicado | 𝓜_E. |
| X2-064 | aplicado | «cuasiestacionariedad». |
| X2-067 | aplicado | e en redonda. |
| X2-068 | aplicado | 𝓡_i y N(0,s²) en redonda. |
| X2-069 | aplicado | «de la jacobiana». |
| X2-073 | aplicado | 𝐯 mutante. |
| X2-101 | aplicado | |
| X2-102 | no aplicado | Renombrar el semiancho lorentziano exige tocar 02a (otro grupo). |
| X2-103 | aplicado | 𝐠 y 𝐠_ω. |
| X2-104 | aplicado | Se eliminaron Ẽ, C̃, 𝒲_0, ⟨·⟩_lote y ℓ_k, σ_g, χ, Λ; se conservan σ_H y J_ij porque 02a los usa. |
| X2-105 | aplicado | |
| X2-106 | aplicado | `\ref{sec:modelos-osciladores}`. |
| X2-107 | aplicado | |
| X2-108 | aplicado | «símplex». |
| X2-109 | aplicado | Reorganizada por tema: fases y acoplamiento; reducción de fase y promediado; Stuart–Landau; energía, equilibrio y EP; hipótesis; redes y entrenamiento; MOEA/D; sustrato RLC. |
| Resto de X2 | no aplica | Son de otros archivos. |

## Dudas para el autor
1. 04b par acoplado: no está documentado cómo se obtuvo la «constante de acoplamiento medida» (15,83 frente a 15,73). El valor 15,83 s⁻¹ equivale a 1/(2·C0·1263,6 Ω), es decir, al μ_c calculado con la diferencia de frecuencias medida en los tanques aislados; se reescribió así. Confirmar.
2. Los hiperparámetros del barrido con N_H=3 (η=0,5, β=0,3, 200 épocas, escala 0,7) quedan en el texto de 04a porque `ap_parametros.tex` no los tiene; conviene moverlos allí.
3. 03a (V1-002) y otros archivos que remitan a `subsec:c7-mnist10` para el resultado espacial deben apuntar ahora a `subsec:c8-espacial-mnist10`.
4. El texto de 04a usa ω_{c,máx} en la tabla del desajuste de frecuencia; 05 y el apéndice deben usar el mismo símbolo si lo citan.
5. Ahora la verificación numérica de la identidad de EP es una subsección propia (`subsec:c7-identidad-omega`); el apéndice A la cita como «sección ... del capítulo».
