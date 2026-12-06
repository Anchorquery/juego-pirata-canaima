# Flujo de animación con IA local

Cómo pasar de una idea de movimiento (correr, saltar, atacar...) a una hoja de sprites del juego con herramientas locales y de **uso comercial permitido**. Todo corre en la RTX 3060 (12 GB) a través de ComfyUI (`E:\ComfyUI_windows_portable`).

## La idea: poses clave + IA que las "viste"

Igual que en la animación tradicional (y en *Hollow Knight*), una animación son **pocas poses clave bien elegidas** a 10–12 fps, no vídeo a 24 fps. Por eso:

1. **Las poses las decide un maniquí** dibujado por código (`herramientas/maniqui.py`): silueta del pirata con sombrero de tres picos, pelo, abrigo largo, fajín, sable y botas, en la pose exacta de cada dibujo. Así el ciclo enlaza, el cuerpo sube y baja donde debe y las proporciones no cambian.
2. **Flux.2 Klein lo viste** en modo imagen a imagen (`generar_imagen.py --inicial`): parte del maniquí, no de ruido, y lo convierte en el pirata usando su imagen de referencia. La `--fuerza` decide cuánto puede cambiar:
   - 0.5 o menos: respeta la pose, pero apenas añade detalle.
   - **0.55 (por defecto)**: el punto bueno.
   - 0.65 o más: empieza a inventarse la pose.
3. **BiRefNet** recorta en silueta (blanco + alfa) y suaviza el contorno, porque Klein deja dientes de sierra en los bordes.
4. Se monta la **hoja de sprites** y un GIF para revisarla.

> Lo que **no** funcionó (2026-12-06), para no repetirlo:
> - **Wan 2.2 de una pose quieta a "que corra"**: sale blando, el ciclo no enlaza y el sable se deforma.
> - **Klein con el maniquí solo como referencia**: dibuja su carrera "por defecto" e ignora la pose.
> - **Maniquí de palitos**: la pose queda poco marcada; hace falta el maniquí con volumen y ropa.

## Piezas

| Paso | Herramienta | Licencia | Script |
|---|---|---|---|
| Poses | maniquí por código (Pillow) | — | `herramientas/maniqui.py` |
| Vestir | Flux.2 Klein 4B | Apache 2.0 | `herramientas/generar_imagen.py --inicial` |
| Recorte | BiRefNet | MIT | `herramientas/quitar_fondo.py --silueta --suavizar` |
| Hoja + GIF | Pillow | — | `herramientas/hoja_sprites.py` |
| Todo seguido | — | — | `herramientas/animar_poses.py` |
| Limpieza fina | Krita | GPL (el programa; el arte es nuestro) | a mano |
| En el juego | `AnimatedSprite2D` + `SpriteFrames` | — | Godot |

**Wan 2.2 TI2V 5B** (Apache 2.0) sigue instalado (`herramientas/animar_wan.py`). Sirve para efectos sueltos (humo, agua, telas) o como referencia de movimiento, no para los ciclos del personaje. Sus modelos están en `E:\ComfyUI_windows_portable\ComfyUI\models\` y se verificaron con SHA256:
- `diffusion_models/wan2.2_ti2v_5B_fp16.safetensors`
- `text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors`
- `vae/wan2.2_vae.safetensors`

**No usar** (licencia no comercial o dudosa): HunyuanVideo, RMBG-2.0, FLUX.2-dev, Klein 9B.

## Paso a paso

Con el Python de ComfyUI (`E:\ComfyUI_windows_portable\python_embeded\python.exe`, abreviado `py`) y ComfyUI arrancado (`E:\ComfyUI_windows_portable\iniciar_comfyui_claude.bat`).

1. **Poses del maniquí** y una tira para revisarlas:
   ```
   py herramientas\maniqui.py correr arte\fuentes\anim\correr-poses --tira capturas\correr-poses.png
   ```
   - Ciclos disponibles: `correr`.
   - Para uno nuevo (quieto, saltar, ataque...), añádelo a `CICLOS` en `maniqui.py`, con un ángulo de pierna, brazo, altura y faldón por dibujo.
2. **Vestir, recortar y montar** de una vez (unos 25 s por pose, más la carga inicial de Klein):
   ```
   py herramientas\animar_poses.py --poses arte\fuentes\anim\correr-poses --nombre correr
   ```
   - Opciones: `--accion` (qué hace, en inglés), `--fuerza`, `--semilla`, `--suavizar`, `--fps`, `--alto`, `--hoja`.
   - Usa la **misma semilla** para todos los dibujos de un ciclo: así se parecen entre sí.
   - Salida: el GIF en `capturas/correr.gif` y la hoja en `arte/fuentes/anim/correr-hoja.png`. Cuando la animación esté aprobada, pasa `--hoja arte\juego\pirata\correr.png`.
3. **Revisa el GIF**. Si falla un dibujo, cambia su pose en el maniquí o la semilla y repite. Los arreglos finos se hacen en Krita sobre `arte/fuentes/anim/correr-silueta/`.
4. **En Godot**:
   - `AnimatedSprite2D` → `SpriteFrames` → *Añadir fotogramas desde hoja de sprites*, con el tamaño de celda que imprime el script.
   - De 10 a 12 fps.
   - Tíñelo con `modulate` al color de tinta `#0B0D1A`.

## Memoria de la GPU
ComfyUI (Klein, Wan) y BiRefNet no caben juntos en 12 GB. Por eso `quitar_fondo.py` pide a ComfyUI que libere la VRAM (`POST /free`) antes de cargar BiRefNet. La siguiente generación de Klein tarda más, porque tiene que volver a cargarlo.

## Qué se sube a Git
- **Sí**: la hoja final en `arte/juego/` (LFS) y los scripts.
- **No**: lo de `arte/fuentes/anim/` (poses, intermedios), los GIF de prueba ni los vídeos. Ver la cuota de LFS en `AGENTS.md`.
