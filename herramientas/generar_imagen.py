"""Genera imágenes con ComfyUI local (Flux.2 Klein 4B distilled) desde la línea de comandos.

Uso:
  python generar_imagen.py --prompt "texto" --salida ruta.png [--ancho 1344 --alto 768]
                           [--ref imagen1.png --ref imagen2.png] [--semilla 123] [--pasos 4]
                           [--inicial pose.png --fuerza 0.7]

- Sin --ref: texto a imagen.
- Con --ref: edición / generación guiada por una o varias imágenes de referencia
  (en el prompt se puede citar "image 1", "image 2"...).
- Con --inicial: imagen a imagen. Parte de esa imagen (redimensionada a --ancho x --alto) en vez de ruido y
  solo repinta una parte (--fuerza: 0 = no cambia nada, 1 = la ignora). Sirve para fijar una pose
  (silueta de maniquí) y que Klein la "vista" con la referencia del personaje.
Requiere ComfyUI arrancado (por defecto en http://127.0.0.1:8188).
"""
import argparse
import json
import random
import sys
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

SERVIDOR = "http://127.0.0.1:8188"
UNET = "flux-2-klein-4b.safetensors"
CLIP = "qwen_3_4b.safetensors"
VAE = "flux2-vae.safetensors"


def peticion(ruta, datos=None, cabeceras=None):
    req = urllib.request.Request(SERVIDOR + ruta, data=datos, headers=cabeceras or {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def subir_imagen(ruta: Path) -> str:
    limite = uuid.uuid4().hex
    cuerpo = (
        f"--{limite}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{ruta.name}\"\r\n"
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + ruta.read_bytes() + (
        f"\r\n--{limite}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{limite}--\r\n"
    ).encode()
    resp = json.loads(peticion("/upload/image", cuerpo, {"Content-Type": f"multipart/form-data; boundary={limite}"}))
    return resp["name"] if not resp.get("subfolder") else f"{resp['subfolder']}/{resp['name']}"


def construir_flujo(prompt, ancho, alto, semilla, pasos, refs, inicial=None, fuerza=1.0):
    g = {
        "unet": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
        "clip": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "flux2", "device": "default"}},
        "vae": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "pos": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["clip", 0], "text": prompt}},
        "neg": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["pos", 0]}},
    }
    pos, neg = ["pos", 0], ["neg", 0]
    for i, nombre in enumerate(refs):
        g[f"carga{i}"] = {"class_type": "LoadImage", "inputs": {"image": nombre}}
        g[f"escala{i}"] = {"class_type": "ImageScaleToTotalPixels",
                           "inputs": {"image": [f"carga{i}", 0], "upscale_method": "nearest-exact",
                                      "megapixels": 1.0, "resolution_steps": 1}}
        g[f"enc{i}"] = {"class_type": "VAEEncode", "inputs": {"pixels": [f"escala{i}", 0], "vae": ["vae", 0]}}
        g[f"refp{i}"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": pos, "latent": [f"enc{i}", 0]}}
        g[f"refn{i}"] = {"class_type": "ReferenceLatent", "inputs": {"conditioning": neg, "latent": [f"enc{i}", 0]}}
        pos, neg = [f"refp{i}", 0], [f"refn{i}", 0]
    g.update({
        "guia": {"class_type": "CFGGuider", "inputs": {"model": ["unet", 0], "positive": pos, "negative": neg, "cfg": 1.0}},
        "muestreador": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "ruido": {"class_type": "RandomNoise", "inputs": {"noise_seed": semilla}},
        "muestreo": {"class_type": "SamplerCustomAdvanced",
                     "inputs": {"noise": ["ruido", 0], "guider": ["guia", 0], "sampler": ["muestreador", 0],
                                "sigmas": ["sigmas", 0], "latent_image": ["latente", 0]}},
        "decod": {"class_type": "VAEDecode", "inputs": {"samples": ["muestreo", 0], "vae": ["vae", 0]}},
        "guardar": {"class_type": "SaveImage", "inputs": {"images": ["decod", 0], "filename_prefix": "claude"}},
    })
    if inicial is None:
        g["sigmas"] = {"class_type": "Flux2Scheduler", "inputs": {"steps": pasos, "width": ancho, "height": alto}}
        g["latente"] = {"class_type": "EmptyFlux2LatentImage", "inputs": {"width": ancho, "height": alto, "batch_size": 1}}
    else:
        # Programa de ruido completo de round(pasos / fuerza) pasos, del que solo se recorren los `pasos` últimos.
        total = max(pasos, round(pasos / fuerza))
        g["todas"] = {"class_type": "Flux2Scheduler", "inputs": {"steps": total, "width": ancho, "height": alto}}
        g["corte"] = {"class_type": "SplitSigmas", "inputs": {"sigmas": ["todas", 0], "step": total - pasos}}
        g["inicio"] = {"class_type": "LoadImage", "inputs": {"image": inicial}}
        g["inicio_escala"] = {"class_type": "ImageScale", "inputs": {"image": ["inicio", 0], "upscale_method": "lanczos",
                                                                    "width": ancho, "height": alto, "crop": "center"}}
        g["latente"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["inicio_escala", 0], "vae": ["vae", 0]}}
        g["muestreo"]["inputs"]["sigmas"] = ["corte", 1]
    return g


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--prompt", required=True)
    p.add_argument("--salida", required=True)
    p.add_argument("--ancho", type=int, default=1024)
    p.add_argument("--alto", type=int, default=1024)
    p.add_argument("--ref", action="append", default=[])
    p.add_argument("--semilla", type=int, default=None)
    p.add_argument("--pasos", type=int, default=4)
    p.add_argument("--inicial", default=None)
    p.add_argument("--fuerza", type=float, default=0.7)
    a = p.parse_args()
    if not 0 < a.fuerza <= 1:
        sys.exit("--fuerza debe estar entre 0 (sin cambios) y 1")

    semilla = a.semilla if a.semilla is not None else random.randint(0, 2**48)
    refs = [subir_imagen(Path(r)) for r in a.ref]
    inicial = subir_imagen(Path(a.inicial)) if a.inicial else None
    flujo = construir_flujo(a.prompt, a.ancho, a.alto, semilla, a.pasos, refs, inicial, a.fuerza)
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
        cola = json.loads(peticion("/queue"))
        en_cola = any(item[1] == pid for item in cola.get("queue_running", []) + cola.get("queue_pending", []))
        if not en_cola and pid not in json.loads(peticion(f"/history/{pid}")):
            sys.exit("ComfyUI dejó de procesar la petición sin resultado (revisa su registro: posible falta de memoria)")
        if time.time() - inicio > 900:
            sys.exit("Tiempo de espera agotado")
        time.sleep(1)
    img = imgs[0]
    datos = peticion("/view?" + urllib.parse.urlencode(
        {"filename": img["filename"], "subfolder": img["subfolder"], "type": img["type"]}))
    salida = Path(a.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_bytes(datos)
    print(json.dumps({"salida": str(salida), "semilla": semilla, "segundos": round(time.time() - inicio, 1)}))


if __name__ == "__main__":
    main()
