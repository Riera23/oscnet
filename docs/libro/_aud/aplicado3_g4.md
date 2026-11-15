# Aplicado, ronda 3, grupo 4 (04_resultados, 04a, 04b, 04c, 04d, tabla_simbolos)

Aplicado en los archivos del grupo: F-01, F-02, F-13, F-14, F-15, F-17, F-21, F-23, F-24, F-26(d), F-28, F-30, F-32, F-35 (parcial). No aplicado: F-22. F-04, F-07, F-09 y otros cayeron en otros archivos o ya estaban correctos.

Cómo se verificó (cálculos propios con `~/venvs/ds/bin/python -I` en el scratchpad; no se leyó el archivo de márgenes de experimentos):
- F-01: flujo gradiente desde (0,3; −0,2) con κ = 1: distancia a π 0,453 (t = 25) y 0,291 (t = 60), frente a 0,447 y 0,289 predichos.
- F-02: márgenes con grilla de 1440 puntos (0,765; 0,754; 0,172; 0,528 con sesgo) frente a los cerrados 3−√5, 9−2√17, 3−2√2, 5−2√5.
- F-13: 0,34 Hz son 2,14 rad/s; con μ = 7,63 s⁻¹, 0,28 unidades del modelo.
- F-14: `E01_xor/xor_s*/final.json`: media 0,7725 (IC t 0,724–0,821), prueba perfecta en 2 de 20, entrenamiento 1,0 en una, 17 semillas entre 0,733 y 0,767, una en 0,50.
- F-15: `REEVAL_BASE_S1` y `E03_iris_protocolo_T60`: candidato de 12 aristas 0,872 frente a plana 0,862, Welch de la diferencia −0,051 a 0,072.
- F-30: ζ = 0,158; ω = ω₀(1 − ζ²/16) da −0,156 %.
- F-32: ω_c,max/κ entre 0,2688 y 0,2716 con bisección de tolerancia 10⁻³ (`RLC_XOR_EXPLICITA_OMEGA_MAX`); recalculado para κ = 0,25; 1; 3 (0,27158; 0,27178; 0,27178).
- F-21: `RLC_BARRIDO_SIGMA_OMEGA` no registra convergencia ni K_tot; la lectura por identidad de EP se limita a σ_ω ≤ 1 y se declara que σ_ω ≥ 5 no se verificó.
- F-17: el resultado sin oculta se da con la prueba del signo de K14 s1 + K24 s2 + b4 (04a). Las hipótesis (a)–(c) del teorema de imposibilidad se describen en 04d; la unificación con el apéndice A la hace el grupo 2.
- F-23: el asentamiento de 2,197 s (16,8 unidades con μ = 7,63) se declara en 04b y 04d.
- F-24: perceptrón multicapa de iguales dimensiones en 04a, 04c y 04d.
- F-28: todas las \ref de los archivos del grupo resuelven (verificado sobre todas las etiquetas del libro).

No aplicado: F-22 (tabla 4.14 frente a 4.12). Motivo: no se leyeron los scripts de las dos configuraciones.
