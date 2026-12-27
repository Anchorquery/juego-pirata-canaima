"""Escala del Knight: colisionador, sprite tk2d y transform (resources.assets)."""
import json
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
env = UnityPy.load(str(BASE / "juego/Hollow Knight_Data/resources.assets")); env.typetree_generator = gen
objs = {o.path_id: o for o in env.objects}
hero = objs[20549].parse_as_dict(check_read=False)
gid = hero["m_GameObject"]["m_PathID"]
go = objs[gid].parse_as_dict()
out = {"game_object": go["m_Name"], "components": []}
for comp in go["m_Component"]:
    pid = comp["component"]["m_PathID"]
    o = objs.get(pid)
    if o is None:
        continue
    row = {"type": o.type.name, "path_id": pid}
    try:
        if o.type.name == "MonoBehaviour":
            head = o.parse_monobehaviour_head()
            row["class"] = head.m_Script.deref_parse_as_object().m_ClassName
            if row["class"] in ("tk2dSprite", "tk2dSpriteAnimator"):
                d = o.parse_as_dict(check_read=False)
                row["data"] = {k: v for k, v in d.items() if not isinstance(v, list)}
        elif o.type.name in ("BoxCollider2D", "Transform", "Rigidbody2D", "CircleCollider2D"):
            row["data"] = o.parse_as_dict()
    except Exception as exc:
        row["error"] = str(exc)
    out["components"].append(row)
print(json.dumps(out, indent=1, default=str)[:6000])
(BASE / "analisis/escala-heroe.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
