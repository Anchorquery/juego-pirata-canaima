# Cómo cuenta *Hollow Knight* su historia (y qué nos sirve para Canaima)

Análisis del 2026-12-09, para la tesis y para construir el relato de [Pirata de Canaima](../historia/00-Vision.md). Sigue a los análisis de [escala](analisis-escala-hollow-knight.md) y [rol](analisis-rol-hollow-knight.md).

Marcas: **M** = medido en los textos del juego · **I** = inferido de lo medido · **C** = conocido (resumen de la trama, interpretación propia o de la crítica, ver la sección de fuentes).

> **Sobre derechos de autor.** Los textos del juego se descifraron solo para medirlos y se quedan en `referencias-locales/` (fuera de Git). Aquí no se reproduce texto del juego: se resume con palabras propias y se dan cifras. Las claves internas (`KING_ABYSS_FINAL`, etc.) se citan para poder localizar cada fragmento en la copia local.

![Cómo está repartida la historia de Hollow Knight](../referencias-locales/hollow-knight/analisis/graficos/historia-hollow-knight.png)

## 1. Qué se analizó

- **M** 36 hojas de texto en inglés (y sus 36 equivalentes en español) de la copia local 1.5.12459: diálogos por personaje, tablillas, pensamientos del aguijón onírico, diario del cazador, objetos, títulos y zonas.
- **M** Texto narrativo (sin menús, créditos ni mensajes de mecenas): **48.312 palabras** en inglés, repartidas en **2.489 fragmentos**.
- Herramientas: `inventario_textos.py`, `analizar_historia.py` y `graficar_historia.py` en `referencias-locales/hollow-knight/analisis/`. Resultados en `historia-inventario.json` e `historia-analisis.json`.

## 2. La historia en pocas líneas (C)

Resumen propio, sin destripar más de lo necesario:

1. Un reino de insectos, Hallownest, fue fundado por un ser llegado de fuera (el Rey Pálido, un wyrm) que dio "mente" a los bichos y se proclamó eterno.
2. Antes de él, una tribu de polillas veneraba a otra luz, la Radiancia. Al llegar el rey, la tribu cambió de culto y **la antigua diosa quedó olvidada**.
3. La diosa olvidada vuelve **a través de los sueños** de los habitantes: es la infección, una luz naranja que los enloquece.
4. Para contenerla, el rey crea vasijas de Vacío (sus propios hijos), elige a una "pura" —el Caballero Hueco—, la encierra con la infección dentro y la sella con **tres Soñadores** que duermen para mantener el cierre.
5. El sello falla: la vasija no era tan vacía como se creía. El reino se pudre en ruinas que siguen proclamando su eternidad.
6. El protagonista es una vasija descartada que vuelve. Los finales van del **relevo** (ocupar el lugar del Caballero Hueco y prolongar el estancamiento) a **acabar con la causa** entrando en el sueño, si el jugador ha explorado lo opcional.

## 3. Cómo se cuenta: lo medido

### 3.1 Todo llega en fragmentos cortos

| Canal | % de palabras | Fragmentos | Mediana de palabras por fragmento |
|---|---:|---:|---:|
| Diálogo (juego base) | 56 % | 754 | 31 |
| Diálogo (expansiones) | 14 % | 450 | 6 |
| Diario del cazador: notas | 10 % | 169 | 27 |
| Pensamientos (aguijón onírico) | 7 % | 513 | **4** |
| Objetos y amuletos | 5 % | 211 | 9 |
| Diario: descripciones | 5 % | 170 | 13,5 |
| Tablillas e inscripciones | 2 % | 41 | 21 |

- **M** El **78 %** de los fragmentos tiene 30 palabras o menos. El diálogo más largo de todo el juego tiene 148 palabras (`LITTLE_FOOL_MEET`).
- **M** Los pensamientos que se leen con el aguijón onírico son 513 y la mitad tiene **4 palabras o menos**: un cadáver, una planta o un enemigo dice una frase rota y nada más.
- **I** Nadie explica la historia entera. El jugador la monta a partir de cientos de piezas pequeñas, repartidas por el mapa y casi todas opcionales.

