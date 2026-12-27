"""Figura: cómo cuenta Hollow Knight su historia (canales, personajes, temas)."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
B = Path(__file__).resolve().parent
d = json.loads((B / "historia-analisis.json").read_text(encoding="utf-8"))
C1, TXT, TXT2, GRID = "#257de0", "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "text.color": TXT, "axes.edgecolor": GRID,
                     "axes.labelcolor": TXT2, "xtick.color": TXT2, "ytick.color": TXT})
fig, axs = plt.subplots(1, 3, figsize=(16, 6.2), dpi=130, gridspec_kw={"wspace": 0.75})
def barras(ax, etiquetas, valores, titulo, fmt, xlabel):
    y = range(len(etiquetas))[::-1]
    ax.barh(list(y), valores, color=C1, height=0.7)
    for yy, v in zip(y, valores): ax.text(v + max(valores) * 0.01, yy, fmt(v), va="center", fontsize=8.5)
    ax.set_yticks(list(y)); ax.set_yticklabels(etiquetas)
    ax.set_title(titulo, loc="left", fontsize=11, fontweight="bold"); ax.set_xlabel(xlabel)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True); ax.set_xlim(0, max(valores) * 1.18)
can = d["canales"]
nombres = {"Diálogo": "Diálogo (juego base)", "Diálogo (contenido añadido)": "Diálogo (expansiones)",
           "Diario del cazador (notas)": "Diario: notas del cazador", "Aguijón onírico (pensamientos)": "Pensamientos (aguijón onírico)",
           "Objetos y amuletos": "Objetos y amuletos", "Diario del cazador (descripción)": "Diario: descripciones",
           "Tablillas y textos escritos": "Tablillas e inscripciones", "Diario del cazador (nombres)": "Diario: nombres", "Inspección": "Inspección"}
ks = [k for k in can if k != "Inspección"]
barras(axs[0], [f"{nombres[k]}\n(mediana {can[k]['mediana_palabras']:g} pal./fragmento)" for k in ks],
       [can[k]["porcentaje"] for k in ks], f"Por dónde llega el texto ({d['palabras_totales_narrativas']:,} palabras)".replace(",", "."),
       lambda v: f"{v:.0f} %".replace(".", ","), "% de las palabras narrativas (inglés original)")
EXCL = {"CP2", "CP3"}
NOM = {"Zote": "Zote", "Elderbug": "Bichoviejo", "Relic Dealer": "Lemm (reliquias)", "Cornifer": "Cornifer",
       "Dream Witch": "La Vidente", "Quirrel": "Quirrel", "Stag": "El Ciervo", "Sly": "Sly", "Jiji": "Jiji",
       "Shaman": "Chamán caracol", "Charm Slug": "Salubra", "Nailsmith": "Herrero", "XUN": "Xun (flor)",
       "SHEO": "Sheo", "CLOTH": "Cloth", "QUEEN": "Dama Blanca", "BRETTA": "Bretta", "Hornet": "Hornet"}
per = [(q, n) for q, n in d["personajes_por_palabras"] if q not in EXCL][:14]
barras(axs[1], [NOM.get(q, q.title()) for q, _ in per], [n for _, n in per], "Quién habla (juego base)",
       lambda v: f"{v:,}".replace(",", "."), "palabras")
t = list(d["temas_total"].items())
barras(axs[2], [k for k, _ in t], [v for _, v in t], "De qué se habla", lambda v: str(v),
       "apariciones de palabras clave (familias, inglés)")
fig.text(0.125, 0.99, "Hollow Knight: cómo está repartida su historia", fontsize=13, fontweight="bold", va="bottom")
fig.text(0.125, -0.02, "Fuente: hojas de texto de la copia local 1.5.12459 (descifradas). Recuento propio; no se reproduce texto del juego.",
         fontsize=8, color=TXT2)
fig.savefig(B / "graficos/historia-hollow-knight.png", bbox_inches="tight", facecolor="white")
print("ok")
