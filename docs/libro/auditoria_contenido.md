# Auditoría de contenido del libro

Alcance: `docs/libro/` (resumen, caps. 1 a 5, apéndices A y B, bibliografía adicional C, tabla de símbolos, `referencias.bib`). Se revisaron teoremas, proposiciones y demostraciones; consistencia de cifras con `benchmarks/results/`, notebooks y scripts; notación; etiquetas y citas. Bibliografía no consultada: se asume que lo citado es correcto. Los pendientes (montaje físico, experimentos adicionales) no cuentan como falla por estar ausentes.

Estado: solo lectura. No se modificó ningún archivo del libro. Las decisiones se toman por ID en la columna «Decisión» (aceptar / rechazar / modificar).

Severidad: **error** = afirmación falsa o cifra incorrecta; **inconsistencia** = contradicción entre partes; **gap** = demostración o hipótesis incompleta; **trazabilidad** = cifra sin fuente guardada; **mejora** = precisión o redacción.

---

## 1. Resumen, introducción, conclusiones (C1)

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| C1-01 | 00_resumen:1, :7; 05_conclusiones:16 | error | MNIST-5: se dan 0,737 (30 comp.) y 0,857 (100). Son de la reejecución del barrido (ap_parametros). El cuaderno da 0,747 y 0,880. El cuaderno contradice su propia comparación (0,737). | Adoptar un par de cifras con fuente nombrada, o usar «en la reejecución, 0,737 y 0,857». Ver también G-02 y G-04. | |
| C1-02 | 05_conclusiones:14 | error | «suite de 169 pruebas». `pytest --collect-only` da 206. | «206 pruebas» tras confirmar la ejecución. Ver S-09. | |
| C1-03 | 00_resumen:1, :7; 01c:42; 05:20, :27, :32 | error | Se afirma que el circuito decodificó bien Iris. El cuaderno LC da 0,842 en prueba (digital 0,921) y el RLC da 0,868. El cuaderno LC modela un LC en Python, no el RLC con ngspice que describe el texto. | «en Iris, el sustrato alcanzó 0,842 frente a 0,921 del modelo digital», indicando modelo (LC o RLC). | |
| C1-04 | 00_resumen:1; 01c:42; 05:20, :32 | inconsistencia | «las dieciséis funciones booleanas con exactitud perfecta» atribuido al sustrato. El cuaderno RLC dice «16/16» sin aclarar si es la mejor semilla. | Añadir «en la mejor de las semillas». Confirmar primero. Ver R-21. | |
| C1-05 | 05:16 | error | «se lo atribuye con evidencia … al entrenamiento truncado». La discusión lo presenta como hipótesis no contrastada. | Solo la reducción de la entrada tiene evidencia; el entrenamiento truncado es hipótesis. | |
| C1-06 | 05:20 | inconsistencia | Encabezado de OE5: «Cumplido para XOR, en parte para Iris y MNIST». El cuerpo dice que para Iris no se cumplió. | «Cumplido para XOR; no cumplido para Iris ni para MNIST en la comparación física». | |
| C1-07 | 05:20 | inconsistencia | Se da por cumplido el contraste físico-simulado de XOR, que es [dato pendiente] (05:37 lo condiciona). | «Se cumple si el contraste pendiente confirma la concordancia». | |
| C1-08 | 05:32; 01c:42; 00_resumen:1 | inconsistencia | «una muestra de MNIST-5» frente a «cuatro de cinco muestras». | «cinco muestras de MNIST-5, de las que cuatro se decodificaron correctamente». | |
| C1-09 | 00_resumen:1 | trazabilidad | Cifras de ngspice (período libre, umbral de sincronización, «cuatro de cinco» en MNIST-5) sin salida guardada en `notebooks/` ni `benchmarks/results/`. | Guardar la salida de `docs/spice/measure_kc.py` y `measure_settling.py` y citarla, o marcar como pendiente. | |
| C1-10 | 05:18 | mejora | «0,527 la mejor, contra 0,737» y «0,487 contra 0,367» son de una semilla y una partición. | Añadir «(una semilla y una partición; semiancho de unos 0,06)». | |
| C1-11 | 00_resumen:1 | mejora | «0,271κ» es el máximo del barrido fino; el grueso da |ω| ≤ 0,20. κ aparece sin definir. | «desajuste de hasta 0,271 veces κ (barrido fino)» y definir κ. | |
| C1-12 | 00_resumen:1 | mejora | El resumen omite la condición de la prueba de XOR sin sesgo (mínimo global o condición inicial entre patrón y complemento; 01c:39). | Añadir la condición donde dice «hipótesis precisas». | |
| C1-13 | 05:41; 01c:113 | mejora | Se usa «sección» para apéndices. | «apéndice~\ref{…}». | |
| C1-14 | 05:16, :22; 00_resumen:1 | mejora | Formato de XOR: «1,000», «1», «1,00». | Unificar a «1,000». Ver G-21. | |

---

