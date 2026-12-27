"""Catálogo de comportamientos de los 194 tipos de enemigo de Hollow Knight (referencia de diseño).

Lee censo-enemigos.json y rugidos.json (los genera censo_enemigos.py / rugidos.py) y saca, por tipo:
movimiento, rol, poder y amenaza, ataques por categoría y cómo los elige, defensas, reacciones, percepción,
avisos, zona y momento del juego, y si es variante de otro. Escribe catalogo-tipos.json, catalogo-tipos.csv y
catalogo-tablas.md (tablas en Markdown para docs/catalogo-enemigos-referencia.md).

Cada dato lleva su fuente: M (leído de los datos), I (regla aplicada a lo medido), C (conocimiento general).

python -I catalogo.py
"""
import csv
import json
import math
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
CENSO = json.loads((AQUI / "censo-enemigos.json").read_text(encoding="utf-8"))
RUGIDOS = json.loads((AQUI / "rugidos.json").read_text(encoding="utf-8"))

# --- Zonas (C): prefijo de escena -> (zona, momento). Momento = cuándo suele llegar un jugador por primera vez.
ZONAS = [
    (r"^Tutorial", "Paso del Rey", "pronto"),
    (r"^Town", "Bocamada", "pronto"),
    (r"^Crossroads", "Cruce Olvidado", "pronto"),
    (r"^Fungus1", "Sendero Verde", "pronto"),
    (r"^Cliffs", "Riscos Aulladores", "pronto"),
    (r"^Fungus2", "Páramos Fúngicos", "medio"),
    (r"^Fungus3_archive", "Archivos (Cañón de Niebla)", "medio"),
    (r"^Fungus3_(0[1-3]|2[4-9]|3\d|4\d)", "Jardines de la Reina", "tarde"),
    (r"^Fungus3", "Cañón de Niebla / Jardines", "medio"),
    (r"^Ruins", "Ciudad de las Lágrimas", "medio"),
    (r"^Waterways", "Canales Reales", "medio"),
    (r"^Mines", "Pico de Cristal", "medio"),
    (r"^RestingGrounds", "Tierras del Descanso", "medio"),
    (r"^Room_Colosseum", "Coliseo de los Necios", "tarde"),
    (r"^Deepnest_East", "Borde del Reino", "tarde"),
    (r"^Deepnest", "Nido Profundo", "tarde"),
    (r"^Abyss", "Abismo / Cuenca Antigua", "tarde"),
    (r"^Hive", "Colmena", "tarde"),
    (r"^White_Palace", "Palacio Blanco", "tarde"),
    (r"^Grimm", "Carpa de Grimm", "tarde"),
    (r"^Dream", "Sueños", "posjuego"),
    (r"^GG", "Hogar de los Dioses", "posjuego"),
    (r"^Room", "Interiores", "medio"),
]
ORDEN_MOMENTO = {"pronto": 0, "medio": 1, "tarde": 2, "posjuego": 3}


def zona_de(escena: str) -> tuple[str, str]:
    for patron, zona, momento in ZONAS:
        if re.search(patron, escena):
            return zona, momento
    return "otra", "medio"


