"""Tablas en Markdown del catálogo (catalogo-tipos.json -> catalogo-tablas.md) y cifras de unicidad (catalogo-cifras.json).

python -I catalogo_tablas.py
"""
import json
import statistics as st
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

AQUI = Path(__file__).resolve().parent
T = json.loads((AQUI / "catalogo-tipos.json").read_text(encoding="utf-8"))
ORDEN_ROL = ["carne de cañón", "hostigador", "a distancia", "tanque", "élite", "minijefe", "jefe", "fauna / no hostil",
             "otro (objeto, maniquí, parte de jefe)"]
ORDEN_MOM = {"pronto": 0, "medio": 1, "tarde": 2, "posjuego": 3, "—": 4}
CAT_ES = {"melee": "cuerpo a cuerpo", "embestida": "embestida", "salto": "salto/pisotón", "proyectil": "proyectil",
          "area": "área/onda", "invocacion": "invocación", "explosion": "explosión"}
COMBATE = [c for c in T if not c["rol"].startswith(("fauna", "otro"))]


def esc(x) -> str:
    return str(x).replace("|", "/")


def med(v):
    v = [x for x in v if isinstance(x, (int, float))]
    return round(st.median(v), 2) if v else None


def fmt(x):
    return "—" if x is None else (f"{x:g}" if isinstance(x, float) else str(x))


def nombre(c) -> str:
    n = c["nombre"]
    return esc(n if n == c["tipo"] else f"{n} (`{c['tipo']}`)")


def orden(c):
    return (ORDEN_ROL.index(c["rol"]) if c["rol"] in ORDEN_ROL else 99, ORDEN_MOM.get(c["momento"], 9), -(c["vida"] or 0))


def tiempos(c):
    a = med([t[0] for t in c["tiempos"]])
    b = med([t[1] for t in c["tiempos"]])
    r = med([t[2] for t in c["tiempos"]])
    return a, b, r


def defensas(c) -> list[str]:
    d = []
    if c["escudo"]:
        d.append("escudo/guardia" + (f" (dir {','.join(map(str, c['direcciones_bloqueo']))})" if c["direcciones_bloqueo"] else ""))
    if c["caparazon"]:
        d.append("caparazón")
    if c["invulnerable_siempre"]:
        d.append("invulnerable")
    if c["invulnerable_en_fases"]:
        d.append("invulnerable en fases")
    if c["contraataque"]:
        d.append("contraataque")
    if c["esquiva"]:
        d.append("esquiva/huida")
    return d


L = []
w = L.append
TIPOS_ORD = sorted(T, key=orden)

# ---------------------------------------------------------------- 1. Clasificación
w("### Tabla 1. Clasificación de los 194 tipos\n")
w("Movimiento, daño y defensas: M/I. Rol y amenaza: I (reglas de la sección 1.1). Zona y momento: C (de las escenas medidas). «Var. de» = variante (M si la FSM o el diario coinciden, C si es conocimiento general).\n")
w("| Tipo | Rol | Mov. | Vida | Daño | Amen. | Ataques | Tipos de ataque | Defensas | Zona | Momento | Var. de |")
w("|---|---|---|---:|---:|:-:|:-:|---|---|---|---|---|")
for c in TIPOS_ORD:
    cats = ", ".join(CAT_ES[k] for k in CAT_ES if c["ataques"].get(k))
    if c["dano_contacto"]:
        cats = (cats + ", " if cats else "") + "contacto"
    w(f"| {nombre(c)} | {c['rol']} | {c['movimiento']} | {fmt(c['vida'])} | {c['dano_max']} | {c['amenaza']} | {c['n_ataques']} | {cats or '—'} | {', '.join(defensas(c)) or '—'} | {esc(c['zona'])} | {c['momento']} | {esc(c.get('variante_de') or '')} |")