### 3.2 Los protagonistas de la trama casi no hablan ni se nombran

- **M** El nombre de la diosa (*Radiance*) aparece **5 veces** en todo el texto narrativo; *Pale King*, **1 vez**; *White Lady* (la reina), **ninguna** fuera de los títulos. Se dice "el rey", "el wyrm", "la luz".
- **M** El Rey Pálido pronuncia **69 palabras** en todo el juego, y casi todas en una única visión tardía (`KING_ABYSS_FINAL`), donde se revela en tres frases qué es el protagonista.
- **M** Los tres Soñadores suman 345 palabras, y en su mayoría son pensamientos de dos o tres palabras.
- **M** La pieza que explica el origen de la plaga (la tribu de polillas que cambió de luz) está en el monólogo final de la Vidente: **181 palabras** (`WITCH_FINAL_1` y siguientes), al final de una misión opcional.
- **I** La revelación central se da **tarde, corta y como recompensa** de explorar. Lo que más se repite no es el nombre del villano, sino el lugar: *Hallownest* sale 165 veces.

### 3.3 Quien más habla no es quien cuenta la trama

- **M** Por palabras, los que más hablan en el juego base son Zote (2.492, un fanfarrón cómico con 58 "preceptos" absurdos), el Viejo Insecto del pueblo (1.868), Lemm el comerciante de reliquias (1.589), Cornifer el cartógrafo (1.510), la Vidente (1.460) y Quirrel (1.357).
- **I** Son personajes **de servicio o de humor**: venden, cartografían, se ríen de sí mismos. La melancolía del mundo se compensa con gente cálida o ridícula, y la trama se esconde entre sus líneas.
- **C** Quirrel, Cornifer y Hornet aparecen **en varias zonas** y cambian entre una visita y otra. Son el hilo humano que acompaña la exploración.

### 3.4 Dos voces que se contradicen

- **M** Las tablillas hablan con la **voz oficial del reino**: proclaman que es la única civilización, eterna y perfecta (`TUT_TAB_02`, `PILGRIM_TAB_01`, `RUINS_FOUNTAIN`).
- **M** Los pensamientos de los muertos son la **voz privada**: cansancio, hambre, perdón, nostalgia (`TRAM_WORKER_03`, `LIGHTHOUSE_CORPSE`, `WATCHER_SPIRE_CORPSE_02`).
- **I** El juego no dice que el reino mentía: pone el monumento y, al lado, el cadáver que piensa otra cosa. El jugador saca la conclusión. Es la técnica que más carga de sentido con menos palabras.
- **M** La plaga apenas se nombra (63 apariciones de la familia "plaga/infección/locura", 15 de ellas en el diario del cazador). Se **ve**: ojos naranjas, cadáveres que se levantan, el pueblo que se vacía.

### 3.5 De qué se habla (palabras clave por familia)

| Familia | Apariciones |
|---|---:|
| rey / reino / monarca | 241 |
| sueño / dormir | 204 |
| hogar / regreso / soledad | 169 |
| vacío / abismo / sombra | 145 |
| luz / resplandor | 137 |
| mente | 107 |
| memoria / olvido | 102 |
| sello / atadura / contención | 101 |
| muerte | 89 |
| eterno / cambio | 73 |
| plaga / infección / locura | 63 |
| sacrificio / coste / deber | 47 |

- **M** Hay una pareja de opuestos: **luz** (137) frente a **vacío** (145). Es también la pareja de colores del juego: naranja de la infección frente a negro y blanco del Vacío.
- **I** El **sacrificio**, que es el tema central de la trama, es la familia menos nombrada (47). Se cuenta con la estructura (el sello, los Soñadores, el relevo del final), no con palabras.

> Limitación: son recuentos de palabras en inglés, no un análisis semántico. Sirven para comparar pesos, no para afirmar qué "significa" el juego.

## 4. En qué se fundamenta y qué alegorías se le leen

