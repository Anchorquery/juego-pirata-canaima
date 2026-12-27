"""Extrae los rugidos / provocaciones / enfados de censo-enemigos.json.

Para cada tipo busca estados de FSM cuyo nombre sea de rugido (roar, taunt, rage,
scream...) o que manden ROAR ENTER / creen el Roar Wave Emitter / fijen la FSM
"Roar Lock" del heroe. Ordena la secuencia siguiendo transiciones y, por estado,
saca: duracion (Wait o clip), clips tk2d (cuadros, fps, sprites distintos),
objetos creados, sacudidas de camara, sonidos, bloqueo del heroe y posibles
hitboxes activadas. Salida: rugidos.json y rugidos.md.
"""
import json
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from agregar_censo import duracion_estado  # noqa: E402

RE_RUGIDO = re.compile(r"roar|taunt|angry|anger|rage|enrage|scream|howl|yell|shout|provok|frenz|berserk|furious", re.I)
RE_FALSO = re.compile(r"\brage hp\b|set rage|rage\?|check|choose rage|roar count|roar\?$|^dummy", re.I)
SACUDIDAS = {"SmallShake": "pequeña 0.08 u / 0.5 s", "AverageShake": "media 0.15 u / 1 s",
             "BigShake": "grande 0.5 u / 1 s", "HugeShake": "enorme 0.65 u / 1 s",
             "EnemyKillShake": "muerte 0.105 u / 0.5 s", "SmallRumble": "temblor 0.08 u (bucle)",
             "MedRumble": "temblor 0.15 u (bucle)", "BigRumble": "temblor 0.5 u (bucle)",
             "HugeRumble": "temblor 1.0 u (bucle)", "StopRumble": "fin temblor"}
VAR_TEMBLOR = {"RumblingSmall": "SmallRumble", "RumblingMed": "MedRumble", "RumblingBig": "BigRumble", "RumblingHuge": "HugeRumble"}
AUDIO = ("Audio", "SetAudioClip")
CREA = ("CreateObject", "SpawnObjectFromGlobalPool", "SpawnObject", "CreateObjectPool", "FlingObjectsFromGlobalPool", "SpawnRandomObjects")


def nombre_obj(v):
    if isinstance(v, str):
        return v.split(":", 1)[-1]
    if isinstance(v, dict):
        if v.get("v") and isinstance(v["v"], str):
            return v["v"].split(":", 1)[-1]
        if "var" in v:
            return "$" + str(v["var"])
    return str(v)


def clips_de(texto):
    return [c for c in re.findall(r"AudioClip:([^\"',\]]+)", texto)]


def analizar_estado(st, clips, hijos):
    info = {"estado": st["name"], "clips": [], "crea": [], "activa": [], "particulas": [], "sacudida": [],
            "sonidos": [], "bloqueo_heroe": [], "eventos": [], "velocidad": [], "invencible": None, "dano": []}
    cmap = {c["name"]: c for c in clips}
    for a in st["actions"]:
        if a.get("off"):
            continue
        t, p = a["t"], a["p"] or {}
        txt = json.dumps(p, ensure_ascii=False)
        if t.startswith("Tk2dPlayAnimation") or t == "Tk2dPlayFrame":
            cn = p.get("clipName")
            cn = cn if isinstance(cn, str) else nombre_obj(cn)
            c = cmap.get(cn)
            info["clips"].append({"clip": cn, "cuadros": c and c["frames"], "fps": c and c["fps"],
                                  "sprites": c and c["unique"], "dur": c and c["dur"],
                                  "bucle": c and c["wrap"] in (0, 1, 3, 5)})
        if t in CREA or (t.startswith("Spawn") and "gameObject" in p):
            info["crea"].append(nombre_obj(p.get("gameObject")))
        if t == "ActivateGameObject" and p.get("activate") is not False:
            n = nombre_obj(p.get("gameObject"))
            info["activa"].append(n)
            base = n.lstrip("$")
            if base in hijos and hijos[base].get("damage"):
                info["dano"].append(f"{base} (daño {hijos[base]['damage'][0]})")
        if t in ("PlayParticleEmitter", "SetParticleEmission", "PlayParticleEmitterInState") and p.get("emission", True) is not False:
            info["particulas"].append(nombre_obj(p.get("gameObject")))
        if t == "SendEventByName":
            ev = p.get("sendEvent")
            if isinstance(ev, str):
                if ev in SACUDIDAS:
                    info["sacudida"].append(ev)
                elif ev in ("ROAR ENTER", "ROAR EXIT", "END", "ROAR WAVE END") or re.search("ROAR|STUN|LOCK", ev):
                    info["eventos"].append(ev)
        if t == "SetFsmBool" and p.get("fsmName") == "CameraShake":
            var = p.get("variableName")
            if var in VAR_TEMBLOR and p.get("setValue") is True:
                info["sacudida"].append(VAR_TEMBLOR[var])
        if t == "SetFsmGameObject" and p.get("fsmName") == "Roar Lock":
            info["bloqueo_heroe"].append("fija Roar Object en la FSM Roar Lock del héroe")
        if t.startswith(AUDIO) or "AudioClip:" in txt and t.startswith("Audio"):
            info["sonidos"] += clips_de(txt)
        if t == "SetVelocity2d":
            x, y = p.get("x"), p.get("y")
            if isinstance(x, (int, float)) and isinstance(y, (int, float)) and (x or y):
                info["velocidad"].append([x, y])
        if t == "SetInvincible":
            info["invencible"] = p.get("Invincible")
        if t == "Wait" or t == "WaitRandom":
            pass
    if "ROAR ENTER" in info["eventos"]:
        info["bloqueo_heroe"].append("envía ROAR ENTER (el héroe queda bloqueado hasta ROAR EXIT)")
    for k in ("crea", "activa", "particulas", "sonidos", "sacudida", "eventos", "dano", "bloqueo_heroe"):
        info[k] = list(dict.fromkeys(x for x in info[k] if x))
    return info


