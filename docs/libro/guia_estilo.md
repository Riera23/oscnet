# Guía de estilo del trabajo final

Complementa `docs/pautas_escritura.md`. Es la lista de verificación de las etapas revisar y pulir de cada capítulo.

## Voz y registro
- Un único registro en todo el libro: impersonal con «se» («se implementó», «se observa»). No se usa «yo» ni «nosotros».
- Presente para conocimiento establecido y bibliografía; pretérito para lo hecho en este trabajo.
- Español científico estándar. Sin anglicismos evitables: «puesta al día», «exactitud» (*accuracy*), «descenso por gradiente», «retropropagación». Términos sin traducción consolidada (*solver*, *benchmark*) se usan en cursiva la primera vez o se reemplazan («integrador», «prueba comparativa»).

## Contra el estilo de texto generado
- Afirmaciones con dato: valor, sistema y condición. Si la frase serviría en cualquier tesis, se reescribe o se elimina.
- Frases prohibidas: «es importante destacar/señalar», «cabe mencionar/destacar», «en el panorama actual», «juega un papel crucial/fundamental/clave», «un amplio abanico», «sinergia», «paradigma» sin necesidad, «profundizar», «sumergirse», «navegar», «en el mundo de», «no solo… sino también» repetido, «en resumen»/«en conclusión» cerrando párrafos, «robusto» sin medida, «innovador», «novedoso» sin referencia, «poderoso».
- No abrir cada sección con «En esta sección se…» ni cerrar cada párrafo con una frase que resume lo anterior.
- Evitar tríadas por ritmo, abuso de dos puntos, rayas y paréntesis.
- Prosa continua. Viñetas solo para objetivos o listas que son enumeraciones reales.
- Párrafos y oraciones de longitud desigual; conectores escasos y naturales.
- Límites y fracasos dichos sin ceremonia («no se logró», «la exactitud fue de 0,387»). Sin autoelogio ni atenuadores en cascada.
- Ninguna mención a asistentes, prompts o generación automática.
- Ninguna mención a «Actividad X.Y» ni a códigos de tarea. Se usan nombres descriptivos.

## Estructura
- Cada capítulo abre situando su propósito en el plan global y cierra con una síntesis de lo aportado. Ambos sin metatexto coloquial.
- Definir cada símbolo antes o justo después de su primer uso. Eliminar símbolos que no se vuelven a usar.
- Del caso general al particular.

## Matemática y notación
- Ecuaciones desplegadas con puntuación gramatical.
- Variables en cursiva; funciones estándar, constantes, subíndices de texto y unidades en redonda (`\sin`, `\mathrm{ext}`).
- Convención de acoplamiento: `\dot\theta_i = \omega_i + \sum_j K_{ij}\sin(\theta_j-\theta_i-\alpha)`, sin normalización 1/N (fuerza absoluta por arista) y con signo −α. Cuando se tratan campos medios se introduce la normalización explícitamente.
- Macros de `main.tex`: `\R`, `\Scircle`, `\N`, `\btheta`, `\bs`, `\blambda`, `\norm`, `\dd` (diferencial), `\E` (energía), `\ext` (texto «ext»).
- Cifras: coma decimal; espacio fino para miles (`\,`); números de un dígito en letras salvo con unidades; porcentajes con espacio fino (`38,7\,\%`).

## Figuras, tablas y citas
- Solo las necesarias. Leyenda completa y autocontenida. El texto no repite lo que ya está en la tabla.
- Toda afirmación que no sea de conocimiento general ni resultado propio lleva cita. Sistema numérico uniforme, ordenado por orden de aparición en el texto (`unsrt`), no alfabético. No inventar referencias; toda cita debe poder verificarse contra la fuente real (ver `docs/bibliografia/faltantes.md` para lo pendiente de conseguir).
- Cada cifra se traza a un notebook, script o JSON del repositorio.

## Cuerpo y apéndices
- Apéndices: demostraciones extensas, EP en tiempo continuo, parámetros y semillas, código, tablas numéricas completas, especificaciones de sustratos.
- Todo apéndice se cita desde el cuerpo y nada esencial vive solo en un apéndice.
