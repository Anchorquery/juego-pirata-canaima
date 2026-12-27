# Análisis de enemigos de *Hollow Knight* (censo de datos)

Análisis de diseño para *Pirata de Canaima*. Sale de leer los datos de la copia legal local del juego (HK 1.5.12459, Unity 6000.0.61f1). **No contiene assets**: solo nombres internos, números y tablas. Los scripts, el JSON completo y los volcados intermedios están fuera de Git, en `referencias-locales/hollow-knight/analisis/enemigos/`.

Marcas usadas en todo el documento:

- **M (medido)**: leído directamente de los datos (FSM de PlayMaker, `HealthManager`, librerías de animación tk2d).
- **I (inferido)**: deducción directa de lo medido (por ejemplo, «el estado se llama *Antic* y reproduce el clip *Antic*, así que es el aviso»).
- **C (conocimiento general)**: lo que se sabe del juego por haberlo jugado o por la comunidad, sin comprobarlo en los datos.

## 1. Método

1. **Recorrido (M).** Se leyeron las 501 escenas (`level0`–`level500`), `resources.assets` y los `sharedassets*.assets` (prefabs), una a una y liberando memoria tras cada una, con UnityPy 1.25 y un lector propio de *typetrees* (`lector_tt.py`), porque UnityPy falla con `PlayMakerFSM`. Cada archivo deja su resultado en `escenas/*.json`, así que el proceso se puede reanudar. 1003 archivos, 0 errores.
2. **Qué es un enemigo (M).** Todo `GameObject` raíz con `HealthManager`. Los tipos se agrupan por nombre normalizado (sin `(Clone)`, `(1)`, números finales ni sufijos de variante como `GG`, `Col`, `NP`, `Summon`...). Se guarda la lista de escenas de cada tipo y la vida más frecuente fuera de Godhome.
3. **Comportamiento (M).** Por tipo: vida y campos de `HealthManager`, componentes (`Walker`, `Climber`, `DamageHero`, `Recoil`...), cada `PlayMakerFSM` con estados, transiciones, acciones y sus parámetros (incluidos los `Wait`/`WaitRandom` y los valores `FsmFloat`/`FsmBool` que van en `byteData`), las FSM de los hijos (hasta 4 niveles) y la librería tk2d (clips, cuadros, fps, sprites distintos, modo de bucle, cuadros con evento). La serialización se validó a mano con Crawler, Mossman y Husk antes del recorrido completo.
4. **Tiempos (M + I).** Duración de cada estado: el `Wait` si lo hay; si no, lo que tarda el clip que reproduce (cuadros / fps) o hasta su cuadro con evento cuando el estado sale con ese evento. Cada estado se clasifica en **aviso / activo / recuperación** por su nombre (*Antic*, *Attack*, *Recover*, *Cooldown*...: I) y se encadenan siguiendo las transiciones hasta volver a un estado de espera.
5. **Arquetipo.** Primero por rasgos medidos (vuela, dispara, embiste, bloquea, invoca...) y después corregido con una tabla de conocimiento general (C) para los ~180 tipos conocidos. La columna «Fuente» de la tabla final dice si el arquetipo es M o C.
6. **Rugidos (M).** Se decodificaron además la FSM `Roar Lock` del héroe, la FSM `CameraShake` de la cámara y el prefab `Roar Wave Emitter`, que son las tres piezas que comparten todos los rugidos.

Reproducir: `censo_enemigos.py --lote 20` (recorrido, horas), `agregar_censo.py` (agrupa y mide), `tablas_informe.py` (tablas), `fsm_globales.py` y `roar_emitter.py` (piezas compartidas del rugido), `rugidos.py` + `rugidos_md.py` (rugidos), `montar_informe.py` (este documento). Todos con el Python de `referencias-locales/hollow-knight/herramientas/python` y `-I`.

## 2. Límites

- **No se ejecutó el juego.** Todo sale de datos estáticos. Los tiempos son nominales: no incluyen la física, los tiempos de reacción del héroe ni los cambios que el código C# haga en ejecución.
- **Estados que acaban por evento** (aterrizar, chocar con pared, que el héroe entre en rango) no tienen duración: salen como «—». Afecta sobre todo a saltos, embestidas y vuelos.
- **Variables en tiempo de ejecución.** Velocidades o clips guardados en variables que se rellenan al jugar aparecen como 0 o como `$Variable` (por ejemplo, Moss Knight guarda el nombre del clip en una variable).
- **Fases inferidas por nombre (I).** Un estado mal nombrado (o uno de ataque sin la palabra *Antic*) se clasifica mal; las cadenas se cortan al volver a un estado de espera.
- **Señales de aviso.** Se detecta que hay sonido, cambio de animación, parada o giro hacia el héroe, pero no cómo se ve ni cómo suena. No se encontró ningún destello en los avisos (el destello de HK es al recibir daño).
- **Pocas muestras** en varios arquetipos (saltador, torreta, volador perseguidor): sus medianas son orientativas.
- **Godhome y variantes.** Las versiones GG, de sueño y de Coliseo se agrupan con el original cuando el nombre normalizado coincide; si no, salen aparte (por ejemplo `False Knight Dream`).
- **Objetos de escena sin `HealthManager`** (tronos de los Mantis Lords, NPC, hitboxes sueltas) no son enemigos para este censo.

## 3. Rugidos y provocaciones (sección prioritaria)

### 3.1 Cómo funciona un rugido en HK (M)

Todos los rugidos «de verdad» usan las mismas tres piezas. El enemigo solo pone la pose, el sonido y la duración; lo demás es común:

1. **Onda visual — prefab `Roar Wave Emitter`** (`sharedassets13`, capa 11; variante `Roar Wave Emitter Scream` en `resources.assets` sin escombros). El enemigo lo crea con `CreateObject` en su punto `Roar Point`. Tiene tres hijos: `wave 1`, `wave 2` (dos anillos) y `lines` (líneas radiales), más `Rubble Fall` (escombros que caen del techo).
   - `Init`: manda a todos `CLOSE INVENTORY` (cierra el inventario si está abierto).
   - `Emit Start` (0,15 s): avisa a todos con `ROAR WAVE START`, enciende el temblor de cámara **`RumblingMed`**, activa los escombros, escala `wave 1` ×5,5 y `lines` ×6 en 0,15 s.
   - `Finish Lines` (0,15 s): segundo anillo, otra escala ×5,5.
   - `Emit` (bucle): los dos anillos se reescalan ×5,5 cada 0,15 s **mientras dure el rugido**.
   - `End` (al recibir `END` del enemigo): apaga escombros, destruye los anillos, espera 3 s y apaga el temblor; `Destroy` manda `StopRumble` y se desactiva.
2. **Sacudida de cámara — FSM `CameraShake` de `CameraParent`.** Valores medidos (amplitud en unidades de mundo / duración, con prioridad: una sacudida no pisa a otra de prioridad mayor):

   | Evento | Amplitud | Duración | Prioridad | Vibración del mando |
   |---|---:|---:|---:|---|
   | `SmallShake` | 0,08 | 0,5 s | 3 | `SmallImpact` |
   | `EnemyKillShake` | 0,105 | 0,5 s | 6 | `SmallImpact` |
   | `AverageShake` | 0,15 | 1 s | 7 | `SmallRumble` |
   | `BigShake` | 0,5 | 1 s | 10 | `LargeRumble` |
   | `HugeShake` | 0,65 | 1 s | 12 | `LargeRumble` |
   | `SmallRumble` / `MedRumble` / `BigRumble` / `HugeRumble` | 0,08 / 0,15 / 0,5 / 1,0 | en bucle hasta `StopRumble` | 0 | `SmallRumble` / `SmallRumble` / `LargeRumble` / `LargeRumble` |

   El rugido estándar usa **`MedRumble` (0,15 en bucle)** desde el emisor; algunos jefes añaden un golpe `BigShake` (Soul Master, Crystal Guardian, Watcher Knight, Vengefly King) o `AverageShake` (Grey Prince Zote en combate).
3. **Bloqueo del héroe — FSM `Roar Lock` del `Knight`.** El enemigo guarda su propio objeto en la variable `Roar Object` de esa FSM y le manda **`ROAR ENTER`** (también se activa si el héroe entra en un collider con etiqueta `Roar`). Entonces:
   - `Lock Start`: cancela la FSM de acción del héroe (`FSM CANCEL`), avisa a todos con `HERO ROAR LOCKED`, quita el control (3 llamadas a `HeroController`; los nombres exactos no se decodificaron) y **gira al héroe para que mire al que ruge**.
   - **En el suelo** (`Lock Grounded`): velocidad 0 cada fotograma, clip del héroe **`Roar Lock`** y polvo `Roar Dust` (65 partículas/s) + `Roar Dust Lil` (20/s) saliendo hacia atrás.
   - **En el aire** (`Lock Air`): clip `Fall` y empuje horizontal **alejándose del enemigo** a `Push Strength` × 5 = 5 u/s hasta aterrizar; luego pasa a `Lock Grounded`.
   - Termina con **`ROAR EXIT`** (lo manda el enemigo en su estado *Roar End*, junto con `END` al emisor) o al salir del collider `Roar`: devuelve el control y emite `KNIGHT EXITED ROAR`. Recibir daño, cambiar de escena o cargar nivel cancela los efectos. Si la variable `No Roar` está activa, el rugido no bloquea.