# --- Palabras clave sobre nombres de estado (I). Se normaliza a minúsculas.
CLAVES = {
    "embestida": r"charge|dash(?!ed)|barge|roll(?!back)|ram\b|rush|lunge|sprint|tackle",
    "salto": r"jump|stomp|leap|slam|pounce|dive|quake|hop(?! ?back)|bounce att|drop att",
    "proyectil": r"shoot|shot|spit|throw|fire|cast|orb|ball|bullet|needle|dart|spike shot|volley|barrage|scatter",
    "area": r"shockwave|wave|pillar|beam|laser|burst|eruption|spike(?! shot)|rain|flood|geyser|quake wave|swarm",
    "invocacion": r"summon|spawn|birth|call(?!back)|egg|hatch",
    "explosion": r"explo|bomb|detonat",
    "melee": r"slash|swipe|stab|swing|combo|smash|punch|bite|claw|strike|cleave|thrust|sweep|attack|lash|whip|club|hit back",
}
MELEE_SUB = {
    "barrido": r"slash|swipe|swing|sweep|cleave|lash|whip|club",
    "estocada": r"stab(?!.*d)|thrust|lunge|pierce",
    "hacia abajo": r"dstab|d ?slash|down ?(slash|stab|attack)|dslash|downstab",
    "combo": r"combo|double|triple|trip \d|multi|\d+ ?hit|flurry|slash ?[23]|attack ?[23]",
}
NO_ATAQUE = r"check|choice|choose|can |\?|recoil|dashed|raycast|^state|determine|^set |shop|journal|anim$|dust|effect|repeat|continue|in combo|wait|^get |^do |recover|cooldown|\bcd\b|idle|init|reset|stop|end$|land$|turn|wake|sleep|startle|death|die|stun|recoil|block|hit$|took|damage|check|choice|choose|select|music|title|roar|intro|tele(?!.*attack)|return|pause|wait|set|dormant"
# Estados de decisión o de efecto: nunca son un ataque aunque lleven «jump» o «attack» en el nombre.
NO_ATAQUE_DURO = r"check|choice|choose|\bcan\b|\?|determine|^set |select|raycast|shop|journal|in combo|continue|music|title|sfx|audio|instead|range|dir$|pos$|^after "
PATRON_RAIZ = re.compile(r"\b(antic(ipate)?|recover(y)?|end|start|cd|cooldown|[lr]|left|right|up|down|\d+|pause|prepare|ready|loop|aim|launch)\b")

RUIDO = {"FSM", "nail_clash_tink", "follow_hero", "Detect Terrain", "Block Bounce", "Des", "Flash", "Rotation"}


def fsms_de(tipo):
    """FSM propias (principal y de hijos) con los estados; ignora FSM genéricas de efectos."""
    salida = list(tipo["fsm_detalle"].values())
    for ruta, f in tipo.get("fsm_hijos", {}).items():
        if f.get("name") in RUIDO and len(f.get("states", [])) < 4:
            continue
        salida.append(f)
    return salida


def acciones(estado):
    return [a["t"] for a in estado["actions"]]


def params_txt(estado) -> str:
    return json.dumps([a["p"] for a in estado["actions"]], ensure_ascii=False).lower()


def raiz_ataque(nombre: str) -> str:
    n = PATRON_RAIZ.sub(" ", re.sub(r"\d+", " ", nombre.lower()))
    return re.sub(r"\s+", " ", n).strip() or nombre.lower()