Hay que separar tres cosas que en internet suelen mezclarse.

### 4.1 Lo que dice Team Cherry (declaraciones)

- **Origen:** el personaje salió de una *game jam* de 2013 (un caballero insecto que caza para no morir de hambre) y el escenario de otra jam con el tema "bajo la superficie". Usaron insectos porque eran fáciles de dibujar y animar [MCV; Game Informer].
- **Influencias declaradas: solo videojuegos.** *Zelda II*, *Faxanadu*, *A Link to the Past*, *Majora's Mask*, *Metroid*, *Castlevania* y *Mega Man*. De *Zelda II* les gustaba un pueblo lleno de gente con la que hablar, frente a la soledad de *Metroid* [MCV; Source Gaming]. Pellen dice que apenas jugó a *Dark Souls*; Gibson admite que comparten atmósfera [MCV].
- **No hay declaraciones** sobre libros, mitos o temas como religión, colonización, sacrificio o estancamiento. Lo que repiten es el **descubrimiento**: que cada jugador sienta que su viaje es suyo y que no sepa del todo adónde va [MCV; Source Gaming].
- **Método:** primero el mundo, después los niveles; el mundo "sugiere" qué más vive en él. Confían en el jugador: le dan poca guía y lo dejan escarbar [ACMI]. No les importa que no todos encuentren lo mismo (2ª mano) [Nintendo Life/Kotaku].
- La Sombra (lo que deja el jugador al morir) **nació como mecánica** y después dio forma al trasfondo del personaje [Game Informer].
- Los personajes hablan un idioma inventado, sin sentido [St. Onge].

### 4.2 Lo que lee la crítica académica (interpretaciones)

| Autor | Lectura | Uso en la tesis |
|---|---|---|
| Grunberg (2024), *Games and Culture* | El reino como **Omelas** de Le Guin: su prosperidad se sostiene sobre el sufrimiento de un ser sacrificado (el Caballero Hueco). Los finales dan al jugador el poder de "irse" o de romper el pacto. | La referencia más sólida sobre el **sacrificio**. Encaja con nuestro dilema. |
| Andriano y Caracciolo (2025), *Eludamos* | El jugador como **arqueólogo aficionado** que reconstruye una catástrofe a partir de huellas; mapa incompleto como opacidad deliberada. | Útil para el método narrativo. Tiene errores de trasfondo: citarlo con cuidado. |
| Hao (2025), DiGRA | Los momentos en que el juego quita el control dan vida interior a los personajes. La minera que se infecta poco a poco combina muerte sin coste y pérdida irreversible. | Cómo hacer que una pérdida pese en un juego donde morir no cuesta. |
| St. Onge (2019), reseña en GDC Vault (no revisada por pares) | Tema: **voluntad frente a vacuidad**; Vacío y Resplandor como equilibrio. El trasfondo es premio por explorar y los personajes lo cuentan con sus sesgos. | Confirma nuestras mediciones de la sección 3. |

### 4.3 Lo que lee la comunidad (no es canon)

- **Colonización:** Hallownest como poder que desplazó a la tribu de polillas y a su diosa, con la infección como venganza del culto olvidado. Solo hay un borrador académico sin publicar (Wellesley) que lo trata; dice que nadie lo ha estudiado formalmente.
- **Dioses viejos contra nuevos y estancamiento** (el reino que quiso ser eterno y se pudrió): muy citados por fans y vídeoensayos, sin respaldo de los autores ni de la academia.

### 4.4 Qué se puede afirmar en la tesis

- **Medido:** el reparto en fragmentos, el silencio de los personajes centrales y el contraste entre la voz oficial y la privada (sección 3).
- **Declarado:** mundo antes que trama, misterio deliberado, confianza en el jugador y raíces en videojuegos, no en mitología.
- **Interpretado:** sacrificio (Grunberg), arqueología del jugador (Andriano y Caracciolo). La colonización y la religión hay que presentarlas como lecturas de la comunidad.
- **I** Esto marca una diferencia con nosotros: *Hollow Knight* inventa su mitología y deja que otros le pongan alegorías. Canaima parte de **una geografía y unas creencias reales**. Nuestras alegorías no serán una lectura posterior: estarán desde el principio, así que hay que documentarlas y tratarlas con respeto (ver 5.2).