## 2. Modelos de osciladores, cap. 2a (M)

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| M-01 | 02a:307–319 | inconsistencia | La proposición fija ω_i≡0, pero la suficiencia (gradiente) se remite a la subsección que asume ω_i≡ω. | «Con ω_i≡ω (en particular ω=0), el sistema es gradiente si y solo si K_ij=K_ji.» | |
| M-02 | 02a:577–581 | error | «la hessiana tiene siempre el autovalor nulo con autovector 1». Falso con entradas fijas o sesgos (H·1 = g ≠ 0). Verificado numéricamente. | Restringir a V_I=∅ y sin sesgos. | |
| M-03 | 02a:582–586 | error | «ninguna decodificación absoluta de la fase de salida resuelve XOR». La simetría sola no lo implica; depende de si out(00) y out(01) coinciden mod π. Depende de ap_deducciones (ver A-08). | «Si las fases de salida para (0,0) y (0,1) coinciden mod π, ningún decodificador absoluto separa XOR.» | |
| M-04 | 02a:621–623 | gap | Condición de definitud: «algún g_k>0 en cada componente del subgrafo libre» no basta si hay aristas con K^ef=0. Contraejemplo verificado. | «…en cada componente del subgrafo de aristas con K^ef_kl>0, algún g_k>0.» | |
| M-05 | 02a:201 vs :210 | inconsistencia | «osciladores idénticos» pero la ecuación usa ω_i. | «osciladores con la misma dinámica base y frecuencias ω_i». | |
| M-06 | 02a:455 vs :473–483 | inconsistencia | La energía asume ω_i≡ω; la observación dice que ω_i≠0 rompe el gradiente. Compatibles, pero no dicho. | Añadir: «el marco rotante elimina ω común; la relevante es la heterogeneidad de ω_i». | |
| M-07 | 02a:139–141, 442–445 | inconsistencia | «La reducción es exacta para amplitud fija»: la fase con R_i=√a no es solución de la dinámica completa. Exacta solo con amplitudes congeladas (verificado). | Precisar «con amplitudes fijas en √a…». | |
| M-08 | 02a:515–527 | inconsistencia | La energía con ½Σs_i² no es la de Hopfield general (falta el término ∫ρ⁻¹). | Escribir la forma general y decir que ½Σs² es el caso particular. Verificar la cita. | |
| M-09 | 02a:661–669 | error | «Cada condición inicial conduce a un mínimo local»: la dinámica converge a un punto crítico; solo los mínimos son atractores. | «converge a un punto crítico; para casi toda condición inicial ese punto es un mínimo». | |
| M-10 | 02a:101–116 | gap | Demostración de la proposición de criterio espectral con lagunas: remite a la fórmula lineal sin el teorema de linealización de Lyapunov; (c) sin prueba. | Citar el teorema de linealización (khalil2002) y añadir un ejemplo para (c), verificado antes. | |
| M-11 | 02a:132–135 | mejora | «los n−1 restantes tienen parte real negativa»: solo vale en el caso hiperbólico. | «…y, en el caso hiperbólico, …». | |
| M-12 | 02a:124–130 | mejora | La definición de ciclo límite no exige estabilidad de Lyapunov. | Opcional: añadir «orbitalmente estable». | |
| M-13 | 02a:248–254 | mejora | «El término constante se absorbe en las frecuencias»: depende del grado ponderado. | «ω_i ← ω_i + ε c Σ_j w_ij». | |
| M-14 | 02a:411–413 | mejora | K_c(α)=K_c(0)/cos α no se deriva ni tiene cita en ese punto. | Añadir \cite{sakaguchi1986}. | |
| M-15 | 02a:511–513 | mejora | «aparece como caso límite solo si…» sin prueba. | «…si una fuerza adicional confina las fases a {0,π}». | |
| M-16 | 02a:78, :86 | mejora | Labels fuera de su subsección. | Mover tras el \subsubsection. | |
| M-17 | 02a:592–596 | mejora | ℓ₂>0 iff conexo: vale solo con pesos positivos exactamente en las aristas. | Precisar. | |
| M-18 | 02a:527 | mejora | «formulado originalmente para redes tipo Hopfield \cite{scellier2017}»: demasiado específico. | Verificar la cita. | |
| M-19 | 02a:147–151 | error | (De E-19.) La definición de fase asintótica es circular. | «θ(x) es el θ₀ tal que lím‖φ_t(x)−γ(t+θ₀/ω)‖=0». | |

---

## 3. Equilibrium Propagation y metaheurísticas, caps. 2b y 2c (E)

