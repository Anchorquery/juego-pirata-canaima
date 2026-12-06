"""Convierte el arte generado (arte/fuentes) en texturas listas para Godot (arte/juego).

- Siluetas negras sobre blanco -> PNG blanco con alfa (Godot las tiñe con `modulate`).
- Pirata sin brazos ni piernas -> RGBA recortado y partido en torso + faldón.
- Escribe arte/juego/meta.json con medidas útiles (altura del borde superior del suelo, etc.).

Uso: python procesar_prueba.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FUENTES = RAIZ / "arte" / "fuentes"
JUEGO = RAIZ / "arte" / "juego"
JUEGO.mkdir(parents=True, exist_ok=True)


def cargar(nombre):
    return np.asarray(Image.open(FUENTES / f"{nombre}.png").convert("RGB")).astype(np.float32)


def alfa_silueta(rgb, claro=232.0, oscuro=70.0):
    lum = rgb.mean(axis=2)
    return np.clip((claro - lum) / (claro - oscuro), 0.0, 1.0)


def guardar_silueta(nombre, recortar=False):
    a = alfa_silueta(cargar(nombre))
    if recortar:
        filas = np.where(a.max(axis=1) > 0.5)[0]
        cols = np.where(a.max(axis=0) > 0.5)[0]
        a = a[max(filas[0] - 4, 0):filas[-1] + 5, max(cols[0] - 4, 0):cols[-1] + 5]
    img = np.zeros(a.shape + (4,), np.uint8)
    img[..., :3] = 255
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(JUEGO / f"{nombre}.png")
    return a


def borde_superior(a, desde=0.2, hasta=0.8):
    """Mediana de la primera fila opaca en la franja central de columnas."""
    h, w = a.shape
    cols = range(int(w * desde), int(w * hasta))
    tops = []
    for c in cols:
        f = np.where(a[:, c] > 0.5)[0]
        if len(f):
            tops.append(f[0])
    return float(np.median(tops)) if tops else 0.0


def procesar_pirata():
    rgb = cargar("pirata-torso")
    minc = rgb.min(axis=2)
    a = np.clip((245.0 - minc) / 70.0, 0.0, 1.0)
    # quitar el halo blanco: des-premultiplicar sobre fondo blanco
    seguro = np.maximum(a, 1e-3)[..., None]
    col = np.clip((rgb - (1.0 - a[..., None]) * 255.0) / seguro, 0, 255)
    # bordes semitransparentes: forzar tinta (evita el halo claro punteado),
    # salvo los acentos de color (faja roja y turquesa)
    acento = (rgb.max(axis=2) - rgb.min(axis=2)) > 60
    borde = (a < 0.97) & ~acento
    col[borde] = (11, 13, 26)
    filas = np.where(a.max(axis=1) > 0.5)[0]
    cols = np.where(a.max(axis=0) > 0.5)[0]
    y0, y1 = max(filas[0] - 4, 0), filas[-1] + 5
    x0, x1 = max(cols[0] - 4, 0), cols[-1] + 5
    img = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    img[..., :3] = col[y0:y1, x0:x1].astype(np.uint8)
    img[..., 3] = (a[y0:y1, x0:x1] * 255).astype(np.uint8)

    # cintura: fila con más píxeles rojos (la faja)
    rojo = (rgb[..., 0] > 120) & (rgb[..., 1] < 90) & (rgb[..., 2] < 90)
    conteo = rojo[y0:y1, x0:x1].sum(axis=1)
    cintura = int(np.argmax(conteo))
    corte = cintura + 18
    solape = 22
    Image.fromarray(img[:corte + solape], "RGBA").save(JUEGO / "pirata-torso.png")
    Image.fromarray(img[corte - solape:], "RGBA").save(JUEGO / "pirata-faldon.png")

    # colgante: centro de los píxeles turquesa brillantes
    turq = (rgb[..., 1] > 160) & (rgb[..., 2] > 150) & (rgb[..., 0] < 150)
    ty, tx = np.where(turq[y0:y1, x0:x1])
    # columnas ocupadas a la altura de los hombros (para colocar los brazos)
    fila_hombro = int(len(img) * 0.30)
    ocup = np.where(img[fila_hombro, :, 3] > 128)[0]
    return {
        "alto": int(y1 - y0), "ancho": int(x1 - x0),
        "corte_faldon": int(corte - solape), "cintura": int(cintura),
        "colgante": [float(tx.mean()), float(ty.mean())] if len(tx) else None,
        "hombro_y": fila_hombro, "hombro_x": [int(ocup[0]), int(ocup[-1])],
    }


def main():
    meta = {}
    for n in ("capa-palmas", "hierba-frente"):
        guardar_silueta(n)
    a = guardar_silueta("suelo")
    meta["suelo_borde"] = borde_superior(a)
    meta["suelo_tam"] = list(a.shape[::-1])
    a = guardar_silueta("plataforma", recortar=True)
    meta["plataforma_borde"] = borde_superior(a, 0.3, 0.7)
    meta["plataforma_tam"] = list(a.shape[::-1])
    a = guardar_silueta("totem", recortar=True)
    meta["totem_tam"] = list(a.shape[::-1])
    for n in ("fondo-sano", "fondo-corrompido"):
        Image.open(FUENTES / f"{n}.png").convert("RGB").save(JUEGO / f"{n}.png")
    meta["pirata"] = procesar_pirata()
    (JUEGO / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
