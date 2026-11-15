# Registro del plan D (discusión, conclusiones, apéndice A, muletillas)

Archivos editados: `capitulos/04d_discusion.tex`, `capitulos/04_resultados.tex`, `capitulos/05_conclusiones.tex`, `anexos/ap_deducciones.tex`. No se compiló en el directorio del libro; verificación por balance de llaves y entornos, y por `\ref` y `\label` (ver abajo). Lo que toca a 02 está en `planD_para_E.md`.

## Fuentes

- Texto de Fable (revisión del PDF, tercera ronda): recuperado de la sesión, porque el plan no lo incluye. Se usó la apertura de 4.6, los textos de 4.4 y 5 y las correcciones de A-01 a A-09.
- Cifras de control: 04a (4.1.1.5, 4.1.5, C.x), 04b (sección del montaje, tolerancias), 04c (Iris y MNIST-5 en circuito).

## Discusión (04d)

| Punto | Hallazgo | Estado | Cómo se verificó |
|---|---|---|---|
| D-1 | Cinco temas: meseta, sesgo y lectura diferencial, circuito, frecuencias naturales, limitaciones en una lista | Aplicado | Estructura del archivo |
| D-2 | Apertura con «Los resultados dejan tres cuestiones…» | Aplicado | Texto de Fable |
| D-3 | E-37 («Internamente / Externamente / En cuanto al constructo») | Aplicado: una lista única de limitaciones | grep: sin «Internamente», «Externamente» |
| D-4 | E-38 («comparable a muchas…») | Aplicado: «menor que» los desvíos, con la cifra de la diferencia espacial/plana (0,009) | grep |
| D-5 | «2 de 20» de exactitud de prueba completa | Eliminado de 04d. Coincide con 4.1.1.5: una semilla con entrenamiento completo y dos con prueba completa | 04a línea 76 |
| D-6 | Síntesis 4.4.13 y subsecciones que repiten cifras | Quitadas (síntesis, alcance, comparación de convencionales, MNIST, búsqueda, receta; el contenido útil pasó a limitaciones) | Estructura |
| D-7 | Limitación «no se contrastó» | Una vez (frecuencias naturales); en limitaciones no se repite | grep |
| D-8 | Sesgo: «La lectura diferencial» | Mantenida, no ensayada | Texto |
| D-9 | Circuito: 0,6 rad, carga 0,39, degeneración, −2,12 rad, cos θ₄ | Aplicado; cifras de 04b | 04b líneas 46–66 |
| D-10 | Tolerancia «3 y 10 de 60» | Se mantiene la cifra vigente. **Depende del rehacer de tolerancias**: si cambia, actualizar 04d (circuito) y 05 (sustrato) | 04b línea 71 y tabla |
| D-11 | `\label{sec:c9-ep-bp}` | Movido a «Limitaciones» para no romper 05 y 02b | grep de `\ref` |

## Resultados (04_resultados.tex)

| Punto | Hallazgo | Estado |
|---|---|---|
| R-1 | Autorreferencia de la introducción (E-24 del plan: «Se informan primero…») | Aplicado: la introducción da la sección de cada tipo de resultado. Sin «software» ni «hardware» en el texto |

## Conclusiones (05)

