# Registro de la parte E (resumen, capítulo 1, capítulo 2)

Archivos editados: capitulos/00_resumen.tex, 01_introduccion.tex, 01a_motivacion.tex, 01b_estado_arte.tex, 01c_propuesta.tex, 02a_modelos_osciladores.tex, 02b_equilibrium_propagation.tex, 02c_metaheuristicas.tex. Ningún archivo del anexo ni de otros capítulos se tocó. Compilación de control en una copia de trabajo (fuera del directorio del libro): sin errores, sin referencias indefinidas, 126 páginas (antes de las partes A-D).

## Resumen (00)
- Bloque único de unas 340 palabras (incluido el pendiente). Cifras verificadas contra 04a, 04b, 04c y 04d: 0,773 (XOR, 20 semillas; azar 0,50; nivel sin capa 0,75; una semilla con entrenamiento completo y dos con prueba perfecta), 1,000 del perceptrón con la topología 2/1/1 y conexión directa (04a, líneas 90-91), 0,848, 0,906, 0,759 (10 semillas, red plana), 0,671 (espacial 13×13, 10 semillas), 0,749 frente a 0,862 y 0,872 (Iris), 0,828 y 0,020 (circuito), 0,925 de acuerdo de clase en Iris (04c), 29 y 28 de 30 en MNIST-5.
- «coincidieron con el modelo de fase» → «con la misma clase».

## Capítulo 1
- 1.1: «otra vía» reemplazada por el texto propuesto; «esa vía es válida» quitado.
- Apertura: una sola hoja de ruta (la del trabajo, en 01_introduccion); se quitó la del capítulo 1.
- 1.2 apertura: quitados los dos enunciados de señalización.
- 1.2.4 final: quitada la promesa de comparar familias; el sustrato elegido se describe como elegido y las demás familias «no se compararon».
- 1.3.1: último párrafo («Las conclusiones se presentan…», «El alcance…») eliminado.
- 1.3.2: quitado «El alcance delimita lo que se estudia»; la frase sobre la validación del montaje se reemplazó por la del texto propuesto, con el pendiente en formato. (El plan no traía el texto; lo redacté.)
- 1.3.3: «validada contra soluciones cerradas» → pruebas automáticas de integradores y energía (dice lo mismo que el capítulo 3); redes elegidas → red elegida por validación 0,749 frente a 0,862 y candidato de 12 aristas 0,872 con sesgo; «en XOR y en redes entrenadas» → el desajuste de fase se midió solo en la solución explícita; quitado el paréntesis repetido sobre el desfase de la impedancia (queda en 3.2.2 y en la conclusión). (Texto redactado por mí; el plan no lo traía.)
- Estilo: «en gran medida» quitado; «es un paso hacia» reemplazado; «hardware» y «software» del texto reemplazados (los \ref a etiquetas con esas palabras se mantienen, no son texto).
- No se tocó «E-23» (no identificado en el repositorio; ver abajo).

## Capítulo 2
- 2.1.2.2: reducción de fase en tres pasos numerados (regla de la cadena, evaluación sobre el ciclo con O(ε²)/o(ε), PRC y adjunta). Ecuación (2.8): el punto ya no va dentro de la ecuación; la condición «0<ε≪1» y «ς acotada» pasa al texto.
- 2.1.2.3: resto O(ε²) y error O(ε) en tiempos O(1/ε) explicados; «hace falta» → «basta que el equilibrio promediado sea hiperbólico»; H definida en la hessiana de la energía de la red. Promediado en tres pasos (sustitución, promedio, dependencia solo de Δθ).
- 2.1.4.2: pesos uniformes k; K = Nk; k_c = K_c/N; se quitó la frase duplicada.
- 2.1.7.3: el párrafo sobre la solución explícita de XOR pasó a 2.1.8 (Estabilidad de la red), sin cambios de contenido.
- 2.1.9.1: «resultado conocido» quitado; Łojasiewicz sin atribución (la obra no está en referencias.bib).
- 2.1.10: síntesis eliminada.
- 2.2.1.3: estimador de EP en tres pasos numerados (envolvente, derivadas cruzadas, límite).
- 2.2.1 tras el teorema: párrafo reescrito en (H2), (H3) y la hipótesis local (hessiana invertible en β=0).
- 2.2.2.3: la frase sobre β→0 se movió a 2.2.3 (después del corolario), para no citar un corolario antes de enunciarlo.
- 2.2.2.5 (QE): q, M_E y ν₁ no se definen en el cuerpo; se remiten a la sección A.6 (etiqueta ap:ep-continuo). La condición necesaria queda escrita como min K_tot,i + |β| > 2η/β (equivale a 4ϱ); antes decía η/β.
- 2.2.4: quitado «Estas limitaciones acotan el régimen…».
- 2.2.6: síntesis eliminada.
- 2.3.9 (02c): síntesis de la sección eliminada; queda una sola síntesis del capítulo (\subsection*{Síntesis del capítulo} en 02c), reescrita sin «El capítulo fijó tres piezas».
- «EP no ajusta la arquitectura»: una sola vez (02c, 2.3.1); la frase de 02c «que EP no ajusta» en la introducción de MOEA/D quitada.
- Muletillas en mis archivos: «de modo que», «además» y «es decir» quedan en 0 (se revisó cada ocurrencia); «y no» queda en 3 como contraste legítimo; «queda» en 9 (uso no retórico).

## Pendientes y atribuciones a cotejar (marcadas con % COTEJAR en el fuente, no en el PDF)
- 01b, propiedades asociativas oscilatorias (\cite{hoppensteadt1999}).
- 01b, «tanques RLC activos» entre los candidatos sin cita.
- 01b, «agravada por el ruido térmico» atribuido a las revisiones citadas.
- Único pendiente en texto: \textbf{[pendiente: mediciones del montaje de XOR]}, en 00, 01_introduccion, 01c (dos veces).

## Para verificación de E-xx
- La lista E-01 a E-48 de Fable no está guardada en el repositorio (prompt_fable_2/3 solo describen el formato). Se aplicaron los patrones que el plan describe (síntesis duplicadas, cierres con «Así», «resultado conocido», «La proposición siguiente dice», «El capítulo fijó…», «Estas limitaciones…», «en gran medida», «es un paso hacia»). E-23 y E-48 no pudieron asignarse; quedan sin cambio.