# ---------------------------------------------------------------- 2. Repertorio
w("\n### Tabla 2.1. Ataques y cómo los elige\n")
w("Raíces de ataque = nombres de estado de la FSM sin *Antic/Recover/L/R* (M). Tiempos = mediana de las cadenas medidas del tipo, en segundos (M).\n")
w("| Tipo | Rol | Cuerpo a cuerpo | Embestida | Salto/pisotón | Proyectil | Área/onda | Invocación | Explosión | Contacto | Elige | Aviso / activo / recup. |")
w("|---|---|---|---|---|---|---|---|---|:-:|---|---|")
for c in TIPOS_ORD:
    if c["rol"].startswith(("fauna", "otro")):
        continue
    a = c["ataques"]

    def celda(k, extra=None):
        v = a.get(k)
        if not v:
            return ""
        s = ", ".join(v[:4]) + ("…" if len(v) > 4 else "")
        return esc(s + (f" [{', '.join(extra)}]" if extra else ""))
    av, ac, re_ = tiempos(c)
    w(f"| {nombre(c)} | {c['rol']} | {celda('melee', c['melee_tipo'])} | {celda('embestida')} | {celda('salto')} | {celda('proyectil', c['proyectil_tipo'])} | {celda('area')} | {celda('invocacion')} | {celda('explosion')} | {'✓' if c['dano_contacto'] else ''} | {esc('; '.join(c['elige']))} | {fmt(av)} / {fmt(ac)} / {fmt(re_)} |")

w("\n### Tabla 2.2. Defensa\n")
w("Solo los tipos con alguna defensa (M: `SetInvincible`, `HealthManager`, estados de bloqueo; I: esquiva por nombre de estado). Direcciones: ver la sección 5 del censo (1 → derecha, 4 ↓ desde arriba, 5 → y ↑...).\n")
w("| Tipo | Rol | Escudo / guardia | Caparazón | Invulnerable en fases (estados) | Durante el rugido | Contraataque | Esquiva / huida |")
w("|---|---|---|:-:|---|:-:|:-:|---|")
for c in TIPOS_ORD:
    if not defensas(c):
        continue
    esc_ = ("sí" + (f" (dir {','.join(map(str, c['direcciones_bloqueo']))})" if c["direcciones_bloqueo"] else "")) if c["escudo"] else ""
    w(f"| {nombre(c)} | {c['rol']} | {esc_} | {'✓' if c['caparazon'] else ''} | {esc(', '.join(c['invulnerable_en_fases'][:4]))} | {'✓' if c['invulnerable_en_rugido'] else ''} | {'✓' if c['contraataque'] else ''} | {esc(', '.join(c['esquiva']))} |")

w("\n### Tabla 2.3. Provocación y reacciones\n")
w("Rugido: de rugidos.json (M), con momento, duración y si bloquea al jugador. Retroceso = componente `Recoil` (M). Aturdimiento = estados *Stun/Stagger/Tumble* (M). Interrumpible = transición global con *TOOK DAMAGE/HIT/STUN* (M).\n")
w("| Tipo | Rol | Sobresalto | Rugido | Enfado / fase | Burla | Retroceso | Aturdimiento | Interrumpible | Muerte |")
w("|---|---|---|---|:-:|---|:-:|:-:|:-:|---|")
for c in TIPOS_ORD:
    if c["rol"].startswith(("fauna", "otro")):
        continue
    rug = "; ".join(f"{r['momento']} {fmt(r['s'])} s{' · bloquea' if r['bloquea'] else ''}{' · onda' if r['onda'] else ''}" for r in c["rugido"])
    w(f"| {nombre(c)} | {c['rol']} | {', '.join(c['sobresalto'])} | {esc(rug)} | {'✓' if c['enfado_fase'] else ''} | {', '.join(c['burla'])} | {'✓' if c['retroceso'] else ''} | {'✓' if c['aturdimiento'] else ''} | {'✓' if c['interrumpible'] else ''} | {', '.join(c['muerte'])} |")

