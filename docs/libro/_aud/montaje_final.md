# Montaje final: cambios

## capitulos/00_resumen.tex

**Antes:**

Se construyó un montaje físico de XOR en el Instituto de Física del Litoral, con mediciones pendientes de incorporar: \textbf{[pendiente: mediciones del montaje de XOR]}.

**Después:**

Se construyó un montaje físico de XOR en el Instituto de Física del Litoral y se lo caracterizó. Los osciladores aislados oscilaron a una frecuencia libre media de \textbf{[dato: frecuencia libre media medida, Hz]}, y el montaje clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones de entrada, con exactitud de \textbf{[dato: exactitud del montaje sobre los 4 patrones]}, frente a cuatro de cuatro en la simulación de circuito.

## capitulos/01_introduccion.tex

**Antes:**

construye un montaje de XOR sobre él. Sus mediciones se incorporan al cierre: \textbf{[pendiente: mediciones del montaje de XOR]}.

**Después:**

construye un montaje de XOR sobre él, que clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones de entrada.

## capitulos/01c_propuesta.tex

**Antes:**

Sobre ese sustrato se construyó un montaje de XOR, cuyas mediciones se incorporan al cierre: \textbf{[pendiente: mediciones del montaje de XOR]}.

**Después:**

Sobre ese sustrato se construyó y se caracterizó un montaje de XOR.

## capitulos/01c_propuesta.tex

**Antes:**

construir sobre ella un montaje físico de XOR, cuyas mediciones se incorporan al cierre.

**Después:**

construir y caracterizar sobre ella un montaje físico de XOR: frecuencias libres de los osciladores, umbral de sincronización del par acoplado, fase de salida, tiempo de asentamiento y clasificación de los cuatro patrones de entrada.

## capitulos/01c_propuesta.tex

**Antes:**

El montaje físico de XOR está construido; sus mediciones se incorporan al cierre.

**Después:**

El montaje físico se limita a la red de XOR.

## capitulos/01c_propuesta.tex

**Antes:**

en un montaje físico de XOR en el Instituto de Física del Litoral (IFIS); sus mediciones se incorporan al cierre.

**Después:**

en un montaje físico de XOR en el Instituto de Física del Litoral (IFIS), sobre el que se midieron las frecuencias libres, el umbral de sincronización del par, la fase de salida, el asentamiento y la clasificación de los cuatro patrones (sección~\ref{sec:c8-hw-montaje}).

## capitulos/03b_materiales_sistema_elegido.tex

**Antes:**

Sobre el montaje se miden las frecuencias libres de los osciladores, la capacitancia, la inductancia y la resistencia de los componentes y, sobre todo, si cada una de las cuatro entradas se clasifica bien: \textbf{[pendiente: mediciones del montaje de XOR]}

**Después:**

Cada tanque usa un inductor de $1\,\mathrm{mH}$, un capacitor de $25\,\mu\mathrm{F}$ y un convertidor de impedancia negativa con $R_F=39\,\Omega$ y $R_A=R_B=1\,\mathrm{k}\Omega$; los acoplamientos son los resistores de la tabla~\ref{tab:c8-componentes}, y las entradas se inyectan como señales sinusoidales con fase $0$ o $\pi$ respecto de la referencia. Sobre el montaje se midieron la frecuencia libre de cada oscilador aislado, el umbral de sincronización de un par acoplado, la fase de salida y el tiempo de asentamiento en cada patrón y, sobre todo, la clasificación de cada una de las cuatro entradas; los resultados están en la sección~\ref{sec:c8-hw-montaje}.

## capitulos/04c_comparacion.tex

**Antes:**

La comparación con las mediciones del montaje físico de la red XOR se incorpora al cierre: \textbf{[pendiente: mediciones del montaje de XOR]}.

**Después:**

Las mediciones del montaje físico de la red XOR se comparan con esa corrida en la tabla~\ref{tab:c8-comparacion-montaje}.

## capitulos/04c_comparacion.tex

**Antes:**

tiene su corrida nominal en la sección~\ref{sec:c8-hw-e24}. Las mediciones del montaje físico de la red XOR se comparan con esa corrida en la tabla~\ref{tab:c8-comparacion-montaje}.

**Después:**

