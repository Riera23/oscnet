# MOEA/D para la búsqueda conjunta de arquitectura y conexiones

Versión 2 del método de búsqueda. Extiende `docs/moead.md` a un espacio de arquitecturas por capas y a tres objetivos.

## 1. Problema

Se busca, para un problema de clasificación con cuatro entradas y tres salidas, una red de osciladores de fase entrenable por equilibrio-propagación (EP) que sea a la vez precisa y pequeña. La búsqueda decide:

- la profundidad `L` de la red, con `1 ≤ L ≤ 4` capas ocultas;
- el ancho `w_l` de cada capa activa, con `1 ≤ w_l ≤ 4` osciladores;
- el conjunto de conexiones entre nodos.

Los pesos no se buscan: cada arquitectura se entrena con EP según el protocolo de Iris (`docs/protocolo_iris.md`), y se evalúa fuera de pliegue.

## 2. Espacio de arquitecturas

### 2.1. Capacidad fija y nodos activos

Se fijan tres capacidades: `L_max = 4`, `w_max = 4`, y el número de entradas `n_in = 4` y salidas `n_out = 3`. Cada capa potencial `l ∈ {1, …, 4}` tiene cuatro nodos potenciales `h ∈ {1, …, 4}`. Un nodo es activo si su bit `a_{l,h}` vale 1. Una capa `l` está activa si al menos un nodo lo está.

### 2.2. Contigüidad

La profundidad es el número de capas activas, y las capas activas deben ser contiguas desde la primera: si la capa `l` está activa, la capa `l − 1` también lo está. Así una arquitectura queda determinada por `L` y por los anchos `w_1, …, w_L`, con `1 ≤ w_l ≤ 4`.

### 2.3. Conexiones permitidas

Cada arquitectura usa un subconjunto de estas aristas:

- **entrada → primera capa oculta** (`I → H_1`): solo a la capa 1, nunca a capas posteriores;
- **capa `l` → capa `l + 1`** (`H_l → H_{l+1}`): solo entre capas activas consecutivas;
- **última capa oculta → salida** (`H_L → O`): solo desde la última capa activa;
- **entrada → salida** (`I → O`): directa, permitida;
- sin conexiones dentro de una misma capa, sin salida-salida, sin saltos entre capas no contiguas.

Los sesgos están siempre presentes y no se buscan.

El conjunto de aristas candidatas es entonces `E_max` con:

- 16 aristas `I → H_1` (4 entradas × 4 nodos);
- 3 bloques de 16 aristas `H_l → H_{l+1}` (4 × 4 nodos), en total 48;
- 4 bloques `H_l → O` de 12 aristas (4 nodos × 3 salidas), en total 48;
- 12 aristas `I → O`.

Un bloque `H_l → O` solo cuenta si `l` es la última capa activa. Las aristas de bloques no usados son bits inertes: se conservan en el genotipo, pero no entran en la red.

### 2.4. Vector de decisión

Un individuo es un vector `x ∈ [0, 1]^d` con `d = 16 (nodos) + |E_max|`. Se decodifica con umbral `0,5`: `a_{l,h} = 1[x_{a,l,h} ≥ 0,5]` y `z_e = 1[x_e ≥ 0,5]`.

## 3. Factibilidad y reparación

Una arquitectura es factible si:

1. Las capas activas son contiguas desde la primera (sección 2.2).
2. Cada nodo activo tiene al menos una arista entrante activa y una saliente activa. Un nodo sin entradas o sin salidas es inerte y se elimina.
3. Existe al menos un camino de una entrada a cada salida.

La reparación procede en este orden:

1. Se desactivan los nodos sin entradas o sin salidas, y se repite hasta que no quede ninguno.
2. Si una capa queda vacía, se desactiva junto con las siguientes, para mantener la contigüidad.
3. Si una salida no es alcanzable desde ninguna entrada, se activa la arista directa `I → O` correspondiente.

La reparación solo desactiva nodos, salvo en el último paso, y nunca cambia la profundidad de forma no contigua.

## 4. Objetivos

Los tres objetivos se minimizan y están en `[0, 1]`:

- `f1 = 1 − A_val(x)`: uno menos la exactitud media fuera de pliegue, con validación por `K = 4` pliegues sobre los 112 datos de entrenamiento de la partición de búsqueda.
- `f2 = |E(x)| / |E_max|`: fracción de aristas vivas.
- `f3 = N_h(x) / 16`: fracción de osciladores ocultos vivos.

Normalizar `f2` y `f3` por sus máximos deja los tres objetivos en la misma escala, requisito para que la descomposición de Tchebycheff pondere los objetivos de forma explícita.