Verificación: las derivaciones de EP (signos, factores) son correctas; se confirmaron numéricamente, con estimador simétrico y error O(β²). La implementación `general_ep.py:499–556` es consistente.

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| E-01 | 02c:41 | error | «5L_max−1 unidades de cruce» mal contado. El total es 5L_max. | «$5L_{\max}$ unidades de cruce en total». | |
| E-02 | 02c:27 | error | D=diag(Σ_j\|K_ij\|) «equivale a la hessiana con cosenos iguales a uno»: exige suma con signo. | «$\tilde H=D-\mathbf K+G$, con $D=\mathrm{diag}(\sum_j K_{ij})$». | |
| E-03 | 02c:22 | gap | Con pesos entrenados ν₁(H̃) puede ser ≤0; J queda indefinido. | «Si ν₁(H̃(a))≤0, la arquitectura se descalifica con J=+∞». | |
| E-04 | 02c:41 vs :33 | inconsistencia | «la mejor aptitud no decrece» no vale al promover entre fidelidades (02c:33 dice que no son comparables). | Restringir la garantía a una misma fidelidad. | |
| E-05 | 02b:75–76 | gap | La IFT da una rama local; «permanece en la cuenca de s⁰» no se deduce. | Decir que es hipótesis (limitación 2). | |
| E-06 | 02b:123–135 | gap | Falta justificar la igualdad de derivadas cruzadas (Schwarz; Φ de clase C²). | Añadir el argumento. | |
| E-07 | 02b:349 | inconsistencia | «No se implementó» la versión continua; existe `relax_continuous` (general_ep.py:394) con tests. | «Existe como código de verificación; ningún resultado la usa». | |
| E-08 | 02b:259–262 | mejora | Falta la derivada mixta de E en la integral de la regla continua. | Escribir ∫∂_s∂_λE(s(t))·ṡ(t)dt. | |
| E-09 | 02b:197 | mejora | «equivale al cuadrado de la distancia geodésica»: salvo factor ½. | «salvo el factor ½». | |
| E-10 | 02b:146–147, 157–158 | mejora | Los O(β) y O(β²) requieren regularidad de β↦∂E/∂λ(s^β) (C², C³). | Enunciarlo. | |
| E-11 | 02b:285–289 | inconsistencia | La limitación 4 habla de la regla de un lado; los experimentos usan la simétrica. | Aclarar que la simétrica tiene sesgo O(β²) y divide por β. | |
| E-12 | 02b:352–354 | mejora | «EP y BP calculan el mismo gradiente» omite relajaciones completas. | Añadir «y con relajaciones completas». | |
| E-13 | 02b:297–301 | mejora | Condiciones de convergencia local sin cita. | Citar o reescribir como observación propia. | |
| E-14 | 02b:71–73 | mejora | Se puede justificar en una línea: dC/dβ = −∇Cᵀ H⁻¹ ∇C ≤ 0. | Añadir la frase. | |
| E-15 | tabla_simbolos:37–38 | mejora | Faltan símbolos usados en 02b y 02c (μ₁–μ₃, A(a), T_rel, H̃, L_max, n_h,max, ρ₀, p_c, p_m, G_max, G_est, s^{±β}, θ^{±β}). | Añadir filas. | |
| E-16 | 02c:33 | mejora | Con pesos y sesgos nominales, G≥1 y H̃≻0 siempre: el filtro nunca rechaza. | «el filtro se reduce a factibilidad topológica». | |
| E-17 | 02c:33; referencias.bib | mejora | `jamieson2016hyperband` corresponde a la eliminación sucesiva (Jamieson y Talwalkar 2016); Hyperband es Li et al. 2017. | Citar la fuente correcta. | |
| E-18 | 02c:27 vs ap_parametros:78, 99, 393 | mejora | μ₁ no es un valor único (0,05/|E_max| en MNIST-5, 0,01 en búsquedas menores). | «μ₁ varía entre búsquedas (apéndice~\ref{ap:parametros})». | |

---

## 4. Simulación y materiales, caps. 3a y 3b (S)

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| S-01 | 03b:64 | error | Van der Pol: x₀² = 3g₁/g₃ es incorrecto. La derivación da x₀² = g₁/(3g₃). | Corregir la fórmula. | |
| S-02 | 03b:81 | error | K_ij = μ_ij √λ: el factor √λ se cancela; K_ij = μ_ij. El término μ sin α se omite sin aclarar. | «K_ij=μ_ij» y decir que el desplazamiento Σ_j K_ij sin α se absorbe en ω_i. | |
| S-03 | 03b:10, :114 | error | «siete familias»; la tabla tab:c8-familias tiene nueve. | «nueve familias». | |
| S-04 | 03b:108, :110, :114; 01c:28 | error | Montaje físico de XOR presentado como construido en el IFIS y con mediciones. Es pendiente (ver R-01). | Reescribir en futuro o condicional. Ver decisión R-01. | |
| S-05 | 03a:119 vs tab:c6-hiperparametros (03a:250–253) | inconsistencia | «desvío entre 0,4 y 0,9»; la tabla da s = 0,9; 0,7; 0,5; 0,5. | «entre 0,5 y 0,9». | |
| S-06 | 03a:218 vs :244, :292, :330 | inconsistencia | La jerárquica usa minilotes de 200 (notebook), pero la leyenda dice «lote completo». | Añadir la excepción en la leyenda y en el texto; añadir fila de jerárquica en la tabla de hiperparámetros. | |
| S-07 | 03a:224 | inconsistencia | «cinco semillas» vs `booleanas_mas_semillas_resultados.json` con 30. | Indicar qué corrida alimenta cada cifra. | |
| S-08 | 03a:9 vs :280 | inconsistencia | Solo las ablaciones se apartan de ω=0, pero también los entrenamientos con dispersión de frecuencias. | Añadir a la frase de 03a:9. | |
| S-09 | 03a:469 | inconsistencia | «169 pruebas»; pytest da 206. | Poner la cifra exacta (ver C1-02). | |
| S-10 | 03a:240 | mejora | «dos órdenes de magnitud» para η=0,02 vs 1,2: cociente 60. | «unas sesenta veces menor». | |
| S-11 | 03a:437–438, :448, :455 | trazabilidad | Repetición parcial (CasADi 4,0 y 3,6 s; RK45 2,1 y 12,9 s), paso que crece de 0,05 a 1,4 y configuración t∈[0,10] con 50 instantes: sin entrada en benchmarks/results. | Guardar las corridas en el JSON o citar el script. | |
| S-12 | 03b:98; tabla_simbolos:21; 03a:475 | inconsistencia | K_c usado para el umbral de dos osciladores (|Δω|/2) y para el acoplamiento crítico de campo medio. μ_ij no está en la tabla. | Renombrar el de dos osciladores (K_{c,2}); usar \ref{eq:c5-kc}; agregar μ_ij. | |
| S-13 | 03b:34 | mejora | «por debajo de unos 4 K para niobio»: la T_c del niobio es 9,2 K; 4 K es el helio líquido. | «por debajo de la T_c del niobio (9,2 K), en la práctica unos 4 K con helio líquido». | |
| S-14 | 03a:9, :330 | mejora | Ya cubierto por S-08. | — | |
| S-15 | 03a; notebooks | mejora | Iris simulado tiene dos cifras: LC 0,84 (n=38) y RLC 0,868. 03b:108 no da cifras. | Indicar notebook y modelo al citar. | |

