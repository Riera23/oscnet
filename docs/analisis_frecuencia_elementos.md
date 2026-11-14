# Niveles de frecuencia: valores de los elementos del circuito XOR

Material de apoyo para el apéndice de escalado de frecuencia. Los pesos entrenados no cambian: solo se recalculan los elementos.

## Base

Circuito XOR a 1 kHz: L = 1 mH, C = 25 µF, Z0 = √(L/C) = 6,3 Ω, f0 ≈ 1 kHz.
Acoplamientos: 333 Ω, 500 Ω y 1 kΩ. NIC: RF = 40 Ω, RA = RB = 1 kΩ.

## Dos opciones de escalado

En un tanque LC ideal, ω = 1/√(LC) y Z0 = ωL cuando L es fija. Como la dinámica normalizada depende de Z0/R y del tiempo en unidades de 1/ω, hay que mantener esa relación al cambiar f.

- **Opción A (la acordada):** L = 1 mH fija, C = 1/(ω²L). Z0 = ωL crece con f, así que las resistencias de acople y RF se escalan como f/f0.
- **Opción B (comparación):** C = 25 µF fija, L = 1/(ω²C). Z0 = 1/(ωC) crece al bajar f, así que las resistencias se escalan como 1/f.

## Valores por frecuencia

Opción A (L fija, C variable, R ∝ f):

| f | C | L | Z0 | RF (NIC) | Acoplamientos |
|---|---|---|---|---|---|
| 2 kHz | 6,3 µF | 1 mH | 12,6 Ω | 80 Ω | 667 Ω – 2 kΩ |
| 1 kHz (base) | 25 µF | 1 mH | 6,3 Ω | 40 Ω | 333 Ω – 1 kΩ |
| 500 Hz | 101 µF | 1 mH | 3,1 Ω | 20 Ω | 167 Ω – 500 Ω |
| 250 Hz | 405 µF | 1 mH | 1,6 Ω | 10 Ω | 83 Ω – 250 Ω |

Opción B (C fija, L variable, R ∝ 1/f):

| f | L | C | Z0 | RF (NIC) | Acoplamientos |
|---|---|---|---|---|---|
| 2 kHz | 0,25 mH | 25 µF | 3,2 Ω | 20 Ω | 167 Ω – 500 Ω |
| 1 kHz (base) | 1 mH | 25 µF | 6,3 Ω | 40 Ω | 333 Ω – 1 kΩ |
| 500 Hz | 4,1 mH | 25 µF | 12,7 Ω | 80 Ω | 667 Ω – 2 kΩ |
| 250 Hz | 16,2 mH | 25 µF | 25,5 Ω | 161 Ω | 1,3 kΩ – 4 kΩ |

## Factibilidad

- **250 Hz:** no es factible en ninguna opción. Con L fija, C = 405 µF (un capacitor de potencia grande, con pérdidas altas). Con C fija, L = 16 mH, con resistencia serie que degrada el factor de calidad del tanque.
- **500 Hz:** factible en la opción B (L = 4 mH, aún razonable), y en la opción A requiere 101 µF, que es un electrolítico de tamaño considerable.
- **1 kHz:** es la base y es factible en ambas opciones.
- **2 kHz:** factible en las dos. En la opción A, C = 6,3 µF con película metalizada; en la opción B, L = 0,25 mH.

Conclusión: el rango practicable es de 1 kHz a 2 kHz. Por debajo de 500 Hz, los capacitores o inductores crecen demasiado para un tablero. La opción A (L fija) es preferible en 2 kHz porque el capacitor es chico y estándar; la opción B es preferible si se quiere bajar a 500 Hz con inductores de tamaño razonable.

## Qué no se verificó

- No se simuló el circuito a 2 kHz, 500 Hz ni 250 Hz. Los valores salen de la escala, no de una simulación.
- Las pérdidas de capacitores e inductores reales y el producto ganancia-ancho de banda del amplificador operacional a 2 kHz no se incluyeron. A 2 kHz el amplificador operacional debe tener ancho de banda suficiente para la ganancia del NIC.

## Valores de catálogo (L y C variables, E24)

Con una sola inductancia de catálogo, L = 1,6 mH, y C de catálogo:

| f | C (catálogo) | f real | Z0 | RF (ideal → E24) | Acoplamientos XOR (E24) | Error de redondeo máx. |
|---|---|---|---|---|---|---|
| 2 kHz | 3,9 µF | 2015 Hz | 20,3 Ω | 128 → 130 Ω | 1,1 kΩ – 3,3 kΩ | 3,1 % |
| 1 kHz | 16 µF | 995 Hz | 10,0 Ω | 63 → 62 Ω | 510 Ω – 1,6 kΩ | 3,7 % |
| 500 Hz | 62 µF | 505 Hz | 5,1 Ω | 32 → 33 Ω | 270 Ω – 820 Ω | 2,9 % |
| 250 Hz | 250 µF | 252 Hz | 2,5 Ω | 16 → 16 Ω | 130 Ω – 390 Ω | 2,5 % |

Todos los valores son de catálogo: capacitores de película hasta 16 µF y electrolíticos a partir de 62 µF; inductor de 1,6 mH; resistencias E24.

Con esta familia la factibilidad mejora: 250 Hz pasa a usar 250 µF electrolítico (en lugar de 405 µF) y 2 kHz usa 3,9 µF de película.

Las resistencias redondeadas cambian los pesos entre 2,5 % y 3,7 %. No está verificado que XOR siga clasificando bien con esos valores: hay que simularlo en ngspice antes de reportarlo.