Consecuencia de diseño (I): **el rugido de HK no hace daño ni empuja en el suelo; es una pausa cinematográfica obligatoria** que congela al jugador mirando al jefe mientras la cámara tiembla, cae polvo y suenan el grito y el título del área (`Area Title` se activa en el mismo estado en 16 de las 28 secuencias con bloqueo, de 20 tipos). Varios jefes ponen `SetInvincible false` al acabar el rugido (Lost Kin, Broken Vessel, Pure Vessel, Soul Master, Zote): durante la presentación no se les puede dañar (I).

### 3.2 Rugidos con onda (`Roar Wave Emitter`), enemigo por enemigo (M)

37 secuencias en 26 tipos, todos jefes o minijefes; 28 de ellas (20 tipos) bloquean al héroe con `ROAR ENTER`. «Momento» se infiere del estado de entrada (*Intro*, *Music*, *Wake*, *Title*... = presentación).

| Enemigo | Vida | Momento | Secuencia (s) | Clip del rugido (cuadros/fps/sprites) | Sonido | Sacudida | Bloquea al héroe | Otros efectos |
|---|---:|---|---|---|---|---|---|---|
| Pure Vessel (`HK Prime`) | 1600 | presentación | Intro Roar 3ᵂ → Intro Roar End 0.27 | Roar 5c/12fps/5spr | misc_rumble_impact | MedRumble (del emisor) | sí (ROAR ENTER) | $Colliders |
| `White Defender` | 1600 | presentación | Roar? 3.75ᵂ | Roar 4c/12fps/4spr | brkn_wand_land, Dung_Def_roar_02, dung_defender_chest_beat_loop, dung_defender_call | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| `White Defender` | 1600 | combate / fase | Rage Roar 3.75ᵂ | Roar 4c/12fps/4spr | Dung_Def_roar_02, dung_defender_call, dung_defender_chest_beat_loop | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| `White Defender` | 1600 | presentación | Intro Roar 3ᵂ | Roar 4c/12fps/4spr | Dung_Def_roar_02, dung_defender_chest_beat_loop, dung_defender_call, boss_explode_clean | MedRumble (del emisor) | sí (ROAR ENTER) | $z_Roar Effects |
| Grey Prince Zote (`Grey Prince`) | 1200 | combate / fase | Roar — | Roar 7c/12fps/7spr | Zote_battle_roar, hero_fury_charm_burst | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Grey Prince Zote (`Grey Prince`) | 1200 | combate / fase | B Roar Antic 0.25 → B Roar 1ᵂ → BR Recover 0.25 | Roar 7c/12fps/7spr | Zote_summon_roar, hero_fury_charm_burst | AverageShake + MedRumble (emisor) | no | — |
| `Lost Kin` | 1200 | presentación | Roar 2.4ᵂ → Roar End 0.17 | Roar Loop 2c/12fps/2spr | hollow_knight_scream_v1 | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Hollow Knight (`Hollow Knight Boss`) | 1000 | combate / fase | P2 Roar 0 → Roar Antic 0.58 → Roar 1.25ᵂ → Roar End 0.25 → After Roar 0 | Roar 5c/12fps/5spr | hollow_knight_scream_v1 | MedRumble (del emisor) | sí (ROAR ENTER) | $Collider Roar, $Collider RoarAntic, $Pt Mist Burst |
| Hollow Knight (`Hollow Knight Boss`) | 1000 | combate / fase | P3 Roar 0 → Roar Antic 2 0.58 → Roar P3 1.25ᵂ | Roar 5c/12fps/5spr | hollow_knight_scream_v1 | MedRumble (del emisor) | sí (ROAR ENTER) | $Collider Roar, $Collider RoarAntic, $Pt Mist Burst |
| Brothers Oro & Mato (`Mato`) | 1000 | presentación | Roar Antic 0.08 → Roar 2.8ᵂ → Roar End 0.08 | Roar 5c/15fps/5spr | Nailmaster_roar_01 | MedRumble (del emisor) | sí (ROAR ENTER) | $Pt JumpCharge L, $Pt JumpCharge R |
| Brothers Oro & Mato (`Mato`) | 1000 | presentación | Entry To Roar 0.17 → Entry Roar 2.5ᵂ → Roar End 2 0.08 | Roar 5c/15fps/5spr | Nailmaster_roar_01, Nailmaster_roar_02 | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Paintmaster Sheo (`Sheo Boss`) | 950 | presentación | Roar Antic 0.08 → Roar 2.8ᵂ → Roar End 0.08 | Roar 4c/15fps/4spr | Nailmaster_roar_01 | MedRumble (del emisor) | sí (ROAR ENTER) | $Pt Roar |
| Soul Tyrant (`Dream Mage Lord`) | 900 | presentación | Roar 2.4ᵂ → Roar End 0ᵂ | Roar 5c/12fps/5spr | — | BigShake + MedRumble (emisor) | sí (ROAR ENTER) | — |
| `Hive Knight` | 800 | presentación | Intro 2ᵂ → Intro End 0.25 | Intro 2c/30fps/2spr | HK_roar_peaking_a_bit | MedRumble (del emisor) | no | — |
| Traitor Lord (`Mantis Traitor Lord`) | 800 | presentación | Roar 1.5ᵂ → Roar End 0.2 | Roar 4c/12fps/4spr | mawlek_scream | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Great Nailsage Sly (`Sly Boss`) | 800 | presentación | Roar 2ᵂ → Roar End 0.25 | — | misc_rumble_impact, Sly_New_Roar | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Great Nailsage Sly (`Sly Boss`) | 800 | presentación | Air Roar 2.75ᵂ → Begin Rage 0 → Acended HP — | Air Roar 2 3c/15fps/3spr | misc_rumble_impact, Sly_New_Roar | MedRumble (del emisor) | sí (ROAR ENTER) | $Pt Rage |
| Troupe Master Grimm (`Grimm Boss`) | 750 | presentación | Roar Antic 0.08 → Roar 1.5ᵂ → Roar End 0.08 | Roar 3c/12fps/3spr | grimm_scream | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| The Collector (`Jar Collector`) | 750 | presentación | Roar Antic 0.25 → Roar 4.25ᵂ | Roar 3c/12fps/3spr | boss_explode_clean, Collector_Roar | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| `Dung Defender` | 700 | presentación | Roar? 3.75ᵂ | Roar 4c/12fps/4spr | Dung_Def_roar_02, dung_defender_chest_beat_loop, dung_defender_call | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| `Dung Defender` | 700 | combate / fase | Rage Roar 3.75ᵂ | Roar 4c/12fps/4spr | Dung_Def_roar_02, dung_defender_call, dung_defender_chest_beat_loop | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Nosk (`Mimic Spider`) | 680 | presentación | Trans 1 3ᵂ | Transform 1 4c/12fps/4spr | mimic_spider_scream, mimic_spider_transormation_stage_1 | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Nosk (`Mimic Spider`) | 680 | combate / fase | Roar End 0 → Roar Init 0.25 → Roar Loop 1ᵂ → Roar Finish 0.5 | Roar Loop 4c/12fps/4spr | mimic_spider_scream | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Broken Vessel / Lost Kin (`Infected Knight`) | 525 | presentación | Roar 2.4ᵂ → Roar End 0.17 | Roar Loop 2c/12fps/2spr | hollow_knight_scream_v1 | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Brothers Oro & Mato (`Oro`) | 500 | presentación | Roar Antic 0.08 → Roar 2.8ᵂ → Roar End 0.08 | Roar 5c/15fps/5spr | Nailmaster_roar_01 | MedRumble (del emisor) | sí (ROAR ENTER) | $Pt JumpCharge L, $Pt JumpCharge R |
| Brothers Oro & Mato (`Oro`) | 500 | presentación | Entry To Roar 0.17 → Entry Roar 2.5ᵂ → Roar End 2 0.08 | Roar 5c/15fps/5spr | Nailmaster_roar_01, Nailmaster_roar_02 | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Flukemarm (`Fluke Mother`) | 350 | presentación | Delay Roar 1ᵂ → Roar Start 1.5ᵂ → Roar End 0.5ᵂ → Rage 3ᵂ | Roar 4c/30fps/4spr; Vine Rage 3c/12fps/3spr | fluke_mother_roar, Fluke_Mother_aggressive_loop | MedRumble (del emisor) | no | — |
| Brooding Mawlek (`Mawlek Body`) | 300 | presentación | Wake Roar 2ᵂ → Roar End 0.42 | Dummy Roar 4c/15fps/4spr | mawlek_scream | MedRumble (del emisor) | sí (ROAR ENTER) | — |
| Crystal Guardian (`Mega Zombie Beam Miner`) | 280 | combate / fase | Roar 1ᵂ → Roar End 0.25 | Roar Loop 2c/12fps/2spr | radiance_laser_burst, radiance_misc_scream | BigShake + MedRumble (emisor) | no | $Crystal Rain |
| Soul Master (`Mage Lord`) | 275 | presentación | Roar 2.4ᵂ → Roar End 1ᵂ | Roar 5c/12fps/5spr | — | BigShake + MedRumble (emisor) | sí (ROAR ENTER) | — |
| Oblobble (`Mega Fat Bee`) | 260 | combate / fase | Roar Antic 0.42 → Roar 1.25ᵂ → Roar End — | Shoot 2c/12fps/2spr | dung_defender_call | MedRumble (del emisor) | no | — |
| Watcher Knight (`Black Knight`) | 220 | presentación | Roar Start 0.25 → Roar 1ᵂ | Roar 2c/16fps/2spr | hollow_knight_scream_distant, misc_rumble_impact | BigShake + MedRumble (emisor) | parcial (fija Roar Object) | $Roar Steam 1, $Roar Steam 2, Death Wave Infected |
| Zote (Coliseo) (`Zote Boss`) | 200 | combate / fase | Roar Antic 0.25 → Roar 2.5ᵂ → Roar End 0.25 → Roar Recover 1ᵂ | Roar 5c/12fps/5spr | Zote_battle_roar | MedRumble (del emisor) | no | — |
| Massive Moss Charger (`Mega Moss Charger`) | 100 | presentación | Roar 2ᵂ → Roar End 0 | Roar 4c/12fps/4spr | moss_charger_charging, mawlek_scream, moss_charger_emerge | MedRumble (del emisor) | sí (ROAR ENTER) | $Grass Roar |
| Vengefly King (`Giant Buzzer`) | 55 | presentación | Intro Roar Antic 0.33ᵂ → Intro Roar 0.92 → Roar End 0 | — | big_buzzer_scream | BigShake + MedRumble (emisor) | sí (ROAR ENTER) | — |
| Vengefly King (`Giant Buzzer`) | 55 | combate / fase | Roar Left 0.5ᵂ | — | — | BigShake + MedRumble (emisor) | no | — |
| Vengefly King (`Giant Buzzer`) | 55 | combate / fase | Roar Right 0.5ᵂ | — | — | BigShake + MedRumble (emisor) | no | — |

