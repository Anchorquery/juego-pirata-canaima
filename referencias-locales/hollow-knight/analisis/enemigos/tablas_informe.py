"""Genera tablas Markdown a partir de censo-enemigos.json (material para el informe del repo)."""
import json
import sys
import statistics
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
d = json.loads((AQUI / "censo-enemigos.json").read_text(encoding="utf-8"))
tipos = d["tipos"]
out = []


def fmt(v):
    return "—" if v is None else (f"{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v))


def stats(vals):
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    return {"n": len(vals), "mediana": round(statistics.median(vals), 3),
            "min": round(min(vals), 3), "max": round(max(vals), 3)}


def sfmt(s):
    if not s:
        return "—"
    return f"{s['mediana']:.2f} ({s['min']:.2f}–{s['max']:.2f}; n={s['n']})"


ORDEN = ["caminante", "embestida", "saltador", "volador_perseguidor", "volador_dispara", "torreta",
         "escudo", "enterrado", "invocador", "kamikaze", "pesado", "minijefe", "jefe",
         "fauna", "fauna/no hostil", "otro", "varios"]

# ---------------- tabla de tipos
out.append("## Tabla de tipos\n")
out.append("| Tipo (nombre normalizado) | Diario | Vida | Arquetipo | Fuente | Estados FSM | Ataques detectados | Escenas |")
out.append("|---|---|---:|---|---|---:|---|---:|")
for t in sorted(tipos, key=lambda t: (ORDEN.index(t["arquetipo"]) if t["arquetipo"] in ORDEN else 99,
                                     -(t["hp"] or 0), t["clave"])):
    nat = sorted({a["ataque"] for a in t["ataques"]})
    nest = sum(v for v in t["fsms"].values() if v)
    out.append(f"| {t['clave']} | {t['journal'] or '—'} | {fmt(t['hp'])} | {t['arquetipo']} | "
               f"{'C' if t['fuente_arquetipo'] == 'conocimiento' else 'M'} | {nest} | "
               f"{', '.join(nat[:5]) + (' …' if len(nat) > 5 else '') or '—'} | "
               f"{len(t['escenas']) or ('prefab' if t['prefabs'] else 0)} |")

# ---------------- resumen por arquetipo
out.append("\n## Resumen por arquetipo (tiempos MEDIDOS, segundos)\n")
out.append("| Arquetipo | Tipos | Vida mediana | Ataques con tiempo | Aviso | Activo | Recuperación |")
out.append("|---|---:|---:|---:|---|---|---|")
por_arq = defaultdict(list)
for t in tipos:
    por_arq[t["arquetipo"]].append(t)
resumen = {}
for arq in sorted(por_arq, key=lambda a: ORDEN.index(a) if a in ORDEN else 99):
    ts = por_arq[arq]
    av, ac, re_ = [], [], []
    for t in ts:
        for a in t["ataques"]:
            av.append(a["aviso_s"])
            ac.append(a["activo_s"])
            re_.append(a["recuperacion_s"])
    hp = stats([t["hp"] for t in ts if t["hp"] is not None and t["hp"] < 5000])
    resumen[arq] = {"tipos": len(ts), "aviso": stats(av), "activo": stats(ac), "recuperacion": stats(re_)}
    out.append(f"| {arq} | {len(ts)} | {fmt(hp['mediana']) if hp else '—'} | "
               f"{sum(1 for x in av if x is not None)} | {sfmt(stats(av))} | {sfmt(stats(ac))} | {sfmt(stats(re_))} |")

# ---------------- bloqueo
out.append("\n## Bloqueo / escudo\n")
out.append("| Tipo | Vida | Estados con SetInvincible direccional | Estados con nombre de bloqueo |")
out.append("|---|---:|---|---|")
for t in sorted(tipos, key=lambda t: t["clave"]):
    dirs = [f"{b['estado']} (dir {b['direccion'] if not isinstance(b['direccion'], dict) else b['direccion'].get('var', b['direccion'])})"
            for b in t["bloqueos"] if b["direccional"]]
    nombres = t["rasgos"]["estados_bloqueo"]
    if dirs or nombres:
        out.append(f"| {t['clave']} | {fmt(t['hp'])} | {'; '.join(sorted(set(dirs)))[:300] or '—'} | "
                   f"{', '.join(nombres)[:300] or '—'} |")

# ---------------- enfado
out.append("\n## Rugido / provocación / enfado\n")
out.append("| Tipo | Vida | Arquetipo | Estados | Duraciones medidas |")
out.append("|---|---:|---|---|---|")
for t in sorted(tipos, key=lambda t: t["clave"]):
    est = t["rasgos"]["estados_enfado"]
    if not est:
        continue
    durs = []
    for nm, f in list(t["fsm_detalle"].items()) + list(t["fsm_hijos"].items()):
        for s in f["states"]:
            if s["name"] in est:
                from agregar_censo import duracion_estado
                v, como, clip, lo, hi, _ = duracion_estado(s, t["anim"]["clips"])
                if v is not None and v > 0:
                    durs.append(f"{s['name']}={v:.2f}s({como})")
    out.append(f"| {t['clave']} | {fmt(t['hp'])} | {t['arquetipo']} | {', '.join(est)[:250]} | "
               f"{', '.join(durs)[:300] or '—'} |")

# ---------------- ataques por tipo (pesados y escudos)
out.append("\n## Ataques de pesados, escudos y minijefes\n")
out.append("| Tipo | Vida | Ataque | Aviso | Activo | Recuperación | Señales de aviso |")
out.append("|---|---:|---|---:|---:|---:|---|")
for t in sorted(tipos, key=lambda t: t["clave"]):
    if t["arquetipo"] not in ("pesado", "escudo", "minijefe"):
        continue
    for a in t["ataques"]:
        sen = ", ".join(k for k in a["senales_aviso"] if not k.endswith(":?"))
        out.append(f"| {t['clave']} | {fmt(t['hp'])} | {a['ataque']} | {fmt(a['aviso_s'])} | "
                   f"{fmt(a['activo_s'])} | {fmt(a['recuperacion_s'])} | {sen[:200]} |")

(AQUI / "tablas-informe.md").write_text("\n".join(out), encoding="utf-8")
(AQUI / "resumen-arquetipos.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False), encoding="utf-8")
print("ok", len(tipos))
