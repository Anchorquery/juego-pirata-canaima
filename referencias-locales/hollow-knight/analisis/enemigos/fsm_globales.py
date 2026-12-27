"""Decodifica FSM globales de resources.assets: Roar Lock (heroe) y CameraShake (camara)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from censo_enemigos import Censo, DATA
c = Censo()
env = c.UnityPy.load(str(DATA / "resources.assets")); env.typetree_generator = c.gen
out = {}
for o in env.objects:
    if o.type.name != "MonoBehaviour":
        continue
    cls, asm = c.clase_mb(o)
    if cls != "PlayMakerFSM":
        continue
    try:
        raw = o.get_raw_data()
        if b"Roar Lock" not in raw and b"CameraShake" not in raw:
            continue
        f = c.decodificar_fsm(o)
    except Exception as e:
        continue
    if f["name"] in ("Roar Lock", "CameraShake"):
        owner = o.parse_monobehaviour_head().m_GameObject.deref().peek_name()
        out[f"{owner}/{f['name']}/{o.path_id}"] = f
(Path(__file__).parent / "fsm-globales.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print(list(out))
