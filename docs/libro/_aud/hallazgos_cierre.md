# Hallazgos de la auditoría de cierre (Fable, sobre PDF) — a verificar y corregir

Cada agente verifica cada ítem contra el texto actual (buscar por frase, no por número de línea) y contra los datos del repositorio cuando corresponda. Si el ítem es correcto, aplicar la corrección. Si no lo es, no tocar el texto y registrar el motivo. Registrar en `docs/libro/_aud/cierre_<grupo>.md`: ID, estado (aplicado / no aplicado con motivo / no era error), verificación.

## Rigor y demostraciones
- **Convergencia a punto crítico** (2.1.1.3, 2.1.6.1): LaSalle da el conjunto; «a un punto crítico» necesita Łojasiewicz (no enunciada). La referencia «sección 2.1.6.1» apunta a sí misma. Corrección: enunciar Łojasiewicz con cita, o limitar a conjunto de críticos; corregir la autorreferencia.
- **Promediado (2.14), A.2.2**: «hiperbólico (hessiana no singular)» vale solo en gradiente. Corrección: «hiperbólico (sin autovalores de parte real nula; en el caso gradiente, hessiana no singular)». Quitar «+O(ε²)» si no es resto del campo.
- **Stuart–Landau (2.28), A.3**: falta cita del teorema de persistencia de variedades normalmente hiperbólicas («se omite»). Citarlo.
- **Corolario 2.2.3 / A.1.2**: vale para equilibrios exactos; el horizonte finito está en 2.2.4. Citar Lusternik–Schnirelmann para el toro.
- **Teorema A.4.2 (imposibilidad de XOR)**: falso en cos θ=0 que la lectura 1[cos θ<0] sea autodual (en cos θ=0, Dec(θ)=Dec(θ+π)=0). Corrección: reemplazar por el enunciado: sea θ*(x) el estado leído; si θ*(1⊕x)=θ*(x)+π1 para todo x (A.17) y Dec cumple Dec(φ)+Dec(φ+π1) ≤ 1 para todo φ, entonces Dec(θ*_O(x)) ≠ x1⊕x2 para algún x. Demostración: x=(0,1), XOR=1 ⇒ Dec(θ*(x))=Dec(θ*(1⊕x))=1, pero θ*(1⊕x)=θ*(x)+π ⇒ suma 2. Contradicción. Quitar «sin sesgos» del enunciado (se usa por (A.17)). Corregir también F-08: sustituir «la lectura absoluta es autodual» en A.4, 2.1.7.3 y 3.1.3 por el enunciado de la sección 2.
- **Solución explícita (C.6, tabla 4.1)**: reemplazar «verificada numéricamente» por la derivación cerrada: mixtos min_{θ3}E = −4|sin(θ4/2)|−cos θ4, mínimo −3κ, margen 3−2√2; (0,0): margen 9−2√17; (1,1): margen 5−2√5; márgenes positivos para todo κ>0 por homogeneidad. Verificar las cuentas antes de escribirlas.
- **Red sin oculta (4.1.1.3)**: falta el caso S=K14 s1+K24 s2+b4=0 (E no depende de θ4). Agregar: con S=0, la salida queda en su valor inicial, igual para los cuatro patrones, y falla.
- **Tchebycheff (2.3.5)**: quitar «siempre que p* sea cota inferior» (no hace falta).
- **Condición necesaria (A.29)**: 2η/β en Iris = 7,5, no 7,6.

