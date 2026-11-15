# Cierre G3: apéndice A, apéndice C (C.10 a C.13 parciales) y tabla de símbolos

Alcance: `anexos/ap_deducciones.tex`, `anexos/ap_experimentos.tex` (solo C.10, C.11, C.12, C.9 y C.13 y sus cifras), `tabla_simbolos.tex`. No se editaron `capitulos/*.tex` ni `referencias.bib`. Compilación de verificación en copia del scratchpad (pdflatex + bibtex, sin errores ni advertencias de referencias). Balance de llaves y entornos: correcto en los tres archivos.

## Verificación numérica de la solución explícita (margen de energía)

Script propio: `scratchpad/margenes.py`. Energía con pesos K13=K23=3κ, K14=K24=κ, K34=−2κ, b3=2κ, b4=κ; lectura 1[cos θ4<0]; margen = mín. energía de estados mal decodificados − mín. de bien decodificados. Malla 2000×2000 y minimización Nelder–Mead desde 400 arranques.

| Patrón | Margen cerrado | κ=1 (malla / refinado) | κ=0,3 | κ=2 |
|---|---|---|---|---|
| (0,π), (π,0) | (3−2√2)κ | 0,171573 / 0,171573 | 0,051472 | 0,343146 |
| (0,0) | (9−2√17)κ | 0,75712 / 0,753789 | 0,226137 | 1,507577 |
| (1,1) | (5−2√5)κ | 0,53035 / 0,527864 | 0,158359 | 1,055728 |

Mínimo tras minimizar θ3: E_min(θ4) = κ[−4|sin(θ4/2)| − cos θ4] en los mixtos (comprobado por malla). Derivación cerrada en c=cos θ4: mixtos −2√(2−2c)−c; (0,0) −2√(17−8c)−3c; (1,1) c−2√(5+4c). Todas monótonas en [−1,1]; los extremos dan los márgenes. Posición de θ4 en la solución del montaje: arcsin(J/2) con J=1000/510 da θ4 = 2,7449 rad (2 decimales: 2,74; 3 decimales: 2,745).

## Registro de hallazgos

