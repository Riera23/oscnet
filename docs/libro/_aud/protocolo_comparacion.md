# Protocolo cerrado: comparación de la red de osciladores (EP) con otros métodos

Fijado el 2026-12-02, antes de correr ningún experimento de la comparación. Toda desviación posterior se registra al final como enmienda, con su motivo.

## 1. Objetivo

Medir, con los mismos datos, particiones, semillas y preprocesamiento, cómo se ubica la red de osciladores entrenada con propagación de equilibrio (EP) frente a un perceptrón multicapa (MLP) y a tres clasificadores clásicos, en exactitud, convergencia, tolerancia al ruido, eficiencia con pocos datos y dispersión entre semillas. No se fija de antemano un umbral de "competitivo": se informan diferencias, intervalos y valores p ajustados, y el juicio queda al lector; el texto comenta los resultados solo después de exponerlos.

## 2. Problemas, datos y particiones

Se usan las funciones de carga del libro (`experimentos/worker.py:cargar`) con la configuración de referencia de cada problema; todos los métodos reciben exactamente los mismos arreglos `Xtr, ytr, Xte, yte` (entradas en fase, en radianes).

| Problema | Configuración de origen | Entrenamiento / prueba | Partición | Semillas finales |
|---|---|---|---|---|
| XOR | `E01_xor` (2/1/1 con conexión directa) | 60 / 20 réplicas ruidosas (σ = 0,12 rad) | fija (semilla de partición 0); la semilla cambia la inicialización | 0 a 19 |
| Iris | `E03_iris_protocolo_T60` (4/1/3) | 112 / 38 | por semilla, estratificada | 0 a 29 |
| MNIST-5 | `E04_mnist5_protocolo` (30/20/5) | 1200 / 300 | por semilla; PCA de 30 componentes ajustada con el entrenamiento | 0 a 29 |
| MNIST-10 | `E05_mnist10_protocolo` (30/20/10) | 2400 / 600 | por semilla; PCA igual | 0 a 9 |

Las semillas finales son las del libro para cada problema. La semilla s fija la partición (salvo XOR), la inicialización de cada modelo y su azar interno (`random_state = s`).

Validación (para la búsqueda de hiperparámetros): partición interna estratificada 80/20 del conjunto de entrenamiento de la semilla, con `random_state = 1000 + s`. La prueba no se usa en la búsqueda. La PCA de MNIST queda ajustada con el entrenamiento completo de la semilla (incluida la validación interna); el efecto alcanza por igual a todos los métodos.

Un script (`experimentos/comparacion_verificar_particiones.py`) calcula el hash SHA-256 de `Xtr, ytr, Xte, yte` y de los índices de validación por problema y semilla, tal como los recibe cada método, y falla si difieren entre métodos o con la carga de las corridas de referencia.

## 3. Métodos

- **EP**: red de osciladores con la topología y la configuración de referencia del libro.
- **MLP-top**: perceptrón con la misma topología que la red de osciladores: mismas entradas, mismo número de ocultas (tangente hiperbólica), mismas salidas y conexión directa entrada–salida; igual número de parámetros (7, 23, 875 y 1130). Salida sigmoidea con entropía cruzada binaria en XOR; softmax con entropía cruzada en los demás. Extiende el código de `experimentos/comparacion_retropropagacion_xor.py`.
- **MLP-par**: perceptrón de una capa oculta tanh, sin conexión directa, con el ancho cuyo número de parámetros es el más cercano al de EP (empate: el mayor): XOR 2 ocultas (9 parámetros), Iris 3 (27), MNIST-5 24 (869), MNIST-10 27 (1117).
- **RL** (regresión logística multinomial), **SVM** (núcleo gaussiano) y **BA** (bosque aleatorio), de scikit-learn, en Iris, MNIST-5 y MNIST-10.

Ambos MLP se entrenan con Adam en minilotes de 32, con el mismo número de épocas que EP en cada problema (XOR 250, Iris y MNIST 200).

## 4. Búsqueda de hiperparámetros (mismo presupuesto para todos)

