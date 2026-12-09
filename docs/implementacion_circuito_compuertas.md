# Implementación física de las compuertas XOR, AND y OR

![Figura 1. Circuito de la red XOR (semilla 3), con las etiquetas R1–R18, U1–U4, C1–C2 y L1–L2 del diagrama.](circuito_xor.png)

*Figura 1. Reconstrucción de la geometría del archivo `circuito_compuertas.drawio.html`. Las conexiones son las líneas del dibujo; la versión definitiva se debe exportar desde drawio.*

Guía de montaje. Todas las conexiones salen del netlist que genera `docs/spice/gen_falstad_mnist.py::components_mnist`, el mismo código que usó ngspice (`docs/spice/ngspice/`). No se usó el diagrama `.drawio` para las conexiones.

Pesos: XOR = semilla 3, `experimentos/resultados/NGSPICE_XOR/xor_ref_s3/pesos_final.npz`; AND y OR = semilla 26, `experimentos/resultados/NGSPICE_BOOL/bool_{0001,0111}_ref_s26/pesos_final.npz`.

Valores comerciales = serie E24 más cercana en escala logarítmica (`verificar_e24.e24`).

## 1. Parámetros comunes

| Parámetro | Valor | Fuente |
|---|---|---|
| Frecuencia de referencia | 1005,17 Hz | frecuencia libre del tanque en el modelo con $R_F=40\,\Omega$ |
| Amplitud de referencia | 2,476 V pico | amplitud libre medida en la simulación |
| Tanque: inductor $L$ | 1 mH (cada tanque) | `g.L` |
| Tanque: capacitor $C$ | 25 µF (cada tanque) | `g.C` |
| Frecuencia LC ideal | 1006,6 Hz | $1/(2\pi\sqrt{LC})$ |
| NIC: $R_F$ | 39 Ω (ideal 40 Ω) | |
| NIC: $R_A = R_B$ | 1 kΩ | ganancia 2 |
| Saturación del NIC (modelo) | ±2 V | `VMAX = 2 V` |
| Inversor: $R_{in}=R_{fb}$ | 10 kΩ | ganancia −1 |
| Saturación del inversor (modelo) | ±20 V | `VMAX·10` |
| $R_U$ | XOR 2620 Ω; AND 2784 Ω; OR 2432 Ω | mediana de $K$ en valor absoluto → 2 kΩ |
| Tolerancias usadas en el análisis | $R$ ±1 %, $C$ ±5 % | `mc_tolerancias_semilla3.py` |

## 2. Valores de los resistores

$R = R_U/|K|$. El signo de $K$ se realiza así: si el peso es **positivo**, la fuente es la directa; si es **negativo**, la fuente tiene fase $+\pi$ (para entradas y sesgos), o se usa un inversor (entre tanques).

### 2.1 Resistores de los tanques (comunes a las tres)

| Nombre (netlist) | Conecta | Valor |
|---|---|---|
| Rfh1 | Qh1 — H1 | 39 Ω (40 ideal) |
| Rah1 | Qh1 — Mh1 | 1 kΩ |
| Rbh1 | Mh1 — GND | 1 kΩ |
| Rfo1 | Qo1 — O1 | 39 Ω (40 ideal) |
| Rao1 | Qo1 — Mo1 | 1 kΩ |
| Rbo1 | Mo1 — GND | 1 kΩ |

### 2.2 Resistores de acoplamiento (varían entre compuertas)

| Nombre (netlist) | Función | Fuente del extremo externo | XOR ideal (E24) | AND ideal (E24) | OR ideal (E24) |
|---|---|---|---|---|---|
| Rih0_0 | $x_1$ → oculta | XOR: I1 · AND: I1N · OR: I1N | 1006 (1000) | 1234 (1200) | 1025 (1000) |
| Rih1_0 | $x_2$ → oculta | XOR: I2N · AND: I2N · OR: I2N | 1120 (1100) | 1233 (1200) | 960 (1000) |
| Rbh0 | sesgo → oculta | XOR: REFN · AND: REF · OR: REFN | 1140 (1100) | 12276 (12000) | 3481 (3600) |
| Rio0_0 | $x_1$ → salida | XOR: I1 · AND: I1 · OR: I1 | 4359 (4300) | 2000 (2000) | 2000 (2000) |
| Rio1_0 | $x_2$ → salida | XOR: I2N · AND: I2 · OR: I2 | 4369 (4300) | 1799 (1800) | 1651 (1600) |
| Rbo0 | sesgo → salida | XOR: REFN · AND: REF · OR: REFN | 4330 (4300) | 4198 (4300) | 5591 (5600) |
| Rho0_0 | oculta → salida, **directo** | — (solo AND y OR) | — | 3853 (3900) | 2804 (2700) |
| Rho0_0a | H1N → O1 (**inversor**) | solo XOR | 2000 (2000) | — | — |
| Rho0_0b | O1N → H1 (**inversor**) | solo XOR | 2000 (2000) | — | — |

