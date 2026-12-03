# Comparación de EP con otros métodos: hallazgos y frases a actualizar

Protocolo: `_aud/protocolo_comparacion.md` (enmienda 1: MNIST-10 fuera por costo de cómputo, registrada antes de ver resultados). Resultados: `experimentos/resultados/COMP_METODOS/resumen.json`. Texto: secciones 3.5 (`capitulos/03d_comparacion.tex`) y 4.5 (`capitulos/04e_comparacion.tex`), apéndice B §«Comparación con otros métodos» y apéndice C §«Comparación con otros métodos: tablas completas».

## Resultados principales

1. **Exactitud.** En XOR, Iris y MNIST-5, todos los métodos superaron a EP en exactitud media de prueba, salvo MLP-par en XOR (sin diferencia). Las 11 comparaciones restantes fueron significativas tras Holm (12 comparaciones, Wilcoxon pareado).
   - XOR: EP 0,773 · MLP-top 1,000 · MLP-par 0,802.
   - Iris: EP 0,843 · MLP-top 0,953 · MLP-par 0,960 · RL 0,954 · SVM 0,953 · BA 0,944. La diferencia está en torno a +0,10/0,12.
   - MNIST-5: EP 0,905 · MLP-top 0,947 · MLP-par 0,958 · RL 0,948 · SVM 0,974 · BA 0,950. La diferencia va de +0,04 a +0,07.
   - RL, con menos parámetros que la red de osciladores (15 contra 23; 155 contra 875), también la superó.
2. **Búsqueda de hiperparámetros de EP.** Con el mismo presupuesto (8 configuraciones, semillas 0 y 1), la búsqueda eligió otra configuración en Iris y MNIST-5. En prueba no se distinguió de la del libro: Iris −0,005 [−0,038; 0,028]; MNIST-5 −0,001 [−0,007; 0,005]. En XOR quedó la del libro, que se reprodujo semilla por semilla (0,773). **La falta de ajuste sistemático no explica la distancia.**
3. **Convergencia.**
   - EP llega a una meseta de exactitud de entrenamiento más baja.
   - En XOR, 2 de 20 semillas alcanzan exactitud de entrenamiento 1,00, en ~204 épocas; MLP-top lo logra en 20 de 20, en ~49.
   - En MNIST-5 todas las semillas alcanzan 0,90, pero EP necesita una mediana de 19,5 épocas contra 2 de MLP-top.
4. **Ruido en entradas.** Las caídas son parecidas a las de los demás métodos. EP conserva su distancia (en Iris pierde algo más que MLP-top; en MNIST-5, algo más con σ_x = 0,8).
5. **Ruido en pesos (resultado favorable a EP).**
   - Con σ_w = 0,1 no hay diferencia con MLP-top.
   - Desde σ_w = 0,2, EP pierde menos que MLP-top en los tres problemas. Con σ_w = 0,4 pierde menos que los dos perceptrones.
   - En MNIST-5 con σ_w = 0,4, EP (0,797) iguala a MLP-par (0,794) y supera a MLP-top (0,729).
   - En XOR la ventaja es en parte aparente, porque EP ya estaba en soluciones de 3 de 4 patrones.
6. **Pocos datos.** EP no se acerca a los demás métodos. En Iris la brecha con MLP-top es similar con el 10 % y con el 100 % de los datos (0,079 contra 0,087). En MNIST-5 es mayor con el 10 % (0,091 contra 0,042). La SVM en Iris con 11 muestras quedó por debajo de EP.
7. **Dispersión.** El desvío entre semillas de EP es mayor que el de MLP-top en XOR e Iris, y similar en MNIST-5 (0,015 contra 0,016). La tasa de éxito de EP es la más baja en los tres problemas.

## Hipótesis