- Presupuesto: 8 configuraciones por método y problema, evaluadas con las semillas de búsqueda 0 y 1 sobre la validación interna. Se elige la de mayor exactitud media de validación; los empates se resuelven por el menor índice.
- Configuraciones: la 0 es la de referencia (EP: la del libro; MLP: tasa 0,01, sin regularización, escala inicial 0,5; RL: C = 1; SVM: C = 1, γ = "scale"; BA: 200 árboles, profundidad libre, `max_features = sqrt`); las 7 restantes se sortean con un generador de semilla fija (12345 + índice del método).
- Espacios: EP: η = η_ref·2^U(−1,1), β = β_ref·2^U(−1,1), escala inicial U(0,3; 1,0). MLP: tasa log-U(10⁻³; 3·10⁻¹), L2 = 0 o log-U(10⁻⁵; 10⁻²) con probabilidad 1/2, escala inicial U(0,2; 1,0). RL: C log-U(10⁻³; 10³). SVM: C log-U(10⁻²; 10³), γ log-U(10⁻⁴; 10¹). BA: árboles ∈ {100, 200, 500}, profundidad ∈ {libre, 3, 5, 10, 20}, `max_features` ∈ {sqrt, 0,5}.
- Hasta ahora EP no tuvo búsqueda sistemática; se le aplica este mismo presupuesto. Si gana la configuración de referencia, se reutilizan las corridas del libro (y se verifica que reproducen sus cifras); si gana otra, se reentrena con todas las semillas finales y se informan las dos.
- La configuración elegida se reentrena con el conjunto de entrenamiento completo de cada semilla final y se evalúa una sola vez en la prueba.

## 5. Medidas

1. **Exactitud de prueba**: media, mediana, desvío muestral, mínimo y máximo por método; intervalo t de 95 % de la media. Diferencias pareadas por semilla (otro método menos EP) con intervalo t de 95 % y prueba de rangos con signo de Wilcoxon (bilateral). Corrección de Holm sobre la familia de todas las comparaciones de exactitud EP contra otro método (2 en XOR y 5 en cada uno de los otros tres problemas: 17), α = 0,05.
2. **Convergencia**: curvas de costo de entrenamiento y de exactitud de entrenamiento por época (los costos de EP y de los MLP tienen escalas distintas y no se comparan entre sí; sí sus formas y la exactitud). Épocas hasta un umbral de exactitud de entrenamiento: XOR 1,00; Iris 0,90; MNIST-5 0,90; MNIST-10 0,75. Se informa la fracción de semillas que lo alcanzan y la mediana de épocas entre ellas. Solo EP y los MLP (los clasificadores clásicos no tienen épocas).
3. **Tolerancia al ruido** (sin reentrenar, sobre los modelos finales): (a) entradas: ruido gaussiano aditivo en las fases de prueba, σ_x ∈ {0,1; 0,2; 0,4; 0,8} rad, para todos los métodos; (b) pesos: ruido multiplicativo w(1 + σ_w ξ) en todos los parámetros entrenables, σ_w ∈ {0,05; 0,1; 0,2; 0,4}, para EP y los MLP. Diez repeticiones por semilla y nivel, con realizaciones de ruido de entrada idénticas para todos los métodos. Se informa la caída media de exactitud respecto de la evaluación sin ruido y la diferencia pareada de caídas (MLP-top menos EP) con intervalo t.
4. **Eficiencia con pocos datos**: curvas de aprendizaje con fracciones {0,1; 0,25; 0,5; 1,0} del entrenamiento (submuestra estratificada, `random_state = 2000 + s`), semillas 0 a 9, con los hiperparámetros elegidos en la búsqueda (no se reajustan por fracción). La prueba es la completa de cada semilla.
5. **Dispersión y tasa de éxito**: desvío entre semillas y rango intercuartílico; tasa de éxito = fracción de semillas cuya exactitud de prueba alcanza el umbral del punto 2 (XOR: 1,00).
6. **Característica agregada — conteo de parámetros**: se tabula el número de parámetros entrenables de cada modelo (para RL y SVM: coeficientes y vectores de soporte; BA: nodos), porque la comparación de exactitud sin el tamaño del modelo no indica bajo qué condiciones es competitivo un modelo pequeño.