---

## 5. Resultados y discusión, caps. 4a a 4d (R)

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| R-01 | 04b:7, :64, :116; 04c:1; 04d:14, :117 (y 00_resumen, 01c:28, 42, 52) | error | Montaje físico de XOR en el IFIS presentado como construido, con 04b.4 como plantilla de [pendiente] y 04d diciendo que no se midió nada. Nombra instituciones reales como participantes. | Reescribir en futuro o condicional en todos los capítulos; dejar 04b.4 como plan. **Es la decisión prioritaria.** | |
| R-02 | 04d:29 vs 04a:304 | error | Tasa media de booleanas: 04d da 0,425–0,713 (5 semillas); 04a da 0,377–0,748 (30 semillas, JSON). | Usar 30 semillas y citar la fuente. | |
| R-03 | 04a:344–349, 332 | error | Iris sin restricción, semilla 2: 0,867 no reproducido por el cuaderno (0,800). La media 0,66 usa ese valor. | Reproducir la columna o rotular como «primer análisis, no reproducido». | |
| R-04 | 04d:77 vs 04a:216–218 | error | 04d dice que la búsqueda por capas solo se ejecutó como comprobación; 04a reporta una corrida sobre MNIST-5. | Corregir la frase de 04d. | |
| R-05 | 04a:122 | error | 0,880−0,747 = 0,133, no 0,14. | «0,13». | |
| R-06 | 04a:421 | inconsistencia | Sakaguchi n_h=3: la media va de 0,767 a 0,783 (α=0,2), no «0,68–0,73». | Dar el rango correcto y la tendencia de la fracción de semillas perfectas. | |
| R-07 | 04a:320 | inconsistencia | Valores 0,330/0,430 y reejecución 0,580/0,730 no trazados en los cuadernos (0,575/0,595 y 0,735 con bloque). | Citar la fuente o retirar. (Coincide con A-27 del apéndice.) | |
| R-08 | 04a:145, 171–179; 04d:51 | inconsistencia | MNIST-10 con η=1,2: 0,269/0,265 no aparecen en los cuadernos (0,268/0,260 con η=0,02). | Guardar la salida y citarla. | |
| R-09 | 04a:96; 04d:14 | inconsistencia | Semiancho de 0,16 en Iris sin decir que es el peor caso (p=0,5); con p=0,921 es ≈0,085. | Decir «peor caso» o dar ambos. Unificar en MNIST-5 (0,057) y MNIST-10 (0,04). | |
| R-10 | 04a:218 | inconsistencia | «una cuarta parte de la densidad»: 10,3 % vs 33,3 % es un tercio. | «un tercio (10,3 % frente a 33,3 %)». | |
| R-11 | 04d:93 | inconsistencia | «dos órdenes de magnitud» de η: cociente 75. | «casi dos órdenes» o «más de setenta veces». | |
| R-12 | 04d:93 | inconsistencia | Booleanas «cinco» semillas; el JSON usa 30. | «treinta semillas, con una corrida preliminar de cinco». | |
| R-13 | 04d:62, :66 | inconsistencia | β entre 0,3 y 0,4 no coincide con booleanas (η=0,7, β=0,25); faltan η, β y épocas por problema. | Tabla de recetas por problema trazada a su archivo. | |
| R-14 | 04d:108 | inconsistencia | «redes de una capa oculta» contradice la jerárquica (dos etapas) y la búsqueda por capas (L_max=2). | «una o dos capas ocultas». | |
| R-15 | 04b:106 vs notebooks/sustrato_lc_xor_iris.ipynb | inconsistencia | 04b da Iris en circuito «3/3». El cuaderno LC da 0,842 en prueba (38 muestras), concordancia 0,816, y XOR con tolerancia 0,0. Resultados negativos omitidos. | Informar las cifras del cuaderno o aclarar la relación entre sustratos. | |
| R-16 | 04b:111 | inconsistencia | MNIST-5 «software 0,717» no aparece en cuadernos ni JSON (0,747 / 0,737). | Identificar la corrida o usar 0,747 / 0,737. | |
| R-17 | 04b:79 | inconsistencia | «criterio de arranque con amplitud casi nula» no se describe en 04a ni en los cuadernos. | Remitir a la metodología y verificar. | |
| R-18 | 04b:19 | mejora | «factor cinco» en Δω: 294,4/62,3 = 4,7. | «casi cinco (4,7)». | |
| R-19 | 04b:116 | mejora | «250 Ω con 2 V, 8 mA»: aritmética correcta, pero una resistencia individual no baja de 333 Ω. Es una impedancia equivalente. | Decir qué es y citar el archivo de `docs/spice`. | |
| R-20 | 04b:111 | mejora | «coincidiendo… en todos los casos salvo uno» con 4 de 5. | Aclarar el desacuerdo. | |
| R-21 | 04a:371; 04d:117 | mejora | «Las dieciséis con exactitud perfecta» sin decir que es la mejor semilla. | Especificar el criterio. | |
| R-22 | 04a:186 | mejora | Conjunto admisible de 1050 aristas (MNIST-5) y 890 por capas: no se explica el conteo (600+100+150 = 850 más laterales). | Definir el conjunto con la fórmula. | |
| R-23 | 04d:95 | trazabilidad | «2,1 s a 12,9 s a N=100»: el JSON da 2,17 s para RK45 y ningún backend da 12,9 s. | Citar la repetición o corregir. | |
| R-24 | 04a:211; 04d:77 | trazabilidad | «12 a 13 horas» por corrida y «18 minutos» de auditoría: sin logs. | Citar el log. | |
| R-25 | 04a:70–96, 245–254, 361 | trazabilidad | Protocolos y cifras sin salida: 2 de 12 semillas, 8 semillas del perceptrón, 0,904 y 0,725 de tolerancia de fase, equilibrios de esquina 1e-10 y 2,2e-3. | Guardar salidas o citar el script. | |
| R-26 | 04b:19–116 | trazabilidad | Tablas del circuito (Kc, XOR en ngspice, AND/OR, Iris, MNIST-5, tiempos) con scripts pero sin salida guardada. | Guardar salidas de measure_kc, measure_settling y ngspice en `benchmarks/results/`. | |
| R-27 | 04a:96, :209; 04d:14 | mejora | Semianchos correctos como peor caso. Ver R-09. | — | |
| R-28 | 04a:52; 04d:95 | mejora | Energía decreciente: consistente con el cuaderno. Sin hallazgo. | — | |

