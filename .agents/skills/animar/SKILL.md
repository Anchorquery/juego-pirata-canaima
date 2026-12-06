---
name: animar
description: Crea una animación del juego (correr, saltar, atacar, enemigos...) dibujando las poses clave con un maniquí, vistiéndolas con Flux.2 Klein en ComfyUI local, recortándolas con BiRefNet y montando la hoja de sprites para Godot. Úsala cuando haya que animar un personaje o enemigo de Pirata de Canaima.
---

# Animar para Pirata de Canaima

Guía completa y lo que ya se probó y no funcionó: `docs/animacion.md`. Resumen:

1. **Comprueba ComfyUI**: `curl -s http://127.0.0.1:8188/system_stats`. Si no responde, pide al autor que ejecute `E:\ComfyUI_windows_portable\iniciar_comfyui_claude.bat`, o arráncalo tú en segundo plano avisándole.
2. **Poses clave** con `herramientas/maniqui.py <ciclo> arte/fuentes/anim/<ciclo>-poses --tira capturas/<ciclo>-poses.png`.
   - Mira la tira antes de seguir.
   - Para un ciclo nuevo, añádelo a `CICLOS`: pocas poses (4–8) con anticipación y poses extremas claras, al estilo de la animación tradicional.
3. **Vestir, recortar y montar**: `herramientas/animar_poses.py --poses <carpeta> --nombre <ciclo> --accion "<qué hace, en inglés>"`.
   - Todo con el Python de ComfyUI.
   - Usa una sola semilla para todo el ciclo y `--fuerza` 0.55; súbela a 0.6 si falta detalle, bájala a 0.5 si se pierde la pose.
4. **Revisa el GIF** (`capturas/<ciclo>.gif`): míralo fotograma a fotograma.
   - Si un dibujo falla, corrige su pose en el maniquí o cambia la semilla.
   - No uses Wan 2.2 para ciclos del personaje: está probado y sale peor.
5. **Enséñale el GIF al autor** antes de meterlo en el juego. Cuando lo apruebe, repite con `--hoja arte/juego/<personaje>/<ciclo>.png`.
6. **Godot**: `AnimatedSprite2D` + `SpriteFrames` desde la hoja, con el tamaño de celda que imprime el script, a 10–12 fps, teñido con `modulate` a `#0B0D1A`.
7. **Licencias**: solo Flux.2 Klein 4B, BiRefNet (MIT) y Wan 2.2. Nunca HunyuanVideo, RMBG-2.0, FLUX.2-dev ni Klein 9B.
