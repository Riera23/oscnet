# Instrucciones comunes para quien redacta un capítulo

Proyecto: tesina de Licenciatura en Ciencia de Datos (UNL) «Modelado e implementación en software y hardware de redes de osciladores para resolución de problemas de clasificación». Redes de osciladores acoplados (Kuramoto y extensiones) entrenadas con Equilibrium Propagation (EP), evaluadas en XOR, Iris y MNIST, con búsqueda de topología, robustez y una réplica en sustrato físico simulada. Plan global: `C:\Users\Usuario\.claude\plans\ahora-hace-un-plan-hidden-eclipse.md` (léelo para conocer la estructura de capítulos y apéndices).

## Entorno
- Repositorio `c:\Users\Usuario\trabajos\oscnet`. Libro en `docs/libro/` (`main.tex`, `capitulos/`, `anexos/`, `referencias.bib`, `guia_estilo.md`, `lint_tex.py`).
- NO hay LaTeX instalado: no se puede compilar. Se verifica con `python docs/libro/lint_tex.py <archivo>` (balance de entornos, frases prohibidas, citas sin entrada, referencias sin label). Corregí hasta que no dé problemas.
- No borres ni muevas archivos (no `rm`, no `git mv`). No hagas commits. No edites archivos fuera de los que tu encargo nombra, salvo para crear archivos nuevos que pidas en tu encargo.
- Las fuentes `docs/actividad_*.tex`, `docs/justificacion_ep_vs_bp.tex`, `docs/informe.tex` son material bruto: se reescriben y condensan, NO se copian. Escriben «Actividad X.Y» y códigos de tarea: nunca los trasladés al libro.

## Reglas de escritura (obligatorias)
1. Leé ENTERAS `docs/pautas_escritura.md` y `docs/libro/guia_estilo.md` antes de escribir. Son la lista de verificación.
2. Registro impersonal con «se»; presente para lo establecido, pretérito para lo propio. Notación y macros de `main.tex`; convención de K sin 1/N y signo −α. El capítulo 3 (`capitulos/03_fundamentos_teoricos.tex`) fija definiciones: no redefinas, remití con `\ref`.
3. El texto no debe parecer generado por IA: afirmaciones concretas con datos, prosa continua, ritmo irregular, sin muletillas ni frases de la lista prohibida, sin tríadas por reflejo, sin resúmenes al final de cada párrafo, sin exceso de viñetas, rayas ni dos puntos. Un único registro. Límites y fallos dichos con llaneza. Nunca menciones asistentes, prompts ni IA.
4. Cada capítulo abre situando su propósito en el plan de la tesina y cierra con una síntesis breve de lo aportado, sin metatexto coloquial. Progresión general → particular. Definí cada símbolo antes o inmediatamente después de su primer uso.
5. Ecuaciones con puntuación gramatical; variables en cursiva, funciones y subíndices de texto en redonda; coma decimal; espacio fino para miles (`\,`); números de un dígito en letras salvo con unidades; `38{,}7\,\%`.
6. Cifras: toda cifra proviene de una fuente del repositorio (JSON en `benchmarks/results/`, notebooks en `notebooks/`, scripts en `examples/`, `.claude/auditoria_*.md`, `cambios.md`, `report/INFORME_TECNICO.md`, o código en `src/oscnet/`). Si una cifra no se puede trazar, o dos fuentes discrepan, NO la uses sin resolverlo: abrí el notebook (las salidas están embebidas en el .ipynb como JSON; leelas con Python, p. ej. `python -c` que imprima celdas/outputs de texto), o volvé a correr el experimento pequeño si cabe en minutos (`.venv` del repo; `python` ya tiene oscnet). Registrá en tu informe cada discrepancia. Nunca inventes resultados, en particular ningún resultado de hardware físico: no existe.
7. Citas con `\cite{clave}` usando claves de `docs/libro/referencias.bib` (se está consolidando; si aún está vacío al empezar, releé más tarde; las claves provienen de los `\bibitem` de `docs/actividad_*.tex`/`informe.tex`/`justificacion_ep_vs_bp.tex`, que podés consultar). Si necesitás una obra que no está, agregá una línea a `docs/libro/bib_pendientes/<tu_capitulo>.txt` con el dato verificado por búsqueda web (autores, año, título, revista, doi); usá una clave provisional en el texto. No inventes referencias.
8. Figuras: solo las necesarias (criterio de necesidad de las pautas). Leyenda completa y autocontenida. Las figuras se exportan a `docs/libro/figuras/` como PNG/PDF desde los notebooks (extraé la imagen embebida en la salida del notebook con Python: `output['data']['image/png']` en base64) o se regeneran con un script. Nombres: `fig_<cap>_<tema>.png`. Incluir con `\includegraphics[width=...]{figuras/<archivo>}` y `\label{fig:...}`. Tablas con `booktabs`, `\label{tab:...}`.
9. Cuerpo vs apéndices (pautas, sección E): derivaciones extensas, código, tablas masivas y especificaciones detalladas van a apéndices; en el cuerpo queda la narrativa, con remisión `\ref{ap:...}` a cada apéndice. Nada esencial vive solo en un apéndice. Apéndices previstos (labels en `main.tex`): `ap:deducciones`, `ap:ep-continuo`, `ap:parametros`, `ap:codigo`, `ap:resultados`, `ap:sustratos`.
10. Las etiquetas (`\label`) de tu capítulo llevan prefijo propio (`sec:c<N>-...`, `eq:c<N>-...`, `fig:c<N>-...`, `tab:c<N>-...`) para no chocar con otros capítulos, salvo el capítulo 3, que ya tiene las suyas.

## Proceso obligatorio por capítulo: escribir → revisar → corregir → pulir
- **Escribir**: primera versión completa a partir de las fuentes.
- **Revisar**: releé todo con ojo crítico contra la guía de estilo y las pautas; contrastá cada afirmación técnica y cifra con el código/resultados; corré `lint_tex.py`. Anotá los problemas.
- **Corregir**: arreglá todo lo anotado (hechos, notación, definiciones faltantes, redundancias con otros capítulos).
- **Pulir**: pasada final de estilo: eliminar relleno, variar ritmo, ajustar puntuación de ecuaciones y tiempos verbales, confirmar apertura y cierre. La versión debe quedar casi final.

## Informe final (breve)
Devolvé: archivos creados/modificados, cantidad de páginas estimadas (palabras), figuras exportadas, cifras discrepantes o no trazables, referencias pendientes, decisiones tomadas y cualquier cosa que el usuario deba decidir o verificar (p. ej. resultados que hay que correr).
