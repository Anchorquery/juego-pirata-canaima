"""Figura de escala: pantallas a escala (Hollow Knight y demos) y tamaño de salas."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch

BASE = Path(__file__).resolve().parent.parent
A = BASE / "analisis"
salto = json.loads((A / "escala-salto.json").read_text())
salas = json.loads((A / "escala-salas.json").read_text())
HK, CA = "#257de0", "#f47230"
TXT, TXT2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": TXT,
                     "axes.edgecolor": GRID, "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT2})

# (nombre, color, ancho pantalla, alto pantalla, alto dibujo, ancho colisión, salto, velocidad)
casos = [
    ("Hollow Knight", HK, 28.8, 16.2, 2.03, 0.5, salto["knight_completo"]["altura"], 8.3),
    ("Quebrada pintada", CA, 2508, 1411, 185, 48, salto["pirata_completo"]["altura"], 470),
    ("Mapa largo (demo)", CA, 3097, 1742, 185, 48, salto["pirata_completo"]["altura"], 470),
]
fig = plt.figure(figsize=(13, 7.2), dpi=130)
gs = fig.add_gridspec(2, 3, height_ratios=[1, 0.9], hspace=0.08, wspace=0.12)
for i, (nombre, color, w, h, alto, ancho, sal, vel) in enumerate(casos):
    ax = fig.add_subplot(gs[0, i])
    s = 1 / h  # todo en «altos de pantalla»
    ax.add_patch(Rectangle((0, 0), w * s, 1, fill=False, ec=TXT2, lw=1, clip_on=False))
    x0, suelo = 0.18 * w * s, 0.12
    ax.plot([0, w * s], [suelo, suelo], color=GRID, lw=1)
    ax.add_patch(Rectangle((x0, suelo), ancho * s, alto * s, color=color, lw=0))
    ax.plot([x0 - 0.05, x0 + 0.35], [suelo + (alto + sal) * s] * 2, color=color, lw=2, ls=(0, (4, 3)))
    ax.annotate("", xy=(x0 + ancho * s / 2, suelo + sal * s + alto * s * 0.98),
                xytext=(x0 + ancho * s / 2, suelo + alto * s),
                arrowprops=dict(arrowstyle="->", color=TXT2, lw=1))
    ax.text(x0 + 0.38, suelo + (alto + sal) * s, f"cima del salto: {sal / alto:.1f} alturas", va="center",
            fontsize=9, color=TXT)
    ax.add_patch(FancyArrowPatch((x0, suelo - 0.05), (x0 + vel * s, suelo - 0.05), arrowstyle="->",
                                 color=TXT2, lw=1.2, mutation_scale=10))
    ax.text(x0, suelo - 0.17, f"1 s corriendo = {vel * s / (w * s):.0%} del ancho", fontsize=9, va="top")
    ax.text(x0 + ancho * s + 0.03, suelo + alto * s / 2, f"{alto / h:.1%}\ndel alto", fontsize=9, va="center")
    ax.set_title(nombre, loc="left", fontsize=11, color=TXT, fontweight="bold")
    ax.set_xlim(-0.02, 1.85); ax.set_ylim(-0.38, 1.05); ax.set_aspect("equal"); ax.axis("off")
fig.text(0.125, 0.93, "Escala en pantalla: personaje, salto y carrera (pantallas 16:9 a la misma altura)",
         fontsize=13, fontweight="bold")

EXCL = ("GG_", "Room_", "Cinematic", "Menu", "Pre_Menu", "Quit", "BetaEnd", "Knight_Pickup", "End_")
ws = [v["ancho"] / 28.8 for k, v in salas.items() if "ancho" in v and not k.startswith(EXCL)]
hs = [v["alto"] / 16.2 for k, v in salas.items() if "ancho" in v and not k.startswith(EXCL)]
for j, (datos, eje, nuestras) in enumerate([(ws, "ancho", [(1.0, "quebrada"), (4.34, "mapa largo")]),
                                            (hs, "alto", [(1.0, "quebrada"), (1.38, "mapa largo")])]):
    ax = fig.add_subplot(gs[1, j * 1 + (0 if j == 0 else 0)] if j == 0 else gs[1, 1])
    bins = [x * 0.5 for x in range(0, 27)]
    ax.hist(datos, bins=bins, color=HK, rwidth=0.88)
    for v, etiqueta in nuestras:
        ax.axvline(v, color=CA, lw=2)
        ax.text(v + 0.12, ax.get_ylim()[1] * (0.97 if etiqueta == "quebrada" else 0.86), etiqueta, color=TXT, fontsize=9, va="top", bbox=dict(fc="white", ec="none", pad=1))
    import statistics; med = statistics.median(datos)
    ax.set_title(f"Salas de HK por {eje} (mediana {med:.1f} pantallas)", loc="left", fontsize=10.5)
    ax.set_xlabel(f"{eje} de la sala / {eje} de pantalla"); ax.set_ylabel("salas" if j == 0 else "")
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
    for lado in ("top", "right"): ax.spines[lado].set_visible(False)
    ax.set_xlim(0, 13)
ax = fig.add_subplot(gs[1, 2]); ax.axis("off")
ax.text(0, 0.95, "Leyenda", fontweight="bold", fontsize=10.5, va="top")
ax.add_patch(Rectangle((0, 0.72), 0.07, 0.07, color=HK)); ax.text(0.1, 0.755, "Hollow Knight (Knight, 350 salas)", va="center")
ax.add_patch(Rectangle((0, 0.58), 0.07, 0.07, color=CA)); ax.text(0.1, 0.615, "Canaima (pirata, demos)", va="center")
ax.text(0, 0.45, "Ninguna sala de Hollow Knight es menor que\nuna pantalla en ancho ni en alto; la quebrada\nmide exactamente una pantalla.",
        va="top", fontsize=9, color=TXT2)
ax.text(0, 0.12, "Fuente: copia local 1.5.12459 (tk2dTileMap,\nHeroController, cámara a z = −38,1, FOV 24°).",
        va="top", fontsize=8, color=TXT2)
(A / "graficos").mkdir(exist_ok=True)
fig.savefig(A / "graficos/escala-hollow-knight.png", bbox_inches="tight", facecolor="white")
print("ok")