w("\n### Tabla 2.4. Movimiento y percepción\n")
w("Detecta: `LineOfSightDetector`/`CheckCanSeeHero` = línea de visión (M); objetos hijos con *Range/Detect/Alert* = zonas de alerta (M, el tamaño no se midió). «Ve detrás»: I por los nombres de las zonas (*Front/Back*); «alrededor» es C.\n")
w("| Tipo | Rol | Movimiento | Patrulla | Persigue | Gira | Emboscada / dormido | Se entierra | Teletransporte | Detecta | Ve detrás |")
w("|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|---|")
for c in TIPOS_ORD:
    if c["rol"].startswith(("fauna", "otro")):
        continue
    m = c["rasgos_movimiento"]
    ok = lambda k: "✓" if k in m else ""
    w(f"| {nombre(c)} | {c['rol']} | {c['movimiento']} | {ok('patrulla')} | {ok('persigue')} | {ok('gira')} | {ok('emboscada/dormido')} | {ok('se entierra/emerge')} | {ok('teletransporte')} | {esc('; '.join(c['detecta']))} | {c['ve_detras']} |")

w("\n### Tabla 2.5. Señales de aviso (cadenas de ataque medidas)\n")
w("% de los ataques medidos del tipo cuyo aviso incluye cada señal (M). n = ataques medidos.\n")
w("| Tipo | Rol | n | Cambio de pose | Sonido | Se para | Gira hacia el jugador | Aviso mediano (s) |")
w("|---|---|---:|---:|---:|---:|---:|---:|")
for c in TIPOS_ORD:
    n = c["n_cadenas_medidas"]
    if not n:
        continue
    s = c["senales"]
    pct = lambda k: f"{round(100 * s.get(k, 0) / n)} %"
    w(f"| {nombre(c)} | {c['rol']} | {n} | {pct('anim')} | {pct('sonido')} | {pct('se_detiene')} | {pct('encara_heroe')} | {fmt(tiempos(c)[0])} |")

# ---------------------------------------------------------------- Matriz resumen
COMPS = [
    ("CaC", lambda c: bool(c["ataques"].get("melee"))), ("Emb", lambda c: bool(c["ataques"].get("embestida"))),
    ("Sal", lambda c: bool(c["ataques"].get("salto"))), ("Pro", lambda c: bool(c["ataques"].get("proyectil"))),
    ("Áre", lambda c: bool(c["ataques"].get("area"))), ("Inv", lambda c: bool(c["ataques"].get("invocacion"))),
    ("Exp", lambda c: bool(c["ataques"].get("explosion"))), ("Con", lambda c: bool(c["dano_contacto"])),
    ("Esc", lambda c: c["escudo"]), ("Cap", lambda c: c["caparazon"]), ("InvF", lambda c: bool(c["invulnerable_en_fases"])),
    ("Ctr", lambda c: c["contraataque"]), ("Esq", lambda c: bool(c["esquiva"])), ("Sob", lambda c: bool(c["sobresalto"])),
    ("Rug", lambda c: bool(c["rugido"])), ("Enf", lambda c: c["enfado_fase"]), ("Bur", lambda c: bool(c["burla"])),
    ("Atu", lambda c: c["aturdimiento"]), ("Pat", lambda c: "patrulla" in c["rasgos_movimiento"]),
    ("Per", lambda c: "persigue" in c["rasgos_movimiento"]), ("Emb.", lambda c: "emboscada/dormido" in c["rasgos_movimiento"]),
    ("Ent", lambda c: "se entierra/emerge" in c["rasgos_movimiento"]), ("Tel", lambda c: "teletransporte" in c["rasgos_movimiento"]),
    ("Azar", lambda c: any("azar" in e for e in c["elige"])), ("Dist", lambda c: "por distancia" in c["elige"]),
    ("Pos", lambda c: "por posición del jugador" in c["elige"]),
]
w("\n### Tabla 2.6. Resumen: cada enemigo frente a cada comportamiento\n")
w("CaC cuerpo a cuerpo · Emb embestida · Sal salto/pisotón · Pro proyectil · Áre área/onda · Inv invocación · Exp explosión · Con daño por contacto · Esc escudo/guardia · Cap caparazón · InvF invulnerable en fases · Ctr contraataque · Esq esquiva/huida · Sob sobresalto · Rug rugido · Enf enfado/fase · Bur burla · Atu aturdimiento · Pat patrulla · Per persigue · Emb. emboscada · Ent se entierra · Tel teletransporte · Azar/Dist/Pos = elige ataque al azar / por distancia / por posición.\n")
w("| Tipo | Rol | " + " | ".join(k for k, _ in COMPS) + " |")
w("|---|---|" + "|".join(":-:" for _ in COMPS) + "|")
for c in TIPOS_ORD:
    if c["rol"].startswith(("fauna", "otro")):
        continue
    w(f"| {nombre(c)} | {c['rol']} | " + " | ".join("●" if f(c) else "" for _, f in COMPS) + " |")