---

## 6. Apéndice A, demostraciones y deducciones (A)

Veredictos por demostración: gradiente de EP en R^n (verificada completa, con laguna de existencia); gradiente en el toro (verificada); lema de persistencia (con laguna, A-02); hipótesis (A2) (incorrecta, A-01); fase reducida y adjunta (con laguna, A-03); promediado (verificada); primer armónico (incorrecta en su justificación, A-04); Stuart-Landau → Sakaguchi (álgebra verificada, magnitud incorrecta, A-05); función maestra (verificada); invariancia bajo corrimiento (teorema correcto; derivación de H·1=0 incorrecta, A-06); imposibilidad XOR (verificada bajo hipótesis); EP en tiempo continuo (identidades verificadas; condiciones de validez incorrectas, A-11); relación con la implementación (verificada).

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| A-01 | AD:110–112 | error | (A2) «sin sesgo» incumple por la simetría de fase global. Falso con entradas fijas (contraejemplo verificado con sympy). | Separar el caso sin sesgo y todos los nodos libres de la red con entradas fijas. | |
| A-02 | AD:114–134 | inconsistencia | El lema afirma positividad en θ^β con β₀=μ₀/κ; la prueba solo da «β pequeño» en θ⁰. Usa (A2) para todo λ aunque solo vale en λ₀. | Separar (i) θ⁰(λ) y (ii) β₁(λ) con cota de Taylor. | |
| A-03 | AD:182–186 | gap | «Derivando Z(θ(t))·dx(t)=cte» asume lo que se quiere probar (razonamiento circular). | Derivar en x: ∇θ(φ_t(x))·Dφ_t(x)=∇θ(x). | |
| A-04 | AD:219–226 | error | (a) La truncación del primer armónico no es consecuencia: el promediado de O(ε) contiene todos los armónicos. (b) «B₁=0 equivale a impar» falso: impar ⇔ B_m=0 para todo m. | Reescribir citando la justificación del cuerpo (02a:253–258). | |
| A-05 | AD:256–258 | error | Desplazamiento de amplitud: el absoluto es O(μ/√a), no O(μ/a). | R_i=√a+O(μ/√a), R_j/R_i=1+O(μ/a). | |
| A-06 | AD:342–345 | error | «Derivando dos veces se obtiene H·1=0»: dos derivadas en c dan solo un escalar. H·1=0 sí vale (derivar grad E·1=0 respecto de θ). | Corregir la derivación. | |
| A-07 | AD:352–353 | mejora | «c=π es el único que preserva {0,π}^n»: también c=0. | «el único corrimiento no trivial que envía cada bit a su complemento». | |
| A-08 | AD:378–379 vs 03a:186 | inconsistencia | El apéndice condiciona «sin ocultas» a equilibrio único; el cuerpo dice que se cumple siempre. El cuerpo tiene razón: E_k=−|S_k|cos(θ_k−arg S_k). | Sustituir por esta prueba (con salvedad de |S_k|=0 y de sesgos). | |
| A-09 | AD:387–388 vs 03a:188–189 | inconsistencia | El cuerpo dice que la lectura diferencial «resuelve XOR»; el apéndice solo dice que es invariante. | «es invariante; no se demostró que resuelva XOR». | |
| A-10 | AD:421–422 | gap | «La fase libre converge a θ⁰ (LaSalle)»: LaSalle da un punto crítico; θ⁰ requiere equilibrios aislados. | Decirlo así. | |
| A-11 | AD:477–497; 02b:349 | error | (a) Como E es afín en (K,b), el término extra es nulo y la telescopia es exacta sin separación de escalas. (b) η/β y ν₁ tienen dimensiones distintas. (c) Tikhonov no aplica directamente. (d) ε reutiliza un símbolo ya usado. | Reemplazar por la identidad exacta y la condición real; corregir 02b:349. | |
| A-12 | AD:77–83 | gap | Existencia de θ⁰ y θ^β heurística. | Marcar como comentario o agregar prueba. | |
| A-13 | AD:306–309 | mejora | «si y solo si» en exponentes de Lyapunov vale solo con exponentes regulares. | «si» o «equivale a». | |
| A-14 | AD:421–427 | mejora | «lo que desaparece es la detención completa»: vaga. | Decir que la diferencia no se anula. | |
| A-15 | tabla_simbolos:18, 23, 26, 38; AD:3–14, 367–375, 490; 03b:71 | inconsistencia | D (grados vs decodificación), λ (ganancia RLC vs bifurcación SL vs genérico), ε (acoplamiento vs η/β). Faltan a, μ, σ, h, R, z, Λ(κ), δx. | Renombrar Dec, usar a para SL, cambiar ε en AD:490, completar la tabla. | |
| A-16 | AP:415 | error | nsga2_xor_check.py corrido «con FAST»; el script usa STANDARD (línea 31). | Corregir o volver a correr con FAST. | |
| A-17 | AP:422, 430 vs 04a:108 | inconsistencia | Columna «Prueba (auditoría)» 30 comp.: 0,737; el cuerpo da 0,747 para la auditoría y 0,737 para la reejecución. | Alinear la columna y el encabezado. | |
| A-18 | AP:422 | trazabilidad | La leyenda omite η=1,2, β=0,3, relajaciones T=8/4 con 30/15 pasos. | Agregarlo. | |
| A-19 | AP:16; pareto_densidad_exactitud.py:84 | inconsistencia | Iris normaliza min-max con las 150 muestras antes de partir; MNIST ajusta solo en entrenamiento. | Unificar o justificar la excepción en apéndice y cuerpo. | |
| A-20 | AP:147–161; solver_benchmark.py:62–77 | inconsistencia | El apéndice dice «campo dividido por N»; el script usa K sin 1/N salvo la RHS numpy. N=2000 resuelve otra EDO. El JSON no guarda la convención. | Guardar convención y hash en el JSON; nota en la tabla; o repetir la corrida. | |
| A-21 | AP:86–88 | trazabilidad | La Corrida 1 (FAST, 350 evaluaciones) no tiene script ni configuración en el repo. Las corridas 2 y 3 sí están verificadas. | Agregar el script o indicar la versión. | |
| A-22 | AP:415 | trazabilidad | Frente NSGA-II (4 aristas/0,594; 5/0,750; 9/0,766) sin salida guardada. | Guardar el log. | |
| A-23 | AP:55–68, 304–349, 393–433 | trazabilidad | Varias tablas (validaciones, PCA, XOR por semilla, robustez, pareto, MNIST) sin JSON ni log. | Guardar salidas y citar archivo en cada leyenda. | |
| A-24 | AP:1; 131; 99 | mejora | «con el lote completo» como regla general, pero jerárquica y memético usan minilotes de 200. | Repetir al lado de cada minilote. | |
| A-25 | AP:15 | mejora | «Semilla de partición 0» para XOR no identifica el generador (rng(0) + permutation). | Decirlo. | |
| A-26 | AP:185–198 | mejora | Desvíos de dispersión son np.std con ddof=0. | Indicar «desvío poblacional». | |
| A-27 | 04a:89 vs AP:332–349 | inconsistencia | «EP resolvió XOR» con 4 ocultas y sin conexión: solo 3 de 8 semillas llegan a 1,00. | «3 de 8 semillas». | |