Nota: las fuentes I1, I2, I1N, I2N, REF y REFN se definen en la sección 4. En los nombres del netlist, el primer número es el índice de entrada desde 0 (`Rih0_*` = $x_1$, `Rih1_*` = $x_2$), y el segundo es el índice del oscilador oculto o de salida.

### 2.3 Inversores (solo XOR)

| Nombre | Conecta | Valor |
|---|---|---|
| RinH1 | H1 — MIH1 | 10 kΩ |
| RfbH1 | MIH1 — H1N | 10 kΩ |
| RinO1 | O1 — MIO1 | 10 kΩ |
| RfbO1 | MIO1 — O1N | 10 kΩ |

El amplificador INVH1 tiene (+) = GND, (−) = MIH1 y salida H1N. El INVO1 tiene (+) = GND, (−) = MIO1 y salida O1N.

**Conteo:** XOR = 18 resistores + 4 amplificadores (2 NIC y 2 inversores). AND = 13 resistores + 2 amplificadores (los NIC). OR = 13 resistores + 2 amplificadores.

## 3. Nodos y conexiones (netlist de XOR)

Cada tanque (H1 oculta, O1 salida) es un nodo con $C$ y $L$ a GND.

| Nodo | Qué es | Elementos |
|---|---|---|
| GND | tierra común | fuentes, $-$ de los NIC, Rbh1, Rbo1, $+$ de INV |
| H1 | tanque oculto | Ch1, Lh1, (+) de NICh1, Rfh1 (desde Qh1), Rih0_0, Rih1_0, Rbh0, Rho0_0b |
| O1 | tanque de salida | Co1, Lo1, (+) de NICo1, Rfo1 (desde Qo1), Rio0_0, Rio1_0, Rbo0, Rho0_0a |
| Qh1 | salida del NIC oculto | Rfh1, Rah1 |
| Mh1 | entrada (−) del NIC oculto | Rah1, Rbh1 |
| Qo1 | salida del NIC de salida | Rfo1, Rao1 |
| Mo1 | entrada (−) del NIC de salida | Rao1, Rbo1 |
| I1, I1N, I2, I2N | fuentes de entrada (sección 4) | |
| REF, REFN | fuentes de referencia (sección 4) | |
| H1N | salida del inversor de la oculta | Rho0_0a, RfbH1 |
| MIH1 | entrada (−) del inversor oculto | RinH1, RfbH1 |
| O1N | salida del inversor de la salida | Rho0_0b, RfbO1 |
| MIO1 | entrada (−) del inversor de salida | RinO1, RfbO1 |

Conexiones de los NIC (el mismo orden que en el netlist, `OA(+, −, salida)`): NICh1 = (H1, Mh1, Qh1) y NICo1 = (O1, Mo1, Qo1).

## 4. Fuentes de entrada y referencia

En el netlist hay cuatro fuentes sinusoidales (una por nodo), todas a 1005,17 Hz y 2,476 V pico:

| Fuente | Fase | Significado |
|---|---|---|
| REF | 0 | referencia para medir fases; también es sesgo positivo |
| REFN | π | referencia invertida; sesgo negativo |
| I1 | $\pi x_1$ | entrada $x_1$ con fase de bit |
| I1N | $\pi x_1 + \pi$ | $x_1$ invertida |
| I2 | $\pi x_2$ | entrada $x_2$ |
| I2N | $\pi x_2 + \pi$ | $x_2$ invertida |

Para montarlo:
- Un solo oscilador de referencia (1005,17 Hz, 2,476 V pico) alimenta REF.
- REFN y I1N/I2N se obtienen con un inversor (ganancia −1) a partir de la misma señal. Al ser una fuente ideal en el modelo, en el montaje debe ser de baja impedancia (un buffer), porque las ramas de acoplamiento son de 1 kΩ o menos.
- Cada bit de entrada elige entre REF y REFN (fase 0 o π): un conmutador analógico de dos posiciones, o un relé, para $x_1$ y para $x_2$.

## 5. Tanques

- Cada tanque es $L=1$ mH en paralelo con $C=25\,\mu$F, y la resistencia negativa del NIC.
- Frecuencia LC ideal: 1006,6 Hz. En el modelo, con $R_F=40\,\Omega$ y la carga de los acoplamientos, la libre es **1005,17 Hz**. Es la frecuencia de la referencia.
- Hay que ajustar cada tanque para que su frecuencia libre, con el NIC encendido y sin acoplamientos, sea la de la referencia. Si un tanque queda desafinado, la red no se engancha.
- El análisis de tolerancias varió solo $R$ y $C$. La inductancia se consideró nominal. Hay que medir $L$ y $C$ de cada pieza antes de soldar.

## 6. Amplificadores

- NIC: un operacional con realimentación positiva. $R_F=39\,\Omega$ de la salida a (+), $R_A=R_B=1$ kΩ en el divisor de (−). Ganancia 2.
- La saturación del modelo es ±2 V. La fijan la alimentación y el operacional, no el código. Hay que medir la amplitud del tanque libre: debe dar cerca de 2,48 V. Un operacional de riel a riel con alimentación de ±5 V puede servir; confirmarlo con la medición.
- Inversor (solo XOR): ganancia −1 con 10 kΩ y 10 kΩ. Con 2 V de amplitud basta una alimentación de ±12 V.

