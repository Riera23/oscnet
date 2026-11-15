# Registro de cambios, parte A del plan (archivos: 03_implementacion, 03a_simulacion, ap_parametros)

Verificación general: llaves y `\begin`/`\end` balanceados en los tres archivos; signos `$` pares; no quedan «de modo que», «además», «es decir» ni «no se contrastó» en los archivos; «y no» restante solo en «ley no se aplica». No se compiló el libro (los demás archivos están en edición por otros agentes).

## Errores comprobados (punto 1)

| Archivo | Antes | Después | Verificación |
|---|---|---|---|
| 03a, apéndice de inicialización | «cada corrida parte...» sin nombre; la regla de suma compleja aparecía con tres descripciones | «inicialización por suma compleja» como nombre único; «Esta segunda regla» → «La inicialización por suma compleja» | Mismo nombre que ap_parametros y ap_experimentos |
| 03a, sección de entrenamiento y lectura | Frase «...la dinámica sigue siendo la de la clase de gradiente de la sección~\ref{sec:c6-teorema}» | Frase quitada (repetida en el teorema) | Label sec:c6-teorema sigue definido en otro archivo |
| 03a, búsqueda y evaluación | «...Así se distingue si EP puede resolver un problema de con qué frecuencia lo logra.» (frase rota) | «...resolver un problema y con qué frecuencia lo logra.» | Lectura del texto |
| 03a, métricas | Se citaban precisión, exhaustividad y F1 por clase | Solo matriz de confusión (la única reportada, en XOR) | `grep F1` en 03b, 04*, 05 y anexos: sin resultados |
| ap_parametros, B.4 (búsqueda MOEA/D) | «A diferencia del paso..., donde ρ_tot se calculó sobre el lote completo, sin submuestra, y W_max=1.» (sin verbo; además invertía el paso del inicio) | «...que estima ρ_tot sobre una submuestra y usa el W_max del lote, en esta búsqueda se usa el lote completo y W_max=1.» | Coincide con el párrafo de inicio del apéndice (submuestra de 200 casos) |
| ap_parametros, B.3 (XOR exacto) | Grilla 240×240 para todo | 240×240 para la tabla (código `n_grilla_tabla=240`) y 1440×1440 para la figura (04a, `\caption` de la figura de márgenes) | Código y 04a |
| ap_parametros, B.6 (circuito) | «con $g_0=500$... y $R_F=39\,\Omega$ ($g_0=513$)», sin decir qué R_F da 500 | «con $R_F=40\,\Omega$ y $g_0=500$»; «con ... $R_F=39\,\Omega$ ($g_0=513$), valen 0,39 y 0,19» | `docs/spice/gen_falstad.py` define RF=40 (ideal); `mc_tolerancias_xor.py` usa 39 Ω (montaje); 500·40/39 = 513 |
| ap_parametros, tabla de hiperparámetros | Faltaban las filas de la arquitectura espacial | Filas «MNIST-5 espacial» (169/36/5, η=3,0) y «MNIST-10 espacial» (169/36/10, η=12,0), σ₀=0,5, β=0,1, semillas 0–9, 200 épocas, T 60/30, paso adaptativo | ap_experimentos (espacial: misma configuración que MNIST-5, β=0,1, 200 épocas, 60/30) y 03a (169 entradas, 36 ocultos) |
| ap_parametros, entorno | Sin versión de ngspice | «ngspice, en su versión 42 en el entorno de ejecución» | `ngspice -v` → ngspice-42 |
| ap_parametros, B.4 | «...sigue la convergencia y no guía la búsqueda» | «...sigue la convergencia, pero no guía la búsqueda» | Lectura |

No cambiado en estos archivos, pendiente de decisión: versión de PyTorch (no está fijada en el repositorio y PyTorch no está instalado en este entorno, por eso no se escribió); pesos de las semillas 3 y 26 (en el repositorio solo hay normas por época en `normas_pesos.json`, no los pesos finales, así que no se publicaron); remisiones a 2.3.3 y 2.3.6 (no aparecen en estos tres archivos; están en otros).

