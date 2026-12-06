"""Convierte las poses de un maniquí en una animación del personaje y monta la hoja de sprites.

Encadena: Flux.2 Klein imagen a imagen (cada pose + la referencia del personaje) → recorte con BiRefNet
y contorno suavizado → hoja de sprites + GIF de vista previa. Ver docs/animacion.md.

Por defecto la hoja sale en color de tinta #0B0D1A con los acentos (fajín rojo) y se usa tal cual en
Godot. Con --silueta sale blanca + alfa, para teñirla con `modulate`.

Uso (con el Python de ComfyUI y ComfyUI arrancado):
  python herramientas\\animar_poses.py --poses arte\\fuentes\\anim\\correr-poses --nombre correr
         [--ref arte\\fuentes\\pirata-referencia.png] [--fuerza 0.55] [--pasos 8] [--semilla 1]
         [--accion running] [--prompt "..."] [--fps 12] [--alto 256] [--hoja arte\\juego\\pirata\\correr.png]

Deja los intermedios en arte/fuentes/anim/<nombre>-klein y <nombre>-silueta (no se suben a Git), la hoja
en --hoja (por defecto arte/fuentes/anim/<nombre>-hoja.png) y el GIF en capturas/<nombre>.gif.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

HERRAMIENTAS = Path(__file__).resolve().parent
ANIM = Path("arte/fuentes/anim")
PROMPT = ("A black silhouette of the pirate from image 1 {accion}, side view facing right, full body: "
          "tricorn hat with three sharp corners, messy hair, long coat with tails flowing behind, red sash, "
          "curved cutlass in its scabbard at the hip, boots. Solid pure black flat silhouette shapes only, "
          "no shading, no gradients, crisp clean edges, on a plain pure flat white background, no text.")


def ejecutar(script: str, *args: str) -> None:
    r = subprocess.run([sys.executable, "-I", str(HERRAMIENTAS / script), *args])
    if r.returncode:
        sys.exit(f"{script} falló (código {r.returncode})")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--poses", type=Path, required=True)
    p.add_argument("--nombre", required=True)
    p.add_argument("--ref", default="arte/fuentes/pirata-referencia.png")
    p.add_argument("--accion", default="running", help="qué hace, en inglés: running, jumping, slashing...")
    p.add_argument("--prompt", default=None, help="sustituye al prompt por defecto")
    p.add_argument("--fuerza", default="0.55")
    p.add_argument("--pasos", default="8")
    p.add_argument("--semilla", default="1")
    p.add_argument("--suavizar", default="3")
    p.add_argument("--fps", default="12")
    p.add_argument("--alto", default="256")
    p.add_argument("--hoja", default=None)
    p.add_argument("--silueta", action="store_true", help="hoja blanca + alfa en vez de tinta con acentos")
    p.add_argument("--solo-montar", action="store_true",
                   help="no regenera con Klein: rehace el recorte y la hoja a partir de <nombre>-klein")
    a = p.parse_args()

    poses = sorted(a.poses.glob("*.png"))
    if not poses:
        sys.exit(f"No hay poses PNG en {a.poses}")
    klein, silueta = ANIM / f"{a.nombre}-klein", ANIM / f"{a.nombre}-silueta"
    for carpeta in (klein, silueta):  # que no se mezclen fotogramas de una pasada anterior
        if not a.solo_montar or carpeta == silueta:
            shutil.rmtree(carpeta, ignore_errors=True)
    for i, pose in enumerate([] if a.solo_montar else poses):
        ejecutar("generar_imagen.py", "--prompt", a.prompt or PROMPT.format(accion=a.accion), "--ref", a.ref, "--inicial", str(pose),
                 "--fuerza", a.fuerza, "--pasos", a.pasos, "--semilla", a.semilla,
                 "--ancho", "768", "--alto", "1024", "--salida", str(klein / f"f{i:03d}.png"))
    modo = ["--silueta"] if a.silueta else ["--tinta", "0b0d1a"]
    ejecutar("quitar_fondo.py", str(klein), str(silueta), *modo, "--suavizar", a.suavizar)
    hoja = a.hoja or str(ANIM / f"{a.nombre}-hoja.png")
    ejecutar("hoja_sprites.py", str(silueta), hoja, "--cada", "1", "--alto", a.alto,
             "--gif", f"capturas/{a.nombre}.gif", "--fps", a.fps)


if __name__ == "__main__":
    main()
