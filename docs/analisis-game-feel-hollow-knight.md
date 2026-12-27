# Game feel del combate en *Hollow Knight*: medición y comparación con Pirata de Canaima

> Documento de análisis. **No decide nada del juego**: lo que propone para *Pirata de Canaima* va marcado 🟡 y las preguntas sin resolver, ❓. *Hollow Knight* (HK) sirve para **medir técnicas y cantidades**, no para copiar arte, sonidos, nombres ni diseños.

Análisis estático del 2026-12-09. Continúa la §7 de [analisis-hollow-knight.md](analisis-hollow-knight.md) y usa la tabla de sacudidas de cámara ya medida en [analisis-enemigos-hollow-knight.md](analisis-enemigos-hollow-knight.md) §3.1. El código decompilado, los volcados y los scripts están fuera de Git, en `referencias-locales/hollow-knight/analisis/`.

Marcas: **M** = medido en el código o en los datos; **I** = inferido directamente de lo medido; **C** = conocimiento general sin comprobar aquí.

## 0. Qué es «game feel» y qué se midió

*Game feel* es la sensación física de controlar al personaje: que un golpe «pese», que recibir daño «duela» y que el jugador entienda qué pasó sin leer nada. En HK sale de muchas piezas pequeñas que se disparan a la vez en el mismo instante. Aquí se miden esas piezas:

| Pieza | Clases leídas (M) | Datos leídos (M) |
|---|---|---|
| Pausa de impacto | `GameManager.FreezeMoment`, `TimeController` | Constantes `DAMAGE_FREEZE_*` del Knight |
| Destello al recibir golpe | `SpriteFlash` (29 variantes) | Colores y tiempos escritos en el código |
| Invulnerabilidad del héroe | `HeroController.StartInvulnerable`, `InvulnerablePulse`, `HeroBox` | `INVUL_TIME`, `pulseDuration`, `invulColor` |
| Retroceso del héroe | `HeroController.Recoil*`, `StartRecoil`, `NailSlash` | `RECOIL_*`, `BOUNCE_*` |
| Retroceso del enemigo | `Recoil` | 146 tipos del censo |
| Partículas y sonido del golpe | `HealthManager.TakeDamage`, `InfectedEnemyEffects`, `EnemyHitEffectsUninfected`, `GlobalPrefabDefaults.SpawnBlood` | Cantidades, velocidades y ángulos escritos en el código |
| Muerte del enemigo | `HealthManager.Die`, `EnemyDeathEffects` | 35 enemigos de 4 escenas (`level6`, `level40`, `level60`, `level128`) |
| Ritmo del ataque | `HeroController.Attack`, `NailSlash` | `ATTACK_*` |

**Escala.** Para comparar con nuestro juego se pasa de unidades de Unity (u) a píxeles igualando la altura de los personajes: el colisionador del Knight mide **1,28 u** de alto (M) y la cápsula del pirata **160 px** (`pirata_demo.gd`). Por tanto, **1 u ≈ 125 px**. La física de HK va a 50 pasos por segundo (M, `TimeManager`).

**Límites.** No se ejecutó el juego: los tiempos son nominales. Hay partes que viven en máquinas de estados de PlayMaker y no se decodificaron aquí, como el efecto visual del daño del héroe (`damageEffectFSM`) y la FSM de ataque del Knight. Tampoco se exportó ningún dibujo, sonido ni partícula.

## 1. Las cuatro secuencias, paso a paso

### 1.1 Golpear a un enemigo normal (M)

Todo ocurre en el mismo fotograma en que la espada toca al enemigo:

1. **No hay pausa de impacto.** `TakeDamage` no llama a `FreezeMoment`. Es el hallazgo más contraintuitivo: el golpe normal se siente sólido sin detener el juego.
2. **Destello del enemigo**: color de su «material», sube en 0,01 s y se apaga en 0,25 s (§2.2).
3. **Retroceso del enemigo**: 15 u/s durante 0,15 s en la dirección del golpe, comprobando las paredes (§2.5).
4. **Retroceso del héroe**: el héroe se separa del enemigo a 3,75 u/s durante 8 pasos de física (0,16 s). Si golpea hacia abajo, rebota hacia arriba (*pogo*) (§2.4).
5. **Efectos dirigidos**: chispa del impacto en el punto medio entre la espada y el enemigo, con giro aleatorio de ±20°, más salpicaduras que salen **en la dirección del golpe** (§2.6).
6. **Sonido de impacto** y el héroe gana alma (el recurso de los hechizos).
7. **El enemigo queda inmune 0,2 s**, para que un mismo tajo no le pegue dos veces (§2.7).