## Notación y referencias
- **Autorreferencia y referencias erróneas**: 4.1.4.1 remite a «sección 3.1.2» (es 3.1.3.1); 4.4.5 remite a «sección 3.1.2» para normalización de Iris (es C.8); 3.2.2.3 remite a A.7.6 (es A.7.4); «tabla C.13 del apéndice C.12» (C.12 es sección).
- **Sobrecargas**: κ (escala y mutación), q (cociente y genotipo), K (matriz y escala), ω (escalar y vector), δ (cota, desajuste, δω, δs), σ (ruido y dispersión), ρ/ϱ/ρtot/ρs, c (Stuart–Landau y carga), W (pesos y entorno), e (época y error). Además r, ρ, ν en A.1.2 y A.6.1 no están en la tabla de símbolos y chocan con r, ρ, ν1 de la tabla. Corrección: renombrar donde haga falta y completar la tabla.
- **«EP de dos fases»** (2.2.2.3, 3.1.6, 5.1): designa una libre y dos perturbadas. Corrección: «EP con perturbación simétrica (una relajación libre y dos perturbadas)».
- **Términos sin definir**: «codificación antipodal» (4.1.10.1, 4.1.10.2, 4.4.4); «lectura absoluta», «autodual», «diferencial» sin definición única; «rigidez» (Ktot y ρtot); «modelo de fase del sustrato RLC» (4.1.10) es el modelo de referencia con α=0 y σω=0: decirlo.
- **Estado inicial**: cinco nombres (3.1.2 «determinista» y «suma compleja»; 4.1.3 «de referencia»; 3.2.3 «condiciones iniciales nulas»; 4.2.5 «en reposo»; A.5 «desplazamiento inicial»). Corrección: una denominación por concepto. 3.1.2 dice que el circuito no ejecuta la regla, pero 4.2.5 simula Iris «con dos inicializaciones»: aclarar. Hay tres valores iniciales para XOR ((+0,1;−0,1), (0,05;−0,05), (0,3;−0,2)): decir cuál se usa en cada caso.
- **Números**: posición de θ4 («−2,74» en 4.2.3.1, «±2,746» en A.5, «±2,75» en 3.2.2.3 y 4.4.3) → unificar a 2,75 y verificar. 3.2.2.3 usa g0=500 y da 0,39; con 500 sale 0,40 (B.6 usa 513): verificar cuál es el valor usado. 4.1.1.5 «En 17 de las 20 semillas (una quedó en 0,5)»: reescribir enumerando.
- **Grilla de la tabla 4.1**: B.3 dice 240×240 para la tabla y 1440×1440 para la figura; 4.1.1.1 y la leyenda dicen 1440×1440. Verificar en el código (benchmarks o experimentos) y unificar.
- **Asentamiento AND y OR**: 1,33 s y 0,72 s (4.2.4, tabla C.3, paso 1 µs) frente a 0,33 s y 0,14 s (tabla 4.11, paso 5 µs). Verificar en los JSON de NGSPICE_AND/OR y NGSPICE_E24; declarar la definición de asentamiento y la diferencia.
- **Frecuencia / ωc≈0,28**: las corridas de 1 µs llevan un corrimiento implícito; 4.2 lo describe. Verificar y decirlo una vez.
- **Leyendas**: figura 4.4 (unidad de δmáx en rad, número de repeticiones); figura 4.5 (unidad de σω, épocas); figura 4.6 (unidad de α, épocas); tabla 4.8 («Entrenamiento» designa datos de entrenamiento; añadir fila de referencia de réplicas ruidosas sin restricción 0,773); tabla 4.11 («mayor tiempo de asentamiento entre oculto y salida» ambigua); tabla 4.1 (pasar la explicación de la grilla al texto).
- **Fuente de la tipografía del PDF** (F-41): verificar con `pdffonts` si hay fuentes Type 3 sin mapa Unicode y si «¿» se extrae mal. Si es así, cambiar a fuentes T1 (lmodern) para que el PDF sea buscable. No es un error de contenido.

