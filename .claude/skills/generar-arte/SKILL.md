---
name: generar-arte
description: Genera arte del juego (fondos pintados, siluetas de personajes, enemigos, plantas, suelo) con ComfyUI local y Flux.2 Klein 4B siguiendo la guía de estilo de Pirata de Canaima. Úsala cuando haya que crear o rehacer cualquier imagen del juego.
---

# Generar arte para Pirata de Canaima

1. **Lee la guía de estilo** `historia/07-Arte/Guia-de-estilo.md` (dos capas: siluetas de tinta + fondos pintados; paleta; lo que NO hacemos).
2. **Comprueba ComfyUI**: `curl -s http://127.0.0.1:8188/system_stats`. Si no responde, pide al autor que ejecute `E:\ComfyUI_windows_portable\iniciar_comfyui_claude.bat` (no lo arranques tú sin avisar).
3. **Escribe el prompt** con las plantillas de la guía:
   - Fondo pintado: empieza por `Wide panoramic hand-painted background for a 2D side-scrolling game, no characters.` y termina con `Painterly, atmospheric, misty layered depth. No text.`
   - Silueta (pirata, enemigos, suelo, plantas): termina **siempre** con `Solid pure black flat silhouette shapes only, no shading, no gradients, crisp clean edges, on a plain pure flat white background, no text.`
   - Versión corrompida de un fondo: `--ref` con el fondo sano y `Edit image 1: keep exactly the same composition ... corrupted by a dark curse ...` (violeta, ceniza, ríos de tinta).
4. **Genera** con el Python de ComfyUI:
   ```
   E:\ComfyUI_windows_portable\python_embeded\python.exe herramientas\generar_imagen.py --prompt "..." --salida arte\fuentes\<nombre>.png --ancho 1344 --alto 768 --semilla <n>
   ```
   Fondos: 2048×768. Personajes: 1024×1024. Anota la semilla para poder repetirla. Para varias imágenes, añade un bloque `Gen` a un `.ps1` como `herramientas/lote_prueba_sabana.ps1`.
5. **Revisa** la imagen (ábrela y mírala). Si la silueta tiene detalle interior, sombras o color, repite con otra semilla.
6. **Procesa** a `arte/juego/` (blanco + alfa, Godot la tiñe con `modulate`): `herramientas/quitar_fondo.py ENTRADA SALIDA --silueta` (BiRefNet) o `herramientas/procesar_prueba.py` para los fondos; nunca edites a mano lo que hay en `arte/fuentes/`. Para animar una pose, usa la skill `animar`.
7. Licencias: solo modelos con uso comercial (Flux.2 Klein **4B**, BiRefNet, Wan 2.2). Nunca Klein 9B, FLUX.2-dev ni RMBG-2.0.
