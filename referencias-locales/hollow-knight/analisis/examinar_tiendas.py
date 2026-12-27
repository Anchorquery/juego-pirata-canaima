"""ShopItemStats en los archivos de recursos compartidos (las tiendas se instancian desde prefabs)."""
import json
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "juego/Hollow Knight_Data"
gen = TypeTreeGenerator("6000.0.61f1"); gen.load_local_game(str(BASE / "juego"))
items, vistos = [], set()
archivos = ["resources.assets"] + sorted(p.name for p in DATA.glob("sharedassets*.assets"))
for nombre in archivos:
    env = UnityPy.load(str(DATA / nombre)); env.typetree_generator = gen
    objs = {o.path_id: o for o in env.objects}
    for o in objs.values():
        if o.type.name != "MonoBehaviour":
            continue
        try:
            head = o.parse_monobehaviour_head()
            if head.m_Script.deref_parse_as_object().m_ClassName != "ShopItemStats":
                continue
            d = o.parse_as_dict(check_read=False)
        except Exception:
            continue
        gid = head.m_GameObject.path_id
        go = objs[gid].parse_as_dict() if gid in objs else {}
        # Ruta de padres para saber de qué tienda es
        ruta = go.get("m_Name", "?")
        fila = {"archivo": nombre, "objeto": ruta, "coste": d.get("cost"), "pd": d.get("playerDataBoolName"),
                "nombre": d.get("nameConvo"), "requiere": d.get("requiredPlayerDataBool"),
                "retira": d.get("removalPlayerDataBool"), "amuletos_req": d.get("charmsRequired"),
                "tipo": d.get("specialType"), "notch_bool": d.get("notchCostBool"), "reliquia": d.get("relic"),
                "descuento_dung": d.get("dungDiscount")}
        clave = (fila["pd"], fila["nombre"], fila["coste"])
        if clave in vistos:
            continue
        vistos.add(clave); items.append(fila)
    print(nombre, len(items), flush=True)
(BASE / "analisis/rol-tiendas.json").write_text(json.dumps(items, indent=1), encoding="utf-8")
for f in items: print(f["archivo"], f["objeto"], f["coste"], f["pd"], f["nombre"], f["tipo"], f["amuletos_req"])