| ID | Estado | Verificación / motivo |
|---|---|---|
| Teorema A.4.2 (imposibilidad XOR) | aplicado | Verificado: 1[cos θ<0] no es autodual en cos θ=0 (ambos sumandos 0); sí cumple Dec(φ)+Dec(φ+π1) ≤ 1. Enunciado nuevo (A.17 + desigualdad sobre Dec) y prueba con x=(0,1) verificados. Se quitó «sin sesgos» del enunciado; el alcance dice que la correspondencia se sigue de la simetría solo sin sesgos. |
| F-08 «lectura absoluta autodual» | aplicado en A.4 | En 2.1.7.3 y 3.1.3 no se editó (otros capítulos): pendiente para su agente. |
| Convergencia a punto crítico (A.1.2) | aplicado | LaSalle da conjunto de críticos. Łojasiewicz no está en referencias.bib: no se cita; el apéndice dice que la convergencia a un punto particular no se afirma en general y que con (A2) sí converge al equilibrio libre. |
| Autorreferencia de 2.1.6.1 | aplicado en el apéndice | El texto 2.1.6.1 está en el capítulo 2 (no editado). El apéndice ahora dice lo que corresponde (con (A2) converge a punto; sin (A2), solo conjunto). Falta cambiar la remisión en el capítulo 2. |
| Promediado: hiperbólico | aplicado | Ahora: «sin autovalores de parte real nula; en el caso gradiente, hessiana no singular». No había «+O(ε²)» añadido en el apéndice: no era error aquí. |
| Stuart–Landau: persistencia de variedades | aplicado | Sin atribución: «resultado de la teoría de variedades invariantes», usado sin demostrar. Fenichel / Hirsch–Pugh–Shub no están en referencias.bib. |
| Lusternik–Schnirelmann (A.1.2, toro) | parcial | Se deja el nombre sin cita: no hay entrada en referencias.bib. Hace falta agregar la entrada y citarla. |
| Corolario 2.2.3 / horizonte finito | no era error del apéndice | El corolario está en el capítulo 2. A.1.2 no afirma horizonte finito. Sin cambios. |
| Solución explícita (márgenes) | aplicado en A.5 (ap_deducciones) | Derivación cerrada añadida en «Márgenes de la solución explícita» (sección de estados degenerados), verificada numéricamente (tabla anterior). Sigue pendiente en C.6 (ap_experimentos, fuera de mi alcance): «se verificó numéricamente para κ∈{0,3;0,5;1;2}» debe remitir a la derivación; los márgenes del texto de C.6 no contradicen la verificación. |
| Red sin oculta (4.1.1.3, caso S=0) | no en mi alcance | No editado. |
| 2η/β de Iris | aplicado | 7,6 → 7,5 (ϱ = 1,9 consistente con 7,5/4 = 1,875). ϱ=0,86 de XOR mantenido (3,4/4 = 0,85 con redondeo de η/β = 1,71). |
| Posición de θ4 (A.5) | aplicado | ±2,746 → ±2,745 (valor exacto 2,7449). Nota: el hallazgo pedía 2,75, pero el valor exacto redondea a 2,74 con dos decimales. 3.2.2.3, 4.4.3 (±2,75) y 4.2.3.1 (−2,74) deben decidir la misma cifra. |
| Estimación 11 % (A.5) | aplicado | Marcada como «estimación sin derivar»; se explica que la fórmula depende de J/b4 y que el corrimiento exige pesos efectivos por rama. |
| C.12.1, C.12.2, C.12.3, C.12.6: encabezados sin texto | aplicado | Párrafo y remisión a la tabla en cada una. Ruido: 2 de 20 redes con exactitud perfecta a σ=0; la media no mide tolerancia. |
| C.11 y C.10: K_ij = 1/N | aplicado | Quitado de captions y de la prosa repetida; queda una mención en la introducción de C.10 y otra en la de C.11. C.10: se quita la frase redundante de la prueba con K=1 (se mantiene la advertencia). |
| C.11: paso XOR 0,15 frente a C.9 | aplicado | Se agrega «No se verificó la convergencia en Δt de las corridas de XOR.» |
| Tabla C.9 (tab:c5-mapa) y C.13 | aplicado (C.9) / sin cambio (C.13) | C.9 sin «campo dividido por N» en el caption (queda en la intro de C.11). C.13: el caption ya dice que la media es sobre repeticiones de los cuatro patrones; no requirió cambio de cifras. |
| Sobrecargas de notación (tabla) | aplicado | r (radio de bola en A.1.2 y A.6.1), r_λ (antes ρ en A.6.1), ν (cota de convexidad en A.1.2, distinta de ν_k), q (QE, aparte de 𝐪), σ y σ_ω en filas separadas, K_tot y ρ_tot sin «rigidez» ambigua, cod = codificación antipodal, e^± y ϑ^± en A.6.1, c_i (carga RLC, distinta de c), Dec. |
| Iniciales de XOR (A.5, A.6) | aplicado | «desplazamiento inicial de referencia» (0,1 y −0,1 rad, valor de entrenamiento según ap_parametros); «inicialización por suma compleja» para los demás problemas. Los valores (0,05;−0,05) y (0,3;−0,2) quedan en ap_parametros para alcanzabilidad y relajación. |
| Frecuencia, tiempo, consumo, etc. | fuera de alcance | No editados. |

## Archivos tocados

- `anexos/ap_deducciones.tex`: teorema A.4.2 y su alcance; márgenes de la solución explícita; A.1.2 (convergencia); A.2 (hiperbólico); A.3 (persistencia); A.5 (inicial, θ4, estimación); A.6.1 (ρ→r_λ); 2η/β de Iris.
- `anexos/ap_experimentos.tex`: C.10 y C.11 (sin K=1/N repetido; nota de Δt); C.12 (párrafos en 12.1, 12.2, 12.3, 12.6); caption de C.9.
- `tabla_simbolos.tex`: filas añadidas (r_λ, ν, c_i, e^±/ϑ^±) y definiciones corregidas (r, ν_1, q, Dec, σ, σ_ω, cod, K_tot, ρ_tot, N_tr/e).
- `_aud/cierre_g3.md`: este registro.

## Pendientes para otros agentes

- C.6 (`sec:ap-xor-explicita`): cambiar la frase de verificación numérica por remisión a la derivación de A.5.
- Entrada en referencias.bib para Lusternik–Schnirelmann (sin entrada, no se cita).
- Capítulo 2: remisión autorreferente de 2.1.6.1; 2.1.7.3 y 3.1.3 con la frase de la lectura absoluta.
- Cifra de θ4: decidir 2,745 (3 decimales) o 2,74 (2 decimales) en 3.2.2.3, 4.4.3 y 4.2.3.1.
