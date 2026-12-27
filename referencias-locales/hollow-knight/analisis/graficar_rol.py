"""Figura del sistema de rol: muescas, golpes para matar por aguijón y escalada de precios."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
B = Path(__file__).resolve().parent
r = json.loads((B / "rol-resumen.json").read_text(encoding="utf-8"))
C1, C2, C3, C4 = "#257de0", "#f47230", "#00b894", "#f2a600"
TXT, TXT2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TXT, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})
fig, axs = plt.subplots(1, 3, figsize=(15, 5), dpi=130, gridspec_kw={"wspace": 0.32})
def limpiar(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)

ax = axs[0]
dist = {int(k): v for k, v in r["distribucion_muescas"].items()}
xs = list(range(1, 6)); ys = [dist.get(x, 0) for x in xs]
ax.bar(xs, ys, color=C1, width=0.7)
for x, y in zip(xs, ys): ax.text(x, y + 0.3, str(y), ha="center", fontsize=9)
ax.set_xticks(xs); ax.set_ylim(0, 22); ax.set_xlabel("muescas que cuesta (el de 5 baja a 0 al completarlo)"); ax.set_ylabel("amuletos")
ax.set_title("40 amuletos por coste en muescas", loc="left", fontsize=11, fontweight="bold")
ax.text(0.98, 0.97, f"Suma de costes: {r['muescas_totales_amuletos'] + 5} muescas\nMuescas del jugador: 3 → 11\n"
        "Pasarse de muescas: daño recibido ×2", transform=ax.transAxes, ha="right", va="top", fontsize=9, color=TXT2)
limpiar(ax)

ax = axs[1]
niveles = ["5", "9", "13", "17", "21"]; etiquetas = ["5\ninicial", "9\n250", "13\n800", "17\n2000", "21\n4000"]
g = r["golpes_para_matar"]
uno = [g[n]["un_golpe"] * 100 for n in niveles]; tres = [g[n]["hasta_3"] * 100 for n in niveles]
x = range(len(niveles)); w = 0.38
ax.bar([i - w / 2 - 0.01 for i in x], uno, w, color=C1, label="de 1 golpe")
ax.bar([i + w / 2 + 0.01 for i in x], tres, w, color=C2, label="en 3 golpes o menos")
for i in x:
    ax.text(i - w / 2, uno[i] + 1.5, f"{uno[i]:.0f}", ha="center", fontsize=8.5)
    ax.text(i + w / 2, tres[i] + 1.5, f"{tres[i]:.0f}", ha="center", fontsize=8.5)
ax.set_xticks(list(x)); ax.set_xticklabels(etiquetas)
ax.set_xlabel("daño del aguijón / precio de la mejora (geo)"); ax.set_ylabel("% de enemigos (1479 en el mundo)")
ax.set_ylim(0, 105); ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_title("Enemigos que caen según el aguijón", loc="left", fontsize=11, fontweight="bold")
limpiar(ax)

ax = axs[2]
p = r["precios_por_categoria"]
series = [("Mejoras de aguijón", "Mejoras de aguijón", ["NAIL_UPGRADE_1", "NAIL_UPGRADE_2", "NAIL_UPGRADE_3", "NAIL_UPGRADE_4"], C1),
          ("Fragmentos de vasija", "Fragmentos de vasija (Sly)", ["SOULPIECE_SLY_1", "SOULPIECE_SLY_2", "SOULPIECE_SLY_3", "SOULPIECE_SLY_4"], C2),
          ("Fragmentos de máscara", "Fragmentos de máscara (Sly)", ["HEARTPIECE_SLY_1", "HEARTPIECE_SLY_2", "HEARTPIECE_SLY_3", "HEARTPIECE_SLY_4"], C3),
          ("Muescas", "Muescas (Salubra)", ["NOTCH_SALUBRA_1", "NOTCH_SALUBRA_2", "NOTCH_SALUBRA_3", "NOTCH_SALUBRA_4"], C4)]
for cat, etiqueta, claves, color in series:
    ys = [p[cat]["items"][k] for k in claves]
    ax.plot([1, 2, 3, 4], ys, color=color, lw=2, marker="o", ms=6, mec="white", mew=1.5, label=etiqueta)
    ax.text(4.08, ys[-1], f"{ys[-1]}", va="center", fontsize=8.5)
ax.set_xticks([1, 2, 3, 4]); ax.set_xticklabels(["1.ª", "2.ª", "3.ª", "4.ª"]); ax.set_xlim(0.8, 4.5)
ax.set_xlabel("compra"); ax.set_ylabel("precio (geo)")
ax.legend(frameon=False, loc="upper left", fontsize=9)
ax.set_title("Precios que suben con cada compra", loc="left", fontsize=11, fontweight="bold")
limpiar(ax)
fig.text(0.125, 0.995, "Hollow Knight: rol sin niveles (amuletos, aguijón y economía)", fontsize=13, fontweight="bold", va="bottom")
fig.text(0.125, -0.04, "Fuente: copia local 1.5.12459 — PlayerData, HealthManager de las 501 escenas (sin Panteón, sueños ni Palacio Blanco) "
         "y hoja de precios descifrada.", fontsize=8, color=TXT2)
(B / "graficos").mkdir(exist_ok=True)
fig.savefig(B / "graficos/rol-hollow-knight.png", bbox_inches="tight", facecolor="white")
print("ok")
