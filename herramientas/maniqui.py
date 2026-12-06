"""Dibuja las poses clave de un ciclo de animación con un maniquí del pirata en silueta.

El maniquí (sombrero de tres picos, pelo, abrigo largo, fajín, sable y botas) fija la pose y la
proporción; luego `animar_poses.py` se lo pasa a Flux.2 Klein en modo imagen a imagen para que lo
"vista" como el personaje. Ver docs/animacion.md.

Uso:
  python herramientas\\maniqui.py correr SALIDA_CARPETA [--tira tira.png]

Ciclos disponibles: los de CICLOS (por ahora `correr`). Para añadir uno, define sus fotogramas con los
mismos campos: ángulos de pierna (muslo, flexión de rodilla), subida/bajada de la cadera, inclinación
del torso y fase del faldón. Ángulos en grados desde la vertical; + = hacia delante (derecha).
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

W, H = 768, 1024
TINTA = (11, 13, 26)
ROJO = (179, 32, 42)
MUSLO, ESPINILLA, BRAZO, ANTEBRAZO, TORSO = 172, 178, 125, 115, 232

# Ciclo de correr clásico en 8 dibujos: contacto, bajada, paso, impulso (pierna cercana) y lo mismo
# con la pierna lejana. En silueta el dibujo f y el f+4 se ven casi iguales.
CORRER = {
    "pierna": [(32, 12), (15, 45), (-8, 35), (-38, 12), (-42, 65), (-12, 115), (22, 110), (45, 55)],
    "altura": [0, -22, -6, 18, 0, -22, -6, 18],
    "inclinacion": [14] * 8,
    "faldon": [0, 1, 2, 3, 0, 1, 2, 3],
    "brazo": 0.9,  # cuánto balancean los brazos respecto a las piernas
}
CICLOS = {"correr": CORRER}


def punto(o, ang, largo):
    r = math.radians(ang)
    return (o[0] + largo * math.sin(r), o[1] + largo * math.cos(r))


def miembro(d, pts, ancho, color=TINTA):
    for p, q in zip(pts, pts[1:]):
        d.line([p, q], fill=color, width=ancho)
    for p in pts:
        d.ellipse([p[0] - ancho / 2, p[1] - ancho / 2, p[0] + ancho / 2, p[1] + ancho / 2], fill=color)


def pierna(d, cadera, muslo, rodilla):
    r = punto(cadera, muslo, MUSLO)
    t = punto(r, muslo - rodilla, ESPINILLA)
    caña = punto(t, muslo - rodilla, -75)
    pie = punto(t, muslo - rodilla + 90, 72)
    miembro(d, [cadera, r, t], 68)
    miembro(d, [caña, t], 84)
    miembro(d, [t, pie], 56)


def brazo(d, hombro, angulo):
    c = punto(hombro, angulo, BRAZO)
    mano = punto(c, angulo + 85, ANTEBRAZO)
    miembro(d, [hombro, c, mano], 54)
    d.ellipse([mano[0] - 30, mano[1] - 30, mano[0] + 30, mano[1] + 30], fill=TINTA)


def abrigo(d, cadera, hombro, fase):
    """Abrigo largo: cubre el torso y cae en dos faldones que ondean hacia atrás."""
    cx, cy = cadera
    ola = [(0, 0), (-30, 25), (-55, 5), (-25, -25)][fase]
    # Faldón trasero, largo hasta la pantorrilla, con la punta ondeando.
    d.polygon([
        (hombro[0] - 70, hombro[1] + 30), (cx - 70, cy - 30),
        (cx - 150 + ola[0] * 0.5, cy + 120), (cx - 250 + ola[0], cy + 230 + ola[1]),
        (cx - 185 + ola[0], cy + 215 + ola[1] * 0.6), (cx - 110, cy + 250),
        (cx - 20, cy + 175), (cx + 45, cy + 60), (cx + 70, cy - 30), (hombro[0] + 65, hombro[1] + 40),
    ], fill=TINTA)
    # Solapas y cuello alto.
    d.polygon([(hombro[0] - 60, hombro[1] + 20), (hombro[0] - 30, hombro[1] - 55), (hombro[0] + 40, hombro[1] - 50),
               (hombro[0] + 70, hombro[1] + 30)], fill=TINTA)


def sable(d, cadera):
    """Sable curvo envainado colgando del fajín hacia atrás."""
    cx, cy = cadera
    puño = (cx + 35, cy - 45)
    pts = [puño]
    for i in range(1, 9):
        t = i / 8
        pts.append((puño[0] - 230 * t - 25 * math.sin(t * math.pi), puño[1] + 95 * t - 40 * t * t))
    miembro(d, pts, 20)
    d.line([(puño[0] - 5, puño[1] - 28), (puño[0] + 10, puño[1] + 28)], fill=TINTA, width=16)  # guarda
    miembro(d, [puño, (puño[0] + 38, puño[1] - 18)], 18)  # empuñadura


def cabeza(d, hombro):
    c = (hombro[0] + 35, hombro[1] - 88)
    d.ellipse([c[0] - 58, c[1] - 66, c[0] + 58, c[1] + 66], fill=TINTA)
    miembro(d, [hombro, c], 60)  # cuello
    # Pelo despeinado por detrás.
    d.polygon([(c[0] - 50, c[1] - 25), (c[0] - 115, c[1] + 25), (c[0] - 60, c[1] + 22), (c[0] - 95, c[1] + 70),
               (c[0] - 45, c[1] + 48), (c[0] - 55, c[1] + 95), (c[0] - 10, c[1] + 50)], fill=TINTA)
    # Sombrero de tres picos: ala con un pico delante y otro detrás levantados, copa en medio.
    a = c[1] - 48
    d.polygon([
        (c[0] - 150, a - 55),  # pico trasero, levantado
        (c[0] - 95, a + 5), (c[0] - 20, a + 22), (c[0] + 70, a + 18),
        (c[0] + 135, a - 15),  # pico delantero
        (c[0] + 80, a - 30), (c[0] + 55, a - 85),  # lado delantero de la copa
        (c[0] + 5, a - 125),  # pico de arriba
        (c[0] - 45, a - 80), (c[0] - 95, a - 45),
    ], fill=TINTA)


def dibujar(ciclo: dict, f: int) -> Image.Image:
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    n = len(ciclo["pierna"])
    cadera = (W / 2 + 10, 545 - ciclo["altura"][f])
    inc = math.radians(ciclo["inclinacion"][f])
    hombro = (cadera[0] + TORSO * math.sin(inc), cadera[1] - TORSO * math.cos(inc))
    capas = {}
    for lado, k in (("lejos", (f + n // 2) % n), ("cerca", f)):
        muslo, rodilla = ciclo["pierna"][k]
        capas[lado] = (muslo, rodilla, -muslo * ciclo["brazo"])
    # Orden de dibujo: miembros lejanos, abrigo y cuerpo, sable, miembros cercanos.
    pierna(d, cadera, *capas["lejos"][:2])
    brazo(d, hombro, capas["lejos"][2])
    miembro(d, [cadera, hombro], 150)
    abrigo(d, cadera, hombro, ciclo["faldon"][f])
    cabeza(d, hombro)
    pierna(d, cadera, *capas["cerca"][:2])
    sable(d, cadera)
    d.line([(cadera[0] - 75, cadera[1] - 40), (cadera[0] + 78, cadera[1] - 22)], fill=ROJO, width=32)  # fajín
    brazo(d, hombro, capas["cerca"][2])
    return img


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("ciclo", choices=sorted(CICLOS))
    p.add_argument("salida", type=Path)
    p.add_argument("--tira", type=Path, default=None, help="PNG con todas las poses en fila, para revisarlas")
    a = p.parse_args()
    ciclo = CICLOS[a.ciclo]
    a.salida.mkdir(parents=True, exist_ok=True)
    imgs = [dibujar(ciclo, f) for f in range(len(ciclo["pierna"]))]
    for f, img in enumerate(imgs):
        img.save(a.salida / f"pose{f:02d}.png")
    if a.tira:
        tira = Image.new("RGB", (W // 4 * len(imgs), H // 4), "white")
        for f, img in enumerate(imgs):
            tira.paste(img.resize((W // 4, H // 4)), (f * W // 4, 0))
        tira.save(a.tira)
    print(f"{len(imgs)} poses en {a.salida}")


if __name__ == "__main__":
    main()
