"""Busca el prefab Roar Wave Emitter (resources/sharedassets) y describe componentes, FSM y collider."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from censo_enemigos import Censo, DATA
c = Censo()
out = {}
for fn in ["resources.assets"] + [f"sharedassets{i}.assets" for i in (13,)]:
    p = DATA / fn
    if not p.exists():
        continue
    env = c.UnityPy.load(str(p)); env.typetree_generator = c.gen
    for o in env.objects:
        if o.assets_file.name != fn or o.type.name != "GameObject":
            continue
        try:
            nm = o.peek_name()
        except Exception:
            continue
        if "Roar" not in nm:
            continue
        go = o.parse_as_object()
        info = {"file": fn, "tag": getattr(go, "m_Tag", None), "layer": go.m_Layer, "components": [], "children": []}
        for comp in go.m_Component:
            co = comp.component.deref()
            if co.type.name == "MonoBehaviour":
                cls, asm = c.clase_mb(co)
                entry = {"class": cls}
                if cls == "PlayMakerFSM":
                    entry["fsm"] = c.decodificar_fsm(co)
                else:
                    try:
                        d = c.leer_mb(co, cls, asm)
                        entry["data"] = {k: v for k, v in d.items() if not isinstance(v, (dict, list))}
                    except Exception as e:
                        entry["error"] = str(e)
                info["components"].append(entry)
            else:
                entry = {"class": co.type.name}
                if "Collider" in co.type.name or co.type.name in ("ParticleSystem",):
                    try:
                        d = co.parse_as_dict()
                        entry["data"] = {k: d[k] for k in ("m_IsTrigger", "m_Size", "m_Radius", "m_Enabled") if k in d}
                    except Exception:
                        pass
                info["components"].append(entry)
        try:
            tr = go.m_Component[0].component.deref_parse_as_object()
            info["children"] = [ch.deref_parse_as_object().m_GameObject.deref().peek_name() for ch in tr.m_Children]
        except Exception:
            pass
        out[f"{fn}#{o.path_id}:{nm}"] = info
    del env
(Path(__file__).parent / "roar-prefabs.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
for k, v in out.items():
    print(k, v["tag"], v["layer"], [x["class"] for x in v["components"]], v["children"][:8])
