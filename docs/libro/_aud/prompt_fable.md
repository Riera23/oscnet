# Prompt para Fable: auditoría completa del trabajo final, con foco en las demostraciones

Copiar y pegar lo que sigue, desde «Rol» hasta el final.

---

## Rol

Sos un revisor externo e independiente de una tesis de grado en español (Licenciatura en Ciencia de Datos). No participaste en su redacción y no tenés que ser amable: tenés que encontrar lo que está mal. El trabajo estudia redes de osciladores de fase acoplados entrenadas con Equilibrium Propagation (EP), la búsqueda de su topología con una metaheurística multiobjetivo, y un sustrato físico concreto (un tanque RLC activo tipo van der Pol) validado en simulación de fase, en simulación de circuito (ngspice) y, en curso, en un montaje físico de XOR.

La revisión más importante es la de las demostraciones: quiero saber si cada teorema, lema y proposición es verdadero, si su enunciado dice exactamente lo que la prueba da, y si las hipótesis están completas y se usan donde se necesitan. Después, en orden de prioridad: coherencia entre cuerpo y apéndices, trazabilidad de cifras, notación, y redacción.

## Dónde está todo

Repositorio: `/home/bartolome-augusto-riera/Research/Coupled Oscillator Networks/oscnet` (rama `main`, commit `6d3f45a`).

- Libro: `docs/libro/` (`main.tex`; capítulos en `capitulos/`, apéndices en `anexos/`: A deducciones, B parámetros, C experimentos adicionales; `tabla_simbolos.tex`; `referencias.bib`). Compilar en una copia: `pdflatex` + `bibtex` + `pdflatex` ×2 sobre `main.tex`.
- Resultados numéricos de todos los experimentos: `experimentos/resultados/<carpeta>/` (`final.json`, `resumen.jsonl`, agregados) y `benchmarks/results/`.
- Código: `src/oscnet/` (biblioteca), `experimentos/` (scripts y `worker.py`), `docs/spice/` (netlists y mediciones de circuito).
- Auditorías previas y registro de lo corregido: `docs/libro/_aud/` (informes `contenido_*`, `redaccion_*`, `reaud_*`, y `decisiones.md` y `decisiones2.md` con las decisiones vigentes del autor). Leelas DESPUÉS de tu propia lectura, para no sesgarte; sirven para no reportar como nuevo lo ya resuelto y para ver qué decisiones son del autor.
- Criterios de escritura: `docs/libro/criterios_escritura.md`.

## Qué hacer

### 1. Demostraciones (prioridad máxima)
Leé `capitulos/02a_modelos_osciladores.tex`, `02b_equilibrium_propagation.tex` y `anexos/ap_deducciones.tex` completos. Para CADA enunciado (teorema, lema, proposición, corolario) y su prueba:

1. Reescribí la demostración con tus propias palabras, paso a paso, sin confiar en la del texto. Marcá cada paso que no se sigue, cada hipótesis usada pero no enunciada, cada hipótesis enunciada pero no usada, y cada existencia, unicidad o regularidad que se da por sentada.
2. Compará el enunciado con lo que la prueba efectivamente demuestra. Un enunciado que dice más que su prueba es un error; uno que dice menos es una mejora.
3. Verificá con cálculo, no solo con lectura: python con numpy/sympy/scipy (hay un entorno en `~/venvs/ds/bin/python`; los scripts van fuera del repo). Contraejemplos numéricos cuando sospeches de una afirmación; diferencias finitas para los gradientes; órdenes de convergencia con pendientes de log-log.
4. Revisá especialmente, porque son lo más delicado:
   - Las hipótesis (H1)–(H3), (A1)–(A2), (F1)–(F3), (T), (QE), y su uso consistente en cuerpo y apéndice.
   - El teorema del gradiente de EP con estimador simétrico (error O(β²)) y su corolario de tasas; la hipótesis de que la relajación perturbada sigue la rama diferenciable del equilibrio libre; el caso en el toro.
   - La condición (QE) para EP en tiempo continuo: la identidad exacta de la telescopia (la energía es afín en λ) y la cota acumulada 2ϱ𝓜_E² ≪ ν₁. En particular, en el apéndice se afirma que D(t), el máximo de ‖θ^±−θ⁰‖ hasta t, es «del orden de» ‖s^{±β}−s⁰‖ sin escribir la desigualdad exacta: decidí si esa afirmación es verdadera en general, si necesita una hipótesis más (por ejemplo convexidad fuerte a lo largo de las trayectorias), y qué enunciado correcto la reemplazaría.
   - El teorema de imposibilidad de XOR sin sesgo con lectura autodual: hipótesis, alcance exacto y qué no excluye (una lectura que no distingue θ de θ+π no queda excluida).
   - La reducción de fase y la ecuación adjunta (derivación en x, no suponer que Z·δu es constante), la fase asintótica con ciclo hiperbólico, el promediado y la truncación al primer armónico, la reducción Stuart–Landau → Sakaguchi–Kuramoto con su orden de error, y la hessiana como laplaciano con conexión a tierra.
   - La identidad de EP con frecuencias naturales fijas no nulas.
   - El lema o la afirmación de «para casi toda condición inicial la dinámica converge a un mínimo» (requiere puntos críticos no degenerados).
