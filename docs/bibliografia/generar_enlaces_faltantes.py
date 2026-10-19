"""Regenerate the list of search/DOI links for bibliography keys that are
cited in docs/libro/ but have no PDF yet in docs/bibliografia/.

Usage: python docs/bibliografia/generar_enlaces_faltantes.py [--open]

Without --open, just prints "key -> url" for every missing key (one per
line), so it can be piped or redirected. With --open, opens each URL in the
default browser in small batches with a pause in between.

To mark a key as "backed" once its PDF is identified and dropped into
docs/bibliografia/, add it to BACKED below.
"""

from __future__ import annotations

import argparse
import re
import time
import urllib.parse
import webbrowser
from pathlib import Path

LIBRO = Path(__file__).resolve().parent.parent / "libro"

BACKED = {
    "acebron2005", "ashwin2016", "csaba2020", "todrisanial2024",
    "hoppensteadt2000", "grollier2020", "scellier2017", "wang2024",
    "strogatz2000", "hopfield1982", "khalil2002", "pecora1998",
    "pikovsky2001", "winfree1980", "sakaguchi1986",
    "kennedyeberhart1997binary", "amit1985", "kuznetsov1998",
    "stanleymiikkulainen2002neat", "lasalle1960", "ignatov2015",
    "laborieux2021", "eibensmith2015", "izhikevich2007",
    "jamieson2016hyperband", "mohar1997", "ernoult2019", "pineda1987",
    "minsky1969", "rageau2025", "yi2018", "shukla2014", "kosterlitz1973",
    "sanders2007", "movellan1991", "xieseung2003", "lillicrap2016",
    "stern2021", "realregularized2019", "uci",
}


def parse_bib(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    entries = re.split(r"\n(?=@)", text)
    data = {}
    for e in entries:
        m = re.match(r"@(\w+)\{([^,]+),", e)
        if not m:
            continue
        key = m.group(2).strip()
        title_m = re.search(r"title\s*=\s*\{([^}]+)\}", e, re.S)
        author_m = re.search(r"author\s*=\s*\{([^}]+)\}", e, re.S)
        year_m = re.search(r"year\s*=\s*\{([^}]+)\}", e)
        doi_m = re.search(r"doi\s*=\s*\{([^}]+)\}", e)
        data[key] = {
            "title": re.sub(r"[{}]", "", (title_m.group(1).strip() if title_m else "?")).replace("\n", " "),
            "author": (author_m.group(1).strip() if author_m else "?").replace("\n", " "),
            "year": year_m.group(1).strip() if year_m else "?",
            "doi": doi_m.group(1).strip() if doi_m else None,
        }
    return data


def used_keys(chapter_dir: Path) -> list[str]:
    keys: set[str] = set()
    for tex in list((chapter_dir / "capitulos").glob("*.tex")) + list((chapter_dir / "anexos").glob("*.tex")):
        for m in re.finditer(r"\\cite[a-z]*\{([^}]+)\}", tex.read_text(encoding="utf-8")):
            keys.update(k.strip() for k in m.group(1).split(","))
    return sorted(keys)


def link_for(entry: dict) -> str:
    if entry.get("doi"):
        return f"https://doi.org/{entry['doi']}"
    q = urllib.parse.quote_plus(f"{entry['title']} {entry['author']}")
    return f"https://scholar.google.com/scholar?q={q}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--open", action="store_true", help="open each link in the default browser")
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--pause", type=float, default=5.0, help="seconds between batches")
    args = ap.parse_args()

    bib = parse_bib(LIBRO / "referencias.bib")
    used = used_keys(LIBRO)
    missing = [k for k in used if k not in BACKED]

    print(f"# {len(used)} claves citadas, {len(used) - len(missing)} con PDF, {len(missing)} sin PDF\n")
    links = []
    for k in missing:
        entry = bib.get(k, {"title": "???", "author": "???", "doi": None})
        url = link_for(entry)
        links.append(url)
        print(f"{k}\t{url}")

    if args.open:
        for i in range(0, len(links), args.batch_size):
            for url in links[i:i + args.batch_size]:
                webbrowser.open_new_tab(url)
            if i + args.batch_size < len(links):
                time.sleep(args.pause)


if __name__ == "__main__":
    main()
