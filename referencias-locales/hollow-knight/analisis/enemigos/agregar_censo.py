"""Agrega los JSON por escena en censo-enemigos.json: tipos, vida, FSM, tiempos y arquetipos.

Todo lo calculado aqui es MEDIDO en los datos serializados, salvo el campo
`arquetipo_conocimiento`, que viene de la tabla CONOCIMIENTO (conocimiento general del juego).
"""
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BASE = AQUI.parents[1]

# --------------------------------------------------------------- escenas
ajustes = json.loads((BASE / "analisis" / "ajustes-unity.json").read_text(encoding="utf-8"))
ESCENAS = [Path(s).stem for s in ajustes["settings"]["BuildSettings"]["data"]["scenes"]]


def nombre_archivo(f):
    m = re.match(r"level(\d+)$", f)
    if m:
        return ESCENAS[int(m.group(1))], "escena"
    m = re.match(r"sharedassets(\d+)$", f)
    if m:
        return f"prefab@{ESCENAS[int(m.group(1))]}", "prefab"
    return f"prefab@{f}", "prefab"


SUFIJOS = re.compile(r"(\s+(A|B|C|D|NP|Sp|Col|GG|New|bottom|Rematch|Fixed|Right|Left|Top|Ceiling|"
                     r"Inert|Ambient|Spawner|R|Spawn|Summon|Summoned|Dummy)|(?<=[a-z])B)$")


def normalizar(n):
    """Quita (Clone), (n), numeros finales y sufijos de variante (B, NP, Col, GG, Spawner...)."""
    n = re.sub(r"\(Clone\)", "", n)
    n = re.sub(r"\s*\(\d+\)", "", n).strip()
    previo = None
    while previo != n:
        previo = n
        n = re.sub(r"[\s_]+\d+$", "", n).strip()
        n = SUFIJOS.sub("", n).strip()
    return n or previo


def es_gg(escena):
    return "GG_" in escena or escena.startswith("prefab@GG")


# --------------------------------------------------------------- fases
RE_ANTIC = re.compile(r"antic|anticipat|wind ?up|prepare|\baim\b|telegraph|charge start", re.I)
RE_ACTIVO = re.compile(r"attack|lunge|slash|strike|shoot|fire|spit|swipe|stab|slam|stomp|throw|"
                       r"charge|dash|burst|bite|swoop|thrust|spin|jump|leap|pounce|swing|smash|"
                       r"shot|blast|spike|sweep|launch|cast|hit\b|uppercut|drop|dive|bash|"
                       r"punch|claw|snap|lob|vomit|spray|sting|whip|cyclone|barrage|shockwave", re.I)
RE_RECUP = re.compile(r"recover|cool ?down|\bcd\b|cool\b|\brest\b|\bend\b|land|return|"
                      r"retract|after|stun|tired|catch breath", re.I)
RE_PARADA = re.compile(r"^(idle|walk|patrol|init|initiate|initialise|chase|move|wander|"
                       r"detect|fly|choice|choose|select|dormant|sleep)|distance fly|raycast|"
                       r"repeat check|out of range|hatched|in range|can see|look", re.I)
RE_BLOQUEO = re.compile(r"block|shield|guard|parry|clash|deflect", re.I)
RE_ENFADO = re.compile(r"roar|taunt|angry|anger|rage|enrage|scream|howl|yell|provok|frenz|"
                       r"berserk|furious|shout|threat|intimid", re.I)
RE_ENTERRADO = re.compile(r"burrow|bury|emerge|ambush|hide|underground|appear|submerge|"
                          r"surface|pop ?up|dormant|unfurl|unroll", re.I)
RE_EXPLOTA = re.compile(r"explo|detonat|self destruct|blow up", re.I)
RE_INVOCA = re.compile(r"summon|hatch|birth|spawn (?!bullet|shot|spit|fire)|call ", re.I)

WAITS = {"Wait": ("time", None), "WaitRandom": ("timeMin", "timeMax")}


def num(v):
    if isinstance(v, dict):
        v = v.get("v")
    if isinstance(v, bool):
        return None
    return float(v) if isinstance(v, (int, float)) else None


def clip_info(clips, nombre):
    if not nombre or not isinstance(nombre, str):
        return None
    for c in clips:
        if c["name"] == nombre:
            return c
    for c in clips:
        if (c["name"] or "").lower() == nombre.lower():
            return c
    return None