## 6. Hipótesis (proposiciones afirmativas, fijadas antes de ver resultados)

- **H1 (XOR)**: con los mismos datos ruidosos de XOR, la tasa de éxito de EP 2/1/1 es menor que la del MLP-top.
- **H2 (Iris)**: en Iris, la exactitud media de prueba de EP es menor que la del MLP-top, con diferencia pareada significativa tras Holm.
- **H3 (imágenes)**: en MNIST-5 y en MNIST-10, la exactitud media de prueba de EP es menor que la de la SVM y la del MLP-par, con diferencias significativas tras Holm, y la diferencia con la SVM es mayor en MNIST-10 que en MNIST-5.
- **H4 (ruido en pesos)**: con σ_w = 0,1, la caída media de exactitud de EP no supera a la del MLP-top en Iris ni en MNIST-5 (intervalo t de 95 % de la diferencia de caídas, MLP-top menos EP, con límite superior ≥ 0).
- **H5 (ruido en entradas)**: con σ_x = 0,2 rad, la caída media de exactitud de EP no supera a la del MLP-top en Iris ni en MNIST-5 (mismo criterio que H4).
- **H6 (pocos datos)**: en Iris y MNIST-5, la diferencia media de exactitud MLP-top menos EP con el 10 % del entrenamiento no es mayor que con el 100 %.
- **H7 (dispersión)**: el desvío entre semillas de la exactitud de prueba de EP es mayor que el del MLP-top en los cuatro problemas.
- **H8 (convergencia)**: la fracción de semillas que alcanzan el umbral de exactitud de entrenamiento es menor para EP que para el MLP-top en los cuatro problemas.

## 7. Reproducibilidad

Resultados en `experimentos/resultados/COMP_METODOS/` (JSON por problema, método y semilla, con la configuración elegida y las configuraciones de la búsqueda). `entorno.json` registra versiones de Python, NumPy, SciPy, scikit-learn y PyTorch, el procesador y el tiempo de cómputo de cada bloque, solo como dato de reproducibilidad. Se informan también los resultados desfavorables a EP.

## Enmiendas

**Enmienda 1 (2026-12-02, durante la búsqueda de hiperparámetros, antes de ver ningún resultado de validación ni de prueba).** MNIST-10 se retira de la comparación por su costo de cómputo: cada corrida de EP de la búsqueda requería del orden de una hora y media de CPU con 2400 imágenes, y la búsqueda, las corridas finales y las curvas de aprendizaje sumaban decenas de horas. Se descartaron las corridas parciales de MNIST-10 (ninguna había terminado). Consecuencias: la familia de Holm pasa de 17 a 12 comparaciones (2 en XOR y 5 en Iris y en MNIST-5); H3 queda restringida a MNIST-5 («en MNIST-5, la exactitud media de prueba de EP es menor que la de la SVM y la del MLP-par, con diferencias significativas tras Holm»), sin la parte que comparaba MNIST-5 con MNIST-10; H7 y H8 se refieren a los tres problemas restantes. Las cifras publicadas de MNIST-10 no cambian.

**Enmienda 2 (2026-12-03, introducida DESPUÉS de ver los resultados de prueba).** El punto 4 preveía comparar EP con la configuración elegida por la búsqueda cuando difiriera de la de referencia. La búsqueda eligió otra configuración en Iris (config 2) y en MNIST-5 (config 7), y la primera versión de la comparación usó esas corridas (media 0,843 y 0,905), que no coinciden con las cifras de EP del resto del libro (0,848 y 0,906). Para que las cifras de EP sean idénticas en todo el libro, se decide, con los resultados ya vistos, que la comparación use para EP la configuración de referencia (config 0) en los tres problemas (XOR 0,773; Iris 0,848; MNIST-5 0,906), y que la configuración elegida por la búsqueda se informe como análisis de sensibilidad. Diferencia elegida menos referencia: Iris −0,005 [−0,038; 0,028], p = 0,20; MNIST-5 −0,001 [−0,007; 0,005], p = 0,85 (Wilcoxon, sin corregir); sin diferencia apreciable. Consecuencias: cambian las cifras de EP en Iris y MNIST-5 y todas las que dependen de ellas (diferencias pareadas, tasas de éxito, épocas hasta el umbral, ruido, curvas de aprendizaje). Las decisiones de las hipótesis se mantienen salvo H7, que pasa de rechazada a confirmada por un margen mínimo: desvío entre semillas de EP en MNIST-5 0,0166 frente a 0,0156 del MLP-top. Las corridas con la configuración elegida se conservan en `COMP_METODOS/final_ep_elegida/` y `curvas_ep_elegida/`.

