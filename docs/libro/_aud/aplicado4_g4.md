# Aplicado, ronda 4, grupo 4 (capítulo 4: 04_resultados, 04a, 04b, 04c, 04d; tabla_simbolos)

| Nota (borrador.tex) | Estado | Cómo se verificó |
|---|---|---|
| Reducir extensión sin quitar experimentos; quitar repeticiones de capítulos anteriores | parcial | 04d reducida de 28,8 a 16,6 kB (mismos experimentos, sin repetir cifras de 03a/04a). 04a recortada solo en la introducción (definiciones de muestras y de exactitud de entrenamiento, ya en 03a). 04a, 04b y 04c no se redujeron más: queda extensión por revisar. |
| Discusión muy reducida | aplicado | Reescrita con las mismas secciones y etiquetas (las que usan 02b y 05 se conservan); subsubsecciones de validez fusionadas. |
| Estilo IA, frases de texto generado | parcial | Se quitaron «aquí», «no X sino Y» en las secciones reescritas; no se revisó 04a/04b/04c párrafo por párrafo. |
| Comparación con retropropagación 2/1/1 con conexión directa | aplicado | `COMP_RETROPROPAGACION_XOR/resumen.json`: BP 1,000 en 8 semillas; EP media 0,6875, desvío 0,1157, mediana 0,750, mínimo 0,500, máximo 0,750 (verificado). En 04a, 04c y 04d. La tabla C.5 (apéndice, otro grupo) debe actualizarse con estas cifras y «2/1/1». |
| Sin «software»/«hardware» como nombre de sección o de arranque | aplicado | Arranque renombrado «inicialización de referencia» / «inicialización en reposo», descrito por su regla; título de síntesis de 04a cambiado. Quedan solo comentarios de cabecera de archivo y etiquetas. |
| Sin «E24» | aplicado | Resistores descritos como «valores comerciales». Las etiquetas `sec:c8-hw-e24` y `tab:c8-e24` quedan (no aparecen en el texto). |
| Sin «aquí» como muletilla | aplicado | 04a, 04d revisados; 04b y 04c sin ocurrencias. |
| Sin «plan de medición incremental» | aplicado | Sustituido en 04b por la descripción de las pruebas; el montaje lista las magnitudes a medir y la clasificación por patrón. |
| Montaje con valores comerciales: XOR 4/4, AND 4/4, OR 4/4 | aplicado | `NGSPICE_E24/resumen.json`: fases de salida XOR −0,025; −2,120; −2,119; −0,153; asentamiento máx. 0,91 s; AND y OR 4/4 con asentamiento máx. 0,33 s y 0,14 s. AND y OR usan pesos de la semilla 26 (`verificar_e24.py`). Tabla compacta en 04b. Sin nombres de archivo; sin variante b4 = 1/1,2. |
| Discusión y conclusiones: diseño ideal degenerado, redondeo casi degenerado (autovalor 0,03) | aplicado | 04d (sección de sustrato RLC y circuito). Autovalor recalculado en la ronda 3. |
| Pendiente único | aplicado | Solo `[pendiente: mediciones del montaje de XOR]` en 04b, 04d. |
| Comparación XOR en discusión y conclusiones con los valores nuevos | aplicado | 04d (alcance, comparación, síntesis). |
| Tabla de símbolos (decisiones de ronda 3) | aplicado | `R_F`, `R_A`, `R_B`, `\mathcal N`, `\rho_s`, `q`, `\Delta`, `D(t)`, `\theta_{\mathrm{ini}}`, `\mathbf{q}^{\mathrm{mut}}`, `\varkappa`, `\gamma_{\mathrm{L}}`, `K_{ij}` real con signo, `w_{ij}\in\R`. Pendiente: confirmar con el grupo 2 que `ap_deducciones` no usa `\varkappa_q`. |

Verificaciones: referencias `\ref` de los archivos del grupo resuelven contra todas las etiquetas del libro; `\begin`/`\end` balanceados. No se compiló en el directorio del libro.

## Pendientes no aplicados (ronda 3, de este grupo)

| ID | Estado | Motivo |
|---|---|---|
| F-22 (tabla 4.14 frente a 4.12) | no aplicado | No se leyeron los scripts de las dos configuraciones; la explicación de la caída 0,931 → 0,711 queda sin atender. |
| F-35 (repeticiones) | parcial | Se quitaron las de 04d y las definiciones de 04a; quedan la tabla C.1 y las repeticiones de paso y frecuencia libre entre 04b y 3.2.3. |
| F-29 (K = 3 por clases, Δω_12) | no aplicado en tablas de apéndice | No es de este grupo; en 04a y 04b no quedan `λ_mín` ni `Δω`. |
