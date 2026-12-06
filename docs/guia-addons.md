# Guía de addons y convenciones del proyecto

Qué hay instalado, para qué sirve en *Pirata de Canaima* y cómo usarlo. La investigación que llevó a estas elecciones está en `docs/investigacion-herramientas.md`.

## Activación (una sola vez, en el editor)
Los addons con autoload deben activarse desde el editor, porque al activarse registran su singleton:

1. Cerrar y volver a abrir el editor (para cargar LimboAI, que es una extensión nativa).
2. **Proyecto → Configuración del proyecto → Plugins** y marcar **Phantom Camera**, **MetSys** y **LimboConsole**.
3. Comprobar que en **Autoload** aparecen `PhantomCameraManager`, `MetSys` y `LimboConsole`.

Hasta que se activen, el editor muestra errores tipo `Identifier "MetSys" not declared`: es normal.

## Resumen

| Addon | Versión | Carpeta | Para qué lo usamos |
|---|---|---|---|
| LimboAI | 1.8.1 (GDExtension) | `addons/limboai` | Estados del pirata, IA de enemigos, fases de jefes |
| MetSys | 1.7-dev, commit `0065ae8` (2026-10-07) | `addons/MetroidvaniaSystem` | Mapa del mundo, salas, transiciones, minimapa, objetos persistentes |
| LimboConsole | 0.8.0 | `addons/limbo_console` | Consola de trucos para probar |
| Phantom Camera | 0.12.1.1 | `addons/phantom_camera` | Cámara: seguimiento, límites de sala, transiciones, vibración |
| GUT | 9.7.1 | `addons/gut` | Tests |
| Dialogic 2 | alpha | `addons/dialogic` | Diálogos y cinemáticas |
| Godot AI | 4.5.1 | `addons/godot_ai` | MCP para que la IA maneje el editor |
| Sentry | 2.5.1 (GDExtension) | `addons/sentry` | Errores y cuelgues de los jugadores (desactivado sin DSN) |

LimboAI solo incluye los binarios de **Windows x86_64** y **Linux x86_64** (este último lo usa la CI). Si algún día se exporta a Mac, móvil o web, hay que volver a copiar los binarios de esa plataforma desde la release `v1.8.1` (`limboai+v1.8.1.gdextension-4.6.zip`).

## LimboAI — estados e IA
Documentación: https://limboai.readthedocs.io

- **Jugador**: `LimboHSM` (máquina de estados jerárquica). Un `LimboState` por estado: `Quieto`, `Correr`, `Saltar`, `Caer`, `Atacar`, `Dash`, `Pared`, `Herido`. Las transiciones se declaran con `add_transition(desde, hacia, evento)` y se disparan con `dispatch("evento")`.
- **Enemigos**: `BTPlayer` + un `BehaviorTree` (`.tres` en `ia/arboles/`). Tareas propias en `ia/tareas/` heredando de `BTAction` / `BTCondition`.
- **Jefes**: una `LimboHSM` por fases, y cada fase ejecuta su propio árbol (`BTState`).
- **Blackboard**: datos compartidos (objetivo, distancia, vida). Nombres de variables en español: `objetivo`, `distancia_objetivo`.
- El editor de árboles está en la pestaña **LimboAI**; el depurador muestra el árbol en vivo mientras corre el juego.
- La demo oficial (10 enemigos de ejemplo: melee, cargador, a distancia, invocador…) se puede descargar de la misma release (`demo-project.zip`) para estudiarla. No se copia al proyecto.

## MetSys — mapa y salas
Documentación: el README y el `SampleProject` del repositorio https://github.com/KoBeWi/Metroidvania-System

