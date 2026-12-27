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

{{RUGIDOS_A}}

### 3.3 Provocaciones, gritos de ataque y enfados sin onda (M)

Estados con nombre de rugido, provocación o enfado que **no** crean la onda ni bloquean al héroe, más los «despertares» de enemigos pesados normales:

{{RUGIDOS_B}}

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

{{RUGIDOS_C}}

### 3.6 Lectura para *Pirata de Canaima* (propuestas, no decisiones)

- Tres escalas: **sobresalto** de enemigo normal (≈0,33 s, clip propio + sonido, sin sacudida), **rugido de combate** de jefe (≈1–1,25 s, sin bloquear o bloqueando solo cerca) y **rugido de presentación** (≈2,4 s, bloquea al pirata mirando al jefe, onda, polvo, temblor medio en bucle y título de zona).
- Reutilizar una sola pieza común (emisor de onda + temblor + bloqueo del jugador) y que cada enemigo aporte solo clip, sonido y duración.
- Las sacudidas y el temblor deben pasar por la opción de reducir vibración de cámara del proyecto.

## 4. Resumen por arquetipo con tiempos

Tiempos MEDIDOS en segundos: mediana (mínimo–máximo; n = ataques con ese tramo medido). «Aviso» = desde que empieza el ataque hasta el primer estado activo; «activo» = hitbox o movimiento de ataque; «recuperación» = hasta volver a la espera.

{{ARQUETIPOS}}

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

{{PESADOS}}

## 7. Tabla de todos los tipos

194 tipos. Vida = la más frecuente fuera de Godhome. Fuente del arquetipo: M = medido, C = conocimiento general. «Estados FSM» = estados de la FSM principal.

{{TIPOS}}