def clasificar_tipo(t: dict) -> dict:
    fsms = fsms_de(t)
    # FSM de comportamiento = la propia con más estados (las primeras suelen ser genéricas: aturdimiento, vida...)
    principal = max(t["fsm_detalle"].values(), key=lambda f: len(f["states"]), default=None)
    estados = [(f["name"], s) for f in fsms for s in f["states"]]
    nombres = [s["name"].lower() for _, s in estados]
    todo = " | ".join(nombres)
    acc = Counter(a for _, s in estados for a in acciones(s))
    rasg = t["rasgos"]
    arq = t["arquetipo"]
    hijos = {k.lower(): v for k, v in t.get("hijos", {}).items()}

    # ---------------- Ataques (I sobre M)
    categorias = defaultdict(set)  # categoría -> raíces de ataque
    melee_sub = set()
    proy_sub = set()
    for fsm_n, s in estados:
        n = s["name"].lower()
        if re.search(NO_ATAQUE_DURO, n):
            continue
        if re.search(NO_ATAQUE, n) and not re.search(r"attack|slash|shoot|charge|jump|stomp|summon", n):
            continue
        a = acciones(s)
        p = params_txt(s)
        lanza = any(x in a for x in ("SpawnObjectFromGlobalPool", "FlingObjectsFromGlobalPool", "FlingObjectsFromGlobalPoolVel", "CreateObject", "FlingObjectsFromGlobalPoolTime"))
        cat = None
        for c, rx in CLAVES.items():
            if re.search(rx, n):
                cat = c
                break
        if cat is None and lanza and re.search(r"shot|ball|bullet|spit|orb|projectile|needle|dart|rock|barrel|glob|blob|fire", p):
            cat = "proyectil"
        if cat is None:
            continue
        if cat == "melee" and lanza and re.search(r"shot|ball|bullet|spit|orb|projectile|needle|fire", p):
            cat = "proyectil"
        if cat == "proyectil" and re.search(r"shockwave|wave|pillar|beam|laser", p):
            cat = "area"
        r = raiz_ataque(s["name"])
        categorias[cat].add(r)
        if cat == "melee":
            for sub, rx in MELEE_SUB.items():
                if re.search(rx, n):
                    melee_sub.add(sub)
        if cat == "proyectil":
            if "FlingObjectsFromGlobalPool" in a or "FlingObjectsFromGlobalPoolVel" in a:
                proy_sub.add("en arco/abanico")
            if "GetAngleToTarget2D" in a or "SetVelocityAsAngle" in a or re.search(r"aim|target|hero", n + p[:2000]):
                proy_sub.add("dirigido")
            if re.search(r"burst|volley|barrage|multi|repeat|\d", n) or a.count("SpawnObjectFromGlobalPool") > 1:
                proy_sub.add("ráfaga")
            if not proy_sub:
                proy_sub.add("recto")
    for at in t.get("ataques", []):  # cadenas medidas por el censo
        n = at["ataque"].lower()
        if re.search(NO_ATAQUE_DURO, n):
            continue
        for c, rx in CLAVES.items():
            if re.search(rx, n):
                categorias[c].add(raiz_ataque(at["ataque"]))
                break
    if rasg.get("explota"):
        categorias["explosion"].add("explota")
    if rasg.get("invoca") and arq not in ("otro",):
        categorias["invocacion"].add("invoca")
    if melee_sub == set() and categorias.get("melee"):
        melee_sub.add("golpe simple")
    dano_contacto = (t["mb"].get("DamageHero") or {}).get("damageDealt", 0) or 0
    dano_hijos = [d for h in t.get("hijos", {}).values() for d in h.get("damage", [])]
    dano_fsm = []
    for _, s in estados:
        for a in s["actions"]:
            if a["t"] == "SetDamageHeroAmount":
                v = a["p"].get("damageDealt")
                if isinstance(v, dict):
                    v = v.get("v")
                if isinstance(v, (int, float)) and v > 0:
                    dano_fsm.append(v)
    dano_max = max([dano_contacto] + dano_hijos + dano_fsm) if (dano_contacto or dano_hijos or dano_fsm) else 0
    ataques_lista = sorted({r for v in categorias.values() for r in v})
    avisos = {raiz_ataque(s["name"]) for _, s in estados if re.search(r"antic", s["name"].lower())
              and not re.search(r"roar|wake|turn|tele|evade|stun|intro|startle|scream|flourish|land|fall|hide|burrow|appear", s["name"].lower())}
    n_ataques = max(len(avisos), len({raiz_ataque(a["ataque"]) for a in t.get("ataques", [])}))
    if n_ataques == 0 and ataques_lista:
        n_ataques = min(len(ataques_lista), 2)

    # Cómo elige (M: acciones presentes; I: lectura)
    elige = []
    if acc.get("SendRandomEventV3") or acc.get("SendRandomEventV2") or re.search(r"max ?repeat|missed", json.dumps([s["actions"] for _, s in estados]).lower()):
        elige.append("azar con límite de repeticiones")
    elif acc.get("SendRandomEvent") or acc.get("RandomFloat") and acc.get("FloatCompare"):
        elige.append("al azar")
    if acc.get("GetDistance") or acc.get("GetXDistance") or acc.get("DistanceBetweenPoints") or acc.get("CheckAlertRangeByName") or any("range" in k for k in hijos):
        elige.append("por distancia")
    if acc.get("CheckTargetDirection") or re.search(r"above|below|hero y|hero_y|overhead", todo + " ".join(hijos)):
        elige.append("por posición del jugador")
    if n_ataques <= 1:
        elige = ["un solo ataque"] if n_ataques == 1 else []

    # Señales de aviso (M, de las cadenas medidas)
    senales = Counter()
    for at in t.get("ataques", []):
        for k in {x.split(":")[0] for x in at.get("senales_aviso", {})}:  # una vez por ataque
            senales[k] += 1
    n_cad = len(t.get("ataques", []))
    tiempos = [(at.get("aviso_s"), at.get("activo_s"), at.get("recuperacion_s")) for at in t.get("ataques", [])]

    # ---------------- Defensa
    dirs = set()
    inv_estados = []
    for _, s in estados:
        for a in s["actions"]:
            if a["t"] == "SetInvincible":
                pr = a["p"]
                v = pr.get("Invincible", pr.get("invincible"))
                v = v.get("v") if isinstance(v, dict) else v
                dct = pr.get("InvincibleFromDirection", pr.get("invincibleFromDirection"))
                dct = dct.get("v") if isinstance(dct, dict) else dct
                if v in (True, 1, "True", "true"):
                    inv_estados.append(s["name"])
                    if isinstance(dct, int) and dct:
                        dirs.add(dct)
    hm = t["healthmanager"]
    inv_inicial = "1" in hm.get("invincible", {})
    dir_inicial = [int(k) for k in hm.get("invincibleFromDirection", {}) if k != "0"]
    # «Blocked Hit» y «NailParryRecover» son el choque de aguijones genérico de casi todos: no cuentan como escudo.
    bloqueo_real = [e for e in rasg.get("estados_bloqueo", []) if e not in ("Blocked Hit", "NailParryRecover")]
    bloqueo_real += [b["estado"] for b in t.get("bloqueos", []) if re.search(r"shield|block|guard|counter", b["estado"].lower())]
    for b in t.get("bloqueos", []):
        dct = b.get("direccion")
        dct = dct.get("v") if isinstance(dct, dict) else dct
        if b.get("direccional") and isinstance(dct, int) and dct:
            dirs.add(dct)
    escudo = bool(bloqueo_real) or bool(re.search(r"shield|counter dir", todo))
    # Invulnerable solo desde ciertas direcciones sin estados de escudo = caparazón (Durandoo, Glimback...)
    caparazon = (inv_inicial and bool(dir_inicial)) or (bool(dirs) and not escudo)
    # Invulnerable siempre: todas las instancias empiezan invulnerables y la FSM nunca lo cambia.
    # Si la FSM lo cambia (dormido, enterrado, fase), cuenta como «invulnerable en fases».
    invul_siempre = inv_inicial and not dir_inicial and "0" not in hm.get("invincible", {}) and not acc.get("SetInvincible")
    inv_fases = [e for e in inv_estados if not re.search(r"shield|block|counter", e.lower())]
    inv_rugido = [e for e in inv_fases if re.search(r"roar|intro|scream|title|wake", e.lower())]
    contra = bool(re.search(r"counter(?! dir)|riposte|(?<!nail)parry", todo)) or any(
        re.search(r"block", s["name"].lower()) and any(re.search(r"attack|slash|counter", dst.lower()) for _, dst in s["tr"]) for _, s in estados)
    esquiva = sorted({w for w in re.findall(r"evade|dodge|retreat|flee|run ?away|hop ?back|escape|tele(?:port)?|warp|backstep|jump back", todo)})

    # ---------------- Provocación y reacciones
    rug = [r for r in RUGIDOS if r.get("tipo") == t["clave"]]
    rugido = []
    for r in rug:
        bloquea = any(p.get("bloqueo_heroe") for p in r.get("pasos", []))
        onda = any("Roar Wave" in json.dumps(p.get("crea", [])) for p in r.get("pasos", []))
        momento = "presentación" if any(re.search(r"intro|music|wake|title|entry|start|dummy|trans|delay", e.lower()) for e in r.get("entrada", []) + r.get("cadena", [])[:1]) else "combate/fase"
        rugido.append({"momento": momento, "s": r.get("total_s"), "bloquea": bloquea, "onda": onda})
    if not rugido and re.search(r"\broar\b|scream", todo):
        rugido.append({"momento": "?", "s": None, "bloquea": False, "onda": False})
    sobresalto = sorted({w for w in re.findall(r"startle|wake|alert(?! ?range)|notice|spot", todo)})
    enfado = bool(re.search(r"rage|phase|\bp[23]\b|angry|enrage|frenzy|berserk", todo)) or (acc.get("GetHP", 0) > 0 and arq in ("jefe", "minijefe"))
    burla = sorted({w for w in re.findall(r"flourish|taunt|laugh|bow\b|pose|cheer|gloat", todo)})
    recoil = "Recoil" in t["mb"] or "Recoil" in t["componentes"]
    aturde = bool(re.search(r"stun|stagger|tumble|knock ?down|dizzy", todo))
    globales = [ev for f in fsms for ev, _ in f.get("global", [])]
    interrumpe = any(re.search(r"took damage|hit|stun|recoil|damaged", ev.lower()) for ev in globales)
    muerte = []
    comps = set(t["componentes"])
    if comps & {"EnemyDeathEffects", "EnemyDeathEffectsUninfected", "EnemyDeathEffectsBlackKnight", "EnemyDeathEffectsBubble"}:
        muerte.append("cadáver/efecto de muerte")
    if "EnemyDeathEffectsNoEffect" in comps:
        muerte.append("desaparece sin cadáver")
    if rasg.get("explota") or re.search(r"explo", " ".join(n for n in nombres if re.search(r"death|die|dead", n))) or "explode" in " ".join(str(g) for g in t["fsm_detalle"].values() for g in [g.get("global")]).lower():
        muerte.append("explota")
    if re.search(r"death.*(spawn|summon|burst)|(spawn|summon|burst).*death|corpse", todo) or "CorpseSpineBurst" in comps:
        muerte.append("suelta algo al morir")
    if "1" in hm.get("hasSpecialDeath", {}):
        muerte.append("muerte especial")

    # ---------------- Movimiento y percepción
    mov = []
    if rasg.get("vuela"):
        mov.append("volador")
    if "Walker" in comps or re.search(r"patrol|wander|walk", todo):
        mov.append("patrulla")
    if acc.get("ChaseObject") or acc.get("ChaseObjectGround") or acc.get("ChaseObjectV2") or acc.get("DistanceFly") or re.search(r"chase|follow|pursue|hunt", todo):
        mov.append("persigue")
    if re.search(r"\bturn|flip", todo) or acc.get("FlipScale"):
        mov.append("gira")
    if re.search(r"dormant|sleep|hidden|hide|ceiling|ambush|inert|rest\b", todo):
        mov.append("emboscada/dormido")
    if re.search(r"burrow|submerge|underground|\bdig|emerge|bury", todo):
        mov.append("se entierra/emerge")
    if "Climber" in comps or "Crawler" in comps or arq == "caminante" and re.search(r"climb|wall", todo) and not rasg.get("vuela"):
        mov.append("trepa paredes")
    if re.search(r"tele(?:port)?|warp", todo):
        mov.append("teletransporte")
    detecta = []
    if "LineOfSightDetector" in comps or acc.get("CheckCanSeeHero"):
        detecta.append("línea de visión")
    rangos = sorted(k for k in t.get("hijos", {}) if re.search(r"range|detect|sight|alert", k.lower()))
    if rangos:
        detecta.append("zona de alerta: " + ", ".join(rangos[:4]))
    ve_detras = "no (rango delante)" if any(re.search(r"front|ahead", r.lower()) for r in rangos) and not any(re.search(r"back|behind|rear", r.lower()) for r in rangos) else (
        "sí (rango propio detrás)" if any(re.search(r"back|behind|rear", r.lower()) for r in rangos) else ("sí (zona alrededor, C)" if rangos else "—"))

    # ---------------- Movimiento principal (I): una etiqueta
    libre = arq in ("jefe", "minijefe", "varios", "otro", "invocador", "kamikaze", "fauna", "fauna/no hostil")
    vuela_fsm = any(acc.get(k) for k in ("ChaseObject", "ChaseObjectV2", "DistanceFly", "IdleBuzz", "FlyTo", "FlyAway"))
    vuela_fsm = vuela_fsm or t["clave"] in ("Giant Fly",)  # C: jefe volador sin acciones de vuelo genéricas
    if arq.startswith("volador") or ((rasg.get("vuela") or (libre and vuela_fsm)) and arq not in ("caminante", "pesado", "escudo", "saltador", "torreta", "enterrado")):
        movimiento = "volador"
    elif arq == "torreta":
        movimiento = "fijo"
    elif arq == "enterrado":
        movimiento = "enterrado"
    elif arq == "saltador":
        movimiento = "saltador"
    elif "Climber" in comps or "Crawler" in comps or t["clave"] in ("Climber", "Mines Crawler", "Crystal Crawler", "Abyss Crawler", "Fung Crawler"):
        movimiento = "trepador"
    elif libre and not acc.get("SetVelocity2d") and "Walker" not in comps:
        movimiento = "fijo"
    else:
        movimiento = "caminante"
    if movimiento != "volador":
        mov = [m for m in mov if m != "volador"]

    # ---------------- Zona y momento (C)
    escenas = [e for e in t["escenas"]]
    zonas = Counter()
    momentos = []
    for e in escenas:
        z, m = zona_de(e)
        if m != "posjuego" or all(zona_de(x)[1] == "posjuego" for x in escenas):
            zonas[z] += 1
            momentos.append(m)
    momento = min(momentos, key=lambda m: ORDEN_MOMENTO[m]) if momentos else "—"
    # Zona = la más repetida entre las escenas del momento más temprano (donde se le conoce por primera vez)
    zonas_pronto = Counter(zona_de(e)[0] for e in escenas if zona_de(e)[1] == momento)
    zona = (zonas_pronto or zonas).most_common(1)[0][0] if zonas else ("(prefab/invocado)" if not escenas else "otra")

    return {
        "tipo": t["clave"], "nombre": t.get("nombre_comun_conocimiento") or t["clave"], "diario": t.get("journal"),
        "vida": t["hp"], "arquetipo": arq, "fuente_arquetipo": t["fuente_arquetipo"],
        "movimiento": movimiento, "rasgos_movimiento": mov,
        "dano_contacto": dano_contacto, "dano_max": dano_max,
        "ataques": {k: sorted(v) for k, v in categorias.items()}, "n_ataques": n_ataques,
        "melee_tipo": sorted(melee_sub), "proyectil_tipo": sorted(proy_sub),
        "elige": elige, "senales": dict(senales), "n_cadenas_medidas": n_cad, "tiempos": tiempos,
        "escudo": escudo, "direcciones_bloqueo": sorted(dirs | set(dir_inicial)), "caparazon": caparazon,
        "invulnerable_siempre": invul_siempre, "invulnerable_en_fases": sorted(set(inv_fases))[:6],
        "invulnerable_en_rugido": bool(inv_rugido), "contraataque": contra, "esquiva": esquiva,
        "sobresalto": sobresalto, "rugido": rugido, "enfado_fase": enfado, "burla": burla,
        "retroceso": recoil, "aturdimiento": aturde, "interrumpible": interrumpe, "muerte": muerte,
        "detecta": detecta, "ve_detras": ve_detras,
        "zona": zona, "momento": momento, "n_escenas": len(escenas),
        "firma": sorted({raiz_ataque(s["name"]) for s in principal["states"]}) if principal else [],
        "n_estados_principal": len(principal["states"]) if principal else 0,
        "fsm_principal": principal["name"] if principal else "", "lib": (t.get("anim") or {}).get("lib"),
    }


