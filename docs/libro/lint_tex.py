"""Verificación estática de los .tex del libro.

Uso: python lint_tex.py [archivo.tex ...]
     (sin argumentos, revisa los archivos que main.tex incluye con \\input, más
     los títulos de main.tex)

Comprueba:
- balance de \\begin/\\end y de llaves; figuras inexistentes (salvo las que
  están dentro de \\IfFileExists, que son marcadores);
- frases prohibidas por la guía de estilo, anglicismos, «Actividad X.Y»,
  puntos decimales;
- reglas de alcance del autor (criterios G41–G43): «pendiente», «montaje»,
  «IFIS», «Instituto de Física», «implementación física», «sustrato físico»,
  «consumo», «eficiencia energética», «latencia», «competitivo»;
- jerga (G31): utilizar, emplear, realizar, efectuar, previamente a;
- oraciones que empiezan con un símbolo (G35);
- remisiones a ecuaciones sin palabra descriptiva (G36, Buen Samaritano);
- ecuaciones desplegadas sin puntuación final (G34);
- pasiva perifrástica con «ser … por» (G28);
- citas: \\cite numérico en lugar de \\citet/\\citep (G38) y claves sin
  entrada en referencias.bib; \\ref/\\eqref sin \\label;
- resumen: 150 a 250 palabras, sin citas ni remisiones, 3 a 8 palabras clave
  (G4, G6, G7); objetivos sin «estudiar» ni «examinar» (G13); título de 10 a
  15 palabras (G1).
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).parent
PROHIBIDAS = [
    r"es importante (destacar|se[ñn]alar|resaltar|notar)", r"cabe (mencionar|destacar|se[ñn]alar|resaltar)",
    r"panorama actual", r"papel (crucial|fundamental|clave|central)", r"amplio abanico", r"sinergia",
    r"profundiz", r"sumerg", r"navegar", r"en el mundo de", r"innovador", r"poderos[oa]",
    r"en resumen", r"en conclusi[oó]n,", r"a lo largo y ancho", r"no solo .{0,60} sino (tambi[eé]n|que)",
    r"\bvaliosa?\b", r"crucial", r"fascinante", r"notable(mente)?", r"\bincre[ií]ble",
    r"en esta secci[oó]n se", r"a continuaci[oó]n se (presenta|describe|detalla)",
    r"\bE24\b", r"software", r"hardware", r"\baqu[ií]\b", r"se incorpora", r"\[dato:", r"fidelidad del sustrato",
    r"COTEJAR", r"Fable", r"en s[ií]ntesis", r"cabe se[ñn]alar", r"en gran medida", r"robust", r"s[oó]lid[oa]",
    r"(?<!Palabras )\bclave\b", r"abre nuevas", r"subsecci[oó]n", r"secci[oó]n anterior", r"m[aá]s adelante",
    r"como se vio", r"de modo que",
]
# Reglas de alcance del autor (G41-G43).
ALCANCE = [
    r"\bpendiente", r"montaje", r"\bIFIS\b", r"Instituto de F[ií]sica", r"implementaci[oó]n f[ií]sica",
    r"sustrato f[ií]sico", r"\bconsumo", r"eficiencia energ", r"latencia", r"competitiv",
]
# Jerga (G31): formas verbales, no los sustantivos técnicos («realizaciones de ruido»).
JERGA = [
    r"\butiliz", r"\bemple(a|o|e|ó|ar|aron|ado|ada|ados|adas|an|en)\b",
    r"\brealiz(a|o|e|ó|ar|aron|ado|ada|ados|adas|an|en|ará|aron)\b",
    r"\befectu(a|o|e|ó|ar|aron|ado|ada|ados|adas|an|en)\b", r"previamente a\b", r"dar principio",
]
PARTICIPIO = r"(\w+(ad|id)[oa]s?|(escrit|hech|propuest|resuelt|puest|descrit|abiert|cubiert|vist|dich)[oa]s?)"
PASIVA = re.compile(
    r"\b(fue|fueron|es|son|ha sido|han sido|será|serán|era|eran|sido)\s+" + PARTICIPIO +
    r"\s+por\b(?!\s+(lo|eso|ejemplo|tanto|ciento|cada|encima|debajo|defecto|completo|separado|igual|construcci))",
    re.I)
DESCRIPTIVAS = re.compile(
    r"ecuaci|desigualdad|igualdad|relaci|condici|sistema|energ|regla|estimador|definici|din[aá]mica|expresi|"
    r"f[oó]rmula|\bley|cota|aproximaci|desarrollo|identidad|gradiente|costo|funci|modelo|actualizaci|umbral|"
    r"criterio|l[ií]mite|reducci|forma|proyecci|t[eé]rmino|campo|potencial|linealizaci|jacobian|matriz|"
    r"derivada|estimaci|deriva|p[eé]rdida|lectura|codificaci|soluci|equilibrio|acoplamiento|amplitud|"
    r"frecuencia|fase|margen|m[aá]rgenes|tasa|perturbaci|ruido|promedio|media|correcci|cambio|velocidad|"
    r"producto|suma|ganancia|resistencia|capacitancia|inductancia|tensi[oó]n|corriente|estabilidad|"
    r"invarianza|correspondencia|simetr|torque|fuerza|norma|distancia|valor|par\b|enganche|desinton|oscilador|hessiana|flujo|"
    r"promediad|bifurcaci|autoconsistencia|integral|serie|n[uú]cleo|parametrizaci",
    re.I)
ANGLICISMOS = [r"state[- ]of[- ]the[- ]art", r"\bframework\b", r"\bbenchmark", r"\bsolver", r"\bspeedup",
               r"\baccuracy\b", r"\bfeedback\b", r"\bsetup\b"]
ACTIVIDAD = re.compile(r"[Aa]ctividad(es)?\s*\d|\bA\d\.\d\b")
ENTORNOS_SIN_PROSA = ("equation", "align", "gather", "multline", "tabular", "longtable", "lstlisting",
                      "array", "cases", "pmatrix", "bmatrix")


def claves_bib():
    bib = RAIZ / "referencias.bib"
    txt = bib.read_text(encoding="utf-8") if bib.exists() else ""
    return set(re.findall(r"@\w+\{([^,\s]+),", txt))


def archivos_incluidos():
    main = (RAIZ / "main.tex").read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"^[^%\n]*\\input\{([^}]+)\}", main, re.M):
        out.append(RAIZ / (m.group(1) + ("" if m.group(1).endswith(".tex") else ".tex")))
    return out


def etiquetas():
    out = set()
    for f in list((RAIZ / "capitulos").glob("*.tex")) + list((RAIZ / "anexos").glob("*.tex")) + [RAIZ / "main.tex"]:
        txt = f.read_text(encoding="utf-8")
        out |= set(re.findall(r"\\label\{([^}]+)\}", txt)) | set(re.findall(r"label=\{([^}]+)\}", txt))
    return out


def sin_comentarios(linea):
    return re.sub(r"(?<!\\)%.*", "", linea)


def visible(s):
    """Texto sin los argumentos de comandos que no se leen como prosa."""
    return re.sub(r"\\(?:label|ref|eqref|autoref|pageref|cite[a-z]*|includegraphics(?:\[[^\]]*\])?|input|"
                  r"IfFileExists|url|href)\{[^}]*\}", "", s)


def palabras_prosa(txt):
    """Cuenta palabras de un texto LaTeX (cada fórmula en línea cuenta como una palabra)."""
    t = re.sub(r"\$[^$]*\$", " X ", txt)
    t = re.sub(r"\\(emph|textit|textbf|texttt)\{([^}]*)\}", r"\2", t)
    t = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", t)
    t = re.sub(r"[{}~]", " ", t)
    return len(re.findall(r"[\wáéíóúñüÁÉÍÓÚÑÜ][\wáéíóúñüÁÉÍÓÚÑÜ\-–./,]*", t))


def revisar_ecuaciones(cuerpo):
    problemas = []
    patrones = [re.compile(r"\\begin\{(equation|align|gather|multline)\*?\}(.*?)\\end\{\1\*?\}", re.S),
                re.compile(r"\\\[(.*?)\\\]", re.S)]
    for k, pat in enumerate(patrones):
        for m in pat.finditer(cuerpo):
            contenido = m.group(2) if k == 0 else m.group(1)
            c = re.sub(r"\\(label|tag)\{[^}]*\}|\\nonumber|\\notag", "", contenido)
            c = re.sub(r"\\(,|;|!|quad|qquad)|\\\\|\s", "", c)
            c = re.sub(r"(\\end\{(cases|aligned|array|split|gathered)\})+$", "", c)
            linea = cuerpo.count("\n", 0, m.start()) + 1
            if not c or c[-1] not in ",.;":
                problemas.append(f"L{linea}: ecuación desplegada sin puntuación final (G34)")
    return problemas


def _prosa(cuerpo):
    """Texto corrido: sin comentarios, matematica, entornos de tablas y ecuaciones ni argumentos de \\ref, \\label o \\cite."""
    t = re.sub(r"(?<!\\)%.*", "", cuerpo)
    t = re.sub(r"\\begin\{(equation|align|gather|multline|tabular|longtable|subequations)\*?\}.*?\\end\{\1\*?\}", " ", t, flags=re.S)
    t = re.sub(r"\\\[.*?\\\]", " ", t, flags=re.S)
    t = re.sub(r"\$[^$]*\$", " ", t)
    t = re.sub(r"\\(label|ref|eqref|cite[a-z]*|input|includegraphics|url|href)(\[[^\]]*\])?\{[^}]*\}", " ", t)
    t = t.replace("\\textbf{Palabras clave:}", " ")
    t = re.sub(r"\\item(\[[^\]]*\])?", " ", t)
    return t


def revisar_estilo(cuerpo):
    """Estilo pedido por el autor: dos puntos solo antes de una lista o ecuacion, y aperturas variadas."""
    problemas = []
    prosa = _prosa(cuerpo)
    for par in re.split(r"\n\s*\n", prosa):
        cuerpo_par = par.strip()
        if not cuerpo_par or cuerpo_par.startswith("\\begin") or cuerpo_par.startswith("\\item"):
            continue
        for m in re.finditer(r":", cuerpo_par):
            resto = cuerpo_par[m.end():].strip()
            if resto == "" or resto.startswith("\\begin"):
                continue  # dos puntos antes de una lista o de una ecuacion
            ini = max(0, m.start() - 35)
            problemas.append("dos puntos en texto corrido: «..." + cuerpo_par[ini:m.end() + 25].replace("\n", " ") + "...»")
        oraciones = [o.strip() for o in re.split(r"(?<=[.;!?])\s+", cuerpo_par) if o.strip()]
        primeras = [re.sub(r"[^\wáéíóúñÁÉÍÓÚÑ]", "", o.split()[0]).lower() for o in oraciones if o.split()]
        for i in range(len(primeras) - 2):
            if primeras[i] and primeras[i] == primeras[i + 1] == primeras[i + 2] and primeras[i] not in ("el", "la", "los", "las"):
                problemas.append(f"tres oraciones seguidas abren con «{primeras[i]}»")
                break
    return problemas


def revisar_remisiones(i, s):
    problemas = []
    for m in re.finditer(r"\\(eqref\{[^}]+\}|ref\{eq[^}]*\})", s):
        antes = s[:m.start()]
        antes = re.split(r"(?<=[.;:])\s", antes)[-1]
        antes = re.sub(r"\\(eqref|ref)\{[^}]*\}", " ", antes)
        antes = re.sub(r"\$[^$]*\$", " ", antes)
        antes = re.sub(r"\\[a-zA-Z]+|[{}~(),]", " ", antes)
        ultimas = [w for w in antes.split() if w.lower() not in ("y", "o", "e", "de", "del", "la", "las", "el",
                                                                   "los", "en", "con", "a", "al", "por", "según")]
        if not any(DESCRIPTIVAS.search(w) for w in ultimas[-6:]):
            problemas.append(f"L{i}: remisión a ecuación sin palabra descriptiva (G36): {m.group(0)}")
    return problemas


def revisar_resumen(lineas):
    problemas = []
    prosa = [l for l in lineas if l.strip() and not l.strip().startswith("%") and "Palabras clave" not in l
             and not l.strip().startswith("\\medskip")]
    n = palabras_prosa(" ".join(prosa))
    if not 150 <= n <= 250:
        problemas.append(f"resumen de {n} palabras; debe tener entre 150 y 250 (G4)")
    if len(prosa) > 1:
        problemas.append(f"resumen en {len(prosa)} párrafos; debe ser uno (G4)")
    for l in prosa:
        if re.search(r"\\(cite|ref|eqref)", l):
            problemas.append("resumen con cita o remisión (G6)")
    clave = [l for l in lineas if "Palabras clave" in l]
    if clave:
        lista = re.sub(r".*Palabras clave:\}?", "", clave[0]).strip().rstrip(".")
        k = len([x for x in re.split(r"[;,]", lista) if x.strip()])
        if not 3 <= k <= 8:
            problemas.append(f"{k} palabras clave; deben ser de 3 a 8 (G7)")
    return problemas


def revisar(path, claves, labels):
    problemas = []
    texto = path.read_text(encoding="utf-8")
    lineas = texto.splitlines()
    cuerpo = "\n".join(sin_comentarios(l) for l in lineas)
    if cuerpo.count("{") - cuerpo.count(r"\{") != cuerpo.count("}") - cuerpo.count(r"\}"):
        problemas.append("llaves desbalanceadas")
    pila = []
    for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", cuerpo):
        if m.group(1) == "begin":
            pila.append(m.group(2))
        elif not pila or pila.pop() != m.group(2):
            problemas.append(f"\\end{{{m.group(2)}}} sin \\begin correspondiente")
    if pila:
        problemas.append(f"entornos sin cerrar: {pila}")
    problemas += revisar_ecuaciones(cuerpo)
    problemas += revisar_estilo(cuerpo)
    marcadores = set(re.findall(r"\\IfFileExists\{([^}]+)\}", cuerpo))
    en_abstract = False
    entornos = []
    for i, l in enumerate(lineas, 1):
        s = sin_comentarios(l)
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", l):
            problemas.append(f"L{i}: carácter de control (¿comando con barra invertida perdida?)")
        for fig in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", s):
            if fig not in marcadores and not (RAIZ / fig).exists():
                problemas.append(f"L{i}: figura inexistente {fig}")
        prosa = not any(e.startswith(ENTORNOS_SIN_PROSA) for e in entornos) and "\\[" not in s
        for m in re.finditer(r"\\(begin|end)\{([^}]+)\}", s):
            if m.group(1) == "begin":
                entornos.append(m.group(2))
            elif entornos:
                entornos.pop()
        if any(e.startswith("lstlisting") for e in entornos):
            continue
        if "Abstract" in s:
            en_abstract = True
        s_vis = visible(s)
        for pat in PROHIBIDAS:
            if re.search(pat, s_vis, re.I):
                problemas.append(f"L{i}: frase prohibida /{pat}/")
        for pat in ALCANCE:
            if re.search(pat, s_vis, re.I):
                problemas.append(f"L{i}: fuera del alcance (G41-G43) /{pat}/")
        for pat in JERGA:
            if re.search(pat, s_vis, re.I):
                problemas.append(f"L{i}: jerga (G31) /{pat}/")
        if PASIVA.search(re.sub(r"\$[^$]*\$", "X", s_vis)):
            problemas.append(f"L{i}: pasiva con «ser … por» (G28): «{PASIVA.search(re.sub(r'[$][^$]*[$]', 'X', s_vis)).group(0)}»")
        previa = next((sin_comentarios(x).strip() for x in reversed(lineas[:i - 1]) if x.strip()), "")
        inicio_oracion = (not lineas[i - 2].strip() if i > 1 else True) or previa.endswith((".", "!", "?"))
        if prosa and "&" not in s:
            t = s.strip()
            if re.match(r"(\\item(\[[^\]]*\])?\s*|\\caption\{)\$", t) or \
                    (inicio_oracion and t.startswith("$")) or \
                    re.search(r"(?<!\bp)(?<!\bej)(?<!\bvs)[.!?]\s+\$", t):
                problemas.append(f"L{i}: oración que empieza con un símbolo (G35)")
        problemas += revisar_remisiones(i, s)
        for pat in ANGLICISMOS:
            if re.search(pat, s, re.I) and not en_abstract and "emph" not in s and "textit" not in s:
                problemas.append(f"L{i}: anglicismo /{pat}/ (en cursiva la primera vez o traducir)")
        if ACTIVIDAD.search(s):
            problemas.append(f"L{i}: mención a actividad por código")
        if re.search(r"\d\.\d", s) and not re.search(r"\\(cite|ref|label|eqref|includegraphics|input)|http|\$|\\S|[Cc]ap\.|[Ss]ec|versi|textwidth|linewidth", s):
            if re.search(r"(?<![\w.])\d+\.\d+(?![\w.])", s):
                problemas.append(f"L{i}: posible punto decimal (usar coma)")
        if re.search(r"\\cite\{", s):
            problemas.append(f"L{i}: \\cite numérico; usar \\citet o \\citep (G38)")
    for k in re.findall(r"\\cite[a-z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", cuerpo):
        for c in k.split(","):
            if c.strip() not in claves:
                problemas.append(f"cita sin entrada en .bib: {c.strip()}")
    for k in re.findall(r"\\(?:ref|eqref|autoref|pageref)\{([^}]+)\}", cuerpo):
        if k not in labels:
            problemas.append(f"referencia sin label: {k}")
    if path.name == "00_resumen.tex":
        problemas += revisar_resumen(lineas)
    if path.name == "01c_propuesta.tex":
        for i, l in enumerate(lineas, 1):
            if re.search(r"\b(estudi(ar|a|an)|examin(ar|a|an))\b", sin_comentarios(l), re.I):
                problemas.append(f"L{i}: verbo vago en objetivos o propuesta (G13)")
    return sorted(set(problemas), key=lambda p: (int(re.match(r"L(\d+)", p).group(1)) if p.startswith("L") else 0, p))


def revisar_main(claves, labels):
    """De main.tex solo se revisan el título y los títulos de capítulos y secciones."""
    problemas = []
    for i, l in enumerate((RAIZ / "main.tex").read_text(encoding="utf-8").splitlines(), 1):
        s = sin_comentarios(l)
        m = re.search(r"\\title\{\\textbf\{(.*)\}\}", s)
        if m:
            n = palabras_prosa(m.group(1))
            if not 10 <= n <= 15:
                problemas.append(f"L{i}: título de {n} palabras; debe tener entre 10 y 15 (G1)")
            if re.search(r"[Ee]studios? sobre|[Cc]ontribuci[oó]n al|[Oo]bservaciones acerca", m.group(1)):
                problemas.append(f"L{i}: muletilla en el título (G2)")
        if re.search(r"\\(title|chapter|section|subsection)\b", s):
            for pat in PROHIBIDAS + ALCANCE + JERGA:
                if re.search(pat, visible(s), re.I):
                    problemas.append(f"L{i}: título con /{pat}/")
    return problemas


if __name__ == "__main__":
    archivos = [Path(a) for a in sys.argv[1:]] or archivos_incluidos()
    claves, labels = claves_bib(), etiquetas()
    total = 0
    if not sys.argv[1:]:
        pr = revisar_main(claves, labels)
        total += len(pr)
        print(f"== main.tex (títulos): {len(pr)} problemas")
        for p in pr:
            print("  -", p)
    for f in archivos:
        if not f.exists() or f.stat().st_size == 0:
            continue
        pr = revisar(f, claves, labels)
        total += len(pr)
        print(f"== {f.name}: {len(pr)} problemas")
        for p in pr:
            print("  -", p)
    print(f"TOTAL: {total}")
    sys.exit(1 if total else 0)
