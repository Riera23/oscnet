# Plan B: capitulos 3b, 4b y 4c (registro de cambios)

Fuente del estudio de tolerancias: `experimentos/resultados/MC_TOLERANCIAS_XOR_3S/` (`mc_tolerancias_xor_3s.json`, `salida.txt`).
Script: `docs/spice/mc_tolerancias_xor.py` (adaptado: red del montaje con valores comerciales vía `docs/spice/ngspice/verificar_e24.py`, horizonte 3 s, paso 5 us, 60 sorteos x 4 patrones, 20 procesos en CPU, unos 6 minutos). La corrida nominal del script reproduce la del montaje (fases -0,025; -2,120; -2,119; -0,153; 4 de 4).

## Punto 1 (errores comprobados)
- Resistencia de realimentación: 03b (3.2.2, texto de ngspice y leyenda de la tabla de componentes) y 04b (4.2.2) declaran que las corridas con valores ideales usan 40 ohm y las de valores comerciales (montaje, tolerancias, AND y OR con resistores comerciales) usan 39 ohm; la fuente de estas últimas sigue la frecuencia libre del tanque con 40 ohm (1005,17 Hz). Con 39 ohm el tanque libre oscila a 1005,12 Hz (0,05 Hz menos).
- «g0 es una conductancia» → tasa: en 03b, la hipótesis de acoplamiento débil usa «tasa» y «g0 = 500 s^-1».
- «El entrenamiento no cambia…» → condicional («Si el entrenamiento se repitiera en el circuito…») en 03b.
- «coincidieron con el modelo»: no aparece con ese sentido en 03b, 04b ni 04c; en 04b y 04c ya se usa «acuerdo con la clase del modelo». Sin cambio.

## Punto 2 (hipótesis de acoplamiento débil, 03b, 3.2.2.3)
- Reemplazados los dos últimos párrafos de la subsección por el texto propuesto en el plan (misma formulación para 03a). Cifras: c = 0,13 (XOR entrenada), 0,15 a 0,36 (Iris, 30 semillas), 0,39 (montaje), 1,7 (MNIST-5); mínimo de ±2,75 a ±2,11 rad; fase medida -2,12 rad.
- La referencia a la sección del apéndice es `\ref{sec:ap-rlc-hip}` (Hipótesis y constantes, A.7.6 en el orden actual del anexo). El plan decía A.7.4; el agente de apéndices debe confirmar que ese es el lugar del corrimiento de pesos.
- Eliminadas de 03b las cifras de la solución explícita ideal (0,40 y 0,20), que no aparecen en el texto propuesto.

## Punto 3 (tolerancias, 04b 4.2.3.2)
- Se eliminaron los sorteos a 0,6 s y 0,3 s, la prueba de McNemar y la tabla anterior (3, 7 y 10 de 60), por ser una lectura antes del asentamiento de 0,91 s.
- Nuevo resultado (3 s, 5 us, 60 sorteos, resistores ±1 %, capacitores ±5 %, bobinas nominales, 510 ohm modelado como un resistor ±1 %): 5 de 60 sorteos con los cuatro patrones correctos. Por patrón: 00 en 40, 01 en 27, 10 en 24, 11 en 34 (125 de 240). Fase mixta 5 y 95 percentiles: -2,85 y 2,49 rad. Margen mediano 0,72 rad, mínimo 0,010 rad.
- Tabla tab:c8-tolerancias reemplazada por la nueva (4 patrones y total). La sección de tolerancias y la síntesis de 04b se reescribieron.
- Pendiente de otros agentes (cifra vieja «entre 3 y 10 de 60»): 04d_discusion.tex línea 32 y anexos/ap_experimentos.tex línea 80 (3 de 60 → 5 de 60, horizonte 3 s).
- El 0,3 s de los sorteos de frecuencias de 03b se eliminó del párrafo de tolerancias; el estudio de frecuencias no aparece en 04b.

## Punto 4 (muletillas, 03b, 04b, 04c)
- «de modo que»: 4 + 2 + 2 → 0 (por eso, para que, o punto).
- «y no» como contraste: 03b (3 casos) y 04b (2) → «en lugar de», «;» o se quita.
- «además»: 03b (6) → «también» o se quita; 04b y 04c sin cambio.
- «es decir»: 03b (4 → 0; una queda como «o sea»); 04b y 04c sin cambio.
- «queda»: 03b (1: «se impone»), 04b (1: «se mantuvieron»).
- Reformulación de la tabla de componentes (03b) y de frases con «y no» en 03b, 04b y 04c.
- Se conservan los nombres de etiqueta `sec:resultados-hardware` y `sec:resultados-software`, que aparecen en `\ref`. No son texto del libro.

## Verificación
- Balance de llaves y de \begin/\end en los tres archivos: sin diferencias. No se compiló en el directorio del libro.
- Sin «E24», «aquí», nombres de archivo ni «pendiente» fuera de `\textbf{[pendiente: mediciones del montaje de XOR]}`.
- Pendiente de compilación completa por el coordinador.
