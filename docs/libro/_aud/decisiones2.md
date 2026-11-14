# Decisiones comunes, ronda de correcciones 2

Se leen junto con `decisiones.md` (siguen vigentes todas), `criterios_escritura.md` y los cinco informes de la segunda auditoría: `reaud_rigor.md` (prefijo Q1), `reaud_cifras.md` (V1), `reaud_redaccion_1.md` (X1: caps. 0–2 y 05), `reaud_redaccion_2.md` (X2: cap. 3 y apéndices A, B, C y tabla de símbolos), `reaud_redaccion_3.md` (X3: cap. 4). Cada agente edita SOLO los archivos de su grupo y aplica todos los hallazgos de esos informes que caen en ellos (buscar por contenido y frase, no por número de línea). Otros agentes editan los demás archivos en paralelo.

## Decisiones nuevas
- **Remisiones:** «sección» sirve para cualquier unidad numerada por debajo del capítulo (sección, subsección, subsubsección); «capítulo» solo para capítulos; «apéndice» para apéndices (también cuando se remite a una unidad dentro de un apéndice: «apéndice~A, sección …»). No se renombran etiquetas.
- **Hipótesis de frecuencias fijas:** (Ω1)–(Ω3) pasan a llamarse (F1)–(F3), para liberar Ω (frecuencia del marco rotante). Lo hacen los grupos 2 y 4 y toda referencia en el resto. Hipótesis (T), (QE), (H1)–(H3), (A1)–(A2) se mantienen; (A1) se elimina si no se usa.
- **Símbolos:** la perturbación sigue siendo `ς(t)`; la semilla del generador se escribe sin símbolo («semilla») en apéndice B y tabla. La deriva escalar común de frecuencia es `ω_c` en todos los capítulos y apéndices (en tabla: «desplazamiento común de frecuencia», no «desfase»). `δω_i` es la heterogeneidad de frecuencia respecto de la referencia y `Δω_12` la diferencia entre dos osciladores. Quitar de la tabla las filas obsoletas (ℓ_k, MSF/χ/Λ/σ_g, ξ si no se usa, 𝒢, Ẽ, C̃, 𝒲_0, H_E/H_C/H_FF, q(t), θ_0, k(β)); agregar los símbolos vigentes que faltan (Ω, 𝗄, 𝐠, ω_∘, 𝒦, τ, χ_k, cod, E_sb, ς, N_par, ϑ_r, m_ij, v).
- **(QE):** una sola formulación en todo el libro, la precisa que da el informe de rigor (Q1-06): la deriva acumulada de λ está acotada por la identidad exacta de la telescopia, con la condición 2ϱM² ≪ ν₁ (leer la derivación en `reaud_rigor.md` y comprobarla antes de escribirla); eliminar toda mención a (OM) y a «condiciones de masa» en cualquier capítulo.
- **Teorema de imposibilidad de XOR:** quitar la frase falsa «la unicidad exige ausencia de aristas entre salidas» (hay contraejemplo); el enunciado excluye solo lecturas autoduales y así debe decirse en título, cuerpo, 04d y 05; es teorema, no proposición.
- **MNIST-10:** se evaluó con red plana y con arquitectura espacial 13×13: 01c, OE3, 03a y todo lugar que diga «solo plana» se corrige (cifras en decisiones.md y en el capítulo 4). Iris con acoplamiento no negativo se menciona en una oración en 04a con remisión al apéndice C.
- **Corrida de 10 muestras de MNIST-5:** no existe en el libro; toda frase como «diez primeras muestras coinciden con ambos pasos» se reescribe: MNIST-5 se simuló solo con paso de 5 µs.
- **Montaje físico:** pendiente declarado con la fórmula única «`[pendiente: mediciones del montaje de XOR]`» (se unifica en resumen, 01c, 03b, 04, 05, apéndice C); sin frases que den por seguro el resultado de la medición.
- **Nombre de la biblioteca:** `oscnet` se nombra en el resumen y en 05 (y en el apéndice B si hace falta). La liberación queda para después del documento.
- **Afirmaciones que dicen más que los datos:** «sensibilidad alta» a la tolerancia (04b, 04d), «mantuvo la exactitud» (04c), «reproduce las decisiones del modelo de fase» (resumen, 01_introduccion, 05): reescribir con la cifra de acuerdo (Iris 0,925 de clase; MNIST-5 29 de 30) y sin exagerar. «Igualó» solo con intervalo; «no permiten estimar» la tasa de XOR contradice el 2 de 20 (Wilson 0,03 a 0,30).
- **Párrafos largos:** partir los de más de 200 palabras señalados; las síntesis van al final de la sección y cada una cubre lo que su título dice.
- Lo que un informe pida «confirmar con el autor» y no pueda resolverse con los datos: dejar el texto sin la afirmación dudosa y anotarlo en el registro (no inventar).

## Entregables de cada agente
1. Editar los .tex del grupo, con ediciones precisas.
2. Escribir `docs/libro/_aud/aplicado2_<grupo>.md`: tabla | ID | Estado (aplicado / no aplicado con motivo) | Nota | para TODOS los IDs de los informes que caen en sus archivos.
3. Verificar llaves y entornos balanceados. NO compilar en el directorio del libro (hay otros agentes editando): si hace falta compilar, hacerlo en una copia en el scratchpad.
4. Responder con 10 líneas: cambios importantes, qué no se aplicó y por qué, dudas para el autor.