# Frecuencia por rol y combinaciones
w("\n### Tabla 2.7. Cuántos enemigos de cada rol tienen cada comportamiento\n")
roles = [r for r in ORDEN_ROL if any(c["rol"] == r for c in COMBATE)]
w("| Comportamiento | " + " | ".join(roles) + " | Total |")
w("|---|" + "|".join("---:" for _ in roles) + "|---:|")
for k, f in COMPS:
    fila = []
    for r in roles:
        g = [c for c in COMBATE if c["rol"] == r]
        n = sum(1 for c in g if f(c))
        fila.append(f"{n}/{len(g)}")
    w(f"| {k} | " + " | ".join(fila) + f" | {sum(1 for c in COMBATE if f(c))} |")

no_jefes = [c for c in COMBATE if c["rol"] not in ("jefe", "minijefe")]
pares = Counter()
for c in no_jefes:
    tiene = [k for k, f in COMPS[:18] if f(c)]
    for a, b in combinations(tiene, 2):
        pares[(a, b)] += 1
w("\n### Tabla 2.8. Combinaciones en enemigos que no son jefes (normales y pesados, 123 tipos)\n")
w("Número de enemigos que no son jefe ni minijefe y combinan dos comportamientos (M/I). 0 = combinación que HK no usa fuera de los jefes.\n")
claves = [k for k, _ in COMPS[:18]]
w("| | " + " | ".join(claves) + " |")
w("|---|" + "|".join(":-:" for _ in claves) + "|")
for a in claves:
    fila = []
    for b in claves:
        if a == b:
            fila.append("·")
        else:
            fila.append(str(pares.get((a, b), 0) + pares.get((b, a), 0)))
    w(f"| **{a}** | " + " | ".join(fila) + " |")

