# Aplicado, ronda 4, grupo 2 (capítulo 2)

Archivos editados: `capitulos/02_fundamentos.tex`, `02a_modelos_osciladores.tex`, `02b_equilibrium_propagation.tex`, `02c_metaheuristicas.tex`. No se editó el apéndice A ni otros capítulos. Copias previas en el scratchpad (`orig_g2/`).

Verificación común: balance de llaves y de `\begin`/`\end` en los cuatro archivos (sin diferencias); cero ocurrencias de «aquí» en los cuatro; todas las referencias `\ref` del capítulo resuelven contra `main.aux` (las etiquetas de capítulo y apéndice se definen fuera de estos archivos).

| Nota | Estado | Cómo se aplicó y se verificó |
|---|---|---|
| Primera oración de 02 | aplicado | Reemplazada por el texto del autor, con `\ref` por etiqueta (`sec:modelos-osciladores`, `cap:ep`, `sec:metaheuristicas`, `ap:deducciones`). Se agregó la expansión «*Equilibrium Propagation* (EP)» en esa oración, porque es la primera aparición de la sigla en el capítulo. |
| «... lo que encarece las relajaciones de EP» | aplicado | Reescrito como «... lo que encarece el aprendizaje por equilibrio de la sección~\ref{cap:ep}». Se cambió también «se vuelve lenta» por «se hace lenta». |
| «monodromía» | aplicado | Sustituida por la descripción: autovalores de la matriz que describe cómo evoluciona, en un período completo, una perturbación lineal pequeña alrededor de $u^{*}$. |
| 2.1.2.3, seguir la deducción | aplicado | Reordenada en pasos: (1) sustitución en la ecuación de fases; (2) reemplazo de $\omega_i$ por $\omega$ con error $O(\varepsilon^2)$; (3) promediado y función $\Gamma$; (4) alcance temporal y condición de hessiana no singular. Mismas ecuaciones, mismas hipótesis y mismo resultado. Se quitó la frase «en la variable lenta tras el cambio casi identidad». |
| Observación 2.1.3 | aplicado | Corregida la condición de esclavización: la frase decía «acoplamiento comparable a la amplitud de la oscilación», lo que es dimensionalmente incorrecto; ahora dice que el acoplamiento se acerca a la tasa de relajación de la amplitud. Se reescribió la frase sobre Kuramoto para que diga que el modelo se adopta y que sus resultados de campo medio se toman de la referencia. |
| «aquí» (aparece mucho) | aplicado | Tres ocurrencias en 02a (truncamiento, «En esta ecuación», «Lo que cambia es la dinámica»). Cero en el capítulo. |
| 2.1.3.2 mencionar EP | aplicado | «... el aprendizaje por EP, como se verá en la sección~\ref{cap:ep}». |
| Frase de la hessiana singular en XOR | aplicado, verificado | Verificada a mano con la deducción de `ap_deducciones.tex` (párrafo «Un caso en que (A2) no vale», sección `sec:ap-ep-toro`): energía en patrones mixtos $\kappa[2\cos(\theta_3-\theta_4)-2\cos\theta_3-\cos\theta_4]$, mínimo $-3\kappa$ en $(0,\pm\pi)$, hessiana $\kappa\begin{psmallmatrix}4&-2\\-2&1\end{psmallmatrix}$ con determinante nulo. La frase es correcta. Se quitó la cita con número de sección: ahora remite a `sec:ap-ep-toro` por etiqueta y al párrafo por su título. |
| ¿Falta desarrollo cuando $K_{ij}\neq K/N$? | aplicado | Agregado en 2.1.4.2 (campo medio): con $K_{ij}=\kappa$ uniforme, la identidad de campo medio da $N\kappa\,r\sin(\Psi-\theta_i)$, o sea $K=N\kappa$ (relación que ya usa la sección de transición). Sin normalización por $N$. Con pesos no uniformes no hay campo medio único. |
| «Esto exige puntos críticos no degenerados; para las redes entrenadas no se demostró» | aplicado (reescrito con explicación) | No se demuestra ni se verifica: la condición depende de los pesos que produce el entrenamiento, y el procedimiento no verifica la definitud de la hessiana en los equilibrios alcanzados (coincide con la discusión, que dice lo mismo). En el repositorio solo hay comprobación de espectro para la solución explícita de XOR (cuadrícula de $\kappa$ y $\omega$), no para redes entrenadas. Si el autor quiere evidencia, haría falta calcular el espectro de la hessiana en los equilibrios de las redes entrenadas: no se hizo. |
| $\beta$ usado antes de definirlo (primer párrafo de 2.2) | aplicado | Definido en el primer párrafo, en su primera aparición: «la escala de la perturbación $\beta$, que mide cuánto empuja el objetivo al sistema». La definición de la subsección de fases se mantiene. |
| Quitar 2.2.1.1 y arrancar en la siguiente | aplicado | Eliminada la subsección «Motivación» (`subsec:ep-motivacion`). La cita a Scellier y Bengio pasó al párrafo inicial de 2.2. La comparación con retropropagación queda en 2.2.5. Ninguna referencia apuntaba a la etiqueta eliminada. |
| Corolario 2.2.2 y su demostración | aplicado (solo redacción) | Enunciado reescrito: el cociente unilateral se escribe como $[\mathsf{k}(\beta)-\mathsf{k}(0)]/\beta$, igual que en \eqref{eq:gradiente-ep}; regularidades explícitas en cada caso. El contenido matemático no cambia y coincide con la demostración del apéndice (párrafos «Cociente unilateral» y «Cociente simétrico», `ap_deducciones.tex`, líneas 76–78), que no se tocó. |
| Síntesis de 2.2.6 nombra cosas ajenas | aplicado | Quitados el procedimiento de entrenamiento (capítulo 3) y la mención a metaheurísticas. Queda solo contenido de EP. |
| Síntesis de las demás secciones | aplicado | 2.1.10: quitado «que usa EP». 2.3.9: quitada la referencia al capítulo 4 y a la exactitud con datos de prueba; se mantiene la remisión al apéndice de parámetros. La síntesis del capítulo (al final de 02c) no se cambió: resume el capítulo, no una sección. |
| Metaheurística: números 69, nueve, 51/69 | aplicado | Quitados. Se reemplazó por la razón cualitativa: la codificación solo admite aristas hacia las salidas desde la última capa activa, así que $\mathcal O_2$ no llega a 1 y $\mathcal O_3$ sí puede llegar. Los números son correctos para tres capas de tres (69 aristas, 9 ocultos) en el código (`experimentos/moead_capas.py`, con `D_EDGES` y `NH`); se dejan fuera del texto por la nota del autor. |
| «archivo externo» | aplicado | Renombrado a «conjunto no dominado» (título de la subsección y cuerpo), y en la síntesis. Etiqueta `sec:c6-archivo` sin cambio. |

