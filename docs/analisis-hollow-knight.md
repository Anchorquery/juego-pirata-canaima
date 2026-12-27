# Hollow Knight: hallazgos aplicables a Canaima

Estudio del game feel del combate (pausas, destellos, retrocesos, partículas, muerte) medido y comparado con la demo: [analisis-game-feel-hollow-knight.md](analisis-game-feel-hollow-knight.md).

Sistema de rol (amuletos, aguijón, vida y alma, economía, muerte y bancos): [analisis-rol-hollow-knight.md](analisis-rol-hollow-knight.md).

Historia (canales narrativos, voces, temas, fundamentos y alegorías): [analisis-historia-hollow-knight.md](analisis-historia-hollow-knight.md).

Zona infectada (cómo se convierte el Cruce Olvidado, comparado con nuestra zona corrompida y sanada): [analisis-zona-infectada-hollow-knight.md](analisis-zona-infectada-hollow-knight.md).

Tamaño y escala (personaje en pantalla, salto, carrera y tamaño de las 501 salas) comparados con las demos: [analisis-escala-hollow-knight.md](analisis-escala-hollow-knight.md).

Nuevo estudio del terreno: [dirección artística y montaje de King’s Pass](direccion-artistica-terreno.md), con lectura de sprites, tilemap, materiales y SceneManager de la copia local. Distingue correcciones técnicas del acabado artístico pendiente.

> Las comparaciones con «nuestra demo» en las primeras secciones describen la sala corta antes de las revisiones. El estado actual está en `docs/demo-visual.md`; los hallazgos nuevos se añaden al final.

Análisis estático del 2026-12-07 sobre la copia local aportada por el autor. Se usaron REA 7.0.0, ILSpy 8.2.0.7535 y UnityPy 1.25.4 con TypeTreeGeneratorAPI 0.0.10. Este documento contiene observaciones, interpretación y propuestas propias; el código decompilado y los datos del juego permanecen en `referencias-locales/`, excluida de Git y Godot.

## Resultado principal

La diferencia más útil para nuestra demo es la composición: piezas a distintas profundidades, tratamiento de color por sala, gradientes de luz, cámara con comportamiento contextual y animaciones con transiciones y pausas deliberadas. La cantidad de dibujos por sí sola no explica el acabado: un enemigo estudiado, Moss Walker, usa tres dibujos distintos para andar.

![Medidas de composición y animación](../referencias-locales/hollow-knight/analisis/graficos/analisis-hollow-knight.png)

## Qué se verificó

| Dato | Resultado | Procedencia |
|---|---|---|
| Producto | Hollow Knight, bundleVersion `1.5.12459` | PlayerSettings de `globalgamemanagers` |
| Motor de esta copia | Unity `6000.0.61f1` | Cabecera de recursos y versión del ejecutable |
| Código administrado | Ensamblado CIL `Assembly-CSharp.dll`; distribución con MonoBleedingEdge | REA y estructura instalada |
| Escenas en la compilación | 501 | BuildSettings |
| Sala principal examinada | `Fungus1_01`, índice 128, archivo `level128` | Lista de escenas y datos de la sala |
| Cámara y personaje | Prefabs de `resources.assets` | Objetos y componentes serializados |
| Animación | Bibliotecas del Knight, efectos y Moss Walker | Referencias y clips de TK2D |

El SHA256 de `Assembly-CSharp.dll` es `4e5b6a6e2b66a3bcb814fe263178b30554d897ad96dee59eac9800902dcd8afe`. REA y el hash independiente del archivo coinciden. Los hashes de seis archivos principales están en `referencias-locales/hollow-knight/analisis/manifiesto-evidencias.json`.

La versión de motor observada corresponde a esta distribución moderna. No debe usarse para afirmar cómo estaba compilado el lanzamiento original de 2017.

## 1. El fondo es una composición de piezas

En `level128` se cuentan 2.473 GameObjects, 1.782 SpriteRenderer, 111 ParticleSystem y 37 MeshRenderer. De los SpriteRenderer, 1.710 tienen renderer habilitado y jerarquía activa en el archivo guardado.