## Consistencia de cifras y tolerancias
- **Tolerancias (4.2.3.2, tabla 4.12, 4.4.3, tabla C.3, 5, 04d)**: hoy hay 5 de 60 con lectura a 3 s, y en otros lugares «entre 3 y 10», «3 de 60, horizonte 0,6 s», y «lectura anterior al asentamiento». Corrección: 5 de 60 con lectura a 3 s en todos; borrar «entre 3 y 10» y la frase de lectura anterior. Tabla C.3: 5/60 = 0,083 (Wilson 0,036–0,181), no 0,05. Verificar el Wilson antes de escribirlo.
- **Candidato de 12 aristas** (resumen, 1.3.3): «igualó a la plana (0,872)» → «no se distinguió de la plana (0,872 frente a 0,862; diferencia 0,011, IC 95 % −0,051 a 0,072); se lo identificó con los datos de prueba».
- **Circuito, cadena causal** (4.2.3.1, 5, resumen): la causa 0,6 rad es hipótesis, no hecho. Corrección: decir que la causa no se aisló; en XOR con valores comerciales, 5 de 60 sorteos de tolerancia (±1 % resistores, ±5 % capacitores) decodifican; MNIST-5 con carga 1,7 y acuerdo de 29 de 30 contradice la explicación única por la carga.
- **Hipótesis de acoplamiento débil (3.2.4)**: «se cumple en XOR y, con margen menor, en Iris y la solución explícita». Corrección: se cumple (c≈0,13) solo en XOR entrenada; en Iris (0,15–0,36) y la red del montaje (0,39) parcialmente; en MNIST-5 (1,7) no.
- **Sección 3.2.4 frente a 3.2.2.3**: contradicción de cifras. Unificar con 3.2.2.3 o borrar la sección repetida.
- **Corrección de la cadena de A.5 (reducción de 11 %)**: cos θ4 = 1−(J/b4)²/2 depende de la razón J/b4; una carga que escala todos los acoplamientos del nodo no mueve el mínimo. Los pesos efectivos μij·ρj/ρi (A.7.4) rompen la simetría al orden c: contradice R3 y 3.2.1. Corrección: derivar pesos efectivos por nodo y recalcular, o llamar «estimación sin derivar» al 11 %.
- **Resumen**: fragilidad ante tolerancias (5 de 60) y corrimiento de 0,6 rad ausentes; normalización de Iris usa las muestras de prueba (la diferencia con la de entrenamiento es −0,011, sin distinguirse de cero). Agregar en una frase.
- **Tabla de componentes (3.1/tab 3.1 de 03b)**: lista «510 Ω: 3» y «330 Ω: 2», pero los 510 Ω se arman con 180+330. Corrección: lista real de compra: 330 Ω×5, 180 Ω×3, ningún 510 Ω. Verificar contra la lista de componentes del montaje antes de cambiar.
- **Tabla 4.8 / 4.1.10**: los XOR con patrones exactos dan 0,688 (20 semillas), 0,6625 (40) y 0,658 (30) con recetas idénticas: aclarar en el texto que son tres experimentos distintos y por qué difieren, o citar uno.
- **Cap. 4.1.6.1**: la proporcionalidad a κ es exacta salvo por el horizonte fijo de 60 unidades de t (el horizonte en τ=κt es 60κ): decirlo.
- **Cap. 4.1.1.5 (intervalos)**: «20 muestras de prueba» son réplicas ruidosas de 4 patrones: el tamaño efectivo es 4. Reportar solo el conteo de semillas con intervalo de Wilson sobre semillas.
- **4.1.7 (ruido en la fase de entrada)**: 18 de 20 redes de XOR no resuelven la tarea y no pueden perder exactitud: la media no informa tolerancia. Decirlo; medir tolerancia sobre las dos redes que resuelven y sobre la solución explícita.
- **4.1.3.1 (10 clases frente a 5)**: cambian salidas, η (3→12), entrenamiento (1200→2400) y prueba (300→600). Reescribir con la salvedad: no es solo el número de clases.
- **Asentamiento XOR en el circuito**: 2,197 s superan el horizonte T=12 del entrenamiento (16,8 unidades): mencionarlo.
- **4.4.4 (frecuencias naturales anclado)**: θi=ϑr+arcsin(ωi/Ktot,i) vale solo si todas las ramas del nodo tiran hacia ϑr; en general la rigidez efectiva es ≤ Ktot,i. Corrección: definir «anclado» como «todas las contribuciones alineadas con ϑr»; el enunciado es necesario, no suficiente.
- **Tolerancias y la ecuación (3.13)**: con μ=20 s⁻¹ y |K|=1, el par se engancha si |Δω|≤40 rad/s (0,63 % de desintonía de frecuencia, 1,3 % en C); con |K|=3, 1,9 % de frecuencia; ±5 % en C da hasta 5 % de desintonía entre tanques. Esto era previsible con (3.13): decirlo antes de presentar la medición. Para la medición pendiente, medir L y C de cada tanque y emparejar o ajustar; o subir μ. Decirlo en 4.4.3.
- **4.4.1 (esquinas)**: en una esquina exacta s_β=s_0, el gradiente es cero; EP estima bien ese cero; la meseta es un tramo plano de L, no un sesgo del estimador por β finito. Descartar esa causa en el texto.
- **4.4.5 (control ω=0)**: 0,841 frente a 0,848 «no se explicó». El paso fijo de XOR (0,15) excede los óptimos de la tabla C.9 (0,026–0,093) sin verificación de convergencia en Δt. Decirlo.

