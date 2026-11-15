# Plan C: registro de cambios (04a_software y ap_experimentos)

Archivos: capitulos/04a_software.tex, anexos/ap_experimentos.tex. No se compiló en el directorio del libro.

## Numeración
- El plan habla de 4.1 como "redes de referencia". En el archivo actual, 4.1 es la subsección de XOR (sec:c7-xor, 4.1.1 a 4.1.13). No se reemplazó XOR por una tabla: se aplicaron los movimientos por etiqueta.
- Al quitar C.7 (fundido con C.6), C.8 a C.12 pasan a C.7 a C.11. Las remisiones son \ref, así que no se rompen.

## Movimientos (cuerpo -> apéndice, misma etiqueta)
- Síntesis 4.1.13 (sec:c7-sintesis): eliminada.
- Barrido 25x25 de 4.1.1.3: eliminado; queda la prueba por discriminante lineal.
- Muestreo al azar de pesos (párrafo de 4.1.1.1): movido a C.6 (sec:ap-xor-exactos); el cuerpo conserva dos oraciones.
- 4.1.8 identidad de EP (subsec:c7-identidad-omega) y tab:c7-identidad-omega: movidos a C.13; cuerpo con dos oraciones y remisión a A.1.3 (sec:ap-omega).
- 4.1.9 amortiguación (sec:c7-amortiguacion) y fig:c7-amortiguacion: movidos a C.13; cuerpo con una oración.
- 4.1.12.2 (sec:c8-rlc-aclaracion): eliminado.
- 4.1.12.5 (subsec:c8-rlc-landscape) y fig:c8-rlc-landscape (4.8): movidos a C.13.
- Tablas movidas: tab:c7-reeval (4.4), tab:c7-enganche (4.6), tab:c7-xor-ruido-final (4.10), tab:c7-booleanas (4.12), tab:c8-rlc-booleanas (4.14), tab:c8-rlc-omega (4.15), tab:c8-rlc-sakaguchi (4.17): movidas a C.13 con la misma etiqueta. Cada una tiene cita desde el cuerpo (la de tab:c7-xor-ruido-final se agregó en 4.1.7).
- Tablas 4.20 (tab:c8-tolerancias) y síntesis 4.2.8 / 4.4.13: están en 04b y 04d, no en mi archivo.
- 4.3 con 4.2.5: no cae en mi archivo.

## Intervalos agregados (calculados desde experimentos/resultados, solo lectura)
- MNIST-5, 30 semillas: media 0,906; IC t95 0,900 a 0,913 (30 semillas de E04).
- Espacial menos plana, MNIST-5, semillas 0 a 9 (pareada): 0,903 frente a 0,912; diferencia -0,009; IC t95 -0,028 a 0,010.
- Iris no negativo, 20 semillas: 0,613; IC t95 0,572 a 0,654. Diferencia pareada con la plana (semillas 0 a 19): -0,249; IC t95 -0,311 a -0,186.
- Caída MNIST-5 (semillas 0 a 9) a MNIST-10: 0,912 a 0,759; diferencia 0,153; IC de Welch 0,137 a 0,169 (gl 18).
- Proporciones: 2/40 (XOR RLC, Wilson 0,014 a 0,165) y 3/60 (tolerancias XOR, Wilson 0,017 a 0,137). Las proporciones 7/60 y 10/60 no aparecen en mis archivos (están en 04b): no se tocaron.
- Acuerdo 0,925 (Iris, 30 semillas, media de acuerdos por semilla): IC t95 0,903 a 0,946.
- Wilson de 2/20 (XOR, 04a) ya estaba.

## Correcciones en ap_experimentos
- C.1: "superó con holgura" -> 0,730 mínimo frente a 0,10.
- C.5: sin "entrenamiento = prueba" (queda: el perceptrón usa los cuatro patrones); EP con corridas de referencia (60 de entrenamiento, 20 de prueba); leyenda de tab:ap-bp corregida.
- C.6 + C.7 fundidos.
- C.8: "indica" -> "es compatible con"; intervalos de 0,613 y de la diferencia.
- C.10: quitada la atribución de la diferencia al componente; tabla 4.x "barrido" -> "prueba por discriminante lineal".
- C.11 (integradores): reescrita a media página; define el error máximo, indica el equipo (entorno del apéndice B) y aclara que no incluye el integrador de entrenamiento.
- tab:ap-circuito: intervalo en acuerdo 0,925 y en 3 de 60.

## Pendiente (no hecho en esta pasada)
- Muletillas (punto 7): no se hizo el pase frase por frase. Conteos actuales en mis dos archivos: "de modo que" 16, "y no" 28, "no se contrastó" 8, "además" 6, "es decir" 5, "queda" 34. Solo se reescribieron las frases tocadas arriba.
- Etiquetas con "software" y "hardware" (sec:resultados-software, sec:resultados-hardware) se usan como \ref y están definidas fuera de mis archivos; cambiarlas requiere tocar 04_resultados y 04b.
- Los nombres de los archivos de figuras en \includegraphics se conservan (son necesarios para compilar).
- No hay \textbf{[pendiente: mediciones del montaje de XOR]} en mis archivos.
- Balance de llaves y entornos verificado con script (818/818 y 867/867; entornos balanceados). Sin compilación.
