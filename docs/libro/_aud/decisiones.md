# Decisiones comunes para las correcciones (ronda 5)

Fuente de hallazgos: los ocho informes de `docs/libro/_aud/` (contenido_rigor, contenido_metodos, contenido_resultados, contenido_notacion_biblio, redaccion_1 a redaccion_4). Criterios de escritura: `docs/libro/criterios_escritura.md` (leer completo). Cada agente corrige SOLO los archivos de su grupo y aplica los hallazgos de todos los informes que caen en esos archivos (buscar por ubicación y por contenido). Otros agentes editan en paralelo los demás archivos: no tocar archivos fuera del grupo.

## Reglas generales (vigentes del autor)
- Solo la configuración final en el texto: sin corridas previas, sin enmiendas, sin «reejecución», sin «auditoría», sin nombres de archivo, carpeta, cuaderno ni script en el cuerpo ni en leyendas.
- Sin «protocolo», sin «final» como versión, sin «robusto», sin «Esta sección…» como apertura, sin metatexto («descrito más arriba»); remisiones con \ref y la unidad correcta (apéndice / capítulo / sección / subsección).
- Pretérito para lo hecho, presente para lo establecido. Lo no hecho: solo con el formato `\textbf{[pendiente: …]}`. Pendientes VÁLIDOS hasta el cierre: (1) mediciones del montaje físico de XOR (construido en el IFIS), (2) resultados de MNIST-10 espacial 13×13 (en ejecución). Todo otro `[pendiente]`/`[verificar]` se resuelve ahora (cifra trazable, o reformulación de la frase sin la afirmación dudosa) o se retira. Nunca presentar como hecho lo pendiente (p. ej. «decodificó», «las mediciones muestran»).
- No inventar referencias ni atribuciones. Los hiperparámetros de MOEA/D (p_v, n_r, F_DE, CR, η_m) se presentan como valores fijados en este trabajo, citando solo `zhang2007moead` por la descomposición; no atribuir a otra obra.
- Un símbolo, un significado. Cifras: coma decimal, espacio fino desde cinco cifras, números de uno a nueve en letras en prosa (salvo con unidades, en tablas o en razones tipo «29 de 30»), unidades siempre.
- Tabla en el texto: no repetir sus valores; el texto da la lectura y remite.
- Apéndices tras eliminar el D: A Deducciones, B Parámetros, C Experimentos adicionales. Se elimina `anexos/ap_adicional.tex` y toda mención a él (la tarea la hace el grupo 1; los demás no deben referirse a él).

## Notación (decidida ahora)
- Desajuste de fase de entrada: `δ_i`, cota `δ_max` (en 04a y ap_parametros; liberar ξ). `ξ` queda solo para la desviación respecto del equilibrio (02a). La perturbación transversal de ap_deducciones pasa a `v`.
- Punto ideal de MOEA/D: `p*` (nunca `z*`); `z` es el vector de decisión.
- `ω_ref` queda para la frecuencia de referencia del sustrato RLC (2π/T_p); el desplazamiento común del modelo de fase en 04a pasa a `ω_c`.
- `K_{c,2}` (umbral de dos osciladores, en s⁻¹) pasa a `μ_c`; `K_c` queda para el acoplamiento crítico de campo medio.
- Capacitancia común `C_0`, inductancia `L_i`; `R_U` es la resistencia unitaria (Ω) (no «constante de normalización»); `ζ_i = g_1/(ω_0 C_0)` es el parámetro de la resistencia negativa, no «amortiguación residual».
- `B` (número de muestras de entrenamiento) → `N_tr`; `n_h` → `N_H` en la tabla y en el texto donde haga falta una sola forma.
- Se elimina `μ_0`, `β_0` y `hornjohnson2013` junto con el lema de Weyl si éste no se usa en ninguna prueba (verificar los \ref antes de borrar).
- Hipótesis: (H3) se enuncia respecto de la rama que sigue la relajación desde el equilibrio libre; (OM) se reemplaza por la identidad exacta de la telescopia (la energía es afín en λ) y la condición real es (QE).
- Tabla de símbolos: la actualiza el grupo 4 con TODOS los cambios de esta lista y los de los demás informes (ver informe de notación): agregar ω escalar, ω̃_i, N_tr, N_H, hipótesis (T), (QE), (OM) si subsisten; quitar θ_H si no se usa.

## Integraciones de resultados
- **MNIST-5 en circuito:** la corrida de 10 muestras se reemplaza en TODO el libro por: 30 muestras aleatorias de prueba de la semilla 0 (muestreo con semilla 0, no estratificado), paso de integración 5 µs; circuito 29 de 30 (exactitud 0,967, Wilson 95 %: 0,833 a 0,994), modelo de fase 28 de 30 (0,933; 0,787 a 0,982), acuerdo circuito–modelo 29 de 30. Sobre las 300 muestras de prueba el modelo de fase da 0,937. Sigue sin simularse MNIST-10 en circuito. Donde aparezca la corrida de 10 muestras (resumen, 01c, 04_resultados, 04b, 04c, 04d, 05, ap_experimentos, ap_parametros) se reescribe con estas cifras y se quita «resultado parcial / en ejecución».
- **Iris con normalización solo de entrenamiento** (30 semillas, misma configuración): media de prueba 0,838 (desvío 0,081) frente a 0,848 (0,092) con la normalización sobre las 150 muestras; diferencia −0,011, intervalo de 95 % −0,030 a 0,009 (contiene al cero). El texto de 03a declara la normalización usada en la búsqueda y la reevaluación (las 150 muestras) y esta diferencia medida con la red de referencia; se retira el marcador «rehacer búsqueda». No se rehace la búsqueda MOEA/D.

## Entregables de cada agente
1. Editar los .tex del grupo (ediciones precisas, sin reescribir lo que está bien).
2. Escribir `docs/libro/_aud/aplicado_<grupo>.md`: tabla | ID | Estado (aplicado / no aplicado con motivo / pendiente válido) | Nota breve | para TODOS los IDs de los informes que caen en sus archivos.
3. Verificar al final que los archivos editados no tienen llaves ni entornos desbalanceados (compilar solo si es seguro: usar una copia en el scratchpad y nunca el directorio del libro con archivos auxiliares de otros agentes).
4. Responder con un resumen de 10 líneas: qué se cambió de importante, qué NO se aplicó y por qué, y dudas que requieran al autor.
