# Decisiones comunes, ronda 4 (notas del autor en borrador.tex)

Fuente de instrucciones: `docs/libro/capitulos/borrador.tex`, que contiene las notas del autor. Es SOLO LECTURA: no se edita. Leer las notas de tu capítulo completas y aplicarlas, salvo que sean incompatibles con una decisión del autor de aquí. Si una nota pide algo que no se puede verificar con los datos del repositorio, no se inventa: se anota en el registro.

Mapa de notas en `borrador.tex` (líneas aproximadas):
- Capítulo 1 (introducción, motivación, antecedentes, propuesta): 1–61.
- Capítulo 2 (fundamentos): 62–102.
- Capítulo 3 (implementación): 103–204.
- Capítulo 4 (resultados): 205–211.
- Capítulo 5 (conclusiones): 212–217.

## Decisiones globales
1. **Arquitectura de XOR**: la red de referencia de XOR es **2 entradas, 1 oculta, 1 salida, con conexión directa entrada–salida** (7 parámetros). No aparece en ninguna parte del libro otra arquitectura para XOR. La comparación con retropropagación ya se reejecutó con esa topología: perceptrón 2/1/1 con conexión directa, 8 semillas, 1,000 en todas. EP en la misma topología, 8 semillas: media 0,688, desvío muestral 0,116, mediana 0,750, mínimo 0,500, máximo 0,750. Fuente: `experimentos/resultados/COMP_RETROPROPAGACION_XOR/resumen.json`. Los números de la tabla C.5 (apéndice C) y de las menciones de la comparación en los capítulos 1, 4 y 5 se actualizan con estos valores. No queda ninguna mención a «2/4/1» ni a «sin conexión directa» para XOR (salvo que se explique la variante explícita, que es de otra topología y que no se menciona en el capítulo 1).
2. **Vocabulario**: no usar «software» ni «hardware» como nombres de sección o de arranque. Donde estaba «arranque por hardware» se describe la regla de inicialización por su contenido (fase de la suma compleja de las entradas fijas y del sesgo, en el caso del oscilador de salida, solo las aristas directas y su sesgo). No aparece «E24» en el libro: los resistores se describen como valores de una serie comercial o por su valor nominal, sin nombrar la serie. No aparece «aquí» como muletilla. No aparece «plan de medición incremental».
3. **Sin nombres de archivo, carpeta ni script** en el cuerpo.
4. **Sin palabras de texto generado**: evitar estructuras simétricas en serie, la triada automática, «no X sino Y» como recurso, «en definitiva», «cabe destacar», «se vuelve», «un (sustantivo) que (…)». Frases directas, cada una con un sujeto concreto. La lista de chequeo de `criterios_escritura.md` aplica.
5. **Menos subsubsecciones**: integrar contenido en menos subsecciones cuando una subsección tenga un solo párrafo o dos.
6. **Remisiones por etiqueta**: en el texto no se escriben números de sección («3.1.8», «C.6») sino `\ref{}` con la etiqueta, para que los cambios de numeración no rompan el texto.
7. **Síntesis de cada sección**: solo contenido de esa sección. No nombrar cosas que no pertenecen a la sección.
8. **Pendiente**: solo `\textbf{[pendiente: mediciones del montaje de XOR]}`. Ningún otro marcador.
9. **Montaje físico de XOR**: construido en el IFIS, sin mediciones. Con los valores de la serie comercial de resistores (la red que se armó), la simulación en circuito decodifica los cuatro patrones (4 de 4) con paso de 5 µs y horizonte de 3 s; las fases de salida de los patrones mixtos son −0,025; −2,12; −2,119; −0,153 rad (XOR); asentamiento hasta 0,91 s. AND y OR con los mismos valores comerciales: 4 de 4 cada uno. Fuente: `experimentos/resultados/NGSPICE_E24/resumen.json`. En la discusión y conclusiones se dice que el diseño ideal tiene un mínimo degenerado en los patrones mixtos y que el redondeo de los valores comerciales lo elimina; el mínimo queda casi degenerado (autovalor 0,03). No se menciona la variante con b₄ = 1/1,2 mientras el autor no decida cambiar el diseño.
10. **Números de la comparación de XOR en la discusión y conclusiones** se dan como en el punto 1.
11. **Contribución y resultados en el capítulo 1**: el capítulo 1 no tiene resultados numéricos (ni en la contribución ni en los objetivos). Los resultados se dan en los capítulos 4 y 5.

## Entregables de cada agente
1. Editar solo los `.tex` de su grupo.
2. `docs/libro/_aud/aplicado4_<grupo>.md`: una fila por nota aplicada, con estado (aplicado / no aplicado con motivo) y cómo se verificó.
3. No compilar en el directorio del libro (los demás agentes editan). Si hace falta compilar, copiar a una carpeta del scratchpad.
4. Balance de llaves y entornos.
5. Resumen de 10 líneas: qué cambió, qué no y por qué, y dudas para el autor.
