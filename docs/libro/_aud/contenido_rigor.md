# Auditoría de contenido (rigor matemático): 02a, 02b, ap_deducciones, tabla_simbolos

Alcance: `capitulos/02a_modelos_osciladores.tex`, `capitulos/02b_equilibrium_propagation.tex`, `anexos/ap_deducciones.tex`, `tabla_simbolos.tex`. Solo lectura; ningún `.tex` fue modificado. Cada teorema, lema, proposición y demostración se rehízo paso a paso sobre el texto actual. Las afirmaciones dudosas se comprobaron con cálculo (scripts en el scratchpad de la sesión, fuera del repo): EP con ramas de equilibrio reales (nodos de entrada, ocultos, salidas, sesgos), estimadores de uno y dos lados, caso con frecuencias fijas, reducción Stuart–Landau → Sakaguchi–Kuramoto, hessiana y modo nulo, equivarianza de fase global, EP continuo y reducción del tanque RLC.

Reglas del autor respetadas: λ = vector de parámetros entrenables, β = perturbación de EP, ζ_i = amortiguación, ψ_i = estado SL, J_ij = Hopfield, μ_ij = tasa de acoplamiento RLC, a = parámetro SL. Ninguna corrección propuesta las contradice.

Resultado: 0 errores, 5 inconsistencias, 5 gaps, 17 mejoras (27 hallazgos). No hay errores matemáticos nuevos; todas las demostraciones principales son correctas bajo sus hipótesis. Los hallazgos son de coherencia entre enunciado, prueba y uso.

## 1. Hallazgos

