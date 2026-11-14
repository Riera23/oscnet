# Parámetros de los experimentos del documento

Un solo lugar con los valores de cada experimento que aparece en el documento final. Los valores salen de `experimentos/definiciones.py` y de los scripts de cada experimento.

## Convenciones comunes

- Red de osciladores: nodo de tierra (fase 0), entradas fijadas en fase, salidas y ocultos libres. La dinámica es RK4 de paso fijo o adaptativo (`paso = min(20/150, 2/λ_max)`).
- Arranque de fase: por defecto el de software (θ_oculto = 0,1, θ_salida = −0,1). Para el circuito, arranque de hardware (`inicio_hardware`: fase de cada oscilador según la suma compleja de sus entradas).
- Regla de EP: actualización simétrica `Δλ = (η / 2β)[cos(+) − cos(−)]`.
- Estadística: media, mediana y desvío sobre semillas; intervalos de confianza bootstrap al 95 %.
- Criterio de convergencia: al menos el 95 % de las muestras convergen en la fase libre y en la perturbada.

## XOR y funciones booleanas (E01, E02)

| Parámetro | Valor |
|---|---|
| Arquitectura | 2 entradas, 1 oculta, 1 salida, con conexión directa entrada-salida y sesgos |
| Tabla XOR | 0110 |
| η | 0,6 |
| β | 0,35 |
| Épocas | 250 |
| Paso de integración | 0,15 |
| T libre / T perturbada | 12 / 6 |
| Escala inicial | 0,9 |
| Ruido de entrada | 0,12 |
| Muestras por patrón | 20 |
| Prueba | 0,25 |
| Semillas | 0 a 19 |

## Iris (protocolo final, E03_iris_protocolo_T60)

| Parámetro | Valor |
|---|---|
| Arquitectura | 4 entradas, 1 oculta, 3 salidas, todas las conexiones |
| η | 1,5 |
| β | 0,4 |
| Épocas | 200 |
| Paso | adaptativo |
| T libre / T perturbada | 60 / 30 |
| Escala inicial | 0,7 |
| Arranque | hardware |
| Partición | estratificada, 38 de prueba, `random_state = semilla` |
| Semillas | 0 a 19 |

## MNIST-5 (protocolo final, E04_mnist5_protocolo)

| Parámetro | Valor |
|---|---|
| Arquitectura | 30 entradas (PCA), 20 ocultas, 5 salidas |
| Muestras | 300 por clase |
| η | 3,0 (= 3 · (K/5)²) |
| β | 0,1 |
| Pesos balanceados | sí |
| Épocas | 200 |
| Paso | adaptativo |
| T libre / T perturbada | 60 / 30 |
| Partición | 80/20, por semilla |
| Arranque | hardware |
| Semillas | 0 a 29 |

## Entrada espacial (E06_espacial_local)

Igual que MNIST-5 con estas diferencias:

- 169 entradas: ventanas 4 × 4 con paso 2 sobre la imagen 28 × 28.
- 36 ocultas con conectividad local: cada oculta recibe una ventana 3 × 3 de la grilla 13 × 13 (paso 2).
- Sin conexión directa entrada-salida.
- 10 semillas (0 a 9).

## Extremos del frente de Iris (E07)

Protocolo final de Iris (200 épocas, 20 semillas, prueba de cada semilla) sobre las arquitecturas del frente. Las arquitecturas se fijan en `definiciones.py`.

## Búsqueda MOEA/D de Iris (topología sobre 4-1-3, dos objetivos)

| Parámetro | Valor |
|---|---|
| Espacio | 19 aristas de E_max (sin salida-salida, una oculta) |
| Objetivos | 1 − exactitud de validación; fracción de aristas |
| Validación | 4 pliegues sobre 112 datos, 100 épocas por pliegue, semilla = pliegue |
| Subproblemas N | 50 |
| Vecindad T | 10 |
| Generaciones | 40 (2 050 evaluaciones) |
| Cruce | DE/rand/1/bin, CR = 1,0, F = 0,5 |
| Mutación | polinomial, η_m = 20, probabilidad 1/19 |
| Padres de la vecindad δ | 0,9 |
| Reemplazos por hijo n_r | 2 |
| Población inicial ρ0 | 0,5 |

## Búsqueda MOEA/D por capas (tres objetivos)

| Parámetro | Valor |
|---|---|
| Espacio | 4 entradas, hasta 4 capas ocultas de hasta 4 osciladores, 3 salidas; conexiones secuenciales, sin saltos ni intracapa, con entrada-salida directa |
| Objetivos | 1 − exactitud de validación; fracción de aristas; fracción de osciladores ocultos |
| Validación | 4 pliegues, 100 épocas por pliegue |
| Subproblemas | 45 (rejilla simplex con H = 8) |
| Vecindad T | 10 |
| Hijos por generación M | 30 |
| Generaciones | 80 (2 445 evaluaciones) |
| Cruce y mutación | igual que la búsqueda de Iris |
| Padres δ, reemplazos n_r | 0,9 y 2 |

## Tolerancias de fabricación del circuito XOR

- Resistencias ±1 %, capacitores de 25 µF ±5 %, bobinas de 1 mH ±5 %.
- 60 sorteos independientes; cada sorteo usa los mismos valores para los 4 patrones.
- Fuente nominal: 1005,17 Hz.

## Variabilidad de frecuencia con pesos fijos

- Mismos sorteos y tolerancias que el punto anterior.
- Condición sin ajuste: fuentes a 1005,17 Hz.
- Condición con ajuste: fuentes a la frecuencia media de los dos tanques del sorteo, (f_H + f_O)/2.

## Escalado de frecuencia de los elementos

- Familia de 1 kHz: L = 1 mH, C = 25 µF; resistencias E24.
- Familia de catálogo para 2 kHz, 500 Hz y 250 Hz: L = 1,6 mH con C de catálogo (3,9 µF, 62 µF, 250 µF). Ver `analisis_frecuencia_elementos.md`.
