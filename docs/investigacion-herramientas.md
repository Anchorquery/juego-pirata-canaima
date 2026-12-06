# Investigación: qué más usar para un metroidvania tipo Hollow Knight (diciembre 2026)

Versiones comprobadas en los repositorios oficiales el 2026-12-06. "Compat. sin indicar" = el autor no dice si funciona en Godot 4.6/4.7: probar antes de adoptar.

## 1. Sistemas del juego (addons)

| Necesidad | Elección | Versión / compatibilidad | Veredicto |
|---|---|---|---|
| Mapa, salas, transiciones, minimapa | **Metroidvania System (MetSys)**, KoBeWi — https://github.com/KoBeWi/Metroidvania-System | 1.7-dev (sin releases; fijar commit). "Godot 4.6 o superior". MIT | **Adoptar** |
| IA de enemigos, jefes y máquina de estados del jugador | **LimboAI** — https://github.com/limbonaut/limboai | v1.8.1 (ago 2026), compilado contra 4.7. MIT. Árboles de comportamiento + HSM + depurador visual | **Adoptar** (sustituye a Beehave) |
| Golpes, daño, retroceso, invulnerabilidad | Componentes propios: `Hitbox`/`Hurtbox` (Area2D) + `Salud` con señales | ~150 líneas, testeables con GUT | **Hacer nosotros** |
| Estadísticas, amuletos, habilidades | `Resource` propios: `DatosAmuleto`, `ModificadorStat`, `Habilidades` | Editables en el inspector | **Hacer nosotros** (GLoot/Pandora/Gameplay Systems sobran o están verdes) |
| Guardado | JSON en `user://` con campo `version` y migraciones | Nunca cargar `.tres` de `user://` (pueden llevar scripts) | **Hacer nosotros** |
| Menús, opciones, reasignar teclas, cargador de escenas | **Maaack's Godot Game Template** — https://github.com/Maaack/Godot-Game-Template | v1.8.0 (nov 2026), "para Godot 4.7". MIT | **Adoptar** antes de la demo |
| Entrada avanzada (contextos, iconos de mando) | **G.U.I.D.E** — https://github.com/godotneers/G.U.I.D.E | v0.15.1, compat. sin indicar, API pre-1.0 | Considerar más adelante |
| Consola de trucos (dar habilidades, teletransportar) | **LimboConsole** — https://github.com/limbonaut/limbo_console | v0.8.0, compat. sin indicar. MIT | **Adoptar** (solo en debug) |
| Terreno orgánico | **SmartShape2D** — https://github.com/SirRamEsq/SmartShape2D | 3.3.2, compat. sin indicar | Considerar |
| Niveles | `TileMapLayer` + terrenos para colisión; arte pintado en `Sprite2D`/`Polygon2D` + `Parallax2D` | Integrado | **Adoptar** |
| Vibración de cámara | `PhantomCameraNoiseEmitter2D` (ya instalado con Phantom Camera) | — | Usar |

Proyectos para estudiar: el ejemplo incluido en MetSys (MIT) y `uheartbeast/metroidvania-godot-4` (MIT). No copiar de repos sin licencia.

## 2. Física y game feel

### Movimiento (valores de referencia del código publicado de Celeste, a 60 fps)
| Mecánica | Referencia | Estado en `pirata.gd` |
|---|---|---|
| Coyote time | 0,10 s | ✅ 0,10 s |
| Buffer de salto | 0,08–0,2 s | ✅ 0,12 s |
| Salto variable | mantener el salto hasta 0,2 s | ✅ (corte al soltar) |
| Media gravedad en el ápice | gravedad ×0,5 si \|vel.y\| pequeña y salto pulsado | ❌ |
| Caída más rápida + velocidad máxima de caída | multiplicador de caída, tope (más alto si se pulsa abajo) | ❌ |
| Aceleración distinta en el aire | ×0,65 en el aire | ❌ |
| Corrección de esquinas | 4 px al chocar con el techo de canto | ❌ |
| Deslizar y saltar en pared | bloqueo de entrada 0,16 s tras saltar de la pared | ❌ |
| Dash | 0,15 s, enfriamiento 0,2 s, congelación de 0,05 s al empezar | ❌ |
| Pogo (golpe hacia abajo) | rebote al acertar + recarga dash/doble salto | ❌ |

Diseñar el salto por **altura y tiempo hasta el ápice** y derivar gravedad y velocidad (método del GMTK Platformer Toolkit).