**Enmienda 3 (2026-12-06, introducida DESPUÉS de ver todos los resultados, a raíz de una revisión crítica del análisis).** Se cambian tres cosas del análisis; no se corre ningún experimento nuevo y todas las cifras salen de las mismas corridas (`experimentos/comparacion_analisis.py`, `resumen.json`).

1. *Error de especificación en H4 y H5.* Con d = caída(MLP-top) − caída(EP), d > 0 significa que EP pierde más. La hipótesis dice «la caída de EP no supera a la del MLP-top», y eso se refuta si el límite **inferior** del intervalo t de 95 % de d es mayor que cero. El criterio escrito en el punto 6 («límite superior ≥ 0») solo se habría incumplido si EP perdiera significativamente *menos*, de modo que no podía detectar lo que la hipótesis afirma; con él, H5 figuraba como confirmada aunque EP perdía más. Se adopta el criterio corregido y se informan los dos. H4 (σ_w = 0,1): Iris [−0,021; 0,009], MNIST-5 [−0,007; 0,002]; se sostiene con ambos criterios. H5 (σ_x = 0,2 rad): Iris [0,007; 0,040], MNIST-5 [0,0001; 0,008]; con el criterio corregido se rechaza (en MNIST-5 el límite inferior es positivo por un margen mínimo); con el original se habría «confirmado».
2. *H6 y H7 con intervalos.* El protocolo las decidía con estimaciones puntuales, lo que convertía diferencias del orden del ruido entre semillas en confirmaciones o rechazos (H7 había pasado a confirmada en la Enmienda 2 por 0,0166 frente a 0,0156). Se decide ahora con intervalos bootstrap percentil de 95 % (10000 remuestreos de semillas, pareados) y tres veredictos: se confirma, se rechaza o no concluyente. H6 (brecha MLP-top − EP con 10 % menos la brecha con 100 %; se rechazaría si el intervalo queda por encima de cero): Iris +0,016 [−0,013; 0,045], MNIST-5 +0,020 [−0,007; 0,049] → no concluyente (antes, rechazada). H7 (desvío de EP menos desvío del MLP-top): XOR +0,103 [0,037; 0,144] e Iris +0,064 [0,022; 0,096], mayor; MNIST-5 +0,001 [−0,005; 0,007], no concluyente → H7 no concluyente (antes, confirmada).
3. *Convergencia también en actualizaciones de parámetros.* El punto 5.2 la medía solo en épocas, pero en una época EP hace una actualización (lote completo) y el MLP, con Adam y minilotes de 32, hace 2 (XOR), 4 (Iris) o 38 (MNIST-5). Se agrega la mediana de actualizaciones hasta el umbral entre las semillas que lo alcanzan: XOR EP 204 (solo 10 % de las semillas) frente a 98 del MLP-top; Iris 56 frente a 138; MNIST-5 33 frente a 76. No se compara el costo de cómputo de cada actualización. Se retira la afirmación «EP converge más lento», que dependía de la unidad elegida. H8 no cambia (se rechaza: en MNIST-5 ambas fracciones son 1,00).

Estado de las hipótesis tras esta enmienda: H1 a H4 se confirman; H5 y H8 se rechazan; H6 y H7 son no concluyentes. Las tres decisiones se tomaron conociendo los resultados; el lector debe tratarlas como un reanálisis, no como parte del plan original.