- Cada sala es una escena en `salas/`. MetSys asigna cada sala a celdas de una cuadrícula y dibuja el mapa a partir de ellas.
- El mapa se edita en la pestaña **MetSys** del editor (pintar celdas, bordes, puertas, asignar escenas).
- Ajustes en `MetSys` (`addons/MetroidvaniaSystem/...`): tamaño de celda en píxeles = tamaño de una pantalla de sala.
- Objetos que no deben reaparecer (cofres, mejoras, puertas abiertas) se registran con `MetSys.register_storable_object()`.
- Guardado: `MetSys.get_save_data()` / `MetSys.set_save_data()` dentro de nuestro JSON de partida.
- No tiene versiones etiquetadas: para actualizar, descargar un commit concreto y anotar aquí el nuevo hash.

## LimboConsole — trucos
- Se abre con la tecla configurada en **Mapa de entrada → `limbo_console_toggle`** (por defecto la tecla `º`/`` ` ``).
- Registrar comandos: `LimboConsole.register_command(funcion, "nombre", "descripción")`.
- Comandos previstos: `dar_habilidad <nombre>`, `ir_a <sala>`, `vida <n>`, `dios` (invulnerable), `velocidad <factor>`.
- Solo en depuración: registrar los comandos dentro de `if OS.is_debug_build():`.

## Phantom Camera — cámara
- `PhantomCameraHost` como hijo de la única `Camera2D`; cada sala tiene su `PhantomCamera2D` con `follow_mode` y `limit_target` (los límites de la sala).
- Vibración de golpes: nodo `PhantomCameraNoiseEmitter2D` y `emit()` al golpear.
- Sustituirá al seguimiento manual de `scripts/prueba_sabana.gd` (`_camara.position.lerp(...)`).

## Convenciones de física

### Capas de colisión (ya nombradas en el proyecto)
| Capa | Nombre | Quién la usa | Máscara típica |
|---|---|---|---|
| 1 | Mundo | suelo, paredes (`TileMapLayer`, `StaticBody2D`) | — |
| 2 | Plataformas | plataformas de un solo sentido | — |
| 3 | Jugador | cuerpo del pirata | 1, 2, 9 |
| 4 | Enemigo | cuerpo de enemigos | 1, 2 |
| 5 | HurtboxJugador | zona donde el pirata recibe daño | — |
| 6 | HurtboxEnemigo | zona donde el enemigo recibe daño | — |
| 7 | HitboxJugador | ataques del pirata | 6 |
| 8 | HitboxEnemigo | ataques enemigos | 5 |
| 9 | Peligros | pinchos, ácido, vacío | — |
| 10 | Disparadores | objetos, puertas, zonas de evento | 3 |

### Interpolación de física (activada)
- Todo el movimiento se calcula en `_physics_process`; Godot suaviza el dibujo entre ticks.
- Tras teletransportar o reaparecer: `reset_physics_interpolation()` en el nodo movido.
- Si algo sigue la posición de un cuerpo en `_process`, usar `get_global_transform_interpolated().origin` en vez de `position`. Pendiente en `prueba_sabana.gd` (líneas de la cámara).

## Sentry — errores de los jugadores
- Se activa solo cuando hay DSN: crear cuenta en sentry.io → proyecto *Godot* → copiar el DSN en **Configuración del proyecto → Sentry → Options → Dsn** (activar *Advanced Settings*). Sin DSN el SDK no hace nada.
- El formulario de opiniones está en `addons/sentry/user_feedback/` (escena `user_feedback_gui.tscn`): sirve para un "Informar de un error" en el menú de pausa.
- Solo trae binarios de Windows y Linux x86_64 (igual que LimboAI). Plan: activarlo para la demo pública.

## godot-lsp — errores de GDScript para la IA
- MCP `minimal-godot-mcp` 0.1.9 conectado al servidor de lenguaje del editor (puerto 6005). Necesita el editor abierto, igual que `godot-ai`.
- Instalado con `npm install -g @ryanmazzolini/minimal-godot-mcp@0.1.9` (versión fijada a propósito; para actualizar, cambiar la versión y repetir).

## Formato y lint
Ver la sección correspondiente de `AGENTS.md` (`gdscript-formatter`).
