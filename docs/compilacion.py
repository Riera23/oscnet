"""Compila a PDF los dos documentos LaTeX del repositorio:

- docs/libro/main.tex       -> el trabajo final completo (requiere pdflatex
                               y bibtex, varias pasadas para resolver
                               referencias cruzadas, numeracion y citas).
- docs/plan_trabajo.tex     -> el plan de trabajo (bibliografia manual con
                               thebibliography, sin bibtex; dos pasadas
                               alcanzan).

pylatex no se usa para generar estos documentos (su API de Document/Section
sirve para construir un .tex nuevo desde Python, no para compilar un .tex ya
escrito a mano con preambulo propio); se usa pdflatex y bibtex directamente
via subprocess, que es lo que corresponde para compilar fuentes existentes.
Se deja Document/Command importados solo porque el usuario ya los habia
puesto; no se usan.

Uso:
    python3 docs/compilacion.py            # compila ambos documentos
    python3 docs/compilacion.py --plan     # solo el plan de trabajo
    python3 docs/compilacion.py --libro    # solo el trabajo final
    python3 docs/compilacion.py --open     # ademas intenta abrir los PDF
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from pylatex import Document, Section, Subsection, Command  # noqa: F401  (no se usan, ver docstring)
from pylatex.utils import italic, NoEscape  # noqa: F401

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent


def _run(cmd: list[str], cwd: Path, log_tail: int = 40) -> bool:
    """Corre un comando de compilacion, no interactivo. Devuelve True si salio
    con exito; si falla, imprime las ultimas lineas de salida para diagnosticar."""
    print(f"  $ {' '.join(cmd)}   (en {cwd})")
    proc = subprocess.run(
        cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        print(f"  -> FALLÓ (código {proc.returncode}). Últimas {log_tail} líneas:")
        lines = proc.stdout.splitlines()
        print("\n".join(lines[-log_tail:]))
        return False
    return True


def check_tools() -> bool:
    missing = [t for t in ("pdflatex", "bibtex") if shutil.which(t) is None]
    if missing:
        print(f"Faltan en el PATH: {', '.join(missing)}. Instalá una distribución "
              f"TeX (texlive-full o similar) antes de compilar.")
        return False
    return True


def compile_plan(open_pdf: bool = False) -> bool:
    """docs/plan_trabajo.tex: bibliografía manual (thebibliography), sin
    bibtex. Dos pasadas de pdflatex alcanzan para resolver \\cite y \\ref."""
    tex = "plan_trabajo.tex"
    print(f"\n== Compilando {tex} ==")
    cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex]
    ok = _run(cmd, cwd=HERE) and _run(cmd, cwd=HERE)
    pdf = HERE / "plan_trabajo.pdf"
    if ok and pdf.exists():
        print(f"  OK -> {pdf}")
        if open_pdf:
            _try_open(pdf)
    return ok


def compile_libro(open_pdf: bool = False) -> bool:
    """docs/libro/main.tex: bibliografía en referencias.bib vía bibtex, y
    \\tableofcontents/\\listoffigures/\\listoftables más citas por orden de
    aparición (bibliographystyle unsrt), que necesitan varias pasadas:
    pdflatex -> bibtex -> pdflatex -> pdflatex."""
    libro_dir = REPO_ROOT / "docs" / "libro"
    tex = "main.tex"
    aux = "main"
    print(f"\n== Compilando {libro_dir / tex} ==")
    cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", tex]
    steps = [
        lambda: _run(cmd, cwd=libro_dir),
        lambda: _run(["bibtex", aux], cwd=libro_dir),
        lambda: _run(cmd, cwd=libro_dir),
        lambda: _run(cmd, cwd=libro_dir),
    ]
    ok = True
    for step in steps:
        ok = step() and ok
        if not ok:
            break
    pdf = libro_dir / "main.pdf"
    if ok and pdf.exists():
        print(f"  OK -> {pdf}")
        if open_pdf:
            _try_open(pdf)
    return ok


def _try_open(pdf: Path) -> None:
    opener = "xdg-open" if sys.platform.startswith("linux") else "open"
    if shutil.which(opener):
        subprocess.Popen([opener, str(pdf)])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", action="store_true", help="compilar solo plan_trabajo.tex")
    parser.add_argument("--libro", action="store_true", help="compilar solo docs/libro/main.tex")
    parser.add_argument("--open", action="store_true", help="abrir los PDF generados")
    args = parser.parse_args()

    if not check_tools():
        return 1

    do_plan = args.plan or not (args.plan or args.libro)
    do_libro = args.libro or not (args.plan or args.libro)

    ok = True
    if do_plan:
        ok = compile_plan(open_pdf=args.open) and ok
    if do_libro:
        ok = compile_libro(open_pdf=args.open) and ok

    if not ok:
        print("\nHubo errores de compilación. Revisá el log de arriba.")
        return 1
    print("\nTodo compiló sin errores.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
