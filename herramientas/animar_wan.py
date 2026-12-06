"""Anima una imagen con Wan 2.2 TI2V 5B (Apache 2.0) en ComfyUI local y guarda los fotogramas en PNG.

Sirve como **referencia de movimiento** para dibujar la animación a mano (no como animación final):
el vídeo de IA sale blando y el contorno tiembla. Ver docs/animacion.md.

Uso (ComfyUI arrancado):
  python herramientas\\animar_wan.py --imagen pose.png --prompt "the pirate runs to the right..." --salida carpeta
         [--ancho 704 --alto 704 --fotogramas 49 --pasos 20 --semilla 1]

- --fotogramas: múltiplo de 4 más 1 (25, 49, 73...). Wan genera a 24 fps: 49 = 2 s.
- Para siluetas: imagen de entrada en negro sobre blanco y en el prompt "solid black silhouette on a plain white
  background, side view, the camera does not move".
"""
import argparse
import json
import random
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generar_imagen import peticion, subir_imagen  # noqa: E402

UNET = "wan2.2_ti2v_5B_fp16.safetensors"
CLIP = "umt5_xxl_fp8_e4m3fn_scaled.safetensors"
VAE = "wan2.2_vae.safetensors"
NEGATIVO = ("blurry, low quality, distorted body, extra limbs, morphing, flickering, camera movement, zoom, "
            "background details, text, watermark, colors, shading, gradients")


def construir_flujo(prompt, imagen, ancho, alto, fotogramas, pasos, semilla):
    return {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "wan", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": prompt}},
        "neg": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": NEGATIVO}},
        "carga": {"class_type": "LoadImage", "inputs": {"image": imagen}},
        "latente": {"class_type": "Wan22ImageToVideoLatent",
                    "inputs": {"vae": ["vae", 0], "width": ancho, "height": alto, "length": fotogramas,
                               "batch_size": 1, "start_image": ["carga", 0]}},
        "desplaz": {"class_type": "ModelSamplingSD3", "inputs": {"model": ["unet", 0], "shift": 8.0}},
        "muestreo": {"class_type": "KSampler",
                     "inputs": {"model": ["desplaz", 0], "seed": semilla, "steps": pasos, "cfg": 5.0,
                                "sampler_name": "uni_pc", "scheduler": "simple", "positive": ["pos", 0],
                                "negative": ["neg", 0], "latent_image": ["latente", 0], "denoise": 1.0}},
        "decod": {"class_type": "VAEDecode", "inputs": {"samples": ["muestreo", 0], "vae": ["vae", 0]}},
        "guardar": {"class_type": "SaveImage", "inputs": {"images": ["decod", 0], "filename_prefix": "wan"}},
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--imagen", required=True)
    p.add_argument("--prompt", required=True)
    p.add_argument("--salida", required=True)
    p.add_argument("--ancho", type=int, default=704)
    p.add_argument("--alto", type=int, default=704)
    p.add_argument("--fotogramas", type=int, default=49)
    p.add_argument("--pasos", type=int, default=20)
    p.add_argument("--semilla", type=int, default=None)
    a = p.parse_args()
    if (a.fotogramas - 1) % 4:
        sys.exit("--fotogramas debe ser múltiplo de 4 más 1 (25, 49, 73...)")

    semilla = a.semilla if a.semilla is not None else random.randint(0, 2**48)
    flujo = construir_flujo(a.prompt, subir_imagen(Path(a.imagen)), a.ancho, a.alto, a.fotogramas, a.pasos, semilla)
    resp = json.loads(peticion("/prompt", json.dumps({"prompt": flujo, "client_id": "claude"}).encode(),
                               {"Content-Type": "application/json"}))
    if resp.get("node_errors"):
        sys.exit(f"Error en el flujo: {resp['node_errors']}")
    pid = resp["prompt_id"]
    inicio = time.time()
    while True:
        hist = json.loads(peticion(f"/history/{pid}"))
        if pid in hist:
            estado = hist[pid].get("status", {})
            if estado.get("status_str") == "error":
                sys.exit(f"ComfyUI falló: {json.dumps(estado.get('messages'), ensure_ascii=False)[:2000]}")
            imgs = hist[pid]["outputs"]["guardar"]["images"]
            break
        if time.time() - inicio > 3600:
            sys.exit("Tiempo de espera agotado")
        time.sleep(2)

    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    for i, img in enumerate(imgs):
        datos = peticion("/view?" + urllib.parse.urlencode(
            {"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]}))
        (salida / f"f{i:03d}.png").write_bytes(datos)
    print(json.dumps({"salida": str(salida), "fotogramas": len(imgs), "semilla": semilla,
                      "segundos": round(time.time() - inicio, 1)}))


if __name__ == "__main__":
    main()