| Punto | Hallazgo | Estado |
|---|---|---|
| C-1 | «Se comparó un conjunto de familias…» | Aplicado: «Se eligió el tanque RLC activo porque cumple los requisitos que impone el formalismo» (sección `sec:c8-seleccion`) |
| C-2 | «Se la validó contra soluciones cerradas… 2,2·10⁻¹⁶» | Aplicado: «La biblioteca incluye pruebas automáticas de sus integradores y de su energía» (sección `sec:c5-validacion`). Sin la cifra |
| C-3 | «deja medido cuánto cae la exactitud al reducir la entrada» | Aplicado: hipótesis sin control, con las causas posibles nombradas |
| C-4 | «el teorema delimita qué arquitecturas…» | Aplicado: condicional a la correspondencia de equilibrios `eq:ap-hpi` (A.17) |
| C-5 | «EP halló una solución en 2 de 20» | Quitado. Sustituido por «una semilla con entrenamiento completo y dos con prueba completa» (coincide con 4.1.1.5) |
| C-6 | «El circuito reproduce al modelo en los casos ensayados» y «coincidieron con el modelo de fase» | Aplicado: «la clase» con 0,925 (Iris) y 29 de 30 (MNIST-5); fase: 0,6 rad |
| C-7 | «Los aportes… son de cuatro clases…» (E-40 a E-44) | Quitado. Los aportes son hechos (teoría, experimentos, biblioteca, sustrato) |
| C-8 | Cierre | Aplicado con el texto de Fable, con 0,848 / 0,906 / 0,759 (cifras de 04) |
| C-9 | Trabajo futuro | Seis pasos concretos (esquinas, lectura diferencial, (QE) con pesos entrenados, K_tot antes y después de reentrenar, carga de amplitud, tolerancias con horizonte mayor). Se quitaron los genéricos (salida continua, no supervisado, otros sustratos) |
| C-10 | Cifras de 05 contra 04 | Revisadas: 0,773; 0,103; 0,750; 0,500; 0,848; 0,828; 0,925; 29/30; 0,906; 0,759; 0,671 (−0,088); 0,912; 0,931; 0,613; 0,177 ± 0,053; 0,740–0,755; 0,749; 0,862; 0,872; 3–10 de 60; 0,99 con 0,26 rad; −2,12 rad; 0,6 rad; 1,7 |
| C-11 | «entre 3 y 10 de 60» (tolerancia) | Ver D-10 |
| C-12 | E-39 («la topología de XOR del libro») | Aplicado: «red 2/1/1 y conexión directa» |

## Apéndice A (ap_deducciones.tex)

| ID | Hallazgo | Estado | Verificación |
|---|---|---|---|
| A-01 | (H3) en A.1.2: la relajación sigue la rama | Aplicado | La frase final de la prueba; «sin la condición de cuenca…» |
| A-02 | «O(ε²)» en el promediado; «basta que sea hiperbólico» | Aplicado: quitado el resto de `eq:ap-lenta`; «basta que» | Ecuación y texto de A.2.2 |
| A-03 | Citas faltantes | Aplicado en A.3 y A.2.2: sin atribución, «que aquí se usa sin demostración». La de Łojasiewicz está en 02 (ver `planD_para_E.md`) | `referencias.bib` no contiene Łojasiewicz, Fenichel ni Hirsch–Pugh–Shub |
| A-04 | Autodual en los estados leídos; ejemplo de dos salidas (salida 4 decodifica x₂, salida 3 decodifica x₁); unicidad verificada en 300 arranques, no demostrada | Aplicado | Texto de A.1.3 |
| A-05 | Condición necesaria mín K_tot,i + |β| > 2η/β; M_E² ≥ 2 por una arista entre nodos libres; valores 3,4; 7,6; 60; 240; pesos entrenados: MNIST-5 y MNIST-10 no la cumplen (mediana 13,3 con 0 de 30; 20,7 con 0 de 10); XOR semilla 3 la cumple por poco (3,12 + 0,35 > 3,4); Iris 13 de 30 | Aplicado. El término |β| solo aplica a salidas y se omitió (la forma usada es una cota inferior de la necesaria, válida) | Cálculo: 2·0,6/0,35 = 3,43 (XOR); 2η/β = 7,6 (Iris, η/β = 3,8); 60 y 240 (η/β = 30 y 120) |
| A-06 | Alcance: la proposición vale para la variante continua, no implementada | Aplicado (una oración) | Texto |
| A-07 | Tasa del amplificador saturante no medida: g₀ se reemplaza por −ρₛN′(ρₛ)/(4C₀) | Aplicado. Se confirmó 2g₀ = −ρₛN′/(2C₀) en el caso cúbico (Fable tenía el mismo valor, y la fórmula con 4C₀ es la de g₀) | Cálculo: N′(ρ) = −(3/2)g₃ρ, ρₛ² = 4g₁/(3g₃) |
| A-08 | Silla en (0, ±π) con valores comerciales; hessiana det −0,077; autovalores −0,016 y 4,898; mínimo en cos θ₄ = −0,922; cos θ₄ = 1 − J²/(2b₄²); con J = 1,74, cos θ₄ = −0,514 (θ₄ = ±2,11), compatible con −2,12 rad | Aplicado en A.8 (sección de estados degenerados), decílo como compatible | Cálculo: det = 3,922·0,961 − 1,961² = −0,076 (redondeo a −0,077); cos⁻¹(−0,514) = 2,12 |
| A-09 | Entrada del inversor: 1/(10 kΩ), 2 s⁻¹, 0,4 % de g₀ | Aplicado | 0,1 mS / 500 s⁻¹ = 0,4 % |