| ID | Ubicación | Sev. | Hallazgo | Corrección propuesta |
|---|---|---|---|---|
| R1-01 | 02b `thm:gradiente-ep` (H3); ap_deducciones `sec:ap-gradiente-rn` (H3); comparar 02b:153-155 y ap `sec:b-dinamica` («ambas en t=0 en θ⁰») | inconsistencia | (H3) dice que, para cada (λ,β), s^β(λ) es el equilibrio que alcanza la relajación de F_β «desde la condición inicial fijada». Pero el estimador (uno y dos lados), el código y el EP continuo relajan las fases perturbadas desde el equilibrio libre s⁰, no desde la condición inicial de la fase libre. Las dos lecturas pueden dar ramas distintas si hay varios mínimos. La demostración solo usa la continuidad de s^β(λ); la segunda cláusula de (H3) no interviene. | Reemplazar la segunda cláusula por: «s⁰(λ) es el equilibrio que alcanza la relajación libre desde la condición inicial fijada y, para β≠0, s^β(λ) es el que alcanza la relajación de F_β partiendo de s⁰(λ) (la rama continua que pasa por s⁰)». Copiar el cambio al enunciado del apéndice y a la lista de `sec:ap-gradiente-rn`. |
| R1-02 | ap `sec:b-condiciones`, ecs. `eq:b-termino-extra`, `eq:b-OM`, y la frase «Bajo (QE) y (OM) … error de orden ϱT sup‖∂²E/∂λ∂λ‖ sup‖λ̇‖» (ver A-11a, persiste) | inconsistencia | Para la energía de la red, E es afín en λ=(K,b): ∂²E/∂λ∂λ ≡ 0. El término extra de (b-termino-extra) es idénticamente nulo, (OM) se cumple siempre (R_OM=0) y la cota de error «de orden ϱT sup‖∂²E/∂λ∂λ‖…» vale 0. Verificado: con λ(t) moviéndose según (b-regla), λ(T)−λ(0) = −ϱ[∂E/∂λ(θ⁺(T))−∂E/∂λ(θ⁻(T))] se cumple exactamente (error de integración ~1e-8…1e-4). La diferencia con la regla discreta (error ∝ ϱ², relativo ∝ ϱ en el ensayo; ϱ=0,01; 0,1; 1 dio 1e-5; 1e-3; 1e-1) viene de la deriva de s^{±β}(λ(t)) durante T, que (OM) no acota. El texto atribuye el error a un término que no existe para esta E. | Reescribir: «Como E es afín en λ, el segundo término de (b-termino-extra) es nulo y la telescopia (b-telescopia-simetrica) es exacta incluso con λ(t) variable; (OM) se cumple trivialmente. El error de (b-equivalencia) proviene de que θ^±(T) difiere de s^{±β}(λ(0)) por la deriva de λ, de orden ‖∂s^{±β}/∂λ‖·‖λ(T)−λ(0)‖ más el transitorio e^{-ν₁T}; eso lo controla (QE).» Mantener (OM) solo para energías no afines en λ. |
| R1-03 | ap `lem:weyl`: «Sea λ∈W … con μ₀=ν₁(H_E)>0 por (A2)» (A-02, persiste en parte) | gap | (A2) da H≻0 solo en λ₀. Para λ∈W la positividad de H_E vale por continuidad tras reducir W, pero «por (A2)» no basta y μ₀ pasa a depender de λ. El texto ya aclara que la positividad vale en θ⁰ y no en θ^β (aspecto resuelto). | «Sea λ∈W (reducido de modo que H_E(λ)≻0, posible por continuidad de la hessiana y de ν₁ en λ₀), μ₀(λ)=ν₁(H_E(λ))>0.» Añadir que β₀ también depende de λ. |
| R1-04 | ap `sec:ap-promediado`, «Fase de un oscilador perturbado»: «derivando en t la identidad Z(θ(t))·δu(t)=constante» (A-03, persiste en parte) | gap | Ya no es circular, pero la constancia de Z·δu se toma como dato; es justamente lo que da la ecuación adjunta. | Demostrarla: de θ(φ_t(x))=θ(x)+ωt, derivar en x: ∇θ(φ_t(x))·Dφ_t(x)=∇θ(x). En x=u*(0), con Φ(t) la matriz fundamental, Z(t)ᵀΦ(t)=Z(0)ᵀ; derivar en t da Żᵀ+ZᵀDf=0, es decir (eq:adjunta). Precisar que Ż es derivada respecto de t con Z(t)=Z(ωt). |
| R1-05 | ap `sec:b-dinamica`, «Con β(t)≡0, converge al equilibrio θ⁰ (LaSalle)»; 02b:204-205 (A-10, persiste) | gap | LaSalle da convergencia al conjunto de puntos críticos, no a un punto concreto θ⁰. Hace falta que los críticos sean aislados, o que la condición inicial esté en la cuenca del mínimo no degenerado. | «converge al conjunto de puntos críticos (LaSalle); por (H3) se supone que el punto límite es θ⁰». Igual para θ^±(t) → θ^{±β}. |
| R1-06 | 02a `eq:red-completa`/`eq:fases-acopladas` y texto previo («misma dinámica local y frecuencias próximas»); ap `sec:ap-promediado`, «Promediado» (M-05, persiste reformulado) | inconsistencia | La ecuación (red-completa) usa un único campo f para todos los osciladores, pero el texto y la reducción posterior dan a cada uno una frecuencia ω_i=ω+εΔ_i y «su propio ciclo». Con la ecuación escrita, todos los ciclos tienen la misma ω. | Escribir u̇_i = f_i(u_i)+εΣ_j w_ij Π(u_i,u_j), con f_i = f + εh_i (desintonía de orden ε), o u̇_i = f(u_i;ω_i). Mantener el argumento O(ε²) de 02a:208-210. |
| R1-07 | ap `eq:b-QE`, `eq:b-separacion` | gap | (QE) normaliza con ‖λ‖, magnitud arbitraria (depende de las unidades de K y b y se anula en λ=0, inicialización posible). ϱ=η/(2β) es dimensional y la «convención de tiempo fijada» no determina sus unidades. La deriva relevante es la del equilibrio, no la relativa a ‖λ‖. | Formular (QE) como ‖(∂s^{±β}/∂λ)·λ̇‖ ≪ ν₁‖s^{±β}−s⁰‖ (o con una escala fija de ángulo), y dar las unidades de ϱ. |
| R1-08 | 02a `eq:fourier-gamma`: «el término constante se absorbe en las frecuencias naturales» (M-13, persiste) | mejora | El término constante es ĉ·Σ_j w_ij y depende del grado ponderado; al absorberlo, ω_i deja de ser la frecuencia natural y pasa a depender de la topología. | «el término constante se absorbe en las frecuencias: ω_i ← ω_i + ε ĉ Σ_j w_ij (que depende del grado ponderado)». |
| R1-09 | 02a `subsec:fase-ciclo-limite`: «a cada punto u se le asigna θ(u) tal que u(t) y u*(θ(u(t))/ω) convergen entre sí» (M-19, persiste) | gap | La definición usa θ(u(t)) para definir θ(u): es implícita y subdeterminada (se cumple con θ+constante). | «θ(u) es el único θ₀∈ℝ/2πℤ con ‖φ_t(u)−u*(t+θ₀/ω)‖→0 cuando t→∞» (con φ_t el flujo), de donde θ(φ_t(u))=θ(u)+ωt. |
| R1-10 | 02a `sec:energia` (ω_i≡ω) y `rem:omega-cero` (M-06, persiste) | mejora | La subsección elimina ω común con el marco rotante y la observación habla de «frecuencias no nulas» sin separar el caso común del heterogéneo. | Añadir: «una ω común se elimina con θ̃=θ−ωt; lo que rompe la estructura de gradiente es la heterogeneidad ω_i−ω̄». |
| R1-11 | 02a `subsec:dinamica-optimizacion`: «Cada condición inicial conduce … a un mínimo local» (M-09, persiste atenuado) | inconsistencia | La dinámica converge a un punto crítico; solo los mínimos son atractores. El paréntesis posterior admite la excepción, pero la frase inicial es falsa tal cual (condiciones en variedades estables de sillas). | «converge a un punto crítico de E; para casi toda condición inicial es un mínimo local (las variedades estables de las sillas no degeneradas tienen medida nula)». |
| R1-12 | 02a `subsec:laplaciano`: «la brecha ℓ₂ es positiva si y solo si el grafo es conexo» (M-17, persiste) | mejora | Con K_ij≥0 vale solo para el grafo de aristas con K_ij>0; una arista de E con K_ij=0 no conecta. | «… si y solo si el grafo de las aristas con K_ij>0 es conexo». |
| R1-13 | ap `sec:ap-msf`, «La estabilidad lineal transversal … equivale a Λ(σℓ_m)<0» (A-13, persiste) | mejora | Λ<0 implica estabilidad exponencial; la recíproca falla en el caso límite (decaimiento algebraico implica Λ=0). | «Λ(σℓ_m)<0 para todo m≥2 es suficiente (y, con exponentes regulares, equivalente) para la estabilidad exponencial transversal». |
| R1-14 | 02b `subsec:ep-fases`: «desplaza el equilibrio en el sentido que reduce el costo» (E-14, persiste) | mejora | Es cierto solo si H_β≻0 en s⁰: dC/dβ|₀ = −∇Cᵀ H⁻¹ ∇C ≤ 0. Con H solo invertible, el signo puede invertirse. | Añadir «si la hessiana es definida positiva, dC/dβ=−∇CᵀH⁻¹∇C≤0 (se sigue de (ap-ds))». |
| R1-15 | 02b `sec:c6-bp`: «EP y BP calculan el mismo gradiente» (E-12, persiste) | mejora | El enunciado de Ernoult et al. exige relajaciones completas y el límite β→0; el texto cita solo el límite. | «… en el límite β→0 y con relajaciones completas». |
| R1-16 | 02b `sec:limitaciones`, punto 7: «el descenso converge, a lo sumo, a un punto estacionario» (E-13, persiste) | mejora | El descenso con paso fijo en una función no convexa no tiene por qué converger; «a lo sumo» es impreciso y no hay cita. | «si converge, lo hace a un punto estacionario de 𝓛; no se garantiza la convergencia con paso fijo». |
| R1-17 | ap `sec:ap-omega`, hipótesis (Ω2) | mejora | (Ω2) pide una función θ⁰ diferenciable con ∇E=ω en un entorno, lo que ya se sigue de un punto base θ⁰(λ₀,ω₀) con ∇E=ω₀ y de (Ω3) por el teorema de la función implícita. | «(Ω2) existe θ⁰₀ con ∇_θE_{λ₀}(θ⁰₀)=ω₀»; la rama θ⁰(λ,ω) la da la proposición. |
| R1-18 | 02b `thm:gradiente-ep` y ap «Tasas de error»: «uniforme para λ en compactos de W» | mejora | La cota de Taylor usa sup|∂²_β k| (o ∂³): exige β en un compacto [−δ′,δ′]⊂(−δ,δ), no en todo (−δ,δ) (el supremo podría ser infinito). | Añadir «y β en [−δ′,δ′]⊂(−δ,δ)». |
| R1-19 | ap `lem:weyl` y tabla_simbolos β₀ | mejora | ‖H_C‖₂≤1 (entradas cos∈[−1,1]); el factor |𝒱_O| es innecesario: vale β₀=μ₀ (más fuerte). Con el factor, el lema es correcto pero conservador. | Opcional: β₀=μ₀ en lema y tabla, o decir que la cota es conservadora. |
| R1-20 | 02a `rem:omega-cero` (b_i, «nodo libre», K_tot,i) usados antes de `eq:energia-red` y de `subsec:particion`; ap `sec:ap-ep-toro` remite a «sección de Stuart–Landau más abajo» | mejora | Símbolos y términos usados antes de su definición (b_i se define en 02a:553; nodos libres en 02a:545). | Mover `rem:omega-cero` tras la subsección de sesgo, o escribir «sesgo b_i (sección ~\ref{subsec:sesgo})». |
| R1-21 | 02a, ap, tabla_simbolos: c, G, L, μ₀ vs μ, γ vs ζ | mejora | Sobrecargas aún presentes. c es acoplamiento SL, constante de traslación (θ→θ+c, 02a:226, 586) y c_k=v_kᵀξ(0) (02a:90). G es grafo (02a:600), campo ∂F/∂s (ap-G, tabla) y número en otros capítulos. L es laplaciano en negrita, pérdida 𝓛 e inductancia L_i. μ₀=ν₁(H_E) coexiste con μ, μ_ij de la tasa RLC. γ aparece como amortiguación del oscilador de segundo orden junto a ζ_i. | Renombrar: traslación c → τ; coeficientes c_k → ξ_k (o q_k); grafo 𝒢=(𝒱,𝓔); campo de ap-G → 𝔊 o Gβ. Opcional: μ₀ → ν₁⁰. Unificar γ → ζ en el oscilador de segundo orden. |
| R1-22 | tabla_simbolos | mejora | Símbolos usados en 02a/02b/ap y ausentes de la tabla: N, n (dimensión), d_i, v_k, c_k, ξ, ℛ_OM, φ_ij como φ (distinto de ϕ_t), «1» (vector de unos), ⊕ (suma módulo 2), Dec ya está. | Añadir filas o definir en el texto. |
| R1-23 | 02a `eq:energia-red`, `eq:parametros` | mejora | 𝓔 incluye «las aristas entre nodos libres y nodos de entrada»; si incluyera aristas entre entradas, esos K_ij serían parámetros con gradiente nulo (constantes en E) y contarían en P=|𝓔|+M_F. | Precisar: «𝓔 excluye las aristas entre nodos de entrada (energía constante)». |
| R1-24 | 02a `subsec:simetria-global`: «Esa correspondencia es automática con equilibrio único (con amplitudes efectivas no nulas y sin aristas entre salidas …)» | inconsistencia | Se lee como si esas condiciones implicaran la unicidad. En el apéndice (Alcance) son condiciones necesarias, no suficientes: con ocultas, la unicidad es una hipótesis. | «Esa correspondencia se cumple si el equilibrio de cada patrón es único (lo que exige, como mínimo, amplitud efectiva no nula en cada salida y ausencia de aristas entre salidas; no es suficiente con ocultas)». |
| R1-25 | 02a `prop:estabilidad-espectral` (c) (M-10, residual) | mejora | La cita del teorema de linealización resolvió lo principal. Falta un ejemplo de que (c) no decide. | Añadir: E(s)=s⁴ (H=0, estable) frente a E(s)=−s⁴ (inestable). |
| R1-26 | 02a `subsec:analogia`: «formulado originalmente para redes de tipo Hopfield \cite{scellier2017}» (M-18, persiste) | mejora | El marco original es general (energía con función primitiva) y se ilustra con Hopfield continuas. | «formulado para modelos basados en energía y ilustrado con redes de Hopfield continuas». Verificar la cita. |
| R1-27 | 02b `sec:limitaciones`, punto 4 (E-11, persiste en parte) | mejora | Habla de «la regla de un solo lado»; la simétrica también divide por 2β (ruido amplificado ∝1/β) y es la que se usa. | «con β finito la regla de un lado tiene sesgo O(β); la simétrica, O(β²), pero ambas dividen por β (o 2β) y amplifican el ruido en 1/β». |