### 1.2 Matar a un enemigo (M)

Lo mismo que el golpe normal y, además:

- **Pausa de impacto global** `FreezeMoment(1)`: la velocidad del juego baja de 1 a 0 en 0,04 s, se queda detenida 0,03 s y vuelve en 0,04 s. Son **0,11 s de tiempo real**. La activan los 35 enemigos muestreados (`doKillFreeze = 1`).
- **Sacudida de cámara** `EnemyKillShake` (0,105 u ≈ 13 px durante 0,5 s), **solo si el enemigo se ve en pantalla**. Los grandes usan `AverageShake` (0,15 u, 1 s).
- **Cadáver lanzado** a 15 u/s (23 de 35; 10 a 20 u/s y 2 a 10 u/s) a 60° hacia arriba y en la dirección del golpe. Si el golpe fue hacia arriba, sale a 75–105° y un 30 % más rápido.
- **Onda, nube de humo y salpicadura**, con un tamaño que depende del tamaño del enemigo (§2.8).

### 1.3 Golpear a un enemigo que bloquea (M)

- Pausa `FreezeMoment(1)` (0,11 s) y sacudida `EnemyKillShake`, como al matar.
- Chispa de bloqueo **colocada en el borde de la caja del enemigo** por el lado del golpe, y sonido metálico.
- El héroe retrocede como en un golpe normal. El enemigo queda inmune 0,15 s.

Lectura (I): HK reserva la pausa para los momentos que cambian algo: **una muerte o un rechazo**. El golpe normal no la tiene, así que la pausa sigue significando algo.

### 1.4 Recibir daño (M)

1. Se cancela el ataque, el deslizamiento por la pared y el rebote.
2. **Pausa global larga**: la velocidad baja a 0 en 0,001 s, queda detenida **0,25 s** y vuelve en 0,05 s. Son unos **0,30 s**, casi el triple que al matar. El menú de pausa se bloquea durante ese tiempo.
3. El héroe **se gira hacia quien le pegó** y queda sin control.
4. Tras la pausa, **empujón fuerte y corto**: (15; 7,5) u/s, sin gravedad, durante 0,2 s. Son unas 3 u en horizontal (≈ 2,3 alturas del héroe) y 1,5 u hacia arriba.
5. **Invulnerabilidad de 1,3 s**, que empieza a contar cuando acaba la pausa. En total son ≈ 1,6 s de tiempo real.
6. **Parpadeo**: el color del héroe va de normal a **negro** y vuelve, en tramos de 0,1 s (un ciclo cada 0,2 s, es decir, 5 por segundo). No es transparencia.

## 2. Detalle por pieza

### 2.1 Pausa de impacto (*hitstop*) (M)

| Tipo | Bajada | Detenido | Subida | Total real | Cuándo |
|---|---:|---:|---:|---:|---|
| `FreezeMoment(1)` | 0,04 s | 0,03 s | 0,04 s | 0,11 s | Matar, golpe bloqueado |
| Daño al héroe | 0,001 s | 0,25 s | 0,05 s | 0,30 s | Recibir daño |
| `FreezeMoment(0)` | 0,01 s | 0,35 s | 0,1 s | 0,46 s | Momentos especiales (no se rastreó cuáles) |
| `FreezeMoment(2)` | 0,25 s | 2 s | 0,25 s | 2,5 s | Cámara lenta al 15 % (no se rastreó cuándo) |

- Es una pausa **global**: baja la escala de tiempo de todo el juego (`TimeController.GenericTimeScale`). Si se piden dos pausas a la vez, gana la más lenta.
- La bajada y la subida son **graduales**: no es un corte seco a 0.

