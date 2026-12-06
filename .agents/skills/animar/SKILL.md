---
name: animar
description: Crea una animación del juego (correr, saltar, atacar, enemigos...) a partir de una pose con Wan 2.2 en ComfyUI local, quita el fondo con BiRefNet y monta la hoja de sprites para Godot. Úsala cuando haya que animar un personaje o enemigo de Pirata de Canaima.
---

# Animar para Pirata de Canaima

Guía completa: `docs/animacion.md`. Resumen:

1. **Comprueba ComfyUI**: `curl -s http://127.0.0.1:8188/system_stats`. Si no responde, pide al autor que ejecute `E:\ComfyUI_windows_portable\iniciar_comfyui_claude.bat`.
2. **Pose inicial** en silueta negra sobre blanco, de perfil y con margen (skill `generar-arte`), en `arte/fuentes/`.
3. **Movimiento** con `herramientas/animar_wan.py` (Python de ComfyUI). Prompt en inglés, movimiento **en el sitio** y "the camera does not move". `--fotogramas` = 4n+1 (49 = 2 s). Prueba varias semillas y anótalas. Salida en `arte/fuentes/anim/<nombre>-wan/` (no se sube a Git).
4. **Recorte**: `herramientas/quitar_fondo.py <carpeta> <carpeta>-silueta --silueta`.
5. **Revisa** los fotogramas (míralos): descarta los rotos; si el autor quiere limpieza fina, es trabajo de Krita, no lo simules.
6. **Hoja**: `herramientas/hoja_sprites.py <carpeta-silueta> arte/juego/<personaje>/<accion>.png --cada 2 --alto 256 --gif capturas/<accion>.gif --fps 12`. Enseña el GIF al autor antes de meterlo en el juego.
7. **Godot**: `AnimatedSprite2D` + `SpriteFrames` desde la hoja con el tamaño de celda que imprime el script, 10–12 fps, teñido con `modulate` a `#0B0D1A`.
8. Licencias: solo Wan 2.2 (Apache 2.0), BiRefNet (MIT) y Flux.2 Klein 4B. Nunca HunyuanVideo, RMBG-2.0, FLUX.2-dev ni Klein 9B.
