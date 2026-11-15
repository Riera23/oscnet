# Cambios pendientes en archivos de otros agentes (cierre grupo 1)

Estos cambios requieren tocar archivos que no son del grupo 1 (anexos/ap_deducciones.tex, anexos/ap_experimentos.tex, capítulos 3 y 4). No se editaron.

## anexos/ap_deducciones.tex

- **A.4.2 (teorema de imposibilidad)**: reemplazar el enunciado por el corregido. Sea θ*(x) el estado leído; si θ*(1⊕x)=θ*(x)+π1 para todo x (A.17) y Dec cumple Dec(φ)+Dec(φ+π1) ≤ 1 para todo φ, entonces Dec(θ*(x)) ≠ x1⊕x2 para algún x. Demostración: con x=(0,1), XOR=1 implica Dec(θ*(x))=1 y Dec(θ*(1⊕x))=1, pero θ*(1⊕x)=θ*(x)+π1, así que la suma vale 2. Quitar «sin sesgos» del enunciado. El texto de 00_resumen, 01c, 02a (2.1.7.3) y 05 ya usa esta condición; el apéndice debe coincidir.
- **A.4 y F-08**: sustituir «la lectura absoluta es autodual» por el enunciado de la sección 2 (el ítem R-05 de cierre_g1.md ya lo hace en 2.1.7.3).
- **A.2.2 (promediado)**: «hiperbólico (hessiana no singular)» → «hiperbólico (sin autovalores de parte real nula; en el caso gradiente, hessiana no singular)». Revisar el «+O(ε²)».
- **A.3 (Stuart–Landau)**: la frase «se omite» debe citar \cite{fenichel1971} (ya agregado a referencias.bib).
- **A.1.2 (corolario 2.2.3)**: decir que vale para equilibrios exactos y remitir al horizonte finito de la sección 2.2.4; citar \cite{lusternik1934} para el toro (ya agregado a referencias.bib).
- **A.29**: 2η/β en Iris = 7,5, no 7,6.
- **A.5 (desplazamiento inicial)**: cadena de reducción del 11 % (cos θ4 = 1 − (J/b4)²/2 depende de J/b4; una carga que escala todos los acoplamientos de un nodo no mueve el mínimo). Derivar los pesos efectivos por nodo o llamar «estimación sin derivar» al 11 %. Unificar la posición de θ4 a 2,75 (hoy «±2,746»). Quitar la frase «La cuenta es compatible con la medida, pero no la demuestra» y dejarla aquí como única versión.

## anexos/ap_experimentos.tex

- **C.6 (solución explícita)**: «verificada numéricamente» → derivación cerrada: mixtos min_{θ3}E = −4|sin(θ4/2)|−cos θ4, mínimo −3κ, margen 3−2√2; (0,0): margen 9−2√17; (1,1): margen 5−2√5; márgenes positivos para todo κ>0 por homogeneidad. Verificar las cuentas antes de escribirlas. Los capítulos 1 (1.3.3) y 4 ya usan «márgenes calculados en forma cerrada» (1.3.3) o lo citan.
- **C.12**: encabezados 12.1, 12.2, 12.3, 12.6 sin texto; tablas C.11, C.12, C.13 y C.15 después de otras secciones. Poner párrafo y remisión, o borrar.
- **Tabla C.3**: 5/60 = 0,083 (Wilson 0,036–0,181), no 0,05 (verificar antes de escribir).
- **Referencia «tabla C.13 del apéndice C.12»** (C.12 es sección).

## capítulo 3 (03a, 03b)

- **3.1.3**: «la lectura absoluta es autodual» → enunciado de la sección 2. «Ambas variantes se entrenan con los mismos datos, particiones y semillas»: borrar o agregar el experimento de red plana sin conexión directa.
- **3.1.3 y 3.1.7 frente a 1.3.3**: 3.1.7 dice que la relajación de PyTorch no tiene prueba automática; 1.3.3 y 5.2 ya lo dicen así. Mantener la misma formulación.
- **3.1.5 y 4.4.5 (hiperparámetros)**: «No se hizo búsqueda sistemática de hiperparámetros.» en ambos.
- **3.1.6.2 (QE)**: borrar el párrafo y dejar una línea que remita a A.6 (A.6.3 y A.6.4 dicen que el entrenamiento de dos fases fija los pesos y no requiere QE).
- **3.1.6, 3.2.2.3, 3.2.4**: «EP de dos fases» → «EP con perturbación simétrica (una relajación libre y dos perturbadas)». 3.2.2.3 remite a A.7.6; debe ser A.7.4. Unificar la cifra de 3.2.4 con 3.2.2.3 (o borrar la sección repetida). Hipótesis de acoplamiento débil: «se cumple (c≈0,13) solo en XOR entrenada; en Iris (0,15–0,36) y la red del montaje (0,39) parcialmente; en MNIST-5 (1,7) no» (cifras de 03b, línea de c_i).
- **Entrada espacial y «ya en [0,1]»**: verificar con benchmarks/pareto_densidad_exactitud.py y aclarar.