ᵂ = duración fijada por una acción `Wait`; sin marca = duración del clip o instantáneo. Estado que crea la onda: presentación mediana 2.4 s (rango 0.92–4.25, n=25); en combate o cambio de fase mediana 1.25 s (rango 0.5–3.75, n=11).

### 3.3 Provocaciones, gritos de ataque y enfados sin onda (M)

Estados con nombre de rugido, provocación o enfado que **no** crean la onda ni bloquean al héroe, más los «despertares» de enemigos pesados normales:

| Enemigo | Estados (s) | Clips (cuadros/fps/sprites) | Sonido | Sacudida | Objetos / partículas | Daño durante el estado |
|---|---|---|---|---|---|---|
| Hornet (`Hornet Boss`) | Flourish 1.17 | Flourish 14c/12fps/14spr | Hornet_Fight_Flourish_02 | — | — | no medido |
| `Hive Knight` | Bee Roar Antic 0.5ᵂ → Roar 1ᵂ → Roar Recover 0.2 → Roar Cooldown 0.7ᵂ | Roar Antic 2c/15fps/2spr; Roar 4c/15fps/4spr; Roar Recover 3c/15fps/3spr; Idle 5c/12fps/5spr | hive_boss_mouth_explosion_antic, HK_roar_peaking_a_bit, hive_boss_mouth_explosion | BigShake, SmallRumble | $Mouth Swarm, $Swarm Audio | no medido |
| Shade (`Hollow Shade`) | Scream Antic 1ᵂ → Scream 1ᵂ → Scream Recover 0.17 | Scream Antic 3c/12fps/3spr; Scream 4c/12fps/4spr; Scream End 2c/12fps/2spr | hero_void_scream_spell | AverageShake | $Scream Blast, $Scream Hit | Scream Hit (daño 1) |
| Winged Nosk (`Hornet Nosk`) | Acid Roar Antic 0.3ᵂ → Summon Roar 0.2ᵂ | Roar 9c/15fps/3spr | mimic_spider_scream, mimic_spider_short_scream | AverageShake | $Burst Lines | no medido |
| Flukemunga (`Fat Fluke`) | Roar 0.33 | Roar 5c/15fps/4spr | ff_startle_short_02 | — | — | no medido |
| `Grub Mimic` | Scream 1ᵂ | Idle 4c/12fps/4spr | grub_mimic_initial_roar | — | — | no medido |
| `False Knight` | Rage Begin 0 → Rage 0.25ᵂ → Rage Slam 0 → Rage End 0.75ᵂ | Rage 5c/12fps/5spr; Blank 1c/30fps/1spr; Rage 5c/12fps/5spr; Blank 1c/30fps/1spr; Idle 5c/12fps/5spr | false_knight_strike_ground | AverageShake | $Hitter, $Rage Rocks, $Rubble Fall, Dust Hit Plume R, Slam Effect R | Hitter (daño 1) |
| The Radiance (`Radiance`) | Rage1 Antic 0.33 → Rage1 Start 1ᵂ → Rage Comb 1ᵂ → Stun1 Roar 1.5ᵂ | Antic 4c/12fps/4spr; Cast 5c/12fps/5spr | radiance_misc_scream, radiance_tentacles_sucking_white | MedRumble, BigRumble | $Roar Wave Stun, Radiant Nail Comb | no medido |
| Kingsmould (`Royal Gaurd`) | Wake 1.42 | Wake 17c/12fps/7spr | dream_ghost_appear, kingsguard_intro_stomp, ruin_shield_sentry_shield_move | — | — | no medido |
| `Moss Knight` | Wake 0.42 | Wake 5c/12fps/5spr | Moss_Knight_attack_03, moss_charger_leafy_explode | EnemyKillShake | $Idle Grass 1, $Idle Grass 2, $Idle Grass 3, $Idle Grass 4, $Wake Grass A, $Wake Grass B | no medido |
| Husk Guard (`Zombie Guard`) | Wake 0.5 → Startle 0.33 | Wake 6c/12fps/6spr; Startle 4c/12fps/4spr | zombie_guard_awake | — | — | no medido |

Notas por candidato:

- **False Knight (M).** No ruge. Su «Rage» es un **ataque de furia**: `R Attack Antic` (0,7 s, clip *Attack Antic*) fija `Rages = 8` y pide 8 barriles al invocador del techo; luego repite 8 veces `Rage` (0,249 s, clip *Rage* 5c/12fps) → `Rage Slam`, y **cada mazazo** crea `Slam Effect R` y `Dust Hit Plume R`, suena `false_knight_strike_ground` y lanza `AverageShake`. Durante todo el enfado el hijo `Hitter` (daño 1; 2 en la versión de sueño) está activo: **sí hace daño y sí golpea el suelo**. Al acabar, `Rage End` 0,75 s y cambio de fase. Su caída inicial del techo (`Start Fall`) usa `BigShake`.
- **Husk Guard (`Zombie Guard`, M).** Sin rugido. Al despertar: `Wake` 0,5 s (clip 6c/12fps) y `Startle` 0,33 s (4c/12fps), ambos con `zombie_guard_awake`; sin sacudida ni bloqueo.
- **Great Husk Sentry (`Great Shield Zombie`, M).** Sin rugido ni provocación: al detectar al héroe pasa directamente a `Shield Start` (sonido + escudo).
- **Mantis Lords (M/C).** Sus FSM (`Mantis Lord`) no tienen rugido ni provocación. La reverencia desde el trono es de un objeto de escena sin `HealthManager` y no entra en este censo (C).
- **Hornet (M).** La única provocación pura: `Flourish` 1,17 s (clip de 14 cuadros a 12 fps, 14 sprites distintos), voz `Hornet_Fight_Flourish_02` y título del área. Sin onda, sin sacudida, sin bloqueo del héroe: el jugador puede moverse (I).
- **Soul Warrior (`Mage Knight`, M).** No ruge: `Wake` es instantáneo (aparece y activa sus detectores de rango).
- **Shade (`Hollow Shade`, M).** Su «Scream» es un **ataque** (el Grito Abismal del jugador): aviso 1 s, grito 1 s con `Scream Hit` (daño 1) y `AverageShake`.
- **Hive Knight (M).** Rugido de combate sin bloqueo: aviso 0,5 s → `Roar` 1 s con `BigShake` + `SmallRumble` y activa `Mouth Swarm` (enjambre de abejas; que dañe es C) → recuperación 0,2 s → enfriamiento 0,7 s. Su rugido de presentación sí crea la onda.

### 3.4 Golpe al suelo, brazos y daño durante el rugido

