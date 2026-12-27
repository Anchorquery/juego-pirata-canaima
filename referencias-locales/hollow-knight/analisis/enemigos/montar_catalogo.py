"""Monta docs/catalogo-enemigos-referencia.md: catalogo-borrador.md + tablas de catalogo-tablas.md.

Cada marcador <!-- T:Tabla X --> del borrador se sustituye por la sección «### Tabla X...» de las tablas,
con el título bajado un nivel.  python -I montar_catalogo.py <salida.md>
"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
borrador = (AQUI / "catalogo-borrador.md").read_text(encoding="utf-8")
tablas = (AQUI / "catalogo-tablas.md").read_text(encoding="utf-8")

secciones = {}
for bloque in re.split(r"(?m)^(?=### Tabla )", tablas):
    m = re.match(r"### (Tabla \d+(?:\.\d+)?)", bloque)
    if m:
        secciones[m.group(1)] = "#" + bloque.strip()


def sustituir(m: re.Match) -> str:
    clave = m.group(1)
    if clave not in secciones:
        raise SystemExit(f"falta {clave} en catalogo-tablas.md")
    return secciones[clave]


salida = re.sub(r"<!-- T:(Tabla \d+(?:\.\d+)?) -->", sustituir, borrador)
Path(sys.argv[1]).write_text(salida, encoding="utf-8")
print(sys.argv[1], len(salida.splitlines()), "líneas")
