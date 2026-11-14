# Aplicado grupo 3 (03_implementacion, 03a, 03b, ap_parametros, ap_experimentos)

Estado: A = aplicado; P = parcial; N = no aplicado (motivo); V = pendiente válido.

| ID | Estado | Nota |
|---|---|---|
| M1-01, W3-080 | A | `p*` en ap_parametros (02c es del grupo 1) |
| M1-02, M1-03 | A | 03a: `j` en el subproblema; `\mathfrak{a}` en 02c no es mío |
| M1-04 | A | 03a: O2 ≤ 51/69, O3 llega a 1, O^ref cota superior |
| M1-05 | N | marcador está en 02c (grupo 1) |
| M1-06, N1-40, M17 | A | n_r, p_v, F, CR, η_m declarados como valores fijados en este trabajo; sin cita adicional |
| M1-07 | A | 03a: (iv) conserva aristas directas |
| M1-08 | A | 03a: población inicial, punto ideal, semilla de pliegue |
| M1-09 | A | sesgos de presentes |
| M1-10, W3-011 | A | oración de variantes exploratorias eliminada |
| M1-11, W3-004, N1-M13 | A | normalización: 0,838 (0,081) vs 0,848 (0,092), dif. −0,011 [−0,030; 0,009]; marcador retirado; búsqueda no rehecha |
| M1-12 | A | arranque por software/hardware |
| M1-13, W3-023, M1-14 | A | prueba de la implementación general; comparación de una época con PyTorch descrita (2,2e-16, 4×4, paso fijo, 500 factibles), sin nombrar archivos |
| M1-15, W3-117 | A | radio √a |
| M1-16, W3-029 | A | Δt con ρ_tot + βW_max; B→N_tr |
| M1-17 | A | excepción de dispersión de frecuencias |
| M1-18 | A | semillas |
| M1-19 | A | ζ_i = g1/(ω0 C0), parámetro de realimentación activa |
| M1-20 | A | mismos C0, g1, g3 |
| M1-21, M18, W3-012 | A | regla de R_U (mediana de 2 kΩ sobre pesos y sesgos |K|>1e-6; Iris 0,4 mS por unidad de K) |
| M1-22 | A | declarado como límite medido: 0,13 / 0,17 / 1,7 |
| M1-23, W3-062, W3-086 | A | dos redes «XOR» distinguidas en 03a, 03b y leyenda de R_U; montaje = solución explícita (a confirmar por el autor) |
| M1-24 | A | Δω medida 31,66 y 63,31 rad/s; nominal da 1271,2 y 638,8 Ω; no es predicción a priori |
| M1-25, W3-055 | A | μ_c |
| M1-26, M1-27, M1-28 | A | criterio de asentamiento, sensibilidad al paso, horizonte de Iris, método de ngspice, amplificador saturante |
| M1-29, W3-034, W3-035, W3-037 | P | siete familias (no nueve); contraste corregido; citas solo con claves existentes (romera2018, mcmahon2016, chua1971); sin citas nuevas |
| M1-30, W3-040 | A | niobio Tc ≈ 9,2 K, operación ≈ 4 K |
| M1-31, W3-062 | V | montaje: `\textbf{[pendiente: ...]}` |
| M1-32 | A | integrador de SciPy sin `\texttt` |
| T1-01, T1-17, T1-20 | A | MNIST-5: 30 muestras, 5 µs, 29/30, 28/30, acuerdo 29/30, Wilson, 0,937 sobre 300 |
| T1-02 | A | fallo a 10 µs (1, 3, 3 de 4); sin «converge» |
| T1-03 | A | 1006,58 Hz |
| T1-04 | A | semilla 26: menor costo entre las de exactitud de entrenamiento perfecta |
| T1-05 | A | 1005,17 Hz = medido con 5 µs, usado como fuente |
| T1-06 | A | horizontes 0,6 s y 0,3 s declarados (03b) |
| T1-08 | A | grilla solo con κ=1 |
| T1-09 | A | desvíos n−1: 0,010; 0,019; 0,043; 0,006; 0,009 |
| T1-16 | A | μ de OR 8,23 |
| T1-10, T1-13, T1-14, T1-15 | N | corresponden a 04a (no mío); T1-15 aplicado en ap_parametros |
| W3-001..W3-032 | A | aperturas, tiempos, unidades, anglicismos, remisiones, N_tr, símplex, coma, `\texttt`; W3-028 sin cita de NumPy (no existe en referencias.bib) |
| W3-033..W3-064 | A/P | W3-046: Δω_i→δω_i, Δω→Δω_12 (la tabla de símbolos es del grupo 4); W3-047: φ_ij eliminado |
| W3-065..W3-088 | A | códigos E0x quitados, secciones de una oración borradas, títulos repetidos renombrados, formato numérico, versiones solo mínimas del pyproject (no hay lock: las de 2.5.2, 1.18.1 y 1.9.0 no son verificables y se quitaron) |
| W3-089..W3-113 | A | ap_experimentos reescrito; MNIST-10 espacial: resultado integrado (diez semillas, media 0,671, desvío 0,049, rango 0,573–0,740, entrenamiento 0,689; plana 0,759 (0,017); diferencia −0,088, IC 95 % Welch −0,123 a −0,052, 11,3 gl), sin atribuir causa; 20×20 una frase |
| W3-105 | P | «tiempo de pared» → «tiempo de reloj» en leyendas; el rótulo del eje de la figura no se regeneró |
| W3-106 | A | «campo dividido por N» en leyendas |
| W3-114..W3-125 | N | tabla de símbolos del grupo 4 |
| bibliografía | A | `uci` fusionado en fisher1936; `inagaki2016` fusionado en mcmahon2016; sin tocar referencias.bib |
| Pendiente válido restante | V | mediciones del montaje físico de XOR (03b, ap_experimentos) |
