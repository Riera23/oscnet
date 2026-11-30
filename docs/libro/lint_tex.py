"""Verificación estática de los .tex del libro (no hay LaTeX instalado).

Uso: python lint_tex.py [archivo.tex ...]   (sin argumentos, revisa capitulos/ y anexos/)

Comprueba: balance de \\begin/\\end y de llaves, frases prohibidas por la guía de
estilo, menciones a «Actividad X.Y», anglicismos frecuentes, \\cite sin entrada
en referencias.bib, \\ref/\\eqref sin \\label en el libro.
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
ANGLICISMOS = [r"state[- ]of[- ]the[- ]art", r"\bframework\b", r"\bbenchmark", r"\bsolver", r"\bspeedup",
               r"\baccuracy\b", r"\bfeedback\b", r"\bsetup\b"]
ACTIVIDAD = re.compile(r"[Aa]ctividad(es)?\s*\d|\bA\d\.\d\b")


def claves_bib():
    bib = RAIZ / "referencias.bib"
    txt = bib.read_text(encoding="utf-8") if bib.exists() else ""
    return set(re.findall(r"@\w+\{([^,\s]+),", txt))


def etiquetas():
    out = set()
    for f in list((RAIZ / "capitulos").glob("*.tex")) + list((RAIZ / "anexos").glob("*.tex")) + [RAIZ / "main.tex"]:
        txt = f.read_text(encoding="utf-8")
        out |= set(re.findall(r"\\label\{([^}]+)\}", txt)) | set(re.findall(r"label=\{([^}]+)\}", txt))
    return out


def sin_comentarios(linea):
    return re.sub(r"(?<!\\)%.*", "", linea)


def revisar(path, claves, labels):
    problemas = []
    lineas = path.read_text(encoding="utf-8").splitlines()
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
    en_codigo = False
    en_abstract = False
    figuras = RAIZ / "figuras"
    for i, l in enumerate(lineas, 1):
        s = sin_comentarios(l)
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", l):
            problemas.append(f"L{i}: carácter de control (¿comando con barra invertida perdida?)")
        for fig in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", s):
            if not (RAIZ / fig).exists():
                problemas.append(f"L{i}: figura inexistente {fig}")
        if r"\begin{lstlisting}" in s:
            en_codigo = True
        if en_codigo:
            if r"\end{lstlisting}" in s:
                en_codigo = False
            continue
        if "Abstract" in s:
            en_abstract = True
        s_vis = re.sub(r"\\(?:label|ref|eqref|cite[a-z]*|includegraphics(?:\[[^\]]*\])?|input)\{[^}]*\}", "", s)
        for pat in PROHIBIDAS:
            if re.search(pat, s_vis, re.I):
                problemas.append(f"L{i}: frase prohibida /{pat}/")
        for pat in ANGLICISMOS:
            if re.search(pat, s, re.I) and not en_abstract and "emph" not in s and "textit" not in s and "lstlisting" not in s:
                problemas.append(f"L{i}: anglicismo /{pat}/ (en cursiva la primera vez o traducir)")
        if ACTIVIDAD.search(s):
            problemas.append(f"L{i}: mención a actividad por código")
        if re.search(r"\d\.\d", s) and not re.search(r"\\(cite|ref|label|eqref|includegraphics|input)|http|\$|\\S|[Cc]ap\.|[Ss]ec|versi", s):
            if re.search(r"(?<![\w.])\d+\.\d+(?![\w.])", s):
                problemas.append(f"L{i}: posible punto decimal (usar coma)")
    for k in re.findall(r"\\cite[a-z]*\{([^}]+)\}", cuerpo):
        for c in k.split(","):
            if c.strip() not in claves:
                problemas.append(f"cita sin entrada en .bib: {c.strip()}")
    for k in re.findall(r"\\(?:ref|eqref|autoref|pageref)\{([^}]+)\}", cuerpo):
        if k not in labels:
            problemas.append(f"referencia sin label: {k}")
    return sorted(set(problemas))


if __name__ == "__main__":
    archivos = [Path(a) for a in sys.argv[1:]] or sorted((RAIZ / "capitulos").glob("*.tex")) + sorted((RAIZ / "anexos").glob("*.tex"))
    claves, labels = claves_bib(), etiquetas()
    total = 0
    for f in archivos:
        if not f.exists() or f.stat().st_size == 0:
            continue
        pr = revisar(f, claves, labels)
        total += len(pr)
        print(f"== {f.name}: {len(pr)} problemas")
        for p in pr:
            print("  -", p)
    sys.exit(1 if total else 0)
