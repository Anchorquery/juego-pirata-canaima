"""Quita el fondo de imágenes con BiRefNet (MIT, uso comercial permitido) en la GPU.

Uso (con el Python de ComfyUI, que ya tiene torch con CUDA):
  E:\\ComfyUI_windows_portable\\python_embeded\\python.exe herramientas\\quitar_fondo.py ENTRADA SALIDA [--silueta] [--umbral 0.5]

- ENTRADA: una imagen o una carpeta (procesa .png/.jpg/.webp en orden alfabético).
- SALIDA: archivo .png (si la entrada es una imagen) o carpeta.
- Sin --silueta: PNG RGBA con el color original y el fondo transparente.
- Con --silueta: PNG blanco con alfa binario (lo que usa el juego: Godot lo tiñe con `modulate`
  al color de tinta #0B0D1A). --umbral decide qué es figura (0-1).
- --tinta HEX (sin --silueta): pinta de ese color todo lo que no tiene color (negro, grises) y deja los acentos (fajín rojo,
  colgante turquesa). Para el juego: --tinta 0b0d1a.
- --suavizar R: redondea el contorno (desenfoque de radio R y umbral) para quitar los
  dientes de sierra que deja la IA en los bordes. 2-4 va bien a 1024 px.

El modelo (~450 MB) se descarga la primera vez de Hugging Face (ZhengPeng7/BiRefNet) en una
revisión fijada y queda en la caché de Hugging Face.
"""
import argparse
import json
import urllib.request
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageFilter
from torchvision import transforms
from transformers import AutoModelForImageSegmentation

MODELO = "ZhengPeng7/BiRefNet"
REVISION = "e2bf8e4460fc8fa32bba5ea4d94b3233d367b0e4"  # revisada el 2026-12-06
TAMANO = 1024
EXTENSIONES = {".png", ".jpg", ".jpeg", ".webp"}

preparar = transforms.Compose([
    transforms.Resize((TAMANO, TAMANO)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def liberar_comfyui() -> None:
    """Si ComfyUI está abierto, le pide que descargue sus modelos de la GPU (si no, BiRefNet se queda sin VRAM)."""
    try:
        req = urllib.request.Request("http://127.0.0.1:8188/free", json.dumps(
            {"unload_models": True, "free_memory": True}).encode(), {"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5).read()
    except OSError:
        pass


def cargar_modelo():
    liberar_comfyui()
    modelo = AutoModelForImageSegmentation.from_pretrained(MODELO, revision=REVISION, trust_remote_code=True)
    dispositivo = "cuda" if torch.cuda.is_available() else "cpu"
    modelo.to(dispositivo).eval()
    if dispositivo == "cuda":
        modelo.half()
    return modelo, dispositivo


@torch.no_grad()
def mascara(modelo, dispositivo, imagen: Image.Image) -> np.ndarray:
    x = preparar(imagen.convert("RGB")).unsqueeze(0).to(dispositivo)
    if dispositivo == "cuda":
        x = x.half()
    pred = modelo(x)[-1].sigmoid().float().cpu()[0, 0]
    m = transforms.functional.resize(pred.unsqueeze(0), [imagen.height, imagen.width])[0]
    return m.numpy()


def procesar(modelo, dispositivo, entrada: Path, salida: Path, silueta: bool, umbral: float,
             suavizar: float = 0, tinta: str | None = None) -> None:
    imagen = Image.open(entrada)
    m = mascara(modelo, dispositivo, imagen)
    if silueta or suavizar > 0:
        alfa = (m >= umbral).astype(np.uint8) * 255
        if suavizar > 0:
            borroso = Image.fromarray(alfa).filter(ImageFilter.GaussianBlur(suavizar))
            alfa = (np.asarray(borroso) >= 128).astype(np.uint8) * 255
    else:
        alfa = (m * 255).clip(0, 255).astype(np.uint8)
    if silueta:
        rgba = np.dstack([np.full_like(alfa, 255)] * 3 + [alfa])
    else:
        rgb = np.array(imagen.convert("RGB"))
        if tinta:
            # Todo lo que no es un acento de color (negro, grises del borde) pasa a ser tinta.
            mx, mn = rgb.max(axis=2).astype(float), rgb.min(axis=2).astype(float)
            gris = (mx - mn) / np.maximum(mx, 1) < 0.35
            rgb[gris] = [int(tinta[i:i + 2], 16) for i in (0, 2, 4)]
        rgba = np.dstack([rgb, alfa])
    salida.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(salida)
    print(f"{entrada.name} -> {salida}")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("entrada", type=Path)
    p.add_argument("salida", type=Path)
    p.add_argument("--silueta", action="store_true")
    p.add_argument("--umbral", type=float, default=0.5)
    p.add_argument("--suavizar", type=float, default=0)
    p.add_argument("--tinta", default=None, help="color HEX (sin #) para todo lo que no es un acento de color")
    a = p.parse_args()

    modelo, dispositivo = cargar_modelo()
    if a.entrada.is_dir():
        archivos = sorted(f for f in a.entrada.iterdir() if f.suffix.lower() in EXTENSIONES)
        for f in archivos:
            procesar(modelo, dispositivo, f, a.salida / (f.stem + ".png"), a.silueta, a.umbral, a.suavizar, a.tinta)
    else:
        procesar(modelo, dispositivo, a.entrada, a.salida, a.silueta, a.umbral, a.suavizar, a.tinta)


if __name__ == "__main__":
    main()
