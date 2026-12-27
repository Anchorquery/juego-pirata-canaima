"""Genera las tablas de la seccion de rugidos (seccion-rugidos.md) a partir de rugidos.json y censo-enemigos.json."""
import json
import re
import statistics as st
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from agregar_censo import duracion_estado  # noqa: E402
from rugidos import analizar_estado  # noqa: E402

RE_PRESENTA = re.compile(r"intro|music|wake|look|title|start land|catch|bow|hollow idle|gg\?", re.I)
r = json.loads((AQUI / "rugidos.json").read_text(encoding="utf-8"))
d = json.loads((AQUI / "censo-enemigos.json").read_text(encoding="utf-8"))
T = {t["clave"]: t for t in d["tipos"]}


def nom(tipo):
    c = T[tipo].get("nombre_comun_conocimiento")
    return f"{c} (`{tipo}`)" if c and c != tipo else f"`{tipo}`"


def fmt(x):
    return "—" if x is None else (f"{x:.2f}".rstrip("0").rstrip(".") if isinstance(x, float) else str(x))


def clip_txt(p):
    return "; ".join(f"{c['clip']} {c['cuadros']}c/{fmt(c['fps'])}fps/{c['sprites']}spr" for c in p["clips"] if c["cuadros"]) or "—"


L = []
# --- tabla A: rugidos con onda
L.append("| Enemigo | Vida | Momento | Secuencia (s) | Clip del rugido (cuadros/fps/sprites) | Sonido | Sacudida | Bloquea al héroe | Otros efectos |")
L.append("|---|---:|---|---|---|---|---|---|---|")
pres, comb = [], []
for s in sorted(r, key=lambda s: -s["hp"]):
    pr = [p for p in s["pasos"] if "Roar Wave Emitter" in p["crea"]]
    if not pr:
        continue
    p = pr[0]
    momento = "presentación" if RE_PRESENTA.search(" ".join(s["entrada"])) else "combate / fase"
    if isinstance(p["dur"], (int, float)) and p["dur"] > 0:
        (pres if momento == "presentación" else comb).append(p["dur"])
    seq = " → ".join(f"{q['estado']} {fmt(q['dur'])}" + ("ᵂ" if q["como"].startswith("Wait") else "") for q in s["pasos"])
    sac = ", ".join(dict.fromkeys(x for q in s["pasos"] for x in q["sacudida"])) or "MedRumble (del emisor)"
    if "MedRumble" not in sac and "del emisor" not in sac:
        sac += " + MedRumble (emisor)"
    bloq = "sí (ROAR ENTER)" if any("ROAR ENTER" in q["eventos"] for q in s["pasos"]) else ("parcial (fija Roar Object)" if any(q["bloqueo_heroe"] for q in s["pasos"]) else "no")
    otros = sorted(set(x for q in s["pasos"] for x in q["crea"] + q["particulas"] + q["activa"] if x not in ("Roar Wave Emitter",) and "Area Title" not in x))
    dano = sorted(set(x for q in s["pasos"] for x in q["dano"]))
    if dano:
        otros.append("DAÑO: " + ", ".join(dano))
    snd = ", ".join(dict.fromkeys(x for q in s["pasos"] for x in q["sonidos"]))
    L.append(f"| {nom(s['tipo'])} | {s['hp']} | {momento} | {seq} | {clip_txt(p)} | {snd or '—'} | {sac} | {bloq} | {', '.join(otros)[:120] or '—'} |")
L.append("")
L.append(f"ᵂ = duración fijada por una acción `Wait`; sin marca = duración del clip o instantáneo. "
         f"Estado que crea la onda: presentación mediana {fmt(st.median(pres))} s (rango {fmt(min(pres))}–{fmt(max(pres))}, n={len(pres)}); "
         f"en combate o cambio de fase mediana {fmt(st.median(comb))} s (rango {fmt(min(comb))}–{fmt(max(comb))}, n={len(comb)}).")
L.append("")
A = "\n".join(L)

