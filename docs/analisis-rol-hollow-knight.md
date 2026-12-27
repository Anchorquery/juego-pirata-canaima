# Hollow Knight: el sistema de rol

Análisis del 2026-12-09 sobre la copia local 1.5.12459. Mide cómo Hollow Knight da sensación de rol sin niveles: amuletos y muescas, mejoras del aguijón, vida y alma, economía de geo, tiendas y muerte. Sirve para decidir los puntos 🟡 y ❓ de la sección de rol del [documento de diseño](../historia/08-Diseno/Diseno-del-juego.md).

Marcas: **M** medido en los datos o el código; **I** inferido de lo medido; **C** conocido del juego pero no comprobado en esta copia (suele vivir en máquinas de estados PlayMaker, que no se han leído).

![Amuletos, aguijón y precios](../referencias-locales/hollow-knight/analisis/graficos/rol-hollow-knight.png)

## Resultado principal

**Hollow Knight no tiene experiencia ni niveles (M): `PlayerData` no guarda ningún campo de ese tipo.** Todo el crecimiento del personaje sale de cinco fuentes, cada una con un límite fijo:

| Fuente | Del inicio al máximo | Cómo se consigue |
|---|---|---|
| Vida | 5 → 9 máscaras; 4 fragmentos por máscara (M) | Explorar, misiones y la tienda de Sly |
| Alma | 99 de alma + 3 vasijas de reserva de 33; 3 fragmentos por vasija (M) | Explorar y la tienda de Sly |
| Aguijón | Daño 5 → 9 → 13 → 17 → 21, 4 mejoras (M) | El herrero: geo y mineral pálido (C) |
| Muescas | 3 → 11 (M) | Salubra vende 4; el resto se encuentra (C) |
| Amuletos | 40, con un coste de 1 a 5 muescas (M) | Explorar, jefes, tiendas y misiones |

El jugador nunca gana un número a cambio de su tiempo. Gana un objeto que encontró en un sitio concreto. Por eso explorar es la forma de mejorar y no hace falta repetir combates para subir de nivel.

## 1. Amuletos y muescas

**Medido:**
- Hay 40 amuletos. Lo que cuestan en muescas (valor inicial en `PlayerData`):
  - 10 cuestan 1 muesca, 16 cuestan 2, 9 cuestan 3 y 4 cuestan 4.
  - Uno solo cuesta 5. Al completarlo cambia de forma y pasa a costar 0.
- Entre todos suman 90 muescas, y el jugador tiene como mucho 11: puede llevar a la vez una octava parte de lo que posee.
- **Pasarse de muescas** está permitido: se puede equipar un amuleto aunque falten muescas. La penalización es clara: todo el daño recibido se duplica (`HeroController`, `TakeHealth(damageAmount * 2)`).
- **Los efectos son números pequeños y legibles.** Ejemplos leídos en el código:

  | Amuleto | Efecto |
  |---|---|
  | Atrapaalmas / Devoraalmas | +3 / +8 de alma por golpe (un golpe normal da 11). |
  | Largoaguijón | +20 % de alcance. |
  | Marca de orgullo | +30 % de alcance. |
  | Corte rápido | Recarga del ataque de 0,41 s a 0,25 s. |
  | Coraza robusta | Invulnerabilidad de 1,3 s a 1,75 s. |
  | Codicia frágil | +20 % de geo, redondeado hacia arriba. |
  | Maestro de las embestidas | Recarga de la embestida de 0,6 s a 0,4 s. |

- Los nombres de la tabla siguiente son los de la traducción oficial al español. El número de amuleto se comprobó con su efecto en el código.

| Muescas | Amuletos |
|---|---|
| 1 | Enjambre recolector, Brújula caprichosa, Canción de larvas, Blasón del defensor, Espinas de agonía, Cuerpo firme, Hongo con esporas, Gloria del Maestro de aguijones, Portador onírico, Maestro de Sprints |
| 2 | Coraza robusta, Coraza de baldur, Furia de los caídos, Corazón de saviavida, Duro golpe, Sombra afilada, Largoaguijón, Atrapaalmas, Útero brillante, Corazón frágil, Codicia frágil, Forma de Unn, Maestro de las embestidas, Tuercehechizos, Canción de Tejedora, Niño de Grimm |
| 3 | Concentración rápida, Núcleo de saviavida, Tremanido, Marca de orgullo, Piedra de chamán, Fuerza frágil, Corte rápido, Elegía de la Larvamosca, Escudo Onírico |
| 4 | Devoraalmas, Bendición de Joni, Sangrecolmena, Concentración profunda |
| 5 → 0 | Alma de rey / Corazón del vacío |