## Capítulo 5 (reescribir contra el capítulo 4)
- **Párrafo inicial y 5.1**: «la red aprende los cuatro problemas» con XOR en 0,773 (indistinguible de 0,75) y una semilla de entrenamiento completo en 20. «EP no siempre la encuentra» subestima (1 de 20 en entrenamiento, 2 de 20 en prueba). «El límite depende del problema y del entrenamiento más que de la representación básica» no tiene experimento que lo respalde: quitarla. Texto propuesto: «En simulación de fase, EP entrenó Iris (0,848; 30 semillas), MNIST con cinco clases (0,906; 30) y con diez (0,759; 10). En XOR, con la topología de referencia, la media fue 0,773 en 20 semillas, indistinguible de 0,75; una semilla alcanzó exactitud de entrenamiento completa. Un perceptrón de la misma topología, entrenado por retropropagación, alcanzó 1,000 en las 20. Existe una solución explícita con sesgo y EP no la encontró en 19 de 20 semillas; el experimento no aísla la causa.»
- **Teorema de imposibilidad en 5.1**: «delimita qué arquitecturas sin sesgo quedan fuera de XOR» sin las hipótesis. Texto propuesto: «Si los equilibrios de patrones complementarios difieren en π, ninguna red sin sesgo con lectura que cambie de clase al sumar π resuelve XOR (teorema A.4.2). La hipótesis no se demostró para la relajación desde un estado inicial fijo, y no se entrenó ninguna red sin sesgo.»
- **Fidelidad**: «La fidelidad depende de cuánto cambian los pesos efectivos con la carga…» es hipótesis presentada como hecho. Reescribir como en 4.2.3.1: la causa no se aisló.
- **Cap. 5 y cap. 1 (contribuciones)**: el capítulo 5 no coincide con la lista de contribuciones de 1.3.3 (teorema de imposibilidad, solución explícita, imperfecciones: faltan en 5.2). 5.2 dice «Se propuso un algoritmo» y 1.3.3 dice que modelo y algoritmo «no son propios». Los objetivos 5 (no idealidades) y 6 (retropropagación) no tienen conclusión. La pregunta de 5 (topología y sustrato) no coincide con la de 1.1 (topología, parametrización, fidelidad). Corrección: alinear 5 con 1.3.3 y con los objetivos.
- **Aportes (5.2)**: anáfora «Se desarrolló…» y abstracciones. Reescribir como lista corta: (1) solución explícita de XOR con sesgo, márgenes en forma cerrada y análisis del mínimo degenerado y de la silla con resistores comerciales; (2) prueba condicional de que ninguna red sin sesgo con lectura autodual resuelve XOR; (3) identidad del estimador simétrico de EP en el toro y con frecuencias fijas; (4) derivación del tanque RLC hasta Kuramoto con rama inversora y carga de amplitud, y su simulación en ngspice; (5) biblioteca oscnet. Sin resultados numéricos.
- **Trabajo futuro (5.3)**: «Llevarla a un sustrato físico sería el paso natural…» y «Estudiar esas variantes permitiría…» son frases hechas. Reescribir directo: «Sin implementar EP continuo no se sabe si funciona en un sustrato físico.»
- **Cierre (5.4)**: repite el capítulo y sobreestima. Texto propuesto: «Falta medir el montaje de XOR; hasta entonces, todas las cifras de circuito son de simulación.»
- **Oración de 5.2 «Queda preparada para su publicación como código abierto»**: afirmación de estado futuro; dejar «Queda para su publicación».

## Capítulo 2 (texto, no demostraciones)
- **2.1.9 «Cómputo con sistemas de energía»**: sin texto. Borrar la sección y su línea de índice, o escribir un párrafo.
- **C.12.1, C.12.2, C.12.3, C.12.6**: encabezados sin texto; las tablas C.11, C.12, C.13 y C.15 aparecen después de otras secciones. Poner un párrafo y la remisión a la tabla en cada una, o borrar.
- **2.2.5** coma antes de mayúscula: «…es una relajación, En principio…» → «…es una relajación; en principio…».
- **Referencias de la síntesis**: síntesis del capítulo 2 con «lo que sigue»; revisar.
- **Autorreferencias y síntesis** (E-09): «Síntesis del capítulo: La red de fases es un sistema gradiente …» repite el capítulo. Borrar.
- **2.2.5 y 2.1.9**: revisar que no queden autorreferencias.

## Capítulo 3 (texto)
- **3.1.3 y 3.1.7 / 1.3.3 y pruebas**: «pruebas automáticas de sus integradores» (1.3.3) frente a «la relajación de PyTorch no tiene prueba automática» (3.1.7) y al objetivo 2 («desarrollar y validar»). Los resultados de entrenamiento salen de ese integrador. Corrección: decir en 1.3.3 y en 5.2 que la relajación por lotes no tiene prueba automática de equivalencia (solo la implementación general).
- **3.1.6.2 (QE)**: «La regla supone que los pesos varían lento … (QE) no se verificó». A.6.3 y A.6.4 dicen que el entrenamiento de dos fases fija los pesos y no requiere (QE). Borrar el párrafo y dejar una línea que remita a A.6.
- **3.1.5 y 4.4.5 (hiperparámetros)**: «no se ajustaron contra la prueba» (3.1.5) frente a «no hay registro» (4.4.5). Corrección en ambos: «No se hizo búsqueda sistemática de hiperparámetros.»
- **3.1.3 «Ambas variantes se entrenan con los mismos datos, particiones y semillas»**: no hay resultado de red plana sin conexión directa. Borrar la oración o agregar el experimento.
- **Entrada espacial y «ya en [0,1]»**: verificar en benchmarks/pareto_densidad_exactitud.py (promedios de bloques 4×4 en [0,1]) y aclarar.
- **Subsecciones de una oración / secciones sin texto** en 3.x: revisar.

