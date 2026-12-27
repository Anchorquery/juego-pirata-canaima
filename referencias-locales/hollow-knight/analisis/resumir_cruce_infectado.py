"""Resumen de cruce-infectado.json: qué añade y qué quita la infección en el Cruce."""
import json, re
from collections import Counter
from pathlib import Path
B = Path(__file__).resolve().parent
d = json.loads((B / "cruce-infectado.json").read_text(encoding="utf-8"))
def base(n): return re.sub(r"[\s_]*\(\d+\)$|\d+$", "", n).strip().lower()
r = {"aparece": Counter(), "desaparece": Counter()}
nombres = {"aparece": Counter(), "desaparece": Counter()}
enem = {"aparece": Counter(), "desaparece": Counter()}
salas = {"con_cambios": 0, "musica": 0, "total_cruce": 0, "sin_cambios": []}
por_sala = []
for esc, v in d.items():
    if not esc.startswith("Crossroads") or esc.endswith(("preload", "boss", "defeated")): continue
    salas["total_cruce"] += 1
    if v["escena"] and v["escena"].get("musica_infectada"): salas["musica"] += 1
    ap = sum(f["descendientes"] for f in v["cambios"] if f["modo"] == "aparece")
    de = sum(f["descendientes"] for f in v["cambios"] if f["modo"] == "desaparece")
    if ap or de: salas["con_cambios"] += 1
    else: salas["sin_cambios"].append(esc)
    por_sala.append({"sala": esc, "aparece": ap, "desaparece": de,
                     "enemigos_aparecen": sum(len(f["enemigos"]) for f in v["cambios"] if f["modo"] == "aparece"),
                     "enemigos_desaparecen": sum(len(f["enemigos"]) for f in v["cambios"] if f["modo"] == "desaparece")})
    for f in v["cambios"]:
        if f["modo"] not in r: continue
        for k in ("descendientes", "sprites", "mallas", "particulas", "audio", "colisiones", "danio"): r[f["modo"]][k] += f[k]
        r[f["modo"]]["enemigos"] += len(f["enemigos"])
        for n, c in f["nombres"]: nombres[f["modo"]][base(n)] += c
        for e in f["enemigos"]: enem[f["modo"]][base(e)] += 1
out = {"salas": salas, "totales": {k: dict(v) for k, v in r.items()},
       "nombres_frecuentes": {k: v.most_common(40) for k, v in nombres.items()},
       "enemigos": {k: v.most_common() for k, v in enem.items()}, "por_sala": por_sala}
(B / "cruce-infectado-resumen.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("salas", "totales", "enemigos")}, ensure_ascii=False))
print("APARECE:", out["nombres_frecuentes"]["aparece"])
print("DESAPARECE:", out["nombres_frecuentes"]["desaparece"][:25])
