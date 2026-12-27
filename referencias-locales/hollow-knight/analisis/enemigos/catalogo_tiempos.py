"""Tiempos medidos por tipo de ataque y rol, señales de aviso, rugidos, muertes y detección.

Lee censo-enemigos.json, rugidos.json y catalogo-tipos.json (ejecuta antes catalogo.py).
Escribe catalogo-tiempos.json y lo imprime.  python -I catalogo_tiempos.py
"""
import json
import re
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CENSO = json.loads((AQUI / "censo-enemigos.json").read_text(encoding="utf-8"))
RUG = json.loads((AQUI / "rugidos.json").read_text(encoding="utf-8"))
CAT = {c["tipo"]: c for c in json.loads((AQUI / "catalogo-tipos.json").read_text(encoding="utf-8"))}

CLAVES = [  # mismo orden de prioridad que catalogo.py, aplicado al nombre del ataque medido
    ("invocacion", r"summon|spawn|call|birth|hatch|egg|lay"),
    ("explosion", r"explo|burst|detonat|blow ?up"),
    ("area", r"wave|quake|shockwave|pillar|beam|laser|slam|ground|floor|spike|ring|nova|pound"),
    ("proyectil", r"shoot|shot|fire|spit|throw|cast|glob|orb|ball|projectile|needle|spear|javelin|lob|fireball|bomb|vomit|barb|bullet"),
    ("salto", r"jump|leap|hop|stomp|pounce|dive|drop|fall|plunge"),
    ("embestida", r"charge|dash|barge|roll|ram\b|rush|lunge|sprint|tackle|swoop"),
    ("melee", r"attack|slash|swipe|stab|swing|strike|bite|claw|punch|smash|cut|thrust|sweep|combo|spin|cyclone"),
]
GRUPO = {"carne de cañón": "normal", "hostigador": "normal", "a distancia": "normal", "tanque": "pesado",
         "élite": "pesado", "minijefe": "jefe", "jefe": "jefe"}


def cat_de(nombre: str) -> str:
    n = nombre.lower()
    for c, rx in CLAVES:
        if re.search(rx, n):
            return c
    return "otro"


