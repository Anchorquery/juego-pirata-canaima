"""Evidencia estática de Tutorial_01; no extrae arte ni ejecuta el juego."""
import json
from collections import Counter
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
gen = TypeTreeGenerator("6000.0.61f1")
gen.load_local_game(str(BASE / "juego"))
env = UnityPy.load(str(BASE / "juego/Hollow Knight_Data/level6"))
env.typetree_generator = gen
objects = list(env.objects)
gos, transforms, by_go = {}, {}, {}
for obj in objects:
    if obj.type.name == "GameObject":
        gos[obj.path_id] = obj.parse_as_dict()
    elif obj.type.name == "Transform":
        t = obj.parse_as_dict()
        transforms[obj.path_id] = t
        by_go[t["m_GameObject"]["m_PathID"]] = obj.path_id

def rotate(q, v):
    x, y, z = v
    qx, qy, qz, qw = (q[k] for k in ["x", "y", "z", "w"])
    tx, ty, tz = 2*(qy*z-qz*y), 2*(qz*x-qx*z), 2*(qx*y-qy*x)
    return (x+qw*tx+qy*tz-qz*ty, y+qw*ty+qz*tx-qx*tz, z+qw*tz+qx*ty-qy*tx)

def world(tid, point=(0, 0, 0)):
    t = transforms[tid]
    scaled = tuple(point[i]*t["m_LocalScale"][a] for i, a in enumerate("xyz"))
    r = rotate(t["m_LocalRotation"], scaled)
    p = tuple(r[i]+t["m_LocalPosition"][a] for i, a in enumerate("xyz"))
    parent = t["m_Father"]["m_PathID"]
    return world(parent, p) if parent in transforms else p

def active(tid):
    t = transforms[tid]
    own = bool(gos[t["m_GameObject"]["m_PathID"]]["m_IsActive"])
    parent = t["m_Father"]["m_PathID"]
    return own and (active(parent) if parent in transforms else True)

selected = {"TransitionPoint", "HealthManager", "Walker", "Crawler", "CameraLockArea",
            "Breakable", "SoulTotem", "DamageHero", "Bench", "RespawnMarker"}
counts, rows, errors = Counter(), [], []
for obj in objects:
    if obj.type.name != "MonoBehaviour":
        continue
    try:
        head = obj.parse_monobehaviour_head()
        cls = head.m_Script.deref_parse_as_object().m_ClassName
        counts[cls] += 1
        if cls not in selected:
            continue
        gid = head.m_GameObject.path_id
        tid = by_go.get(gid)
        rows.append({"class": cls, "path_id": obj.path_id, "owner": gos[gid]["m_Name"],
                     "world": world(tid) if tid else None,
                     "active_in_hierarchy": active(tid) if tid else None,
                     "data": obj.parse_as_dict()})
    except Exception as exc:
        errors.append({"path_id": obj.path_id, "error": str(exc)})
result = {"scene": "Tutorial_01", "file": "level6", "class_counts": dict(counts),
          "object_counts": dict(Counter(o.type.name for o in objects)),
          "selected": rows, "errors": errors}
(BASE / "analisis/inicio-tutorial.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
print(json.dumps({"classes": {k: counts[k] for k in selected}, "selected": len(rows),
                  "errors": len(errors)}, ensure_ascii=False))
for row in rows:
    if row["class"] in {"TransitionPoint", "HealthManager", "CameraLockArea"}:
        print(row["class"], row["owner"], row["world"], row["active_in_hierarchy"])