- **Daño (M).** Ningún estado que crea la onda activa una hitbox con `DamageHero`. Hacen daño los enfados que en realidad son ataques: False Knight (`Hitter`), Shade (`Scream Hit`), y probablemente Hive Knight (enjambre) y Radiance (`Radiant Nail Comb`, `Roar Wave Stun`) (C).
- **Golpe al suelo (M por sonido, C por imagen).** Lo indican los sonidos del propio estado: `misc_rumble_impact` (Pure Vessel, Sly, Watcher Knight), `brkn_wand_land` (White Defender), `boss_explode_clean` (Collector, intro de White Defender), `kingsguard_intro_stomp` (Kingsmould). El único que golpea el suelo con efectos medidos (polvo, onda, sacudida por golpe) es False Knight.
- **Brazos / pose (C).** Los datos solo dan nombre del clip, cuadros y sprites, no la imagen. Lo medido: los clips de rugido son **cortos y en bucle**: 2–7 cuadros a 12–30 fps (mediana 4 cuadros a 12 fps), repetidos durante el `Wait` largo. La pose la carga un clip *Roar Antic*/*Roar Start* de 1–7 cuadros (0,08–0,58 s) y la salida un *Roar End*/*Recover* de 2–9 cuadros (0,08–1 s). Dung Defender tiene el sonido `dung_defender_chest_beat_loop` (se golpea el pecho, C).

### 3.5 Sobresalto de enemigos normales al detectar al jugador (M)

Los enemigos normales **no rugen**: tienen un estado *Startle* o *Wake* corto, con su propio clip y un sonido, sin sacudida ni bloqueo (solo Moss Knight añade `EnemyKillShake` y hierba al salir del suelo).

| Enemigo | Estado | Duración (s) | Clip (cuadros/fps/sprites) | Sonido |
|---|---|---:|---|---|
| Furious Vengefly (`Angry Buzzer`) | Startle | 0.25 | Startle 3c/12fps/3spr | buzzer_startle_01, buzzer_startle_02 |
| Vengefly (`Buzzer`) | Startle | 0.33 | Startle 4c/12fps/4spr | buzzer_startle_01, buzzer_startle_02 |
| Belfly (`Ceiling Dropper`) | Startle | 1 | Idle To Dive 12c/12fps/8spr | ceiling_dropper_emerge |
| Armoured Squit (`Colosseum_Armoured_Mosquito`) | Startle | 0.33 | Startle 4c/12fps/3spr | fluke_fairy_call |
| `Colosseum_Worm` | Startle | 0.25 | Startle 3c/12fps/3spr | — |
| Flukefey (`Fluke Fly`) | Startle | 0.25 | Startle 3c/12fps/3spr | fluke_fairy_call |
| `Flukeman` | Startle | 0.42 | Startle 5c/12fps/5spr | Flukeman_startle_02, Flukeman_aggressive_loop |
| Shade (`Hollow Shade`) | Startle | 0.58 | Startle 7c/12fps/7spr | hollow_shade_startle |
| `Lesser Mawlek` | Wake | 0.5 | Rest To Run 6c/12fps/6spr | mawlek_call |
| Ooma (nucleo) (`Lil Jellyfish`) | Startle | 0.4 | Lil Startle 8c/20fps/8spr | — |
| Mantis Youth (`Mantis Flyer Child`) | Wake | 0.33 | Startle 4c/12fps/4spr | mantis_flyer_child_awake |
| Menderbug (`Mender Bug`) | Startle | 0.5 | Startle 6c/12fps/6spr | Mender_startle |
| Squit (`Mosquito`) | Startle | 0.33 | Startle 4c/12fps/4spr | fluke_fairy_call, mosquito_charge_prepare |
| Mossfly (`Moss Flyer`) | Wake | 0.5 | Appear 6c/12fps/6spr | — |
| `Moss Knight` | Wake | 0.42 | Wake 5c/12fps/5spr | Moss_Knight_attack_03, moss_charger_leafy_explode |
| Mosscreep (`Moss Walker`) | Wake | 0.5 | Appear 5c/10fps/5spr | — |
| Shrumeling (`Mushroom Baby`) | Startle | 0.42 | Startle 5c/12fps/5spr | — |
| Shrumal Warrior (`Mushroom Brawler`) | Wake | 0.5 | Wake 6c/12fps/6spr | mushroom_brawler_awaken |
| Sporg (`Mushroom Turret`) | Wake | 0.25 | Sleep to Idle 5c/20fps/5spr | dung_defender_roll_dung_ball |
| Gulka (`Plant Turret`) | Wake | 0.33 | Wake 4c/12fps/4spr | plant_turret_emerge |
| `Prayer Slug` | Startle | 0.5 | Startle 6c/12fps/6spr | flip_hopper_crawl_loop, Maggot_Startle_01 |
| Kingsmould (`Royal Gaurd`) | Wake | 1.42 | Wake 17c/12fps/7spr | dream_ghost_appear, kingsguard_intro_stomp |
| Winged Sentry (`Ruins Flying Sentry`) | Wake | 0.17 | Wall Startle 2c/12fps/2spr | Ruins_Flying_Sentry_startle_01 |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | Wake | 0.17 | Wall Startle 2c/12fps/2spr | Ruins_Flying_Sentry_startle_01 |
| Husk Sentry (`Ruins Sentry`) | Startle | 0.33 | Startle 4c/12fps/3spr | Ruins_Sentry_startle_01, Ruins_Sentry_startle_02 |
| Heavy Sentry (`Ruins Sentry Fat`) | Startle | 0.33 | Startle 4c/12fps/4spr | Ruins_Sentry_Fat_startle_01, Ruins_Sentry_Fat_startle_02 |
| Stalking Devout (`Slash Spider`) | Wake | 0.42 | Rest to Run 5c/12fps/5spr | spider_soldier_startle |
| Husk Guard (`Zombie Guard`) | Wake | 0.5 | Wake 6c/12fps/6spr | zombie_guard_awake |
| Husk Guard (`Zombie Guard`) | Startle | 0.33 | Startle 4c/12fps/4spr | zombie_guard_awake |
| Husk Hive (`Zombie Hive`) | Startle | 0.58 | Birth 7c/12fps/6spr | Royal_Zombie_death_01 |

Mediana 0.41 s (rango 0.17–1.42, n=30).

### 3.6 Lectura para *Pirata de Canaima* (propuestas, no decisiones)

- Tres escalas: **sobresalto** de enemigo normal (≈0,33 s, clip propio + sonido, sin sacudida), **rugido de combate** de jefe (≈1–1,25 s, sin bloquear o bloqueando solo cerca) y **rugido de presentación** (≈2,4 s, bloquea al pirata mirando al jefe, onda, polvo, temblor medio en bucle y título de zona).
- Reutilizar una sola pieza común (emisor de onda + temblor + bloqueo del jugador) y que cada enemigo aporte solo clip, sonido y duración.
- Las sacudidas y el temblor deben pasar por la opción de reducir vibración de cámara del proyecto.

## 4. Resumen por arquetipo con tiempos

Tiempos MEDIDOS en segundos: mediana (mínimo–máximo; n = ataques con ese tramo medido). «Aviso» = desde que empieza el ataque hasta el primer estado activo; «activo» = hitbox o movimiento de ataque; «recuperación» = hasta volver a la espera.

| Arquetipo | Tipos | Vida mediana | Ataques con tiempo | Aviso | Activo | Recuperación |
|---|---:|---:|---:|---|---|---|
| caminante | 26 | 20 | 13 | 0.42 (0.30–0.75; n=13) | 0.08 (0.00–1.83; n=11) | 0.50 (0.17–0.79; n=10) |
| embestida | 17 | 20 | 8 | 0.42 (0.17–1.25; n=8) | 0.30 (0.00–2.25; n=9) | 0.10 (0.08–1.00; n=7) |
| saltador | 5 | 45 | 4 | 0.00 (0.00–0.25; n=4) | 0.00 (0.00–0.00; n=3) | 0.13 (0.13–0.13; n=1) |
| volador_perseguidor | 21 | 15 | 1 | 0.58 (0.58–0.58; n=1) | 0.15 (0.15–0.15; n=1) | 0.83 (0.83–0.83; n=1) |
| volador_dispara | 13 | 35 | 18 | 0.50 (0.33–0.77; n=18) | 0.25 (0.00–1.80; n=17) | 0.75 (0.50–2.00; n=8) |
| torreta | 5 | 18 | 2 | 0.33 (0.25–0.42; n=2) | 0.12 (0.08–0.17; n=2) | — |
| escudo | 4 | 57.5 | 6 | 0.42 (0.00–0.50; n=6) | 0.17 (0.04–0.95; n=5) | 0.60 (0.40–0.83; n=5) |
| enterrado | 4 | 32.5 | 2 | 0.50 (0.50–0.50; n=2) | 0.00 (0.00–0.00; n=3) | — |
| invocador | 4 | 47.5 | 5 | 0.25 (0.20–0.34; n=5) | 0.00 (0.00–0.20; n=5) | 0.27 (0.27–0.27; n=1) |
| kamikaze | 6 | 3 | 0 | — | — | — |
| pesado | 10 | 72 | 20 | 0.52 (0.08–1.08; n=20) | 0.10 (0.04–1.00; n=16) | 0.67 (0.17–0.83; n=17) |
| minijefe | 4 | 190 | 8 | 0.42 (0.08–0.67; n=8) | 0.50 (0.25–1.08; n=5) | 0.45 (0.25–0.60; n=6) |
| jefe | 50 | 360 | 196 | 0.33 (0.00–2.00; n=196) | 0.30 (0.00–4.50; n=119) | 0.33 (0.00–4.00; n=103) |
| fauna | 8 | 1 | 1 | 0.33 (0.33–0.33; n=1) | 0.10 (0.10–0.10; n=1) | — |
| fauna/no hostil | 2 | 0 | 0 | — | — | — |
| otro | 4 | 60 | 1 | 0.77 (0.77–0.77; n=1) | 0.25 (0.25–0.25; n=1) | 0.50 (0.50–0.50; n=1) |
| varios | 11 | 100 | 7 | 0.25 (0.08–0.50; n=7) | 0.00 (0.00–4.50; n=8) | — |