def m(v):
    v = [x for x in v if isinstance(x, (int, float)) and x is not None]
    if not v:
        return None
    return {"n": len(v), "mediana": round(st.median(v), 2), "p25": round(sorted(v)[len(v) // 4], 2),
            "p75": round(sorted(v)[(3 * len(v)) // 4], 2), "min": round(min(v), 2), "max": round(max(v), 2)}


filas = []
for t in CENSO["tipos"]:
    c = CAT.get(t["clave"])
    if not c or c["rol"] not in GRUPO:
        continue
    for a in t.get("ataques", []):
        if re.search(r"check|choice|choose|\?|determine|select|range", a["ataque"].lower()):
            continue
        filas.append({"tipo": t["clave"], "rol": c["rol"], "grupo": GRUPO[c["rol"]], "cat": cat_de(a["ataque"] + " " + " ".join(x.get("estado", "") for x in a.get("cadena", []))),
                      "aviso": a.get("aviso_s"), "activo": a.get("activo_s"), "recup": a.get("recuperacion_s"),
                      "senales": a.get("senales_aviso") or []})

out = {"n_ataques_medidos": len(filas), "n_tipos_con_medida": len({f["tipo"] for f in filas})}
# Por categoría y grupo
por = defaultdict(lambda: defaultdict(list))
for f in filas:
    for g in (f["grupo"], "todos"):
        por[f["cat"]][g].append(f)
out["por_categoria"] = {}
for cat, gs in sorted(por.items()):
    out["por_categoria"][cat] = {}
    for g, fs in gs.items():
        out["por_categoria"][cat][g] = {"n": len(fs), "tipos": len({f["tipo"] for f in fs}), "aviso": m([f["aviso"] for f in fs]),
                                        "activo": m([f["activo"] for f in fs]), "recup": m([f["recup"] for f in fs]),
                                        "ejemplos": sorted({CAT[f["tipo"]]["nombre"] for f in fs})[:6]}
# Por rol
out["por_rol"] = {}
for r in GRUPO:
    fs = [f for f in filas if f["rol"] == r]
    out["por_rol"][r] = {"n": len(fs), "aviso": m([f["aviso"] for f in fs]), "activo": m([f["activo"] for f in fs]), "recup": m([f["recup"] for f in fs])}
# Señales de aviso por grupo (% de ataques medidos)
out["senales"] = {}
for g in ("normal", "pesado", "jefe", "todos"):
    fs = [f for f in filas if g == "todos" or f["grupo"] == g]
    cnt = Counter(s for f in fs for s in set(f["senales"]))
    out["senales"][g] = {"n": len(fs), **{k: round(100 * v / len(fs)) for k, v in cnt.items()},
                         "ninguna": round(100 * sum(1 for f in fs if not f["senales"]) / len(fs))}
# Avisos muy cortos: castigables solo por reflejo
out["avisos_cortos"] = {g: {"<0.2": sum(1 for f in filas if (g == "todos" or f["grupo"] == g) and f["aviso"] is not None and f["aviso"] < 0.2),
                            "0.2-0.5": sum(1 for f in filas if (g == "todos" or f["grupo"] == g) and f["aviso"] is not None and 0.2 <= f["aviso"] < 0.5),
                            ">=0.5": sum(1 for f in filas if (g == "todos" or f["grupo"] == g) and f["aviso"] is not None and f["aviso"] >= 0.5)}
                        for g in ("normal", "pesado", "jefe", "todos")}

# Rugidos
rug = defaultdict(list)
for r in RUG:
    c = CAT.get(r.get("tipo"))
    rol = c["rol"] if c else "?"
    rug[GRUPO.get(rol, "otro")].append(r)
out["rugidos"] = {}
for g, rs in rug.items():
    out["rugidos"][g] = {"secuencias": len(rs), "tipos": len({r["tipo"] for r in rs}), "total_s": m([r.get("total_s") for r in rs]),
                         "fuertes": sum(1 for r in rs if r.get("fuerte")),
                         "bloquea_heroe": sum(1 for r in rs if any(p.get("bloqueo_heroe") for p in r.get("pasos", []))),
                         "sacudida": sum(1 for r in rs if any(p.get("sacudida") for p in r.get("pasos", []))),
                         "invencible": sum(1 for r in rs if any(p.get("invencible") for p in r.get("pasos", []))),
                         "dana": sum(1 for r in rs if any(p.get("dano") for p in r.get("pasos", [])))}
# Muertes, retroceso, aturdimiento, interrupción, detección por grupo
COMB = [c for c in CAT.values() if c["rol"] in GRUPO]
out["reacciones"] = {}
for g in ("normal", "pesado", "jefe"):
    gs = [c for c in COMB if GRUPO[c["rol"]] == g]
    n = len(gs)
    out["reacciones"][g] = {
        "n": n, "retroceso": sum(c["retroceso"] for c in gs), "aturdimiento": sum(c["aturdimiento"] for c in gs),
        "interrumpible": sum(c["interrumpible"] for c in gs), "sobresalto": sum(bool(c["sobresalto"]) for c in gs),
        "rugido": sum(bool(c["rugido"]) for c in gs), "enfado": sum(c["enfado_fase"] for c in gs), "burla": sum(bool(c["burla"]) for c in gs),
        "muerte": dict(Counter(mu for c in gs for mu in c["muerte"])),
        "detecta": dict(Counter(d.split(" (")[0].split(":")[0] for c in gs for d in c["detecta"])),
        "sin_deteccion_medida": sum(1 for c in gs if not c["detecta"]),
        "ve_detras": dict(Counter(c["ve_detras"] for c in gs)),
        "elige": dict(Counter(e for c in gs for e in c["elige"])),
        "movimiento": dict(Counter(c["movimiento"] for c in gs)),
        "rasgos_mov": dict(Counter(x for c in gs for x in c["rasgos_movimiento"])),
        "defensa": {"escudo": sum(c["escudo"] for c in gs), "caparazon": sum(c["caparazon"] for c in gs),
                    "inv_fases": sum(bool(c["invulnerable_en_fases"]) for c in gs), "inv_rugido": sum(c["invulnerable_en_rugido"] for c in gs),
                    "contraataque": sum(c["contraataque"] for c in gs), "esquiva": sum(bool(c["esquiva"]) for c in gs)},
        "melee_tipo": dict(Counter(x for c in gs for x in c["melee_tipo"])),
        "proyectil_tipo": dict(Counter(x for c in gs for x in c["proyectil_tipo"])),
        "dano": dict(Counter(c["dano_max"] for c in gs)),
        "vida": m([c["vida"] for c in gs]),
    }
(AQUI / "catalogo-tiempos.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