**Interpretación (I):**
- El coste en muescas, y no la rareza, es lo que equilibra los amuletos. Los de 1 muesca son ayudas pequeñas o de comodidad. Los de 3 y 4 cambian la forma de jugar: más alma, hechizos más fuertes, curarse de otra manera.
- Con 11 muescas caben unos 4 o 5 amuletos. El jugador tiene que elegir un estilo, y cambiarlo cuesta poco porque se hace en cualquier banco.
- Hay amuletos que solo valen en combinación (Corte rápido con Marca de orgullo, Atrapaalmas con Piedra de chamán). Esa combinatoria es la que da profundidad de rol sin estadísticas.

## 2. El aguijón: la única mejora de daño

**Medido:**
- El daño pasa de 5 a 21 en 4 pasos de +4.
- Las mejoras cuestan 250, 800, 2000 y 4000 geo (hoja `Prices`). Según el juego, también piden mineral pálido a partir de la segunda (C).
- Se cruzó ese daño con la vida (`hp`) de los 1479 enemigos con geo del mundo, sin contar el Panteón, los sueños ni el Palacio Blanco:

| Aguijón | Golpes (mediana) | De 1 golpe | En 3 golpes o menos |
|---|---|---|---|
| 5 (inicial) | 4 | 4 % | 43 % |
| 9 | 3 | 12 % | 71 % |
| 13 | 2 | 25 % | 83 % |
| 17 | 2 | 45 % | 93 % |
| 21 | 1 | 60 % | 95 % |

**Interpretación (I):**
- La vida de los enemigos no crece con el jugador: el mismo enemigo tiene la misma vida durante toda la partida. Mejorar el aguijón se nota de forma directa: la zona del principio pasa de 4 golpes a 1.
- Es la sensación de «me he hecho más fuerte» de un juego con niveles, pero sin escalar el mundo.
- Las mejoras son pocas (4) y caras, así que cada una se recuerda.

## 3. Vida, alma y curación

**Medido:**
- **Vida:**
  - Se empieza con 5 máscaras y el máximo es 9.
  - Cada máscara se completa con 4 fragmentos.
  - Sly vende 4 fragmentos por 150, 500, 800 y 1500 geo.
- **Alma:**
  - La barra llega a 99.
  - Un golpe con el aguijón da 11 de alma, o 6 si la barra está llena y lo que entra va a las reservas.
  - Hay 3 vasijas de reserva de 33.
  - Sly vende 4 fragmentos de vasija por 550, 900, 1400 y 2200 geo.
- **Curación:** concentrarse gasta 33 de alma, es decir, 3 golpes de aguijón por cada máscara recuperada (`focusMP_amount`).

**Interpretación (I):** el alma une el ataque y la curación. Para curarse hay que haber atacado antes. Eso empuja a jugar agresivo y hace de cada golpe un recurso.

## 4. Economía de geo

**Medido:**
- **Monedas de geo:** valen 1, 5 y 25 (`GeoControl`).
- **Lo que suelta cada enemigo:** la mediana es de 0,3 geo por punto de vida. En total hay 170 tipos de enemigo con geo, en 1479 colocaciones.
- **Matar a todos los enemigos una vez da unos 14 600 geo.** Deepnest es la zona más rica, con 3300.
- **Comprar todo lo principal cuesta unos 29 900 geo:** amuletos, muescas, mapas, aguijón, fragmentos, objetos y marcas de mapa.
- **Lo que no son tiendas:**
  - Coliseo: entradas de 100, 450 y 800.
  - Estaciones de ciervo: de 50 a 300.
  - Peajes de bancos y puertas: de 50 a 250.
  - Lemm compra reliquias por 200, 450, 800 y 1200.
  - Las tres versiones irrompibles de los amuletos frágiles cuestan 9000, 12 000 y 15 000.

| Lo que se compra | Precios (geo) | Cómo suben |
|---|---|---|
| Mejoras de aguijón | 250, 800, 2000, 4000 | ×16 |
| Fragmentos de vasija (Sly) | 550, 900, 1400, 2200 | ×4 |
| Fragmentos de máscara (Sly) | 150, 500, 800, 1500 | ×10 |
| Muescas (Salubra) | 120, 500, 900, 1400 | ×12 |
| Amuletos de tienda | de 120 a 800 | precio fijo |
| Mapas de zona (Iselda) | de 40 a 200; el primero, el de los Cruces | precio fijo |
| Pluma (para dibujar el mapa) | 120 | — |
| Linterna | 1800 | — |

