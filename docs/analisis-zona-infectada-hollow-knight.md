# La zona infectada de *Hollow Knight* (el Cruce Olvidado) y nuestra zona corrompida

Análisis del 2026-12-09, para la tesis y para la Gran Sabana corrompida → sanada del corte vertical. Sigue a los análisis de [escala](analisis-escala-hollow-knight.md), [rol](analisis-rol-hollow-knight.md) e [historia](analisis-historia-hollow-knight.md).

Marcas: **M** = medido en los archivos del juego · **I** = inferido de lo medido · **C** = conocido o interpretación.

![Qué cambia cuando se infecta el Cruce Olvidado](../referencias-locales/hollow-knight/analisis/graficos/cruce-infectado.png)

## 1. Qué se midió

- **M** Las 43 salas del Cruce Olvidado (`Crossroads_*`) y las demás escenas que leen la marca `PlayerData.crossroadsInfected` (pueblo, templo del Huevo Negro, una sala de los Jardines y otra de las Minas).
- Para cada sala: qué objetos se encienden o se apagan con esa marca, qué contienen (enemigos, sprites, partículas, audio, daño) y qué luz y música usa.
- Scripts en `referencias-locales/hollow-knight/analisis/`: `examinar_cruce_infectado.py`, `resumir_cruce_infectado.py`, `contar_render_cruce.py`, `examinar_color_infectado.py`, `cadenas_fsm.py` y `graficar_cruce_infectado.py`. Resultados en `cruce-infectado*.json`. Código descompilado de `InfectedBurstLarge`, `BreakableInfectedVine`, `GradeOverride` y `ReduceParticleEffects` en `analisis/codigo/`.

## 2. Qué la dispara

- **M** Hay dos sitios que ponen la marca a verdadero, en estados llamados *Set Infected Crossroad*:
  - recoger las **Alas de Monarca** (el doble salto) en el Abismo;
  - vencer al **primer Soñador**.
- **M** Lo que ocurra antes. El mismo estado toca también `visitedCrossroads`; **I** lo deja en falso, así que al volver aparece otra vez el título de la zona, ahora como **"Cruce Infectado"**.
- **C** Las dos cosas pasan a mitad de partida, cuando el jugador ya conoce bien el Cruce: es la primera zona grande, la de debajo del pueblo.
- **M** No hay vuelta atrás: ningún script vuelve a poner la marca a falso, salvo al empezar partida nueva.

## 3. Cómo está hecha

### 3.1 No se repinta nada: se añade una capa

- **M** Cada sala tiene dos grupos: uno "infectado" y otro "sano". Una pequeña máquina de estados lee la marca al entrar y enciende uno u otro. Así ocurre en **33 de las 43 salas**; las otras 10 (entre ellas el templo del chamán) no cambian.
- **M** El grupo infectado suma **3.957 elementos dibujados**, el **11 %** de todo lo que hay en las salas del Cruce (36.174). El grupo sano que se apaga es mucho más pequeño: 241 objetos, casi todos enemigos y enjambres.
- **I** El arte de base (roca, plataformas, fondo) es **el mismo** en los dos estados. La infección se pinta encima.

### 3.2 Qué hay en la capa

| Elemento | Cantidad | Cómo funciona |
|---|---:|---|
| Manchas pequeñas | 1.195 | Decorado animado. Cada una empieza en un fotograma al azar, así que no laten a la vez. |
| Manchas grandes | 517 | **Revientan al golpearlas** (con el aguijón, un hechizo o el superimpulso): sonido con tono al azar entre 0,8 y 1,2, salpicadura naranja y vibración del mando. **No se guardan**: al volver a entrar están otra vez. |
| Siluetas de manchas | 301 | En planos de fondo, sin interacción. |
| Enredaderas | 58 + 62 siluetas | Se rompen al golpearlas, igual que las manchas. **No cierran el paso** (son solo un disparador) y no sirven para rebotar con el ataque hacia abajo. |
| Charcos y goteos | 116 | Goteo naranja que cae del techo. |
| Sistemas de partículas | 143 | Humo y motas. El humo baja a la mitad su emisión con la opción de "menos partículas". |

