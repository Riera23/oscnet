# Comparación de EP con otros métodos: hallazgos

Protocolo: `_aud/protocolo_comparacion.md`, con tres enmiendas declaradas: 1) MNIST-10 fuera por costo de cómputo, antes de ver resultados; 2) EP con la configuración de referencia, decidida después de ver resultados; 3) criterios corregidos de H4 y H5, intervalos bootstrap en H6 y H7 y convergencia también en actualizaciones, decidido después de ver resultados (2026-12-06). Resultados: `experimentos/resultados/COMP_METODOS/resumen.json` (`experimentos/comparacion_analisis.py`). Texto: 3.5 (`capitulos/03d_comparacion.tex`), 4.5 (`capitulos/04e_comparacion.tex`), apéndices B y C.

EP usa la configuración de referencia, con las cifras del resto del libro (XOR 0,773; Iris 0,848; MNIST-5 0,906).

## Resultados principales

1. **Exactitud.** Todos los métodos superaron a EP, salvo MLP-par en XOR (p_Holm 0,88). Las otras 11 comparaciones fueron significativas tras Holm (p_Holm ≤ 3·10⁻⁴).
   - XOR: EP 0,773 · MLP-top 1,000 · MLP-par 0,802.
   - Iris: EP 0,848 · MLP-top 0,953 · MLP-par 0,960 · RL 0,954 · SVM 0,953 · BA 0,944. Diferencias +0,096 a +0,111; EP ganó en a lo sumo 2 de 30 semillas.
   - MNIST-5: EP 0,906 · MLP-top 0,947 · MLP-par 0,958 · RL 0,948 · SVM 0,974 · BA 0,950. Diferencias +0,040 a +0,068.
   - RL, con menos parámetros (15 contra 23; 155 contra 875), también superó a EP.
   - Tasa de éxito (exactitud de prueba ≥ umbral) de EP: XOR 0,10; Iris 0,23; MNIST-5 0,73.
2. **Sensibilidad a la configuración de EP.** Una búsqueda de ocho configuraciones eligió la de referencia en XOR, la 2 en Iris y la 7 en MNIST-5: Iris 0,843 y MNIST-5 0,905; elegida menos referencia −0,005 [−0,038; 0,028] (p = 0,20) y −0,001 [−0,007; 0,005] (p = 0,85). La búsqueda no redujo la distancia.
3. **Convergencia.** EP llega a una meseta de exactitud de entrenamiento más baja. La velocidad depende de la unidad: actualizaciones por época EP 1; MLP 2 (XOR), 4 (Iris), 38 (MNIST-5). Mediana hasta el umbral entre las semillas que lo alcanzan:
   - XOR: EP 2 de 20 semillas, 204 épocas = 204 actualizaciones; MLP-top 20 de 20, 49 épocas = 98 actualizaciones.
   - Iris: EP 27 de 30, 56 épocas = 56 act.; MLP-top 30 de 30, 34,5 épocas = 138 act.
   - MNIST-5: ambos 30 de 30; EP 33 épocas = 33 act.; MLP-top 2 épocas = 76 act.
   - No se compara el costo de cómputo por actualización.
4. **Ruido en entradas (desfavorable a EP).** Diferencia de caídas MLP-top menos EP (positiva: EP pierde más): Iris 0,024 [0,007; 0,040] con σ_x = 0,2 y 0,031 [0,010; 0,052] con 0,4; MNIST-5 0,004 [0,0001; 0,008] con 0,2 y 0,022 [0,013; 0,030] con 0,8.
5. **Ruido en pesos.**
   - Con σ_w = 0,05 y 0,1 no hay diferencia con MLP-top.
   - Desde σ_w = 0,2, EP pierde menos que MLP-top en los tres problemas; con 0,4, menos que los dos perceptrones.
   - Efecto piso: EP parte de menos exactitud. XOR: MLP-top con σ_w = 0,4 termina en 0,741, debajo del 0,773 de EP sin ruido. Iris, σ_w = 0,4: EP 0,721 < MLP-par 0,754 < MLP-top 0,777.
   - Solo en MNIST-5 con σ_w = 0,4 EP termina por encima de MLP-top: 0,790 frente a 0,730 (MLP-par 0,794).
6. **Pocos datos.** Brecha MLP-top − EP con 10 % menos con 100 % (bootstrap, 10 semillas): Iris +0,016 [−0,013; 0,045] (0,111 contra 0,095; sin tendencia con el tamaño); MNIST-5 +0,020 [−0,007; 0,049] (0,060 contra 0,040). No concluyente. SVM en Iris con 11 muestras: 0,771, apenas debajo de EP (0,784).
7. **Dispersión.** Desvío de EP menos MLP-top (bootstrap): XOR +0,103 [0,037; 0,144]; Iris +0,064 [0,022; 0,096]; MNIST-5 +0,001 [−0,005; 0,007].

## Hipótesis

| Hipótesis | Resultado | Valor que decide |
|---|---|---|
| H1 XOR: éxito de EP < MLP-top | **se confirma** | 0,10 contra 1,00 |
| H2 Iris: EP < MLP-top, significativa | **se confirma** | +0,104, p_Holm 2·10⁻⁵ |
| H3 MNIST-5: EP < SVM y < MLP-par, significativas | **se confirma** | +0,068 y +0,052, p_Holm 2·10⁻⁵ |
| H4 σ_w = 0,1: caída de EP no mayor (Iris, MNIST-5) | **se confirma** (ambos criterios) | IC [−0,021; 0,009] y [−0,007; 0,002] |
| H5 σ_x = 0,2 rad: ídem | **se rechaza** (criterio corregido: límite inferior > 0; con el original se habría confirmado) | IC [0,007; 0,040] y [0,0001; 0,008] |
| H6 brecha con 10 % ≤ con 100 % | **no concluyente** | Iris +0,016 [−0,013; 0,045]; MNIST-5 +0,020 [−0,007; 0,049] |
| H7 desvío de EP > MLP-top en los tres | **no concluyente** | XOR y Iris mayor; MNIST-5 +0,001 [−0,005; 0,007] |
| H8 fracción que alcanza el umbral: EP < MLP-top en los tres | **se rechaza** | MNIST-5: ambas 1,00 |

## Dudas abiertas

- H5 en MNIST-5 se rechaza por un límite inferior de 0,0001: decisión frágil.
- Codificación en fase para todos los métodos; PCA de MNIST-5 ajustada con el entrenamiento completo (afecta a todos por igual).