Señales de aviso (M, % de ataques del arquetipo que las tienen): cambio de animación al empezar en casi todos (84–100 %); **sonido** en el 89 % de las embestidas, 60 % de los caminantes, 71 % de los escudos y ~50 % de pesados y voladores que disparan; **se detiene** antes de atacar en el 93 % de los caminantes, 78 % de las embestidas y 70 % de los pesados; **gira hacia el héroe** en el 40 % de los caminantes y en un tercio de los jefes. Ningún aviso usa destello.

Por arquetipo (cómo avisa → cómo se castiga):

| Arquetipo | Cómo avisa | Cómo se castiga |
|---|---|---|
| Caminante que patrulla | M: se para, clip de aviso ~0,42 s, sonido en 6 de cada 10 | M: recuperación ~0,5 s tras un golpe cortísimo (~0,08 s). C: se le golpea por la espalda o tras su golpe |
| Embestida / carga | M: se para y suena (89 %), aviso ~0,42 s | M: la carga dura ~0,3 s o hasta chocar (evento); recuperación corta (~0,1 s) salvo los grandes (1 s). C: saltar por encima y golpear al frenar |
| Saltador | M: aviso casi nulo (0–0,25 s); el salto acaba por evento | C: golpear al aterrizar |
| Volador perseguidor | M: casi sin ataques propios: daño por contacto | C: golpe directo; recoil lo aleja |
| Volador que dispara | M: aviso ~0,5 s, recuperación ~0,75 s | M/C: ventana larga tras el disparo para acercarse |
| Torreta / fijo | M: aviso ~0,33 s, sin recuperación medida | C: esquivar el patrón y golpear entre ráfagas |
| Escudo / bloqueo | M: aviso ~0,42 s con sonido (71 %), recuperación ~0,6 s; bloquea con `SetInvincible` direccional | M: tras bloquear contraataca (Block → Attack); C: golpear por detrás/arriba o tras su ataque |
| Enterrado / emboscada | M: aviso ~0,5 s (sale del suelo, sonido) | C: castigar al salir, antes de que se entierre |
| Invocador | M: aviso ~0,25 s, se para (80 %) | C: matarlo mientras invoca |
| Kamikaze | M: sin cadena de ataque medida (explota al morir o al tocar) | C: matarlo a distancia o esquivar la explosión |
| Pesado con arma | M: aviso ~0,52 s (hasta 1,08), golpe muy corto ~0,1 s, recuperación ~0,67 s | M: la recuperación es la ventana; C: salir del alcance y volver |
| Minijefe | M: aviso ~0,42 s, activo ~0,5 s, recuperación ~0,45 s | C: aprender el patrón |
| Jefe | M: aviso ~0,33 s (0–2 s), activo ~0,3 s, recuperación ~0,33 s (n≈200) | C: ventanas tras ataques largos y tras aturdirlo |

## 5. Bloqueo, escudo y parada

Mecanismo (M, `HealthManager.IsBlockingByDirection`): un enemigo bloquea cuando la FSM pone `SetInvincible` con `Invincible = true`. Con `InvincibleFromDirection = 0` bloquea todo; si no, solo los golpes que viajan en ciertas direcciones (0 = el golpe va hacia la derecha, 1 = hacia arriba, 2 = hacia la izquierda, 3 = hacia abajo): **1** →derecha, **2** ↑ desde abajo, **3** ←izquierda, **4** ↓ desde arriba (pogo), **5** → y ↑, **6** ← y ↑, **7** ↑ y ↓, **8** → ↑ ↓, **9** ← ↑ ↓, **10** → y ↓, **11** ← y ↓. Al bloquear, el enemigo recibe el evento `BLOCKED HIT` y el héroe rebota. Los estados `Blocked Hit` y `NailParryRecover` que aparecen en casi todos los enemigos con aguijón son el **choque de aguijones** genérico, no un escudo.

| Enemigo | Vida | Cómo bloquea (M) | Qué hace después (M) |
|---|---:|---|---|
| Husk Warrior (`Zombie Shield`) | 15 | Escudo alto/bajo según la altura del héroe: `Shield Left/Right Low` dir 5/6 (frente + desde abajo); también durante el aviso de sus ataques | `Block Low/High` → contraataque |
| Great Husk Sentry (`Great Shield Zombie`) | 170 | Igual, 4 estados de escudo (izq./der. × alto/bajo); levanta escudo al detectar al héroe | `Block Low` 0,2 s → *Attack 1*; `Block High` 0,2 s → *Attack U* |
| Shielded Fool (`Colosseum_Shield_Zombie`) | 65 | Igual que Husk Warrior | contraataque |
| Moss Knight | 50 | Mismos estados de escudo (hoja) | contraataque |
| Stalking Devout (`Slash Spider`) | 100 | Escudos laterales `L/R Shielded`, `Shield Off` | — |
| Oro y Mato (`Oro`, `Mato`) | 500 / 1000 | Estado `Block` / `End Block` | contraataque |
| Hollow Knight / Pure Vessel | 1000 / 1600 | `Counter Dir` dir 8/9 (todo salvo la espalda) y `Blocked Left/Right/Up/Down` | contraataque (parada) |
| Durandoo / Duranda (`Acid Walker` / `Acid Flyer`) | 30 | Valor inicial dir 4 / 7: caparazón invulnerable desde arriba (y abajo) | — |
| Glimback (`Crystal Crawler`) | 35 | dir 4 inicial; dir 10/11 al girar | — |
| Shrumal Warrior (`Mushroom Brawler`) | 80 | dir 4 al despertar | — |

## 6. Pesados con dos ataques (ligero y fuerte)

Tiempos M en segundos (aviso / activo / recuperación); «—» = acaba por evento.

| Enemigo | Ataque ligero | Ataque fuerte | Cómo elige (M) |
|---|---|---|---|
| **Husk Guard** (`Zombie Guard`, 70) | **Maza**: aviso 0,5 (clip *Anticipate* 6c/12fps + 3 sonidos de preparación) → golpe 0,2 (`Swipe`, daño 2) → retroceso 0,14 (onda de polvo, `AverageShake`) → enfriamiento 0,21 | **Pisotón saltando**: aviso 0,35 (*Stomp Antic*) → salto (*Stomp Jump* 0,33 + vuelo hasta tocar suelo) → aterrizaje 0,5 (`Shockwave Wave` por el suelo + `AverageShake`) → enfriamiento 0,4 + 0,21 | `SendRandomEvent` con límite de repeticiones seguidas (contadores comparados con 4 y con 2); si el héroe salta encima al girarse, maza |
| **Great Husk Sentry** (`Great Shield Zombie`, 170) | **Tajo arriba** *Attack U*: aviso 0,58 → 0,05 → recuperación 0,21 | **Combo** *Attack 1*: aviso 0,58 → tajo 0,1 → recuperación 0,25 → (al azar) doble tajo 0,05 + 0,056 → recuperación 0,67 | Tras bloquear alto → arriba; bajo → combo |
| **Heavy Sentry** (`Ruins Sentry Fat`, 35) | **Golpe**: 0,42 / 0,04 / 0,58 | **Carga**: 0,53 / 1,0 / 0,79 (y salto: 0,33 / — / 0,6) | por distancia |
| **Mantis Warrior** (`Mantis Heavy`, 74) | **Tajo arriba**: 0,35 / 0,10 / 0,58 | **Tajo**: 0,58 / 0,22 / 0,83 (también salto 0,42 / 0,25 y tajo descendente) | por posición del héroe |
| **Husk Warrior** (`Zombie Shield`, 15) | *Attack 1*: 0,5 / 0,17 / 0,6 | *Attack 3* (estocada larga): 0,42 / 0,95 / 0,4 | por distancia |
| **Shielded Fool** (`Colosseum_Shield_Zombie`, 65) | *Attack 1*: 0,42 / 0,14 / 0,6 | *Attack 3*: 0,33 / 0,89 / 0,83 | por distancia |
| **Soul Warrior** (`Mage Knight`, 180) | Tajo: activo 0,32 | Pisotón: aviso 0,44, recup. 0,4; disparo 0,5 / 0,5 / 0,25 | por rango |

Patrón común (M): el ataque fuerte tiene **aviso igual o algo más largo** (+0,1–0,2 s), **activo mucho más largo** (carga, combo o salto) y **más recuperación** (+0,2–0,3 s), y casi siempre añade un efecto de suelo con `AverageShake`. El ligero es un golpe de 0,04–0,2 s tras ~0,4–0,5 s de aviso.