**Interpretación (I):**
- **Los enemigos solo pagan la mitad de lo que se puede comprar.** El resto llega explorando: rocas de geo, cofres y reliquias que se venden. Esas fuentes no se contaron aquí. Explorar está pagado en moneda, no solo en objetos.
- **Los precios suben con cada compra de la misma línea.** Así el geo sigue importando hasta el final y comprar pronto la primera unidad es barato.
- **El mapa es barato a propósito.** El de la primera zona cuesta 40 y el más caro 200. El juego quiere que todos lo compren, pero después de haberse perdido un poco.

## 5. Muerte y bancos

**Medido:**
- **Al morir el alma máxima baja a 66** (`StartSoulLimiter`, de 99 a 66) hasta que se recupera la sombra. Con 66 se lanzan 2 hechizos en lugar de 3.
- La partida guarda la sala y la posición de la sombra (`shadeScene`, `shadeMapPos`) y una reserva de geo (`geoPool`).
- **Hay 47 bancos** (`RestBench`) para unas 350 salas de exploración: uno cada 7 salas.
- Algunos bancos y puertas cobran peaje (de 50 a 250 geo).

**Conocido (C):** al morir, todo el geo pasa a la sombra, que espera donde murió el jugador. Vencerla devuelve el geo y el alma; morir otra vez antes de recuperarla pierde ese geo para siempre.

**Interpretación (I):** la muerte castiga el riesgo, no el tiempo. Perder geo duele más cuanto más se acumula, así que invita a gastar antes de explorar lejos. Perder un tercio del alma hace más difícil volver por la sombra, pero no imposible.

## 6. Qué se puede tomar para Canaima

Se comparan con lo que dice el documento de diseño. Son propuestas: decide el autor.

1. **Niveles: la opción A o la C del documento, no la B.** Los datos muestran que se sostiene un juego entero de rol sin experiencia. Si el árbol de Wadaka (opción C) se mantiene, conviene que sus nodos sean **cambios de forma de jugar**, como los amuletos, y no +x % de estadísticas, que es lo que Hollow Knight evita.
2. **Amuletos (tallas pemonas) con coste en ranuras de 1 a 4.** Unas 3 ranuras al empezar y 10–11 al final. Que se puedan sobrecargar con una penalización clara (daño ×2). Para la Gran Sabana bastan 2–3 tallas de 1–2 ranuras.
3. **Una sola mejora de daño, con pocos pasos y fácil de notar.** Que el daño suba sin que suba la vida de los enemigos. Con la vida de los enemigos de la demo, se puede ajustar para que el primer enemigo pase de unos 4 golpes a 1 entre el inicio y el final.
4. **Moneda que no alcanza con solo combatir.** Más o menos la mitad debería salir de explorar: cofres, rocas y objetos para vender. Precios que suben dentro de cada línea de compra.
5. **Eco maldito como la sombra:** el eco se queda la moneda, y mientras no se recupera el espíritu máximo baja un tercio. Esto encaja con el 🟡 actual del documento.
6. **Puntos de descanso cada 6–8 salas**, y ahí es donde se cambian las tallas.
7. **Mapa barato que se compra**, como el 🟡 del documento: el de la primera zona, a un precio que el jugador pueda pagar en pocos minutos.

## Método y límites

- **Datos:**
  - Valores iniciales de `PlayerData` (el primero de cada campo; los posteriores son de depuración).
  - `HealthManager` de las 501 escenas: vida y geo pequeño, mediano y grande de cada colocación.
  - `ShopItemStats` de los recursos compartidos.
  - `RestBench` y `TransitionPoint` de cada escena.
- **Precios:** salen de la hoja de idioma `Prices`. El juego la guarda cifrada (AES-ECB con la clave de la clase `StringEncrypt`) y se descifró solo para leer cifras y nombres cortos. No se copian descripciones ni textos del juego.
- **No medido:**
  - Las rocas de geo, los cofres y los jefes con geo especial. Las cifras de geo son solo de enemigos.
  - La reaparición de enemigos al descansar, de la que depende cuánto geo se puede repetir.
  - Las máquinas de estados (el herrero, la sombra, las recompensas de misiones).
- **Filtros:** los enemigos «con geo» descartan objetos con `HealthManager` que no sueltan nada, como paredes rompibles o enemigos de los sueños. Los de más de 2000 de vida, que son jefes y casos especiales, quedan fuera del cálculo de golpes.
- **Scripts y datos** (fuera de Git): `referencias-locales/hollow-knight/analisis/examinar_rol_escenas.py`, `examinar_tiendas.py`, `leer_textos.py`, `resumir_rol.py`, `graficar_rol.py`, `rol-*.json` y `codigo/PlayerData.cs`, `ShopItemStats.cs`, `GeoControl.cs` y `StringEncrypt.cs`.
