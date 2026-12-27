"""Despiece privado de tres sprites para estudiar silueta y ensamblaje."""
import json
from pathlib import Path
import UnityPy
BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
out = BASE / "analisis/despiece-privado"
out.mkdir(exist_ok=True)
env = UnityPy.load(str(DATA / "resources.assets"))
wanted = {3098: "pared_tutorial.png", 3454: "borde_suelo.png", 2959: "roca_primer_plano.png"}
for obj in list(env.objects):
    if obj.type.name == "Sprite" and obj.path_id in wanted:
        spr = obj.parse_as_object()
        spr.image.save(out / wanted[obj.path_id])
        print("SPRITE", spr.m_Name, wanted[obj.path_id])
d = json.loads((BASE / "analisis/inicio-montaje-artistico.json").read_text(encoding="utf-8"))
for cls in ["tk2dTileMap", "SceneManager", "BlurPlane"]:
    for comp in d["components"]:
        if comp["class"] == cls:
            print("COMPONENT", cls, json.dumps(comp["data"], ensure_ascii=False, default=str)[:7000])
for key in ["resources.assets:3098", "resources.assets:3454", "resources.assets:2959"]:
    rows = [r for r in d["renderers"] if r.get("sprite") == key and r["active"] and r["enabled"]]
    print("ASSEMBLY", d["sprites"][key]["name"], "active", len(rows))
    print(json.dumps([{"hierarchy":r["hierarchy"],"world":r["world"],"scale":r["scale_local"],"color":r["color"],"materials":r["materials"]} for r in rows[:6]], ensure_ascii=False))
    if rows:
        print("MATERIAL", json.dumps([d["materials"][k] for k in rows[0]["materials"]],ensure_ascii=False)[:2400])