Se reconstruyeron las posiciones mundiales aplicando las transformaciones de los padres. El rango Z de esos 1.710 sprites va aproximadamente de -18,81 a 78,28. Como agrupación analítica propia:

| Rango Z | Sprites activos y habilitados |
|---|---:|
| Z < -1 | 403 |
| -1 ≤ Z ≤ 1 | 947 |
| 1 < Z ≤ 10 | 288 |
| Z > 10 | 72 |

Estos rangos no son capas oficiales del juego. Las cantidades corresponden a la sala completa serializada, no a elementos visibles simultáneamente, draw calls o mediciones de rendimiento.

La cámara principal referenciada por GameCameras es de perspectiva en el prefab, con FOV 24° y Z local -38,1. El HUD usa otra cámara, ortográfica. Esto permite que los planos separados en Z tengan un desplazamiento aparente diferente al mover la cámara. ForceCameraAspect modifica el FOV según el encuadre, de modo que 24° es una configuración de partida, no una medición universal en ejecución.

**Aplicación propuesta:** separar cielo, tepuy, talud boscoso, sabana intermedia y vegetación cercana en capas originales. En Godot podemos conservar el juego 2D y reproducir el efecto con Parallax2D; no es necesario convertir el proyecto a 3D. La imagen única de fondo actual limita la separación real de planos aunque se le añada bruma encima.

## 2. La iluminación está compuesta y coloreada por sala

Observaciones comprobadas:

- `HeroController.heroLight` es un **SpriteRenderer**. SceneManager tiene un color dedicado a su gradiente y SceneColorManager interpola ese color entre configuraciones.
- En `level128` no aparecen componentes Unity `Light`. Esto no demuestra que no existan luces o recursos compartidos en otras partes del juego.
- El grupo `light_beam` contiene cuatro sprites de bruma `haze5` en profundidades distintas. Usan material `UIBlendScreen` y shader `UI/BlendModes/Screen`, con alfa de color aproximada 0,537.
- Otros elementos de niebla usan `Sprites/Lit`, mientras la bruma de agua usa `Sprites/Default`. No todos los elementos reciben ni componen la luz de la misma manera.
- El SceneManager de esta sala tiene intensidad ambiental 0,8, saturación 0,9 y un color ambiental verdoso. El código combina color, intensidad, curvas de canales y gradiente del personaje.

Referencias: SceneManager `pathID=8041` de `level128`; GameCameras, SceneColorManager y HeroController en `Assembly-CSharp.dll`; materiales y jerarquías en `greenpath-profundidad-materiales.json`.

**Aplicación propuesta:** diseñar una configuración de color para nuestra sala y usar gradientes suaves originales para señalar personaje, huecos de luz y profundidad. Los focos dinámicos pueden reservarse para efectos que necesiten iluminar objetos cercanos. Oscurecer toda la roca y añadir puntos luminosos no reproduce por sí solo esta composición.

Los verdes medidos pertenecen a Greenpath. No se propone copiarlos a la sabana de Canaima: la paleta debe seguir respondiendo a su roca, vegetación y cielo.

## 3. El desenfoque se trata por planos

La sala contiene un objeto BlurPlane activo en Z=4 y material `Blur`, shader `UI/Blur/UIBlur`.

El código de `LightBlurredBackground` crea una cámara adicional, renderiza a una textura de altura configurable y separa los planos con near/far clip. `LightBlur` alterna dos pases de material; su configuración inicial de dos grupos equivale a cuatro pases cuando el efecto está habilitado. El prefab examinado almacena altura de textura 360.

**Límite:** ese componente `LightBlurredBackground` está deshabilitado en el prefab leído. No se ejecutó el juego ni se capturó la GPU, por lo que no se afirma que ese camino concreto esté activo en todas las salas, calidades o plataformas. El BlurPlane serializado sí está presente y activo en la sala estudiada.

**Aplicación propuesta:** suavizar exclusivamente el fondo lejano, manteniendo nítidos el terreno transitable y los ataques. En Godot puede evaluarse una capa de fondo con SubViewport y desenfoque suave, o arte lejano ya suavizado. La decisión debe comprobarse visualmente y perfilarse antes de extenderla.

## 4. Las animaciones distinguen dibujos, cuadros y transiciones