TIPOS = [clasificar_tipo(t) for t in CENSO["tipos"]]

# ---------------- Rol (I: reglas sobre arquetipo, vida y ataques)
for c in TIPOS:
    a, v, n = c["arquetipo"], c["vida"] or 0, c["n_ataques"]
    if a in ("fauna", "fauna/no hostil") or (v <= 1 and a not in ("jefe",)):
        rol = "fauna / no hostil"
    elif a == "jefe":
        rol = "jefe"
    elif a == "minijefe":
        rol = "minijefe"
    elif a == "otro":
        rol = "otro (objeto, maniquí, parte de jefe)"
    elif v >= 100 or (a in ("pesado", "escudo") and n >= 2 and v >= 60):
        rol = "élite"
    elif a in ("pesado", "escudo") or v >= 50:
        rol = "tanque"
    elif a in ("volador_dispara", "torreta") or (c["ataques"].get("proyectil") and not c["ataques"].get("melee") and not c["ataques"].get("embestida")):
        rol = "a distancia"
    elif a in ("volador_perseguidor", "embestida", "kamikaze", "saltador", "enterrado", "invocador"):
        rol = "hostigador"
    else:
        rol = "carne de cañón"
    c["rol"] = rol

# ---------------- Amenaza 1-5 (I): puntos por vida, daño, número de ataques, defensas y rol
for c in TIPOS:
    v = max(1, c["vida"] if c["vida"] and c["vida"] < 99999 else 1)
    pts = math.log10(v) * 1.2  # 10 vida -> 1.2, 100 -> 2.4, 1000 -> 3.6
    pts += min(1, (c["dano_max"] or 1) - 1) * 0.5  # daño 2 o más -> +0.5
    pts += min(4, c["n_ataques"]) * 0.2
    pts += 0.4 if (c["escudo"] or c["caparazon"]) else 0
    pts += 0.3 if c["proyectil_tipo"] else 0
    if c["rol"] in ("jefe",):
        pts = max(pts, 4.2)
    elif c["rol"] == "minijefe":
        pts = max(pts, 3.6)
    if c["rol"].startswith("fauna"):
        pts = 0.5
    c["amenaza"] = max(1, min(5, round(pts)))
    c["amenaza_puntos"] = round(pts, 2)

