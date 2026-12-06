# Flujo de animación con IA local

Cómo pasar de una pose a una animación del juego (correr, saltar, atacar...) con herramientas locales y de **uso comercial permitido**. Todo corre en la RTX 3060 (12 GB) a través de ComfyUI (`E:\ComfyUI_windows_portable`).

> El vídeo de IA **no es la animación final**: sale blando, el contorno tiembla y a veces cambian las proporciones. Úsalo como **referencia de movimiento** (rotoscopia): eliges los fotogramas buenos, los limpias en Krita y ajustas el ritmo. Una animación tipo *Hollow Knight* va a 10–12 fps con poses claras y anticipación, no a 24 fps interpolados.

## Piezas

| Paso | Herramienta | Licencia | Dónde |
|---|---|---|---|
| 1. Pose inicial | Flux.2 Klein 4B | Apache 2.0 | `herramientas/generar_imagen.py` |
| 2. Movimiento | Wan 2.2 TI2V 5B | Apache 2.0 | `herramientas/animar_wan.py` |
| 3. Recorte | BiRefNet | MIT | `herramientas/quitar_fondo.py` |
| 4. Limpieza | Krita | GPL (el programa; el arte es nuestro) | a mano |
| 5. Hoja de sprites | Pillow | — | `herramientas/hoja_sprites.py` |
| 6. En el juego | `AnimatedSprite2D` + `SpriteFrames` | — | Godot |

Modelos de Wan (en `E:\ComfyUI_windows_portable\ComfyUI\models\`, repositorio `Comfy-Org/Wan_2.2_ComfyUI_Repackaged`, verificados con SHA256):
- `diffusion_models/wan2.2_ti2v_5B_fp16.safetensors` (10 GB)
- `text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors` (6,7 GB)
- `vae/wan2.2_vae.safetensors` (1,4 GB)

BiRefNet (`ZhengPeng7/BiRefNet`, ~450 MB) se descarga solo la primera vez en la caché de Hugging Face, en una revisión fijada dentro del script.

**No usar** (licencia no comercial o dudosa): Wan 2.2 A14B con LoRAs de terceros sin revisar, HunyuanVideo, RMBG-2.0, FLUX.2-dev, Klein 9B.

## Paso a paso

Todos los comandos con el Python de ComfyUI (`E:\ComfyUI_windows_portable\python_embeded\python.exe`, abreviado `py`). ComfyUI debe estar arrancado con `E:\ComfyUI_windows_portable\iniciar_comfyui_claude.bat`.

1. **Pose** en silueta negra sobre blanco, de perfil, cuerpo entero, con margen alrededor:
   ```
   py herramientas\generar_imagen.py --prompt "... side view, full body ... Solid pure black flat silhouette shapes only, no shading, no gradients, crisp clean edges, on a plain pure flat white background, no text." --salida arte\fuentes\pirata-pose-correr.png --ancho 1024 --alto 1024
   ```
2. **Movimiento** (49 fotogramas = 2 s a 24 fps; tarda varios minutos en la 3060):
   ```
   py herramientas\animar_wan.py --imagen arte\fuentes\pirata-pose-correr.png --salida arte\fuentes\anim\correr-wan --prompt "The black silhouette of a pirate runs in place to the right in a fast loop, legs and arms swinging, coat flapping. Side view, the camera does not move. Solid black silhouette on a plain white background."
   ```
   - Pide movimientos **en el sitio** ("in place", "the camera does not move"): así el ciclo no se sale del cuadro.
   - Prueba 2–4 semillas y quédate con la mejor; anota la semilla que imprime.
3. **Recorte** a blanco + alfa (lo que usa el juego):
   ```
   py herramientas\quitar_fondo.py arte\fuentes\anim\correr-wan arte\fuentes\anim\correr-silueta --silueta
   ```
4. **Elegir y limpiar** en Krita: borra los fotogramas rotos, arregla manos y pies, comprueba que el último enlaza con el primero si es un ciclo.
5. **Hoja de sprites** + GIF para revisarla:
   ```
   py herramientas\hoja_sprites.py arte\fuentes\anim\correr-silueta arte\juego\pirata\correr.png --cada 2 --alto 256 --gif capturas\correr.gif --fps 12
   ```
   Imprime el tamaño de celda.
6. **Godot**: `AnimatedSprite2D` → `SpriteFrames` → *Añadir fotogramas desde hoja de sprites* con ese tamaño de celda, a 12 fps. Se tiñe con `modulate` al color de tinta `#0B0D1A`.

## Qué se sube a Git
- Sí: la hoja final en `arte/juego/` (LFS) y, si hace falta, la pose inicial.
- No: los fotogramas intermedios de `arte/fuentes/anim/` ni los vídeos (ver la cuota de LFS en `AGENTS.md`).