# --- tabla B: provocaciones y rugidos sin onda
EXTRA = [("Hornet Boss", ["Flourish"]), ("Hive Knight", ["Bee Roar Antic", "Roar", "Roar Recover", "Roar Cooldown"]),
         ("Hollow Shade", ["Scream Antic", "Scream", "Scream Recover"]), ("Hornet Nosk", ["Acid Roar Antic", "Summon Roar"]),
         ("Fat Fluke", ["Roar"]), ("Grub Mimic", ["Scream"]), ("False Knight", ["Rage Begin", "Rage", "Rage Slam", "Rage End"]),
         ("Radiance", ["Rage1 Antic", "Rage1 Start", "Rage Comb", "Stun1 Roar"]), ("Royal Gaurd", ["Wake"]), ("Moss Knight", ["Wake"]),
         ("Zombie Guard", ["Wake", "Startle"])]
L = ["| Enemigo | Estados (s) | Clips (cuadros/fps/sprites) | Sonido | Sacudida | Objetos / partículas | Daño durante el estado |", "|---|---|---|---|---|---|---|"]
for k, names in EXTRA:
    t = T[k]
    clips = t["anim"]["clips"]
    pasos = []
    for fn, f in t["fsm_detalle"].items():
        est = {s["name"]: s for s in f["states"]}
        for n in names:
            if n in est:
                v = duracion_estado(est[n], clips)
                p = analizar_estado(est[n], clips, t.get("hijos") or {})
                p["dur"], p["como"] = v[0], v[1]
                pasos.append(p)
    if not pasos:
        continue
    seq = " → ".join(f"{q['estado']} {fmt(q['dur'])}" + ("ᵂ" if str(q["como"]).startswith("Wait") else "") for q in pasos)
    cl = "; ".join(dict.fromkeys(clip_txt(q) for q in pasos if clip_txt(q) != "—"))
    snd = ", ".join(dict.fromkeys(x for q in pasos for x in q["sonidos"]))
    sac = ", ".join(dict.fromkeys(x for q in pasos for x in q["sacudida"]))
    obj = ", ".join(sorted(set(x for q in pasos for x in q["crea"] + q["particulas"] + q["activa"] if "Area Title" not in x)))
    dano = ", ".join(sorted(set(x for q in pasos for x in q["dano"])))
    L.append(f"| {nom(k)} | {seq} | {cl or '—'} | {snd or '—'} | {sac or '—'} | {obj[:110] or '—'} | {dano or 'no medido'} |")
B = "\n".join(L)

# --- tabla C: sobresalto al detectar
L = ["| Enemigo | Estado | Duración (s) | Clip (cuadros/fps/sprites) | Sonido |", "|---|---|---:|---|---|"]
dur = []
for t in sorted(d["tipos"], key=lambda t: t["clave"]):
    if t["arquetipo"] in ("jefe", "minijefe"):
        continue
    clips = (t.get("anim") or {}).get("clips") or []
    for fn, f in t["fsm_detalle"].items():
        for s in f["states"]:
            if re.fullmatch(r"(startle|wake)", s["name"], re.I):
                v = duracion_estado(s, clips)
                p = analizar_estado(s, clips, t.get("hijos") or {})
                if not p["clips"] or not isinstance(v[0], (int, float)) or v[0] <= 0:
                    continue
                dur.append(v[0])
                L.append(f"| {nom(t['clave'])} | {s['name']} | {fmt(v[0])} | {clip_txt(p)} | {', '.join(p['sonidos'][:2]) or '—'} |")
L.append("")
L.append(f"Mediana {fmt(st.median(dur))} s (rango {fmt(min(dur))}–{fmt(max(dur))}, n={len(dur)}).")
C = "\n".join(L)

(AQUI / "seccion-rugidos.md").write_text("## A\n\n" + A + "\n## B\n\n" + B + "\n\n## C\n\n" + C + "\n", encoding="utf-8")
print("ok", len(pres), len(comb), len(dur))
