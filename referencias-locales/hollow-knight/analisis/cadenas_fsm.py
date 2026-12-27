"""Cadenas legibles de los MonoBehaviour de una escena que contienen una clave (cuando el typetree de PlayMaker no se puede leer)."""
import re, sys
from pathlib import Path
import UnityPy
BASE = Path(__file__).resolve().parent.parent
CLAVE = (sys.argv[2] if len(sys.argv) > 2 else "crossroadsInfected").encode()
env = UnityPy.load(str(BASE / f"juego/Hollow Knight_Data/level{sys.argv[1]}"))
objs = {o.path_id: o for o in env.objects}
for o in objs.values():
    if o.type.name != "MonoBehaviour": continue
    raw = o.get_raw_data()
    if CLAVE not in raw: continue
    go_id = int.from_bytes(raw[4:12], "little")  # m_GameObject (file_id int32, path_id int64)
    nombre = "?"
    g = objs.get(int.from_bytes(raw[4:12], "little"))
    try:
        nombre = objs[int.from_bytes(raw[4:12], "little")].read().m_Name
    except Exception:
        pass
    cad = [c.decode("latin1") for c in re.findall(rb"[\x20-\x7e]{3,}", raw)]
    i = [k for k, c in enumerate(cad) if CLAVE.decode() in c]
    print(f"== {nombre} (id {o.path_id}, {len(cad)} cadenas)")
    print("   FSM:", cad[:3])
    for k in i:
        print("   ...", " | ".join(cad[max(0, k - 14): k + 6]))