def duracion_estado(st, clips, ultimo_clip=None, transcurrido=0.0):
    """(segundos|None, como, clip, min, max, transcurrido_nuevo) de un estado.

    Fuentes: Wait / WaitRandom con evento de salida; fin de clip tk2d (animationCompleteEvent);
    o cuadro con evento del clip (animationTriggerEvent). Si el estado no arranca clip nuevo,
    descuenta lo que el clip ya lleva reproducido en estados anteriores (`transcurrido`)."""
    salidas = {ev for ev, _ in st["tr"]}
    cand = []
    clip_actual = ultimo_clip
    for a in st["actions"]:
        if a.get("off"):
            continue
        t, p = a["t"], a["p"]
        if t in ("Tk2dPlayAnimation", "Tk2dPlayAnimationWithEvents", "Tk2dPlayAnimationV2",
                 "Tk2dPlayAnimationWithEventsV2"):
            nm = p.get("clipName")
            nm = nm.get("v") if isinstance(nm, dict) else nm
            if isinstance(nm, str) and nm:
                # tk2d no reinicia un clip que ya se esta reproduciendo (tk2dSpriteAnimator.Play)
                c0 = clip_info(clips, clip_actual)
                terminado = c0 is None or c0.get("dur") is None or transcurrido >= c0["dur"] - 1e-6
                if nm != clip_actual or terminado:
                    transcurrido = 0.0
                clip_actual = nm
        if t == "Wait":
            v = num(p.get("time"))
            ev = p.get("finishEvent") or "FINISHED"
            if v is not None and (ev in salidas or not salidas):
                cand.append((v, "Wait", None, v, v))
        elif t == "WaitRandom":
            a1, a2 = num(p.get("timeMin")), num(p.get("timeMax"))
            ev = p.get("finishEvent") or "FINISHED"
            if a1 is not None and a2 is not None and (ev in salidas or not salidas):
                cand.append(((a1 + a2) / 2, "WaitRandom", None, a1, a2))
        if t in ("Tk2dPlayAnimationWithEvents", "Tk2dWatchAnimationEvents", "Tk2dPlayAnimationWithEventsV2"):
            c = clip_info(clips, clip_actual)
            ev = p.get("animationCompleteEvent")
            if ev and ev in salidas and c and c.get("dur") is not None and c.get("wrap") in (2, 6, None):
                v = max(0.0, c["dur"] - transcurrido)
                cand.append((v, "clip", c["name"], v, v))
            ev = p.get("animationTriggerEvent")
            if ev and ev in salidas and c and c.get("fps"):
                tiempos = [e["frame"] / c["fps"] for e in c.get("events", [])
                           if e["frame"] / c["fps"] > transcurrido + 1e-6]
                if tiempos:
                    v = tiempos[0] - transcurrido
                    cand.append((v, "cuadro-evento", c["name"], v, v))
    if not cand:
        instant = (not any(not a.get("off") for a in st["actions"]
                           if a["t"].startswith(("Tk2dWatch", "Wait", "Chase", "Distance", "Walk",
                                                 "CheckCollision", "Trigger2d", "Collision2d",
                                                 "FloatCompare", "Decelerate", "IdleBuzz", "Check")))
                   and any(ev == "FINISHED" for ev, _ in st["tr"]))
        if instant:
            return 0.0, "instantaneo", clip_actual, 0.0, 0.0, transcurrido
        return None, "evento", clip_actual, None, None, transcurrido
    cand.sort(key=lambda x: x[0])  # el estado sale con el primero que termine
    v, como, clip, lo, hi = cand[0]
    return v, como, clip or clip_actual, lo, hi, transcurrido + v


def fase(nombre):
    if RE_PARADA.search(nombre) and not RE_ACTIVO.search(nombre):
        return "parada"
    if RE_ANTIC.search(nombre):
        return "aviso"
    if RE_RECUP.search(nombre):
        return "recuperacion"
    if RE_ACTIVO.search(nombre):
        return "activo"
    return "otro"


def senales(st):
    """Acciones del estado de aviso que pueden servir de telegrafia: sonido, clip, objetos, destello."""
    out = Counter()
    for a in st["actions"]:
        if a.get("off"):
            continue
        t, p = a["t"], a["p"]
        if t.startswith("Audio") and t not in ("AudioStop", "AudioPlayInState"):
            clips = [p.get("audioClip"), p.get("oneShotClip"), p.get("clip")]
            arr = p.get("")
            if isinstance(arr, list):
                clips += [x for x in arr if isinstance(x, str) and x.startswith("AudioClip:")]
            clips = [_corto(c) for c in clips if c]
            for c in clips[:2] or ["?"]:
                out[f"sonido:{c}"] += 1
        elif t.startswith("Tk2dPlay"):
            nm = p.get("clipName")
            out[f"anim:{nm.get('v') if isinstance(nm, dict) else nm}"] += 1
        elif t in ("ActivateGameObject",) and p.get("activate") is True:
            out[f"activa:{_corto(p.get('gameObject'))}"] += 1
        elif t in ("SpawnObjectFromGlobalPool", "CreateObject", "FlingObjectsFromGlobalPool"):
            out[f"genera:{_corto(p.get('gameObject'))}"] += 1
        elif "Flash" in t or (t == "SendMessage" and "flash" in json.dumps(p).lower()):
            out["destello"] += 1
        elif t in ("CallMethodProper",) and "flash" in json.dumps(p).lower():
            out["destello"] += 1
        elif t in ("SetVelocity2d",):
            x, y = num(p.get("x")), num(p.get("y"))
            if x == 0 and (y == 0 or y is None):
                out["se_detiene"] += 1
        elif t in ("FaceObject", "FaceDirection"):
            out["encara_heroe"] += 1
        elif t == "CameraShake" or "Shake" in t:
            out["vibracion_camara"] += 1
    return dict(out)


