# Cierre G2: capítulos 3 y 4, tabla de símbolos y anexos (cifras y tolerancias)

Estado de la sesión: parcial. Ver «Incidente» y «Pendiente».

## Incidente

- `capitulos/04b_hardware.tex` quedó truncado a 3 líneas por un error de script propio (la búsqueda del encabezado retrocedió hasta la línea 1). La restauración desde `git show HEAD:` fue denegada por el clasificador de permisos. El archivo no compila en ese estado. Hay que restaurarlo (`git checkout HEAD -- docs/libro/capitulos/04b_hardware.tex`) y reaplicar los cambios de la lista «04b pendientes de reaplicar».

## Verificaciones de cálculo

- **Wilson 5/60**: p = 0,083; IC 95 % Wilson 0,036 a 0,181. Confirma el hallazgo (no 0,05).
- **Archivo 3 s** (`MC_TOLERANCIAS_XOR_3S/mc_tolerancias_xor_3s.json`): 5 de 60 sorteos con los cuatro patrones; por patrón 40/27/24/34; 125 de 240 lecturas; fase de patrones mixtos p5 −2,85, p95 2,49, mediana −0,09. Confirma 04b.
- **Archivo 3/60** (`MC_TOLERANCIAS_XOR/mc_tolerancias_xor.json`, sin tstop registrado): 3 de 60. Es otro horizonte; el hallazgo pide unificar a 5 de 60 a 3 s.
- **AND/OR asentamiento**: NGSPICE_AND_dt1us / OR_dt1us (ideales, paso 1 µs): máximo 1,33 s (AND, oculto) y 0,72 s (OR, salida). NGSPICE_E24 (comerciales, paso 5 µs): AND 0,33 s, OR 0,14 s, XOR 0,91 s. Los JSON guardan [oculto, salida]. NGSPICE_AND/OR a 5 µs con valores ideales dan 0,015 s y 0,048 s, así que el valor depende del conjunto de resistores y del paso; no son comparables. Se declara en 04b.
- **Grilla tabla 4.1**: el código (`benchmarks/xor_ep_adapter*.py`, `experimentos/xor_solucion_explicita_robustez.py`) no fija aquí una grilla de 240; la leyenda y 4.1.1.1 dicen 1440×1440 y C.2 dice 240×240 para la tabla. No se cambió (pendiente de confirmar en el script que generó la tabla).
- **Posición de θ4**: la dinámica del código es el gradiente de E = −Σ K cos(θi−θj) − Σ b cos θi, igual que el texto. Con pesos comerciales (K13=K23=1000/330, K34=−1000/510, b3=1000/510, K14=K24=b4=1) el mínimo de los patrones mixtos está en θ4 = ±2,746, es decir ±2,75. Con pesos ideales el mínimo es degenerado en ±π. El valor 2,74 es erróneo.
- **g0 (3.2.2.3)**: con g0 = 500 s⁻¹ y pesos comerciales, Σ|μ|/g0 en el nodo 3 es 0,40. Con g0 = 513 s⁻¹ (R_F = 39 Ω, como en A.5) da 0,39. El 0,39 corresponde a 513. Corregido en 03b.
- **Mínimo con reducción de 11 %**: reducción uniforme de todos los acoplamientos no mueve el mínimo (sigue en 2,746). Reducción de 11 % sobre K13, K23, K34, b3 mueve θ4 a 2,124 (≈ 2,12). Reducción sobre K14, K24, K34, b4 lo lleva a π. Corregido en 03b y 04d: «sin derivar».
- **0,688 / 0,6625 / 0,658**: 0,688 = XOR_exactos (20 semillas, 250 épocas, media 0,6875). 0,6625 = RLC_VALIDACION_XOR (40 semillas, 250 épocas, misma receta de EP). 0,658 = barrido RLC_BARRIDO_ALPHA_NH1 y RLC_BARRIDO_SIGMA_OMEGA en α=0 y σω=0 (30 semillas, media 0,6583; ambos archivos dan el mismo valor). Pendiente en 04a: aclarar en el texto que son experimentos distintos (semillas, épocas y grilla de barrido), no recetas idénticas en el sentido de un mismo resultado.
- **Lista de componentes del montaje** (E24, `conteo_por_valor`): 39 Ω×2, 330 Ω×2, 510 Ω×3, 1 kΩ×7, 10 kΩ×4. Los compuestos de 510 Ω son 180 Ω + 330 Ω. Compra: 330 Ω×5, 180 Ω×3, sin 510 Ω. Aplicado en 03b. AND y OR: columnas verificadas contra E24 (13 resistores cada una).
- **Asentamiento XOR en el circuito**: 2,197 s (5 µs no; el valor de 1 µs, con el horizonte de entrenamiento de 12 unidades = 16,8 unidades a μ=7,63): ya está en 04b y 04d.
- **Tolerancia del umbral (3.13)**: |Δω| ≤ 2μ|K| = 40 rad/s con μ=20 s⁻¹, |K|=1: 0,63 % de ω0 ≈ 6,32×10³ rad/s, 1,3 % en C; |K|=3: 1,9 %; ±5 % en C da hasta 5,1 % de desintonía. Aplicado en 04d.

## Estado por ítem