### 2.2 Destello (M)

Funciona así: el sprite se mezcla con un color en tres tramos (subida, permanencia y bajada). Se aplica con `MaterialPropertyBlock`, así que no crea materiales nuevos, y se propaga a los hijos.

| Variante | Color (R, G, B) | Intensidad | Subida | Permanece | Bajada | Uso |
|---|---|---:|---:|---:|---:|---|
| `flashInfected` | (1; 0,31; 0) naranja | 0,9 | 0,01 | 0,01 | 0,25 | 140 de 194 tipos (enemigos «infectados») |
| `flashFocusHeal` | blanco | 0,85 | 0,01 | 0,01 | 0,35 | 38 tipos no infectados |
| `flashArmoured` | blanco | 0,9 | 0,01 | 0,01 | 0,25 | 3 tipos acorazados |
| `flashWhiteQuick` | blanco | 1,0 | 0,001 | 0,05 | 0,001 | Destello seco y corto |
| `flashInfectedLong` | naranja | 0,9 | 0,01 | 0,25 | 0,35 | Variante larga |

Lectura (I): **el color del destello cuenta la historia**. El naranja es el color de la infección del mundo de HK, así que cada golpe recuerda qué está corrompido. El blanco marca a los que no lo están. El destello es casi instantáneo al subir y largo al bajar: el ojo lo capta enseguida y no tapa la siguiente animación.

### 2.3 Invulnerabilidad y parpadeo del héroe (M)

| Dato | Valor |
|---|---|
| `INVUL_TIME` | 1,3 s (1,75 s con el amuleto que la alarga) |
| `INVUL_TIME_PARRY` | 0,25 s tras una parada (choque de espadas) |
| `InvulnerablePulse.pulseDuration` | 0,1 s por tramo (5 ciclos por segundo) |
| `InvulnerablePulse.invulColor` | Negro opaco (0, 0, 0, 1) |
| Daño por contacto (`HeroBox`) | Se comprueba al entrar **y mientras se sigue tocando**: si acaba la invulnerabilidad estando encima del enemigo, vuelve a doler |

### 2.4 Retroceso y rebote del héroe al golpear (M)

| Constante | Valor | En px (1 u ≈ 125 px) | Efecto |
|---|---:|---:|---|
| `RECOIL_HOR_VELOCITY` | 3,75 u/s | 469 px/s | Al golpear de lado; se mantiene como mínimo durante `RECOIL_HOR_STEPS` = 8 pasos (0,16 s), unas 0,6 u = 75 px |
| `RECOIL_HOR_VELOCITY_LONG` | 16 u/s | 2000 px/s | Rebote fuerte contra setas y objetos que rebotan |
| `BOUNCE_VELOCITY` | 12 u/s | 1500 px/s | *Pogo* al golpear hacia abajo: 72 % del salto (16,65 u/s). Repone el doble salto y el *dash* aéreo |
| `RECOIL_DOWN_VELOCITY` | 0 | — | Al golpear hacia arriba, corta la subida del salto |

Durante esos 0,16 s el héroe **no puede avanzar hacia el enemigo**, porque la velocidad mínima se impone en cada paso. Así se evita que se meta dentro del enemigo y reciba daño por contacto. Lectura (I): el retroceso propio marca el ritmo de «pegar y separarse» que define el combate de HK.

### 2.5 Retroceso del enemigo (M, 146 tipos con `Recoil`)

| Campo | Valores (número de tipos) |
|---|---|
| `recoilSpeedBase` | **15 u/s (84)**, 0 (37: no retroceden), 10 (12), 20 (5), 25 (3), 7 (2), 8 (1), 5 (1) |
| `recoilDuration` | **0,15 s (134)**, 0,25 s (9), 0,2 s (2) |
| `freezeInPlace` | 6 tipos se quedan **congelados** en el sitio en vez de retroceder (los que trepan por paredes) |
| `preventRecoilUp` | 9 tipos no salen despedidos hacia arriba |

