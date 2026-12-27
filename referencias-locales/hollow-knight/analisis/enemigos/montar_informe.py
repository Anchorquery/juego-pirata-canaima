"""Monta docs/analisis-enemigos-hollow-knight.md a partir de plantilla-informe.md y las tablas generadas."""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("C:/Users/Pruebas/Desktop/apps/juego-pirata-canaima")
plantilla = (AQUI / "plantilla-informe.md").read_text(encoding="utf-8")
tablas = (AQUI / "tablas-informe.md").read_text(encoding="utf-8")
rug = (AQUI / "seccion-rugidos.md").read_text(encoding="utf-8")


def seccion(texto, titulo):
    m = re.search(r"^## " + re.escape(titulo) + r"[^\n]*\n(.*?)(?=^## |\Z)", texto, re.S | re.M)
    return m.group(1).strip()


rellenos = {
    "RUGIDOS_A": seccion(rug, "A"), "RUGIDOS_B": seccion(rug, "B"), "RUGIDOS_C": seccion(rug, "C"),
    "ARQUETIPOS": seccion(tablas, "Resumen por arquetipo"), "PESADOS": seccion(tablas, "Ataques de pesados"),
    "TIPOS": seccion(tablas, "Tabla de tipos"),
}
for k, v in rellenos.items():
    plantilla = plantilla.replace("{{" + k + "}}", v)
assert "{{" not in plantilla
destino = REPO / "docs" / "analisis-enemigos-hollow-knight.md"
destino.write_text(plantilla, encoding="utf-8", newline="\n")
print(destino, len(plantilla.splitlines()), "líneas")