### Combate
- **Hitstop**: 30–100 ms por golpe, más en muertes/parrys. En Godot: `Engine.time_scale = 0.0` y `await get_tree().create_timer(dur, true, false, true).timeout` (el 4.º argumento ignora `time_scale`).
- **Vibración por "trauma"** (0–1, decae ~0,8/s, intensidad = trauma²) con ruido suave.
- **Retroceso** del enemigo y del jugador al golpear, **destello** blanco ~0,1 s, **invulnerabilidad** tras daño ~1,3 s con parpadeo.
- **Buffer de ataque** 0,1–0,15 s; cancelar la recuperación en dash/salto; jefes con pose de aviso + sonido antes de golpear.
- Activar/desactivar hitboxes desde pistas de `AnimationPlayer` (arranque, activo, recuperación).

### Ajustes de Godot pendientes
- Activar **Physics Interpolation** (Proyecto → Física → Común) y `reset_physics_interpolation()` al teletransportar.
- Nombrar las **capas de colisión**: 1 Mundo, 2 Plataformas, 3 Jugador, 4 Enemigo, 5 Hurtbox jugador, 6 Hurtbox enemigo, 7 Hitbox jugador, 8 Hitbox enemigo, 9 Peligros, 10 Objetos/disparadores.
- Pasar las constantes a un `Resource` (`EstadisticasMovimiento.tres`) con `@export_range` y un panel de depuración (F1) para afinarlas en vivo.

## 3. Animación

- **Hollow Knight** se animó **a mano fotograma a fotograma**. En siluetas es lo que mejor funciona: el contorno tiene que cambiar en cada pose y un rig esquelético se ve "de marioneta".
- Rangos orientativos (no oficiales), a 12–24 fps: reposo 6–12 fotogramas, correr 6–10, ataque 4–8 (rápido al inicio, recuperación larga), dash 3–6 + efectos.
- **Krita 5.3** (marzo 2026) trae un sistema de animación nuevo → exportar secuencia PNG → `SpriteFrames`/`AnimatedSprite2D`; `AnimationPlayer` para hitboxes y eventos.
- `Skeleton2D` solo para partes grandes de jefes (alas, tentáculos). **Spine** no confirma Godot 4.7; **DragonBones** está abandonado.

### IA en local (RTX 3060 12 GB) y licencias para vender en Steam
| Modelo | Uso | Licencia |
|---|---|---|
| FLUX.2 Klein **4B** (el que usamos) | conceptos, hojas de personaje, edición con referencias | Apache 2.0 ✅ |
| FLUX.2 Klein 9B, FLUX.2-dev y sus ControlNet/LoRA de pose | — | **No comercial ❌** |
| Entrenar LoRA de Klein 4B Base (ostris ai-toolkit) | coherencia del personaje | 12 GB es el mínimo: justo |
| **Wan 2.2** (5B / Animate) | referencia de movimiento: grabarte haciendo el gesto y rotoscopiar | Apache 2.0 ✅ |
| LTX-2 | vídeo | gratis bajo 10 M$/año |
| HunyuanVideo | — | excluye UE/Reino Unido/Corea ❌ |
| **BiRefNet** | quitar fondo | MIT ✅ |
| RMBG-2.0 | — | **No comercial ❌** |

Expectativa realista: el vídeo con IA da movimiento blando, contornos que tiemblan y bucles que no cierran. Sirve para **referencia, poses e intermedios de animaciones ambientales**; los fotogramas de combate hay que limpiarlos o dibujarlos a mano. Steam exige declarar el contenido generado con IA que ve el jugador.

Cadena de limpieza: fondo plano → extraer fotogramas → BiRefNet → umbral a silueta → recolorear a `#0B0D1A` → alinear pies → retemporizar.

## 4. Efectos de poderes
- `GPUParticles2D` con estelas, sub-emisores y `CanvasItemMaterial` aditivo (el turquesa sobre tinta luce mucho).
- Shaders de godotshaders.com (revisar licencia de cada uno): destello, disolver, brillo de contorno, onda de choque.
- Técnicas: fotogramas de "smear", estelas de imágenes fantasma, arcos de tajo con `Line2D`, fotograma de impacto + hitstop + vibración.
- Packs CC0 recoloreables: Free Pixel Effects (probado en 4.7), PVFX Foundry, Binbun3d Hit FX. Effekseer es excesivo para este estilo.