- Lo normal es 15 u/s × 0,15 s = **2,25 u ≈ 281 px**, que son 1,75 alturas del héroe, en solo 0,15 s.
- El retroceso **barre el colisionador** antes de moverse (`Sweep`), así que el enemigo nunca atraviesa una pared ni se teletransporta.
- Se multiplica por la fuerza del ataque (`MagnitudeMultiplier`), de modo que un ataque más fuerte empuja más con los mismos datos.
- El retroceso está separado del daño: avisa a la máquina de estados del enemigo con `HIT LEFT`, `HIT RIGHT`, `HIT UP` o `HIT DOWN`, y cada enemigo decide si reacciona.

### 2.6 Partículas y sonido del golpe (M)

**Enemigo infectado** (`InfectedEnemyEffects`, 140 tipos):

| Dirección del golpe | Salpicaduras (cantidad, velocidad, ángulo) |
|---|---|
| Hacia la derecha | 8–15 a 10–25 u/s entre 30° y 60° (hacia delante) + 3–4 a 10–15 u/s entre 120° y 150° (hacia atrás) |
| Hacia la izquierda | Lo mismo en espejo |
| Hacia arriba | 8–10 a 20–30 u/s entre 80° y 100° |
| Hacia abajo | 4–5 entre 140° y 180° + 4–5 entre 0° y 40°, a 15–25 u/s |

Además: un destello naranja en el punto del golpe, una nube de polvo orientada con el golpe y sonido de impacto. Cada enemigo dispara **un solo efecto por fotograma** (`didFireThisFrame`), aunque le entren dos golpes a la vez.

**Común a todos** (`HealthManager`): una chispa del arma más un sprite de corte, en el punto medio entre la espada y el enemigo, a escala 1,5 y con un giro aleatorio de ±20° alrededor de la dirección del golpe. Así ningún golpe se ve exactamente igual que el anterior.

**No infectados** (`EnemyHitEffectsUninfected`, 38 tipos): destello blanco y 2–3 «fantasmas» del corte, lanzados a 20–35 u/s en un abanico de ±40° en la dirección del golpe, en lugar de salpicadura.

### 2.7 Protección contra golpes dobles (M)

| Situación | Inmunidad del enemigo |
|---|---|
| Daño normal | 0,2 s (salvo los que tienen animación de golpe propia) |
| Golpe bloqueado | 0,15 s |

### 2.8 Muerte según el tamaño (M)

| Tamaño | Sacudida | Salpicadura | Onda | Tono del sonido |
|---|---|---|---|---|
| Pequeño | — | 8–10 a 15–20 u/s | ×0,5 | **Agudo**: 1,2–1,4 |
| Normal | `EnemyKillShake` | 8–10 a 15–20 u/s | ×1,25 | Normal |
| Grande | `AverageShake` | 75–80 a 20–25 u/s | ×2 | **Grave**: 0,75 |

Lectura (I): **se reutilizan los mismos sonidos y partículas cambiando solo tono, cantidad y escala**. El tamaño del enemigo se «oye» sin grabar sonidos nuevos.

### 2.9 Ritmo del ataque (M)

| Constante | Valor | Qué controla |
|---|---:|---|
| `ATTACK_DURATION` | 0,35 s | Duración del estado de ataque |
| `ATTACK_COOLDOWN_TIME` | 0,41 s | Tiempo mínimo entre dos tajos |
| `ATTACK_RECOVERY_TIME` | 0,1 s | A partir de aquí el héroe ya puede girarse; girarse cancela el ataque |
| `ALT_ATTACK_RESET` | 0,5 s | Si se vuelve a atacar antes de este tiempo, sale el tajo alternativo |
| Ventana de daño (`NailSlash`) | 4 pasos ≈ 0,08 s | Tiempo en que el tajo hace daño ([§7](analisis-hollow-knight.md)) |

El tajo hace daño durante muy poco tiempo (0,08 s) y bloquea muy poco (0,1 s). El resto es animación que se puede cortar.

## 3. Comparación con nuestra demo (2026-12-09)

Valores de `scripts/demo_visual/pirata_demo.gd`, `ewaipanoma_demo.gd`, `ave_demo.gd` y `demo_visual.gd`. Las cifras de HK están pasadas a px con 1 u ≈ 125 px.

