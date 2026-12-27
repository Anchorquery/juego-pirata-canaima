"""Qué cambia en el Cruce Olvidado cuando PlayerData.crossroadsInfected pasa a true.

Para cada escena: objetos que se activan o desactivan con esa marca, y qué contienen
(enemigos, sprites, partículas, luces, audio, peligros). También el SceneManager
(música infectada, saturación). Escribe analisis/cruce-infectado.json.
"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
CLAVE = b"crossroadsInfected"
escenas = json.loads((BASE / "analisis/ajustes-unity.json").read_text(encoding="utf-8"))["settings"]["BuildSettings"]["data"]["scenes"]
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
indices = [int(a) for a in sys.argv[1:]] or [i for i, p in enumerate(escenas) if "Crossroads" in p] + [7, 19, 189, 219, 272]
cache = {}
salida = {}
for i in indices:
    nombre = Path(escenas[i]).stem
    env = UnityPy.load(str(DATA / f"level{i}")); env.typetree_generator = gen
    objs = {o.path_id: o for o in env.objects}
    gos, padre, hijos, comps = {}, {}, defaultdict(list), defaultdict(list)
    tr_de_go = {}
    for o in objs.values():
        if o.type.name == "GameObject":
            gos[o.path_id] = o.read().m_Name
        elif o.type.name in ("Transform", "RectTransform"):
            d = o.read()
            tr_de_go[d.m_GameObject.path_id] = o.path_id
            padre[o.path_id] = d.m_Father.path_id
            hijos[o.path_id] = [c.path_id for c in d.m_Children]
    go_de_tr = {t: g for g, t in tr_de_go.items()}
    togglers, scene_mgr = [], None
    for o in objs.values():
        tn = o.type.name
        if tn == "MonoBehaviour":
            try:
                head = o.parse_monobehaviour_head()
                k = (getattr(head.m_Script, "file_id", 0), head.m_Script.path_id)
                if k not in cache: cache[k] = head.m_Script.deref_parse_as_object().m_ClassName
                cls = cache[k]; gid = head.m_GameObject.path_id
            except Exception:
                continue
            comps[gid].append(cls)
            raw = o.get_raw_data()
            if CLAVE in raw:
                cad = [c.decode("latin1") for c in re.findall(rb"[\x20-\x7e]{3,}", raw)]
                m = re.search(rb"\x13\x00\x00\x00Active If Bool True", raw)
                valor = raw[m.start() + 36] if m else None
                togglers.append((gid, cls, cad, valor))
            if cls == "SceneManager":
                try:
                    d = o.parse_as_dict()
                    scene_mgr = {"saturation": d.get("saturation"), "musica_infectada": bool(d.get("infectedMusicCue", {}).get("m_PathID")),
                                 "color": d.get("defaultColor"), "intensidad": d.get("defaultIntensity"), "luz_heroe": d.get("heroLightColor")}
                except Exception as e:
                    scene_mgr = {"error": str(e)}
        elif tn not in ("GameObject", "Transform", "RectTransform"):
            try:
                gid = o.read().m_GameObject.path_id
                comps[gid].append(tn)
            except Exception:
                pass
    def subarbol(gid):
        pila, out = [tr_de_go.get(gid)], []
        while pila:
            t = pila.pop()
            if t is None: continue
            out.append(go_de_tr.get(t)); pila.extend(hijos.get(t, []))
        return [g for g in out if g is not None]
    def ruta(gid):
        t, partes = tr_de_go.get(gid), []
        while t: partes.append(gos.get(go_de_tr.get(t), "?")); t = padre.get(t)
        return "/".join(reversed(partes))
    filas = []
    for gid, cls, cad, valor in togglers:
        texto = " ".join(cad)
        if valor is not None: modo = "aparece" if valor == 1 else "desaparece"
        elif cls.lower().startswith("deactivateifplayerdatatrue") or ("DEACTIVATE" in texto or "DESTROY" in texto): modo = "desaparece?"
        else: modo = "?"
        sub = subarbol(gid)
        c = Counter(x for g in sub for x in comps[g])
        enemigos = sorted({gos[g] for g in sub if "HealthManager" in comps[g]})
        filas.append({"objeto": ruta(gid), "componente": cls, "fsm": cad[0] if cad else "", "modo": modo,
                      "descendientes": len(sub), "enemigos": enemigos,
                      "sprites": c["SpriteRenderer"], "mallas": c["MeshRenderer"], "particulas": c["ParticleSystem"],
                      "audio": c["AudioSource"], "colisiones": sum(v for k, v in c.items() if k.endswith("Collider2D")),
                      "danio": c["DamageHero"], "clases": dict(c), "nombres": sorted(Counter(re.sub(r"\s*\(\d+\)$", "", gos[g]) for g in sub).items(), key=lambda x: -x[1])[:12],
                      "tokens": [t for t in cad if t.isupper() or "Bool" in t][:8]})
    salida[nombre] = {"indice": i, "escena": scene_mgr, "cambios": filas}
    print(nombre, scene_mgr and scene_mgr.get("musica_infectada"), [(f["modo"], f["objeto"][-40:], f["descendientes"], len(f["enemigos"])) for f in filas])
    sys.stdout.flush()
(BASE / "analisis/cruce-infectado.json").write_text(json.dumps(salida, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
