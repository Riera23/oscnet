# Aplicado, ronda 4, grupo 1

Archivos editados: `capitulos/00_resumen.tex`, `01_introduccion.tex`, `01a_motivacion.tex`, `01b_estado_arte.tex`, `01c_propuesta.tex`, `05_conclusiones.tex`. `main.tex` sin cambios (no hacían falta títulos nuevos).

Verificación: balance de llaves y de `\begin`/`\end` en los seis archivos (sin entornos); búsqueda por texto de «aquí», «E24», «serie», «sino», «2-4-1», «sin conexión directa», «software» o «hardware» como título, «en definitiva», «cabe destacar», «robusto», «protocolo»; los únicos marcadores de pendiente son `\textbf{[pendiente: mediciones del montaje de XOR]}`. No se compiló en el directorio del libro.

## Capítulo 1

| # | Nota del autor | Estado | Cómo se aplicó y verificó |
|---|---|---|---|
| 1 | Frase de Hopfield («opera de forma análoga… relaja hacia…») | Aplicado | `01a_motivacion.tex`: «en ese caso la red es análoga a una red de Hopfield, que relaja hacia mínimos locales de esa función». Sin «aquí». |
| 2 | Frase «una vía de aprendizaje distinta de la retropropagación» | Aplicado | `01a_motivacion.tex`: «EP sigue otra vía: las dos fases usan la misma dinámica, de modo que el gradiente no se calcula capa por capa…». Se quitó «es, así,». |
| 3 | «Brecha y posicionamiento» no gusta | Aplicado | Título de subsección en `01b_estado_arte.tex`: «Lo que la literatura no reúne». Etiqueta `sec:c1-brecha` conservada. |
| 4 | Retropropagación con la topología correcta | Aplicado | `01c_propuesta.tex` (objetivo sexto y alcance): perceptrón de dos entradas, una oculta, una salida y conexión directa. Ch.1 no menciona cifras de la comparación. Ver dudas 1 y 2. |
| 5 | Diferencia entre alcance y contribución; ¿hace falta todo eso en el alcance? | Aplicado | Alcance: qué se estudia y qué queda fuera (problemas, sustrato, límites, MNIST-10, Stuart–Landau, consumo no medido). Contribución: qué aporta. Se quitó de alcance el detalle de la comparación y la remisión a la discusión. |
| 6 | Quitar de la contribución los tres casos de correspondencia de equilibrios | Aplicado | `01c_propuesta.tex`: la contribución dice «bajo la hipótesis de correspondencia de equilibrios entre cada patrón y su complemento» sin enumerar casos. |
| 7 | Sin resultados numéricos en la contribución ni en ch.1 | Aplicado con excepción | Quitadas las cifras de la introducción (`01_introduccion.tex`), de la contribución y del alcance. Queda en `01b_estado_arte.tex` la cifra de Rageau y Grollier ($97{,}77\,\%\pm0{,}08\,\%$), que es de un trabajo citado y no de este; se conserva. Ver duda 3. |
| 8 | Agregar que el circuito se implementó en el montaje físico tras su simulación | Aplicado | `01c_propuesta.tex`, contribución: «Tras esa simulación, el mismo circuito se implementó en un montaje físico de XOR en el IFIS». |
| 9 | ¿Hace falta la sección 1.3.4? | Aplicado (eliminada) | La subsección «Síntesis» repetía la pregunta, la brecha y el aporte ya dichos en la introducción y en el resumen. Se eliminó; `01c_propuesta.tex` termina en la contribución. No había remisiones a su etiqueta. |
| 10 | Resultados numéricos de MOEA/D fuera de ch.1 | Aplicado | La contribución describe la búsqueda de topología en términos cualitativos («no superaron a la red plana»). Sin 14 ni 12 aristas, ni 0,749 ni 0,872. |
| 11 | No repetir «solución explícita» | Aplicado | En ch.1 queda una sola mención, en la contribución. En `00_resumen.tex` queda una. |
| 12 | «deducciones largas» → demostraciones (nota sobre apéndice) | Aplicado | `01_introduccion.tex`: «las demostraciones están en el apéndice». |