# ---------------- Variantes (M+I): mismo diario o FSM casi igual (Jaccard de raíces de estados >= 0.8)
padre = {c["tipo"]: c["tipo"] for c in TIPOS}


def raiz(x):
    while padre[x] != x:
        padre[x] = padre[padre[x]]
        x = padre[x]
    return x


def unir(a, b):
    ra, rb = raiz(a), raiz(b)
    if ra != rb:
        padre[rb] = ra


por_diario = defaultdict(list)
for c in TIPOS:
    if c["diario"]:
        por_diario[c["diario"]].append(c["tipo"])
motivo = defaultdict(set)
# Diarios que el censo pone por defecto a tipos sin relación (maniquíes, jefes de sueño...): no sirven para agrupar.
DIARIOS_GENERICOS = {None, "Dummy", "Crawler", "Hornet", "JarCollector", "HeavyMantis"}
for d, lst in por_diario.items():
    if d in DIARIOS_GENERICOS:
        continue
    for x in lst[1:]:
        unir(lst[0], x)
        motivo[x].add("mismo diario")
        motivo[lst[0]].add("mismo diario")
for i, a in enumerate(TIPOS):
    for b in TIPOS[i + 1:]:
        fa, fb = set(a["firma"]), set(b["firma"])
        na, nb = a["n_estados_principal"], b["n_estados_principal"]
        if len(fa) >= 5 and len(fb) >= 5 and a["fsm_principal"] == b["fsm_principal"] and min(na, nb) >= 0.75 * max(na, nb):
            j = len(fa & fb) / len(fa | fb)
            if j >= 0.8:
                unir(a["tipo"], b["tipo"])
                motivo[a["tipo"]].add("misma FSM")
                motivo[b["tipo"]].add("misma FSM")