## 2. Lista de control de la auditoría anterior (secciones M, E, A)

Estado por contenido, sobre el texto actual.

### M (02a)

| ID | Estado | Nota |
|---|---|---|
| M-01 | resuelto | Prop. con ω≡0; la subsección posterior usa ω_i≡ω (incluye ω=0) y la prueba verifica en línea. |
| M-02 | resuelto | «Sin sesgos ni entradas fijas» ya condiciona el modo nulo; comprobado numéricamente H·1=0. |
| M-03 | resuelto | Enunciado condicionado a la correspondencia de equilibrios y a decodificadores autoduales; coherente con el apéndice. |
| M-04 | resuelto | La condición «en cada componente del grafo con K^ef_kl>0, algún ι_k>0» es correcta; contraejemplo con arista de peso nulo da autovalor 0 y la condición lo excluye. |
| M-05 | persiste | R1-06. |
| M-06 | persiste | R1-10. |
| M-07 | resuelto | «amplitudes iguales y fijas»; ya no se afirma exactitud con amplitud variable. |
| M-08 | resuelto | Energía de Hopfield general con ∫σ⁻¹; ½Σs² solo para σ=id. |
| M-09 | persiste (atenuado) | R1-11. |
| M-10 | resuelto (residual) | Cita de linealización añadida; falta ejemplo para (c), R1-25. |
| M-11 | resuelto | «si el ciclo es hiperbólico y estable». |
| M-12 | resuelto | La definición ya incluye estabilidad de Lyapunov. |
| M-13 | persiste | R1-08. |
| M-14 | resuelto | \cite{sakaguchi1986} añadido; K_c(α)=K_c(0)/cosα verificado (reducción de Ott–Antonsen: crecimiento −Δ+(K/2)cosα). |
| M-15 | resuelto | «fuerza adicional que confine las fases a {0,π}». |
| M-16 | resuelto | Etiquetas dentro de su subsección. |
| M-17 | persiste | R1-12. |
| M-18 | persiste | R1-26. |
| M-19 | persiste | R1-09. |