(AQUI / "catalogo-tablas.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# ---------------------------------------------------------------- 3. Cifras de unicidad
patrones = defaultdict(list)
for c in T:
    patrones[c["patron"]].append(c)
var = [c for c in T if c.get("variante_de")]
tipo_var = Counter()
for c in var:
    d = c.get("diferencia", "")
    tipo_var["ataque extra" if "ataque extra" in d else ("solo vida/aspecto" if d and d != "recoloreado/igual" else "recoloreado/igual")] += 1
combate_pat = {c["patron"] for c in COMBATE}
cifras = {
    "tipos": len(T), "tipos_combate": len(COMBATE), "patrones": len(patrones), "patrones_combate": len(combate_pat),
    "variantes": len(var), "variantes_por_clase": dict(tipo_var),
    "variantes_por_motivo": dict(Counter(m for c in var for m in c["motivo_variante"])),
    "rol": dict(Counter(c["rol"] for c in T)), "movimiento": dict(Counter(c["movimiento"] for c in COMBATE)),
}
# Nuevos por zona: tipos de combate cuya primera zona (la de su momento más temprano) es esa
por_zona = defaultdict(lambda: {"nuevos": 0, "patrones_nuevos": set(), "variantes": 0, "roles": Counter(), "momento": None})
vistos_pat = set()
for c in sorted(COMBATE, key=lambda c: (ORDEN_MOM.get(c["momento"], 9), c["zona"])):
    z = por_zona[c["zona"]]
    z["nuevos"] += 1
    z["momento"] = c["momento"]
    z["roles"][c["rol"]] += 1
    if c.get("variante_de"):
        z["variantes"] += 1
    if c["patron"] not in vistos_pat:
        z["patrones_nuevos"].add(c["patron"])
        vistos_pat.add(c["patron"])
cifras["por_zona"] = {k: {"momento": v["momento"], "tipos": v["nuevos"], "patrones_nuevos": len(v["patrones_nuevos"]), "variantes": v["variantes"],
                          "jefes": v["roles"]["jefe"] + v["roles"]["minijefe"], "normales": v["nuevos"] - v["roles"]["jefe"] - v["roles"]["minijefe"]}
                      for k, v in sorted(por_zona.items(), key=lambda kv: (ORDEN_MOM.get(kv[1]["momento"], 9), -kv[1]["nuevos"]))}
cifras["ataques_por_rol"] = {}
for r in roles:
    g = [c["n_ataques"] for c in COMBATE if c["rol"] == r]
    cifras["ataques_por_rol"][r] = {"n": len(g), "mediana": st.median(g), "media": round(st.mean(g), 2), "max": max(g),
                                    "con_0": sum(1 for x in g if x == 0), "con_1": sum(1 for x in g if x == 1), "con_2": sum(1 for x in g if x == 2), "con_3+": sum(1 for x in g if x >= 3)}
cifras["por_momento"] = {}
for m in ["pronto", "medio", "tarde", "posjuego"]:
    g = [c for c in COMBATE if c["momento"] == m]
    gn = [c for c in g if c["rol"] not in ("jefe", "minijefe")]
    gj = [c for c in g if c["rol"] in ("jefe", "minijefe")]
    cifras["por_momento"][m] = {
        "tipos": len(g), "normales": len(gn), "jefes": len(gj),
        "vida_normal_mediana": med([c["vida"] for c in gn]), "vida_jefe_mediana": med([c["vida"] for c in gj]),
        "amenaza_normal_media": round(st.mean([c["amenaza"] for c in gn]), 2) if gn else None,
        "ataques_normal_media": round(st.mean([c["n_ataques"] for c in gn]), 2) if gn else None,
        "ataques_jefe_media": round(st.mean([c["n_ataques"] for c in gj]), 2) if gj else None,
        "dano2_normales": sum(1 for c in gn if c["dano_max"] >= 2),
        "con_defensa_normales": sum(1 for c in gn if defensas(c)),
        "proyectil_normales": sum(1 for c in gn if c["ataques"].get("proyectil")),
        "aviso_normal_mediano": med([t[0] for c in gn for t in c["tiempos"]]),
        "aviso_jefe_mediano": med([t[0] for c in gj for t in c["tiempos"]]),
    }
cifras["comportamientos_total"] = {k: sum(1 for c in COMBATE if f(c)) for k, f in COMPS}
cifras["comportamientos_normales"] = {k: sum(1 for c in no_jefes if f(c)) for k, f in COMPS}
cifras["n_normales"] = len(no_jefes)
cifras["pares_cero_normales"] = [f"{a}+{b}" for a, b in combinations(claves, 2) if not (pares.get((a, b), 0) + pares.get((b, a), 0))]
(AQUI / "catalogo-cifras.json").write_text(json.dumps(cifras, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(cifras, ensure_ascii=False, indent=1))