def _corto(v):
    if isinstance(v, dict):
        v = v.get("var") or v.get("v")
    if isinstance(v, list):
        v = v[0] if v else None
    if isinstance(v, str) and ":" in v:
        v = v.split(":", 1)[1]
    return v


def siguiente(estado):
    trs = estado["tr"]
    for ev, to in trs:
        if ev == "FINISHED":
            return to
    if len(trs) == 1:
        return trs[0][1]
    for ev, to in trs:
        if re.search(r"END|DONE|LAND|FINISH|WALL|HIT|WAIT|NEXT|CANCEL", ev):
            return to
    return None


def secuencias_ataque(fsm, clips):
    """Cadenas aviso -> activo -> recuperacion siguiendo las transiciones de fin de estado.

    Fases por nombre del estado; tiempos de Wait/WaitRandom o de la duracion del clip tk2d
    cuando el estado sale al completar la animacion. Los combos (activo-recuperacion-activo)
    cuentan los huecos intermedios como parte del activo."""
    estados = {s["name"]: s for s in fsm["states"]}
    out = []
    usados = set()
    for s in fsm["states"]:
        if fase(s["name"]) != "aviso" or s["name"] in usados:
            continue
        cadena = []
        actual = s
        visitados = set()
        ult_clip = None
        trans = 0.0
        while actual and actual["name"] not in visitados and len(cadena) < 12:
            visitados.add(actual["name"])
            f = fase(actual["name"])
            d, como, clip, lo, hi, trans_n = duracion_estado(actual, clips, ult_clip, trans)
            if cadena:
                fases_prev = [c["fase"] for c in cadena]
                ya_activo = "activo" in fases_prev or "activo?" in fases_prev
                if f == "parada":
                    break
                if f == "aviso" and fases_prev[-1] != "aviso":
                    break
                if ya_activo and fases_prev[-1] == "recuperacion" and f not in ("recuperacion", "activo"):
                    # solo seguir si es una decision instantanea que lleva a otro golpe (combo)
                    nx = estados.get(siguiente(actual) or "")
                    if not (como == "instantaneo" and nx and fase(nx["name"]) == "activo"):
                        break
            if cadena and fases_prev[-1] == "recuperacion" and d is None and f != "activo":
                break
            ult_clip = clip
            trans = trans_n
            cadena.append({"estado": actual["name"], "fase": f if f != "otro" else "activo?",
                           "s": None if d is None else round(d, 3), "como": como, "clip": clip,
                           "min": lo, "max": hi, "senales": senales(actual)})
            if f == "aviso":
                usados.add(actual["name"])
            nx = siguiente(actual)
            if nx is None:
                break
            actual = estados.get(nx)
        # recorta decisiones instantaneas finales
        while cadena and cadena[-1]["fase"] == "activo?" and cadena[-1]["como"] == "instantaneo":
            cadena.pop()
        idx_act = [i for i, c in enumerate(cadena) if c["fase"] in ("activo", "activo?") and i > 0]
        if not idx_act or not any(c["fase"] == "activo" for c in cadena):
            continue
        primero = next(i for i, c in enumerate(cadena) if c["fase"] != "aviso")
        ultimo_act = max(i for i, c in enumerate(cadena) if c["fase"] == "activo")             if any(c["fase"] == "activo" for c in cadena) else max(idx_act)
        tramos = {"aviso": cadena[:primero], "activo": cadena[primero:ultimo_act + 1],
                  "recuperacion": cadena[ultimo_act + 1:]}
        res = {}
        for k, lst in tramos.items():
            if not lst:
                res[k] = None
                continue
            vals = [c["s"] for c in lst]
            res[k] = round(sum(v for v in vals if v is not None), 3) if all(v is not None for v in vals) else None
            res[k + "_parcial"] = round(sum(v for v in vals if v is not None), 3)
            if any(c["como"] == "WaitRandom" for c in lst) and res[k] is not None:
                res[k + "_rango"] = [round(sum((c["min"] if c["min"] is not None else 0) for c in lst), 3),
                                     round(sum((c["max"] if c["max"] is not None else 0) for c in lst), 3)]
        for c in cadena:
            c["tramo"] = next(k for k, lst in tramos.items() if c in lst)
        nombre = re.sub(r"\s*(antic(ipate|ipation)?|wind ?up|prepare|aim|ready)\s*", " ",
                        s["name"], flags=re.I).strip() or s["name"]
        out.append({
            "fsm": fsm["name"], "ataque": nombre, "cadena": cadena,
            "aviso_s": res["aviso"], "activo_s": res["activo"], "recuperacion_s": res["recuperacion"],
            "detalle": {k: v for k, v in res.items() if k not in ("aviso", "activo", "recuperacion")},
            "senales_aviso": {k: v for c in tramos["aviso"] for k, v in c["senales"].items()},
        })
    return out