### E (02b, 02c, tabla)

| ID | Estado | Nota |
|---|---|---|
| E-01 a E-04, E-16, E-17, E-18 | resuelto por reescritura | 02c es ahora MOEA/D; el contenido señalado (5L_max, H̃, Jamieson, μ₁) ya no está. Fuera del alcance asignado; no se auditó 02c en profundidad. |
| E-05 | resuelto | La IFT se presenta como local y la pertenencia a la cuenca como (H3). Ver R1-01 para el cambio pendiente en (H3). |
| E-06 | resuelto | El apéndice usa Schwarz sobre F_β∈C² y aclara que Ξ∈C² no interviene. |
| E-07 | resuelto | Ya no figura «No se implementó». |
| E-08 | resuelto | (b-telescopia) escribe la derivada mixta ∂²E/∂λ_a∂θ_F. |
| E-09 | resuelto | «mitad del cuadrado de la distancia geodésica». |
| E-10 | resuelto | El teorema enuncia C³/C⁴ para cada tasa. |
| E-11 | persiste (parcial) | R1-27. |
| E-12 | persiste | R1-15. |
| E-13 | persiste | R1-16. |
| E-14 | persiste | R1-14. |
| E-15 | resuelto por reescritura, con nuevos faltantes | R1-22. |

### A (ap_deducciones y tabla)