## Capítulo 1
- **Apertura**: ver sección 5 bis del prompt de Fable (la apertura ya fue reescrita; verificar que el texto actual no repita la pregunta).
- **Hoja de ruta (01_introduccion)**: «El capítulo 2 reúne…» repite las aperturas de cada capítulo. Dejar una sola.
- **1.3.1**: lista de seis «El primero es…» en prosa paralela. Pasarla a lista numerada.
- **Consumo**: la salvedad de que no se mide consumo aparece en 1.1, 1.3.2, 4.4.5 y «Alcance del problema». Dejarla en 1.3.2 y 4.4.5.
- **1.3.3**: «La contribución es un estudio del comportamiento de EP … y de los factores que lo limitan: …» → lista «(1) …, (2) …».
- **«Cuatro líneas de la literatura se desarrollaron en buena medida por separado»**: → «avanzaron casi sin contacto».
- **«Este trabajo toma el modelo y el algoritmo ya publicados y estudia tres cuestiones que esos trabajos no agotan»**: → «El modelo y el algoritmo son los publicados. El trabajo mide tres cosas que esos artículos no miden: …».
- **Resumen**: cadena de pasivas y autorreferencia («Se estudió…», «Se desarrolló…», «se aplicó…»). Reescribir en voz activa, directa, con una sola lista de cifras clave.
- **Contribución (1.3.3)**: «el teorema … quedó con las hipótesis» y «Esa correspondencia de equilibrios se cumple en tres casos»: quitar la lista de casos de la contribución (ya quitada, verificar).
- **1.2.5 «ausencia de antecedentes»**: afirmación de búsqueda; decir «en la búsqueda bibliográfica de este trabajo».

## Estilo (todo el libro)
- **Síntesis repetidas**: borrar las síntesis de sección que solo repiten el capítulo (2.2.6, 2.3.9, 4.1.13, 4.2.8, 4.4.13 donde existan); mantener una por capítulo, sin cifras nuevas.
- **Salvedades repetidas** («no se contrastó» ×8, «no se midió» ×8, «no se verificó» ×5, «Una hipótesis es» ×9, «compatible con» ×11): dejar cada salvedad una vez, en 4.4.5 o en el lugar donde se usa, y quitar el resto.
- **«Por eso» ×11 y «de modo que» ×18**: cortar en dos oraciones o variar. Ejemplo 4.1.1.5.
- **Negaciones de contraste**: «el aumento de la media es un desplazamiento … y no una mejora» (4.1.10.2) → «La media sube porque las 30 semillas pasan al nivel de 0,75». «La lectura es absoluta: la clase se decide por cuánto se alinea … no por diferencias entre fases» (3.1.2) → «La lectura es absoluta: la clase depende de la alineación de cada salida con la referencia».
- **«Se» en cadena**: 3.2.2.3 («Si el entrenamiento se repitiera en el circuito, se dejaría relajar…») → «Para entrenar en el circuito habría que dejar relajar…». Y 3.2.4 («Se eligió el tanque…») borrar o reducir.
- **Hipótesis duplicadas palabra por palabra**: «Una hipótesis es que romper la simetría…» en 4.1.10.2 y 4.4.4: dejar en 4.4.4.
- **Mismas cifras en 4.2.8, 4.3 (dos veces) y 4.4.3** (0,925, 29 de 30, «ausencia de diferencia no demuestra equivalencia»): una vez cada una.
- **Semiancho de 300 muestras** repetido en 4.1, 4.1.3 y 4.1.4.1: dejarlo en 4.1.
- **«La cuenta es compatible con la medida, pero no la demuestra»** en 3.2.2.3, 4.4.3 y A.5: dejarla en A.5 y remitir.
- **Apertura de 4.4.5** («Las limitaciones que siguen son las del trabajo tal como se midió…»): borrar.
- **Apertura de 4 «El capítulo responde si…»**: borrar la autorreferencia; ya reescrita en cierre previo, verificar.
- **4.4 abre con «tres cuestiones» y tiene cinco subsecciones**: anunciar las cinco o cambiar la frase.
- **Términos**: «rigidez», «lectura absoluta», «autodual», «diferencial», «EP de dos fases», «codificación antipodal» (ver sección de Notación).