La biblioteca del Knight (`resources.assets`, `pathID=20547`) tiene 214 entradas, de las que 207 contienen nombre y cuadros. Incluye acciones y efectos; no son 214 movimientos de combate únicos.

| Clip | Cuadros | Sprites distintos | FPS declarados | Observación |
|---|---:|---:|---:|---|
| Idle | 9 | 9 | 12 | Reposo animado |
| Run | 13 | 13 | 12 | Los primeros 6 son introducción; el bucle empieza en índice 6 y abarca 7 cuadros |
| Slash / SlashAlt | 15 | 5 | 20 | Permanencias consecutivas de 1, 1, 1, 2 y 10 cuadros |
| SlashEffect | 6 | 4 | 40 | Efecto del corte en clip independiente |
| Dash | 12 | 7 | 25 | El último dibujo se mantiene durante 6 cuadros |
| Turn | 2 | 2 | 20 | Transición de giro |
| Run To Idle | 6 | 6 | 24 | Frenada/transición al reposo |
| Dash To Idle | 4 | 4 | 20 | Salida de esquiva |
| Land | 3 | 3 | 12 | Aterrizaje |
| Fall | 6 | 6 | 12 | Introducción y sección de bucle |

Los FPS de los clips no son los FPS del juego. Sus duraciones nominales tampoco equivalen a ventanas de daño o bloqueo de control: los estados pueden interrumpirlos. HeroController mantiene por separado duración y enfriamiento del ataque.

Nuestra demo tiene una pose para reposo, cuatro para correr y dos dibujos distintos en `corte_1`. Sus clips de saltar y caer también parten de poses únicas. El principal trabajo artístico pendiente está en poses consistentes y transiciones como girar, frenar, caer, aterrizar y salir de la esquiva.

### Ejemplo de enemigo

Moss Walker (3), en la sala estudiada, referencia una biblioteca de `sharedassets128.assets`, `pathID=222`. Su clip Walk usa **4 cuadros y 3 sprites distintos a 12 fps**, manteniendo el último durante dos cuadros. Tiene clips separados para Turn, Appear, Bury y muerte.

Esto contradice una regla simplista de «más cuadros siempre da mejor resultado». Para nuestras aves conviene revisar el apoyo de patas, el equilibrio del cuerpo, la anticipación y el giro antes de pedir otra hoja con más dibujos. La locomoción puede seguir respondiendo a velocidad, con eventos de pisada y transiciones propias.

## 5. La cámara responde al contexto

Los prefabs guardan dos niveles de seguimiento:

- CameraTarget: amortiguación normal 0,075 s; lenta 0,5 s; anticipación horizontal 1 unidad, dash 1,5 y superdash 6.
- CameraController: amortiguación 0,15 s en los ejes de partida; límites y tratamiento de caída.

El código usa seguimiento suavizado por ejes, estados y zonas CameraLockArea. También contempla mirar arriba/abajo y adapta desplazamientos para dash y caída.

Son parámetros serializados de referencia, no mediciones de una partida. Las unidades Unity no se deben pegar como píxeles Godot ni el FOV como zoom 2D.

**Aplicación propuesta:** usar el sistema Phantom Camera del proyecto para acompañar al pirata, anticipar moderadamente la dirección y mantener estable la altura durante saltos pequeños. Diseñar zonas que encuadren encuentros y puntos de interés. La escala del personaje se decidirá viendo la sala en movimiento; este análisis no justifica acercar la cámara indiscriminadamente.

## 6. Vegetación y agua tienen estados y capas propios

GrassSpriteBehaviour distingue reposo, viento, empuje y corte, con partículas y sonido. El código restringe la interacción según cercanía al plano jugable. GrassWind responde al paso de un ataque; no es únicamente un balanceo periódico.

La sala contiene 61 GrassBehaviour y 14 GrassSpriteBehaviour. Son tipos distintos y no deben sumarse como si fueran plantas únicas. `isWindy=false` en el SceneManager de la sala estudiada; la existencia de los clips de viento no significa que toda esta sala esté siempre moviéndose con viento.