| ID | Estado | Nota |
|---|---|---|
| A-01 | resuelto | (A2) se declara falsa sin sesgos ni entradas, con contraejemplo K cos(θ₁−θ_I) para el caso válido. |
| A-02 | persiste (reducido) | R1-03. |
| A-03 | persiste (reducido) | R1-04. |
| A-04 | resuelto | Se separa (T) del orden en ε; «impar ⇔ b̂_m=0 ∀m y constante nula». |
| A-05 | resuelto | Corrimiento absoluto O(c/√a), relativo O(c/a). Verificado: error de fase ≤ c²/a (cociente ≤1,1 en a=1,c=0,4 y ≤0,4 en el resto). |
| A-06 | resuelto | H·1=0 se obtiene derivando ∇E·1=0 respecto de θ_j. |
| A-07 | resuelto | «único distinto de la identidad que preserva {0,π}^n». |
| A-08 | resuelto | La correspondencia es hipótesis y no exige ausencia de ocultas; ver R1-24 para la redacción del cuerpo. |
| A-09 | resuelto en el alcance | El apéndice dice que la lectura por diferencias no queda cubierta; 03a no auditado. |
| A-10 | persiste | R1-05. |
| A-11 | persiste (a); resto resuelto | (a) R1-02; (b) condición homogénea (resuelto); (c) Tikhonov con horizonte finito explicitado (resuelto); (d) ε ya no se reutiliza (resuelto). |
| A-12 | resuelto | Existencia por IFT local (H2) y sección de existencia con coercividad; las cotas se verificaron. |
| A-13 | persiste | R1-13. |
| A-14 | resuelto | La frase ya no está. |
| A-15 | resuelto en lo esencial | Dec, D_g, a, μ, σ, h, R_U, Λ(χ), z están en la tabla; quedan residuos en R1-21 y R1-22. |
| A-16 a A-27 | no evaluados | Corresponden a ap_parametros y 04a, fuera de alcance. |