# --------------------------------------------------------------- conocimiento general
# Arquetipo segun conocimiento general del juego (NO medido).
# nombre normalizado = arquetipo ; nombre comun en ingles (conocimiento general, NO medido)
CONOCIMIENTO_TXT = """
Crawler=caminante;Crawlid|Climber=caminante;Tiktik|Moss Walker=caminante;Mosscreep|
Mossman_Runner=embestida;Mosskin|Mossman_Shaker=caminante;Volatile Mosskin|
Zombie Runner=embestida;Wandering Husk|Zombie Hornhead=embestida;Husk Hornhead|
Zombie Barger=embestida;Husk Bully|Zombie Leaper=saltador;Leaping Husk|Zombie Guard=pesado;Husk Guard|
Zombie Shield=escudo;Husk Warrior|Bursting Zombie=caminante;Violent Husk|Spitting Zombie=caminante;Slobbering Husk|
Buzzer=volador_perseguidor;Vengefly|Angry Buzzer=volador_perseguidor;Furious Vengefly|
Fly=volador_perseguidor;Gruzzer|Bursting Bouncer=kamikaze;Volatile Gruzzer|Giant Fly=jefe;Gruz Mother|
Giant Buzzer=jefe;Vengefly King|Spitter=volador_dispara;Aspid Hunter|Super Spitter=volador_dispara;Primal Aspid|
Hatcher=invocador;Aspid Mother|Hatcher Baby=volador_perseguidor;Aspid Hatchling|Mawlek Body=jefe;Brooding Mawlek|
False Knight New=jefe;False Knight|Blocker=invocador;Elder Baldur|Roller=embestida;Baldur|Mosquito=embestida;Squit|
Fat Fly=volador_dispara;Obble|Mega Fat Bee=minijefe;Oblobble|Acid Flyer=volador_perseguidor;Duranda|
Acid Walker=caminante;Durandoo|Moss Charger=embestida;Moss Charger|Mega Moss Charger=minijefe;Massive Moss Charger|
Moss Knight=escudo;Moss Knight|Moss Knight Fat=embestida;Mossy Vagabond|Moss Flyer=volador_perseguidor;Mossfly|
Plant Trap=enterrado;Fool Eater|Plant Turret=torreta;Gulka|Grass Hopper=saltador;Loodle|Lazy Flyer Enemy=fauna;Maskfly|
Mantis=pesado;Mantis Warrior|Gate Mantis=pesado;Mantis Warrior|Mantis Flyer Child=volador_perseguidor;Mantis Youth|
Mantis Heavy=pesado;Mantis Traitor|Mantis Heavy Flyer=volador_dispara;Mantis Petra|Mantis Lord=jefe;Mantis Lords|
Mantis Lord S1=jefe;Mantis Lords|Mantis Lord S2=jefe;Mantis Lords|Mantis Traitor Lord=jefe;Traitor Lord|
Fungus Flyer=volador_dispara;Fungoon|Fungoon Baby=volador_perseguidor;Fungling|Mushroom Baby=caminante;Shrumeling|
Mushroom Brawler=embestida;Shrumal Warrior|Mushroom Roller=embestida;Shrumal Ogre|Mushroom Turret=torreta;Sporg|
Fung Crawler=caminante;Ambloom|Zombie Fungus=caminante;Fungified Husk|
Ruins Sentry=caminante;Husk Sentry|Ruins Sentry Fat=pesado;Heavy Sentry|Ruins Flying Sentry=volador_perseguidor;Winged Sentry|
Ruins Flying Sentry Javelin=volador_dispara;Lance Sentry|Great Shield Zombie=pesado;Great Husk Sentry|
Royal Zombie=caminante;Husk Dandy|Royal Zombie Fat=caminante;Gluttonous Husk|Royal Zombie Coward=caminante;Cowardly Husk|
Gorgeous Husk=fauna;Gorgeous Husk|Mage=volador_dispara;Soul Twister|Mage Knight=minijefe;Soul Warrior|
Mage Lord=jefe;Soul Master|Mage Lord Phase2=jefe;Soul Master|Mage Balloon=volador_perseguidor;Folly|Mage Blob=volador_perseguidor;Mistake|
Electric Mage New=volador_dispara;Volt Twister|Zombie Myla=caminante;Husk Miner|Zombie Miner=caminante;Husk Miner|
Zombie Beam Miner=pesado;Crystallised Husk|Mega Zombie Beam Miner=jefe;Crystal Guardian|Crystal Flyer=volador_dispara;Crystal Hunter|
Crystallised Lazer Bug=torreta;Crystal Crawler|Baby Centipede=enterrado;Dirtcarver|Centipede Hatcher=invocador;Carver Hatcher|
Slash Spider=enterrado;Stalking Devout|Spider Mini=torreta;Deephunter|Zombie Spider=caminante;Corpse Creeper|
Spider Flyer=volador_perseguidor;Little Weaver|Tiny Spider=caminante;Deepling|Mimic Spider=jefe;Nosk|Egg Sac=fauna;Bluggsac|
Flukeman=caminante;Flukeman|Fluke Fly=volador_perseguidor;Flukefey|Fluke Mother=jefe;Flukemarm|Fat Fluke=embestida;Flukemunga|
Jellyfish=kamikaze;Ooma|Jellyfish Baby=kamikaze;Uoma|Mega Jellyfish=jefe;Uumuu|Lobster=jefe;God Tamer (bestia)|Lancer=jefe;God Tamer|
Bee Stinger=embestida;Hive Soldier|Big Bee=embestida;Hive Guardian|Bee Hatchling=volador_perseguidor;Hiveling|Zombie Hive=invocador;Husk Hive|
Hive Knight=jefe;Hive Knight|Hopper=saltador;Hopper|Giant Hopper=saltador;Great Hopper|Grave Zombie=embestida;Entombed Husk|
Ceiling Dropper=kamikaze;Belfly|Flamebearer Small=volador_dispara;Grimmkin Novice|Flamebearer Med=volador_dispara;Grimmkin Master|
Flamebearer Large=volador_dispara;Grimmkin Nightmare|Grub Mimic=enterrado;Grub Mimic|Pale Lurker=minijefe;Pale Lurker|
Black Knight=jefe;Watcher Knight|Hornet Boss=jefe;Hornet|Jar Collector=jefe;The Collector|Dung Defender=jefe;Dung Defender|
White Defender=jefe;White Defender|Grey Prince=jefe;Grey Prince Zote|Infected Knight=jefe;Broken Vessel / Lost Kin|
Sly Boss=jefe;Great Nailsage Sly|Sheo Boss=jefe;Paintmaster Sheo|Grimm Boss=jefe;Troupe Master Grimm|
Nightmare Grimm Boss=jefe;Nightmare King Grimm|HK Prime=jefe;Pure Vessel|Radiance=jefe;The Radiance|Absolute Radiance=jefe;Absolute Radiance|
Ghost Warrior Hu=jefe;Elder Hu|Ghost Warrior No Eyes=jefe;No Eyes|Ghost Warrior Galien=jefe;Galien|Ghost Warrior Markoth=jefe;Markoth|
Ghost Warrior Marmu=jefe;Marmu|Ghost Warrior Xero=jefe;Xero|Ghost Warrior Slug=jefe;Gorb|Zote Boss=jefe;Zote (Coliseo)|
Shade Sibling=volador_perseguidor;Sibling|Mender Bug=fauna;Menderbug|Pigeon=fauna;Maskfly/paloma|Prayer Slug=fauna;Prayer Slug|
Hollow Shade=volador_dispara;Shade|Zote Crew Fat=varios;Eternal Ordeal|Zote Crew Tall=varios;Eternal Ordeal|Zote Crew Normal=varios;Eternal Ordeal|
Zote Thwomp=varios;Eternal Ordeal|Zote Fluke=varios;Eternal Ordeal|Zote Salubra=varios;Eternal Ordeal|Zote Turret=varios;Eternal Ordeal|
Zote Balloon=varios;Eternal Ordeal|Zoteling=varios;Eternal Ordeal|Lesser Mawlek=caminante;Lesser Mawlek|Mawlek Turret=torreta;Mawlek (torreta)|
Inflater=volador_perseguidor;Infected Balloon|Parasite Balloon=volador_perseguidor;Infected Balloon (naranja)|
Abyss Crawler=caminante;Shadow Creeper|Colosseum Grass Hopper=saltador;Death Loodle|
Colosseum_Armoured_Mosquito=embestida;Armoured Squit|Colosseum_Armoured_Roller=embestida;Sharp Baldur|
Colosseum_Flying_Sentry=volador_perseguidor;Winged Fool|Colosseum_Miner=pesado;Heavy Fool|
Colosseum_Shield_Zombie=escudo;Shielded Fool|Crystal Crawler=caminante;Glimback|Mines Crawler=caminante;Shardmite|
Dream Mage Lord=jefe;Soul Tyrant|Dream Mage Lord Phase2=jefe;Soul Tyrant|False Knight=jefe;False Knight|
False Knight Dream=jefe;Failed Champion|Flukeman Bot=caminante;Flukeman (mitad)|Hiveling=volador_perseguidor;Hiveling|
Hollow Knight Boss=jefe;Hollow Knight|Hornet Nosk=jefe;Winged Nosk|Lil Jellyfish=kamikaze;Ooma (nucleo)|
Lost Kin=jefe;Lost Kin|Mantis Lord S3=jefe;Sisters of Battle|Mato=jefe;Brothers Oro & Mato|Oro=jefe;Brothers Oro & Mato|
Mawlek=jefe;Brooding Mawlek|Ordeal Zoteling=varios;Eternal Ordeal|Zote Balloon Ordeal=varios;Eternal Ordeal|
Royal Gaurd=pesado;Kingsmould|Spawn Roller v2=embestida;Baldur|White Palace Fly=volador_perseguidor;Wingmould|
fluke_baby=fauna;Flukefey (cria)|Enemy=fauna;Royal Retainer|Electric Mage=volador_dispara;Volt Twister|
Dummy Mantis=otro;(maniqui de prueba)|Bursting Bouncer Recycle Variant=kamikaze;Volatile Gruzzer|
"""
CONOCIMIENTO = {}
NOMBRE_COMUN = {}
for par in CONOCIMIENTO_TXT.replace(chr(10), "").split("|"):
    if "=" in par:
        k, v = par.split("=", 1)
        arq, _, comun = v.partition(";")
        CONOCIMIENTO[k.strip()] = arq.strip()
        NOMBRE_COMUN[k.strip()] = comun.strip() or None