- **M** Las manchas **no hacen daño**: las 51 piezas con daño de la capa son exactamente los 51 enemigos.

### 3.3 Lo que se va: la vida

- **M** Se apagan **65 enjambres** de bichos y luciérnagas de ambiente, delante y detrás del jugador.
- **I** La zona no solo gana naranja: **pierde movimiento vivo**. El silencio forma parte del efecto.

### 3.4 Los enemigos

- **M** Se van **33** enemigos sanos y llegan **51** infectados (un 55 % más).
- **M** Son **las mismas familias en versión agresiva**:
  - la mosca zumbadora se cambia por la mosca furiosa (21);
  - las cáscaras que corren o saltan se cambian por cáscaras que revientan al morir (12) o que escupen (9);
  - aparecen globos que revientan (7).
- **I** El jugador reconoce las formas y descubre que se comportan peor. Es más barato que diseñar enemigos nuevos y cuenta lo mismo: la plaga los ha cambiado.

### 3.5 La luz y la música

- **M** **Un solo ajuste de luz**, igual en 23 salas y en el templo:
  - la luz ambiente pasa de azul frío `#6D95BD` a melocotón `#F7C7A1`;
  - su intensidad sube de 0,7 a 0,8;
  - la luz que rodea al protagonista pasa de blanco a naranja `#FFCE85`.
- **M** La **saturación no cambia** (0,7 en los dos estados).
- **I** La infección es **más cálida y más luminosa**, no más oscura. Encaja con la historia: la plaga *es* una luz (ver [historia](analisis-historia-hollow-knight.md)).
- **M** **31 de las 43 salas** tienen una pieza de música aparte para el estado infectado.

### 3.6 Las palabras

- **M** Casi ninguna:
  - el título "Cruce Infectado" al volver a entrar;
  - un comentario del Viejo Insecto en el pueblo, de 36 palabras, sobre un olor que sube de abajo;
  - unas pocas líneas de personajes secundarios que se infectan.
- **I** El cambio se cuenta con el escenario. La frase del pueblo solo confirma lo que el jugador ya vio.

## 4. Por qué funciona (lectura)

- **I** **El contraste necesita memoria.** El jugador pasó horas en el Cruce sano. Al volver, el mismo sitio, con la misma roca y los mismos caminos, le resulta extraño. Sin la versión sana previa, el naranja sería solo decoración.
- **I** **El mundo reacciona al progreso.** Los dos disparadores son hitos (un poder, un Soñador): avanzar tiene un precio que se ve.
- **I** **Es barato.** Una capa del 11 %, un ajuste de luz, un cambio de enemigos y una pieza de música renuevan una zona entera sin dibujarla otra vez.
- **I** **La corrupción se puede golpear, pero no limpiar.** Reventar manchas es satisfactorio, pero vuelven al entrar: el jugador no puede curar el Cruce a golpes. Solo se cura atacando la causa (el final).

## 5. Comparación con Canaima

| | Hollow Knight (Cruce) | Canaima (diseño ✅ y prueba actual) |
|---|---|---|
| Dirección | Sano → infectado, a mitad de partida y para siempre | **Corrompida → sanada** al vencer al guardián ✅ |
| Qué ve antes el jugador | La versión sana, durante horas | La corrompida (empieza así) |
| Cómo está hecha | La misma base + una capa encima (11 %) + luz + enemigos + música | `prueba_sabana.gd`: **dos fondos completos** (sano y corrompido) que se funden con una onda, siluetas recoloreadas y cambio de partículas (ceniza → motas doradas) |
| Color | Cálido: melocotón y naranja, más luz | Violeta, negro morado y ceniza ([Guía de estilo](../historia/07-Arte/Guia-de-estilo.md)) |
| Enemigos | Las mismas familias en versión agresiva | ✅ Todas las criaturas de la demo están corrompidas |
| Golpear la corrupción | Manchas y enredaderas que revientan y vuelven | No existe |