---

## 7. Consistencia global y bibliografía (G)

Verificado sin hallazgos: referencias (0 indefinidas, 0 duplicadas), 13 figuras existentes y ninguna huérfana, convención de acoplamiento (sin 1/N en la forma general; signo −α uniforme), formato de porcentajes y miles.

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta | Decisión |
|---|---|---|---|---|---|
| G-01 | 00_resumen:1 (ES) y :10 (EN) | alta | Placeholders «[dato pendiente]» y «[figure pending]» en el resumen. | Completar con la cifra de la búsqueda y la figura, o retirar. Sincronizar ES y EN. | |
| G-02 | 04a:108, :110; ap_parametros:430–433; 04d:47 | alta | MNIST-5 sin convención única: cuaderno, reejecución y auditoría. Apéndice: entrenamiento 0,740 (30) y 0,848 (100); prueba 0,857 (100). | Definir una convención y alinear texto, tablas, apéndice y resumen. | |
| G-03 | 04a:201, :207, :209; 04d:71 | alta | Red completa de topología con tres valores: 0,737, 0,74 y 0,747. | Un único valor, con la partición corregida. | |
| G-04 | 04d:12 vs 04a:136, 04d:47, 05:16 | media | Rango «entre 0,737 y 0,880» usa 0,880 de otra corrida, mientras el resto usa 0,857. | Usar 0,737–0,857 o aclarar. | |
| G-05 | 02b:71, :336; 04a:80, :115; 03b:56–64; 04b:12 | media | C sobrecargada: costo y capacitancia C_i. | Renombrar costo como 𝒞 (en la tabla y en 02b, 04a, 03a). | |
| G-06 | tabla:18, :27; 02a:594; 03b:59; 04b:12; 02c:41 | media | L sobrecargada: laplaciano, pérdida, inductancia y longitud de genotipo. | Cambiar inductancia a L_i y longitud a L_max^gen. | |
| G-07 | tabla:12, :28; 02a:173, 204, 542 | media | F sobrecargada: conjunto de nodos, campo vectorial y energía perturbada. | Campo vectorial como f(x). | |
| G-08 | tabla:33; 03a:277; 02a:204–210 | media | P sobrecargada: número de parámetros y función de interacción. | Función de interacción como G(x_i,x_j). | |
| G-09 | tabla:38; 03b:71–81; 03a:414; 02b | media | λ con tres significados. | Parámetro de bifurcación como Λ. | |
| G-10 | tabla:36; 02a:225–226; ap_deducciones:184–185; 04a:268 | media | γ con tres significados (amortiguación, órbita, trayectoria). | Órbita como ζ(t). | |
| G-11 | tabla:23; 02a:173–187, 204; 03a:464; 03b:61–69 | media | ε con cuatro usos; en 03a:464 es tolerancia del integrador. | Usar Δt o tol en 03a:464 y declarar los usos vigentes. | |
| G-12 | tabla:31; 02a:173–177; 03b:56–61 | media | x es entrada de muestra y variable de estado. | Entrada como u. | |
| G-13 | tabla:29; 03a:240; ap_deducciones:292 | media | η como tasa de aprendizaje y coordenada modal η_m. | Coordenada modal como q_m. | |
| G-14 | 02a:202–231, 279, 377, 434, 519–522; 02c:22; ap_deducciones:248–289 | media | μ, σ, W_ij, w_ij usados sin definir en la tabla; w_ij duplica K_ij. | Agregar a la tabla; unificar w_ij con K_ij. | |
| G-15 | 02a:260, 435; 02c:22–27 | baja | a como amplitud y como vector de arquitectura. | Vector de arquitectura como g. | |
| G-16 | 02a:519–523; ap_parametros:87 | baja | ρ como activación y como densidad ρ₀. | Densidad como p₀. | |
| G-17 | varios | baja | Símbolos sin definir: δ, T_rel, H̃, A(a), v_k, u(0), c_k, A_m, B_m, Φ, G, R_F, R_A, R_B, R_c, G_c, g₁, g₃, x₀, V_i, I_i, Δω_i, w(t). | Agregar filas o definir en el texto. | |
| G-18 | tabla:24; main.tex:61, :68 | baja | E_XY sin uso en el cuerpo; macros \N y \ext sin uso. | Eliminar o usar. | |
| G-19 | tabla:16; 03b:81 | baja | α como desfase global y por arista. | α_ij en 03b:81. | |
| G-20 | 02a:377–378, :412; tabla:21; 03b:98; 03a:475, :478, :501; 05:14 | media | Subíndice c de K_c en tres formas. | Unificar a K_{\mathrm{c}}. | |
| G-21 | 04a:89, :304; 04d:12, :45; 05:16; 04a:108, :134, :110, :136 | baja | Formato de cifras no uniforme (1 / 1,00 / 1,000; 77,00 % / 77,0; 0,26 / 0,260). | Fijar decimales por magnitud. | |
| G-22 | 04d:71 | baja | «un tercio de las 1050» aristas, pero 338 son 32,2 %. | «32,2 %». | |
| G-23 | 05:16 | baja | «dos de doce» con exactitud completa de entrenamiento: no encontrado en 04a. | Verificar y citar. | |
| G-24 | referencias.bib: wang2021, schaub2012, csaba2015, todri2018, ramos2025 | media | Entradas que las notas dicen eliminadas, no verificables o fuera de tema. | Eliminar del .bib. | |
| G-25 | referencias.bib | media | 40 claves sin citar en ningún capítulo (ver Tabla 4). | Eliminar o citar. | |
| G-26 | referencias.bib: joglekar2009, mirollo1990, stern2021, dillavou2022 | media | Verificadas en notas pero sin citar. | Citar donde corresponda o eliminar. | |
| G-27 | ap_adicional:30; 01b:43 | media | yi2018 cita neuronas VO2, no acoplamiento. | Quitar yi2018 de esa frase. | |
| G-28 | 01b:12 | media | Kuramoto citado solo a kuramoto1984; kuramoto1975 sin citar. | Citar ambos. | |
| G-29 | 01b:30 | baja | «hebbiano» sin cita; hebb1949 sin citar. | Citar hebb1949. | |
| G-30 | bib_alias.txt; bib_dudosas.txt; bib_pendientes/05 | baja | Archivos auxiliares desactualizados; claves inexistentes (andersson2019casadi, virtanen2020scipy, kidger2021diffrax). | Eliminar bib_alias.txt; actualizar notas. | |
| G-31 | ap_adicional:21, 23, 25 vs 01b:30, 36, 38 | media | Duplicación de texto entre apéndice C y cuerpo. | Fusionar según la poda. Actualizar punteros. | |
| G-32 | etiquetas | baja | 203 de 398 labels sin \ref. Tablas de apéndice sin referencia desde el cuerpo. | Agregar \ref o quitar labels. | |
| G-33 | capitulos/*.tex, main.tex | baja | Prefijos de etiqueta no coinciden con la numeración; prefijo cap: en secciones. | Renombrar en bloque o documentar. | |
| G-34 | 02c:39 | baja | «descrito más arriba en esta sección»: metatexto. | Quitar. | |

### 7.1. Bibliografía: entradas sin citar (Tabla 4 del informe)

- **Eliminar:** wang2021, schaub2012, csaba2015, todri2018, ramos2025 (G-24); alpaydin1998, cover1965, laborieuxzenke2022, lasalle1976, rudin1976, nesterov2018, borkar2008, chung1997, doylesnell1984, lee2016, epstein1998, lecun2015, rumelhart1986.
- **Metaheurísticas** (02c solo cita goldberg1989): eliminar salvo que se cite una por técnica: talbi2009metaheuristics, glover1997tabu, moscato1989memetic, stornprice1997, kirkpatrick1983, kennedyeberhart1995, deb2001moo, jinsurvey2011, baker2017acc, pham2018enas, kiss2007.
- **Citar en el punto indicado o eliminar:** joglekar2009 (03b:36), mirollo1990 (02a), stern2021 y dillavou2022 (01b:36), nikonov2015 (01b:21), hebb1949 (01b:30), kuramoto1975 (01b:12), brown2004 (02a:169), winfree1967, strogatz1994, ajalloeian2020 (04a:70).

### 7.2. Poda del apéndice C (Tabla 6 del informe)

| Clave | Decisión | Justificación breve |
|---|---|---|
| izhikevich2007 | fusionar con 02a:196 | Una sola cita basta. |
| ashwin2016 | eliminar | Quimeras y extensiones no se usan. |
| mcmahon2016 | fusionar con 01b:43 | Ya citada en el cuerpo. |
| inagaki2016 | fusionar con 01b:43 | Ya citada en el cuerpo. |
| torrejon2017 | conservar | Pilar de la brecha en 01b:23. |
| romera2018 | conservar | Igual que torrejon2017. |
| shukla2014 | conservar | Citada en el cuerpo para VO2. |
| yi2018 | eliminar | La obra no muestra el acoplamiento que la frase atribuye (G-27). |
| raychowdhury2019 | eliminar | Revisión genérica; repite a todrisanial2024. |
| almeida1987 | conservar | Origen de la retropropagación extendida. |
| pineda1987 | conservar | Igual que almeida1987. |
| movellan1991 | conservar | Origen de la regla contrastiva en 01b:30. |
| xieseung2003 | conservar | Equivalencia usada en 01b:30. |
| bengiofischer2015 | eliminar | Matiz que el cuerpo no usa. |
| kendall2020 | fusionar con 01b:36 | Misma afirmación repetida. |
| lillicrap2016 | conservar | Citada en varios puntos del cuerpo. |
| csaba2020 | conservar | Revisión de referencia del cuerpo. |
| grollier2020 | conservar | Fundamenta la brecha de dispositivo. |
| wiesenfeld1996 | eliminar | El argumento no usa el caso Josephson. |
| matheny2019 | eliminar | «Estados colectivos» no se usa. |
| chua1971 | conservar | Origen del memristor en 01b:43. |
| strukov2008 | conservar | Citada en 03b. |
| ignatov2015 | eliminar | Neurona memristiva sin relación con la clasificación. |

Conteo: conservar 12, fusionar 4, eliminar 7.

---

## 8. Conteo de hallazgos

| Bloque | Total | Errores | Gaps / trazabilidad |
|---|---|---|---|
| 1. Resumen, intro, conclusiones (C1) | 14 | 5 | 1 |
| 2. Modelos de osciladores (M) | 19 | 3 | 1 |
| 3. EP y metaheurísticas (E) | 18 | 3 | 3 |
| 4. Simulación y materiales (S) | 15 | 4 | 1 |
| 5. Resultados y discusión (R) | 28 | 4 | 4 |
| 6. Apéndice A (A) | 27 | 3 | 2 |
| 7. Global y bibliografía (G) | 34 | — (1 alta en 3 casos) | — |

Los IDs M-19 (E-19 de la auditoría) y las dos duplicaciones entre informes se consolidaron en su bloque de origen.