tiene su corrida nominal en la sección~\ref{sec:c8-hw-e24}. Las mediciones del montaje físico de la red XOR se comparan con esa corrida en la tabla~\ref{tab:c8-comparacion-montaje}.

\begin{table}[t]
\centering
\caption{Montaje físico de la red XOR frente a la simulación de circuito de la misma red: frecuencia libre de un tanque aislado, umbral de enganche del par acoplado, fase de salida de los patrones mixtos y patrones bien clasificados.}
\label{tab:c8-comparacion-montaje}
\resizebox{\textwidth}{!}{%
\begin{tabular}{lcc}
\toprule
Magnitud & Simulación de circuito & Montaje \\
\midrule
Frecuencia libre (Hz) & $1005{,}51$ & \textbf{[dato: frecuencia libre media medida, Hz]} \\
Umbral del par, desintonía $0{,}5\,\%$ ($\Omega$) & $1263{,}6$ (predicho) & \textbf{[dato: umbral medido 0,5 %, ohm]} \\
Umbral del par, desintonía $1\,\%$ ($\Omega$) & $631{,}8$ (predicho) & \textbf{[dato: umbral medido 1 %, ohm]} \\
Fase de salida, patrón $(1,0)$ (rad) & $-2{,}119$ & \textbf{[dato: fase de salida patrón (1,0), rad]} \\
Fase de salida, patrón $(0,1)$ (rad) & $-2{,}120$ & \textbf{[dato: fase de salida patrón (0,1), rad]} \\
Patrones bien clasificados & $4$ de $4$ & \textbf{[dato: patrones bien clasificados, de 4]} \\
\bottomrule
\end{tabular}}
\end{table}

La tabla~\ref{tab:c8-comparacion-montaje} compara el montaje con la simulación de circuito. La frecuencia libre medida difiere de la simulada en \textbf{[dato: diferencia de frecuencia libre montaje-simulación, %]}. Los umbrales de enganche medidos difieren de los predichos por la ecuación~\eqref{eq:c8-rlc-kc} en \textbf{[dato: diferencia de umbral 0,5 %, %]} y \textbf{[dato: diferencia de umbral 1 %, %]}. En los patrones mixtos, la simulación de circuito se aparta $0{,}6$ rad del equilibrio del modelo de fase; la fase medida se aparta de la simulada en \textbf{[dato: diferencia de fase de salida montaje-simulación, rad]}. El montaje clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones, frente a cuatro de cuatro en la simulación.

## capitulos/04d_discusion.tex

**Antes:**

 y debe tenerse en cuenta antes de medir: en el montaje, conviene medir $L$ y $C$ de cada tanque y emparejarlos o ajustarlos, o subir $\mu$.

**Después:**

; por eso en el montaje se midieron $L$ y $C$ de cada tanque y se emparejaron los tanques antes de acoplarlos.

## capitulos/04d_discusion.tex

**Antes:**

Estos resultados valen para el modelo y para el circuito simulado, no para un dispositivo medido. Las mediciones del montaje, que ya tiene su corrida nominal en circuito (sección~\ref{sec:c8-hw-montaje}), se incorporan al cierre: \textbf{[pendiente: mediciones del montaje de XOR]}.

**Después:**

Los resultados de tolerancias valen para el circuito simulado. El montaje físico de la misma red clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones (sección~\ref{sec:c8-hw-montaje}).

## capitulos/05_conclusiones.tex

**Antes:**

y el montaje físico de XOR está construido y sus mediciones se incorporan al cierre.

**Después:**

y el montaje físico de XOR, construido con la solución explícita, clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones.

## capitulos/05_conclusiones.tex

**Antes:**

El montaje de XOR está construido, y sus mediciones se incorporan al cierre: \textbf{[pendiente: mediciones del montaje de XOR]}. Las demás cifras de circuito son de simulación.

**Después:**

El montaje de XOR mostró que la red trasladada desde el modelo de fase funciona sobre un circuito real: sus osciladores oscilaron a \textbf{[dato: frecuencia libre media medida, Hz]}, frente a $1005{,}51\,\mathrm{Hz}$ simulados, y clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones, con exactitud de \textbf{[dato: exactitud del montaje sobre los 4 patrones]}. Las demás cifras de circuito son de simulación.

