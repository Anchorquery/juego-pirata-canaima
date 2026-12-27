"""Exploracion rapida de los JSON por escena: frecuencias de acciones, estados y componentes."""
import json
import re
from collections import Counter
from pathlib import Path

AQUI = Path(__file__).resolve().parent
acc = Counter()
est = Counter()
comp = Counter()
errores = Counter()
nombres = Counter()
for p in sorted((AQUI / "escenas").glob("*.json")):
    d = json.loads(p.read_text(encoding="utf-8"))
    if "error" in d:
        errores[d["error"][:80]] += 1
        continue
    for i in d.get("instances", []):
        if "error" in i:
            errores[i["error"][:80]] += 1
            continue
        for e in i.get("errors", []):
            errores[e[:80]] += 1
        nombres[i.get("journal") or i.get("name")] += 1
        for c in i.get("components", []):
            comp[c] += 1
    for sig, f in d.get("fsm_detail", {}).items():
        if sig == "_libs":
            continue
        for s in f["states"]:
            est[re.sub(r"\s*\d+$", "", s["name"])] += 1
            for a in s["actions"]:
                acc[a["t"]] += 1
print("ERRORES", errores.most_common(20))
print("TIPOS", len(nombres))
print("ACCIONES", acc.most_common(150))
print("ESTADOS", est.most_common(200))
print("COMPONENTES", comp.most_common(120))