## capítulo 4 (04a–04d)

- **4.1.1.5** («en 17 de las 20 semillas, una quedó en 0,5»): reescribir enumerando, con el mismo conteo que usa 5.1 (una semilla con exactitud de entrenamiento completa; 17 en el nivel 0,75; una en 0,5; una en 0,983 y una en 1,000). Verificado en 04a_software.tex.
- **4.1.1.3**: caso S = K14 s1 + K24 s2 + b4 = 0 (E no depende de θ4).
- **4.1.3.1 (10 clases frente a 5)**: cambian salidas, η (3→12), entrenamiento (1200→2400) y prueba (300→600). Salvedad.
- **4.1.4.1**: remite a «sección 3.1.2» (debe ser 3.1.3.1). **4.4.5**: remite a «sección 3.1.2» para normalización de Iris (debe ser C.8).
- **4.1.7**: 18 de 20 redes de XOR no resuelven la tarea; medir tolerancia sobre las dos que resuelven y sobre la solución explícita.
- **4.2.3.1 y 4.2.3.2 (tolerancias)**: 5 de 60 con lectura a 3 s en todos los lugares; borrar «entre 3 y 10» y la frase «lectura anterior al asentamiento»; la causa 0,6 rad como hipótesis.
- **4.4.3 (tolerancias y (3.13))**: con μ=20 s⁻¹ y |K|=1, el par se engancha si |Δω| ≤ 40 rad/s (0,63 % de desintonía de frecuencia, 1,3 % en C); con |K|=3, 1,9 %; ±5 % en C da hasta 5 % de desintonía entre tanques. Decirlo antes de presentar la medición pendiente.
- **4.4.1 (esquinas)**: la meseta es un tramo plano de L; descartar el sesgo por β finito.
- **4.4.4 (frecuencias naturales anclado)**: definir «anclado» como «todas las contribuciones alineadas con ϑr»; el enunciado es necesario, no suficiente.
- **4.4.5 (control ω=0)**: 0,841 frente a 0,848 «no se explicó»; el paso fijo de XOR (0,15) excede los óptimos de la tabla C.9 sin verificación de convergencia en Δt.
- **4.4 (apertura)**: «tres cuestiones» con cinco subsecciones.
- **Tabla 4.8 / 4.1.10**: los XOR con patrones exactos dan 0,688 (20), 0,6625 (40) y 0,658 (30): tres experimentos distintos, aclarar.
- **Cifras de asentamiento AND y OR**: verificar JSON NGSPICE_AND/OR y NGSPICE_E24 contra 4.2.4 y tabla 4.11.
- **Tabla 4.1 y B.3**: grilla 240×240 frente a 1440×1440; unificar tras verificar.
- **Posición de θ4**: unificar a 2,75 (4.2.3.1 dice «−2,74»; 3.2.2.3 y 4.4.3 «±2,75»; A.5 «±2,746»).
- **Asentamiento XOR en el circuito**: 2,197 s superan el horizonte T=12 del entrenamiento (16,8 unidades): mencionarlo.
- **Cadena «Se»**: 3.2.2.3 y 3.2.4 (ver arriba).

## Otros

- **Tabla de componentes (03b, tab 3.1)**: lista real de compra según la lista del montaje: 330 Ω×5, 180 Ω×3, ningún 510 Ω. Verificar contra la lista de componentes antes de cambiar.
- **Fuente de la tipografía del PDF (F-41)**: verificar con pdffonts si hay Type 3 sin mapa Unicode; si las hay, cambiar a T1 (lmodern). No es error de contenido.
- **Sobrecargas de símbolos (κ, q, K, ω, δ, σ, ρ, c, W, e) y tabla de símbolos**: decisión global. Los capítulos 1 y 2 usan c para Stuart–Landau; 3.2.4 usa c para carga; A.1.2 y A.6.1 usan r, ρ, ν no listados en la tabla.
- **«EP de dos fases» en 3.1.6 y 5.1**: 5.1 ya no lo usa (corregido en cierre_g1). Pendiente en 3.1.6.