# --------------------------------------------------------------- arquetipo medido
def bloqueos(tipo):
    """Estados que activan invulnerabilidad (SetInvincible) y si es direccional (bloqueo/escudo)."""
    out = []
    todas = list(tipo["fsm_detalle"].items()) + list(tipo["fsm_hijos"].items())
    for nm, f in todas:
        for s in f["states"]:
            for a in s["actions"]:
                if a["t"] == "SetInvincible" and not a.get("off") and a["p"].get("Invincible") is True:
                    d = a["p"].get("InvincibleFromDirection")
                    out.append({"fsm": nm, "estado": s["name"], "direccion": d,
                                "direccional": d not in (0, None)})
    hm_dir = tipo["healthmanager"].get("invincibleFromDirection", {})
    if any(k not in ("0", "None") for k in hm_dir):
        out.append({"fsm": "HealthManager", "estado": "(valor inicial)", "direccion": hm_dir,
                    "direccional": True})
    return out


def rasgos(tipo):
    estados = []
    acciones = Counter()
    for f in list(tipo["fsm_detalle"].values()) + list(tipo["fsm_hijos"].values()):
        for s in f["states"]:
            estados.append(s["name"])
            for a in s["actions"]:
                if not a.get("off"):
                    acciones[a["t"]] += 1
    comps = set(tipo["componentes"])
    texto = " | ".join(estados)
    bl = tipo["bloqueos"]
    r = {
        "walker": "Walker" in comps or acciones["WalkLeftRight"] > 0 or acciones["StartWalker"] > 0,
        "climber": "Climber" in comps,
        "vuela": any(acciones[x] for x in ("ChaseObject", "ChaseObjectV2", "DistanceFly", "DistanceFlySmooth",
                                             "IdleBuzz", "ChaseObjectGround", "FlyMoveTo", "IdleBuzzV2")),
        "dispara": acciones["FireAtTarget"] > 0 or bool(re.search(r"shoot|fire|spit|bullet|shot", texto, re.I)),
        "salta": bool(re.search(r"jump|hop|leap|bounce", texto, re.I)),
        "embiste": bool(re.search(r"charge|lunge|dash|barge|roll", texto, re.I)),
        "bloquea_direccional": any(b["direccional"] for b in bl),
        "estados_bloqueo": sorted({e for e in estados if RE_BLOQUEO.search(e)}),
        "invulnerable_temporal": any(not b["direccional"] for b in bl),
        "enterrado": bool(RE_ENTERRADO.search(texto)),
        "explota": bool(RE_EXPLOTA.search(texto)),
        "invoca": bool(RE_INVOCA.search(texto)),
        "estados_enfado": sorted({e for e in estados if RE_ENFADO.search(e)}),
        "dano_contacto": "DamageHero" in comps,
        "hitboxes_hijas": sorted(k for k, v in tipo["hijos"].items() if v["damage"]),
        "n_estados": len(estados),
        "acciones_clave": {k: acciones[k] for k in (
            "Wait", "WaitRandom", "SetVelocity2d", "FaceObject", "Tk2dPlayAnimation",
            "Tk2dPlayAnimationWithEvents", "Tk2dWatchAnimationEvents", "ChaseObject", "ChaseObjectV2",
            "DistanceFly", "IdleBuzz", "SpawnObjectFromGlobalPool", "FlingObjectsFromGlobalPool",
            "FireAtTarget", "CreateObject", "SetInvincible", "AddForce2dV2", "SetGravity2dScale",
            "ActivateGameObject", "CheckCanSeeHero", "CheckAlertRange", "StartWalker", "StopWalker",
            "WalkLeftRight", "SetDamageHeroAmount") if acciones[k]},
    }
    return r


