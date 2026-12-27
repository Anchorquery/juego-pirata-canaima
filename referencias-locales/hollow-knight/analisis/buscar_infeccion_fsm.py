"""Busca en una escena las FSM de PlayMaker que usan 'crossroadsInfected' y muestra estado, acción y parámetros."""
import sys, json
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
CLAVE = sys.argv[2] if len(sys.argv) > 2 else "crossroadsInfected"
env = UnityPy.load(str(DATA / f"level{sys.argv[1]}")); env.typetree_generator = gen
for o in env.objects:
    if o.type.name != "MonoBehaviour": continue
    raw = o.get_raw_data()
    if CLAVE.encode() not in raw: continue
    try:
        t = o.read_typetree()
    except Exception as e:
        print("no se pudo leer", o.path_id, e); continue
    go = ""
    try: go = o.read().m_GameObject.read().m_Name
    except Exception: pass
    fsm = t.get("fsm")
    if not fsm:
        print(f"[{go}] componente con claves {list(t)[:12]}"); print({k: v for k, v in t.items() if isinstance(v, (str, int, float, bool))}); continue
    print(f"== objeto '{go}' FSM '{fsm.get('name')}'")
    for st in fsm["states"]:
        ad = st["actionData"]
        sp = ad.get("stringParams", [])
        names = ad.get("actionNames", [])
        if any(CLAVE in s for s in sp) or any(CLAVE in (fs.get("value") or "") for fs in ad.get("fsmStringParams", [])):
            trans = [(tr["fsmEvent"]["name"], tr["toState"]) for tr in st.get("transitions", [])]
            print("  estado:", st["name"], "| acciones:", [n.split(".")[-1] for n in names], "| trans:", trans)
            print("    strings:", [s for s in sp if s][:12], [fs.get("value") for fs in ad.get("fsmStringParams", []) if fs.get("value")][:12])