| Pieza | *Hollow Knight* | Pirata de Canaima (demo) | Diferencia |
|---|---|---|---|
| Pausa al golpear normal | **Ninguna** | 35 ms local (el pirata y el enemigo) en **todos** los golpes | Usamos la pausa al revés: en todos los golpes y no en los importantes |
| Pausa al matar | 0,11 s global, con rampas | No hay | Falta |
| Pausa al recibir daño | 0,30 s global | No hay | Falta |
| Empuje al recibir daño | (1875; 940) px/s durante 0,2 s, sin gravedad | (420–500; 240) px/s con gravedad | El nuestro es ~4 veces más lento y más largo |
| Invulnerabilidad | 1,3 s después de la pausa | 1,15 s | Parecida |
| Señal de invulnerable | Pulso a negro a 5 Hz | Transparencia fija al 68 % | Se lee peor sobre fondos claros |
| Retroceso propio al golpear | 469 px/s mantenido 0,16 s | −90 px/s una sola vez | El nuestro casi no se nota |
| Pogo | Rebote a 1500 px/s, repone el salto | Golpe descendente sin rebote | Falta |
| Retroceso del enemigo | 1875 px/s × 0,15 s ≈ 281 px | 125 px/s (Ewaipanoma, solo al tambalearse); 270–340 px/s (aves) | El nuestro es lento y no siempre ocurre |
| Destello del enemigo | 0,9 de intensidad, sube en 0,01 s y baja en 0,25 s | Lineal en 0,22 s; 0,20 (efectos reducidos, el modo por defecto) o 0,55 | Con los efectos reducidos casi no se ve |
| Partículas del golpe | Dirigidas según el golpe, 11–19 por golpe, con chispa girada | 16 en todas direcciones, 65–220 px/s | Las nuestras no dicen de dónde vino el golpe |
| Sacudida de cámara | Al matar y al bloquear, solo si se ve | No hay en la demo (solo en `prueba_sabana.gd`) | Falta |
| Muerte | Pausa, sacudida, cadáver lanzado, onda; tono según el tamaño | Se desvanece en 1,25 s | Falta todo el remate |
| Un efecto por fotograma | Sí | No se controla | Puede duplicar partículas |

## 4. Principios que se sacan (I)

1. **Jerarquía de intensidad.** Golpe normal < bloqueo y muerte < recibir daño. Cada nivel suma una pieza más (pausa, sacudida, cadáver). Si todo tiene pausa, nada la tiene.
2. **Todo apunta en la dirección del golpe**: chispa, salpicadura, polvo, cadáver y retroceso. El jugador sabe sin pensarlo desde dónde pegó.
3. **Corto y fuerte, no largo y suave.** Los empujes de HK son muy rápidos y duran entre 0,15 y 0,2 s. La sensación de peso sale de la aceleración, no de la distancia.
4. **Separar daño, reacción y efectos.** `HealthManager` valida el golpe, `Recoil` mueve, `SpriteFlash` y `*HitEffects` pintan, y la máquina de estados de cada enemigo decide si se tambalea. Cada pieza se ajusta sin tocar las demás.
5. **Variedad barata.** Giro aleatorio de ±20°, cantidades con mínimo y máximo, y tono del sonido según el tamaño, todo con los mismos recursos.
6. **El color tiene significado.** El destello dice qué tipo de criatura es.
7. **Recibir daño se castiga con tiempo, no solo con vida.** La pausa de 0,3 s y la pérdida de control hacen que el error se sienta, y la invulnerabilidad de después perdona.

## 5. Propuestas para Pirata de Canaima 🟡

Todo esto es propuesta y no se implementa sin que el autor lo pida. Los valores son de partida para probar, no traducciones de los de HK.

