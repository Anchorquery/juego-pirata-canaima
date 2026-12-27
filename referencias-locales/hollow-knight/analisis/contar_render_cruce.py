"""Renderers y enemigos totales por sala del Cruce, para saber qué parte añade la infección."""
import json
from collections import Counter
from pathlib import Path
import UnityPy
B = Path(__file__).resolve().parent
res = json.loads((B / "cruce-infectado-resumen.json").read_text(encoding="utf-8"))
d = json.loads((B / "cruce-infectado.json").read_text(encoding="utf-8"))
tot = Counter()
for s in res["por_sala"]:
    c = Counter(o.type.name for o in UnityPy.load(str(B.parent / f"juego/Hollow Knight_Data/level{d[s['sala']]['indice']}")).objects)
    s["renderers_sala"] = c["SpriteRenderer"] + c["MeshRenderer"]; s["particulas_sala"] = c["ParticleSystem"]
    tot["renderers"] += s["renderers_sala"]; tot["particulas"] += c["ParticleSystem"]
res["totales_salas"] = dict(tot)
(B / "cruce-infectado-resumen.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(dict(tot), res["totales"]["aparece"]["sprites"] + res["totales"]["aparece"]["mallas"])
