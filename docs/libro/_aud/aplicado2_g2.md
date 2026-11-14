# Aplicado ronda 2, grupo 2 (02_fundamentos, 02a, 02b, 02c, ap_deducciones)

Verificaciones numéricas (scripts fuera del repo, `~/venvs/ds/bin/python -I`): contraejemplo de aristas entre salidas (3 de 3 redes con un solo mínimo por patrón y correspondencia en π); identidad exacta de la telescopia (residuo ≤ 3e-12 con ϱ de 0,01 a 30); cota ‖λ(t)−λ(0)‖ ≤ 2ϱ𝓜_E D y cota ‖θ^±(t)−ϑ^±(t)‖ ≤ (2ϱ𝓜_E²/ν₁)D (se cumplen mientras ν₁>0 a lo largo del camino; con ϱ=30 ν₁<0 y la hipótesis falla, como debe); relajación desde condición fija con λ cercano converge a la rama (error ≤ 2e-11). Compilación en copia del scratchpad: sin errores ni referencias indefinidas; `lint_tex.py`: 0 problemas en los cinco archivos.

| ID | Estado | Nota |
|---|---|---|
| Q1-01 | aplicado | (A2) incluye la cuenca de la condición inicial fijada; prueba nueva en `sec:ap-ep-toro`: bola de radio uniforme con hessiana ≽ν, invariancia por convexidad fuerte, dependencia continua del flujo en [0,T₀], y para β≠0 partida desde θ⁰(λ) dentro de la bola de θ^β(λ). |
| Q1-02 | aplicado | `thm:c6-gradiente` se enuncia bajo (A2) en λ₀ (con la cuenca); (H1)–(H3) se derivan, no son hipótesis. |
| Q1-03 | aplicado | Frase falsa sobre aristas entre salidas eliminada en 02a y ap; el ap añade que la unicidad no excluye aristas entre salidas. 04d l. 68 queda para su grupo. |
| Q1-04 | aplicado | Caso (a) reformulado: único mínimo local y convergencia a él; se explica que en el toro hay siempre otros puntos críticos (≥ M_F+1, Lusternik–Schnirelmann) y que la convergencia es para casi toda condición inicial si son no degenerados. |
| Q1-05 | aplicado | Título «lectura autodual», cuantificador explícito, aclaración de que una lectura que no distingue θ de θ+π no queda excluida; 02a idem. Es teorema. 04d: pendiente de su grupo («lectura absoluta» y «proposición»). |
| Q1-06 | aplicado | Una sola formulación: identidad exacta, `eq:b-deriva-lambda` (‖λ(t)−λ(0)‖≤2ϱ𝓜_E D) y cota de e = θ^±−ϑ^±, de donde (QE): 2ϱ𝓜_E² ≪ ν₁ (`eq:b-QE`). Más fuerte que lo pedido: la cota de e no usa Tikhonov ni sup‖θ̇‖; se retiró `eq:b-separacion`. |
| Q1-07 | no aplicado (fuera de grupo) | 03a l. 255 y 04a l. 355 son de otros grupos; la fórmula exacta está en `eq:b-QE`, sección `sec:b-condiciones`. |
| Q1-08 | aplicado | Hiperbolicidad en `def:ciclo-limite` (iii); fase asintótica C¹ citada a guckenheimer1983 solo para ciclo hiperbólico. |
| Q1-09 | aplicado | Párrafo duplicado fundido en uno. |
| Q1-10 | aplicado | (A1) se usa en 02b (convergencia de relajaciones), en `sec:ap-ep-toro` y en la fase libre del ap de EP continuo. |
| Q1-11 | aplicado | «Con ω_i=0» y nota de ω≠0 (F_ω no acotada) movidas al punto de uso en 02b. |
| Q1-12 | aplicado | «Si todos los puntos críticos de E son no degenerados…» (sillas y máximos). |
| Q1-13 | aplicado | «regularidad C⁴ de E en (θ_F,λ) y de C en θ_F». |
| Q1-14 | aplicado | Se añade que con ω≠0 la relajación debe seguir la rama de (F2) (estabilidad y cuenca). |
| Q1-15 | aplicado | ν₁ definido en `sec:b-condiciones` como cota inferior a lo largo de las trayectorias, en carta convexa. |
| Q1-16 | no aplicado (fuera de grupo) | Tabla de símbolos: grupo 4. Ver «Para el grupo 4». |
| Q1-17 | aplicado | Matriz fundamental Φ→𝐘(t); τ→τ₀ en 02a; marco rotante sin Ω; (Ω1)–(Ω3)→(F1)–(F3); M→𝓜_E. Semilla ς: otro grupo. El cambio de variable de 02a ya no usa τ. |
| Q1-18 | aplicado | «el promedio depende solo de la diferencia… cambio θ=ωt+θ̃_i (apéndice A, sección `sec:ap-promediado`)». |
| Q1-19 | aplicado | (R2) sin la desintonía. |
| Q1-20 | aplicado | Constante uniforme en compactos de 𝒲×𝒲_ω y |β|≤δ′. |
| Q1-21 | aplicado | H y ∇C definidos en 02b. |
| Q1-22 | aplicado | Cuantificador «para todo x∈{0,1}²» en la autodualidad (ap y 02a). |
| X1-23 | aplicado | 02_fundamentos reescrito. |
| X1-24, X1-25 | aplicado | 02a abre con la convención; la entrada x se define en la partición funcional. |
| X1-26 | aplicado | Un solo párrafo; frase huérfana eliminada. |
| X1-27, X1-28, X1-29, X1-30 | aplicado | |
| X1-31 | aplicado | Resto de función maestra eliminado. |
| X1-32 | aplicado | Ω eliminado en 02a y en ap (también X2-056). |
| X1-33 | aplicado | Se reformula XY y se elimina la oración de Ising. |
| X1-34 | aplicado | `\subsection{Síntesis de la sección}` con la oración añadida. |
| X1-35 | no aplicado | decisiones2: «sección» sirve para toda unidad bajo el capítulo. Sí se aplicó la regla «apéndice A, sección …» en las remisiones a unidades de apéndices. |
| X1-36, X1-37, X1-38, X1-39, X1-40 | aplicado | |
| X1-41, X1-42, X1-43, X1-44 | aplicado | |
| X1-45 | aplicado | Orden: formulación, osciladores, gradiente que se estima, limitaciones, BP, síntesis. |
| X1-46, X1-47 | aplicado | |
| X1-48 | no aplicado | Unidad aceptada por decisiones2. |
| X1-49 a X1-53 | aplicado | |
| X1-54 | aplicado | Mutante como 𝐪^mut (no 𝐦, para no chocar con el índice m de los objetivos ni con la máscara m_ij). |
| X1-55 | aplicado | «Síntesis de la sección» + `\subsection*{Síntesis del capítulo}` (sin etiqueta; `sec:sintesis-fundamentos` no se usaba); salvedad de MOEA/D movida. |
| X1-70 a X1-72 | no aplicado (fuera de grupo) | Tabla de símbolos: grupo 4. |
| X2-025 | no aplicado | decisiones2 fija el uso de «sección». |
| X2-026 (ApA) | aplicado | Cocientes remitidos a `sec:c6-descenso`; η/β se conservan. |
| X2-048 (ApA) | aplicado | «tanque RLC activo». |
| X2-050, X2-051, X2-052, X2-053 | aplicado | |
| X2-054, X2-055 | aplicado / sin cambio | 054 aplicado; 055: ς se mantiene como perturbación (decisiones2), semilla sin símbolo en otro grupo. |
| X2-056, X2-057, X2-058, X2-059, X2-060 | aplicado | |
| X2-061 | aplicado | Sección propia «Estados estacionarios degenerados con entradas en {0,π}» (etiqueta `sec:c6-integracion` sin cambio), antes de EP en tiempo continuo; `sec:b-implementacion` remite a ella. 03a y ApC: de otros grupos. |
| X2-062, X2-063, X2-064, X2-065, X2-066, X2-067, X2-068 | aplicado | 𝓝_i→𝓡_i en el ap (la tabla es del grupo 4). |
| X3-008, X3-009 | parcial | Teorema/proposición coherentes en el ap; etiqueta `sec:c6-integracion` es ahora una sección del apéndice. |
| V1-016, V1-017, V1-018 | parcial | En mis archivos: Ω, τ, M, ς resueltos; tabla: grupo 4. |
| V1-020, V1-021 | no aplicado / fuera de grupo | 020: decisiones2; 021: 03a. |
| X2-102 (02a) | aplicado | Semiancho lorentziano Δ→γ_L en 02a. |
| Fuera de mis archivos | pendiente de otros | «del jacobiana» y «resto de las épocas» están en ap_parametros (X2-069/070). |

## Para el grupo 4 (tabla de símbolos) y los demás
- Nuevos o cambiados: γ_L (semiancho lorentziano), 𝐘(t) (matriz fundamental), 𝓜_E (cota de ‖∂²E/∂λ∂θ‖), ν₁ (cota inferior de la hessiana a lo largo de las trayectorias en (QE)), 𝓡_i (resto de la ecuación del tanque), 𝐪^mut (mutante), τ₀ (corrimiento global), (F1)–(F3), (A1)–(A2) con cuenca, D(t), ϑ^±(t).
- (QE) en una sola fórmula: 2ϱ𝓜_E² ≪ ν₁ (ap. A, sección `sec:b-condiciones`, `eq:b-QE`), con 𝓜_E ≤ (2|ℰ|+M_F)^{1/2}. 03a y 04a deben remitir a ella sin segunda fórmula.
- 04d debe cambiar «lectura absoluta» por «lectura autodual (que distingue θ de θ+π)» y «proposición» por «teorema».
