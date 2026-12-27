"""Figura: qué cambia cuando se infecta el Cruce Olvidado."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
B = Path(__file__).resolve().parent
d = json.loads((B / "cruce-infectado-resumen.json").read_text(encoding="utf-8"))
SANO, INF, TXT, TXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": TXT, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT})
fig, axs = plt.subplots(1, 3, figsize=(16, 6), dpi=130, gridspec_kw={"wspace": 0.55, "width_ratios": [1.15, 1.1, 0.8]})
def limpiar(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
a = dict(d["nombres_frecuentes"]["aparece"]); q = dict(d["nombres_frecuentes"]["desaparece"])
filas = [("Manchas pequeñas animadas (decorado)", a["infected_small_blob_"], INF),
         ("Manchas grandes que revientan al golpearlas", a["infected_large_blob_"], INF),
         ("Siluetas de manchas en el fondo", a["infected_large_blob_sil"], INF),
         ("Enredaderas (rompibles + siluetas)", a["infected_vine_"] + a["infected_vine_03 sil"], INF),
         ("Charcos y goteos", a["infected_floor_goop_"] + a["drip anim"] + a["infected_orange_drip_"], INF),
         ("Sistemas de partículas añadidos", d["totales"]["aparece"]["particulas"], INF),
         ("Enjambres de bichos y luciérnagas que se van", q["fg_swarm_"] + q["bg_swarm_"] + q.get("glow_bug_swarm", 0) + q.get("glow_bug_swarm_fg", 0), SANO)]
ax = axs[0]; y = list(range(len(filas)))[::-1]
ax.barh(y, [f[1] for f in filas], color=[f[2] for f in filas], height=0.68)
for yy, f in zip(y, filas): ax.text(f[1] + 15, yy, f"{f[1]:,}".replace(",", "."), va="center", fontsize=8.5)
ax.set_yticks(y); ax.set_yticklabels([f[0] for f in filas]); ax.set_xlim(0, 1400); limpiar(ax)
ax.set_xlabel("objetos en las 43 salas del Cruce")
ax.set_title("La infección es una capa encima", loc="left", fontsize=11, fontweight="bold")
NOM = {"angry buzzer": "mosca furiosa", "bursting zombie": "cáscara que revienta", "spitting zombie": "cáscara escupidora",
       "bursting bouncer": "globo que revienta", "spitter": "escupidor", "hatcher": "incubadora",
       "fly": "mosca pequeña", "buzzer": "mosca zumbadora", "zombie runner": "cáscara corredora", "zombie leaper": "cáscara saltadora",
       "zombie barger": "cáscara embestidora", "crawler": "reptador", "zombie guard": "cáscara guardia"}
en = [(NOM[n], c, INF) for n, c in d["enemigos"]["aparece"]][::-1] + [(NOM[n], -c, SANO) for n, c in d["enemigos"]["desaparece"]]
ax = axs[1]; y = list(range(len(en)))[::-1]
ax.barh(y, [e[1] for e in en], color=[e[2] for e in en], height=0.68)
for yy, e in zip(y, en): ax.text(e[1] + (0.5 if e[1] > 0 else -0.5), yy, str(abs(e[1])), va="center", ha="left" if e[1] > 0 else "right", fontsize=8.5)
ax.set_yticks(y); ax.set_yticklabels([e[0] for e in en]); ax.axvline(0, color=TXT2, lw=0.8); limpiar(ax); ax.set_xlim(-14, 25)
ax.set_xticks([-10, -5, 0, 5, 10, 15, 20]); ax.set_xticklabels(["10", "5", "0", "5", "10", "15", "20"])
ax.set_xlabel("enemigos: ← se van (sanos)   ·   llegan (infectados) →")
t = d["totales"]
ax.set_title(f"Enemigos: {t['desaparece']['enemigos']} se van, {t['aparece']['enemigos']} llegan", loc="left", fontsize=11, fontweight="bold")
ax = axs[2]; ax.set_xlim(0, 2); ax.set_ylim(0, 3.6); ax.axis("off")
ax.set_title("Luz de la sala (mismo ajuste en 23 salas)", loc="left", fontsize=11, fontweight="bold")
muestras = [("Luz ambiente", "#6D95BD", "#F7C7A1", "intensidad 0,7 → 0,8"), ("Luz del héroe", "#FFFFFF", "#FFCE85", ""), ("Saturación", None, None, "0,7 → 0,7 (no cambia)")]
for i, (nom, c1, c2, nota) in enumerate(muestras):
    yb = 2.8 - i * 1.25
    ax.text(0, yb + 0.62, nom, fontsize=9.5, fontweight="bold")
    if c1:
        for x, c, et in ((0, c1, "sana"), (1, c2, "infectada")):
            ax.add_patch(Rectangle((x, yb), 0.92, 0.45, facecolor=c, edgecolor="#999999", lw=0.6))
            ax.text(x + 0.46, yb - 0.13, f"{et} {c}", ha="center", fontsize=8, color=TXT2)
    if nota: ax.text(0, yb + (0.3 if not c1 else -0.36), nota, fontsize=8.5, color=TXT2)
fig.text(0.125, 1.0, "Hollow Knight: qué cambia cuando se infecta el Cruce Olvidado", fontsize=13, fontweight="bold", va="bottom")
fig.text(0.125, 0.955, "Naranja: lo que aparece con la infección · azul: lo que desaparece. Además cambia la música en 31 de 43 salas.", fontsize=9, color=TXT2, va="bottom")
fig.text(0.125, -0.03, "Fuente: escenas Crossroads_* de la copia local 1.5.12459 (objetos que dependen de PlayerData.crossroadsInfected). Recuento propio.", fontsize=8, color=TXT2)
fig.savefig(B / "graficos/cruce-infectado.png", bbox_inches="tight", facecolor="white")
print("ok")
