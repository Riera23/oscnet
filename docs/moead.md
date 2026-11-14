# MOEA/D para la búsqueda de arquitectura con EP

Referencia del método: Zhang y Li, "MOEA/D: A multiobjective evolutionary algorithm based on decomposition", IEEE TEC 11(6), 2007.

## 1. Problema

Búsqueda de la topología de una red de osciladores entrenada con EP. La arquitectura se representa con un vector binario `z ∈ {0,1}^n` sobre el conjunto de aristas admisibles `E_max` (sin conexiones salida-salida, ver §8). Se minimizan dos objetivos:

- `f1(z) = 1 − A_val(z)`, donde `A_val` es la exactitud sobre el conjunto de validación, promediada sobre 3 semillas de inicialización.
- `f2(z) = |z| / |E_max|`, la fracción de aristas activas.

Ambos están en [0, 1]. El factor de normalización de `f2` es decisión nuestra: sin él, `f2` tendría escala 0 a 19 y la descomposición de Tchebycheff quedaría dominada por ese objetivo.

El espacio de soluciones es factible solo si cada entrada tiene un camino a la salida y cada unidad tiene grado mínimo. Esta condición se impone con `topology.repair`, que agrega aristas mínimas y nunca quita.

## 2. Descomposición

Se toman `N = 50` vectores de pesos `λ^j = (j/(N−1), 1 − j/(N−1))`, `j = 0, …, 49`. Cada `λ^j` define un subproblema escalar:

    minimizar  g(z | λ^j, z*) = max_i  λ^j_i · |f_i(z) − z*_i|

`z* = (z*_1, z*_2)` es el punto ideal: el mínimo de cada objetivo entre todas las soluciones evaluadas. Para evitar que un peso nulo anule el término, se usa `λ^j_i ← max(λ^j_i, 10⁻⁶)`.

Cada subproblema tiene una solución actual `x^j`. Las soluciones de subproblemas con pesos parecidos son parecidas, así que cada subproblema tiene una vecindad `B(j)` formada por sus `T = 10` vecinos más cercanos en distancia euclídea entre vectores de pesos.

## 3. Representación

Como el operador de cruce es de tipo DE, el genotipo es continuo:

- Genotipo `x ∈ [0, 1]^n`.
- Decodificación: `z_i = 1` si `x_i ≥ 0,5`, si no `z_i = 0`.
- Si `z` no es factible, se repara con `topology.repair`, y la solución evaluada es el `z` reparado.

Decisión: el genotipo no se corrige después de la reparación. Así `x` puede seguir diferenciándose de `z`, y el operador DE trabaja sobre `x`. Documentamos esto como una limitación de la codificación.

## 4. Operadores de variación

Para cada subproblema `j` en cada generación:

1. **Selección de padres.** Con probabilidad `δ = 0,9` los padres se toman de `B(j)`; con probabilidad `0,1`, de toda la población. El valor `δ = 0,9` es el de Zhang y Li; no estaba en la especificación.
2. **Cruce DE/rand/1/bin.** Se eligen tres padres distintos `x^{r1}, x^{r2}, x^{r3}`, con `v = x^{r1} + F (x^{r2} − x^{r3})`, `F = 0,5`. Con `CR = 1,0` el hijo toma todas las componentes de `v`. Se recorta a [0, 1].
3. **Mutación polinomial** (Deb). Cada componente muta con probabilidad `p_m = 1/n = 1/19` y distribución de índice `η_m = 20`, en los límites [0, 1].

## 5. Reemplazo

Para cada hijo `y` del subproblema `j`:

1. Se actualiza el punto ideal: `z*_i ← min(z*_i, f_i(y))`.
2. Se recorre `B(j)` en orden aleatorio. Para cada vecino `k`, si `g(y | λ^k, z*) ≤ g(x^k | λ^k, z*)`, `x^k ← y`. Se permiten como máximo `n_r = 2` reemplazos por hijo.

## 6. Archivo externo

Se mantiene un archivo con todas las soluciones no dominadas encontradas durante la búsqueda, con sus objetivos. Al final, el frente de Pareto es ese archivo.

## 7. Presupuesto y control

- Población inicial: 50 individuos (uno por subproblema). Evaluaciones: 50.
- 40 generaciones, cada una con 50 hijos: 2 000 evaluaciones.
- Total: 2 050 evaluaciones de arquitecturas, cada una con 3 semillas de EP.
- Control: búsqueda aleatoria con el mismo número de evaluaciones (2 050), muestreando arquitecturas factibles con `topology.random_feasible_z` con `ρ0 = 0,5`, el mismo evaluador y el mismo archivo no dominado.

## 8. Restricciones del modelo

- **Sin conexiones salida-salida.** `E_max` se construye con `build_emax(..., con_oo=False)`, lo que da 19 aristas para Iris 4-1-3 (4 entrada-oculta, 3 oculta-salida, 12 entrada-salida). Con `con_oo=True` quedan 22.
- **Sin conexiones internas en capas** (ver `topology.TopologySpec`, n_h = 1 en Iris).
- **Los sesgos no forman parte de `z`.** Están siempre presentes y no se buscan.

## 9. Evaluación de cada arquitectura

Para cada `z`:

1. Se entrena EP con 3 semillas de inicialización, con el protocolo de Iris (`docs/protocolo_iris.md`): 200 épocas, η = 1,5, β = 0,4, T = 60 / 30, paso adaptativo, arranque de hardware.
2. Los datos de entrenamiento son el 85 % del conjunto de entrenamiento de la partición de la semilla de búsqueda. El 15 % restante es validación. El conjunto de prueba no se usa en la búsqueda.
3. `A_val(z)` es la media de la exactitud sobre validación de las 3 semillas.

## 10. Métrica de comparación

- Hipervolumen 2D respecto al punto de referencia `(1, 1)` en `(f1, f2)`.
- Número de soluciones no dominadas en el archivo.

## 11. Reevaluación de extremos

El frente tiene dos extremos: la arquitectura de mayor exactitud y la de menor número de aristas. Ambos se reevalúan con el protocolo completo de Iris: 20 semillas, 200 épocas, en el conjunto de prueba de cada semilla.

## 12. Qué no está en el método

- No se optimizan `ω`, `β` ni `η`.
- No se buscan sesgos.
- No hay búsqueda sobre el número de ocultas.
