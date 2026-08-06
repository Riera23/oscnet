# Informe técnico — A2.1 (solver numérico) y A2.1.2 (paso de integración)

Este informe documenta la selección del solver numérico para `oscnet`
(A2.1) y el análisis de paso de integración adaptativo/óptimo (A2.1.2), con
evidencia numérica reproducible (`benchmarks/solver_benchmark.py` y
`benchmarks/step_analysis_report.py`; resultados crudos en
`benchmarks/results/*.json`, gráficos en `benchmarks/results/*.png`).

## 1. Selección del solver (A2.1)

### 1.1 Alternativas comparadas

- **CasADi + CVODES** (SUNDIALS): paso adaptativo BDF/Adams, diferenciación
  algorítmica exacta del campo vectorial construido simbólicamente (SX).
- **scipy `solve_ivp`**: `RK45` (explícito, no-stiff), `Radau` (implícito,
  stiff), `LSODA` (cambia automáticamente entre Adams y BDF).
- **diffrax (JAX)**: `Dopri5` con control de paso PID, implementación
  independiente y compilada JIT (ver `experiments/jax_models.py` y decisión
  de diseño #1 más abajo).
- Se consideró un RK4 de paso fijo hecho a mano como control de sanidad de
  bajo nivel; se usa en A2.1.2 (`core/step_analysis.py`), no como candidato
  de backend por defecto (un método no-adaptativo no es razonable como
  integrador general de la librería).

### 1.2 Tiempo de cómputo vs. N

Barrido N ∈ {10, 50, 100, 500}, más N=2000 solo para scipy/diffrax (ver
§1.5). `t_span=(0,10)`, 50 puntos de salida, `rtol=1e-8, atol=1e-10`.
Máquina: Windows, AMD Ryzen 9 7900X (ver recursos del proyecto en
`docs/informe.tex`).

| N    | CasADi (s) | scipy RK45 (s) | scipy Radau (s) | scipy LSODA (s) | diffrax (s) |
|------|-----------:|---------------:|----------------:|----------------:|------------:|
| 10   | 0.055      | 0.097           | 0.210           | 0.027           | 10.97 *     |
| 50   | 0.523      | 0.633           | 5.186           | 0.619           | 2.96        |
| 100  | 3.160      | 2.175           | 41.998          | 4.562           | 3.40        |
| 500  | **405.09** | 68.89           | *omitido*       | *omitido*       | 4.70        |
| 2000 | *omitido*  | 58.29 †         | *omitido*       | *omitido*       | 8.75        |

\* incluye el costo de compilación JIT de diffrax (primera llamada del
proceso); en llamadas subsiguientes ese costo desaparece, como se ve en
N=50 (2.96s) siendo menor que N=10 (10.97s).
† este punto usa un RHS vectorizado a mano en numpy puro, no el backend
`"scipy"` de la librería (que reutiliza el campo vectorial evaluado por
CasADi) — ver §1.5 para la distinción y por qué importa.

**Radau/LSODA se omiten en N=500/2000**: son métodos implícitos y scipy
estima su Jacobiano numéricamente (N evaluaciones extra del RHS por cada
actualización de Jacobiano); cada una de esas evaluaciones paga además el
costo de despacho de una `casadi.Function`, así que el costo se compone
mal. Verificado experimentalmente: `Radau` a N=500 no terminó en 40s
(se abortó explícitamente durante el desarrollo del benchmark). Esto no es
una limitación de Radau en general, sino de esta combinación específica
(Jacobiano estimado numéricamente sobre un RHS ya de por sí costoso).

**Hallazgo principal**: a N=500, CasADi tarda ~405s vs. ~4.7s de diffrax
(~86x) y ~69s de scipy RK45 (~6x). La construcción simbólica densa de
CasADi (grafo de expresión O(N²): cada `sin(θ_j-θ_i+α)` es un nodo
distinto) domina el costo total, no la integración en sí — consistente con
la predicción cualitativa de que un enfoque basado en grafos de expresión
escala peor que evaluación vectorizada por arrays (numpy/JAX) a N grande.

### 1.3 Error global vs. referencia de alta precisión

Referencia: scipy Radau con `rtol=atol=1e-12`. Solo se computó para N ∈
{10, 50, 100} — a N=100 la referencia sola ya cuesta ~40s y escala mal; los
puntos N=500/2000 **no se computaron** (decisión explícita, no un recorte
silencioso).

| N   | CasADi     | scipy RK45 | scipy Radau | scipy LSODA | diffrax    |
|-----|-----------:|-----------:|------------:|------------:|-----------:|
| 10  | 1.35e-06   | 5.20e-07   | 8.7e-09     | 1.7e-07     | 2.71e-05   |
| 50  | 3.23e-07   | 1.43e-06   | 1.6e-08     | 7.8e-08     | 4.91e-05   |
| 100 | 3.13e-06   | 1.15e-06   | 2.9e-08     | 9.6e-08     | 4.04e-05   |

Nota: Radau/LSODA muestran el menor error porque comparten familia de
método (implícito) con la propia referencia (Radau a 1e-12) — esta cercanía
metodológica infla su ventaja aparente, no es evidencia de que sean
"más precisos" en un sentido absoluto e independiente del método de
referencia elegido. diffrax, con `rtol=atol=1e-8` nominal, muestra un error
real (~2-5e-5) considerablemente mayor que su tolerancia nominal sugeriría
frente a CasADi/scipy al mismo rtol nominal — posiblemente por diferencias
en cómo `Dopri5`+`PIDController` interpreta esas tolerancias frente a
CVODES/LSODA. Esto se reporta como hallazgo cuantitativo, no se explica en
profundidad (fuera de alcance de A2.1).

### 1.4 Validación cruzada CasADi/CVODES vs. scipy Radau (tolerancia estricta)

A N=10, `rtol=atol=1e-12` en ambos: diferencia máxima = **9.29e-10**. Dos
implementaciones independientes de métodos implícitos coinciden a esta
precisión — evidencia fuerte de correctud del campo vectorial simbólico
(ver también `tests/test_cross_integrator_agreement.py`).

### 1.5 Nota importante sobre el backend `"scipy"` de la librería

El backend `"scipy"` de `OscillatorNetwork.solve()` reutiliza el mismo
campo vectorial evaluado por CasADi (`core.integrators.get_rhs_numpy`),
para tener una única fuente de verdad de la dinámica compartida entre
ambos backends de primera clase. Esto significa que a N grande, el backend
`"scipy"` de la librería **hereda el mismo costo de despacho por llamada de
CasADi** que el backend `"casadi"` — la comparación de tiempos en §1.2 para
scipy usa esta ruta. El punto N=2000 marcado con † usa en cambio un RHS
escrito a mano en numpy puro (fuera de la librería, solo para este
benchmark), para mostrar lo que una implementación vectorizada honesta
puede lograr: ~58s a N=2000, similar en orden de magnitud al costo a N=500
vía CasADi (69s) pero a 4x el tamaño del sistema. Esto es una limitación
conocida del backend `"scipy"` tal como está implementado hoy (documentada
en el README), no un defecto de scipy en sí.

### 1.6 Conservación de invariantes

Red de N=20, K simétrica aleatoria, ω=0, `t_span=(0,50)`. Centroide de fase
`Σθ_i` (invariante exacto teórico, ver derivación en
`tests/test_energy_conservation.py`):

| Backend      | Deriva del centroide |
|--------------|----------------------:|
| CasADi       | 2.89e-14              |
| scipy RK45   | 7.11e-15               |

Ambos backends conservan el invariante hasta el error de redondeo de punto
flotante — resultado esperado y confirmado, no solo asumido.

### 1.7 Régimen rígido (cerca de sincronización) vs. acoplamiento débil

N=50, `t_span=(0,20)`, ω fija:

| Régimen                    | pasos CasADi (nsteps) | evaluaciones RHS scipy RK45 (nfev) |
|-----------------------------|----------------------:|------------------------------------:|
| Débil (K=0.2)               | 190                   | 218                                  |
| Fuerte/cerca-sync (K=8.0)    | 289                   | 752                                  |

El régimen de acoplamiento fuerte requiere más pasos/evaluaciones en
**ambos** backends — el colapso hacia sincronización completa introduce una
fase transitoria de curvatura alta (aunque el atractor final sea "plano").
Esto matiza la hipótesis ingenua "cerca de sync siempre es más fácil": lo
que se observa aquí es que el *tránsito* hacia el atractor sincronizado
bajo acoplamiento fuerte es más exigente que el régimen débil, incluso
cuando el propio atractor final tiene gradiente de energía nulo. Ver
además §2 para el análisis fino de h(t) a lo largo de una única
trayectoria, que muestra esta dinámica con más detalle temporal.

### 1.8 Facilidad de diferenciación (nota cualitativa)

**CasADi**: Jacobiano/gradiente simbólico exacto disponible "gratis" sobre
el mismo grafo usado para integrar (`casadi.jacobian`/`casadi.gradient`),
ya explotado en `core/step_analysis.py` y `observables/energy.py`.
**diffrax/JAX**: diferenciable vía `jax.grad`/`jax.jacfwd`, incluyendo
backprop a través de la propia resolución del ODE — no se ejerció
numéricamente en este benchmark (nota cualitativa únicamente, consistente
con la decisión de no promover diffrax a backend de primera clase, ver
§1.9). Esta capacidad es la razón por la que diffrax queda como candidato
natural si en A3+ se necesita optimizar K_ij por descenso de gradiente
end-to-end a través del solve.

### 1.9 Conclusión: elección del backend por defecto

**CasADi/CVODES es el backend por defecto** de `OscillatorNetwork.solve()`
para N pequeño-a-moderado (hasta unos cientos), porque da AD exacto del
campo vectorial "gratis" (usado extensivamente en A2.1.2 y en
`observables.energy`) y paso adaptativo BDF/Adams robusto. **scipy queda
como segundo backend de primera clase**, usado tanto para validación
cruzada como fuente de la traza de pasos aceptados (§2). **diffrax/JAX no
es un backend de `solve()`** (ver decisión de diseño en el código): mantener
dos implementaciones simbólicas paralelas de cada modelo sería una carga de
mantenimiento permanente para el beneficio que aporta hoy; sí es claramente
preferible a CasADi para N grande (cientos-miles) cuando no se necesita AD
exacto vía CasADi específicamente, y es el candidato natural para promover
a backend de primera clase si el trabajo futuro (A3+) requiere
backprop-through-ODE end-to-end.

## 2. Análisis de paso de integración (A2.1.2)

### 2.1 h(t) vs. coherencia inicial r(0)

N=30, K=3.0 (all-to-all), ω=0, condiciones iniciales muestreadas de una
distribución von Mises con concentración ajustada para lograr un r(0)
objetivo (ver `kappa_for_r0` en `benchmarks/step_analysis_report.py`).

El gráfico `benchmarks/results/step_h_vs_t_by_r0.png` muestra, para las 6
trayectorias, que **h(t) crece monótonamente a medida que el sistema se
aproxima a la sincronización completa** (todas las trayectorias convergen a
r≈1 bajo esta ω=0, K=3.0), independientemente de su r(0) inicial — las
trayectorias que parten más lejos de la sincronización (r0 bajo) tardan más
en tiempo *t* en alcanzar el régimen de paso grande, pero todas lo
alcanzan. Esto **confirma cualitativamente** la hipótesis "cerca de
sincronización, el campo se aplana y el paso adaptativo crece".

**Resultado más matizado de lo esperado**: el resumen escalar "h medio
sobre toda la trayectoria" (tabla abajo) **no** muestra una tendencia
monótona limpia con r(0) — porque promediar sobre toda la trayectoria
mezcla la fase transitoria de paso pequeño con la fase final de paso
grande, y ambas fases tienen duraciones distintas según qué tan lejos
parte cada trayectoria. La curva h(t) es la evidencia real; el promedio
escalar es una simplificación demasiado agresiva. Esto se documenta
explícitamente como una limitación metodológica del resumen agregado, no
como una refutación de la hipótesis.

| r(0) objetivo | r(0) logrado | h medio | radio espectral en θ(0) |
|---------------:|---------------:|---------:|--------------------------:|
| 0.00 | 0.214 | 0.221 | 1.68 |
| 0.20 | 0.315 | 0.129 | 1.65 |
| 0.40 | 0.412 | 0.142 | 1.81 |
| 0.60 | 0.703 | 0.195 | 2.09 |
| 0.80 | 0.875 | 0.188 | 2.62 |
| 0.95 | 0.943 | 0.169 | 2.83 |

(Nota: r(0) logrado se desvía del objetivo por fluctuaciones de tamaño
finito a N=30, esperable para r(0) bajo — reportado, no ocultado.)

### 2.2 Relación con el radio espectral del Jacobiano

El radio espectral de `∂f/∂θ` en θ(0) (columna derecha arriba, calculado
con AD exacto de CasADi) **crece** con r(0) en este barrido — lo cual a
primera vista parece contradecir "cerca de sync el sistema es más plano".
La resolución: el radio espectral en el instante θ(0) mide la rigidez
*local e instantánea* en ese punto específico, mientras que la hipótesis
sobre h(t) es sobre el comportamiento *asintótico* cerca del atractor. Un
r(0) alto significa que θ(0) ya está cerca de un clúster de fases, pero
*no* garantiza que θ(0) esté cerca del punto fijo estable específico hacia
el que converge esta red con esta ω — de hecho, un clúster de fases
casi-sincronizado pero desplazado del punto fijo puede tener curvatura
local alta (mayor radio espectral) precisamente porque está siendo
"empujado" fuertemente hacia el atractor. La relación entre paso adaptativo
medio y radio espectral en θ(0) (gráfico
`step_h_vs_r0_and_spectral_radius.png`, panel derecho) es no monótona en
este barrido, consistente con esta lectura.

**Conclusión honesta**: la relación cuantitativa entre h_efectivo y el
radio espectral en el *instante inicial* es más débil/ruidosa de lo que una
lectura ingenua de la hipótesis sugeriría; la relación entre h(t) y la
*proximidad instantánea al atractor a lo largo de la trayectoria* (no solo
en t=0) es la que se confirma limpiamente en el gráfico de §2.1. Esto se
reporta como resultado demostrado (la forma de h(t)) vs. conjetura a
validar (una relación simple y monótona entre radio espectral en t=0 y h
medio agregado, que este barrido no confirma de forma limpia).

### 2.3 Mapa 2D h_óptimo(r0, ||K||)

N=10 (deliberadamente pequeño — cada celda requiere una referencia Radau a
tolerancia estricta más una búsqueda por bisección sobre soluciones RK4 de
paso fijo), grilla 4×4 = 16 puntos, ε=1e-4, búsqueda de h en
`[1e-3, 0.3]`. Ver `benchmarks/results/h_optimal_heatmap.png`.

**Resultado claro y limpio**: h_óptimo **decrece monótonamente con ||K||**
en las tres columnas con K≥2 (de ~0.19-0.22 en K=2 a ~0.03-0.04 en K=10),
confirmando que acoplamiento fuerte impone un paso fijo más pequeño para
mantener el error acotado — el sistema se vuelve más rígido conforme crece
K, tal como predice el aumento de curvatura de la energía. La columna
K=0.5 satura en el límite superior del bracket (h_óptimo=0.3 para las
cuatro filas): a acoplamiento tan débil, incluso el paso más grande
permitido en la búsqueda mantiene el error por debajo de ε, así que esa
columna no es informativa sobre la dependencia en r(0) — una limitación
del bracket elegido, no una propiedad del sistema (se documenta aquí en
vez de re-ejecutar con un bracket más amplio, dado el alcance de este
entregable).

La dependencia en r(0) dentro de cada columna (K≥2) es visible pero no
perfectamente monótona (p.ej. columna K=5: 0.073, 0.056, 0.093, 0.093 para
r0=0.0, 0.3, 0.6, 0.9) — nuevamente, un resultado más matizado que la
hipótesis ingenua, consistente con la discusión de §2.2 sobre el rol de la
proximidad al atractor específico vs. la coherencia instantánea r(0).

### 2.4 Escalado de h_óptimo con N y con λ_max(J)

r0=0.3, K=3.0 fijos, N ∈ {5, 10, 20, 40}, una sola realización aleatoria
por N (no promediada sobre semillas — ver limitación abajo):

| N  | h_óptimo | λ_max(J) |
|----|----------:|-----------:|
| 5  | 0.142     | 2.11        |
| 10 | 0.133     | 1.99        |
| 20 | 0.073     | 1.73        |
| 40 | 0.118     | 1.72        |

**No hay una ley de escala limpia (ni con N ni con λ_max(J)) en este
barrido** — el comportamiento no es monótono en ninguna de las dos
variables. Esto se reporta honestamente como resultado **no concluyente**:
con una sola realización aleatoria por punto, el ruido de una única
muestra domina cualquier tendencia subyacente. Una conjetura razonable para
trabajo futuro es que h_óptimo escala más de cerca con λ_max(J) que con N
directamente (motivado teóricamente: la rigidez que limita el paso es una
propiedad del Jacobiano, no de N per se), pero **este barrido no la
confirma ni la refuta de forma estadísticamente significativa** — haría
falta promediar sobre múltiples semillas por punto de la grilla, fuera del
alcance de tiempo de este entregable.

### 2.5 Dependencia en la heterogeneidad de frecuencias (ω)

Las secciones 2.1-2.4 fijaron ω=0 para todos los osciladores y solo
variaron r(0), K y N. Esta sección completa el análisis variando la
**dispersión de ω** (heterogeneidad de frecuencias naturales, ω_i ~
N(0, dispersión)), a K y r(0) fijos.

**Hallazgo analítico exacto**: el Jacobiano `∂f_i/∂θ_k` del modelo de
Kuramoto **no depende de ω** — ω_i entra en `f_i` como un término aditivo
constante (`dθ_i/dt = ω_i + acoplamiento`), y la derivada de una constante
respecto de θ es cero. Por lo tanto, el radio espectral de J en θ(0) es
exactamente independiente de la dispersión de ω, para cualquier θ(0) y K
fijos. Esto se confirmó numéricamente: barriendo la dispersión de ω en
{0.0, 0.5, 1.0, 2.0, 4.0} (K=3.0, r0=0.3, N=10, promediado sobre 3
semillas), el radio espectral medio fue **idéntico** en las 5 dispersiones
(1.957 en las cinco, ver `benchmarks/results/h_optimal_vs_omega_dispersion.png`,
panel derecho) — no una tendencia aproximada, sino una invariante exacta
confirmada hasta la precisión numérica.

**Pero h_óptimo sí depende de la dispersión de ω**, y de forma clara:

| Dispersión de ω | h_óptimo (media ± std, 3 semillas) |
|-------------------:|---------------------------------------:|
| 0.0                  | 0.132 ± 0.008                            |
| 0.5                  | 0.136 ± 0.015                            |
| 1.0                  | 0.093 ± 0.036                            |
| 2.0                  | 0.092 ± 0.005                            |
| 4.0                  | **0.063 ± 0.007**                        |

De dispersión 0 a 4.0, h_óptimo cae a menos de la mitad. El mapa 2D sobre
(dispersión de ω, K) (`h_optimal_heatmap_omega_vs_K.png`, N=10, r0=0.3,
1 semilla por celda) confirma que esta caída con la dispersión de ω se
observa en el rango de acoplamiento bajo-a-moderado (K=2,4); a K fuerte
(K≥6), h_óptimo ya está cerca del piso del bracket de búsqueda (`[1e-3,
0.3]`) y agregar heterogeneidad de frecuencias no lo reduce mucho más
visible — un efecto de piso del bracket elegido, no necesariamente
evidencia de que la dinámica subyacente deje de depender de ω a K alto.

**Interpretación**: la heterogeneidad de frecuencias afecta la rigidez
**acumulada a lo largo de la trayectoria** (cuánto se separan y vuelven a
curvar las fases durante el tránsito, lo que sí impacta el error global de
un integrador de paso fijo) pero **no** afecta la linealización
**instantánea** en la condición inicial (el Jacobiano/radio espectral en
θ(0), que es ciego a ω por construcción). Es una distinción precisa y
demostrable, no una conjetura: la parte "instantánea" es un hecho analítico
exacto; la parte "acumulada" es el resultado empírico de la tabla de
arriba.

**Limitación de esta sub-sección**: el barrido 1D (tabla de arriba) se
promedió sobre 3 semillas por punto (más robusto que los barridos de
§2.3-2.4); el mapa 2D sigue siendo de 1 semilla por celda -- léase como
cualitativo, no como una tendencia estadísticamente promediada.

## 3. Limitaciones conocidas

1. **Escalabilidad en N del camino denso de CasADi**: construcción
   simbólica O(N²), medida en ~405s a N=500 en esta máquina; impráctico
   más allá de ese orden. scipy (con RHS vectorizado en numpy, no el
   backend `"scipy"` actual de la librería) y diffrax escalan
   considerablemente mejor a N=2000 (58s y 8.8s respectivamente).
2. **El backend `"scipy"` de la librería hereda el costo de despacho de
   CasADi** por reutilizar el mismo campo vectorial evaluado por una
   `casadi.Function` en cada paso — no es un RHS numpy nativo. Esto es una
   decisión de diseño (una única fuente de verdad para la dinámica) con un
   costo de rendimiento documentado, no un descuido.
3. **Radau/LSODA (scipy) no escalan más allá de N~100** en esta librería,
   porque scipy estima su Jacobiano numéricamente sobre un RHS ya costoso
   (ver §1.2).
4. **Topologías dispersas**: se densifican antes de la construcción
   simbólica en CasADi (ver `core/network.py`); no hay una ruta simbólica
   basada en listas de aristas que explote sparsity.
5. **Resultados de A2.1.2 con una sola realización por punto de grilla**:
   los barridos de §2.3-2.4 y el mapa 2D de §2.5 no promedian sobre
   semillas (excepto el barrido 1D de dispersión de ω en §2.5, que sí usa 3
   semillas); las tendencias reportadas como "no concluyentes" podrían
   aclararse con más muestras, fuera del alcance temporal de este
   entregable.
6. **diffrax/JAX no es un backend de `solve()`** de la librería (solo se
   usa en `benchmarks/`), por decisión de diseño (ver §1.9 y el código).
7. **Sin soporte de unidades "clamped"** (fases fijadas externamente,
   necesarias para una futura implementación de Equilibrium Propagation,
   A5.1) — la interfaz está diseñada para no bloquear esa extensión, pero
   no se implementa aquí.