## Capítulo 3 (punto 2), en 03a

| Cambio | Antes | Después | Verificación |
|---|---|---|---|
| Síntesis de sección | Subsección «Síntesis del simulador» (último bloque) | Eliminada | Su label no tenía remisiones fuera del archivo |
| Lista de cuatro pasos de la época | `\begin{enumerate}` (i)–(iv) | Un párrafo con los mismos pasos (fase libre, dos fases perturbadas, estimador simétrico, actualización) | Mismas ecuaciones y horizontes |
| Estructura | Títulos de subsección con el orden actual | Sin cambio de títulos ni de orden | Regla «títulos sin cambios» (ver nota) |

Nota: el punto 2 pedía renombrar y reordenar las subsecciones de 3.1 a 3.7. Eso choca con la regla «títulos sin cambios», así que no se hizo. Los títulos de «Codificación», «Procedimiento de entrenamiento» y «Búsqueda de arquitectura con MOEA/D» quedan como están. El orden final también depende de la subsección de integradores, que el plan no ubica.

Pendiente de otro grupo (archivo 03b o de tablas): mover la tabla 3.1 (componentes) y las figuras de AND y OR al apéndice B, y el texto propuesto de acoplamiento débil de 3.2.2.3 (es el texto de 03b). No se tocaron.

## Muletillas (punto 7), frase por frase

| Línea (03a) | Antes | Después |
|---|---|---|
| 21 | «cuyos pesos se fijaron a mano y no se entrenan» | «...a mano, sin entrenamiento» |
| 27 | «es decir, 784 intensidades» | «cada una con 784 intensidades» |
| 29 | «y no son comparables» | «por lo que no son comparables» |
| 31 | «blanqueó, es decir, se escaló» | «blanqueó y se escaló» |
| 47 | «de modo que ninguno cruza» | «por eso ninguno cruza» |
| 80 | «...las salidas y no el de todos» | «...las salidas, pero no el de todos» |
| 98 | «de modo que toda influencia» | «; así, toda influencia» |
| 109 | «y no usa PCA» | «, sin PCA» |
| 120 | «y no forman parte de la búsqueda» | «y quedan fuera de la búsqueda» |
| 126 | «de modo que la reevaluación» | «por lo que la reevaluación» |
| 126 | «y no interviene en la selección» | «y queda fuera de la selección» |
| 140 | «...conjunto de entrenamiento, y no se separó» | «...entrenamiento; no se separó» |
| 144 | «de modo que la exactitud» | «así que la exactitud» |
| 144 | «se registran además» | «se registran también» |
| 144 | «con precisión, exhaustividad y F1» | quitado (ver punto 1) |
| 161 | «por cada oscilador libre, es decir, el vector» | «...libre; el vector ... reúne a todos» |
| 200 | «parte de cero y no se aparta de él» | «parte de cero y permanece en él» |
| 204 | «interviene además en los equilibrios» | «interviene también» |
| 221 | «de modo que el término» | «y así el término» |
| ap 60 | «y no ajustada» | «sin ajuste» |
| ap 88 | «es decir, nueve osciladores» | «lo que da nueve osciladores» |
| ap 137 | «y no guía la búsqueda» | «pero no guía la búsqueda» |

Verificación: después de los cambios, `grep` de «de modo que», «además», «es decir», «no se contrastó» da cero en estos archivos.

## Pasos que no se hicieron en estos archivos

- Remisiones «sección 4.1.12 → 4.2.2» y «2.3.3 / 2.3.6»: en 03a y ap_parametros no hay números de sección escritos; todas las remisiones son `\ref`.
- Labels con «software» y «hardware» (`sec:resultados-software`, `sec:resultados-hardware`) se conservan porque se usan en otros archivos; no aparecen en el texto visible.