| ID | Estado | Verificación / motivo |
|---|---|---|
| 3.2.2.3 g0 y 0,39 | aplicado | cálculo g0 = 513 (03b) |
| 3.2.2.3 θ4 2,75 y 2,11 | aplicado | argmin 2,746; 2,12 con reducción del nodo 3 (03b) |
| 3.2.2.3 «compatible con la medida» | aplicado | quitado; remitido a A.5 (03b) |
| 3.2.2.3 «Se» en cadena | aplicado | «Para entrenar en el circuito habría que…» (03b) |
| 3.2.4 síntesis y cifras de acoplamiento débil | aplicado | reducida; cifras c de 3.2.2.3 y remisión (03b) |
| 3.2.2.3 y 3.2.4 duplicado | aplicado | síntesis reducida, sin repetir (03b) |
| Tabla componentes 3.2.3 | aplicado | 330 Ω×5, 180 Ω×3, sin 510 Ω (E24) |
| 3.1.3 «mismos datos, particiones y semillas» | aplicado | borrada; no hay resultado de red plana sin conexión directa (03a) |
| 3.1.5 y 4.4.5 hiperparámetros | aplicado (3.1.5 y 4.4.5) | «No se hizo búsqueda sistemática…» (03a, 04d) |
| 3.1.6.2 QE | aplicado | párrafo reducido; remisión a A.6 (03a) |
| «EP de dos fases» (3.1.6) | aplicado | «perturbación simétrica» (03a) |
| Estado inicial XOR | aplicado | 0,1/−0,1 entrenamiento (general_ep.py); 0,05/−0,05 y 0,3/−0,2 en estudios (03a) |
| Iris, inicializaciones (4.2.5) | aplicado en texto y tabla 4.9 (04b, 04c) | denominación «suma compleja» y «condiciones iniciales nulas»; **04b no reaplicado** (ver incidente) |
| 4.2.4 asentamiento AND/OR | **no aplicado en 04b** (incidente) | cifras verificadas; texto pendiente de reaplicar |
| 4.2.3.1 θ4 −2,74 | **no aplicado en 04b** (incidente) | corrección a −2,75 verificada |
| 4.2.3.1 causa 0,6 rad | aplicado en 04d; **04b no reaplicado** | hipótesis, no aislada |
| 4.2.3.2 y tabla 4.12 «entre 3 y 10» | aplicado en 04d | 5 de 60 a 3 s |
| Tabla C.3 5/60 | **no aplicado** | Wilson verificado (0,083; 0,036–0,181); fila en ap_experimentos sin tocar |
| 4.2.8 síntesis repetida | **no aplicado en 04b** (incidente) | borrar sección 4.2.8 tras restaurar |
| 4.4 «tres cuestiones» | aplicado | 04d |
| 4.4.1 causa β finito | aplicado | descartada; esquinas como explicación posible (04d) |
| 4.4.3 circuito (causa 0,6 rad; MNIST-5) | aplicado | 04d |
| 4.4.3 tolerancias 3.13 | aplicado | 04d |
| 4.4.4 anclado | aplicado | 04d |
| 4.4.5 apertura y paso XOR | aplicado | 04d |
| 4.4.5 0,841 / 0,848 | parcial | paso XOR añadido (04d) |
| Síntesis y cifras repetidas 0,925 / 29 de 30 | aplicado | 04c: una vez en tabla y texto; síntesis 04b a borrar |
| 04c tabla 4.9 encabezado | aplicado | nombres unificados (04c) |
| 2,74 vs 2,75 en 4.4.3 | verificado | 2,75 (no cambiado aquí) |
| Tabla símbolos, A.2/A.3/A.4 y C.3 | **no aplicado** | fuera de lo verificado en esta sesión |
| 4.1.x (04a: 0,688 contexto, 17 de 20, 1 de 20 entrenamiento) | **no aplicado** | pendiente |
| 4.1.4.1, 4.1.3.1 (10 clases), 4.1.7, 4.1.6.1, 4.1.10.1 | **no aplicado** | pendiente |

## 04b pendientes de reaplicar (tras restaurar el archivo)

1. Línea de θ4: «en $\theta_4\approx-2{,}74\,\mathrm{rad}$» → «$-2{,}75$».
2. Causa de 0,6 rad: «No se atribuyó esa diferencia a una causa; una hipótesis es la carga de amplitud, …» → «La causa de esa diferencia no se aisló; la carga de amplitud es una hipótesis (sección~\ref{subsec:c8-rlc-mapeo}).»
3. Asentamientos AND/OR: añadir «Estas cifras no son comparables con los $0{,}33\,\mathrm{s}$ y $0{,}14\,\mathrm{s}$ de la tabla~\ref{tab:c8-e24}, porque difieren en el paso de integración y en los valores de los resistores.»
4. Inicialización de Iris: «la inicialización de referencia … y la inicialización en reposo …» → «la inicialización por suma compleja (sección~\ref{sec:c4-codificacion}), que en el circuito se calcula en el simulador de fases y se impone como condición inicial, y las condiciones iniciales nulas».
5. «La corrida usa una sola semilla no sustituye» → «Una corrida con una sola semilla no sustituye».
6. Borrar la sección «Síntesis» (4.2.8, label sec:c8-hw-sintesis, no referenciada).

## Pendiente

- Tabla C.3 (`anexos/ap_experimentos.tex` línea ~80): 5 de 60, 0,083 (0,036–0,181), horizonte 3 s; quitar la fila de 3/60 a 0,6 s.
- Tabla 4.1 (grilla): confirmar en el script que generó la tabla si fue 240 o 1440.
- A.5 (`ap_parametros.tex` línea ~223): ya dice g0 = 500 y 513 correctamente; no cambiado.
- 04a, tabla de símbolos, ap_parametros/ap_experimentos (demás ítems) no tratados en esta sesión.
- Texto de «pendiente: mediciones del montaje de XOR» se conserva en 03b, 04b, 04c y 04d.
- Compilación: no realizada (04b truncado).