## Capítulo 5

| # | Nota del autor | Estado | Cómo se aplicó y verificó |
|---|---|---|---|
| 13 | Aportes muy escuetos | Aplicado | «Aportes» pasa de un párrafo a cinco: caracterización, teoría (tres piezas, con el uso de la solución explícita como referencia), biblioteca con sus dos límites, resultados experimentales (incluido el negativo de MOEA/D) y sustrato RLC con sus hipótesis. Sin cifras nuevas. |
| 14 | «Otros sustratos» con contenido concreto | Aplicado | Tomado de `03b_materiales_sistema_elegido.tex` (tabla de familias y sección de síntesis): STNO (programación limitada), memristor (conductancia que no cambia de signo, par diferencial, variabilidad ciclo a ciclo), OPO (lazo externo), Josephson (criogenia) y químicos (escala temporal). Se indica la secuencia de trabajo por familia. |
| 15 | El cierre es pésimo | Aplicado | Reescrito como respuesta a la pregunta del trabajo (sí, con alcance acotado; límites en XOR, Iris, MNIST-5 y topología; el sustrato en su régimen), sin repetir el resumen y sin cifras. Cierra con la comprobación pendiente. |
| 16 | Serie E24 (decisión 9 y 2) | Aplicado | Se reemplazó por «valores comerciales de resistencia». Sin «E24» ni nombre de serie. |
| 17 | Mínimo degenerado con pesos ideales; redondeo lo elimina; casi degenerado (autovalor 0,03) | Aplicado | Dicho en la subsección de sustrato sin mencionar la variante con $b_4 = 1/1{,}2$. El valor 0,03 no se repite en el capítulo. |
| 18 | Frase de XOR con tres escalas de acoplamiento (05 y 00) | Aplicado en 05; no aplica en 00 | Se usa la formulación de `04a_software.tex` (subsección `subsec:c7-xor-relajacion`): relajación libre desde la misma condición inicial, decodificación correcta para $\kappa=0{,}5$, $1$ y $2$. `00_resumen.tex` no tiene esa frase. |
| 19 | Comparación con retropropagación (decisión 1) | Aplicado con excepción | Topología 2-1-1 con conexión directa, 8 semillas, 7 parámetros. Cifras de EP: media 0,688, desvío 0,116, mediana 0,750, mínimo 0,500, máximo 0,750, tomadas de `resumen.json`. Épocas: 2000 para retropropagación y 250 para EP, según `resumen.json` y `04d_discusion.tex`. Ver duda 1. |
| 20 | Marcador de pendiente | Mantenido | Solo `\textbf{[pendiente: mediciones del montaje de XOR]}` en 00, 01, 01c (dos), 05 (dos). |

## Dudas para el autor

1. **Épocas de la comparación.** La decisión 1 dice «1,000 en todas». `resumen.json` y `04d_discusion.tex` dicen 2000 épocas para retropropagación y 250 para EP. Se usó lo que dice el repositorio. Si el autor quiere 1000 en ambos, hace falta reejecutar el experimento y cambiar la cifra de EP en `05_conclusiones.tex` y en `04d_discusion.tex`.
2. **Capítulo 4 (grupo 2 o 3).** `04a_software.tex`, línea 91, dice todavía «2-4-1, sin conexión directa» y «17 parámetros». Hay que corregirlo allí.
3. **Cifra de Rageau y Grollier en ch.1.** Se mantiene por ser un resultado citado. Si la regla del autor es ninguna cifra en el capítulo 1, se quita en `01b_estado_arte.tex`.
4. **Frase de la sección «Otros sustratos».** Dice que los nano-osciladores de par de espín son «la referencia conceptual más cercana». Viene de `03b` (referencias conceptuales); confirmar que el autor la acepta.