## Para el coordinador: cambios en el apéndice A (no editado por este agente)

1. `anexos/ap_deducciones.tex`, línea ~100, (A2): «En el arranque por hardware (sección~\ref{subsec:c4-salidas})» debe describirse por su contenido (decisión 2: fase de la suma compleja de las entradas fijas y del sesgo, y en el oscilador de salida solo las aristas directas y su sesgo). Sin el término «hardware».
2. Mismo archivo, líneas ~131, ~175, ~218, ~332, ~491 y ~573: «aquí» (decisión 2: quitar la muletilla).
3. Mismo archivo, línea ~218 (promediado, A.2): «Aquí hay una sola frecuencia rápida». Conviene alinear el orden de la deducción con el nuevo 2.1.2.3 (sustitución, reemplazo de $\omega_i$, promediado, alcance), sin cambiar ecuaciones.
4. Párrafo «Un caso en que (A2) no vale» (A.1.2): verificado, correcto; no requiere cambios matemáticos. El capítulo 2 ya lo cita por título y por etiqueta.
5. Corolario 2.2.2 y demostración (A.1.1, párrafos «Cociente unilateral» y «Cociente simétrico»): consistentes con el enunciado reescrito. No requiere cambios.
6. Fuera de este grupo, con el mismo criterio de vocabulario (decisión 2): `capitulos/03a_simulacion.tex` usa «arranque por software» y «arranque por hardware» en varias líneas (~7, 90, 124, 164, 209, 257); `anexos/ap_experimentos.tex` tiene «arranque por hardware».

## Dudas para el autor

- «Puntos críticos no degenerados»: si quiere que el capítulo afirme algo más que «no se demuestra», hay que calcular el espectro de la hessiana en los equilibrios de las redes entrenadas. Hoy no está hecho.
- La expansión de EP quedó en la primera oración del capítulo 2, que el autor pidió reemplazar por su texto. Si prefiere la expansión en otra parte, se mueve.
