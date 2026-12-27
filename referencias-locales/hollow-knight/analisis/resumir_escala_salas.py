"""Resumen de tamaños de sala en pantallas (28,8 × 16,2 unidades visibles)."""
import json, statistics as st
from collections import defaultdict
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
ANCHO, ALTO = 28.8, 16.2
salas = json.loads((BASE / "analisis/escala-salas.json").read_text())
EXCLUIR = ("Cinematic", "Menu", "Pre_Menu", "Quit", "BetaEnd", "Knight_Pickup", "End_", "PermaDeath",
           "Opening_Sequence", "Prologue", "Intro_Cutscene", "Cutscene")
def area(n):
    if n.startswith("GG_"): return "GG (Panteón)"
    if n.startswith("Room_"): return "Room (interiores)"
    return n.split("_")[0]
filas = []
for n, s in salas.items():
    if "ancho" not in s or any(n.startswith(e) or e in n for e in EXCLUIR):
        continue
    filas.append({"escena": n, "area": area(n), "w": s["ancho"] / ANCHO, "h": s["alto"] / ALTO,
                  "ancho": s["ancho"], "alto": s["alto"]})
def resumen(fs):
    w = [f["w"] for f in fs]; h = [f["h"] for f in fs]; a = [f["w"] * f["h"] for f in fs]
    q = lambda xs, p: sorted(xs)[int(p * (len(xs) - 1))]
    return {"n": len(fs), "ancho_mediana": round(st.median(w), 2), "ancho_p25": round(q(w, .25), 2),
            "ancho_p75": round(q(w, .75), 2), "ancho_max": round(max(w), 2),
            "alto_mediana": round(st.median(h), 2), "alto_p75": round(q(h, .75), 2), "alto_max": round(max(h), 2),
            "area_mediana": round(st.median(a), 2),
            "una_pantalla": sum(1 for f in fs if f["w"] <= 1.05 and f["h"] <= 1.05),
            "horizontales": sum(1 for f in fs if f["w"] >= 1.5 * f["h"]),
            "verticales": sum(1 for f in fs if f["h"] >= 1.5 * f["w"])}
juego = [f for f in filas if not f["area"].startswith(("GG", "Room"))]
out = {"todas": resumen(filas), "exploracion": resumen(juego), "por_area": {}}
grupos = defaultdict(list)
for f in juego: grupos[f["area"]].append(f)
for a, fs in sorted(grupos.items(), key=lambda x: -len(x[1])):
    if len(fs) >= 5: out["por_area"][a] = resumen(fs)
out["sin_tilemap"] = [n for n, s in salas.items() if "ancho" not in s]
out["mayores"] = sorted(({"escena": f["escena"], "pantallas": f"{f['w']:.1f}×{f['h']:.1f}"} for f in juego),
                        key=lambda x: -eval(x["pantallas"].replace("×", "*")))[:8]
out["ejemplos"] = {n: f"{salas[n]['ancho']/ANCHO:.1f}×{salas[n]['alto']/ALTO:.1f}" for n in
                   ("Tutorial_01", "Town", "Crossroads_01", "Crossroads_04", "Fungus1_01", "Crossroads_ShamanTemple")
                   if n in salas and "ancho" in salas[n]}
(BASE / "analisis/escala-salas-resumen.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "sin_tilemap"}, indent=1, ensure_ascii=False))
print("sin tilemap:", len(out["sin_tilemap"]), out["sin_tilemap"][:15])
