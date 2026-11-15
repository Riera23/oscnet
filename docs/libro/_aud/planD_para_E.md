# Parte D: lista para el agente E (archivos de 02 y 01)

Estado: el agente D no edita 02 ni 01. Lo que sigue es lo que E debe hacer allí, con las etiquetas que D ya dejó.

## Demostraciones: cuerpo y apéndice

- **2.2.1.3 (estimador de EP).** La prueba completa ya está en el apéndice, en `\label{sec:ap-gradiente-ep}` (párrafo «Igualdad de las derivadas cruzadas»). Propuesta para el cuerpo (texto de Fable, sin cambiar el resultado): «Derivando ∂F_β/∂s (s^β(λ), λ) = 0 respecto de β y de λₐ se obtiene H_β ∂_β s^β = −∇C y H_β ∂_{λₐ} s^β = −∂_{λₐ}∇E. Entonces d/dβ [∂_{λₐ}E(s^β)] = −(∂_{λₐ}∇E)ᵀ H_β⁻¹ ∇C, y ∂_{λₐ}[C(s^β)] = −∇Cᵀ H_β⁻¹ ∂_{λₐ}∇E. Los dos segundos miembros coinciden porque H_β es simétrica.» Después, remisión a `\ref{sec:ap-gradiente-ep}`. En el cuerpo queda el resultado; en el apéndice queda la regularidad de la rama y las tasas.
- **2.1.2.2 (reducción de fase)** y **2.1.2.3 (promediado).** Las pruebas están en `\label{sec:ap-promediado}` (A.2). En el cuerpo, en tres pasos numerados (ver texto de Fable en el informe de auditoría). En el apéndice, D ya quitó «O(ε²)» de la ecuación lenta (`eq:ap-lenta`) y escribió «basta que sea hiperbólico». Hay que quitar también el «+O(ε²)» de (2.14) en el cuerpo, para que coincida.
- **2.2.2.5 (regla resultante, q, M_E, ν₁).** D ya tiene en `\label{sec:b-condiciones}` (A.6) la definición de q, M_E y ν₁ y la condición necesaria `eq:b-QE-necesaria` con las cifras (2η/β = 3,4; 7,6; 60; 240). Sustituir el texto de 2.2.2.5 por la remisión a `\ref{sec:b-condiciones}`, sin introducir q antes de definirla.

## Citas y enunciados

- **2.1.9.1 (Łojasiewicz, «resultado conocido»).** Quitar «resultado conocido» y no atribuir a obra alguna: la obra no está en `referencias.bib`. Escribir «por la desigualdad de Łojasiewicz, cuyo enunciado se usa sin demostración».
- **A.3 / A.2.2 (persistencia de variedades).** Ya corregido en el apéndice (sin atribución).
- **Cierre de 2.2.1 y párrafo posterior al teorema 2.2.1 (A-01, H3).** El apéndice ya dice que (H3) es la continuidad de la rama y que «la relajación sigue la rama». Usar el texto propuesto por Fable en 2.2.1 («Basta que la hessiana de E en s⁰(λ₀) sea invertible…»).
- **2.1.8.** Mover la solución explícita con sesgo fuera de 2.1.7.3 (texto propuesto por Fable).

## Referencias cruzadas que cambiaron de destino

- `\label{sec:c9-ep-bp}` está ahora al inicio de «Limitaciones» en 04d (la subsección de comparación con retropropagación se fundió en la lista de limitaciones). 02b, en la línea 319, lo cita: revisar que la frase siga siendo correcta.
- `\label{subsec:c7-identidad-omega}` no existe; la verificación de la identidad de EP con frecuencias fijas está en `\ref{tab:c7-identidad-omega}`. Si 02 la citaba, cambiar la remisión.
- `\label{sec:c9-omega}` y `\label{sec:c9-limitaciones}` siguen existiendo (04a y tabla_simbolos los usan).

## Capítulo 1 (si E lo toma)

- 1.2.4, final: la promesa de la comparación de familias de sustratos. El capítulo 5 ya no la promete (D la quitó): «Se eligió el tanque RLC activo porque cumple los requisitos que impone el formalismo (sección~\ref{sec:c8-seleccion})». Si 1.2.4 sigue prometiendo una comparación en 3.2, quitarla o decir que las demás familias no se compararon.
