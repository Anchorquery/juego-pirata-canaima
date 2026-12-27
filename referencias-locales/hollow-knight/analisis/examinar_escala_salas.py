"""Ancho y alto (unidades = celdas del tk2dTileMap) de cada escena jugable.

Uso: python examinar_escala_salas.py [desde] [hasta]
Escribe analisis/escala-salas.json (se va completando).
"""
import json, sys, time
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
SALIDA = BASE / "analisis/escala-salas.json"
escenas = json.loads((BASE / "analisis/ajustes-unity.json").read_text(encoding="utf-8"))
escenas = escenas["settings"]["BuildSettings"]["data"]["scenes"]
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
filas = json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {}
desde = int(sys.argv[1]) if len(sys.argv) > 1 else 0
hasta = int(sys.argv[2]) if len(sys.argv) > 2 else len(escenas)
for i in range(desde, hasta):
    nombre = Path(escenas[i]).stem
    if nombre in filas:
        continue
    archivo = DATA / f"level{i}"
    fila = {"indice": i, "escena": nombre}
    t0 = time.time()
    try:
        env = UnityPy.load(str(archivo)); env.typetree_generator = gen
        objs = {o.path_id: o for o in env.objects}
        for o in objs.values():
            if o.type.name != "GameObject":
                continue
            go = o.parse_as_dict()
            if not go["m_Name"].lower().endswith("tilemap"):
                continue
            for comp in go["m_Component"]:
                c = objs.get(comp["component"]["m_PathID"])
                if c is None or c.type.name != "MonoBehaviour":
                    continue
                d = c.parse_as_dict(check_read=False)
                if "width" in d and "height" in d:
                    fila.update(ancho=d["width"], alto=d["height"],
                                partitionSizeX=d.get("partitionSizeX"))
                    break
            if "ancho" in fila:
                break
    except Exception as exc:
        fila["error"] = str(exc)[:200]
    fila["segundos"] = round(time.time() - t0, 1)
    filas[nombre] = fila
    print(i, nombre, fila.get("ancho"), fila.get("alto"), fila.get("error", ""), fila["segundos"], flush=True)
    if i % 10 == 0:
        SALIDA.write_text(json.dumps(filas, indent=1), encoding="utf-8")
SALIDA.write_text(json.dumps(filas, indent=1), encoding="utf-8")