La biblioteca global Water_effects contiene efectos diferenciados: salpicaduras de entrada y salida, Ripple Water (70 dibujos a 20 fps) y caústicas de ácido (48 a 20 fps), entre otros. La sala distribuye superficie, bruma y otros componentes en grupos de agua con profundidades diferentes.

**Aplicación propuesta:** dar reacción localizada a gramíneas del plano jugable y mantener la vegetación lejana como ambientación. Para el agua de Canaima, definir primero fuente, borde, recorrido y destino; después separar corriente, espuma y bruma cuando correspondan a esa geometría. El análisis no respalda volver a colocar una cascada decorativa en las terrazas secas.

## Orden recomendado para la próxima iteración

1. **Composición y cámara.** Un tramo corto con capas originales de Canaima y seguimiento controlado. Aceptación: profundidad visible al caminar y recorrido legible sin efectos de combate.
2. **Iluminación de la sala.** Paleta, gradiente del protagonista y luces ambientales vinculadas a fuentes. Aceptación: personaje y enemigos legibles en reposo, salto y combate; sin halos que oculten el dibujo.
3. **Transiciones del pirata.** Reposo vivo, giro, frenada, caída, aterrizaje y salida de esquiva. Aceptación: proporciones constantes y continuidad de pies, arma y ropa entre clips.
4. **Ave y entorno.** Revisar apoyos y giros; reacción de plantas y partículas a acciones concretas. Aceptación: ausencia de deslizamiento evidente y efectos ligados a un contacto o fuente.

Se propone una sección pequeña para comparar antes/después. No se ha modificado la jugabilidad ni se han incorporado assets de Hollow Knight a Canaima durante este análisis.

## Evidencia y límites de lectura

Los JSON y fuentes decompiladas de consulta están en `referencias-locales/hollow-knight/analisis/`. El resumen REA de cinco tipos seleccionados conserva un paquete completo de evidencia de aproximadamente 1,53 MB. No es un análisis de todas las funciones del juego.

- `manifiesto-evidencias.json`: tamaños y hashes.
- `ajustes-unity.json`: motor, escenas, ajustes y advertencias.
- `greenpath-profundidad-materiales.json`: jerarquías, posiciones mundiales, materiales y conteos.
- `greenpath-mono.json`: componentes de la sala y su configuración.
- `bibliotecas-animacion-y-camara.json` y `clips-seleccionados.json`: bibliotecas, duraciones nominales y permanencias.
- `camaras-prefabs.json`: cámaras serializadas.
- `rea/hollow-knight-identidad.json` y `rea/hollow-knight-miembros-completos.json`: identidad y miembros CIL de los tipos seleccionados.
- `verificacion-analisis.json`: comprobación independiente mediante matrices de las posiciones de 1.930 renderers (diferencia máxima aproximada 2,85 × 10⁻¹⁴), suma de rangos de profundidad y coherencia entre permanencias y cuadros de los clips.

Se detectaron dos diferencias de esquema al leer tipos de Unity: PlayerSettings dejó cuatro bytes finales sin consumir y HeroController dejó 52. Se registraron los avisos; no se usan valores serializados de HeroController para conclusiones. PlayerSettings se leyó de forma parcial y sus campos se distinguen de la versión del motor confirmada independientemente. Los componentes SceneManager, CameraTarget, CameraController y los clips seleccionados se leyeron sin esos errores.

No se midieron rendimiento, píxeles finales, activación dinámica de calidad ni tiempos efectivos de control. Las propuestas para Godot son interpretación de los hallazgos, no una reconstrucción certificada del proyecto original.

## 7. Segunda pasada: combate y locomoción

Se inspeccionaron HealthManager, Recoil, SpriteFlash, EnemyDeathEffects, HitTaker, NailSlash, HeroAudioController, CameraShake, Walker, DamageEnemies y EnemyHitEffectsUninfected mediante ILSpy. `combate-y-locomocion.json` conserva 42 componentes seleccionados, cinco prefabs NailSlash y TimeManager, sin errores de lectura en esa selección.