Notas para otros agentes (no editadas aquí):
- C.6 y 4.2.3.1 deben decir que el mínimo degenerado pasa a silla en (0,±π) y referir a la sección de estados degenerados (`sec:c6-integracion`). Lo lleva el agente de C y B.
- 2.1.9.1 (Łojasiewicz): E.

## Muletillas (punto 7) en mis archivos

| Patrón | Antes (04d + 05 + ap) | Después |
|---|---|---|
| «de modo que» | 5 + 5 + 23 | 0 en 04d y 05; 0 en ap (todas reemplazadas por «por eso», «y», «así», «y por eso», punto o coma) |
| «y no» (contraste) | 6 + 6 + 15 | Contrastes reemplazados. Quedan negaciones correctas (p. ej., «y no se implementó» se cambió en 05; en ap quedan «y no es invertible», «y no se requiere», etc., que no son contraste) |
| «no se contrastó» | 2 | 1 en 04d (frecuencias naturales), con su hipótesis |
| «además» | 1 + 2 + 5 | 0 en 04d; 0 en 05; 1 en ap («Además» de frase no reemplazada: «además del mínimo», que es correcto) |
| «es decir» | 0 + 1 + 9 | Se dejaron las ocurrencias que aclaran una cifra. No se hizo reemplazo masivo |
| «queda» | 12 + 14 + 9 | Se usa en sentido de estado; no se reemplazó masivamente |
| E-24, «software», «hardware», «aquí» | 0 en mis archivos | 0 (se quitó «aquí» de ap, línea 270) |

## Balance y consistencia

- Llaves y entornos: `begin`/`end` 52/52 en ap; llaves balanceadas en los cuatro archivos.
- `\ref` y `\label`: no quedan referencias sin etiqueta en 04d, 04_resultados ni 05. En ap, `subsec:c7-identidad-omega` se cambió por `tab:c7-identidad-omega`.
- Etiquetas duplicadas: ninguna.
- Pendiente: solo `\textbf{[pendiente: mediciones del montaje de XOR]}`, una vez en 04d y dos en 05 (la de «caracterización experimental» y la de «si el montaje se comporta como su simulación»). Esa repetición en 05 es la que existía.

## Pendientes y dudas para el autor

1. Tolerancias (4.2.3.2): D no las rehizo. Si el resultado nuevo cambia «3 y 10 de 60», cambian 04d y 05.
2. Cota de A-05: se usa min K_tot + |β|, que es necesaria. La versión fina (|β| solo en salidas) daría una condición algo más exigente. No se aplicó.
3. A-08 y C.6: la cifra 2,12 rad es compatible, no demostrada (decílo así en C.6 y 4.2.3.1).
4. Muletillas: quedan «es decir» y algunos «y no» que no son contraste; no se hizo reemplazo masivo.
