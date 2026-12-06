# Pirata de Canaima — reglas del proyecto

Reglas comunes para cualquier agente (Claude Code, Codex...). `CLAUDE.md` importa este archivo y solo añade notas propias de Claude.

Juego de acción 2D (metroidvania) sobre un pirata que roba una reliquia y desata una maldición sobre Canaima (Venezuela). Responde siempre en español.

## Diseño del juego (memoria del proyecto)
- Es un **metroidvania tipo *Hollow Knight* con elementos de rol** (mejoras, amuletos, poderes, personajes y misiones).
- Documento de diseño: **`historia/08-Diseno/Diseno-del-juego.md`**. Léelo antes de programar cualquier mecánica. Marca ✅ decidido, 🟡 propuesta y ❓ abierto: implementa lo ✅; lo 🟡 solo si el autor lo pide y lo ❓ nunca lo decidas tú, pregunta.
- Cuando el autor decida algo, anótalo arriba del todo en `historia/08-Diseno/Decisiones.md` (`AAAA-MM-DD — decisión — por qué`) y actualiza la marca en el documento de diseño.
- `historia/` es una bóveda de Obsidian que el autor edita desde el móvil: respeta sus enlaces `[[...]]` y su estructura.

## Motor
- **Godot 4.7.2 stable**. No uses APIs de Godot 3 (`ParallaxBackground`, `KinematicBody2D`, `yield`, `export var`...). Usa `Parallax2D`, `CharacterBody2D`, `await`, `@export`.
- **GDScript con tipos estáticos** (`var x: int`, `func f() -> void`). Indentación con tabuladores.
- Ejecutable: `C:\Users\Pruebas\AppData\Local\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_Microsoft.Winget.Source_8wekyb3d8bbwe\Godot_v4.7.2-stable_win64_console.exe`
- Comprobar que todo compila: `<godot> --headless --path . --import` y `<godot> --headless --path . --quit-after 120`.
- Comprobar un script suelto: `<godot> --headless --path . --check-only --script res://scripts/x.gd`.
- Grabar la demo: `<godot> --path . --write-movie capturas/demo.avi --resolution 1280x720 -- --demo`
- Exportar a Windows (plantillas 4.7.2 instaladas, preset en `export_presets.cfg`): `<godot> --headless --path . --export-release "Windows Desktop" builds/windows/PirataDeCanaima.exe`. `builds/` no se sube.

## Formato y lint de GDScript
- `gdscript-formatter` 0.28.0 (GDQuest) está en el PATH. Tras editar un script: `gdscript-formatter --verify-structure <archivo.gd>` y `gdscript-formatter lint <archivo.gd>`.
- Si el formateador dice "structurally different", **no lo fuerces**: es un fallo suyo (pasa hoy con `scripts/prueba_sabana.gd`); deja el archivo como está.
- Nunca formatees `addons/`.

## Herramientas de IA instaladas
- **Godot AI 4.5.1** (`addons/godot_ai`, telemetría desactivada). MCP `godot-ai` configurado en `.mcp.json` (Claude) y `.codex/config.toml` (Codex). Requiere el **editor de Godot abierto** con este proyecto: con él cerrado, las herramientas `godot-ai` no responden. Úsalo para crear y editar escenas y nodos, ejecutar el juego y hacer capturas, en vez de escribir `.tscn` a mano. Para actualizarlo usa el botón **Update** del dock: nunca descomprimas encima de `addons/godot_ai/`.
- **godot-lsp** (MCP `minimal-godot-mcp` 0.1.9, instalado con npm global; en `.mcp.json` y `.codex/config.toml`): errores de GDScript del servidor de lenguaje del editor (puerto 6005, editor abierto). Herramientas: `get_diagnostics` (un archivo), `scan_workspace_diagnostics` (todo menos `addons/`), `get_console_output` (salida del juego al ejecutarlo con F5). Úsalo tras editar scripts además del hook.
- **GodotPrompter**: skills de Godot 4 (máquina de estados, cámara, guardado, UI, testing...). Cárgalas antes de diseñar un sistema.
- **GUT 9.7.1** (`addons/gut`): tests en `tests/test_*.gd`. Tras cualquier cambio de jugabilidad ejecuta
  `<godot> --headless --path . -s addons/gut/gut_cmdln.gd` y no des nada por terminado con tests en rojo.
- **Dialogic 2** (`addons/dialogic`, versión alpha): diálogos y cinemáticas. Los timelines y personajes se editan en su pestaña del editor.
- **Phantom Camera 0.12.1.1** (`addons/phantom_camera`): cámaras del juego. Usa `PhantomCameraHost` en la `Camera2D` y nodos `PhantomCamera2D` (seguimiento, límites, zonas, transiciones) en vez de mover la cámara a mano.
- **LimboAI 1.8.1** (`addons/limboai`, GDExtension): `LimboHSM`/`LimboState` para los estados del pirata y de los jefes, `BTPlayer` + `BehaviorTree` para la IA de enemigos. No escribas máquinas de estados con `match` a mano.
- **MetSys** (`addons/MetroidvaniaSystem`, commit `0065ae8`): mapa, salas, transiciones y objetos persistentes. Las salas viven en `salas/`.
- **LimboConsole 0.8.0** (`addons/limbo_console`): consola de trucos; registra comandos solo en builds de depuración.
- Guía de uso de cada addon, capas de colisión y reglas de física: **`docs/guia-addons.md`**. Léela antes de tocar movimiento, combate, cámara o salas.