- **Walker** comprueba paredes, suelo por delante y detección del héroe. Detiene el movimiento durante el giro y cambia orientación al finalizar el clip. En la sala estudiada aparece en Mossman_Shaker y Mossman_Runner; no se ha demostrado que controle todos los enemigos ni Moss Walker (3).
- **NailSlash** separa dibujo y ventana física. En los prefabs seleccionados, el contador de FixedUpdate habilita el polígono en 1 y lo deshabilita desde 5: cuatro ticks. El TimeManager serializado indica aproximadamente 0,02 s/tick (50 Hz), unos 80 ms nominales de simulación. No es una medición de tiempo efectivo durante una partida.
- **HealthManager** valida el impacto y distingue bloqueo, daño y muerte. En daño ordinario existe evasión temporal de 0,2 s salvo excepciones. La pausa global no está demostrada para todos los golpes: FreezeMoment(1) sí aparece en bloqueo y en muerte con doKillFreeze. Su envolvente nominal es 40 ms de bajada, 30 ms detenido y 40 ms de subida.
- **Recoil** está separado del daño. Moss Walker (3) guarda velocidad 15 unidades Unity/s y duración 0,15 s. No se copian como píxeles a Godot.
- **EnemyDeathEffects** separa cadáver, audio y partículas, y evita repetir la secuencia. **HeroAudioController** diferencia pasos, aterrizajes y daño. **SpriteFlash** tiene subida, permanencia y caída, no un cambio de color uniforme.

Aplicación propia: pausas locales de 25–40 ms, retroceso sin teletransporte, giro antes de cargar, ventanas de espada por clip, un impacto por contacto y cadáveres sin hurtbox. Los valores y recursos son de Canaima, no una traducción literal del juego de referencia.

## 8. Primera sala: Tutorial_01

BuildSettings identifica Tutorial_01 como `level6`. Se generó `inicio-tutorial.json` con 91 componentes seleccionados y cero errores de lectura. Conteos autorados: 7 HealthManager (6 activos en su jerarquía), 43 Breakable, 16 CameraLockArea, 21 DamageHero y 3 TransitionPoint. Los nombres de enemigos incluyen Crawler y Buzzer: hay variantes terrestres y voladoras. No se encontró el componente Walker en esta escena; no debe suponerse por el aspecto del enemigo.

Hay transiciones right1, top1 y top2, distribuidas a diferentes alturas. Las numerosas zonas de cámara y objetos rompibles sugieren estudiar el encuadre por situación y la interacción ambiental, además del combate. Estos datos no prueban el orden real de activación, el camino obligatorio ni cuántos objetos se ven simultáneamente.

La senda propia distribuye encuentros, bifurcación, provisiones, descanso, atajo, ascenso y jefe en una sala continua. La cámara todavía sigue con límites generales; las zonas contextuales y una mayor variedad de interacciones ambientales quedan pendientes. No se presenta como reproducción completa del diseño del primer nivel de Hollow Knight.

## 9. Revisión del salto y ataque del protagonista (2026-12-07)

Se releyeron la biblioteca de Knight (`resources.assets`, path ID 20547) y `HeroAnimationController`. `Airborne` tiene 12 dibujos distintos a 16 fps; el controlador entra por el cuadro 0 al saltar, 5 al caer y 3 en otro estado aéreo si el clip no estaba ya activo. `Land` contiene tres dibujos a 12 fps. No se trata de mantener una única pose quieta mientras cambia la altura.

`Slash`, `SlashAlt`, `UpSlash` y `DownSlash` tienen 15 cuadros serializados a 20 fps, pero solo cinco sprites únicos cada uno. Los efectos de corte seleccionados tienen seis cuadros, cuatro dibujos únicos, a 40 fps (0,15 s nominales). La duración serializada de 0,75 s de Slash no demuestra que el control permanezca bloqueado ese tiempo: el estado y la ventana física se gobiernan por separado.

Aplicación propia en Canaima: ocho poses de salto distribuidas por impulso, velocidad vertical y aterrizaje; tres cortes con cuatro poses cada uno y dos variantes aéreas. Se mantienen salto variable y ventanas físicas de la demo. Los recortes y pivotes corrigen la alineación de las hojas generadas. El aterrizaje deja de reemplazar un ataque aéreo todavía activo, y una estela corta marfil sustituye al arco turquesa amplio. El HUD nuevo usa cuarzo y latón originales, sin máscaras ni recursos visuales del juego estudiado.
