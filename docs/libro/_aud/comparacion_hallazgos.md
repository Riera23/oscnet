# Comparación de EP con otros métodos: hallazgos y frases a actualizar

Protocolo: `_aud/protocolo_comparacion.md` (enmienda 1: MNIST-10 fuera por costo de cómputo, antes de ver resultados; enmienda 2: EP con la configuración de referencia, decidida después de ver resultados). Resultados: `experimentos/resultados/COMP_METODOS/resumen.json`. Texto: 3.5 (`capitulos/03d_comparacion.tex`), 4.5 (`capitulos/04e_comparacion.tex`), apéndice B §«Comparación con otros métodos» y apéndice C §«Comparación con otros métodos: tablas completas».

EP usa en toda la comparación la configuración de referencia, con las mismas cifras que el resto del libro (XOR 0,773; Iris 0,848; MNIST-5 0,906).

## Resultados principales

1. **Exactitud.** Todos los métodos superaron a EP en exactitud media de prueba, salvo MLP-par en XOR (sin diferencia, p_Holm 0,88). Las otras 11 comparaciones fueron significativas tras Holm (p_Holm ≤ 3·10⁻⁴).
   - XOR: EP 0,773 · MLP-top 1,000 · MLP-par 0,802.
   - Iris: EP 0,848 · MLP-top 0,953 · MLP-par 0,960 · RL 0,954 · SVM 0,953 · BA 0,944. Diferencias de +0,096 a +0,111; EP ganó en a lo sumo 2 de 30 semillas por comparación.
   - MNIST-5: EP 0,906 · MLP-top 0,947 · MLP-par 0,958 · RL 0,948 · SVM 0,974 · BA 0,950. Diferencias de +0,040 a +0,068.
   - RL, con menos parámetros (15 contra 23; 155 contra 875), también superó a EP.
   - Tasa de éxito de EP: XOR 0,10; Iris 0,23; MNIST-5 0,73 (la más baja en los tres problemas).
2. **Sensibilidad a la configuración de EP.** La búsqueda (8 configuraciones, semillas 0 y 1) eligió la de referencia en XOR, la config 2 en Iris y la 7 en MNIST-5. Con la elegida: Iris 0,843 y MNIST-5 0,905; elegida menos referencia −0,005 [−0,038; 0,028] (p = 0,20) y −0,001 [−0,007; 0,005] (p = 0,85). La falta de ajuste sistemático no explica la distancia.
3. **Convergencia.** EP llega a una meseta de exactitud de entrenamiento más baja y tarda más en todos los problemas.
   - XOR: 2 de 20 semillas alcanzan 1,00 (mediana 204 épocas); MLP-top 20 de 20 (49).
   - Iris: 27 de 30 alcanzan 0,90 (mediana 56 épocas, contra 34,5 de MLP-top).
   - MNIST-5: todas alcanzan 0,90, con mediana de 33 épocas contra 2 de MLP-top.
4. **Ruido en entradas (desfavorable a EP).** EP pierde más que MLP-top: Iris, diferencia de caídas 0,024 [0,007; 0,040] con σ_x = 0,2 y 0,031 [0,010; 0,052] con 0,4; MNIST-5, 0,004 [0,000; 0,008] con 0,2 y 0,022 [0,013; 0,030] con 0,8.
5. **Ruido en pesos (favorable a EP).**
   - Con σ_w = 0,1 no hay diferencia con MLP-top.
   - Desde σ_w = 0,2, EP pierde menos que MLP-top en los tres problemas; con 0,4, menos que los dos perceptrones.
   - MNIST-5, σ_w = 0,4: EP 0,790, MLP-par 0,794, MLP-top 0,730.
   - Iris, σ_w = 0,4: la menor caída no cierra la distancia: EP 0,721, MLP-top 0,777, MLP-par 0,754.
   - En XOR la ventaja es en parte aparente (EP ya estaba en soluciones de 3 de 4 patrones).
6. **Pocos datos.** EP no se acerca. MNIST-5: brecha con MLP-top 0,060 con 10 % contra 0,040 con 100 %. Iris: 0,111 contra 0,095, sin tendencia (0,139 con 25 %, 0,061 con 50 %) e intervalos superpuestos con 10 semillas. La SVM en Iris con 11 muestras (0,771) quedó apenas por debajo de EP (0,784).
7. **Dispersión.** El desvío de EP es mayor que el de MLP-top en los tres problemas (XOR 0,103 contra 0; Iris 0,092 contra 0,028; MNIST-5 0,0166 contra 0,0156, margen mínimo).

## Hipótesis

| Hipótesis | Resultado | Valor que decide |
|---|---|---|
| H1 XOR: éxito de EP < MLP-top | **se confirma** | 0,10 contra 1,00 |
| H2 Iris: EP < MLP-top, significativa | **se confirma** | +0,104, p_Holm 2·10⁻⁵ |
| H3 MNIST-5: EP < SVM y < MLP-par, significativas | **se confirma** | +0,068 y +0,052, p_Holm 2·10⁻⁵ |
| H4 σ_w = 0,1: caída de EP no mayor (Iris, MNIST-5) | **se confirma** | IC [−0,021; 0,009] y [−0,007; 0,002] |
| H5 σ_x = 0,2: ídem | **se confirma** (criterio: límite superior ≥ 0) | IC [0,007; 0,040] y [0,000; 0,008]: el criterio se cumple, pero EP pierde más |
| H6 brecha con 10 % ≤ con 100 % | **se rechaza** | Iris 0,111 > 0,095; MNIST-5 0,060 > 0,040 |
| H7 desvío de EP > MLP-top en los tres | **se confirma** | MNIST-5 0,0166 > 0,0156 (margen mínimo) |
| H8 fracción que alcanza el umbral: EP < MLP-top en los tres | **se rechaza** | MNIST-5: ambas 1,00 |

## Qué hay que actualizar en el paso siguiente

- `01c_propuesta.tex`, objetivo 6 y párrafo de alcance (comparación con retropropagación solo en XOR; consumo y tiempo de cálculo).
- `01a_motivacion.tex:3` (consumo).
- `04d_discusion.tex:19` (comparación solo en XOR) y `:22` (consumo o latencia).
- `05_conclusiones.tex`: agregar el resultado de la comparación (por debajo en exactitud en todo; mejor con ruido en pesos grande; peor con ruido en entradas; sin ventaja con pocos datos).
- `00_resumen.tex`: una oración (EP entre 0,04 y 0,11 por debajo de un perceptrón de igual topología en Iris y MNIST-5).

## Dudas abiertas

- El criterio de H4 y H5 (límite superior del IC ≥ 0) solo puede rechazarse si EP pierde significativamente menos; no detecta que EP pierda más, que es lo que ocurre en H5.
- Codificación en fase para todos los métodos; PCA de MNIST-5 ajustada con el entrenamiento completo (afecta a todos por igual).