Tabla completa de ataques medidos de pesados, escudos y minijefes:

| Tipo | Vida | Ataque | Aviso | Activo | Recuperación | Señales de aviso |
|---|---:|---|---:|---:|---:|---|
| Colosseum_Miner | 80 | Attack | 1.08 | 0.07 | 0.42 | anim:Attack, se_detiene, encara_heroe, anim:Slash Antic |
| Colosseum_Shield_Zombie | 65 | Attack 3 | 0.33 | 0.89 | 0.83 | anim:Attack3 A1, sonido:col_shield_04, sonido:col_shield_06 |
| Colosseum_Shield_Zombie | 65 | Attack 1 | 0.42 | 0.14 | 0.6 | anim:Attack1 A, sonido:col_shield_04, sonido:col_shield_06 |
| Colosseum_Worm | 91 | Single | 0.54 | 0.04 | 0.71 | anim:Attack |
| Colosseum_Worm | 91 | Jump | 0.33 | — | 0.71 | encara_heroe, anim:Jump Antic, sonido:Col_worm_leap_01, sonido:Col_worm_leap_02 |
| Colosseum_Worm | 91 | Charge | 0.53 | 1 | 0.62 | se_detiene, anim:Charge Antic, sonido:Col_worm_charge_01, sonido:Col_worm_charge_09 |
| Gate Mantis | 20 | Attack | 0.67 | 0.1 | 0.67 | anim:Attack Antic, activa:Head Box F, se_detiene |
| Gate Mantis | 20 | Up | 0.25 | 0.05 | 0.67 | anim:Up Attack Antic, se_detiene |
| Great Shield Zombie | 170 | Attack 1 | 0.58 | 0.46 | 0.67 | anim:Attack1 Antic, sonido:Ruins_Great_Shield_Sentry_attack_01, sonido:Ruins_Great_Shield_Sentry_attack_02 |
| Great Shield Zombie | 170 | Attack U | 0.58 | 0.05 | 0.21 | anim:AttackU Antic, sonido:Ruins_Great_Shield_Sentry_attack_01, sonido:Ruins_Great_Shield_Sentry_attack_02 |
| Mage Knight | 180 | Shoot | 0.5 | 0.5 | 0.25 | sonido:mage_knight_magic_prepare, anim:Cast |
| Mage Knight | 180 | Shoot | — | 0.5 | 0.25 | se_detiene, encara_heroe, sonido:mage_knight_magic_prepare, anim:Cast |
| Mage Knight | 180 | Slash | — | 0.32 | — | se_detiene, encara_heroe, anim:Attack Antic |
| Mage Knight | 180 | Stomp | 0.44 | — | 0.4 | se_detiene, anim:Stomp Antic |
| Mantis | 20 | Attack | 0.67 | 0.1 | 0.67 | anim:Attack Antic, activa:Head Box F, se_detiene |
| Mantis | 20 | Up | 0.25 | 0.05 | 0.67 | anim:Up Attack Antic, se_detiene |
| Mantis Heavy | 74 | Attack | 0.58 | 0.22 | 0.83 | anim:Attack Antic, se_detiene |
| Mantis Heavy | 74 | Up | 0.35 | 0.1 | 0.58 | anim:Up Attack Antic, se_detiene |
| Mantis Heavy | 74 | Jump | 0.42 | 0.25 | — | encara_heroe, se_detiene, anim:Jump Antic |
| Mantis Heavy | 74 | DSlash | 0.08 | — | 0.58 | anim:DSlash Antic, se_detiene |
| Mega Fat Bee | 260 | Attack | 0.67 | — | 0.5 | anim:Shoot Antic, sonido:centipede_prepare |
| Mega Fat Bee | 260 | R | 0.52 | — | 0.5 | anim:Shoot Antic, sonido:centipede_prepare |
| Moss Knight | 50 | Attack 1 | 0 | — | — | anim:, anim:None, sonido:moss_knight_rustle, sonido:Moss_Knight_attack_04 |
| Moss Knight | 50 | Shoot | — | — | — | sonido:moss_knight_spit |
| Moss Knight | 50 | Attack 2 | 0.42 | 0.04 | 0.75 | anim:Slash 2, anim:Slash 2 Effect, anim:None, sonido:moss_knight_rustle, sonido:Moss_Knight_attack_02 |
| Pale Lurker | 200 | Walljump | 0.08 | — | — | anim:Wallhop Antic |
| Pale Lurker | 200 | Hopthrow | 0.17 | — | — | anim:Throw Antic |
| Pale Lurker | 200 | Throw Up | 0.17 | 0.25 | — | anim:Throw Antic |
| Pale Lurker | 200 | Slash | 0.4 | 1.08 | 0.6 | anim:Slash Antic, sonido:Lurker_startle_06, sonido:Lurker_startle_07 |
| Royal Gaurd | 170 | Slash | 0.58 | 0.72 | 0.17 | sonido:ruin_shield_sentry_prepare, se_detiene, encara_heroe, anim:Attack Slash Antic |
| Ruins Sentry Fat | 35 | Single | 0.42 | 0.04 | 0.58 | anim:Attack, sonido:Ruins_Sentry_Fat_attack_01, sonido:Ruins_Sentry_Fat_attack_02 |
| Ruins Sentry Fat | 35 | Jump | 0.33 | — | 0.6 | encara_heroe, anim:Jump Antic, sonido:Ruins_Sentry_Fat_attack_01, sonido:Ruins_Sentry_Fat_attack_02 |
| Ruins Sentry Fat | 35 | Charge | 0.53 | 1 | 0.79 | sonido:ruin_fat_sentry_prepare, se_detiene, anim:Charge Antic |
| Zombie Guard | 70 | Anticipate | 0.5 | 0.2 | — | sonido:zombie_guard_club_prepare, sonido:zombie_guard_club_prepare_2, anim:Anticipate, se_detiene |
| Zombie Guard | 70 | Stomp | 0.35 | — | — | sonido:zombie_guard_club_prepare, sonido:zombie_guard_club_prepare_2, anim:Stomp Antic, se_detiene |
| Zombie Shield | 15 | Attack 3 | 0.42 | 0.95 | 0.4 | anim:Attack3 A1 |
| Zombie Shield | 15 | Attack 1 | 0.5 | 0.17 | 0.6 | anim:Attack1 A |

## 7. Tabla de todos los tipos

194 tipos. Vida = la más frecuente fuera de Godhome. Fuente del arquetipo: M = medido, C = conocimiento general. «Estados FSM» = estados de la FSM principal.