## 5. Descomposición

### 5.1. Vectores de pesos

Con tres objetivos se usa una rejilla de simplex de divisiones `H = 8`:

    λ = (i/H, j/H, (H − i − j)/H),   i, j ≥ 0,  i + j ≤ H,

que da `N = (H+1)(H+2)/2 = 45` subproblemas. Cada componente se trunca a `max(λ_k, 10⁻⁶)`.

### 5.2. Subproblemas

Para cada `λ^k`, el subproblema escalar es

    g(x | λ^k, z*) = max_m  λ^k_m · |f_m(x) − z*_m|,

con `z*` el punto ideal, es decir el mínimo observado de cada objetivo. La vecindad `B(k)` son los `T = 10` vectores de pesos más cercanos en distancia euclídea.

## 6. Operadores de variación

Para el subproblema `k`:

1. **Padres.** Con probabilidad `δ = 0,9` se eligen tres padres distintos de `B(k)`; si no, de toda la población.
2. **Cruce DE/rand/1/bin**, con `F = 0,5` y `CR = 1,0`, sobre el vector continuo. Los bits de nodos y de aristas se tratan como componentes del mismo vector.
3. **Mutación polinomial** con `η_m = 20` y probabilidad `1/d` por componente, sobre `[0, 1]`.
4. **Decodificación y reparación** (sección 3).

## 7. Actualización por lotes parciales

Para acelerar, en cada generación se evalúan solo `M = 30` hijos, no los `N = 45`. Los subproblemas se recorren en un orden aleatorio que se reinicia cuando se agotan, de modo que cada subproblema recibe un hijo en promedio cada `N/M = 1,5` generaciones.

Un hijo generado para el subproblema `k` reemplaza, como máximo `n_r = 2` veces, a vecinos de `B(k)` con peor valor de `g`. Los `M` hijos de una generación se generan desde la población de inicio de la generación y se reemplazan en orden aleatorio, para que el resultado no dependa del orden de evaluación.

El presupuesto es de `30` evaluaciones por generación, con `G = 80` generaciones: `2 400` arquitecturas evaluadas. El valor `M = 30` se toma como punto de partida y se revisa según la convergencia del hipervolumen.

## 8. Archivo externo

Se mantiene un archivo de soluciones no dominadas en `(f1, f2, f3)`, con su arquitectura y sus objetivos. Al final, el frente de Pareto es ese archivo.

## 9. Evaluación por lotes en GPU

Cada arquitectura se entrena con los cuatro pliegues y con la misma receta del protocolo de Iris, pero las arquitecturas de un lote tienen topologías distintas. Para aprovechar la GPU, las redes del lote se representan con matrices de acoplamiento de tamaño fijo `23 × 23` (4 entradas, 16 nodos ocultos y 3 salidas), con las aristas inactivas en cero. Así un lote de `B = 30 × 4 = 120` entrenamientos (una arquitectura por pliegue) se resuelve con operaciones por lotes (`bmm`) en lugar de procesos separados.

Propiedades que deben cumplirse y verificarse:

- el resultado por lote es igual, dentro de precisión numérica, al de entrenar cada red por separado con `worker.py`;
- el paso de integración adaptativo se toma como el mínimo de los pasos de las redes del lote, para que ninguna se integre con un paso inestable.

El tiempo esperado es menor que con procesos separados porque el lote aprovecha la GPU en cada paso de integración.

## 10. Control y métricas

- **Hipervolumen en tres dimensiones**, con punto de referencia `(1, 1, 1)`, calculado por el método de cortes por dimensión (el frente es pequeño).
- **Número de puntos no dominados** en el archivo.
- **Curva del hipervolumen por generación.**
- **Frecuencia de cada elemento** en el frente final: qué profundidades, anchos y aristas aparecen.

No se usa búsqueda aleatoria como control: el criterio de comparación es la convergencia del hipervolumen y la estabilidad del frente entre semillas de búsqueda.

## 11. Reevaluación de extremos

Cada punto del frente final se reevalúa con el protocolo completo de Iris (200 épocas, 20 semillas, prueba de cada semilla). Se reportan la media, la mediana y el desvío de los puntos del frente, y se compara con la red de conexión completa de referencia.

## 12. Limitaciones conocidas

- La validación con 112 datos y 4 pliegues sigue siendo ruidosa; la reevaluación de extremos es la cifra que se reporta.
- La actualización por lotes parciales es una aproximación a la versión asíncrona de Zhang y Li, y cambia la frecuencia con que cada subproblema mejora.
- La codificación continua con umbral 0,5 no actualiza el genotipo tras la reparación, como en la versión anterior.