| # | Propuesta 🟡 | Cómo en Godot 4.7 |
|---|---|---|
| P1 | Quitar la pausa de los golpes normales; poner ~0,1 s al matar o al ser bloqueado, y ~0,25 s al recibir daño | Un autoload `PausaImpacto` que anime `Engine.time_scale` con un `Tween` que ignore la escala de tiempo (`set_ignore_time_scale(true)`) |
| P2 | Empuje al recibir daño más corto y fuerte (~0,2 s), sin gravedad durante el empuje y con giro hacia el agresor | Un estado `Herido` en el `LimboHSM` del pirata |
| P3 | Retroceso propio al golpear, mantenido ~0,15 s, y *pogo* en el golpe descendente que reponga el salto | En el estado de ataque, al confirmar el golpe |
| P4 | Retroceso del enemigo en todos los golpes, rápido y corto, con barrido de colisión (sin atravesar paredes) | Un componente `Retroceso` reutilizable con `move_and_collide` o `test_move` |
| P5 | Destello con subida instantánea y bajada de ~0,25 s; **color según el bando**: corrupción de la reliquia frente a criaturas sanas, conectado con las variantes sana y corrompida de la guía de estilo | El parámetro `destello` del shader que ya existe, más un color uniforme |
| P6 | Partículas dirigidas según el golpe y una chispa con giro aleatorio; como máximo un efecto por fotograma y por enemigo | `GPUParticles2D` o `CPUParticles2D` con `direction` y `spread` |
| P7 | Muerte con remate: pausa, sacudida si se ve, cadáver lanzado y tono del sonido según el tamaño | `EnemyDeathEffects` propio + `AudioStreamPlayer2D.pitch_scale` en el bus `Efectos` |
| P8 | Sacudida de cámara con tabla de intensidades y prioridades (pequeña, al matar, media, grande) | Ruido en `PhantomCamera2D`; una sacudida no pisa a otra de prioridad mayor |
| P9 | Señal de invulnerabilidad que se lea sobre cualquier fondo | Pulso de color u oscurecido; ver la nota de accesibilidad |

### 5.1 Aplicado en la demo (2026-12-09)

Tras las decisiones del §6. Tests en `tests/test_sensacion_golpe.gd`.

| # | Estado | Dónde |
|---|---|---|
| P1 | Hecho. En vez de un autoload, un nodo `SensacionGolpe` por sala (grupo `sensacion_golpe`) que anima `Engine.time_scale` en tiempo real y lo devuelve a 1 al salir del árbol. Sin sala (tests con un actor suelto) no hace nada. Remate: 0,04 / 0,03 / 0,04 s; daño: 0,001 / 0,25 / 0,05 s | `scripts/combate/sensacion_golpe.gd` |
| P2 | Hecho: empuje (1200; −500) px/s durante 0,2 s sin gravedad, giro hacia el agresor e invulnerabilidad de 1,3 s. Sin estado nuevo en el `LimboHSM`: es un temporizador en `_physics_process` | `pirata_demo.gd` → `recibir_dano`, `_aplicar_empujes` |
| P3 | Hecho: retroceso propio de 300 px/s durante 0,1 s (más corto que en HK porque el pirata avanza más despacio al atacar); pogo a −740 px/s, que repone la esquiva y no se corta al soltar el salto | `pirata_demo.gd` → `_retroceder_por_golpe` |
| P4 | Hecho: aves 1300 px/s × 0,15 s sin caerse del borde; tortuga ×0,48; volador 1100 px/s; Ewaipanoma solo al tambalearse (600 px/s, frenado rápido); el jefe no retrocede. Todo con `move_and_slide`, así que no atraviesa paredes | `ave_demo.gd`, `acorazado_demo.gd`, `volador_demo.gd`, `ewaipanoma_demo.gd` |
| P5 | Hecho: `EfectoGolpe.destello()` (0,9, o 0,5 con efectos reducidos; baja en 0,25 s). Propiedad `corrompido` en cada criatura, **`true` por defecto**: el autor decidió que todas las de la demo están corrompidas (violeta). `ewaipanoma_barro.gdshader` tiene ahora el uniforme `color_destello` | `scripts/combate/efecto_golpe.gd` |
| P6 | Hecho: salpicadura dirigida, chispa girada ±20° y círculo; uno por fotograma y emisor. La quebrada ya no dibuja la nube genérica para los enemigos | `efecto_golpe.gd`, `quebrada_pintada.gd` |
| P7 | Parcial: pausa de remate, sacudida si se ve (media para el Ewaipanoma, grande para el jefe) y cadáver lanzado a 60°. **Falta** el tono del sonido según el tamaño | enemigos → `_rematar` / `recibir_golpe` |
| P8 | Hecho: tabla pequeña / remate / media / grande con prioridades, por `PhantomCameraNoiseEmitter2D` en la capa 1 (`noise_emitter_layer` de las cámaras de la quebrada y de `CamaraDemo`). Con efectos reducidos la amplitud baja al 25 % | `sensacion_golpe.gd`, `camara_demo.gd`, `quebrada_pintada.gd` |
| P9 | Hecho: pulso hacia un violeta oscuro cada 0,1 s; con efectos reducidos, cada 0,2 s (2,5 ciclos/s, bajo el límite WCAG) y más suave | `pirata_demo.gd` → `color_invulnerable` |