def es_rugido(st):
    txt = json.dumps(st["actions"], ensure_ascii=False)
    fuerte = "ROAR ENTER" in txt or "Roar Wave Emitter" in txt or '"Roar Lock"' in txt
    nombre = bool(RE_RUGIDO.search(st["name"])) and not RE_FALSO.search(st["name"])
    return fuerte, nombre


def secuencias(fsm):
    est = {s["name"]: s for s in fsm["states"]}
    marc = {}
    for s in fsm["states"]:
        f, n = es_rugido(s)
        if f or n:
            marc[s["name"]] = f
    pred = {}
    for s in fsm["states"]:
        for ev, to in s["tr"]:
            pred.setdefault(to, []).append(s["name"])
    inicios = [n for n in marc if not any(p in marc for p in pred.get(n, []))] or list(marc)[:1]
    vistos, out = set(), []
    for ini in inicios:
        cad, cur = [], ini
        while cur and cur in est and cur not in vistos and len(cad) < 12:
            vistos.add(cur)
            cad.append(cur)
            sig = [to for ev, to in est[cur]["tr"] if ev in ("FINISHED", "WAIT", "END", "ANIM END", "NEXT")]
            sig = sig or [to for ev, to in est[cur]["tr"]] if len(est[cur]["tr"]) == 1 else sig
            nxt = sig[0] if sig else None
            # seguir si el siguiente tambien es rugido, o un "End/Recover/Cooldown" inmediato
            if nxt and (nxt in marc or re.search(r"end|recover|cooldown|finish", nxt, re.I) and len(cad) < 6 and any(m in cad for m in marc)):
                cur = nxt
            else:
                break
        if any(c in marc for c in cad):
            out.append({"cadena": cad, "fuerte": any(marc.get(c) for c in cad),
                        "entrada": sorted(set(p for p in pred.get(cad[0], []) if p not in cad))[:6],
                        "salida": [to for ev, to in est[cad[-1]]["tr"]][:6]})
    # quitar cadenas que son sub-cadenas de otras
    out = [o for o in out if not any(o is not p and set(o["cadena"]) < set(p["cadena"]) for p in out)]
    return out


def main():
    d = json.loads((AQUI / "censo-enemigos.json").read_text(encoding="utf-8"))
    res = []
    for t in d["tipos"]:
        clips = (t.get("anim") or {}).get("clips") or []
        hijos = t.get("hijos") or {}
        fsms = list((t.get("fsm_detalle") or {}).items()) + list((t.get("fsm_hijos") or {}).items())
        for fn, f in fsms:
            if not isinstance(f, dict) or "states" not in f:
                continue
            est = {s["name"]: s for s in f["states"]}
            for sq in secuencias(f):
                pasos, total, transc, ultimo = [], 0.0, 0.0, None
                for n in sq["cadena"]:
                    st = est[n]
                    v, como, clip, lo, hi, transc = duracion_estado(st, clips, ultimo, transc)
                    ultimo = clip or ultimo
                    a = analizar_estado(st, clips, hijos)
                    a.update({"dur": v, "como": como, "min": lo, "max": hi})
                    pasos.append(a)
                    if isinstance(v, (int, float)):
                        total += v
                res.append({"tipo": t["clave"], "nombre_comun": t.get("nombre_comun_conocimiento"), "hp": t["hp"],
                            "arquetipo": t["arquetipo"], "fsm": fn, "cadena": sq["cadena"], "fuerte": sq["fuerte"],
                            "entrada": sq["entrada"], "salida": sq["salida"], "total_s": round(total, 3), "pasos": pasos})
    (AQUI / "rugidos.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print("secuencias", len(res), "tipos", len({r["tipo"] for r in res}), "con bloqueo", len({r["tipo"] for r in res if r["fuerte"]}))


if __name__ == "__main__":
    main()