| Hipótesis | Resultado | Nota |
|---|---|---|
| H1 XOR: éxito de EP < MLP-top | **se confirma** | 0,10 contra 1,00 |
| H2 Iris: EP < MLP-top, significativa | **se confirma** | +0,110, p_Holm 2·10⁻⁵ |
| H3 MNIST-5: EP < SVM y < MLP-par, significativas | **se confirma** | +0,069 y +0,053 |
| H4 ruido en pesos σ_w = 0,1: caída de EP no mayor que la de MLP-top (Iris, MNIST-5) | **se confirma** | IC de la diferencia incluye 0 en ambos |
| H5 ruido en entradas σ_x = 0,2: ídem | **se confirma** | límite superior del IC ≥ 0 en ambos (por poco en Iris: [−0,001; 0,024]) |
| H6 brecha con 10 % ≤ brecha con 100 % (Iris y MNIST-5) | **se rechaza** | se cumple en Iris, falla en MNIST-5 |
| H7 desvío de EP > desvío de MLP-top en los tres problemas | **se rechaza** | falla en MNIST-5 (casi iguales) |
| H8 fracción que alcanza el umbral: EP < MLP-top en los tres problemas | **se rechaza** | en MNIST-5 ambas son 1,00; EP necesita unas 10 veces más épocas |

## Qué hay que actualizar en el paso siguiente (no se tocó en este paso)

- **Objetivo 6** (`01c_propuesta.tex`, ítem 6): hoy dice «Comparar el enfoque oscilatorio con las redes neuronales convencionales en el plano estructural y con un perceptrón de la misma topología entrenado por retropropagación». Hay que ampliarlo a una comparación estadística con perceptrones de igual topología y de igual número de parámetros y con RL, SVM y BA, en exactitud, convergencia, tolerancia al ruido, eficiencia con pocos datos y dispersión.
- **Alcance** (`01c_propuesta.tex`, párrafo de la línea 14):
  - «la comparación con retropropagación, a XOR con la misma topología» ya no es cierto: la comparación cubre XOR, Iris y MNIST-5, y no MNIST-10.
  - La misma oración menciona «la medición de consumo energético y de tiempo de cálculo» y «la ventaja de consumo». Por la consigna de no mencionar lo que no se mide, conviene quitarla.
- **Motivación** (`01a_motivacion.tex:3`): habla de consumo. Revisar con la misma consigna.
- **Discusión, limitaciones** (`04d_discusion.tex:19`):
  - «La comparación con retropropagación se hizo solo en XOR, con veinte semillas…» quedó desactualizada.
  - La limitación pasa a ser: comparación en tres problemas pequeños, con la codificación en fase para todos los métodos y redes pequeñas; MNIST-10 fuera.
  - La frase sobre «costo de cómputo» puede quedar como «no se comparó el tiempo de entrenamiento», o quitarse.
- **Discusión** (`04d_discusion.tex:22`): menciona consumo o latencia. Revisar.
- **Conclusiones** (`05_conclusiones.tex`):
  - Agregar el resultado de la comparación: EP por debajo de todos los métodos en exactitud, con diferencias significativas; a la par o mejor con ruido multiplicativo en los pesos; sin ventaja con pocos datos.
  - Revisar el párrafo de la comparación con retropropagación en XOR.
- **Aportes**: agregar uno, «una comparación estadística, con protocolo cerrado y presupuesto de ajuste común, de la red de osciladores entrenada con EP frente a perceptrones y clasificadores de uso corriente en XOR, Iris y MNIST-5».
- **Resumen** (`00_resumen.tex`): una oración con el resultado. Por ejemplo: la red quedó entre 0,04 y 0,12 por debajo de un perceptrón de igual topología, y toleró mejor el ruido en los pesos.
- **Sección 3.2** (`03a2_entrenamiento.tex`): ya remite a 3.5 por la búsqueda de hiperparámetros.

## Dudas abiertas

- La comparación usó la codificación en fase de las entradas para todos los métodos. Es lo que pide «mismo preprocesamiento», pero puede favorecer o perjudicar a algunos métodos.
- La PCA de MNIST-5 se ajustó con el entrenamiento completo de cada semilla, incluida la validación interna de la búsqueda. Afecta por igual a todos los métodos.
- El texto del libro informa ambas configuraciones de EP. Las comparaciones usan la elegida; las cifras publicadas (0,848; 0,906) no cambian.