## 5. Qué nos sirve para Canaima

### 5.1 El parecido de premisa (cuidado)

Nuestra premisa ✅ ya decidida tiene **el mismo esqueleto** que *Hollow Knight*:

| | Hollow Knight | Canaima (decidido) |
|---|---|---|
| El sello | El Caballero Hueco y tres Soñadores | La reliquia ([El-Conflicto](../historia/03-Mundo/El-Conflicto.md)) |
| Qué contiene | La luz olvidada (infección) | La maldición ligada a [Kanaima](../historia/03-Mundo/Kanaima.md) |
| Cómo se ve | Naranja, ojos brillantes, cuerpos que se levantan | Violeta, ceniza, ríos como tinta |
| Dilema final | Prolongar el estancamiento o atacar la causa | Revivir a la esposa o sanar Canaima |
| "Tercera vía" | El protagonista ocupa el lugar del sello (final base) | ❓ "él se queda como guardián del sello" |

- **I** La tercera vía que plantea [El-Conflicto](../historia/03-Mundo/El-Conflicto.md) es, casi literalmente, el final base de *Hollow Knight*. No está decidida (❓) y no la decido yo, pero si se elige conviene darle un sentido propio para que no se lea como copia.
- **I** Lo que ya nos separa, y vale la pena cuidar: el pirata **tiene voz y un motivo personal** (su esposa); el protagonista de *Hollow Knight* es mudo y casi vacío. Y la culpa es **suya** (él robó el sello), no heredada de un rey.

### 5.2 Kanaima no es la Radiancia

- **C** La Radiancia es una diosa inventada. **Kanaima es una creencia real** de pueblos vivos, y nuestras propias notas ya lo advierten ([Kanaima](../historia/03-Mundo/Kanaima.md), `docs/folclore-jefe-demo.md`).
- **I** La alegoría de *Hollow Knight* —un dios antiguo olvidado que vuelve como plaga— no se puede trasladar tal cual: convertiría una creencia pemón en "la plaga". La opción que ya anotaste en [El-Conflicto](../historia/03-Mundo/El-Conflicto.md) (la maldición **toma la forma** de Kanaima, no es Kanaima) es la que respeta esa diferencia.

### 5.3 Propuestas 🟡 (para que decidas)

Ninguna está aplicada en el diseño. Son ideas sacadas del análisis:

1. 🟡 **Dos voces.** Una voz pública (lo que dejaron escrito o contado los de fuera: el diario de otros buscadores de reliquias que ya figura en [Indice-trasfondo](../historia/05-Trasfondo/Indice-trasfondo.md), placas de expedición, mapas) frente a una voz privada (lo que piensan los seres corrompidos). Que se contradigan sin que nadie lo explique.
2. 🟡 **Ver lo invisible como "aguijón onírico".** El poder [Ver lo invisible](../historia/04-Poderes/Poderes.md) (ojos de los [Mawari](../historia/03-Mundo/Mawari.md)) podría, además de abrir caminos, dejar oír el pensamiento corto de cadáveres, enemigos y plantas corrompidas. Une historia y mecánica como hace *Hollow Knight*.
3. 🟡 **Presupuesto de palabras por canal**, tomado de las medianas de *Hollow Knight*: pensamientos de 3–6 palabras, inscripciones de unas 20, notas de diario de unas 25–30, diálogos de unas 30 por pantalla. Para la Gran Sabana del corte vertical (20–30 min) bastaría con un personaje de 600–1.500 palabras en total (la escala de Quirrel o Cornifer), unos 10 pensamientos, 2–3 inscripciones y 5–8 notas.
4. 🟡 **La revelación, tarde y corta.** El paso 2 del arco ("descubre que él causó la plaga") podría llegar como el de *Hollow Knight*: pocas frases, muy tarde y como recompensa de explorar, no como cinemática al principio. Encaja con la decisión ✅ de no explicar al jugador lo sucedido al inicio.
5. 🟡 **Un personaje cálido o cómico que vuelve.** Un compañero de camino que aparece en varias zonas y cambia (como Quirrel o Cornifer), y alguien con humor para equilibrar el tono melancólico.
6. 🟡 **Mostrar la maldición más que nombrarla.** En *Hollow Knight* la plaga casi no se nombra. Aquí el violeta, la ceniza y los ríos de tinta ya hacen ese trabajo: los textos pueden hablar de otras cosas (la esposa, el cansancio, lo que se perdió).
7. 🟡 **El final mejor, ligado a lo opcional.** En *Hollow Knight*, atacar la causa exige haber explorado lo opcional. Si decides que hay varios finales (❓ en [00-Vision](../historia/00-Vision.md)), esa es una forma probada de ligarlos al juego y no a una elección de menú.

