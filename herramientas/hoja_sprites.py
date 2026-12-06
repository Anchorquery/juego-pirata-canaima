"""Monta una hoja de sprites (y opcionalmente un GIF de vista previa) a partir de una carpeta de fotogramas PNG.

Uso:
  python herramientas\\hoja_sprites.py CARPETA SALIDA.png [--cada 2] [--desde 0] [--hasta N] [--columnas 8]
         [--alto 256] [--gif vista.gif --fps 12]

- --cada: se queda con 1 de cada N fotogramas (Wan genera a 24 fps; --cada 2 = 12 fps, el ritmo de una
  animación dibujada a mano).
- Todos los fotogramas se recortan al mismo rectángulo (la unión de lo que no es transparente), para que
  el personaje no "salte" entre fotogramas, y se escalan a --alto píxeles.
- Imprime el tamaño de cada celda: es lo que se pone en Godot (SpriteFrames → "Añadir desde hoja", o
  `hframes`/`vframes` de Sprite2D).
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("carpeta", type=Path)
    p.add_argument("salida", type=Path)
    p.add_argument("--cada", type=int, default=2)
    p.add_argument("--desde", type=int, default=0)
    p.add_argument("--hasta", type=int, default=None)
    p.add_argument("--columnas", type=int, default=8)
    p.add_argument("--alto", type=int, default=256)
    p.add_argument("--gif", type=Path, default=None)
    p.add_argument("--fps", type=int, default=12)
    a = p.parse_args()

    archivos = sorted(a.carpeta.glob("*.png"))[a.desde:a.hasta:a.cada]
    if not archivos:
        raise SystemExit(f"No hay PNG en {a.carpeta}")
    fotos = [Image.open(f).convert("RGBA") for f in archivos]

    caja = None
    for f in fotos:
        c = f.getchannel("A").getbbox()
        if c:
            caja = c if caja is None else (min(caja[0], c[0]), min(caja[1], c[1]), max(caja[2], c[2]), max(caja[3], c[3]))
    if caja is None:
        raise SystemExit("Todos los fotogramas son transparentes (¿pasaste antes quitar_fondo.py?)")

    escala = a.alto / (caja[3] - caja[1])
    ancho = max(1, round((caja[2] - caja[0]) * escala))
    celdas = [f.crop(caja).resize((ancho, a.alto), Image.LANCZOS) for f in fotos]

    columnas = min(a.columnas, len(celdas))
    filas = math.ceil(len(celdas) / columnas)
    hoja = Image.new("RGBA", (ancho * columnas, a.alto * filas), (0, 0, 0, 0))
    for i, c in enumerate(celdas):
        hoja.paste(c, ((i % columnas) * ancho, (i // columnas) * a.alto))
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    hoja.save(a.salida)

    if a.gif:
        fondo = []
        # Silueta blanca (Godot la tiñe): se previsualiza en tinta. Con color: tal cual.
        blanca = all(c.convert("RGB").getextrema() == ((255, 255), (255, 255), (255, 255)) for c in celdas)
        for c in celdas:
            lienzo = Image.new("RGBA", c.size, (255, 255, 255, 255))
            if blanca:
                tinta = Image.new("RGBA", c.size, (11, 13, 26, 255))
                lienzo.paste(tinta, (0, 0), c.getchannel("A"))
            else:
                lienzo.alpha_composite(c)
            fondo.append(lienzo.convert("RGB").quantize(colors=64))
        fondo[0].save(a.gif, save_all=True, append_images=fondo[1:], duration=round(1000 / a.fps), loop=0)

    print(json.dumps({"hoja": str(a.salida), "fotogramas": len(celdas), "celda": [ancho, a.alto],
                      "columnas": columnas, "filas": filas}))


if __name__ == "__main__":
    main()