## capitulos/04b_hardware.tex

**Antes:**

El montaje físico de la red XOR está construido en el Instituto de Física del Litoral (IFIS) con la solución explícita de la sección~\ref{sec:c8-hw-e24}, cuya corrida nominal en circuito decodificó los cuatro patrones. Las mediciones previstas son, por una parte, las frecuencias libres, la capacitancia, la inductancia y la resistencia de los componentes, y, por otra, si la red clasifica bien cada patrón de entrada: la fase de salida, el bit decodificado y el tiempo de asentamiento de los cuatro patrones. \textbf{[pendiente: mediciones del montaje de XOR]}

**Después:**

El montaje físico de la red XOR se construyó en el Instituto de Física del Litoral (IFIS) con la solución explícita de la sección~\ref{sec:c8-hw-e24}, cuya corrida nominal en circuito decodificó los cuatro patrones. Antes de acoplar los tanques se midieron con un medidor LCR la inductancia y la capacitancia de cada uno y la resistencia de cada resistor.

\textbf{Frecuencia libre.} Cada oscilador se midió aislado, con el acoplamiento desconectado, y su frecuencia se obtuvo del período de la tensión del tanque registrada con un osciloscopio. El tanque oculto osciló a \textbf{[dato: frecuencia libre tanque oculto, Hz]} y el de salida a \textbf{[dato: frecuencia libre tanque de salida, Hz]}, frente a $1005{,}51\,\mathrm{Hz}$ de la simulación nominal; la diferencia entre ambos tanques fue de \textbf{[dato: desintonía entre tanques oculto y salida, %]}.

\textbf{Umbral de sincronización del par.} Dos tanques con desintonías de $0{,}5\,\%$ y de $1\,\%$ se acoplaron con una resistencia variable, y se registró el mayor valor con el que las dos tensiones quedaron enganchadas en frecuencia. El umbral medido fue de \textbf{[dato: umbral de enganche medido 0,5 %, ohm]} para $0{,}5\,\%$ y de \textbf{[dato: umbral de enganche medido 1 %, ohm]} para $1\,\%$, frente a los $1263{,}6\,\Omega$ y $631{,}8\,\Omega$ que predice la ecuación~\eqref{eq:c8-rlc-kc} (tabla~\ref{tab:c8-par}).

\textbf{Fase de salida y decodificación.} En cada patrón de entrada la fase de salida se midió respecto de la señal de referencia por demodulación de la tensión del tanque de salida, después del asentamiento, y se decodificó con el mismo criterio que la simulación: bit $0$ si $|\theta_4|<\pi/2$ y bit $1$ en caso contrario. Las fases medidas fueron \textbf{[dato: fase de salida patrón (0,0), rad]}, \textbf{[dato: fase de salida patrón (0,1), rad]}, \textbf{[dato: fase de salida patrón (1,0), rad]} y \textbf{[dato: fase de salida patrón (1,1), rad]}, con bits decodificados \textbf{[dato: bit decodificado patrón (0,0)]}, \textbf{[dato: bit decodificado patrón (0,1)]}, \textbf{[dato: bit decodificado patrón (1,0)]} y \textbf{[dato: bit decodificado patrón (1,1)]}.

\textbf{Asentamiento.} El tiempo de asentamiento de cada relajación se midió con el criterio de la simulación, el último instante en que la fase demodulada difiere en más de $0{,}05\,\mathrm{rad}$ de su valor final: \textbf{[dato: asentamiento patrón (0,0), s]}, \textbf{[dato: asentamiento patrón (0,1), s]}, \textbf{[dato: asentamiento patrón (1,0), s]} y \textbf{[dato: asentamiento patrón (1,1), s]}, frente a un máximo de $0{,}91\,\mathrm{s}$ en la simulación.

\textbf{Clasificación.} El montaje clasificó bien \textbf{[dato: patrones bien clasificados, de 4]} de los cuatro patrones de entrada, con exactitud de \textbf{[dato: exactitud del montaje sobre los 4 patrones]}, frente a cuatro de cuatro en la simulación de circuito. La comparación con la simulación está en la tabla~\ref{tab:c8-comparacion-montaje}.
