# Registro de reversión: comparación con retropropagación

Fuente de cifras: experimentos/resultados/COMP_RETROPROPAGACION_XOR/resumen.json (2/4/1 sin conexión directa, 17 parámetros; retropropagación media 1,000; EP media 0,844, desvío muestral 0,129, mediana 0,750, mínimo 0,750, máximo 1,000).

Las líneas son las de la versión final del archivo.

| Archivo | Línea | Antes | Después |
|---|---|---|---|
| capitulos/04a_software.tex | 90 | la misma topología, dos entradas, una oculta, una salida y conexión directa entrada--salida ($7$ parámetros), con ocho semillas | la misma topología, dos entradas, cuatro ocultas, una salida, sin conexión directa entrada--salida ($17$ parámetros), con ocho semillas |
| capitulos/04a_software.tex | 90 | EP, con $250$ épocas, tuvo media $0{,}688$, desvío muestral $0{,}116$, mediana $0{,}750$ y mínimo $0{,}500$; seis de las ocho semillas quedaron en $0{,}750$ y dos en $0{,}500$, y ninguna llegó a exactitud completa. | EP, con $250$ épocas, tuvo media $0{,}844$, desvío muestral $0{,}129$, mediana $0{,}750$, mínimo $0{,}750$ y máximo $1{,}000$; cinco de las ocho semillas quedaron en $0{,}750$ y tres llegaron a $1{,}000$. |
| capitulos/04d_discusion.tex | 17 | de dos entradas, una oculta, una salida y conexión directa entrada--salida (siete parámetros) | de dos entradas, cuatro ocultas, una salida, sin conexión directa entrada--salida (diecisiete parámetros) |
| capitulos/04d_discusion.tex | 17 | tuvo media $0{,}688$, mediana $0{,}750$ y mínimo $0{,}500$ (sección | tuvo media $0{,}844$, mediana $0{,}750$ y mínimo $0{,}750$ (sección |
| capitulos/04d_discusion.tex | 96 | y EP tuvo media $0{,}688$. | y EP tuvo media $0{,}844$. |
| capitulos/05_conclusiones.tex | 17 | una oculta, una salida y conexión directa entre entrada y salida (7 parámetros), con ocho semillas. | cuatro ocultas, una salida y sin conexión directa entre entrada y salida (17 parámetros), con ocho semillas. |
| capitulos/05_conclusiones.tex | 17 | tuvo media $0{,}688$, con desvío muestral $0{,}116$, mediana $0{,}750$, mínimo $0{,}500$ y máximo $0{,}750$ | tuvo media $0{,}844$, con desvío muestral $0{,}129$, mediana $0{,}750$, mínimo $0{,}750$ y máximo $1{,}000$ |
| anexos/ap_experimentos.tex | 93 | Ambos modelos tienen dos entradas, una oculta y una salida, con conexión directa entre entrada y salida, y $7$ parámetros entrenables (cinco pesos y dos sesgos). | Ambos modelos tienen dos entradas, cuatro ocultas y una salida, sin conexión directa entre entrada y salida, y $17$ parámetros entrenables (doce pesos y cinco sesgos). |
| anexos/ap_experimentos.tex | 108 | Retropropagación, perceptrón $2/1/1$ & $1{,}000$ | Retropropagación, perceptrón $2/4/1$ & $1{,}000$ |
| anexos/ap_experimentos.tex | 109 | EP, red $2/1/1$ con conexión directa & $0{,}688$ & $0{,}750$ & $0{,}116$ & $0{,}500$ & $0{,}750$ | EP, red $2/4/1$ sin conexión directa & $0{,}844$ & $0{,}750$ & $0{,}129$ & $0{,}750$ & $1{,}000$ |
| anexos/ap_experimentos.tex | 114 | La red de osciladores no llegó a exactitud $1$ con ninguna de ellas; seis semillas alcanzaron $0{,}750$ y dos, $0{,}500$ (tabla~\ref{tab:ap-bp}). | La red de osciladores llegó a exactitud $1$ en tres de ellas y dejó las otras cinco en $0{,}750$ (tabla~\ref{tab:ap-bp}). |
| anexos/ap_experimentos.tex | 157 | Perceptrón $2/1/1$ por retropropagación y red de osciladores $2/1/1$ por EP en XOR, de iguales dimensiones, con conexión directa y $7$ parámetros | Perceptrón $2/4/1$ por retropropagación y red de osciladores $2/4/1$ por EP en XOR, de iguales dimensiones, sin conexión directa y $17$ parámetros |