## Física (resumen)
- Capas de colisión con nombre (Mundo, Plataformas, Jugador, Enemigo, Hurtbox/Hitbox de jugador y enemigo, Peligros, Disparadores): usa siempre esos números, ver la tabla en `docs/guia-addons.md`.
- **Interpolación de física activada**: mueve los cuerpos solo en `_physics_process` y llama a `reset_physics_interpolation()` tras teletransportar.
- Golpes, daño, estadísticas, amuletos y guardado se programan en el proyecto (no hay addon para eso). El guardado es JSON en `user://` con campo `version`; nunca cargues `.tres` desde `user://`.

- **Sentry 2.5.1** (`addons/sentry`, GDExtension, solo Windows y Linux x86_64): informes de errores y cuelgues de los jugadores. **Desactivado** hasta poner un DSN en *Configuración del proyecto → Sentry*. No pongas el DSN en el código.

## Programas externos
- **Krita**: retoque de siluetas y fondos generados en `arte/fuentes/` antes de procesarlos.
- **Audacity**: edición de efectos de sonido y música.
- **VS Code + godot-tools 2.7.1**: para que el autor lea o edite scripts fuera del editor de Godot.

## Hooks automáticos (Claude y Codex)
Comparten `herramientas/hooks/godot_hooks.py`:
- **Tras editar un `.gd`**: se valida con `--check-only`. Si hay error de sintaxis o de tipos te llega como respuesta del hook: corrígelo antes de seguir.
- **Al terminar un turno**: si cambió algún `.gd`/`.tscn` desde la última pasada en verde, se ejecuta GUT. Con tests en rojo el turno no se da por cerrado hasta arreglarlos.
- **Al empezar la sesión**: avisa si el editor de Godot está cerrado (el MCP no responderá).

## Estructura
- `escenas/`, `scripts/`, `shaders/` — juego.
- `arte/fuentes/` — imágenes generadas por IA, sin tocar (ignoradas por Godot).
- `arte/juego/` — texturas procesadas que usa el juego (`herramientas/procesar_prueba.py`).
- `herramientas/` — con el Python de ComfyUI (`E:\ComfyUI_windows_portable\python_embeded\python.exe`; arrancar antes `E:\ComfyUI_windows_portable\iniciar_comfyui_claude.bat`):
  - `generar_imagen.py`: imágenes con Flux.2 Klein 4B; `--inicial` para imagen a imagen.
  - `maniqui.py` + `animar_poses.py`: animaciones (poses clave de un maniquí → Klein → silueta → hoja).
  - `animar_wan.py`: de una pose a vídeo con Wan 2.2 TI2V 5B (efectos sueltos o referencia, no ciclos del personaje).
  - `quitar_fondo.py`: recorte con BiRefNet; `--silueta` da blanco + alfa y `--suavizar` redondea el contorno.
  - `hoja_sprites.py`: hoja de sprites y GIF de vista previa.
  - `hooks/`: los hooks de Claude y Codex.
  - Flujo completo de animación en **`docs/animacion.md`**.
- `historia/` — bóveda de Obsidian (guion, mundo, **guía de estilo** en `historia/07-Arte/Guia-de-estilo.md`). Sincronizada con el móvil por Syncthing: no la reorganices sin pedirlo.

## Arte
Sigue `historia/07-Arte/Guia-de-estilo.md`: capa de juego en **silueta** (tinta `#0B0D1A`, acentos rojo `#B3202A` y turquesa `#3FF5D8`), fondos **pintados**, cada zona en versión corrompida y sana.

## Audio
- Buses en `default_bus_layout.tres`: `Musica` (con compresor que baja la música cuando suena `Voces`), `Efectos`, `Ambiente`, `Interfaz`, `Voces`; limitador en `Master`. Todo `AudioStreamPlayer` debe tener su bus asignado (nunca `Master` directo).
- Música adaptativa con `AudioStreamInteractive` (transiciones entre piezas) y `AudioStreamSynchronized` (capas que se suben o bajan).

## Textos, idiomas y accesibilidad
- Todo texto visible pasa por `tr("CLAVE")` desde el primer día (también en Dialogic), aunque de momento solo haya español.
- Accesibilidad mínima obligatoria: controles reasignables, mando, subtítulos y opciones para reducir vibración de cámara y destellos (cada efecto de vibración/destello debe respetar esas opciones).

## Skills compartidas (Claude y Codex)
- Originales en `.agents/skills/<nombre>/SKILL.md` (Codex las lee de ahí). El hook de inicio de sesión las copia a `.claude/skills/` para Claude: **edita solo las de `.agents/skills/`**.
- Disponibles: `generar-arte`, `animar`, `registrar-decision`, `exportar-build`. Cuando existan los sistemas, añadir `nueva-sala`, `nuevo-enemigo`, `nuevo-poder`.
- Formato: frontmatter solo con `name` y `description` para que sirva a los dos agentes.

## Tareas
- Backlog en GitHub Issues (plantillas *Tarea* y *Error*), con etiquetas por área (`sala`, `enemigo`, `jefe`, `movimiento`, `combate`, `rol`, `arte`, `audio`, `historia`, `interfaz`, `herramientas`) e hitos *Corte vertical: Gran Sabana* y *Demo pública*.
- Al cerrar una tarea con un commit, referencia el issue (`Cierra #N`).

## Git
- Repositorio privado: https://github.com/Anchorquery/juego-pirata-canaima (rama `main`). Usa `gh` para GitHub.
- La CI (`.github/workflows/tests.yml`) ejecuta GUT con Godot 4.7.2 en cada push: no subas nada con la CI en rojo.
- Assets binarios en Git LFS (`.gitattributes`). La cuota gratuita es de 10 GiB de almacenamiento y 10 GiB de descarga al mes; la CI guarda LFS en caché para no gastarla. No subas a Git vídeos, capturas largas ni modelos de IA.
- `.godot/` nunca se sube. Formato de archivos en `.editorconfig`.