# Variantes conocidas (C) que la FSM no detecta porque el juego les dio otra FSM o un nombre distinto.
VARIANTES_C = [
    ("Angry Buzzer", "Buzzer"), ("Super Spitter", "Spitter"), ("Colosseum_Armoured_Mosquito", "Mosquito"),
    ("Giant Hopper", "Hopper"), ("Ruins Flying Sentry Javelin", "Ruins Flying Sentry"),
    ("Colosseum_Flying_Sentry", "Ruins Flying Sentry"), ("Acid Flyer", "Acid Walker"), ("Abyss Crawler", "Climber"),
    ("Parasite Balloon", "Inflater"), ("Jellyfish Baby", "Jellyfish"), ("Mega Moss Charger", "Moss Charger"),
]
existentes = {c["tipo"] for c in TIPOS}
for var, base in VARIANTES_C:
    if var in existentes and base in existentes:
        unir(base, var)
        motivo[var].add("conocimiento general")
grupos = defaultdict(list)
for c in TIPOS:
    grupos[raiz(c["tipo"])].append(c)
for g in grupos.values():
    base = min(g, key=lambda c: (ORDEN_MOMENTO.get(c["momento"], 9), -c["n_escenas"], c["vida"] or 0))
    for c in g:
        c["patron"] = base["tipo"]
        c["variante_de"] = None if c is base else base["tipo"]
        c["motivo_variante"] = sorted(motivo[c["tipo"]]) if c is not base else []
        if c is not base:
            diffs = []
            if c["vida"] != base["vida"]:
                diffs.append(f"vida {base['vida']}→{c['vida']}")
            extra = set(r for v in c["ataques"].values() for r in v) - set(r for v in base["ataques"].values() for r in v)
            if extra:
                diffs.append("ataque extra: " + ", ".join(sorted(extra)[:3]))
            if c["lib"] != base["lib"]:
                diffs.append("otro aspecto")
            c["diferencia"] = "; ".join(diffs) or "recoloreado/igual"