**Accesibilidad (obligatoria según AGENTS.md).**

- Toda pausa, sacudida, destello y parpadeo tiene que respetar las opciones de **reducir vibración** y **reducir destellos**.
- El pulso de HK cambia **5 veces por segundo**. La guía WCAG 2.3.1 pide no superar **3 destellos por segundo** en zonas grandes de pantalla. El personaje ocupa poca pantalla y el pulso es gradual, así que probablemente no la incumple (I), pero con «reducir destellos» activado conviene un pulso más lento o un contorno fijo.
- La pausa global al recibir daño debe ser corta o desactivable para quien juegue con ayudas motoras.

## 6. Decisiones del autor ✅ (2026-12-09)

El autor eligió «como tiene Hollow Knight» en las cuatro (ver `historia/08-Diseno/Decisiones.md`):

- ✅ Pausa **global**.
- ✅ El pirata tiene **pogo**.
- ✅ Destello según el bando: **violeta de la maldición** (`#B07CFF`, guía de estilo) para lo corrompido y **blanco** para lo sano. Es la traducción del naranja infectado y el blanco sano de HK.
- ✅ El daño por contacto **se repite** mientras se sigue tocando al enemigo, en cuanto acaba la invulnerabilidad.

## 7. Para la tesis

- **Método reproducible**: lectura estática del código (ILSpy) y de los datos serializados (UnityPy), con cada cifra marcada como M, I o C. No se usa ni se reparte ningún recurso del juego.
- **Variable medible**: las cifras de la §3 se pueden comparar **antes y después** de aplicar las propuestas, y completar con pruebas con jugadores (por ejemplo, preguntar «¿desde qué lado vino el golpe?» o «¿cuándo eras invulnerable?»).
- **Cita**: Team Cherry (2017), *Hollow Knight* [videojuego], versión 1.5.12459, analizada con fines de estudio.

## 8. Archivos y cómo regenerar

En `referencias-locales/hollow-knight/` (fuera de Git), con su Python (`herramientas/python/Scripts/python.exe -I`):

| Archivo | Contenido |
|---|---|
| `analisis/codigo/*.cs` | Clases decompiladas: las de la §7 y, nuevas, `InvulnerablePulse`, `InfectedEnemyEffects`, `EnemyHitEffectsArmoured`, `EnemyHitEffectsShade`, `FlingUtils`, `DamageHero`, `HeroBox` y `TimeController` (`herramientas/dotnet/ilspycmd.exe -t <Clase> ".../Managed/Assembly-CSharp.dll"`) |
| `analisis/examinar_heroe_feel.py` → `heroe-constantes.json` | Constantes del `HeroController` del Knight. El objeto (path 20549) se lee con `check_read=False` porque el *typetree* generado se queda 52 bytes corto al final; los campos medidos están al principio y son coherentes entre sí |
| `analisis/examinar_game_feel.py` → `game-feel.json` | `InvulnerablePulse` del Knight y `EnemyDeathEffects` de 35 enemigos en 4 escenas |
| `analisis/enemigos/censo-enemigos.json` | `Recoil` de 146 tipos y componentes de golpe y muerte de los 194 |
