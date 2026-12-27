"""Montaje del terreno de Tutorial_01: metadatos, sin exportar sprites ni texturas."""
import json
from collections import Counter, defaultdict
from pathlib import Path
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

# Reutiliza únicamente las funciones de jerarquía y transformación ya verificadas.
helper = Path(__file__).with_name("examinar_profundidad.py").read_text(encoding="utf-8")
prefix = helper.split("renderers, selected = [], []")[0].replace("'level128'", "'level6'")
prefix = prefix.replace("elif o.type.name == 'Transform':", "elif o.type.name in ('Transform', 'RectTransform'):")
exec(prefix)
gen = TypeTreeGenerator("6000.0.61f1")
gen.load_local_game(str(BASE / "juego"))
env.typetree_generator = gen
counts = Counter(o.type.name for o in objects)
collider_gos = set()
colliders, renderers, errors, mono = [], [], [], []
sprites, materials = {}, {}
groups, instances = Counter(), Counter()

for obj in objects:
    if obj.type.name not in {"BoxCollider2D", "PolygonCollider2D", "EdgeCollider2D", "CircleCollider2D"}:
        continue
    try:
        data = obj.parse_as_dict()
        gid = data["m_GameObject"]["m_PathID"]
        collider_gos.add(gid)
        tid = by_go[gid]
        colliders.append({"type": obj.type.name, "owner": gos[gid]["m_Name"],
                          "hierarchy": hierarchy(tid), "world": world(tid),
                          "active": active(tid), "enabled": data.get("m_Enabled"),
                          "is_trigger": data.get("m_IsTrigger"), "data": data})
    except Exception as exc:
        errors.append({"phase": "collider", "id": obj.path_id, "error": str(exc)})

for obj in objects:
    try:
        if obj.type.name == "MonoBehaviour":
            head = obj.parse_monobehaviour_head()
            cls = head.m_Script.deref_parse_as_object().m_ClassName
            if cls in {"tk2dTileMap", "SceneManager", "BlurPlane", "CameraLockArea"}:
                gid = head.m_GameObject.path_id
                data = obj.parse_as_dict()
                mono.append({"class": cls, "owner": gos[gid]["m_Name"],
                             "keys": list(data), "data": data if cls != "tk2dTileMap" else
                             {k:v for k,v in data.items() if not isinstance(v, (list, dict))}})
            continue
        if obj.type.name not in {"SpriteRenderer", "MeshRenderer"}:
            continue
        data = obj.parse_as_dict()
        gid = data["m_GameObject"]["m_PathID"]
        tid = by_go[gid]
        parsed = obj.parse_as_object()
        row = {"id": obj.path_id, "type": obj.type.name, "name": gos[gid]["m_Name"],
               "hierarchy": hierarchy(tid), "world": world(tid),
               "scale_local": transforms[tid]["m_LocalScale"],
               "active": active(tid), "enabled": data.get("m_Enabled"),
               "same_object_collider": gid in collider_gos,
               "color": data.get("m_Color"), "sorting_order": data.get("m_SortingOrder"),
               "materials": []}
        if obj.type.name == "SpriteRenderer" and parsed.m_Sprite.path_id:
            spr = parsed.m_Sprite.deref()
            key = str(spr.assets_file.name) + ":" + str(spr.path_id)
            if key not in sprites:
                sd = spr.parse_as_dict()
                sprites[key] = {"name": sd.get("m_Name"), "rect": sd.get("m_Rect"),
                                "pixels_per_unit": sd.get("m_PixelsToUnits")}
            row["sprite"] = key
            instances[key] += 1
        for ptr in parsed.m_Materials:
            if not ptr.path_id:
                continue
            mat = ptr.deref()
            key = str(mat.assets_file.name) + ":" + str(mat.path_id)
            if key not in materials:
                md = mat.parse_as_dict()
                sh = mat.parse_as_object().m_Shader.deref().parse_as_dict()
                materials[key] = {"name": md.get("m_Name"),
                                  "shader": sh.get("m_Name") or sh.get("m_ParsedForm", {}).get("m_Name"),
                                  "properties": md.get("m_SavedProperties")}
            row["materials"].append(key)
        if row["active"] and row["enabled"]:
            groups[row["hierarchy"].split("/")[0]] += 1
        renderers.append(row)
    except Exception as exc:
        errors.append({"phase": "render_or_mono", "id": obj.path_id, "error": str(exc)})

result = {"scene": "Tutorial_01", "file": "level6", "counts": dict(counts),
          "renderers": renderers, "colliders": colliders, "sprites": sprites,
          "materials": materials, "components": mono, "groups": dict(groups), "errors": errors}
(BASE / "analisis/inicio-montaje-artistico.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
print("OBJECTS", json.dumps(dict(counts)))
print("GROUPS", json.dumps(groups.most_common(18)))
print("SPRITES", len(sprites), "MATERIALS", len(materials), "ERRORS", len(errors))
print("REPEATED", json.dumps([{"name": sprites[k]["name"], "instances":v} for k,v in instances.most_common(16)]))
print("MATERIALS", json.dumps([{"name":m["name"], "shader":m["shader"]} for m in materials.values()]))
for group, count in groups.most_common(12):
    rows = [r for r in renderers if r["hierarchy"].split("/")[0] == group]
    print("GROUP_SAMPLE", group, count, json.dumps([{"name": r["name"], "world":r["world"], "sprite":sprites.get(r.get("sprite"),{}).get("name"),"collider":r["same_object_collider"]} for r in rows[:4]]))
print("ERROR_EXAMPLES", json.dumps(errors[:5]))