| Tipo (nombre normalizado) | Diario | Vida | Arquetipo | Fuente | Estados FSM | Ataques detectados | Escenas |
|---|---|---:|---|---|---:|---|---:|
| Lesser Mawlek | LesserMawlek | 60 | caminante | C | 13 | Slash, Spit | 1 |
| Garden Zombie | GardenZombie | 44 | caminante | M | 13 | — | 4 |
| Bursting Zombie | BurstingZombie | 40 | caminante | C | 8 | — | 8 |
| Crystal Crawler | CrystalCrawler | 35 | caminante | C | 10 | — | 8 |
| Acid Walker | AcidWalker | 30 | caminante | C | 9 | — | 4 |
| Flip Hopper | FlipHopper | 30 | caminante | M | 12 | — | 4 |
| Royal Zombie Fat | RoyalPlumper | 30 | caminante | C | 9 | Charge | 8 |
| Spitting Zombie | SpittingZombie | 30 | caminante | C | 9 | Attack | 6 |
| Flukeman | Flukeman | 25 | caminante | C | 12 | — | 5 |
| Ruins Sentry | Sentry | 25 | caminante | C | 52 | Single, Trip 1, Trip 2, Trip 3 | 14 |
| Zombie Miner | ZombieMiner | 25 | caminante | C | 39 | Slash | 8 |
| Zombie Myla | ZombieMiner | 25 | caminante | C | 41 | Slash | 1 |
| Abyss Crawler | AbyssCrawler | 20 | caminante | C | 0 | — | 5 |
| Royal Zombie | RoyalDandy | 20 | caminante | C | 9 | Charge | 9 |
| Royal Zombie Coward | RoyalCoward | 20 | caminante | C | 16 | Anticipate | 9 |
| Zombie Spider | SpiderCorpse | 18 | caminante | C | 26 | — | 2 |
| Flukeman Bot | Crawler | 15 | caminante | C | 11 | — | prefab |
| Mines Crawler | MinesCrawler | 15 | caminante | C | 24 | Attack | 7 |
| Mossman_Shaker | MossmanShaker | 15 | caminante | C | 9 | Attack | 7 |
| Tiny Spider | MiniSpider | 15 | caminante | C | 4 | — | 4 |
| Zombie Fungus | FungifiedZombie | 15 | caminante | C | 8 | Attack | 3 |
| Fung Crawler | FungCrawler | 12 | caminante | C | 0 | — | 8 |
| Moss Walker | MossWalker | 10 | caminante | C | 25 | — | 16 |
| Climber | Climber | 8 | caminante | C | 0 | — | 10 |
| Crawler | Crawler | 8 | caminante | C | 5 | — | 10 |
| Mushroom Baby | MushroomBaby | 5 | caminante | C | 15 | — | 6 |
| Fat Fluke | FatFluke | 150 | embestida | C | 9 | — | 1 |
| Big Bee | BigBee | 100 | embestida | C | 27 | — | 3 |
| Mushroom Brawler | MushroomBrawler | 80 | embestida | C | 21 | Smash, Spit | 3 |
| Bee Stinger | BeeStinger | 65 | embestida | C | 24 | Antic | 5 |
| Colosseum_Armoured_Roller | ColRoller | 65 | embestida | C | 19 | — | prefab |
| Grave Zombie | Mummy | 45 | embestida | C | 14 | Anticipate | 1 |
| Colosseum_Armoured_Mosquito | ColMosquito | 40 | embestida | C | 23 | — | prefab |
| Moss Knight Fat | MossKnightFat | 25 | embestida | C | 25 | — | 1 |
| Mushroom Roller | MushroomRoller | 20 | embestida | C | 19 | Jump | 5 |
| Moss Charger | MossCharger | 15 | embestida | C | 33 | — | 3 |
| Mossman_Runner | MossmanRunner | 15 | embestida | C | 14 | Anticipate | 5 |
| Roller | Roller | 15 | embestida | C | 19 | — | 2 |
| Spawn Roller v2 | Roller | 15 | embestida | C | 19 | — | prefab |
| Zombie Barger | ZombieBarger | 15 | embestida | C | 15 | Anticipate | 13 |
| Zombie Hornhead | ZombieHornhead | 15 | embestida | C | 15 | Anticipate | 21 |
| Zombie Runner | ZombieRunner | 15 | embestida | C | 15 | Anticipate | 18 |
| Mosquito | Mosquito | 10 | embestida | C | 29 | — | 7 |
| Giant Hopper | GiantHopper | 130 | saltador | C | 15 | Jump Alert | 5 |
| Hopper | Hopper | 50 | saltador | C | 18 | — | 8 |
| Colosseum Grass Hopper | ColHopper | 45 | saltador | C | 9 | Jump | prefab |
| Grass Hopper | GrassHopper | 30 | saltador | C | 9 | Jump | 2 |
| Zombie Leaper | ZombieLeaper | 15 | saltador | C | 11 | Anticipate | 9 |
| Colosseum_Flying_Sentry | ColFlyingSentry | 70 | volador_perseguidor | C | 12 | — | prefab |
| Angry Buzzer | AngryBuzzer | 40 | volador_perseguidor | C | 8 | — | 11 |
| Blow Fly | BlowFly | 40 | volador_perseguidor | M | 6 | — | 4 |
| Acid Flyer | AcidFlyer | 30 | volador_perseguidor | C | 7 | — | 1 |
| Spider Flyer | SpiderFlyer | 30 | volador_perseguidor | C | 19 | — | 3 |
| Inflater | Inflater | 25 | volador_perseguidor | C | 15 | — | 7 |
| Ruins Flying Sentry | FlyingSentrySword | 25 | volador_perseguidor | C | 23 | — | 12 |
| Shade Sibling | — | 25 | volador_perseguidor | C | 26 | — | 2 |
| Bee Hatchling | BeeHatchling | 20 | volador_perseguidor | C | 12 | — | 9 |
| Hiveling | BeeHatchling | 20 | volador_perseguidor | C | 15 | — | 3 |
| Mantis Flyer Child | MantisFlyerChild | 15 | volador_perseguidor | C | 20 | Attack | 4 |
| Moss Flyer | MossFlyer | 15 | volador_perseguidor | C | 10 | — | 12 |
| Parasite Balloon | OrangeBalloon | 15 | volador_perseguidor | C | 14 | — | 2 |
| Fluke Fly | Flukefly | 13 | volador_perseguidor | C | 17 | — | 8 |
| Mage Balloon | MageBalloon | 13 | volador_perseguidor | C | 20 | — | 5 |
| Mage Blob | MageBlob | 13 | volador_perseguidor | C | 13 | — | 5 |
| Fungoon Baby | FungoonBaby | 10 | volador_perseguidor | C | 6 | — | 8 |
| White Palace Fly | Crawler | 10 | volador_perseguidor | C | 8 | — | 5 |
| Buzzer | Buzzer | 8 | volador_perseguidor | C | 15 | — | 19 |
| Fly | Bouncer | 8 | volador_perseguidor | C | 23 | — | 4 |
| Hatcher Baby | Hatchling | 5 | volador_perseguidor | C | 11 | — | 4 |
| Flamebearer Large | — | 100 | volador_dispara | C | 65 | Dash, Pillar, Shoot | prefab |
| Electric Mage | ElectricMage | 80 | volador_dispara | C | 14 | — | 1 |
| Flamebearer Med | FlameBearerMed | 80 | volador_dispara | C | 65 | Dash, Pillar, Shoot | prefab |
| Flamebearer Small | — | 50 | volador_dispara | C | 65 | Dash, Pillar, Shoot | prefab |
| Mantis Heavy Flyer | MantisHeavyFlyer | 45 | volador_dispara | C | 14 | Shoot | 8 |
| Mage | Mage | 35 | volador_dispara | C | 25 | Attack | 5 |
| Super Spitter | SuperSpitter | 35 | volador_dispara | C | 20 | Fire | 6 |
| Crystal Flyer | CrystalFlyer | 25 | volador_dispara | C | 6 | Antic | 8 |
| Ruins Flying Sentry Javelin | FlyingSentryJavelin | 25 | volador_dispara | C | 22 | Charge, Throw | 9 |
| Fungus Flyer | FungusFlyer | 15 | volador_dispara | C | 10 | Spit | 8 |
| Spitter | Spitter | 15 | volador_dispara | C | 18 | Fire | 6 |
| Fat Fly | BlobFlyer | 10 | volador_dispara | C | 27 | Attack | 2 |
| Hollow Shade | JarCollector | 10 | volador_dispara | C | 62 | Cast | prefab |
| Mawlek Turret | MawlekTurret | 135 | torreta | C | 5 | — | 1 |
| Mushroom Turret | MushroomTurret | 25 | torreta | C | 8 | Attack | 8 |
| Spider Mini | ShootSpider | 18 | torreta | C | 42 | — | 10 |
| Crystallised Lazer Bug | LaserBug | 15 | torreta | C | 7 | — | 4 |
| Plant Turret | PlantShooter | 10 | torreta | C | 11 | Shoot | 3 |
| Cap Hit | — | 99 | escudo | M | 4 | — | 3 |
| Colosseum_Shield_Zombie | ColShield | 65 | escudo | C | 32 | Attack 1, Attack 3 | prefab |
| Moss Knight | MossKnight | 50 | escudo | C | 49 | Attack 1, Attack 2, Shoot | 3 |
| Zombie Shield | ZombieShield | 15 | escudo | C | 25 | Attack 1, Attack 3 | 2 |
| Slash Spider | SlashSpider | 100 | enterrado | C | 35 | — | 4 |
| Grub Mimic | GrubMimic | 45 | enterrado | C | 10 | — | 2 |
| Baby Centipede | BabyCentipede | 20 | enterrado | C | 41 | Leap, Wall | 8 |
| Plant Trap | SnapperTrap | 16 | enterrado | C | 10 | — | 7 |
| Blocker | Blocker | 60 | invocador | C | 25 | Shot | 3 |
| Zombie Hive | ZombieHive | 60 | invocador | C | 27 | Jump, Left, Right | 3 |
| Centipede Hatcher | CentipedeHatcher | 35 | invocador | C | 14 | — | 2 |
| Hatcher | Hatcher | 20 | invocador | C | 13 | Fire | 4 |
| Bursting Bouncer | BurstingBouncer | 40 | kamikaze | C | 26 | — | 2 |
| Bursting Bouncer Recycle Variant | BurstingBouncer | 40 | kamikaze | C | 26 | — | prefab |
| Ceiling Dropper | CeilingDropper | 5 | kamikaze | C | 8 | — | 16 |
| Jellyfish | Jellyfish | 1 | kamikaze | C | 11 | — | 9 |
| Jellyfish Baby | JellyCrawler | 1 | kamikaze | C | 3 | — | 8 |
| Lil Jellyfish | Dummy | 1 | kamikaze | C | 4 | — | prefab |
| Great Shield Zombie | GreatShieldZombie | 170 | pesado | C | 24 | Attack 1, Attack U | 6 |
| Royal Gaurd | RoyalGuard | 170 | pesado | C | 26 | Slash | 3 |
| Colosseum_Worm | ColWorm | 91 | pesado | M | 33 | Charge, Jump, Single | prefab |
| Colosseum_Miner | ColMiner | 80 | pesado | C | 24 | Attack | 2 |
| Mantis Heavy | HeavyMantis | 74 | pesado | C | 33 | Attack, DSlash, Jump, Up | 3 |
| Zombie Guard | ZombieGuard | 70 | pesado | C | 48 | Anticipate, Stomp | 2 |
| Ruins Sentry Fat | SentryFat | 35 | pesado | C | 40 | Charge, Jump, Single | 7 |
| Zombie Beam Miner | BeamMiner | 35 | pesado | C | 15 | — | 5 |
| Gate Mantis | Mantis | 20 | pesado | C | 25 | Attack, Up | 1 |
| Mantis | Mantis | 20 | pesado | C | 25 | Attack, Up | 5 |
| Mega Fat Bee | Oblobble | 260 | minijefe | C | 44 | Attack, R | 2 |
| Pale Lurker | PaleLurker | 200 | minijefe | C | 50 | Hopthrow, Slash, Throw Up, Walljump | 1 |
| Mage Knight | MageKnight | 180 | minijefe | C | 42 | Shoot, Slash, Stomp | 5 |
| Mega Moss Charger | MegaMossCharger | 100 | minijefe | C | 35 | — | 2 |
| Shell | — | 9999 | jefe | M | 8 | — | 4 |
| Absolute Radiance | — | 3000 | jefe | C | 211 | A1 Cast, A2 Cast, Antic, Intro, Knight Break … | 1 |
| Radiance | — | 3000 | jefe | C | 190 | A1 Cast, A2 Cast, Abyss, Antic, Intro … | 1 |
| HK Prime | HollowKnightPrime | 1600 | jefe | C | 145 | At Hero, CS, Dash, Dstab, Jump … | 1 |
| White Defender | WhiteDefender | 1600 | jefe | C | 96 | Air Dive, G Slam, RJ, Throw 1 | 2 |
| Nightmare Grimm Boss | Hornet | 1500 | jefe | C | 120 | AD, Balloon, FB, GD, Slash … | 2 |
| Grey Prince | GreyPrince | 1200 | jefe | C | 111 | Charge, JS, Jump, Spit, Stomp | 2 |
| Lost Kin | InfectedKnight | 1200 | jefe | C | 76 | Dash, Dstab, Evade, Jump, Jump 2 … | 2 |
| Hollow Knight Boss | Dummy | 1000 | jefe | C | 211 | At Hero, CS, Chest Shot, Dash, Dstab … | 1 |
| Mato | Dummy | 1000 | jefe | C | 130 | Combo 1, Combo 2, Dash, Dstab, Jump … | 1 |
| Sheo Boss | Paintmaster | 950 | jefe | C | 92 | Dash, Dstab, Jump, Jump 2, Jump 3 … | 1 |
| Dream Mage Lord | Dummy | 900 | jefe | C | 80 | Charge, Shot | 2 |
| Hive Knight | HiveKnight | 800 | jefe | C | 67 | Dash, Glob 1, Jump, L, R | 2 |
| Mantis Traitor Lord | TraitorLord | 800 | jefe | C | 63 | Attack, DSlash, Jump, Sickle, Slam … | 2 |
| Sly Boss | Nailsage | 800 | jefe | C | 144 | BSlash, BSlash 2, Cyc Jump, Jump, Rage Slash … | 1 |
| Grimm Boss | Hornet | 750 | jefe | C | 124 | AD, Balloon, FB, GD, Slash … | 2 |
| Hornet Nosk | Dummy | 750 | jefe | C | 33 | Acid Roar, Roof, Swoop | 1 |
| Jar Collector | JarCollector | 750 | jefe | C | 90 | Jump, Lunge, Return | 3 |
| Mantis Lord S3 | Dummy | 750 | jefe | C | 59 | Dash, Throw, Throw 2 | 1 |
| Dung Defender | DungDefender | 700 | jefe | C | 93 | RJ, Throw 1 | 2 |
| Mimic Spider | MimicSpider | 680 | jefe | C | 65 | Fall, Jump, RS Jump, Roof, Spit | 3 |
| Lancer | Dummy | 600 | jefe | C | 14 | Aim, First | 2 |
| Infected Knight | InfectedKnight | 525 | jefe | C | 127 | Dash, Dstab, Evade, Jump, Jump 2 … | 2 |
| Oro | Dummy | 500 | jefe | C | 130 | Combo 1, Combo 2, Dash, Dstab, Jump … | 1 |
| Lobster | LobsterLancer | 450 | jefe | C | 24 | RC, Spit | 2 |
| False Knight Dream | Dummy | 360 | jefe | C | 121 | JA, JA 2, Jump, R Attack, Rage Jump … | 2 |
| Dream Mage Lord Phase2 | Dummy | 350 | jefe | C | 53 | Shot | 2 |
| Fluke Mother | FlukeMother | 350 | jefe | C | 17 | Antic | 2 |
| Mawlek | Mawlek | 300 | jefe | C | 34 | Swipe | prefab |
| Mawlek Body | Mawlek | 300 | jefe | C | 40 | Swipe | 3 |
| Mega Jellyfish | MegaJellyfish | 300 | jefe | C | 40 | Slash | 3 |
| Mega Zombie Beam Miner | MegaBeamMiner | 280 | jefe | C | 38 | Jump | 2 |
| Mage Lord | Dummy | 275 | jefe | C | 87 | Charge, Shot | 2 |
| Hornet Boss | Hornet | 225 | jefe | C | 88 | ADash, GDash, Jump, Re, Run … | 4 |
| Black Knight | Dummy | 220 | jefe | C | 59 | Aim, Charge, Slash | 2 |
| Mantis Lord | Dummy | 210 | jefe | C | 59 | Dash, Throw, Throw 2 | 3 |
| Ghost Warrior Galien | GhostGalien | 200 | jefe | C | 41 | — | 2 |
| Ghost Warrior Hu | GhostHu | 200 | jefe | C | 70 | Ring | 2 |
| Ghost Warrior Markoth | GhostMarkoth | 200 | jefe | C | 49 | — | 4 |
| Ghost Warrior Marmu | GhostMarmu | 200 | jefe | C | 31 | Antic | 3 |
| Ghost Warrior No Eyes | GhostNoEyes | 200 | jefe | C | 61 | Antic | 3 |
| Ghost Warrior Slug | GhostAladar | 200 | jefe | C | 59 | Antic | 3 |
| Ghost Warrior Xero | GhostXero | 200 | jefe | C | 55 | Spin | 3 |
| Zote Boss | Zote | 200 | jefe | C | 26 | Attack, Jump | 1 |
| Mantis Lord S1 | Dummy | 160 | jefe | C | 59 | Dash, Throw, Throw 2 | 3 |
| Mantis Lord S2 | Dummy | 160 | jefe | C | 59 | Dash, Throw, Throw 2 | 3 |
| Mage Lord Phase2 | MageLord | 110 | jefe | C | 41 | Shot | 2 |
| Giant Fly | BigFly | 90 | jefe | C | 53 | Charge | 3 |
| False Knight | FalseKnight | 65 | jefe | C | 133 | Esc Jump, JA, JA 2, Jump, R Attack … | 2 |
| Giant Buzzer | BigBuzzer | 55 | jefe | C | 25 | Swoop | 4 |
| Gorgeous Husk | GorgeousHusk | 220 | fauna | C | 9 | Charge | 1 |
| Egg Sac | EggSac | 20 | fauna | C | 0 | — | 10 |
| Enemy | WhiteRoyal | 5 | fauna | C | 2 | — | 5 |
| Lazy Flyer Enemy | LazyFlyer | 1 | fauna | C | 8 | — | 2 |
| Mender Bug | MenderBug | 1 | fauna | C | 12 | — | 1 |
| Pigeon | Pigeon | 1 | fauna | C | 13 | — | 8 |
| Prayer Slug | PrayerSlug | 1 | fauna | C | 14 | — | 1 |
| fluke_baby | Crawler | 1 | fauna | C | 0 | — | 2 |
| Real Bat | — | 0 | fauna/no hostil | M | 17 | — | 4 |
| Tinger | — | 0 | fauna/no hostil | M | 0 | — | 2 |
| Dummy Mantis | HeavyMantis | 999999 | otro | C | 9 | — | 1 |
| Blobble | Blobble | 70 | otro | M | 27 | Attack | prefab |
| Head | — | 60 | otro | M | 2 | — | 4 |
| Corpse Garden Zombie | Dummy | 20 | otro | M | 0 | — | prefab |
| Zote Crew Fat | — | 190 | varios | C | 24 | Jump | 1 |
| Zote Crew Tall | — | 150 | varios | C | 34 | Attack, Jump | 1 |
| Zote Thwomp | — | 150 | varios | C | 14 | Shake | 1 |
| Zote Crew Normal | — | 120 | varios | C | 34 | Attack, Jump | 1 |
| Zote Fluke | — | 100 | varios | C | 10 | — | 1 |
| Zote Salubra | — | 100 | varios | C | 10 | — | 1 |
| Zote Turret | — | 100 | varios | C | 12 | Antic | 1 |
| Ordeal Zoteling | Crawler | 60 | varios | C | 26 | Hopper | 1 |
| Zote Balloon | Crawler | 30 | varios | C | 12 | — | 3 |
| Zote Balloon Ordeal | Crawler | 30 | varios | C | 11 | — | 1 |
| Zoteling | Crawler | 20 | varios | C | 26 | Hopper | 2 |
