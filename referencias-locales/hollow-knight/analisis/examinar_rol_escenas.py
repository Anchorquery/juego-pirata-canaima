"""Una pasada por las 501 escenas: HealthManager (vida y geo), ShopItemStats (precios) y bancos.

Escribe analisis/rol-escenas.json (incremental).
"""
import json, sys, time
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
SALIDA = BASE / "analisis/rol-escenas.json"
escenas = json.loads((BASE / "analisis/ajustes-unity.json").read_text(encoding="utf-8"))
escenas = escenas["settings"]["BuildSettings"]["data"]["scenes"]
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
CLASES = {"HealthManager", "ShopItemStats", "RestBench", "TransitionPoint"}
salida = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}
cache_clase = {}
for i, ruta in enumerate(escenas):
    nombre = Path(ruta).stem
    if nombre in salida:
        continue
    fila = {"indice": i, "enemigos": [], "tienda": [], "bancos": [], "puertas": 0}
    t0 = time.time()
    try:
        env = UnityPy.load(str(DATA / f"level{i}")); env.typetree_generator = gen
        objs = {o.path_id: o for o in env.objects}
        nombres = {}
        for o in objs.values():
            if o.type.name != "MonoBehaviour":
                continue
            try:
                head = o.parse_monobehaviour_head()
                clave = (head.m_Script.file_id if hasattr(head.m_Script, "file_id") else 0, head.m_Script.path_id)
                if clave not in cache_clase:
                    cache_clase[clave] = head.m_Script.deref_parse_as_object().m_ClassName
                cls = cache_clase[clave]
            except Exception:
                continue
            if cls not in CLASES:
                continue
            if cls == "TransitionPoint":
                fila["puertas"] += 1
                continue
            gid = head.m_GameObject.path_id
            if gid not in nombres:
                nombres[gid] = objs[gid].parse_as_dict()["m_Name"] if gid in objs else "?"
            if cls == "RestBench":
                fila["bancos"].append(nombres[gid]); continue
            d = o.parse_as_dict(check_read=False)
            if cls == "HealthManager":
                fila["enemigos"].append({"objeto": nombres[gid], "hp": d.get("hp"),
                                         "geo_s": d.get("smallGeoDrops"), "geo_m": d.get("mediumGeoDrops"),
                                         "geo_l": d.get("largeGeoDrops")})
            else:
                fila["tienda"].append({"objeto": nombres[gid], "coste": d.get("cost"),
                                       "pd": d.get("playerDataBoolName"), "nombre": d.get("nameConvo"),
                                       "requiere": d.get("requiredPlayerDataBool"),
                                       "amuletos_req": d.get("charmsRequired"), "tipo": d.get("specialType"),
                                       "notch_bool": d.get("notchCostBool"), "reliquia": d.get("relic")})
    except Exception as exc:
        fila["error"] = str(exc)[:200]
    fila["segundos"] = round(time.time() - t0, 1)
    salida[nombre] = fila
    print(i, nombre, len(fila["enemigos"]), len(fila["tienda"]), len(fila["bancos"]), fila["puertas"],
          fila.get("error", ""), fila["segundos"], flush=True)
    if i % 10 == 0:
        SALIDA.write_text(json.dumps(salida, indent=1), encoding="utf-8")
SALIDA.write_text(json.dumps(salida, indent=1), encoding="utf-8")