## 7. Lectura de la salida

- Para cada patrón, se mide la fase de O1 respecto de REF, después de 3 s de simulación (asentamiento en unos 2,6 s).
- Regla de decodificación: bit = 1 si $\cos\varphi<0$, es decir, $|\varphi|>\pi/2$.
- Fases nominales de la simulación con valores comerciales (4 de 4 en los tres casos):

| Compuerta | (0,0) | (0,1) | (1,0) | (1,1) | Fuente |
|---|---|---|---|---|---|
| XOR (semilla 3) | −0,404 | 2,816 | 3,006 | −0,324 | `MC_TOLERANCIAS_SEMILLA3_3S` |
| AND (semilla 26) | −0,017 | −0,177 | −0,116 | 3,105 | `NGSPICE_E24` |
| OR (semilla 26) | −0,037 | 3,061 | 2,963 | 3,123 | `NGSPICE_E24` |

- Asentamiento: XOR hasta 2,6 s (sin tolerancias); AND y OR 0,33 s y 0,14 s.

## 8. Riesgos y puntos a verificar antes de decidir

1. **Tolerancias.** En XOR, con tolerancias de ±1 % en R y ±5 % en C, solo 12 de 60 sorteos (20 %) decodifican los cuatro patrones (`MC_TOLERANCIAS_SEMILLA3_3S`). La red es muy sensible. Antes de soldar, conviene volver a simular con los valores medidos de $R$, $C$ y $L$.
2. **Arranque.** Las simulaciones arrancan con $v=0$ (`.ic`). El montaje arranca desde ruido. Hay que verificar que la fase se enganche igual.
3. **Tiempo por patrón.** Cada decisión necesita al menos 2,6 s (XOR). Un horizonte de 3 s deja poco margen.
4. **Frecuencia de la referencia.** Debe ser la frecuencia libre medida de cada tanque (1005,17 Hz en el modelo). Un error de 0,1 % o más puede romper el enganche.
5. **Qué XOR se monta.** El libro dice que el montaje es la red entrenada de la semilla 3, y así está en las simulaciones de tolerancia. Pero `NGSPICE_E24/resumen.json` etiqueta como "(montaje)" a la solución explícita con $b_4=1$, que es otra red. Hay que aclarar cuál se monta. Esta guía supone la semilla 3.

## 9. Plan de trabajo del día

1. Medir $L$ y $C$ de cada pieza y elegir las que den la frecuencia de referencia.
2. Montar el NIC de un tanque, medir su frecuencia libre y su amplitud. Ajustar hasta 1005 Hz y 2,5 V aprox.
3. Montar la referencia, REF y REFN, y verificar sus fases con un osciloscopio.
4. Montar los dos tanques (sin acoplamientos) y verificar que oscilan a la misma frecuencia.
5. Agregar los resistores de acoplamiento de una compuerta, empezando por AND u OR (sin inversores) porque tienen menos piezas.
6. Para cada patrón, fijar los bits, esperar 3 s y medir la fase de O1. Comparar con la tabla de la sección 7.
7. Repetir con la configuración de XOR cuando lo anterior funcione.

## 10. Asociación con las etiquetas del diagrama (XOR)

Asignación completa confirmada por el usuario (18 resistores):

| Nombre (netlist) | Etiqueta | Valor XOR (ideal → comercial) | Conexión |
|---|---|---|---|
| Rbo0 | R1 | 4330 → 4300 Ω | referencia → salida |
| Rio0_0 | R2 | 4359 → 4300 Ω | $x_1$ → salida |
| Rio1_0 | R3 | 4369 → 4300 Ω | $x_2$ → salida |
| Rih1_0 | R4 | 1120 → 1100 Ω | $x_2$ → oculta |
| Rih0_0 | R5 | 1006 → 1000 Ω | $x_1$ → oculta |
| Rbh0 | R6 | 1140 → 1100 Ω | referencia → oculta |
| Rfh1 | R9 | 39 Ω | Qh1 — H1 |
| Rbh1 | R7 | 1 kΩ | Mh1 — GND |
| Rah1 | R8 | 1 kΩ | Qh1 — Mh1 |
| Rfo1 | R15 | 39 Ω | Qo1 — O1 |
| Rao1 | R14 | 1 kΩ | Qo1 — Mo1 |
| Rbo1 | R13 | 1 kΩ | Mo1 — GND |
| RinH1 | R10 | 10 kΩ | H1 — MIH1 |
| RfbH1 | R18 | 10 kΩ | MIH1 — H1N |
| RinO1 | R16 | 10 kΩ | O1 — MIO1 |
| RfbO1 | R17 | 10 kΩ | MIO1 — O1N |
| Rho0_0a | R11 | 2000 → 2000 Ω | H1N → O1 |
| Rho0_0b | R12 | 2000 → 2000 Ω | O1N → H1 |

Los tanques, NIC e inversores se nombran con los mismos nodos de la sección 3 (H1, O1, Qh1, Mh1, Qo1, Mo1, MIH1, MIO1, H1N, O1N).
