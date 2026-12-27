"""Medidas (unidades) de los sprites del Knight en su colección tk2d."""
import json, statistics
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
BASE = Path(__file__).resolve().parent.parent
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
env = UnityPy.load(str(BASE / "juego/Hollow Knight_Data/resources.assets")); env.typetree_generator = gen
obj = next(o for o in env.objects if o.path_id == 20545)
d = obj.parse_as_dict(check_read=False)
defs = d["spriteDefinitions"]
print("coleccion", d.get("spriteCollectionName"), "n", len(defs), "keys", list(defs[0].keys()))
filas = []
for i, s in enumerate(defs):
    b = s.get("boundsData"); u = s.get("untrimmedBoundsData")
    filas.append({"i": i, "name": s.get("name"), "bounds": b, "untrimmed": u, "texel": s.get("texelSize")})
print(json.dumps(filas[397], default=str))
for f in filas:
    if f["name"] and any(k in f["name"].lower() for k in ("idle", "run", "jump", "airborne")) and f["i"] % 1 == 0:
        pass
idle = [f for f in filas if f["name"] and f["name"].lower().startswith("idle")]
print("idle", [(f["name"], f["bounds"][1] if f["bounds"] else None) for f in idle[:12]])
(BASE / "analisis/escala-sprites-knight.json").write_text(json.dumps(filas, default=str), encoding="utf-8")