## 3. Verificados sin hallazgo

Cada demostración con su veredicto y la comprobación hecha.

| Elemento | Veredicto |
|---|---|
| `prop:estabilidad-espectral` (a), (b) | Correcto. Hessiana simétrica, solución lineal con e^{-ν_k t}, teorema de linealización y de inestabilidad. (c) correcto aunque sin ejemplo (R1-25). |
| Resultado de LaSalle citado en 02a (compacidad o coercividad) | Correcto; convergencia a un punto solo con críticos aislados, como dice el texto. |
| `def:ciclo-limite`, multiplicador unitario de Floquet | Correcto. |
| PRC, ecuación de fase reducida, ecuación adjunta, normalización Z·f=ω | Correcto (demostración de constancia pendiente, R1-04). |
| Promediado y Γ (ecs. promediado, gamma-promediada), dependencia solo de la diferencia | Correcto, deducido a mano con θ=ωt+θ̃_i. |
| Hipótesis (T) y truncación al primer armónico | Correcto: Z, u* de primer armónico y Π lineal en el segundo argumento dan Γ con primer armónico. |
| Γ impar y relación con b̂₁ | Correcto. |
| `prop:simetria-gradiente` | Correcta: lema de Poincaré en ℝ^N; derivadas cruzadas K_ij cos(θ_j−θ_i) y K_ji cos(θ_i−θ_j); E=−Σ_{i<j}K_ij cos. |
| Energía, gradiente en marco rotante, E_min=−K(N−1)/2 | Correcto; E_min comprobado numéricamente (N=8: −5,95 en ambas formas). |
| Campo medio r sin(Ψ−θ_i), K_c=2/(πg(0)), lorentziana 2Δ y r=√(1−K_c/K), gaussiana √(8/π)σ | Correcto. |
| Sakaguchi–Kuramoto: Γ=√(â²+b̂²) sin(Δθ−α) y relación de α con â, b̂ | Correcto. K_c(α)=K_c(0)/cosα correcto (Ott–Antonsen). No gradiente con α≠0 (jacobiana K_ij cos(Δ−α) frente a K_ji cos(Δ+α)). |
| Stuart–Landau → Sakaguchi–Kuramoto (cuerpo y `sec:ap-stuart-landau`) | Correcto. Constante c·sinα con suma sobre todos los j, c(1−1/N)sinα si j≠i; K=c; amplitud relativa O(c/a), absoluta O(c/√a). Verificado numéricamente con N=6, α=0,5: error instantáneo de θ̇ ≤ c²/a. |
| Hessiana como laplaciano con tierra, forma de Dirichlet, criterio de definitud | Correcto. Hessiana analítica coincide con diferencias finitas (error 5e-10). Criterio por componentes validado con contraejemplo de arista de peso nulo. |
| `teo:invarianza-pi`, H·1=0 | Correcto; H·1=0 comprobado numéricamente en un punto arbitrario (2e-16). |
| Compatibilidad con la codificación binaria | Correcto: ϑ(x)+π≡ϑ(1⊕x); τ₀=π único corrimiento no trivial que preserva {0,π}. |
| `teo:imposibilidad` (XOR sin sesgo, con lectura absoluta autodual) | Correcto como teorema condicional: la prueba usa solo la correspondencia (ap-hpi) y la autodualidad; no usa «sin sesgo». Los tres casos de Alcance son correctos; equivarianza con condición inicial acoplada comprobada (error 2e-15). Para condición inicial fija la correspondencia no está demostrada, como dice el texto. |
| Marco EP, lemas de envolvente (θ y β) | Correcto. |
| `thm:gradiente-ep` y prueba en ℝⁿ (IFT, derivadas de la rama, igualdad de cruzadas, evaluación en β=0) | Correcto bajo (H1)–(H3) (con la observación R1-01). Se usa continuidad de la rama más unicidad local de la IFT. |
| Tasas O(β) (un lado) y O(β²) (simétrico) | Correcto. Comprobado con una red de 2 entradas, 3 ocultas, 2 salidas, sesgos: errores del estimador de un lado 0,095; 0,047; 0,023; 0,012 (β=0,2…0,025, se divide por 2); simétrico 0,0165; 0,0042; 0,0011; 0,00027 (se divide por 4). Signos de (c6-grad-K) y (c6-grad-b) correctos. |
| Existencia en ℝⁿ por coercividad (β≥0 y β<0) | Correcto. |
| `sec:ap-ep-toro` ((A1), (A2)), variante de la demostración, `eq:ap-taylor` | Correcto: la derivada mixta de Ẽ es −β∂²C̃, O(β), y se integra a O(β²). |
| `lem:weyl` | Correcto (con R1-03 y R1-19): Weyl con ‖H_C‖₂≤1≤|𝒱_O|. |
| `prop:ep-omega` y prueba | Correcto, con signos de (ap-omega-lambda) y (ap-omega-i). Comprobado numéricamente con ω≠0 (|ω_i|≤0,2): errores del estimador de λ 4,7e-3; 1,2e-3; 3,0e-4 y de ∂Q/∂ω_i 3,3e-3; 8,3e-4; 2,1e-4 (cociente 4); con el signo contrario el error es ~2. Condición necesaria |ω_i|≤K_tot,i correcta. |
| MSF (`sec:ap-msf`) | Correcto (desacople modal, variedad de sincronización); ver R1-13 para «equivale». |
| EP continuo: telescopia, flujo λ̇, reglas \dot K_ij, \dot b_i, integración a la regla simétrica | Correcto. Telescopia exacta incluso con λ(t) variable (error de integración 1e-8…1e-4). Reglas con signos correctos. |
| Cocientes ϱ=0,86; 1,9; 15 y η/β=1,7; 3,8; 30 | Coherentes con la tabla de ap_parametros (η=0,6/β=0,35; 1,5/0,4; 3,0/0,1). |
| Estados estacionarios degenerados (esquinas {0,π}) | Correcto: en el primer ensayo con entradas 0,π y objetivos 0,π el gradiente de 𝓛 respecto de λ fue nulo (el equilibrio quedó en una esquina). |
| Reducción del tanque RLC a Kuramoto (`sec:ap-rlc`) | Correcta. Van der Pol, ω_ref, promedios (A/2, iωA/2, iω|A|²A/8), ecuación de envolvente, μ_ij=1/(2C₀R_ij), S=√(3g₃/(8C₀)), amplitud 2V⋆, fase con sin(·−φ)+sinφ. Verificado integrando el circuito completo y la envolvente con C₀=1, g₁=0,1, R=10: amplitudes 2,000 (circuito) frente a 1,995 (envolvente); desfase entre tanques 0,1004 frente a 0,1002. |
| Coherencia (H1)–(H3), (A1)–(A2), (Ω1)–(Ω3) entre cuerpo y apéndice | Idénticas salvo R1-01. |
| Referencias `\ref` y `\eqref` de 02a, 02b y apéndice | 0 indefinidas (main.log) y todas las etiquetas citadas existen. |
