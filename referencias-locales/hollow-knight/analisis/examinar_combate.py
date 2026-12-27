"""Metadatos de combate, sin exportar imágenes ni ejecutar el juego de referencia."""
import json
from pathlib import Path
from collections import Counter
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
gen = TypeTreeGenerator("6000.0.61f1")
gen.load_local_game(str(BASE / "juego"))
out = {"scene": [], "slash_prefabs": [], "time_manager": [], "errors": [], "class_counts": {}}
for filename in ["level128", "resources.assets", "globalgamemanagers"]:
    print("READ", filename, flush=True)
    env = UnityPy.load(str(DATA / filename))
    env.typetree_generator = gen
    counts = Counter()
    for obj in list(env.objects):
        try:
            if obj.type.name == "TimeManager":
                out["time_manager"].append({"file": filename, "path_id": obj.path_id, "data": obj.parse_as_dict()})
            if obj.type.name != "MonoBehaviour":
                continue
            head = obj.parse_monobehaviour_head()
            script = head.m_Script.deref_parse_as_object()
            cls = script.m_ClassName
            counts[cls] += 1
            selected = (filename == "level128" and cls in
                        {"Walker", "HealthManager", "Recoil", "EnemyDeathEffects",
                         "EnemyHitEffectsUninfected", "EnemyHitEffectsArmoured", "SpriteFlash"})
            selected = selected or (filename == "resources.assets" and cls == "NailSlash")
            if not selected:
                continue
            owner = head.m_GameObject.deref_parse_as_object().m_Name
            record = {"file": filename, "path_id": obj.path_id,
                      "class": cls, "owner": owner, "data": obj.parse_as_dict()}
            out["scene" if filename == "level128" else "slash_prefabs"].append(record)
        except Exception as exc:
            out["errors"].append({"file": filename, "path_id": obj.path_id, "error": str(exc)})
    out["class_counts"][filename] = dict(counts)
    print("DONE", filename, "records", len(out["scene"]), len(out["slash_prefabs"]), "errors", len(out["errors"]), flush=True)
    del env
path = BASE / "analisis/combate-y-locomocion.json"
path.write_text(json.dumps(out, indent=2, default=str), encoding="utf-8")
print("SAVED", path, flush=True)
for item in out["scene"]:
    if "Moss Walker (3)" == item["owner"]:
        print("MOSS", item["class"], json.dumps(item["data"], default=str), flush=True)
print("TIME", json.dumps(out["time_manager"]), flush=True)