def arquetipo_medido(tipo):
    r = tipo["rasgos"]
    hp = tipo["hp"] or 0
    nat = len(tipo["ataques"])
    if hp >= 300 or (r["n_estados"] >= 80 and hp >= 150):
        return "jefe"
    if hp >= 120 and r["n_estados"] >= 30:
        return "minijefe"
    if not r["dano_contacto"] and nat == 0 and hp <= 10 and not r["dispara"]:
        return "fauna/no hostil"
    if r["explota"]:
        return "kamikaze"
    if r["invoca"] and not r["walker"]:
        return "invocador"
    if r["bloquea_direccional"] or r["estados_bloqueo"]:
        return "escudo"
    if r["enterrado"] and not r["vuela"]:
        return "enterrado"
    if r["vuela"]:
        return "volador_dispara" if r["dispara"] else "volador_perseguidor"
    if r["dispara"] and not r["walker"]:
        return "torreta"
    if hp >= 35 and nat >= 2:
        return "pesado"
    if r["salta"] and not r["embiste"]:
        return "saltador"
    if r["embiste"]:
        return "embestida"
    if r["walker"] or r["climber"]:
        return "caminante"
    return "otro"


# --------------------------------------------------------------- agregacion
def main():
    tipos = {}
    libs = {}
    fsm_global = {}
    archivos = sorted((AQUI / "escenas").glob("*.json"))
    errores = []
    for p in archivos:
        d = json.loads(p.read_text(encoding="utf-8"))
        if "error" in d:
            errores.append({"file": d.get("file"), "error": d["error"]})
            continue
        escena, origen = nombre_archivo(d["file"])
        det = d.get("fsm_detail", {})
        libs.update(det.get("_libs", {}))
        for k, v in det.items():
            if k != "_libs":
                fsm_global[k] = v
        for i in d.get("instances", []):
            if "error" in i:
                errores.append({"file": d["file"], "error": i["error"]})
                continue
            nombre = i.get("name", "?")
            clave = normalizar(nombre)
            t = tipos.setdefault(clave, {
                "clave": clave, "journal": i.get("journal") or None, "nombres": Counter(),
                "escenas": set(), "prefabs": set(), "hp_por_escena": defaultdict(Counter),
                "componentes": Counter(), "variantes_fsm": Counter(), "instancias": 0,
                "rep": None, "mb": {}, "hijos": {}, "libs": Counter(), "activas": 0,
                "hm": {},
            })
            t["instancias"] += 1
            t["activas"] += int(bool(i.get("active")))
            t["nombres"][normalizar(nombre)] += 1
            (t["prefabs"] if origen == "prefab" else t["escenas"]).add(escena)
            if i.get("hp") is not None:
                t["hp_por_escena"][escena][i["hp"]] += 1
            for c in i.get("components", []):
                t["componentes"][c] += 1
            firma = tuple(sorted(f["sig"] for f in i.get("fsms", [])))
            t["variantes_fsm"][firma] += 1
            if i.get("anim_lib"):
                t["libs"][i["anim_lib"]] += 1
            for k, v in i.get("mb", {}).items():
                t["mb"].setdefault(k, v)
            for k, v in (i.get("hm") or {}).items():
                if k in ("invincible", "invincibleFromDirection", "enemyType", "hasSpecialDeath",
                         "ignoreKillAll", "immuneToNailArts", "isDead", "damageOverride",
                         "showGodHomeHealthBar", "hp"):
                    t["hm"].setdefault(k, Counter())[str(v)] += 1
            for h in i.get("children", []):
                hk = normalizar(h["name"])
                e = t["hijos"].setdefault(hk, {"mb": set(), "damage": set(), "fsms": {}})
                e["mb"].update(h.get("mb", []))
                if h.get("damage") is not None:
                    e["damage"].add(h["damage"])
                for f in h.get("fsms", []):
                    e["fsms"][f["name"]] = f["sig"]
            # instancia representativa: escena normal, activa, no Godhome
            puntos = (origen == "escena") * 4 + (not es_gg(escena)) * 2 + bool(i.get("active"))
            if t["rep"] is None or puntos > t["rep"][0]:
                t["rep"] = (puntos, escena, i)

    salida = []
    for clave, t in tipos.items():
        _, escena_rep, rep = t["rep"]
        # vida: la mas comun fuera de Godhome
        hp_normal = Counter()
        hp_gg = Counter()
        for esc, c in t["hp_por_escena"].items():
            (hp_gg if es_gg(esc) else hp_normal).update(c)
        hp = (hp_normal or hp_gg).most_common(1)[0][0] if (hp_normal or hp_gg) else None
        fsm_det = {}
        for f in rep.get("fsms", []):
            fsm_det[f["name"]] = fsm_global.get(f["sig"])
        hijos_fsm = {}
        for h in rep.get("children", []):
            for f in h.get("fsms", []):
                hijos_fsm[f"{h['name']}/{f['name']}"] = fsm_global.get(f["sig"])
        lib = libs.get(rep.get("anim_lib")) or {}
        clips = lib.get("clips", [])
        tipo = {
            "clave": clave,
            "journal": t["journal"],
            "nombres": dict(t["nombres"].most_common()),
            "hp": hp,
            "hp_valores": dict(Counter({str(k): v for k, v in hp_normal.items()})),
            "hp_godhome": dict(Counter({str(k): v for k, v in hp_gg.items()})),
            "instancias": t["instancias"],
            "instancias_activas": t["activas"],
            "escenas": sorted(t["escenas"]),
            "prefabs": sorted(t["prefabs"]),
            "escena_representativa": escena_rep,
            "ruta_representativa": rep.get("path"),
            "componentes": sorted(t["componentes"]),
            "comportamiento": sorted(c for c in t["componentes"] if c in (
                "Walker", "Climber", "Crawler", "BigBouncer", "ObjectBounce", "LineOfSightDetector",
                "PersonalObjectPool", "AlertRange", "Recoil", "DamageHero", "FlingObjectsFromGlobalPool",
                "NonBouncer", "ZombieSwipe", "WallClinger", "Bouncer", "EnemyHitEffectsArmoured")),
            "mb": t["mb"],
            "healthmanager": {k: dict(v) for k, v in t["hm"].items() if k != "hp"},
            "fsms": {k: len(v["states"]) if v else None for k, v in fsm_det.items()},
            "fsm_detalle": {k: v for k, v in fsm_det.items() if v},
            "fsm_hijos": {k: v for k, v in hijos_fsm.items() if v},
            "variantes_fsm": len(t["variantes_fsm"]),
            "hijos": {k: {"mb": sorted(v["mb"]), "damage": sorted(v["damage"]),
                          "fsms": sorted(v["fsms"])} for k, v in t["hijos"].items()},
            "anim": {"lib": rep.get("anim_lib"), "clips": clips},
        }
        ataques = []
        for nm, f in list(tipo["fsm_detalle"].items()) + list(tipo["fsm_hijos"].items()):
            for sq in secuencias_ataque(f, clips):
                sq["fsm"] = nm
                ataques.append(sq)
        tipo["ataques"] = ataques
        tipo["bloqueos"] = bloqueos(tipo)
        tipo["rasgos"] = rasgos(tipo)
        tipo["arquetipo_medido"] = arquetipo_medido(tipo)
        tipo["arquetipo_conocimiento"] = CONOCIMIENTO.get(clave)
        tipo["nombre_comun_conocimiento"] = NOMBRE_COMUN.get(clave)
        tipo["arquetipo"] = tipo["arquetipo_conocimiento"] or tipo["arquetipo_medido"]
        tipo["fuente_arquetipo"] = "conocimiento" if tipo["arquetipo_conocimiento"] else "medido"
        salida.append(tipo)
    salida.sort(key=lambda x: (-(x["hp"] or 0), x["clave"]))
    res = {
        "descripcion": "Censo de enemigos de Hollow Knight 1.5.12459 (Unity 6000.0.61f1), lectura estatica",
        "metodo": "GameObjects con HealthManager en level0..500, resources.assets y sharedassets*.assets; "
                  "PlayMakerFSM decodificado con lector propio de typetree (lector_tt.py); tk2d por puntero.",
        "archivos": len(archivos),
        "errores": errores,
        "tipos": salida,
    }
    (AQUI / "censo-enemigos.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=list),
                                              encoding="utf-8")
    print("tipos", len(salida), "errores", len(errores))


if __name__ == "__main__":
    main()
