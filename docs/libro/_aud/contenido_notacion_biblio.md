# Auditoría de contenido: notación, referencias cruzadas, bibliografía, marcadores

Alcance: `docs/libro/` (main.tex, tabla_simbolos.tex, capitulos/*.tex, anexos/*.tex, referencias.bib). Solo lectura: no se editó ningún archivo del libro. Compilación hecha en una copia (pdflatex + bibtex + pdflatex x2): 131 páginas, 0 advertencias de LaTeX, 0 referencias o citas indefinidas, 0 overfull/underfull, 0 advertencias de BibTeX; 65 claves en el .bib, 65 citadas, 0 faltantes.

Convención de líneas: `archivo:línea` sobre los fuentes actuales (abreviaturas: 02a = 02a_modelos_osciladores, 02b = 02b_equilibrium_propagation, 02c = 02c_metaheuristicas, 03a = 03a_simulacion, 03b = 03b_materiales_sistema_elegido, 04a = 04a_software, 04b = 04b_hardware, ap_ded = anexos/ap_deducciones, ap_par = anexos/ap_parametros, ap_exp = anexos/ap_experimentos). Severidad: Alta = ambigüedad o error que un lector/jurado puede notar; Media = inconsistencia real con impacto local; Baja = pulido.

---

## 1. Notación

### 1.1 Símbolos sobrecargados o inconsistentes con las decisiones vigentes

| ID | Ubicación | Sev. | Hallazgo | Corrección exacta |
|---|---|---|---|---|
| N1-01 | 02a:83-90; ap_ded:335-340; ap_par:157; 04a:354 | Alta | ξ tiene tres significados, no dos: (a) 02a:83-90 desviación del equilibrio en la linealización (`\dot\xi=-H\xi`, `\xi(t)=\sum c_k v_k e^{-\nu_k t}`); (b) ap_ded:335-340 perturbación transversal `u_i=s+\xi_i` de la función maestra de estabilidad (ahí ya se usa además `\delta u_m`); (c) ap_par:157 desajuste de fase de entrada (el de la tabla). Además 04a:354 llama `\delta_i` al mismo desajuste de entrada que ap_par:157 llama `\xi_i`. | 02a:83-90: `\xi`->`\delta\bs` (y `c_k`->`c_k` sin cambio; es local). ap_ded:335-340: `\xi_i`->`\delta u_i` (la tabla ya define `\delta u`, `\delta u_m`; reescribir `\delta u_i=\sum_m\delta u_m(v_m)_i` renombrando la amplitud modal a `\delta\hat u_m`, o dejar `\delta u_m` y usar `\delta u_i` solo en la ecuación 337). 04a:354 (y el caption/texto de fig:c7-fase-entrada): `\delta_i`->`\xi_i`. Dejar `\xi_i` solo para el desajuste de entrada. |
| N1-02 | 02a:12; ap_ded:250-254; 04a:249-300; tabla (ω_ref, ω, bar ω) | Alta | Tres usos de la frecuencia sin distinguir: (a) `\omega` escalar `=2\pi/T_p` del ciclo límite genérico (02a:12) y frecuencia de referencia del marco rotante en `\Delta_i=(\omega_i-\omega)/\varepsilon` (ap_ded:250); la tabla llama a eso `\omega_{\mathrm{ref}}` pero no lista `\omega` escalar; (b) `\boldsymbol\omega` / `\omega` sin negrita para el vector (04a:249 "entrenaron con `\omega=0`", 02b y ap_ded `(\blambda,\omega)`); (c) 04a:253-300 y tablas tab:c7-omega-reentreno/otras/iris usan `\omega_{\mathrm{ref}}` para "desplazamiento común" de las frecuencias del modelo de fase (valores 0,2 y 0,5 en unidades del modelo), mientras que en 03b y ap_ded `\omega_{\mathrm{ref}}=2\pi/T_p` del tanque RLC. | Tabla: agregar fila "`\omega`: frecuencia escalar del ciclo límite `2\pi/T_p`, y frecuencia del marco rotante" (o sustituir `\omega` por `\omega_{\mathrm{ref}}` en 02a:12 y ap_ded:250-254 y borrar la ambigüedad). 04a:253-300 (líneas 253, 264-268, 273-284, 290-294): `\omega_{\mathrm{ref}}`->`\bar\omega` (ya está en la tabla como media; con dispersión `\sigma_\omega` alrededor es exactamente la media). Escribir `\boldsymbol\omega=\mathbf 0` donde se habla del vector (04a:249, 04a:325). |
| N1-03 | 02c:40,43,65; ap_par:140 | Alta | Decisión vigente: `p*` es el punto ideal. 02c:40, 43 y 65 escriben `\mathbf{z}^{*}` y `z^{*}_m`, y ap_par:140 mezcla `\mathbf{p}^{\ast}` en el argumento de `g^{\mathrm{tch}}` con `z^{\ast}_m` en la fórmula, en la misma oración. Además `\mathbf z` es el vector de decisión binario de la arquitectura (tabla), de modo que `\mathbf z^*` se lee como "decisión óptima". | 02c:40, 43, 65 y ap_par:140: `\mathbf{z}^{*}`->`\mathbf{p}^{\ast}` y `z^{*}_{m}`->`p^{\ast}_{m}`; usar la misma grafía `\ast` en todos. |
| N1-04 | ap_ded:128-144; tabla (μ, μ_0, β_0) | Media | `\mu_0=\nu_1(H_E)` (menor autovalor de la hessiana, solo en ap_ded:130-144) choca con `\mu` (tasa de referencia del sustrato RLC, ap_ded:554 y 03b) y con `\mu_{ij}`. Además el lema lem:weyl (ap_ded:126-140) no está referenciado en ningún lugar del libro y el propio texto (ap_ded:144) dice "el lema no se usa en la demostración del gradiente". | Opción preferida: eliminar el lema lem:weyl y el párrafo ap_ded:142-144, y quitar de la tabla las filas `\mu_0` y `\beta_0` (resuelve el choque y hornjohnson2013 queda sin uso). Alternativa: renombrar `\mu_0`->`\nu_{1}^{0}`. |
| N1-05 | ap_ded:554 | Media | Uso previo a la definición: "la constante `\mu` de normalización que se define al final" (el `\mu\coloneqq1/(2C_0R_U)` está en ap_ded:640). | Mover la definición de `\mu` a ap_ded:554 o escribir "`\mu=1/(2C_0R_U)` (se define en la ecuación ...)" con `\eqref`. |
| N1-06 | 03b:15, 03b:21; 04b:12 | Media | Capacitancia e inductancia sin subíndice: "`L=1\,\mathrm{mH}` y `C=25\,\mu\mathrm F`" (03b:15), "depende de `L,C`" (03b:21), "`L=1\,\mathrm{mH}`" (04b:12). Decisión vigente: `C_0` capacitancia común; la tabla y ap_par:183 usan `L_i`, `C_0`. `C` sin subíndice es el costo de EP y `L` el laplaciano. | 03b:15: `L=1\,\mathrm{mH}` y `C=25\,\mu\mathrm F` -> `L_{i}=1\,\mathrm{mH}` y `C_{0}=25\,\mu\mathrm F`. 03b:21: `L,C` -> `L_{i},C_{0}`. 04b:12: `L=` -> `L_{i}=`. |
| N1-07 | tabla (R_U); 03b:74; ap_par:189 (caption tab:c7-ap-ru) | Baja | Decisión vigente: `R_U` es "resistencia unitaria". La tabla, 03b:74 y el caption de ap_par:189 dicen "resistencia/constante de normalización". | Tabla: "Resistencia unitaria ($\Omega$); $K_{ij}=R_U/R_{ij}$ es adimensional". 03b:74: "La constante de normalización `R_U`" -> "La resistencia unitaria `R_U`". ap_par:189: "Constante de normalización `R_U`" -> "Resistencia unitaria `R_U`". |
| N1-08 | 03a:206-229 | Media | `B` (tamaño del conjunto de entrenamiento, `\{(x_n,y_n)\}_{n=1}^{B}`, `\frac1B\sum_{n=1}^B`) no está en la tabla, choca con `\mathbf B` (matriz del primer armónico) y con `\mathcal B(\Sigma)`, y duplica a `N_{\mathrm{tr}}`, que la tabla define como "número de casos de entrenamiento" (el descenso es de lote completo, 03a:251). | 03a:206, 208, 227, 229 (cinco apariciones): `B`->`N_{\mathrm{tr}}`. |
| N1-09 | 04a:549-556 y caption fig:c8-rlc-sakaguchi; 04d (1) | Baja | `n_h` (número de ocultos) no está en la tabla; la tabla usa `N_H`. | `n_h`->`N_{H}` en las 7 apariciones (04a:549, 551, 556, 04d). |
| N1-10 | 02a:600 | Baja | `G=(\mathcal V,\mathcal E)` nombra el grafo; `G` es en la tabla y en ap_ded:23-37 el campo `\partial F_\beta/\partial\bs`. | 02a:600: quitar el nombre: "Sea el grafo no dirigido de acoplamiento `(\mathcal V,\mathcal E)`". |
| N1-11 | 03a:66-72 | Baja | `\ell` es el índice de clase (`k=\ell`); en la tabla y en 02a:604-605, ap_ded:331-357 `\ell_k` son los autovalores del laplaciano. | 03a:66-72: `\ell`->`k^{\star}`. |
| N1-12 | 03a:21 | Baja | `f(x_1,x_2)=x_1\oplus x_2`; `f` es el campo vectorial (02a:27, tabla). | `f(x_1,x_2)`->`\mathrm{XOR}(x_1,x_2)`. |
| N1-13 | 02a:121 | Baja | `\mathcal V` es aquí un entorno abierto de `\Sigma` (con `\mathcal U_{\mathcal V}`); en la tabla y en 02a:545, `\mathcal V_I,\mathcal V_H,\mathcal V_O,\mathcal V_F` son conjuntos de nodos. | 02a:121: `\mathcal V`->`\mathcal U_{1}` y `\mathcal U_{\mathcal V}`->`\mathcal U_{2}`. |
| N1-14 | 04a:253-268; 02a:378-379; 04a:515-517; ap_par:159 | Media | La dispersión de frecuencias se escribe `\sigma` en 04a:253-268 (tablas del modelo de fase) y `\sigma_\omega` en 04a:510-517 y en la tabla; en 02a:378-379 `\sigma` es el desvío de la gaussiana de frecuencias; ap_par:159 `\sigma` es el desvío del ruido de fase (esto último sí es el `\sigma` de la tabla). | 04a:253, 267, 268 y tab:c7-omega-otras: `\sigma`->`\sigma_\omega`; 02a:378-379: `\sigma`->`\sigma_\omega`. Dejar `\sigma` sin subíndice solo para el ruido. |
| N1-15 | 04a:253 | Baja | `z_i\sim\mathcal N(0,1)` usa `z` (en la tabla `\mathbf z` es el vector de decisión de MOEA/D) y `\mathcal N(0,1)` (normal) no está en la tabla; `\mathcal N(k)` es la vecindad de MOEA/D y `\mathcal N_i` el segundo miembro del tanque. | 04a:253: `z_i`->`g_i`; añadir a la tabla "`\mathcal N(0,s^2)`: distribución normal", o evitarla escribiendo "gaussiana de media 0 y desvío 1". |
| N1-16 | ap_ded (12 líneas: 395, 572, 579, 581, 586, 587, 588, 601, 603, 614, 623, 627) | Baja | El número de Euler se escribe `e` (`e^{-\mathrm i\omega t}`, `e^{-\mathrm i\varphi_{ij}}`) mientras 02a y la tabla usan `\mathrm e`; la tabla define `e` como número de época (ap_par:5). | Sustituir `e^{` por `\mathrm{e}^{` en esas líneas. |
| N1-17 | 04a:515-517 | Baja | `\omega_0` (sin subíndice `i`), `\omega_h,\omega_o` no están en la tabla (tabla: `\omega_{0,i}`, `\omega_i`). En ap_ded:190-212 `(\blambda_0,\omega_0)` es un punto del espacio de parámetros: otro `\omega_0`. | 04a:515: `\omega_0`->`\omega_{0,i}`; `\omega_h,\omega_o`->`\omega_i` con `i\in\mathcal V_H\cup\mathcal V_O`. ap_ded:190-212: `\omega_0`->`\boldsymbol\omega_{\circ}`. |
| N1-18 | 03b:61-65, ap_ded:319, 627 | Baja | `\tilde\omega_i` (frecuencia natural efectiva) se usa en 03b (3 veces) y ap_ded (3) con dos fórmulas distintas (`\omega_i+c\sin\alpha` en ap_ded:319; `\omega_{0,i}-\omega_{\mathrm{ref}}+\sum_j\mu_{ij}\sin\alpha_{ij}` en 03b:62, ap_ded:627) y no está en la tabla. | Agregar a la tabla: "`\tilde\omega_i`: frecuencia natural efectiva tras absorber el término `\sin\alpha`", con las dos expresiones. |
| N1-19 | 02a:254 (hipótesis (T)); ap_ded (QE),(OM) | Baja | Los rótulos de hipótesis (T), (QE) y (OM) no figuran en el bloque "Hipótesis" de la tabla; (T) además se confunde con el horizonte `T`. | Tabla: añadir "(T): primer armónico; (QE),(OM): separación de escalas del análisis de estabilidad (apéndice A)". |
| N1-20 | tabla, entrada de `\btheta_H` | Baja | `\btheta_H` figura en la tabla pero no se usa en ninguna parte del libro (0 apariciones fuera de la tabla). | Quitar `\btheta_H` de la entrada "Fases de entrada, ocultas, de salida y libres" o dejarla solo como `\btheta_I,\btheta_O,\btheta_F`. |
| N1-21 | 03a:97; ap_ded:225; 04a:284 | Baja | Se usan `N_{\mathrm{par}}` (03a:97, número de parámetros) y `K_{\mathrm{tot}}` sin índice (04a:284) fuera de la tabla; `P` ya es la dimensión de `\blambda`. | `N_{\mathrm{par}}`->`P` (03a:97; el valor coincide con `|\mathcal E|+M_F`, 02a:578). 04a:284: `K_{\mathrm{tot}}`->`K_{\mathrm{tot},i}`. |
| N1-22 | 03a:251 | Baja | `\lVert\dot\lambda\rVert\ll\nu_1\lVert\lambda\rVert` con `\lambda` sin negrita (el vector es `\blambda`). | `\lambda`->`\blambda` (dos veces). |
| N1-23 | 02c:70 | Baja | "...correspondiente de `$b$`" debería ser `\mathfrak b`. | `b`->`\mathfrak{b}`. |
| N1-24 | tabla (K_ij, f/h, V, C, Δ) | Baja | Descripciones desactualizadas: (i) `K_{ij}`: 02a:3 dice "peso absoluto sin normalizar" y la decisión es adimensional (`K_{ij}=R_U/R_{ij}`, tiempo en unidades de `1/\mu`); (ii) `f,h` descritas solo para la MSF, pero `f` es el campo genérico desde 02a:27; (iii) `C` aparece con cuatro usos (costo, `C_0`, `C^{k}` regularidad, `C` capacitancia en 03b:15); (iv) `\Delta` figura dos veces (`\Delta_i`, semiancho). | Tabla: K_ij -> "Peso de acoplamiento adimensional (en el sustrato RLC, `K_{ij}=R_U/R_{ij}`); `K_{ij}=K_{ji}`". f,h -> "Campo vectorial genérico y función de salida del acoplamiento". |

### 1.2 Resultados de la revisión de los símbolos pedidos (C, L, F, P, ε, γ, η, μ, σ, ρ, x, z, G, D, a, λ, φ)

| Símbolo | Usos distintos encontrados | Veredicto |
|---|---|---|
| C | costo de EP; `C_0` capacitancia; `C^k` clase de regularidad; `H_C`, `\tilde C`, `a_C,b_C`; `C` capacitancia en 03b:15 | N1-06 (capacitancia sin subíndice). El resto es aceptable (subíndices). |
| L | laplaciano `\mathbf L`; pérdida `\mathcal L`; inductancia `L_i`; `L_{\max}` capas; `L` inductancia en 03b:15,21; 04b:12 | N1-06. |
| F | `F_\omega`, `F_\beta`, `F_{\mathrm{DE}}`; `F_i(\btheta)` fuerza en el oscilador de segundo orden (04a:393) | Aceptable; `F_i` de 04a:393 es local y se define ahí. |
| P | dimensión de `\blambda` (02a:14, 578; 02b:21) | Un solo significado. Ver N1-21 (`N_par`). |
| ε | parámetro pequeño (02a, ap_ded) | Un solo significado. |
| γ | amortiguación del oscilador de segundo orden (solo 04a:393-404, ap_par:158-159, 04d:103) | Un solo significado; coexiste con `\zeta_i` (amortiguación del tanque), también "amortiguación": conviene que la tabla remita una a la otra. |
| η | tasa de aprendizaje; `\eta_0`; `\eta_m` índice de la mutación polinomial | Distinguidos por subíndice y listados en la tabla. Aceptable. |
| μ | tasa de referencia (`\mu`), `\mu_{ij}`; `\mu_0` menor autovalor (ap_ded:130-144); `\mu\mathrm s` micro (unidad) | N1-04. |
| σ | ruido; `\sigma_0`; `\sigma_\omega`; `\sigma_g`; `\sigma_H`; `\sigma` desvío de la gaussiana (02a:378) y dispersión de frecuencias (04a:253) | N1-14. |
| ρ | `\rho_i` módulo de `\psi_i`; `\rho_{\mathrm{tot}}` rigidez | Distinguidos por subíndice. Aceptable. |
| x | `x` entrada de muestra; `\tilde x` normalizada; `x_i` | Un solo significado (el estado es `u`/`\bs`/`\btheta`). |
| z | `\mathbf z` vector de decisión; `z^*` (02c); `z_i` normal (04a:253); `z_k` componentes | N1-03, N1-15. |
| G | campo en la demostración del teorema; `\mathcal G`; grafo (02a:600) | N1-10. |
| D | `\mathbf D_{\mathrm g}`, `\mathbf D_\iota`, `D_s`, `Df,Dh` (derivada) | Distinguidos por tipografía y subíndice. Aceptable. |
| a | `a` crecimiento SL; `\hat a_m`; `a_C`; índice `a` de `\lambda_a`; `\mathfrak a` | Distinguidos por tipografía. Aceptable (decisión vigente respetada: `a` es el crecimiento de SL). |
| λ | vector de parámetros entrenables `\blambda`, componente `\lambda_a`; en ningún lugar es autovalor (autovalores: `\nu_k`, `\ell_k`) ni `\beta_c` existe | Decisión vigente respetada, salvo N1-22. |
| φ | `\varphi_{ij}` fase de la impedancia; `\varphi\in\{0,\pi\}` referencia de fase del nodo anclado en 04a:284 | Dos usos con la misma letra (ap_ded vs 04a:284). Corrección: 04a:284 `\varphi`->`\vartheta_{\mathrm{r}}` (o `\phi_{\mathrm r}`), dejando `\varphi_{ij}` solo para la impedancia. Sev. Baja. |

Decisiones vigentes del autor, verificadas: `\beta` es solo la perturbación de EP y no existe `\beta_c`; `\zeta_i` amortiguación; `\psi_i` estado SL; `J_{ij}` Hopfield (02a:512-530); `\mathcal Z_{ij}` impedancia (no hay `Z_{ij}` sin caligráfica); `\mu_{ij}` tasa RLC; `C_0` común (salvo N1-06); `a` crecimiento SL; `\mathcal O_m` objetivos; `K_{ij}` adimensional en RLC. Incumplimientos: N1-03 (p*), N1-06 (C_0), N1-07 (R_U "unitaria").

### 1.3 Símbolos de la tabla sin uso o con un solo uso

Sin uso fuera de la tabla: `\btheta_H` (N1-20). Con un solo uso (aceptable, pero el símbolo podría escribirse inline): `H_{FF}` (02a:589), `E_{\mathrm{XY}}` (02a:512), `\mathcal B(\Sigma)` (02a:142), `T_v` y `\mathcal N(k)` (02c:45), `n_r` (02c:65), `N_{\mathrm{osc}}` (ap_par:109), `N_{\mathrm{tr}}` (ap_par:5; pasará a tener más con N1-08), `\bar A` (ap_par:107), `\mathcal G` (ap_ded:212).

### 1.4 Símbolos usados más de una vez y ausentes en la tabla

`B` (N1-08), `n_h` (N1-09), `\tilde\omega_i` (N1-18), `N_{\mathrm{par}}` (N1-21), `E_{\mathrm H}` (energía de Hopfield, 02a:525), `E_{\mathrm{sb}}` (ap_ded:367-374, local), `\mathcal N(0,\cdot)` (N1-15), hipótesis (T),(QE),(OM) (N1-19), `I_i`, `i_{NL}` (ap_ded:558-561, local), `v_k,c_k` (02a:87-90, locales), `R_F,R_A,R_B` (04b:12, una línea, definidos en el lugar), `\omega` escalar (N1-02), `Df,Dh` (operador derivada). Los locales se definen en el punto de uso; solo `\tilde\omega_i`, `B`/`N_{\mathrm{tr}}`, `n_h`/`N_H`, `E_H` y `\omega` ameritan fila.

---

## 2. Etiquetas y referencias cruzadas

| ID | Ubicación | Sev. | Hallazgo | Corrección exacta |
|---|---|---|---|---|
| N1-30 | 47 `\ref` hacia 30 etiquetas de `\subsubsection` (ver lista); `\label` en 79 `\subsubsection` | Alta | `secnumdepth` es el predeterminado de `report` (2): las `\subsubsection` no se numeran, de modo que cada `\label` colocado tras una `\subsubsection` hereda el número de la subsección que la contiene. Efecto: `sección~\ref{subsec:c7-omega-entrenadas}` imprime "4.1.5", el mismo número que imprimen otras etiquetas de 4.1.5 (p. ej. `subsec:c7-identidad-omega`, 04d:12 las cita juntas como "secciones 4.1.5 y 4.1.5"). Los 30 destinos más citados: `subsec:c7-omega-entrenadas` (6: 02a:489, 02b:376, 04d:12/73/77, 05:20), `subsec:c7-xor-equilibrios` (3), `subsec:c7-xor-principal` (3), `subsec:ep-fases` (2), `subsec:c7-identidad-omega` (2), `subsec:c8-rlc-sakaguchi` (2), `subsec:c4-entradas`, `subsec:c4-espacial`, `subsec:c4-sin-io`, `subsec:c8-rlc-kc`, `subsec:c8-rlc-omega` (2 c/u) y 19 más con 1. | Solución mínima global en main.tex: agregar `\setcounter{secnumdepth}{3}` tras `\begin{document}`/en el preámbulo (numera `\subsubsection` como 4.1.5.1; `\titleformat{\subsubsection}` ya usa `\thesubsubsection.`, lo que confirma que el autor esperaba números). Costos: cambia la numeración visible y hay que revisar `\tableofcontents`. Alternativa: cambiar los `\ref` a `\nameref` o describir el destino por nombre. |
| N1-31 | 01c:41; 05_conclusiones:7 | Media | `secciones~\ref{cap:metodologia} y \ref{cap:experimentos}` (01c:41): `cap:experimentos` es el capítulo 4. `secciones~\ref{cap:experimentos} y~\ref{cap:fisica}` (05:7): mezcla un capítulo (4) con una sección (3.2). | 01c:41: "(sección~\ref{cap:metodologia} y capítulo~\ref{cap:experimentos})". 05:7: "con las cifras y salvedades del capítulo~\ref{cap:experimentos} y de la sección~\ref{cap:fisica}". |
| N1-32 | main.tex:35, 40, 44, 48, 52, 56, 72, 76, 80, 84, 88 y otras | Baja | Prefijo `cap:` en etiquetas de secciones (`cap:estado-arte` es 1.2, `cap:ep` 2.2, `cap:metodologia` 3.1, `cap:entrenamiento` 3.1.6, `cap:fisica` 3.2, `cap:modelado`, `cap:discusion` 4.4) y `sec:ap-omega`, `sec:ap-ep-toro`, `sec:b-condiciones` rotulan subsecciones de un apéndice; el texto circundante las nombra bien ("sección", "apéndice"), no hay error visible. | Solo higiene: renombrar `cap:` -> `sec:` en las que son secciones. Opcional. |
| N1-33 | 199 etiquetas sin ningún `\ref` | Baja | 62 etiquetas de ecuación/tabla/figura/teorema y 137 de sección/subsección/capítulo/apéndice sin uso. Entre ellas: `lem:weyl` (ver N1-04), `ap:resultados`, `cap:introduccion`, `def:ciclo-limite`, `fig:c7-xor-entrenamiento`, `tab:ap-bp`, `tab:ap-mnist10`, `tab:c7-ap-datos`, `tab:c7-ap-otros`, `tab:c7-ap-robustez`, `tab:c7-iris`, `tab:c7-mnist5`, `tab:c7-xor-ruido-final`, `tab:c8-comparacion-iris`, y ~45 `eq:` (p. ej. `eq:Kc`, `eq:stuart-landau`, `eq:prc`, `eq:relajacion`). Ninguna produce advertencia. | Tablas sin referencia (9) y la figura `fig:c7-xor-entrenamiento`: el texto debe citarlas (una tabla/figura no mencionada en el texto es un hallazgo de redacción). Resto: ignorar o limpiar. |
| N1-34 | tabla_simbolos.tex; 04a, 04b | Baja | Rótulos del texto: 14 usos de "sección" para números de subsección (p. ej. "sección 4.1.1") y "apéndice A.1.3" para una subsección de un apéndice (`sec:ap-omega`, 10 apariciones: 02a:485, 02b:230/262/308/370/376, 04a:277/325, 04d:12/73, 05:14/44). Es coherente en todo el libro (decisión de estilo), no un error. | Si se quiere precisión: "apéndice~\ref{ap:deducciones}, sección~\ref{sec:ap-omega}". |

Verificado sin hallazgos: ningún `\ref` dice "capítulo" para una sección ni "sección" para un apéndice (`ap:*`); todas las referencias a tablas/figuras/teoremas usan el rótulo correcto; no hay `??` en el PDF.

---

## 3. Bibliografía

### 3.1 Estado general

- 65 claves en referencias.bib, 65 citadas, 0 sin citar, 0 faltantes. `bib_alias.txt` y `bib_pendientes/` no son usados por main.tex.
- Entradas con nota `[verificar]` que se imprimen en la bibliografía del PDF: `uci` (autoría/año), `scipy2020` y `paszke2019` (lista de autores abreviada con "others"), `falstad` (año).
- Entradas dudosas según bib_dudosas.txt: wang2024 (primer autor "Qingshan Wang", ya corregido en el .bib), sakaguchi1986 (título "entrainment"; correcto), uci, scipy2020, paszke2019, falstad. Las correcciones de schaub2012 y ramos2025 mencionadas allí ya no corresponden a claves del .bib. No pude comprobar sin conexión los datos de rageau2025 (volumen/páginas/DOI: NCE 5(3), 034008) y storn1995 (informe técnico); quedan como "sin verificar" de mi parte.
- Atribución dudosa de método (ver N1-40): el operador de diferencia diferencial con índices de la vecindad, `p_v=0{,}9` y el límite `n_r=2` de reemplazos corresponden, según mi conocimiento, a MOEA/D-DE (Li y Zhang, IEEE TEC 13(2), 2009), no a Zhang y Li 2007, que es la única fuente citada.

| ID | Ubicación | Sev. | Hallazgo | Corrección exacta |
|---|---|---|---|---|
| N1-40 | 02c:52, 02c:63, 03a:151 (marcadores `[verificar]`) | Media | El texto atribuye a zhang2007moead (i) los tres índices distintos de la cruza diferencial tomados de vecindad o población, (ii) "`n_r=2` sigue la descripción original" y (iii) "un hijo por subproblema incorporado antes de generar el siguiente". (iii) es de MOEA/D 2007; (i) y (ii) provienen de la variante MOEA/D-DE (Li y Zhang 2009). Los tres `[verificar]` quedan resueltos con esa consulta. | Agregar la obra Li, H. y Zhang, Q., "Multiobjective optimization problems with complicated Pareto sets, MOEA/D and NSGA-II", IEEE Trans. Evol. Comput. 13(2):284-302, 2009, y citarla en 02c:52 y 03a:151 (verificar los datos en la fuente antes de agregar). Si se prefiere no sumar una obra, reescribir 02c:52 y 03a:151 como decisión del trabajo ("se usa un límite `n_r=2`") sin atribuirlo a la fuente. |
| N1-41 | referencias.bib: uci, scipy2020, paszke2019, falstad | Baja | Las notas `[verificar]` salen impresas en el PDF (ref. [55], [57], [59], [60]). | Eliminar uci (fusión con fisher1936). scipy2020 y paszke2019: completar autores o quitar la nota (BibTeX `and others` ya imprime "et al."). falstad: fijar el año de la versión consultada y quitar la nota. |
| N1-42 | 01b, 01a, 03b, 02b | Baja | Si se elimina el apéndice D, hay 7 llamadas a `apéndice~\ref{ap:adicional}` (01_introduccion:14; 01b:7, 16, 23, 30, 38, 43) y la etiqueta `tab:c8-familias` se cita desde ap_adicional:29 (la tabla vive en 03b, sin problema). | Reformular según la tabla de 3.2; ver "Frase a reformular" por clave. |

### 3.2 Tabla por clave (65)

Criterio de FUNDAMENTAL: la obra aporta una definición, ecuación, método o resultado usado después, o es un trabajo comparado directamente. Decisión: CONSERVAR / ELIMINAR / FUSIONAR (con la clave destino). Resultado: 42 CONSERVAR, 23 ELIMINAR o FUSIONAR (15 eliminadas, 8 fusionadas).

| Clave | Afirmación que sostiene | Ubicación | Fundamental | Decisión | Motivo / frase a reformular si se elimina |
|---|---|---|---|---|---|
| kuramoto1984 | Modelo de fases con frecuencias naturales, transición a sincronización parcial; argumento estadístico del límite N->infinito | 01a:7; 01b:12; 02a:239, 336 | Sí (modelo base) | CONSERVAR | Define la ecuación de la que parte todo. |
| acebron2005 | Revisión del modelo de Kuramoto: extensiones, `K_c`, transición continua | 01a:7; 01b:12; 02a:239, 336, 370 | Sí | CONSERVAR | Fuente de los resultados de campo medio que se citan. Recibe a strogatz2000. |
| pikovsky2001 | Teoría de sincronización; reducción a ecuación de fase; `injection locking` de las entradas | 01a:7; 01b:14; 02a:370; 03b:72 | Sí | CONSERVAR | Soporta la reducción de fase y la inyección de las entradas fijas. |
| sakaguchi1986 | Desfase `\alpha` y `K_c(\alpha)=K_c(0)/\cos\alpha` | 01a:7; 01b:14; 02a:398, 415; 03b:42 | Sí (se estudia `\alpha` en RLC) | CONSERVAR | Modelo estudiado en el barrido de Sakaguchi. |
| winfree1980 | Fase asintótica (isócronas) de un ciclo límite | 02a:144 | Sí (define `\theta` de un ciclo) | CONSERVAR | Definición usada en la reducción de fase. |
| pecora1998 | Función maestra de estabilidad | 02a:647 (y apéndice de MSF) | Sí (criterio usado en ap_ded:328-357) | CONSERVAR | Método de estabilidad desarrollado en el apéndice. |
| hopfield1982 | Energía simétrica y estados estables como memorias; analogía con la energía de fases | 01a:7; 01b:28; 02a:685 | Sí | CONSERVAR | Base de la analogía energía-oscilador. |
| hopfield1984 | Red de Hopfield continua y su energía (`E_{\mathrm H}`, `\sigma_H`) | 02a:522 | Sí (fórmula usada para comparar) | CONSERVAR | Ecuación 02a:525 se compara término a término con la energía de fases. |
| scellier2017 | Equilibrium Propagation; teorema del gradiente; regla local | 01a:7; 01b:32; 02a:533, 545; 02b:14, 75, 110, 163, 370, 381; 04d:29 | Sí (método central) | CONSERVAR | Fundamento del trabajo. |
| wang2024 | EP en osciladores de fase con acoplamiento XY; XOR y dígitos UCI | 01a:9; 01b:34; 02a:545; 02b:249 | Sí (comparado directamente) | CONSERVAR | Trabajo más cercano. |
| rageau2025 | EP con osciladores sincronizados; 97,77 % en MNIST | 01a:9; 01b:34; 04d:36 | Sí (comparado directamente) | CONSERVAR | Cifra comparada en 04d:36. |
| laborieux2021 | Estimador simétrico: sesgo `O(\beta)`->`O(\beta^2)` | 01b:32; 02b:163, 370 | Sí (método usado: perturbación simétrica) | CONSERVAR | Respalda el estimador de dos fases simétricas usado. |
| ernoult2019 | EP reproduce gradientes de BPTT con entrada estática | 01b:32; 02b:381 | Sí (resultado usado en 02b:381 y 04d) | CONSERVAR | Soporta la equivalencia EP/BP en el límite. |
| ernoult2020 | EP en tiempo continuo (actualizaciones continuas) | 02b:280; ap_ded:403 | Sí (sección 2.2 del cap. 2 y su apéndice se basan en ella) | CONSERVAR | Fuente de la formulación continua. |
| kendall2020 | Redes resistivas no lineales entrenadas con EP (SPICE, MNIST) | 01b:36 (y ap_adicional:22) | Sí (antecedente EP en hardware analógico; sustenta la brecha) | CONSERVAR | Sostiene "redes resistivas con EP no incluyen osciladores" (01b:36, 01b:brecha). |
| zhang2007moead | MOEA/D: descomposición en subproblemas, Tchebycheff, vecindad | 02c:3, 43, 45, 52, 63; 03a:132; 04a:160 | Sí (método usado) | CONSERVAR | Ver N1-40 (sumar MOEA/D-DE o reescribir). |
| storn1995 | Cruza diferencial; cruza exponencial | 02c:54 | Sí (operador usado) | CONSERVAR | Método usado. |
| deb2001moo | Mutación polinomial | 02c:56 | Sí (operador usado) | CONSERVAR | Método usado. |
| zitzler1999 | Hipervolumen ("tamaño del espacio cubierto") | 02c:72 | Sí (métrica de calidad) | CONSERVAR | Define la métrica de los resultados. |
| lecun1998 | MNIST | 03a:33 | Sí (conjunto de datos) | CONSERVAR | Fuente del conjunto de datos. |
| fisher1936 | Iris | 03a:28 | Sí (conjunto de datos) | CONSERVAR | Fuente del conjunto de datos. Recibe a uci. |
| minsky1969 | XOR no es linealmente separable | 03a:21; 04a:61 | Sí (justifica el uso de XOR y de la oculta) | CONSERVAR | Respalda el resultado "ningún par de pesos resuelve XOR". |
| khalil2002 | Estabilidad por linealización; inestabilidad; perturbación singular (Tikhonov) | 02a:50, 100, 109; ap_ded:516 | Sí (teoremas usados) | CONSERVAR | Recibe a hirsch2004. |
| lasalle1960 | Principio de invariancia: trayectorias convergen a puntos críticos | 02a:77 | Sí (teorema usado para el flujo gradiente) | CONSERVAR | Resultado usado para la convergencia de la relajación. |
| guckenheimer1983 | Multiplicadores de Floquet, ciclo hiperbólico, fase asintótica | 02a:128, 144 | Sí | CONSERVAR | Recibe a kuznetsov1998 (Hopf). |
| ermentrout2010 | Reducción de fase, PRC, promediado | 02a:189, 212 | Sí | CONSERVAR | Fuente de la reducción de fase. |
| izhikevich2007 | PRC sinusoidal exacta para la forma normal de Stuart-Landau | 02a:189, 256; ap_ded:284 | Sí (resultado puntual usado: hipótesis (T) vale sin restricción en SL) | CONSERVAR | Resultado específico, no cubierto por las otras. |
| sanders2007 | Teorema de promediado de primer orden | 02a:212; ap_ded:261 | Sí (teorema usado) | CONSERVAR | Teorema usado en la reducción. |
| hoppensteadt1999 | Computación oscilatoria con conectividad dinámica; propiedades asociativas | 01b:21 | Sí (antecedente del cómputo con osciladores) | CONSERVAR | Antecedente directo del enfoque. Recibe a hoppensteadt2000. |
| csaba2020 | Revisión de cómputo con osciladores acoplados | 01b:23, 43 (y ap_adicional) | Sí (revisión que sostiene la brecha y las familias de sustratos) | CONSERVAR | Fuente de la comparación de sustratos de 03b. |
| todrisanial2024 | Revisión de fundamentos, dispositivos y demostradores | 01b:23, 43 (y ap_adicional) | Moderado | CONSERVAR (opcional) | Segunda revisión; si se quiere reducir más, fusionar en csaba2020 y reformular 01b:23 ("Csaba y Porod revisan ...; una revisión posterior cubre los demostradores"). |
| torrejon2017 | Un STNO como reservorio; lectura entrenada fuera del dispositivo | 01a:9; 01b:23 (y ap_adicional:16) | Sí (comparado directamente) | CONSERVAR | Sostiene "no aprenden sus propios acoplamientos". |
| romera2018 | Cuatro STNO acoplados, vocales; sin aprendizaje de acoplamientos | 01a:9; 01b:23; 03b:32 | Sí (comparado directamente) | CONSERVAR | Idem; recibe a grollier2020. |
| mcmahon2016 | Máquina de Ising coherente de 100 espines | 01a:5; 01b:43; 03b:32 | Moderado (familia vecina, contraste) | CONSERVAR | Recibe a inagaki2016. |
| lillicrap2016 | Retroalimentación aleatoria: BP sin transporte de pesos, pero con pase hacia atrás separado | 01b:38; 02b:381; 04d:29 (y ap_adicional:24) | Sí (soporta el argumento EP vs BP repetido tres veces) | CONSERVAR | Recibe a grossberg1987. |
| chua1971 | Memristor como concepto; conductancia de un memristor pasivo no cambia de signo | 01b:43; 03b:34 | Moderado (sostiene una decisión de diseño: se descarta el enlace memristivo) | CONSERVAR | Único respaldo de esa decisión; si se eliminara, 03b:34 pierde el argumento. |
| movellan1991 | Aprendizaje hebbiano contrastivo con fase libre y fase anclada | 01b:30 (y ap_adicional) | Moderado (antecedente directo de la regla de dos fases) | CONSERVAR (opcional) | Único antecedente histórico que se mantiene (ver filas de almeida/pineda/xieseung). |
| casadi2019 | Diferenciación exacta y verificación cruzada del integrador | 03a:263 | Sí (software usado) | CONSERVAR | Reproducibilidad. |
| scipy2020 | `solve_ivp`, RK45 por defecto | 03a:263 | Sí (software usado) | CONSERVAR | Reproducibilidad; ver N1-41. |
| paszke2019 | PyTorch: relajación RK4 de entrenamiento | 03a:263 | Sí (software usado) | CONSERVAR | Reproducibilidad; ver N1-41. |
| ngspice | Simulador de circuitos de las comparaciones | 03b:96 | Sí (herramienta de los resultados de circuito) | CONSERVAR | Herramienta usada. |
| falstad | Editor de netlists | 03b:96 | Bajo (herramienta de dibujo) | CONSERVAR (opcional) | Si se reduce, citarlo como nota al pie con URL en 03b:96 y sacarlo del .bib. Resolver el año. |
| strogatz2000 | Deducción autoconsistente de Kuramoto y bifurcación de Crawford; transiciones de sincronización | 01b:12; ap_ded:117 | No (contexto) | FUSIONAR -> acebron2005 | 01b:12: eliminar la oración "Strogatz reconstruye en otro trabajo la deducción autoconsistente ..." (la deducción ya la cubre acebron2005). ap_ded:117: `\cite{strogatz2000}` -> `\cite{acebron2005}`. |
| hirsch2004 | Existencia y unicidad local de soluciones de una EDO | 02a:34 | No (resultado estándar) | FUSIONAR -> khalil2002 | 02a:34: `\cite{hirsch2004}` -> `\cite{khalil2002}` (el teorema de existencia y unicidad local está en el capítulo 3 de Khalil). |
| kuznetsov1998 | Forma normal de la bifurcación de Hopf supercrítica | 02a:428 | No (resultado estándar) | FUSIONAR -> guckenheimer1983 | 02a:428: `\cite{kuznetsov1998}` -> `\cite{guckenheimer1983}` (cap. 3, bifurcación de Hopf). |
| kosterlitz1973 | Transición topológica del modelo XY en 2D | 02a:515 | No ("ese resultado no se usa aquí", dice el texto) | ELIMINAR | 02a:515-516: borrar "Kosterlitz y Thouless \cite{...} estudiaron en dos dimensiones la transición topológica de este modelo; ese resultado no se usa aquí." y seguir con "Difiere en la dinámica: ...". |
| hornjohnson2013 | Desigualdad de Weyl | ap_ded:136 | No (el lema que la usa no se usa; N1-04) | ELIMINAR | Eliminar lem:weyl (N1-04). Si se conserva el lema: citar "por la desigualdad de Weyl" sin obra. |
| mohar1997 | Definición y espectro del laplaciano de un grafo | 02a:603 | No (definición estándar) | ELIMINAR | 02a:603: "`\mathbf L=\mathbf D_{\mathrm g}-\mathbf K` \cite{mohar1997}" -> sin cita. |
| amit1985 | Capacidad de la red de Hopfield, constante 0,14 | 02a:687 | No (comentario) | ELIMINAR | 02a:686-687: borrar "con una constante cercana a $0{,}14$ \cite{amit1985}" y dejar "los patrones almacenables crecen linealmente con `N`". |
| grossberg1987 | Problema del transporte de pesos | 04d:29 | No (contexto) | FUSIONAR -> lillicrap2016 | 04d:29: "...que un sustrato analógico no mantiene sin infraestructura digital aparte \cite{grossberg1987} (las variantes que lo evitan, como la de \cite{lillicrap2016}, ...)" -> "...sin infraestructura digital aparte (las variantes que lo evitan, como la de \cite{lillicrap2016}, ...)". |
| almeida1987 | Retropropagación recurrente (regla de Almeida) | 01b:30 (y ap_adicional:20) | No (historia) | ELIMINAR | 01b:30: reemplazar "se abordó primero extendiendo la retropropagación \cite{almeida1987,pineda1987}, y después con reglas ... \cite{movellan1991,xieseung2003}" por "Para redes con dinámica recurrente, la regla hebbiana contrastiva de dos fases, una libre y otra con las salidas sujetas al objetivo \cite{movellan1991}, es el antecedente directo de EP." |
| pineda1987 | Idem (regla de Pineda) | 01b:30 | No (historia) | ELIMINAR | Idem. |
| xieseung2003 | CHL equivale a BP en red por capas | 01b:30 | No (historia) | ELIMINAR | Idem. |
| bengiofischer2015 | Inferencia temprana aproxima BP | solo ap_adicional:20 | No | ELIMINAR | Se va con el apéndice D; sin frase en el cuerpo. |
| hoppensteadt2000 | Reconocimiento de patrones con lazos de enganche de fase | 01b:21 | No (segundo trabajo del mismo grupo) | FUSIONAR -> hoppensteadt1999 | 01b:21: `\cite{hoppensteadt1999,hoppensteadt2000}`->`\cite{hoppensteadt1999}` y borrar la oración "En un trabajo posterior aplicaron la idea al reconocimiento de patrones con redes de lazos de enganche de fase". |
| grollier2020 | Revisión de espintrónica neuromórfica | 01a:5; 01b:43 | No (revisión de contexto) | FUSIONAR -> romera2018 | 01a:5: "un conjunto de osciladores de espín que se sincronizan \cite{grollier2020}" -> `\cite{romera2018}`; 01b:43: sacar la clave de la lista. |
| inagaki2016 | Máquina de Ising coherente de 2 000 nodos | 01a:5; 01b:43; 03b:32 | No (misma familia que mcmahon2016) | FUSIONAR -> mcmahon2016 | 01a:5, 01b:43, 03b:32: `\cite{mcmahon2016,inagaki2016}`->`\cite{mcmahon2016}`. |
| strukov2008 | Memristor físico | 01b:43 (ap_adicional) | No (lista enumerativa) | ELIMINAR | 01b:43: quitar de la lista; queda `\cite{...,chua1971,...}`. |
| ignatov2015 | Neurona memristiva con disparo | solo ap_adicional:35 | No | ELIMINAR | Se va con el apéndice D. |
| matheny2019 | Estados exóticos en osciladores NEMS | 01b:43 (ap_adicional:33) | No (el propio apéndice dice que "no es un antecedente de cómputo") | ELIMINAR | 01b:43: nombrar "resonadores electromecánicos" sin cita. |
| ashwin2016 | Osciladores de fase débilmente acoplados en neurociencia | 01b:16 (ap_adicional:6) | No (sustento adicional) | ELIMINAR | 01b:15-16: borrar el párrafo "En neurociencia, la teoría de osciladores de fase débilmente acoplados se aplica a redes de neuronas ... (desarrollo en el apéndice D)". |
| scellier2018vf | EP generalizado a campos vectoriales | 01b:32 | No (extensión no usada: solo se implementa la versión de dos fases) | ELIMINAR | 01b:32: borrar "Posteriormente se extendió a dinámicas que no derivan de una energía \cite{scellier2018vf}," y encadenar con ernoult2019 y laborieux2021. Salvedad: si el autor quiere justificar el entrenamiento con `\alpha\neq0` (dinámica no gradiente, barrido de Sakaguchi), esta obra pasa a ser pertinente y debería citarse en 04a:544-551. |
| uci | Registro UCI del conjunto Iris | 03a:28 | No (duplica fisher1936; nota `[verificar]`) | FUSIONAR -> fisher1936 | 03a:28: `\cite{fisher1936,uci}`->`\cite{fisher1936}` y escribir "disponible en el repositorio UCI" sin cita. |
| kidger2021diffrax | Biblioteca de integración diferenciable | 02b:381 | No (no se usa; se usa PyTorch) | ELIMINAR | 02b:381: "existen herramientas de integración diferenciable que lo permitirían \cite{kidger2021diffrax,bradbury2018jax}" -> sin cita (o `\cite{paszke2019}`). |
| bradbury2018jax | JAX | 02b:381 | No (no se usa) | ELIMINAR | Idem. |

Resumen de reducción: de 65 obras quedan 42 (40 si además se aceptan como eliminables las dos marcadas "opcional" de herramientas/revisión: falstad y todrisanial2024 por fusión). Con la eliminación del apéndice D, `bengiofischer2015` e `ignatov2015` desaparecen sin dejar frase que reformular (solo estaban allí); las otras 21 claves ELIMINAR/FUSIONAR requieren las reformulaciones indicadas. Ninguna obra CONSERVADA queda sin una cita en el cuerpo tras eliminar el apéndice D (kendall2020, csaba2020, todrisanial2024, torrejon2017, romera2018, mcmahon2016, chua1971, lillicrap2016, movellan1991 e izhikevich2007 tienen al menos una cita fuera de ap_adicional).

### 3.3 Frases del cuerpo a reformular al eliminar el apéndice D (referencias `\ref{ap:adicional}`)

| ID | Ubicación | Sev. | Hallazgo | Corrección exacta |
|---|---|---|---|---|
| N1-43 | 01b:7 | Media | "El desarrollo más extenso de varios de estos antecedentes está en el apéndice~\ref{ap:adicional}." | Borrar la oración. |
| N1-44 | 01b:16 | Media | Párrafo sobre neurociencia con `(desarrollo en el apéndice~\ref{ap:adicional})`. | Borrar el párrafo completo (también elimina ashwin2016). |
| N1-45 | 01b:23 | Media | "como las de \cite{torrejon2017,romera2018} (detalladas en el apéndice~\ref{ap:adicional})" y "Una familia vecina, las máquinas de Ising coherentes, se describe en el apéndice~\ref{ap:adicional}." | Primera: borrar el paréntesis. Segunda: reemplazar por "Una familia vecina, las máquinas de Ising coherentes \cite{mcmahon2016}, resuelve instancias fijas de optimización con fase binaria." (ap_adicional:11 aporta esa idea). |
| N1-46 | 01b:30 | Media | "(desarrollo completo, con la relación de ambas líneas con la inferencia temprana de Bengio y Fischer, en el apéndice~\ref{ap:adicional})". | Borrar el paréntesis (ver reformulación de almeida/pineda/xieseung). |
| N1-47 | 01b:38 | Media | "(el detalle está en el apéndice~\ref{ap:adicional})" tras lillicrap2016. | Borrar el paréntesis; la oración ya es autocontenida. |
| N1-48 | 01b:43 | Media | "(fuentes adicionales en el apéndice~\ref{ap:adicional})" y la lista de ocho claves `\cite{csaba2020,todrisanial2024,grollier2020,inagaki2016,mcmahon2016,chua1971,strukov2008,matheny2019}`. | Borrar el paréntesis y dejar `\cite{csaba2020,todrisanial2024,mcmahon2016,chua1971}`. |
| N1-49 | 01_introduccion:14 | Baja | La organización del capítulo menciona el apéndice D. | Quitar la mención al "estado del arte adicional" de la lista de apéndices. |
| N1-50 | main.tex:184-186 | Baja | `\chapter{Estado del arte adicional}` y `\input{anexos/ap_adicional}`. | Borrar esas tres líneas; los apéndices pasan a ser A, B, C. Revisar los números "apéndice C" de 04b:62 (ap:experimentos pasa a seguir siendo C). |

---

## 4. Marcadores [pendiente] / [verificar]

Inventario completo: 16 `[pendiente: ...]` en el texto (11 con `\textbf{...}`, 2 sin negrita en 01c:30 y 01c:44, 3 en el cuerpo con otro formato) y 8 `[verificar...]` (4 en el texto, 4 en notas del .bib, que se imprimen en el PDF). Además hay enunciados de estado sin corchete que dependen de lo mismo. Clasificación: VC = válido hasta el cierre (montaje XOR; corridas en ejecución); RA = resoluble ahora.

| ID | Ubicación | Marcador | Clase | Acción |
|---|---|---|---|---|
| N1-M01 | 00_resumen:5 | [pendiente: resultados de las mediciones] (montaje XOR) | VC | Reemplazar al cargar las mediciones; si no llegan, convertir en "sin mediciones" (sin corchete). |
| N1-M02 | 01c:30 | [pendiente: resultados de las mediciones] (sin negrita) | VC | Igual; unificar el formato con `\textbf{...}`. |
| N1-M03 | 01c:44 | [pendiente: resultados de las mediciones] (sin negrita) | VC | Igual. |
| N1-M04 | 04b:7 | [pendiente: resultados de las mediciones] | VC | Igual. |
| N1-M05 | 04b:46 | [pendiente: resultados de las mediciones.] (con punto dentro) | VC | Igual; sacar el punto del corchete. |
| N1-M06 | 04c:5 | [pendiente: resultados de las mediciones] | VC | Igual. |
| N1-M07 | 04b:41 | [pendiente: corrida de circuito con las 300 muestras de prueba de la semilla 0, en ejecución] | VC | Actualizar al terminar (también 05:38, ap_exp:77, 04_resultados:5, 04b:57). |
| N1-M08 | 04b:12 | [pendiente: calcular la corrección de frecuencia de Lindstedt-Poincaré ... y compararla con 0,107 %] | RA (cálculo analítico) | Calcular la corrección con los parámetros del NIC o borrar el marcador y declarar que la desviación de -0,107 % no se explicó. |
| N1-M09 | 04b:24 | [pendiente: repetir los sorteos con los pesos entrenados de la semilla 3 y verificar su decodificación nominal con la misma red] | RA (simulación de circuito) | Ejecutar o declararlo limitación sin corchete. |
| N1-M10 | 04a:349; 04d:12; ap_ded:518 (+ 05:14 como limitación) | [pendiente: verificar la separación de escalas (QE) y (OM) y `\nu_1` en las corridas de referencia] / [pendiente: medir `\nu_1` y las normas en las corridas de referencia] | RA (posproceso de redes guardadas) | Es el mismo pendiente en tres sitios. Medir `\nu_1(H)` y `\lVert\dot\blambda\rVert` en las corridas de referencia, o dejar un único enunciado como limitación (05:14 ya lo declara sin corchete) y borrar los tres corchetes. |
| N1-M11 | 04a:395 | [pendiente: repetir el cálculo con la referencia en el equilibrio analítico o con `t` extendido, y calcular el amortiguamiento crítico ...] | RA (simulación barata) | Ejecutar o recortar la afirmación sobre `\gamma=0{,}53`. |
| N1-M12 | 04a:515 | [pendiente: repetir el barrido con paso fijo] | RA (simulación) | Ejecutar o declarar que el efecto de `\sigma_\omega` se mezcla con la resolución numérica (ya dicho en la oración). |
| N1-M13 | 03a:58 | [pendiente: rehacer búsqueda y reevaluación con normalización solo de entrenamiento] | RA, costoso (nueva búsqueda MOEA/D) | Rehacer o convertir en limitación declarada; hoy la oración ya dice que el efecto "no se midió". |
| N1-M14 | ap_ded:638 | [pendiente: verificar esta aproximación frente a las impedancias de acoplamiento de las corridas] | RA (cálculo con los `R_{ij}` de las redes simuladas) | Calcular con las tablas de ap_par o dejar la hipótesis como supuesto. |
| N1-M15 | 02c:63 | [verificar: orden de generación en la fuente] | RA (consultar la fuente) | MOEA/D (2007) genera un hijo por subproblema y actualiza de inmediato: la oración es correcta; quitar el marcador. |
| N1-M16 | 03a:132 | [verificar: configuración de las variantes EXPL] | RA (revisar el script/config) | Completar la configuración o borrar la oración sobre variantes no reportadas. |
| N1-M17 | 03a:151 | [verificar: confirmar contra la fuente que el parámetro está en la descripción original] | RA | Ver N1-40: el límite `n_r` pertenece a MOEA/D-DE; corregir la atribución. |
| N1-M18 | 03b:74 | [verificar: regla de fijación de `R_U` contra el script de netlists] | RA (revisar el script) | Confirmar la regla de la mediana de 2 kΩ y quitar el marcador. |
| N1-M19 | referencias.bib: uci | nota [verificar] autoría y año | RA | Eliminar la clave (N1-41). |
| N1-M20 | referencias.bib: scipy2020 | nota [verificar] lista completa de autores | RA | Quitar la nota (el `others` ya imprime "et al.") o completar. |
| N1-M21 | referencias.bib: paszke2019 | nota [verificar] lista completa de autores | RA | Idem. |
| N1-M22 | referencias.bib: falstad | nota [verificar] año de la versión consultada | RA | Fijar el año o pasar a nota al pie. |

Enunciados de estado sin corchete que dependen de VC (actualizar junto con N1-M01 a M07): 01c:10 ("queda pendiente"), 04_resultados:5, 04b:7, 04b:53-62 (lista "Quedan pendientes": duplica N1-M07 a N1-M09 y las mediciones), 04b:62 (MNIST-10 en circuito "pendiente"), 04c:5, 05_conclusiones:22, 33, 38, 62, ap_exp:22, 77. Resumen: 6 marcadores VC de mediciones del montaje, 1 de corrida en ejecución, 15 resolubles ahora.

---

## 5. Resumen (10 líneas)

1. Compilación limpia: 131 páginas, 0 advertencias de LaTeX/BibTeX, 0 `??`, 0 overfull; 65/65 claves citadas.
2. Hallazgo más importante de referencias: `secnumdepth=2` deja sin número a las `\subsubsection`; 47 `\ref` hacia 30 etiquetas imprimen el número de la subsección padre (N1-30).
3. Notación Alta: `\xi` tiene tres significados y `\delta_i`/`\xi_i` nombran lo mismo (N1-01); `\omega_{\mathrm{ref}}` se usa en 04a para un desplazamiento del modelo de fase y en RLC para `2\pi/T_p`, y falta `\omega` escalar en la tabla (N1-02).
4. Decisión vigente incumplida: el punto ideal es `z^*` en 02c y ap_par:140 (mezcla con `p^*`), no `p^*` (N1-03); `C`/`L` sin subíndice en 03b:15,21 (N1-06); `R_U` aún "constante de normalización" (N1-07).
5. `\mu_0` (autovalor) choca con `\mu` (tasa); el lema de Weyl que lo introduce no se referencia y "no se usa": eliminarlo resuelve `\mu_0`, `\beta_0` y hornjohnson2013 (N1-04).
6. Faltan en la tabla `\tilde\omega_i`, `\omega` escalar, `B` (a reemplazar por `N_{\mathrm{tr}}`), `n_h` (por `N_H`), hipótesis (T),(QE),(OM); sobra `\btheta_H` (N1-08, 09, 18-20).
7. Bibliografía: 42 CONSERVAR y 23 ELIMINAR/FUSIONAR (15 eliminar, 8 fusionar); `bengiofischer2015` e `ignatov2015` salen con el apéndice D; 7 llamadas a `ap:adicional` y 8 frases del cuerpo a reformular (N1-43 a N1-50).
8. Atribución a revisar: el operador DE con vecindad, `p_v=0,9` y `n_r=2` son de MOEA/D-DE (Li y Zhang 2009), no de zhang2007moead; resuelve tres `[verificar]` (N1-40).
9. Marcadores: 16 `[pendiente]` + 8 `[verificar]`; 7 válidos hasta el cierre (mediciones del montaje XOR y la corrida de 300 muestras) y 15 resolubles ahora (QE/OM y `\nu_1` repetido en 3 sitios; Lindstedt-Poincaré; sorteos con semilla 3; paso fijo; amortiguamiento crítico; R_U; MOEA/D); los 4 `[verificar]` del .bib se imprimen en el PDF.
10. Referencias mal rotuladas: 01c:41 y 05:7 llaman "secciones" a un capítulo; 199 etiquetas sin uso, de ellas 9 tablas y 1 figura que el texto nunca menciona (N1-31, N1-33).
