"""Resumen del sistema de rol: amuletos, golpes para matar por nivel de aguijón, geo y precios."""
import json, math, re, statistics as st
from collections import Counter, defaultdict
from pathlib import Path
B = Path(__file__).resolve().parent
esc = json.loads((B / "rol-escenas.json").read_text())
txt = json.loads((B / "rol-textos.json").read_text(encoding="utf-8"))
precios = {k: int(v) for k, v in txt["precios"].items()}
pd = (B / "codigo/PlayerData.cs").read_text(encoding="utf-8")
costes = {}
for n, c in re.findall(r"charmCost_(\d+) = (\d+);", pd):
    costes.setdefault(int(n), int(c))  # el primero es el valor inicial; el resto, de depuración
nombres = {i: (txt["nombres"].get(f"CHARM_NAME_{i}") or {}).get("es") for i in range(1, 41)}
nombres[36] = "Corazón del vacío / Alma de rey (cambia)"
amuletos = [{"id": i, "nombre": nombres[i], "muescas": costes[i]} for i in range(1, 41)]
dist = Counter(a["muescas"] for a in amuletos)
# Enemigos reales: con geo > 0, fuera del Panteón, sueños y Palacio Blanco
EX = ("GG_", "Dream_", "White_Palace", "Room_Colosseum")
inst = []
for e_n, v in esc.items():
    if e_n.startswith(EX): continue
    for e in v["enemigos"]:
        geo = (e["geo_s"] or 0) + 5 * (e["geo_m"] or 0) + 25 * (e["geo_l"] or 0)
        if e["hp"] and geo > 0 and e["hp"] < 2000:
            inst.append({"escena": e_n, "objeto": re.sub(r"\s*\(\d+\)$", "", e["objeto"]), "hp": e["hp"], "geo": geo})
aguijon = [5, 9, 13, 17, 21]
golpes = {d: [math.ceil(i["hp"] / d) for i in inst] for d in aguijon}
golpes_res = {d: {"mediana": st.median(g), "p75": sorted(g)[int(.75 * (len(g) - 1))],
                  "max": max(g), "un_golpe": round(sum(1 for x in g if x == 1) / len(g), 3),
                  "hasta_3": round(sum(1 for x in g if x <= 3) / len(g), 3)} for d, g in golpes.items()}
geo_total = sum(i["geo"] for i in inst)
geo_por_hp = st.median(i["geo"] / i["hp"] for i in inst)
por_area = defaultdict(lambda: [0, 0])
for i in inst:
    a = i["escena"].split("_")[0]; por_area[a][0] += 1; por_area[a][1] += i["geo"]
# Precios por categoría
def cat(k):
    for p, c in (("CHARM_GLASS", "Amuletos frágiles"), ("CHARM_", "Amuletos"), ("NOTCH_", "Muescas"),
                 ("MAP_", "Mapas"), ("PIN_", "Marcas de mapa"), ("MARKER_", "Marcas de mapa"),
                 ("NAIL_UPGRADE", "Mejoras de aguijón"), ("HEARTPIECE", "Fragmentos de máscara"),
                 ("SOULPIECE", "Fragmentos de vasija"), ("STAGWAY", "Estaciones de ciervo"),
                 ("TOLL_", "Peajes"), ("RELIC_", "Reliquias (venta)"), ("UNBREAKABLE", "Amuletos irrompibles"),
                 ("ITEM_", "Objetos"), ("COLOSSEUM", "Coliseo (entrada)")):
        if k.startswith(p): return c
    return "Otros"
cats = defaultdict(list)
for k, v in precios.items(): cats[cat(k)].append((k, v))
out = {"amuletos": amuletos, "distribucion_muescas": dict(sorted(dist.items())),
       "muescas_totales_amuletos": sum(costes.values()) - costes[36],
       "enemigos_instancias": len(inst), "enemigos_tipos": len({i["objeto"] for i in inst}),
       "golpes_para_matar": golpes_res, "geo_total_enemigos_una_vez": geo_total,
       "geo_por_hp_mediana": round(geo_por_hp, 3),
       "geo_por_area": {a: {"enemigos": n, "geo": g} for a, (n, g) in sorted(por_area.items(), key=lambda x: -x[1][1])},
       "precios_por_categoria": {c: {"n": len(v), "min": min(x[1] for x in v), "max": max(x[1] for x in v),
                                     "suma": sum(x[1] for x in v), "items": dict(v)} for c, v in cats.items()},
       "bancos": sum(len(v["bancos"]) for k, v in esc.items() if not k.startswith(("GG_",)))}
compras = ("Amuletos", "Amuletos frágiles", "Muescas", "Mapas", "Mejoras de aguijón", "Fragmentos de máscara",
           "Fragmentos de vasija", "Objetos", "Marcas de mapa")
out["suma_compras_principales"] = sum(out["precios_por_categoria"][c]["suma"] for c in compras if c in out["precios_por_categoria"])
(B / "rol-resumen.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k not in ("amuletos",)}, indent=1, ensure_ascii=False)[:6000])
