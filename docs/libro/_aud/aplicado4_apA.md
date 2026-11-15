# Aplicado, ronda 4, apéndice A

Archivos editados: `anexos/ap_deducciones.tex`, `capitulos/02a_modelos_osciladores.tex` (solo el párrafo de $K_{ij}=\kappa$ en 2.1.4.2). No se cambió ninguna ecuación ni resultado.

Verificación común: balance de llaves y de `\begin`/`\end` en los dos archivos (sin diferencias); cero ocurrencias de «aquí» y de «hardware» en `ap_deducciones.tex`; etiquetas `eq:ap-lenta`, `eq:fases-acopladas`, `eq:gamma-promediada`, `eq:promediado`, `rem:hipotesis-reduccion` y `subsec:transicion` presentes. No se compiló en el directorio del libro.

| Cambio | Estado | Cómo se verificó |
|---|---|---|
| (a) A.1.2 (A2): «En el arranque por hardware» reescrito por contenido: fase de la suma compleja de las entradas fijas y del sesgo; en el oscilador de salida, solo las aristas directas y su sesgo (decisión 2). Sin «hardware». | aplicado | grep de «hardware» en el archivo: cero. Condición de continuidad y exclusión de suma nula sin cambio. |
| (a') Subsección «Relación con el entrenamiento de referencia» (A.6, párrafo sobre XOR): «partió del arranque por hardware» reescrito por contenido. Caso no listado en la nota del coordinador, pero contenía la misma palabra. | aplicado | grep: cero. |
| (b) «aquí» en `ap_deducciones.tex`: 8 ocurrencias (frecuencias fijas; observación de la hessiana; A.2 «no se acota aquí» y «Aquí hay una sola frecuencia» (esta última reescrita en el punto c); frecuencia efectiva $\tilde\omega_i$; compatibilidad binaria; EP en tiempo continuo; capacitancia común). Cada frase reescrita sin la palabra. | aplicado | grep -i «aquí»: cero. Se revisó que cada frase conserve su sujeto y su contenido. |
| (c) A.2 Promediado reordenado en cuatro pasos como 2.1.2.3: sustitución en la ecuación de fases acopladas; reemplazo de $\omega_i$ por $\omega$ con error $O(\varepsilon^2)$; promediado y $\Gamma$; alcance temporal y hessiana no singular. | aplicado | Las ecuaciones (`eq:ap-lenta`, la integral del promedio, `eq:promediado`, `eq:gamma-promediada`) y las hipótesis son las mismas; solo cambió el orden del texto y los encabezados en cursiva. Referencias `\eqref` a 2.1.2.3 verificadas por etiqueta. |
| 2.1.4.2 (`capitulos/02a_modelos_osciladores.tex`): UNA oración agregada tras «la relación que usa la transición»: con pesos uniformes $\kappa$, $\kappa_c=K_c/N$ y la transición se describe con $K=N\kappa$. | aplicado | `subsec:transicion` define $K_c=2/(\pi g(0))$ y usa $K=NK_{ij}$; la notación coincide. Ningún otro texto de 02a se tocó. |

Fuera de este grupo: `anexos/ap_experimentos.tex` aparece modificado en el estado del repositorio; no lo editó este agente. `capitulos/03a_simulacion.tex` y `anexos/ap_experimentos.tex` conservan «arranque por hardware» (ver `aplicado4_g2.md`, punto 6); no se tocaron.
