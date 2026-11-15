# Implementación única de XOR, AND y OR (sección 3.2.3)

## Verificación de valores
- XOR (semilla 3, R_U = 2620 Ω): valores del encargo; coinciden con la tabla de pesos del apéndice (tab:c7-ap-pesos).
- AND y OR: recalculados con `gen_falstad_mnist.components_mnist` y `ru_for` sobre `experimentos/resultados/NGSPICE_BOOL/bool_{0001,0111}_ref_s26/pesos_final.npz` (los pesos que usa `verificar_e24.py`), con el mismo redondeo de valores comerciales. R_U: AND 2784 Ω, OR 2432 Ω. Los resistores coinciden con `AND_m0.cir` y `OR_m0.cir` y con la tabla anterior de componentes.
- Ojo: `docs/spice/bool_{and,or}_weights_hw.npz` tienen OTROS pesos (no la semilla 26); no se usaron.

## Cambios
1. 03b, sección «Construcción del circuito» reescrita entera: arquitectura común; «De los pesos al circuito» (NIC, R = R_U/|K|, signo por fase π de la fuente o por inversores); tabla única `tab:c8-resistores` (18 filas, columnas K/ideal/comercial por red); «Lectura de las tres redes»; tres figuras con leyendas nuevas; «Simulación y montaje». Se quitó la tabla `tab:c8-componentes`, el párrafo «XOR designa dos redes» con la solución explícita y el párrafo de valores de XOR (pasó a la tabla). Iris «no se implementó» quedó solo en 04b.
2. 03b, 3.2.1 (correspondencia): el signo ya no se atribuye siempre a un inversor; el inversor se describe solo para pesos negativos entre osciladores libres.
3. 03b, Síntesis: se quitó «red del montaje (0,39)», que contradecía el 0,13 de la misma red.
4. 04b, «Red del montaje con valores comerciales»: la lista de resistores repetida se reemplazó por una referencia a la tabla `tab:c8-resistores`.
5. 04b, Iris: criterio de signos corregido (fase π para entradas y sesgos, inversores entre osciladores libres), verificado en `gen_falstad_iris.py`.
6. 04d, Alcance: «a la solución explícita del montaje» → «a la red XOR entrenada, que es la del montaje».
7. 05, primer párrafo: montaje «construido con la solución explícita» → «con la red entrenada de la semilla 3».
8. 05, contribuciones: «punto de silla con resistores comerciales» → «punto de silla que aparece al discretizar sus pesos».
9. Apéndice de deducciones, párrafo de la silla: se presenta como ejemplo teórico de discretización; se quitaron las frases que lo comparaban con una fase de −2,12 rad «medida en el circuito» (resultado de un montaje anterior).
10. Leyenda de la tabla: se reemplazó una mención a una etiqueta inexistente por la regla de signo de K.

## Revisión doble
- Ronda 1: grep de los términos pedidos; correcciones 6–9. Compilación: 0 errores, 0 referencias indefinidas, 0 «??».
- Ronda 2: relectura de la sección y cotejo de la tabla con los valores del encargo (coinciden); corrección 10. Compilación: 0 errores, 0 indefinidas, 0 «??».