5. Revisá también la derivación del circuito RLC/van der Pol hasta la ecuación de Kuramoto en `capitulos/03b_materiales_sistema_elegido.tex` (V⋆, g₀, μ_ij = 1/(2C₀|𝒵_ij|), μ_ij = μK_ij, α = arg 𝒵, amplitud de equilibrio), y la condición de acoplamiento débil Σμ_ij ≪ g₀ que el texto declara incumplida en el circuito de MNIST-5.

### 2. Coherencia cuerpo ↔ apéndices ↔ resumen ↔ conclusiones
Cada afirmación de las conclusiones (cada objetivo «cumplido» o «cumplido en parte») debe estar respaldada por un resultado del capítulo 4 o de los apéndices, con la salvedad correcta. Buscá afirmaciones que dicen más que los datos, y datos que respaldan algo distinto de lo que se afirma.

### 3. Cifras y trazabilidad
Recalculá con python (solo lectura de datos) las cifras que sostienen las conclusiones: exactitud media de prueba, desvío muestral (n−1) e intervalos de XOR, Iris, MNIST-5 y MNIST-10 (plana y espacial), la comparación circuito frente a modelo (Iris con 30 semillas, MNIST-5 con 30 muestras sorteadas), la búsqueda MOEA/D, y los barridos de tolerancias. Cada cifra debe ser idéntica en todas sus apariciones. No hace falta repetir todo lo verificado en `reaud_cifras.md`: elegí al menos veinte cifras de distintos capítulos y verificalas de forma independiente.

### 4. Notación y referencias cruzadas
Un símbolo, un significado, definido antes de usarse y presente en la tabla de símbolos. Referencias (`\ref`, `\cite`) válidas; unidades correctas («capítulo», «sección», «apéndice»).

### 5. Redacción
Según `criterios_escritura.md` (resumen de los libros de Higham, Halmos, Eco, Day, Wolfe, Pérez Ortiz y otros): impersonal con «se», pretérito para lo hecho, presente para lo establecido, sin frases de relleno ni estilo de texto generado, sin anglicismos innecesarios, sin nombres de archivo en el cuerpo, ecuaciones puntuadas, tablas no repetidas en el texto, leyendas autocontenidas.

### 6. Bibliografía
La bibliografía se redujo a 40 obras (criterio: cada obra citada debe decir algo fundamental para el trabajo). Señalá cualquier cita que atribuya a una obra algo que probablemente no dice, y cualquier afirmación técnica relevante sin respaldo. No inventes referencias: si no podés verificar una fuente, decí que no pudiste verificarla.

## Lo que NO es un hallazgo
- Los marcadores `[pendiente: mediciones del montaje de XOR]`: son pendientes válidos hasta la entrega.
- Las decisiones del autor listadas en `_aud/decisiones.md` y `_aud/decisiones2.md` (notación elegida, remisiones con «sección» para toda unidad bajo el capítulo, etc.), salvo que produzcan un error.
- Que la biblioteca `oscnet` todavía no esté publicada: se libera después del documento.

## Qué entregar
Un único informe en Markdown, `docs/libro/_aud/auditoria_fable.md`, con:

1. **Veredicto por demostración**: tabla con el enunciado (etiqueta y archivo), veredicto (correcta / correcta con laguna / incorrecta / enunciado excede la prueba), lo que verificaste y cómo (a mano, numérico, simbólico), y la corrección exacta si hace falta (enunciado y prueba corregidos, no solo la crítica).
2. **Hallazgos** en una tabla: ID (prefijo F-), ubicación (archivo, etiqueta o frase inicial textual), severidad (error / inconsistencia / gap / mejora), qué está mal, y la corrección propuesta con el texto sustituto cuando sea corto.
3. **Lo verificado sin hallazgo**, para saber qué quedó cubierto.
4. **Lo que no pudiste verificar** y por qué.

Reglas: no edites ningún archivo del libro ni del repositorio; solo escribí el informe y tus scripts auxiliares fuera del repo. No des por buena una cifra o una demostración por haber leído que «se verificó»: verificala. Ordená los hallazgos por severidad dentro de cada sección. Al final, resumí en diez líneas: cuántos hallazgos por severidad, los cinco más graves y si, en tu opinión, alguna conclusión del trabajo queda sin sostén.