### 5.4 Preguntas que *Hollow Knight* responde y nosotros aún no (❓, para ti)

- ¿Quién puso el sello y por qué? En *Hollow Knight* fue el propio rey y su motivo es ambiguo: proteger a su pueblo y conservar su reino eterno.
- ¿Qué precio tuvo poner el sello? Allí: los hijos del rey y tres guardianes dormidos para siempre.
- ¿Quién recuerda lo que pasó? Allí, casi nadie: el olvido es parte de la plaga.

## 6. Fuentes

**Declaraciones de Team Cherry**
- [MCV] *When We Made… Hollow Knight* (2018): https://mcvuk.com/when-we-made-hollow-knight/
- [Game Informer] *The Making of Hollow Knight* (2018): https://www.gameinformer.com/2018/10/16/the-making-of-hollow-knight
- [Source Gaming] Entrevista en BitSummit 2018: https://sourcegaming.info/2025/04/09/straight-from-the-source-team-cherry/
- [ACMI] *From Ludum Dare to Pharloom* (2025): https://www.acmi.net.au/stories-and-ideas/from-ludum-dare-to-pharloom/
- [Nintendo Life/Kotaku] (2018, 2ª mano): https://www.nintendolife.com/news/2018/08/hollow_knight_developers_dont_mind_if_you_miss_secrets_in_their_game

**Análisis académicos y críticos**
- Grunberg, A. (2024). The Ones Who Walk Away from Hallownest. *Games and Culture*, 19(4), 433–448. https://doi.org/10.1177/15554120231166769
- Andriano y Caracciolo (2025). Metroidvania Ecologies. *Eludamos*, 16(2), 9–28. https://doi.org/10.7557/ejcgc.v16i2.7958
- Hao, X. (2025). Embody Kin with Games. Actas de DiGRA 2025. https://dl.digra.org/index.php/dl/article/download/2485/2478/2514
- St. Onge, G. (2019). *Hollow Knight Narrative Review* (estudiante, GDC Vault). https://media.gdcvault.com/gdc2020/GameNarrativeReview/Gabriel%20St.%20Onge_Hollow%20Knight%20Narrative%20Review.pdf
- Horn (2019). Comparación con *Ori*, ISEA (solo resumen). https://isea-archives.siggraph.org/presentation/of-insects-wisps-and-uncertainty-a-hermeneutical-comparative-analysis-of-ori-and-the-blind-forest-and-hollow-knight-presented-by-horn

**Lecturas de la comunidad**
- Borrador sin publicar de Wellesley (colonización): https://cs.wellesley.edu/~pmwh/mvmap/papers/dm_in_hk_and_yi/dm_in_hk_and_yi.md

No se pudieron abrir (citarlas solo de segunda mano): la entrevista de Kotaku, la página de Kickstarter y la entrevista de Nintendo Australia sobre los personajes cómicos.

Datos propios: hojas de texto de la copia local 1.5.12459, descifradas y medidas con los scripts citados en la sección 1.
