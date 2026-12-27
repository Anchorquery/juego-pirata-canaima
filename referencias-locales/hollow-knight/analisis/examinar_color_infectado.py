"""Color de las salas del Cruce: SceneManager (sano) frente a GradeOverride/GradeMarker que activa la infección."""
import json
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
B = Path(__file__).resolve().parent
BASE = B.parent
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
d = json.loads((B / "cruce-infectado.json").read_text(encoding="utf-8"))
cache, filas = {}, []
def col(c): return [round(c[k], 3) for k in ("r", "g", "b")] if isinstance(c, dict) else c
for esc, v in d.items():
    env = UnityPy.load(str(BASE / f"juego/Hollow Knight_Data/level{v['indice']}")); env.typetree_generator = gen
    objs = {o.path_id: o for o in env.objects}
    padre, go_tr, nom = {}, {}, {}
    for o in objs.values():
        if o.type.name == "Transform":
            t = o.read(); padre[o.path_id] = t.m_Father.path_id; go_tr[t.m_GameObject.path_id] = o.path_id
        elif o.type.name == "GameObject": nom[o.path_id] = o.read().m_Name
    tr_go = {t: g for g, t in go_tr.items()}
    def ruta(g):
        t, p = go_tr.get(g), []
        while t: p.append(nom.get(tr_go.get(t), "?")); t = padre.get(t)
        return "/".join(reversed(p))
    sm, grades = None, []
    for o in objs.values():
        if o.type.name != "MonoBehaviour": continue
        try:
            h = o.parse_monobehaviour_head(); k = h.m_Script.path_id
            if k not in cache: cache[k] = h.m_Script.deref_parse_as_object().m_ClassName
            cls = cache[k]
            if cls not in ("SceneManager", "GradeOverride", "GradeMarker"): continue
            t = o.parse_as_dict()
        except Exception:
            continue
        fila = {"saturacion": round(t.get("saturation", 0), 3), "ambiente": col(t.get("ambientColor") or t.get("defaultColor")),
                "intensidad": round(t.get("ambientIntensity", t.get("defaultIntensity", 0)) or 0, 3), "luz_heroe": col(t.get("heroLightColor"))}
        if cls == "SceneManager": sm = fila
        else: grades.append({"clase": cls, "ruta": ruta(h.m_GameObject.path_id), **fila})
    infect = [g for g in grades if "nfect" in g["ruta"]]
    if infect: filas.append({"sala": esc, "sano": sm, "infectado": infect})
(B / "cruce-infectado-color.json").write_text(json.dumps(filas, indent=1, ensure_ascii=False), encoding="utf-8")
for f in filas:
    g = f["infectado"][0]
    print(f"{f['sala']:16s} sat {f['sano']['saturacion']}->{g['saturacion']}  amb {f['sano']['ambiente']}->{g['ambiente']}  int {f['sano']['intensidad']}->{g['intensidad']}  heroe {f['sano']['luz_heroe']}->{g['luz_heroe']}  ({len(f['infectado'])} {g['clase']})")
