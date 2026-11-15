# Aplicado, ronda 3, grupo 1 (resumen, cap. 1, cap. 5, main)

| ID | Estado | Nota |
|---|---|---|
| F-07 | aplicado | 05 «Biblioteca»: se retira «campo y energía coinciden»; dice que no hay prueba automática de equivalencia con la implementación general (sección 3.1.8, `sec:c5-validacion`, que lo declara) y que la relajación por lotes de la búsqueda sí se comparó en una época (2,2e-16). |
| F-09 | no aplica en estos archivos | La frase está en 04d (4.4.12.3). |
| F-14 | aplicado | Verificado con `E01_xor/xor_s*/final.json`: media de prueba 0,7725; prueba perfecta en 2 de 20; exactitud de entrenamiento 1,0 en una y 0,983 en otra; 17 semillas entre 0,733 y 0,767; una en 0,50. Resumen, introducción, 05 (capacidad y cierre) usan 0,75 como referencia y «2 de 20»; 01c no afirmaba «resolvió». |
| F-15 | aplicado | Verificado en tablas `tab:c7-reeval` y `tab:c7-candidatos` de 04a (0,749 frente a 0,862; candidato de 12 aristas 0,872, fijado antes de reentrenar, identificado entre cuatro con datos de prueba). Resumen, 01c y 05 lo distinguen. |
| F-17 | aplicado (parte mía) | Resumen y 01c: «equilibrio único» sustituido por la correspondencia de equilibrios (equilibrio del patrón complementario = el trasladado en π) y los tres casos: mínimo local único al que converge la relajación, mínimo global con regla equivariante, condición inicial trasladada en π. Coincide con el texto de A.4. Las partes (iii)–(vi) caen en otros archivos. |
| F-24 | aplicado | 01c (objetivo sexto y alcance) y 05: «perceptrón multicapa de iguales dimensiones entrenado por retropropagación». |
| F-26(b) | aplicado | 01_introduccion: «la búsqueda de topología con metaheurísticas multiobjetivo» (02c solo busca conectividad). |
| F-26(d) | ya correcto | En mis archivos solo aparece «Rageau y Grollier» (la bibliografía tiene esos dos autores). |
| F-26(h) | aplicado | 01b (sustratos): la lista coincide ahora con las siete familias de la tabla 3.1; CMOS/RC y metal-aislante se mencionan aparte como no comparadas. |
| F-34 | aplicado (dos precisiones) | 05: las redes de XOR (semilla 3), AND y OR (semilla 26) son una red por función, sin tasa de acierto; reentrenar con ω_c=1,0 recuperó 0,177±0,053 y la red reentrenada quedó bajo el control sin separarse de cero (tabla 4.8). Sin veredicto por objetivo; 01c remite solo al capítulo 5, y la introducción dice «presenta las conclusiones». |
| F-35 | aplicado/ya correcto | En mis archivos no aparecen «empuje», «anclaje» ni «arranque por hardware»; «perturbación» se usa de forma uniforme. |
| F-01, F-11 (parte 05) | aplicado | 05 «Sustrato físico»: la solución explícita con resistores E24 decodificó los cuatro patrones a 3 s (`NGSPICE_E24/resumen.json`: fases de salida −0,025; −2,12; −2,119; −0,153; asentamiento 0,91 s); con pesos ideales el mínimo de los patrones mixtos es degenerado y E24 lo elimina. Remisión a `sec:c8-hw-xor` (existe, 4.2.3; el grupo 4 debe tratarla allí). También en resumen y 01c. Pendiente único conservado. |
| F-06/F-31 | no aplicado en 05 | 05 solo dice que (QE) no se verificó numéricamente; el enunciado nuevo y la condición mín K_tot ≫ η/β son del apéndice A (grupo 2). Revisar 05 y «Trabajo futuro» si el apéndice agrega una evaluación. |
| F-10, F-30, F-08 | no aplican | Caen en 03b/04b/apéndice A. |