- **I** Hacemos el recorrido **al revés**, y eso cambia de dónde sale el contraste. En *Hollow Knight* el golpe es "lo que conocías se ha estropeado". En Canaima será "lo que solo conocías estropeado era así". Para que la restauración tenga fuerza, el jugador necesita **alguna imagen previa de lo sano**.
- **I** Nuestra prueba ya hace algo que hace *Hollow Knight*: cambiar las partículas (quitar la ceniza y poner motas) y tintar las siluetas. Lo que no hace es tratar la corrupción como **capa**: repinta el fondo entero.

## 6. Propuestas 🟡 (para que decidas)

Ninguna está aplicada. Ninguna cambia lo ✅ decidido: cada zona sigue teniendo su versión corrompida y su versión sana. Lo que cambia es **cómo se fabrica** cada versión.

1. 🟡 **Corrupción como capa.** Pintar la base sana una vez y añadir encima una capa de corrupción: ceniza, nodos violetas, raíces negras, charcos de tinta. Solo el fondo lejano (cielo, tepuyes) tendría dos versiones completas. Ahorra arte y evita que la versión corrompida, generada a partir de la sana, se desvíe en la composición.
2. 🟡 **Un único ajuste de luz "corrompido"** compartido por todas las salas, como el de *Hollow Knight*: color y luz ambiente, y tinte de la luz del pirata. La onda de restauración que ya existe lo llevaría de vuelta al ajuste sano.
3. 🟡 **Quitar la vida y devolverla.** En lo corrompido no hay aves, insectos ni motas doradas. Al sanar, vuelven. Es la recompensa más barata y la que más se nota. La prueba ya lo hace con las motas; se puede ampliar a fauna de ambiente.
4. 🟡 **Corrupción que se puede golpear.** Nodos de ceniza violeta que revientan con el alfanje: sonido con tono al azar, salpicadura violeta y una vibración pequeña que respete la opción de reducir vibración. Como en *Hollow Knight*, volverían al entrar mientras la zona siga corrompida, y desaparecerían para siempre al sanarla.
5. 🟡 **Enseñar antes lo sano.** Una imagen de la zona sana antes de sanarla: el prólogo en el templo, un recuerdo de la esposa, una pintura o un destello al usar [Ver lo invisible](../historia/04-Poderes/Poderes.md). Sin eso, la restauración pierde el contraste que en *Hollow Knight* da la memoria.
6. 🟡 **Avisar del cambio con poco texto.** Volver a mostrar el título de la zona al sanarla (la prueba ya enseña "La sabana despierta") y que un personaje lo comente en una o dos frases.
7. 🟡 **Partículas con opción de reducirlas.** Toda partícula de corrupción debería bajar su emisión con una opción de accesibilidad o rendimiento, como el humo de *Hollow Knight*. Encaja con la regla del proyecto sobre destellos y vibración.

## 7. Preguntas abiertas (❓, para ti)

- ¿Qué pasa con las criaturas cuando la zona se sana? *Hollow Knight* cambia unas especies por su versión agresiva. Aquí podrían desaparecer, volverse pacíficas o quedar algunas corrompidas.
- ¿Puede una zona sanada **volver a corromperse** más tarde, como el Cruce en *Hollow Knight*? Sería el "precio" que se ve si, por ejemplo, el pirata usa la reliquia para su esposa.
- ¿El color de la corrupción debe ser solo oscuro (violeta y ceniza) o también tener una "luz enferma" brillante, como el naranja de *Hollow Knight*? La guía ya incluye luces enfermas `#B07CFF`.

## 8. Límites

- La música solo se ha comprobado como "existe una pieza aparte"; no se ha escuchado ni comparado.
- Las cifras cuentan objetos, no lo que se ve en pantalla en cada momento: una sala puede tener muchas manchas fuera de cámara.
- El momento exacto en horas de juego es conocido por la comunidad, no medido.