(AQUI / "catalogo-tipos.json").write_text(json.dumps(TIPOS, ensure_ascii=False, indent=1), encoding="utf-8")
CAMPOS = ["tipo", "nombre", "vida", "arquetipo", "rol", "movimiento", "amenaza", "dano_max", "n_ataques", "zona", "momento", "variante_de"]
with open(AQUI / "catalogo-tipos.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    COMP = ["melee", "embestida", "salto", "proyectil", "area", "invocacion", "explosion"]
    w.writerow(CAMPOS + COMP + ["contacto", "elige", "escudo", "caparazon", "invul_fases", "contraataque", "esquiva", "sobresalto", "rugido", "enfado_fase", "burla", "retroceso", "aturdimiento", "muerte", "patrulla", "persigue", "emboscada", "entierra", "teletransporte", "detecta", "ve_detras"])
    for c in TIPOS:
        w.writerow([c[k] for k in CAMPOS] + [len(c["ataques"].get(k, [])) for k in COMP] + [
            c["dano_contacto"], "; ".join(c["elige"]), c["escudo"], c["caparazon"], bool(c["invulnerable_en_fases"]), c["contraataque"],
            ", ".join(c["esquiva"]), ", ".join(c["sobresalto"]), "; ".join(f"{r['momento']} {r['s']}s{' bloquea' if r['bloquea'] else ''}" for r in c["rugido"]),
            c["enfado_fase"], ", ".join(c["burla"]), c["retroceso"], c["aturdimiento"], ", ".join(c["muerte"]),
            "patrulla" in c["rasgos_movimiento"], "persigue" in c["rasgos_movimiento"], "emboscada/dormido" in c["rasgos_movimiento"],
            "se entierra/emerge" in c["rasgos_movimiento"], "teletransporte" in c["rasgos_movimiento"], "; ".join(c["detecta"]), c["ve_detras"]])
print("tipos", len(TIPOS), "patrones", len(grupos))
