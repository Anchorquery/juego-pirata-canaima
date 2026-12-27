# Catálogo de enemigos de referencia: Hollow Knight medido y plan para Pirata de Canaima

> Documento de análisis. **No decide nada del juego**: todo lo que propone para *Pirata de Canaima* está marcado 🟡 (propuesta) y los nombres y el folclore de las criaturas siguen ❓ (abiertos). Hollow Knight (HK) sirve aquí **para medir cantidades y patrones**, no para copiar criaturas, nombres, arte ni diseños.

Fuentes: el censo de 194 tipos (`referencias-locales/hollow-knight/analisis/enemigos/censo-enemigos.json`), sus rugidos medidos (`rugidos.json`), el análisis previo [`docs/analisis-enemigos-hollow-knight.md`](analisis-enemigos-hollow-knight.md), el diseño del juego [`historia/08-Diseno/Diseno-del-juego.md`](../historia/08-Diseno/Diseno-del-juego.md) y la ficha de ejemplo [`docs/enemigos/ewaipanoma.md`](enemigos/ewaipanoma.md).

## 0. Cómo leer este documento

### Palabras que se usan (sin jerga)

| Palabra | Qué significa aquí |
|---|---|
| **Tipo** | Cada enemigo distinto que el juego tiene guardado (194 en HK). Dos tipos pueden ser el mismo bicho con otro color. |
| **Patrón** | Una forma de comportarse. Si dos tipos se mueven y atacan igual y solo cambian vida o color, son **un patrón y una variante**. |
| **Variante** | Un tipo que reutiliza el comportamiento de otro (patrón base) con cambios: más vida, otro aspecto o un ataque añadido. |
| **Aviso** | El tiempo desde que el enemigo empieza a prepararse (levanta el brazo, se agacha) hasta que el golpe puede hacer daño. Es lo que el jugador tiene para reaccionar. |
| **Activo** | El tiempo durante el cual el golpe hace daño. |
| **Recuperación** | El tiempo después del golpe en que el enemigo queda expuesto y no puede volver a atacar. Es la ventana para castigarlo. |
| **Contacto** | Daño por tocar el cuerpo del enemigo, sin que ataque. |
| **Rol** | La función del enemigo en una sala: relleno fácil, molestia, muro, disparador, prueba fuerte… (sección 1.1). |
| **Amenaza 1–5** | Nota de peligro calculada con vida, daño y número de ataques (sección 1.2). 1 = un insecto que cae de dos golpes; 5 = jefe de final de juego. |
| **Pronto / medio / tarde / posjuego** | En qué parte de la partida aparece por primera vez. *Posjuego* = contenido añadido para después de terminar la historia (combates de revancha y sueños). |
| **FSM** | Siglas inglesas de «máquina de estados»: la lista de estados de un enemigo (patrullar, avisar, atacar, recuperarse…) y cómo pasa de uno a otro. Es lo que leímos del juego. En nuestro proyecto el equivalente es `LimboHSM`. |

### Marcas de fiabilidad

Cada cifra lleva una de estas marcas, como en el análisis previo:

- **M — medido**: leído directamente de los archivos del juego (vida, daño, estados, tiempos de animación, componentes).
- **I — inferido**: deducido de lo medido con una regla escrita aquí (por ejemplo, «si un estado se llama *Shield* y activa invulnerabilidad direccional, tiene escudo»). Puede fallar en casos raros; las reglas están en `catalogo.py`.
- **C — conocimiento general**: lo que se sabe del juego por haberlo jugado o por la comunidad (en qué zona está, qué nombre tiene, qué variante es de cuál) y que no se ha comprobado en los archivos.

### Límites honestos

- Los **tiempos** son de las cadenas de ataque que el censo pudo reconstruir: **327 ataques de 111 tipos** (M). Los demás tipos no tienen ataque medible (solo contacto) o su cadena está repartida en varias FSM.
- **Activo = 0,0 s** en saltos y embestidas significa que el daño no tiene ventana propia: hace daño el **cuerpo** durante todo el movimiento (contacto).
- El **número de ataques** cuenta avisos distintos de la FSM (estados *Antic*). En jefes con fases puede contar dos veces el mismo golpe en versión rápida y lenta: es una cota alta, no exacta.
- **«Ve detrás»** casi nunca se pudo medir: sabemos que hay una zona de alerta, pero no su forma. Donde pone *«alrededor, C»* es conocimiento general.
- **Zona y momento** salen de las escenas donde aparece el tipo (M) traducidas a zonas por el prefijo del nombre de la escena (C). Los tipos que solo aparecen invocados por otro no tienen escena propia: zona *«(prefab/invocado)»*.

## 1. Clasificación de los 194 tipos

### 1.1 Reglas para asignar el rol (I)

Se aplican en este orden. La primera que se cumple decide.

| Rol | Regla | Qué hace en una sala |
|---|---|---|
| **Fauna / no hostil** | No hace daño o el censo lo marca como fauna (13 tipos). | Decorado vivo. |
| **Otro** | Objeto, maniquí o trozo de un jefe (4 tipos). | No es un enemigo en sí. |
| **Jefe** | Arena propia, barra de jefe, fases (C) — 50 tipos. | Examen final de una zona o reto opcional. |
| **Minijefe** | Combate de arena sin ser jefe de zona (C) — 4 tipos. | Prueba a mitad de zona; suele guardar una mejora. |
| **Élite** | Vida ≥ 100, o pesado/con escudo con 2 ataques o más y vida ≥ 60 — 19 tipos. | Enemigo normal pero exigente; se ve poco. |
| **Tanque** | Pesado o con escudo, o vida ≥ 50 — 20 tipos. | Muro: aguanta y obliga a buscar el hueco. |
| **A distancia** | Dispara y casi no se mueve, o solo tiene proyectiles — 17 tipos. | Obliga a acercarse o a esquivar desde lejos. |
| **Hostigador** | Volador que persigue, embiste, salta, se entierra o invoca — 40 tipos. | Molesta, interrumpe, no deja quieto al jugador. |
| **Carne de cañón** | El resto — 27 tipos. | Relleno fácil que da espíritu y sensación de poder. |

Total de combate: **177 tipos** (194 menos 13 de fauna y 4 «otros»).

### 1.2 Fórmula de amenaza (I)

`puntos = log10(vida) × 1,2 + 0,5 si hace 2 de daño o más + 0,2 por ataque (máx. 4) + 0,4 si tiene escudo o caparazón + 0,3 si dispara`. Los jefes valen al menos 4,2 y los minijefes 3,6; la fauna, 0,5. Se redondea y se recorta a 1–5.

Por qué así: la vida pesa en escala logarítmica porque pasar de 8 a 16 de vida se nota mucho más que pasar de 800 a 816; el daño doble y el escudo cambian cómo hay que jugar; cada ataque más es una cosa más que aprender.

Reparto: amenaza 1 = 30 tipos, 2 = 78, 3 = 28, 4 = 42, 5 = 16 (I).

### 1.3 Movimiento (M/I)

| Movimiento | Cómo se decide | Tipos de combate |
|---|---|---|
| **Caminante** | Componente `Walker` o velocidad horizontal; por defecto. | 84 |
| **Volador** | Arquetipo volador, estados de vuelo sin gravedad o acciones de persecución aérea. | 67 |
| **Fijo** | Torreta o sin movimiento propio. | 12 |
| **Trepador** | Componentes `Climber`/`Crawler` (camina por paredes y techos). | 5 |
| **Saltador** | Se desplaza a saltos. | 5 |
| **Enterrado** | Sale del suelo para atacar. | 4 |

### 1.4 La tabla completa

Ordenada por rol y, dentro de cada rol, por momento de aparición y vida. «Ataques» = número de avisos distintos (0 = solo hace daño al tocarlo). Daño en máscaras (corazones). Zona: la de su aparición más temprana.

<!-- T:Tabla 1 -->

## 2. Repertorio de comportamientos

Cada punto lleva primero una **tabla resumen** (por grupos: *normales* = carne de cañón, hostigador y a distancia, 84 tipos; *pesados* = tanque y élite, 39; *jefes* = jefe y minijefe, 54) y después la **tabla tipo a tipo** generada del censo.

### 2.1 Ataques

#### Tiempos por clase de ataque (M)

Mediana y, entre corchetes, el 50 % central (del cuartil 25 al 75). n = ataques medidos.

| Clase | Grupo | n (tipos) | Aviso (s) | Activo (s) | Recuperación (s) |
|---|---|---|---|---|---|
| Cuerpo a cuerpo | normales | 8 (8) | 0,58 [0,42–0,75] | 0,20 [0,08–0,80] | 0,50 [0,42–0,50] |
| Cuerpo a cuerpo | pesados | 19 (14) | 0,54 [0,25–0,67] | 0,10 [0,05–0,46] | 0,67 [0,58–0,71] |
| Cuerpo a cuerpo | jefes | 39 (23) | 0,50 [0,30–0,67] | 0,42 [0,10–0,77] | 0,38 [0,20–0,50] |
| Embestida / carga | normales | 13 (11) | 0,35 [0,33–0,42] | 0,58 [0,08–1,10] | 0,13 [0,08–0,25] |
| Embestida / carga | pesados | 10 (8) | 0,50 [0,42–0,50] | 0,17 [0,00–0,95] | 0,75 [0,60–0,75] |
| Embestida / carga | jefes | 29 (25) | 0,42 [0,25–0,56] | 0,30 [0,25–0,43] | 0,33 [0,25–0,42] |
| Salto / pisotón | normales | 7 (5) | 0,08 [0,00–0,50] | contacto | — |
| Salto / pisotón | pesados | 11 (9) | 0,25 [0,25–0,33] | contacto | 0,65 [0,60–0,71] |
| Salto / pisotón | jefes | 60 (21) | 0,30 [0,20–0,33] | 0,00 [0,00–0,15] | 0,30 [0,25–0,93] |
| Proyectil | normales | 11 (11) | 0,42 [0,33–0,50] | 0,18 [0,08–0,58] | 1,08 [0,62–2,00] |
| Proyectil | pesados | 8 (8) | 0,50 [0,20–0,50] | 0,00 [0,00–0,25] | 0,50 [0,27–1,00] |
| Proyectil | jefes | 70 (29) | 0,42 [0,33–0,60] | 0,59 [0,50–0,83] | 0,30 [0,30–0,33] |
| Área / onda por el suelo | pesados | 5 (5) | 0,50 | 1,80 | — |
| Área / onda por el suelo | jefes | 22 (11) | 0,40 [0,30–0,50] | 0,25 [0,20–1,50] | 0,33 [0,17–0,38] |
| Explosión | todos | 8 (7) | 0,33 [0,33–0,45] | 0,35 [0,00–0,90] | 0,87 [0,64–1,10] |
| Invocación | todos | 6 (6) | 0,25 [0,20–0,30] | 0,39 | 0,85 |

Lo que dicen estas cifras, en llano:

- **El aviso casi no cambia entre un enemigo débil y un jefe**: ronda **0,4–0,5 s** en todas las clases (M). Los jefes no son difíciles porque avisen menos, sino porque **encadenan más ataques y se recuperan antes** (0,33 s de recuperación en jefes frente a 0,67 s en pesados).
- **Los pesados pagan su fuerza con recuperación larga** (0,65–0,75 s): es la ventana de castigo. El Ewaipanoma propuesto (aviso 0,70 s, recuperación 0,85–0,95 s) está en el extremo lento de este grupo, adecuado para un primer enemigo pesado.
- **Los normales disparan y luego se quedan quietos mucho** (recuperación mediana 1,08 s): son fáciles de castigar si el jugador se acerca.
- **Los saltos de los normales casi no avisan** (0,08 s de mediana): son brincos cortos que hacen daño por contacto. Lo justo es que sean lentos en el aire.

#### Cuántos ataques tiene cada rol (M/I)

| Rol | Tipos | Mediana | Media | Máximo | Con 0 | Con 1 | Con 2 | Con 3 o más |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Carne de cañón | 27 | 1 | 0,74 | 2 | 10 | 14 | 3 | 0 |
| Hostigador | 40 | 1 | 0,97 | 3 | 14 | 14 | 11 | 1 |
| A distancia | 17 | 1 | 1,24 | 3 | 0 | 14 | 2 | 1 |
| Tanque | 20 | 1 | 1,70 | 4 | 1 | 10 | 5 | 4 |
| Élite | 19 | 2 | 2,00 | 4 | 1 | 6 | 6 | 6 |
| Minijefe | 4 | 2,5 | 3,00 | 5 | 0 | 0 | 2 | 2 |
| Jefe | 50 | 3 | 4,16 | 15 | 1 | 5 | 15 | 29 |

Uno de cada tres enemigos normales **no tiene ningún ataque**: solo hace daño al tocarlo (24 de 84, M). Eso no es pobreza de diseño: son los enemigos que enseñan a moverse y a golpear.

#### Tipos de golpe cuerpo a cuerpo y de proyectil (I, por nombres de estado)

| Grupo | Barrido | Estocada | Hacia abajo | Combo | Golpe simple | Proyectil dirigido | Recto | En arco / abanico | Ráfaga |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Normales (84) | 6 | 0 | 0 | 0 | 14 | 15 | 8 | 7 | 1 |
| Pesados (39) | 16 | 0 | 1 | 5 | 7 | 12 | 5 | 7 | 3 |
| Jefes (54) | 22 | 13 | 13 | 13 | 9 | 32 | 16 | 13 | 17 |

**Estocadas, golpes hacia abajo y combos son casi exclusivos de jefes** (I). Un enemigo normal con combo de tres golpes sería raro en HK.

#### Cómo elige el ataque (M: acciones de azar y comprobaciones de la FSM)

| Grupo | Un solo ataque | Al azar | Azar con límite de repeticiones | Por distancia | Por posición del jugador |
|---|---:|---:|---:|---:|---:|
| Normales (84) | 42 | 12 | 2 | 16 | 7 |
| Pesados (39) | 16 | 10 | 10 | 13 | 9 |
| Jefes (54) | 5 | 8 | 39 | 32 | 21 |

- **«Azar con límite de repeticiones»** (`SendRandomEventV3` en el juego) significa: elige al azar, pero nunca repite el mismo ataque más de 2–3 veces seguidas. Es la regla de **39 de 54 jefes** (M). Evita rachas injustas y monotonía.
- **Por distancia**: si el jugador está cerca, golpea; si está lejos, dispara o carga. Es la segunda regla más usada.
- Un tipo puede usar varias reglas a la vez (la suma pasa del total).

Tabla tipo a tipo (raíces de ataque por clase, cómo elige y tiempos medianos):

<!-- T:Tabla 2.1 -->

### 2.2 Defensa

| Grupo | Escudo / guardia | Caparazón | Invulnerable en fases | Invulnerable al rugir | Contraataque | Esquiva / huida |
|---|---:|---:|---:|---:|---:|---:|
| Normales (84) | 1 | 3 | 8 | 0 | 1 | 8 |
| Pesados (39) | 5 | 1 | 8 | 1 | 3 | 10 |
| Jefes (54) | 4 | 0 | 21 | 1 | 17 | 31 |

- **Escudo / guardia** (M): estados que activan invulnerabilidad desde una dirección (`InvincibleFromDirection`) y que el enemigo sube y baja. Los códigos de dirección están en la sección 5 del análisis previo: por ejemplo, 5 y 6 = para los golpes de frente y los que vienen desde abajo; 4 = para el golpe hacia abajo (el pogo). Solo **10 tipos** lo usan.
- **Caparazón** (M/I): invulnerable desde ciertas direcciones *siempre*, sin estados de escudo (por ejemplo, solo se le puede dar desde arriba o por detrás). **4 tipos** (3 normales y 1 pesado).
- **Invulnerable en fases** (M): estados concretos (enterrarse, dormir, rodar, transformarse) en los que no recibe daño. Muy común en jefes (21 de 54).
- **Contraataque** (I): bloquea y responde. Casi solo jefes (17).
- **Esquiva / huida** (I): retrocede, se teletransporta o salta hacia atrás. 31 jefes; en normales, sobre todo los que disparan y huyen.

Tabla tipo a tipo (solo tipos con alguna defensa):

<!-- T:Tabla 2.2 -->

### 2.3 Provocación y reacciones

#### Rugidos (M, `rugidos.json`)

| Grupo | Secuencias | Tipos | Duración mediana (s) | 50 % central | Máx. | Fuertes | Inmovilizan al jugador | Sacuden la cámara | Hacen daño |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| Jefes | 73 | 33 | 1,50 | 0,30–2,57 | 6,0 | 37 | 29 | 19 | 3 |
| Pesados | 1 | 1 | 0,33 | — | 0,33 | 0 | 0 | 0 | 0 |
| Normales | 3 | 2 | 0,0 | 0,0–1,0 | 1,0 | 0 | 0 | 0 | 0 |

- **El rugido es cosa de jefes**: 33 de 54 jefes rugen; solo 3 enemigos que no son jefe (M).
- **«Inmoviliza»** = el juego bloquea los controles del jugador mientras dura (29 secuencias). Ocurre en la **presentación** del jefe y al **cambiar de fase**; nunca a mitad de un intercambio normal.
- Ninguna secuencia de rugido medida activa la invulnerabilidad en sus pasos; solo 1 pesado y 1 jefe tienen un estado de rugido invulnerable en su FSM.

#### Reacciones al golpe, enfado y muerte (M/I)

| Grupo | Sobresalto al ver al jugador | Rugido | Enfado / cambio de fase | Burla | Retroceso al recibir golpe | Aturdimiento | Interrumpible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normales (84) | 31 | 2 | 1 | 0 | 79 | 0 | 8 |
| Pesados (39) | 17 | 1 | 0 | 2 | 31 | 3 | 4 |
| Jefes (54) | 16 | 33 | 29 | 5 | 32 | 22 | 22 |

- **Sobresalto** (M): un estado *Startle/Alert* entre «no te ha visto» y «te persigue». Avisa al jugador de que ya lo detectó. Lo tienen 64 tipos.
- **Retroceso** (M, componente `Recoil`): el enemigo sale empujado al recibir un golpe. **Casi todos los normales** (79 de 84). Es lo que hace que el combate «se sienta».
- **Aturdimiento** (M): estados *Stun/Stagger*: tras recibir mucho daño seguido, el enemigo queda indefenso unos segundos. **Solo jefes** (22) y 3 pesados; **ningún normal**.
- **Interrumpible** (M): un golpe le corta el ataque que está preparando (transición global con *TOOK DAMAGE/HIT*). Pocos lo son: **la regla de HK es que el golpe no cancela el ataque**.
- **Enfado / fase** (I): estados *Rage/Phase/Angry*: casi solo jefes.

| Grupo | Deja cadáver o efecto | Explota | Muerte especial (escena, transformación) | Suelta algo | Desaparece sin cadáver |
|---|---:|---:|---:|---:|---:|
| Normales (84) | 82 | 5 | 6 | 0 | 4 |
| Pesados (39) | 35 | 3 | 11 | 6 | 0 |
| Jefes (54) | 46 | 6 | 12 | 2 | 7 |

Tabla tipo a tipo:

<!-- T:Tabla 2.3 -->

### 2.4 Movimiento y percepción

| Grupo | Patrulla | Persigue | Gira hacia el jugador | Emboscada / dormido | Se entierra | Trepa paredes | Teletransporte |
|---|---:|---:|---:|---:|---:|---:|---:|
| Normales (84) | 29 | 33 | 15 | 25 | 3 | 5 | 2 |
| Pesados (39) | 12 | 16 | 12 | 17 | 1 | 0 | 4 |
| Jefes (54) | 4 | 28 | 27 | 35 | 5 | 0 | 20 |

| Grupo | Detecta por línea de visión | Detecta por zona de alerta | Sin detección medida |
|---|---:|---:|---:|
| Normales (84) | 20 | 54 | 30 |
| Pesados (39) | 7 | 24 | 15 |
| Jefes (54) | 0 | 27 | 27 |

- **Zona de alerta** (M): un objeto hijo invisible (*Alert Range*) que avisa cuando el jugador entra. Es la forma más común (más que la vista).
- **Línea de visión** (M): comprueba que no haya pared entre el enemigo y el jugador. Solo 27 tipos.
- **Sin detección medida**: o siempre persiguen, o se activan por un disparador de la sala (los jefes empiezan al cerrar la arena).
- **¿Ve detrás?** (I/C): las zonas de alerta suelen ser círculos o cajas alrededor del enemigo, así que **en general sí detecta por detrás** (C). Solo 8 tipos tienen una zona propia detrás medida. No hay sistema de «espalda ciega» generalizado: el Ewaipanoma propuesto, que no ve detrás, sería una regla nueva.

Tabla tipo a tipo:

<!-- T:Tabla 2.4 -->

### 2.5 Señales de aviso

% de ataques medidos cuyo aviso incluye cada señal (M; un ataque puede tener varias).

| Grupo | Ataques medidos | Cambio de pose | Sonido propio | Se para | Gira hacia el jugador | Ninguna señal |
|---|---:|---:|---:|---:|---:|---:|
| Normales | 40 | 95 % | 52 % | 58 % | 18 % | 2 % |
| Pesados | 54 | 96 % | 54 % | 46 % | 17 % | 0 % |
| Jefes | 233 | 86 % | 41 % | 39 % | 33 % | 8 % |

Cuánto tiempo de aviso dan (M):

| Grupo | Menos de 0,2 s | 0,2–0,5 s | 0,5 s o más |
|---|---:|---:|---:|
| Normales | 3 | 23 | 9 |
| Pesados | 5 | 19 | 27 |
| Jefes | 34 | 108 | 62 |

- **La pose es la señal universal** (9 de cada 10 ataques). El sonido acompaña a la mitad. Como la demo tiene los sonidos de acción retirados, **la pose y el pararse tienen que bastar** (ya es la regla de la ficha del Ewaipanoma).
- **Los pesados avisan más largo** (la mitad, 0,5 s o más). **Los jefes tienen avisos muy cortos** (34 de menos de 0,2 s) pero casi siempre dentro de una secuencia que el jugador ya ha aprendido.

Tabla tipo a tipo:

<!-- T:Tabla 2.5 -->

### 2.6 Resumen: cada enemigo frente a cada comportamiento

Esta matriz muestra de un vistazo **qué combinaciones existen**. Una columna casi vacía es un comportamiento raro; una fila llena, un enemigo muy completo.

<!-- T:Tabla 2.6 -->

<!-- T:Tabla 2.7 -->

<!-- T:Tabla 2.8 -->

**Combinaciones que HK no usa en ningún enemigo que no sea jefe o minijefe** (0 en la tabla 2.8, 123 tipos, M/I). Son huecos que podemos explorar sin parecernos a HK:

- **Enfado** con cualquier ataque cuerpo a cuerpo, embestida, salto o área (solo 1 normal se enfada).
- **Aturdimiento** con embestida o proyectil (solo 3 pesados se aturden; ninguno de los 84 normales).
- **Caparazón** con embestida, salto, área, invocación o esquiva.
- **Escudo** con salto, área o invocación.
- **Explosión** con escudo, caparazón, contraataque o rugido.
- **Contraataque** con salto, área o invocación.
- **Rugido** con invocación, escudo o caparazón.
- **Burla** con casi todo (solo 2 normales provocan).

## 3. Unicidad: cuánto se repite HK

### 3.1 Patrones distintos frente a variantes (M/I/C)

| Cifra | Valor | Marca |
|---|---:|:-:|
| Tipos en el juego | 194 | M |
| Tipos de combate (sin fauna ni objetos) | 177 | M/I |
| **Patrones distintos** (todos) | **148** | I |
| Patrones distintos de combate | 134 | I |
| **Variantes** (tipos que reutilizan otro patrón) | **46** | M/C |
| … solo cambian vida o aspecto | 28 | M |
| … añaden algún ataque | 12 | M |
| … recoloreado idéntico | 6 | M |

Cómo se detecta una variante: misma FSM principal con al menos el 80 % de los estados iguales y tamaño parecido (33 casos, M); misma entrada del diario de cazador (8, M); o conocimiento general cuando el juego les dio otra FSM (11, C; por ejemplo el volador básico y su versión furiosa).

**Lectura:** **uno de cada cuatro tipos es una variante** (46 de 194, 24 %). Las variantes se concentran en tres sitios: el **coliseo** (versiones reforzadas de enemigos normales), los **combates de sueño o revancha** del posjuego (jefes con más vida y algún ataque nuevo) y los **invocados** (crías que solo salen de otro enemigo).

### 3.2 Enemigos nuevos por zona (M/C)

Tipos de combate cuya **primera aparición** es esa zona. «Patrones nuevos» = no vistos en ninguna zona anterior.

| Zona de HK | Momento | Tipos nuevos | Patrones nuevos | Variantes | Normales | Jefes y minijefes |
|---|---|---:|---:|---:|---:|---:|
| Cruce Olvidado | pronto | 23 | 19 | 4 | 20 | 3 |
| Sendero Verde | pronto | 17 | 13 | 3 | 12 | 5 |
| Riscos Aulladores | pronto | 1 | 1 | 1 | 0 | 1 |
| Ciudad de las Lágrimas | medio | 16 | 14 | 2 | 11 | 5 |
| Páramos Fúngicos | medio | 16 | 12 | 4 | 12 | 4 |
| Pico de Cristal | medio | 8 | 6 | 2 | 7 | 1 |
| Canales Reales | medio | 7 | 7 | 0 | 5 | 2 |
| Cañón de Niebla / Jardines | medio | 5 | 5 | 0 | 4 | 1 |
| Tierras del Descanso | medio | 2 | 1 | 1 | 1 | 1 |
| Archivos | medio | 1 | 1 | 0 | 0 | 1 |
| Interiores | medio | 1 | 1 | 0 | 0 | 1 |
| Nido Profundo | tarde | 9 | 8 | 1 | 7 | 2 |
| Abismo / Cuenca Antigua | tarde | 6 | 4 | 2 | 5 | 1 |
| Colmena | tarde | 6 | 5 | 1 | 5 | 1 |
| Borde del Reino | tarde | 5 | 2 | 3 | 4 | 1 |
| Coliseo de los Necios | tarde | 5 | 5 | 0 | 2 | 3 |
| Carpa de Grimm | tarde | 2 | 2 | 0 | 0 | 2 |
| Jardines de la Reina | tarde | 2 | 2 | 0 | 1 | 1 |
| Palacio Blanco | tarde | 2 | 2 | 0 | 2 | 0 |
| Hogar de los Dioses | posjuego | 21 | 18 | 4 | 11 | 10 |
| Sueños | posjuego | 8 | 3 | 4 | 1 | 7 |
| (solo invocados) | — | 14 | 3 | 11 | 13 | 1 |

Por momento (sin posjuego ni invocados): **pronto 41 tipos, medio 56, tarde 37 = 134**; de ellos **98 normales y 36 jefes o minijefes** (M/C).

- **Las zonas grandes de HK estrenan 12–20 enemigos normales**; las pequeñas, 4–8. Las cuatro primeras zonas grandes (dos de pronto y dos de medio) estrenan **55 de los 98 normales** del juego principal.
- **Más de 4 de cada 5 tipos nuevos de una zona son patrones nuevos**, no variantes. Las variantes llegan sobre todo **tarde** (Borde del Reino: 3 de sus 5 tipos nuevos son variantes).
- Media de **2 jefes o minijefes por zona** con jefe (36 en 18 zonas).

### 3.3 Ataques de un normal, una élite y un jefe (M/I)

| | Normal (carne de cañón, hostigador, a distancia) | Pesado (tanque, élite) | Jefe |
|---|---|---|---|
| Ataques (mediana) | 1 (y 24 de 84 con ninguno) | 1–2 | 3 (29 de 50 con 3 o más; hasta 15 contando fases) |
| Vida (mediana) | 20 [15–30] | 80 [60–100] | 350 [200–800] |
| Daño 2 o más | 3 de 84 | 8 de 39 | 7 de 54 |
| Defensa de algún tipo | 18 de 84 | 20 de 39 | 40 de 54 |
| Elige ataque | uno solo o por distancia | mezcla | azar con límite de repeticiones |
| Rugido | casi nunca | casi nunca | 33 de 54 |
| Se aturde | nunca | 3 de 39 | 22 de 54 |

Proporción aproximada (I, con medias de ataques y medianas de vida): **un jefe tiene unas 4 veces los ataques de un normal (4,2 frente a 0,95) y unas 17 veces su vida**; un pesado, el doble de ataques y 4 veces la vida.

### 3.4 Cómo crece la dificultad (M/C)

«No jefes» = normales y pesados juntos.

| Momento | No jefes | Vida mediana | Ataques medios | Con alguna defensa | Aviso mediano (s) | Jefes | Vida mediana jefe | Ataques medios jefe |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Pronto | 32 | 15 | 0,81 | 9 | 0,42 | 9 | 200 | 2,8 |
| Medio | 40 | 25 | 1,20 | 10 | 0,40 | 16 | 248 | 3,9 |
| Tarde | 26 | 35 | 1,31 | 8 | 0,50 | 11 | 525 | 3,6 |
| Posjuego | 12 | 100 | 1,50 | 5 | 0,25 | 17 | 900 | 5,4 |

Lo que sube y lo que no:

1. **La vida de los enemigos que no son jefe sube ~1,5 veces por tramo** (15 → 25 → 35), pero el arma del jugador también mejora. En HK el aguijón pasa de 5 a 9, 13, 17 y 21 de daño con las mejoras (C). Resultado: **un enemigo normal muere siempre en 2–4 golpes**. La dificultad no viene de golpear más veces.
2. **Los ataques por enemigo suben poco** (0,8 → 1,3). Lo que cambia es **la mezcla de la sala**: más voladores, más disparadores y más defensas juntos.
3. **El aviso no baja en el juego principal** (0,4–0,5 s); solo en el posjuego (0,25 s). El juego se vuelve más difícil sin volverse injusto.
4. **El daño 2 es raro** en todo momento (2–4 normales por tramo): se reserva para golpes muy telegrafiados.
5. **Los jefes duplican con creces la vida de pronto a tarde** (200 → 525) y suman aproximadamente un ataque.

## 4. Plan para Pirata de Canaima (todo 🟡)

> Todo este apartado es **propuesta**. No hay nombres de criaturas: los nombres, el folclore y el trasfondo siguen ❓ y los decide el autor. Las etiquetas («caminante de sabana», «volador de cueva») solo describen el papel.

### 4.1 Qué hay ya en la demo

Los prototipos de `scripts/demo_visual/` ya cubren estos papeles (no se aprueban aquí):

| Prototipo | Papel según este catálogo | Lo que aporta |
|---|---|---|
| Ave en modo saltadora | hostigador saltador | salto con contacto |
| Ave en modo centinela | hostigador / embestida | carga horizontal |
| Volador | hostigador volador | persecución aérea |
| Tortuga acorazada | tanque con caparazón | defensa por delante, rueda y queda aturdida: combina **caparazón + embestida + aturdimiento**, algo que ningún normal de HK hace |
| Ewaipanoma (propuesta) | élite / guardián pesado | golpe comprometido con recuperación larga; no ve detrás |
| Jefe Mawari | jefe | prueba de fases |

Huecos de la demo por papel: **a distancia** (nada dispara salvo el jefe), **emboscada / enterrado** e **invocador**.

### 4.2 Cantidades objetivo 🟡

Referencia: el juego principal de HK tiene **98 normales y 36 jefes o minijefes en ~19 zonas**; las zonas grandes estrenan 12–20 normales. Nuestro juego tiene **6 zonas** (✅ en el diseño), más largas cada una, y un equipo pequeño: cada patrón base exige su juego de animaciones. Por eso se propone una densidad algo menor por zona y **apoyarse más en variantes** (que reutilizan animaciones) que HK.

**Demo (Gran Sabana, 20–30 min)**. El diseño ya propone 🟡 «3–4 enemigos». Esta propuesta lo concreta:

| Pieza | Cantidad | Por qué |
|---|---:|---|
| Patrones base normales | 4 | Las primeras zonas de HK enseñan con enemigos de 0–1 ataques; 4 bastan para 20–30 minutos sin repetir sala tras sala. |
| Variante | 1 | Enseña que los enemigos conocidos pueden cambiar (más vida o un ataque más) sin coste de animación. |
| Élite o guardián | 1 | Un pesado con 2 ataques y recuperación larga (el papel del Ewaipanoma). |
| Jefe | 1 | 3 ataques + 1 al cambiar de fase, como la mediana de HK. |
| **Total** | **7 tipos** | |

Con los prototipos actuales ya hay 4–5 candidatos a patrón base; faltaría decidir cuáles se quedan y cubrir **a distancia** o **emboscada**.

**Juego completo**:

| Zona (✅) | Momento | Patrones base nuevos | Variantes | Élite / guardián | Jefes |
|---|---|---:|---:|---:|---:|
| Prólogo (templo) | tutorial | 2 | 0 | 0 | ❓ |
| Gran Sabana | pronto | 6 | 1 | 1 | 1 |
| Selva del Carrao | pronto–medio | 8 | 2 | 1 | 1 |
| Salto Ángel | medio | 7 | 3 | 1 | 1 |
| Cuevas | medio–tarde | 8 | 3 | 1 | 1 + 1 opcional |
| Cima del Auyantepui | tarde | 5 | 5 | 1 | 1 final + 1 opcional |
| **Total** | | **36** | **14** | **5** | **5 + 2 opcionales** |

**Total: 50 enemigos normales (36 patrones + 14 variantes), 5 élites y 7 jefes = 62 tipos de combate.** Es el 46 % de los 134 del juego principal de HK, con 6 zonas en lugar de 19. Rango aceptable: **30–40 patrones base**, según el ritmo de producción de animación.

- **Variantes: 28 % de los normales** (HK: 24 % del total). Más en la Cima, donde la maldición está más avanzada y tiene sentido que reaparezcan criaturas ya vistas, cambiadas.
- **Variantes corrompida/sana** (✅ en el diseño para el arte de las zonas): si una zona sanada cambia sus enemigos, **no cuentan como patrón nuevo**; son variantes de aspecto.

#### Objetivos por rol 🟡 (derivados de las medianas de HK)

| Rol | Ataques | Vida en golpes del arma inicial | Daño | Aviso | Recuperación |
|---|---|---|---|---|---|
| Carne de cañón | 0–1 | 2–3 | 1 | 0,4–0,6 s | 0,4–0,6 s |
| Hostigador | 1 | 2–3 | 1 | 0,35–0,5 s | corta (0,1–0,3 s), compensada con poca vida |
| A distancia | 1 (2 máx.) | 2–4 | 1 | 0,4–0,5 s | larga (0,6–1,0 s) tras disparar |
| Tanque | 1–2 | 5–8 | 1 | 0,5–0,7 s | 0,6–0,8 s |
| Élite / guardián | 2–3 | 8–15 | 1 (2 en un golpe muy avisado) | 0,5–0,7 s | 0,6–0,95 s |
| Jefe | 3–5, +1 por fase | la que dure 1,5–3 min de combate | 1 (2 en el golpe estrella) | 0,3–0,5 s dentro de secuencias aprendibles | 0,3–0,5 s |

Reglas de crecimiento 🟡 (de 3.4): subir la vida de los normales ~1,5 veces por zona **solo si el arma mejora a la par**; mantener el aviso de los normales en 0,4–0,5 s durante toda la historia; subir la dificultad combinando enemigos y defensas en la sala, no acortando avisos; reservar el daño 2 para golpes muy telegrafiados.

### 4.3 Ficha plantilla de enemigo 🟡

Basada en la estructura de [`docs/enemigos/ewaipanoma.md`](enemigos/ewaipanoma.md). Copiar a `docs/enemigos/<nombre>.md` y rellenar.

```markdown
# <Nombre> — ficha vX.Y

> Estado: 🟡 propuesta. Nombre ❓, folclore ❓.

## 1. Papel
- Rol (catálogo): carne de cañón | hostigador | a distancia | tanque | élite | minijefe | jefe
- Movimiento: caminante | volador | saltador | trepador | enterrado | fijo
- Zona y momento: <zona> · pronto | medio | tarde
- Patrón base o variante de: <ficha base> (qué cambia: vida, aspecto, ataque añadido)
- **Qué enseña al jugador** (una frase): p. ej. «atacar por detrás», «pogo sobre su cabeza».
- Amenaza 1–5 (fórmula del catálogo) y comparación con el rol en HK (tabla 4.2).

## 2. Folclore y aspecto
- Fuente verificada (si la hay) · adaptación propuesta · qué es invención nuestra.
- Variante sana / corrompida.

## 3. Números de partida
| Vida | Daño de contacto | Daño de ataque | Velocidad de patrulla | Velocidad de persecución |

## 4. Percepción
- Detecta por: línea de visión | zona de alerta | disparador de sala. Distancia: __ px.
- ¿Ve detrás? Sí / no / solo cerca. Memoria tras perder al jugador: __ s.
- Sobresalto al detectar: sí/no, __ s.

## 5. Ataques
| Ataque | Clase (cuerpo a cuerpo / embestida / salto / proyectil / área / invocación / explosión) | Aviso (s) y señal (pose, se para, gira, sonido) | Activo (s) | Recuperación (s) | Alcance | Daño |
- Cómo elige: un solo ataque | por distancia | por posición | azar con límite de __ repeticiones.

## 6. Defensa
- Escudo (direcciones) · caparazón · invulnerable en (estados) · contraataque · esquiva.
- Cómo se rompe o se rodea la defensa.

## 7. Reacciones
- Al recibir golpe: retroceso sí/no · ¿interrumpe el ataque? · tambaleo (__ s, cada cuánto).
- Aturdimiento: tras __ daño en __ s, dura __ s.
- Rugido / enfado / fase: cuándo, cuánto dura, si inmoviliza al jugador (solo jefes) y respeto de la opción de reducir vibración.
- Muerte: cadáver | se deshace | explota | suelta algo | invoca.

## 8. Producción
- Animaciones (lista con duración en fotogramas): reposo, andar, aviso por ataque, golpe, recuperación, giro, golpe recibido, muerte.
- Implementación: LimboHSM para estados, BTPlayer para elegir; capas de colisión según `docs/guia-addons.md`.

## 9. Criterios de aceptación
- Tests GUT: detección, cada ataque con sus tiempos, defensa, muerte sin daño residual.
- Prueba en partida: se entiende en silencio (sin sonido); respeta reducir destellos/vibración.

## 10. Decisiones abiertas
- ❓ …
```

### 4.4 Huecos que cubrir

#### Por movimiento (arquetipo)

| Movimiento | HK (tipos de combate) | Demo actual | Propuesta 🟡 para el juego |
|---|---:|---|---|
| Caminante | 86 | Ewaipanoma, tortuga | 12–14 patrones |
| Volador | 65 | volador | 9–11 |
| Fijo / torreta | 12 | — | 3–4 (a distancia) |
| Saltador | 5 | ave saltadora | 3 |
| Trepador | 5 | — | 3–4: aprovecha **trepar paredes** (✅) |
| Enterrado / emboscada | 4 | — | 3: termiteros, raíces, arena (nombres ❓) |
| Acuático | 0 | — | 2–3: el diseño tiene **nadar contra corriente** (✅) y HK casi no tiene enemigos de agua |

#### Por rol

| Rol | HK (de 177) | Demo actual | Hueco 🟡 |
|---|---:|---|---|
| Carne de cañón | 27 | — (los saltadores cumplen parte) | 1 caminante simple que enseñe el pogo |
| Hostigador | 40 | ave (dos modos), volador | cubierto |
| A distancia | 17 | — | **1 en la demo** |
| Tanque | 20 | tortuga | cubierto |
| Élite | 19 | Ewaipanoma | cubierto |
| Minijefe | 4 | — | 1 por cada 2 zonas, guardando un poder o mejora |
| Jefe | 50 | Mawari | 1 por zona |

#### Por comportamiento (lo que HK casi no hace con enemigos normales y nos puede dar identidad)

| Hueco | HK sin jefes (de 123) | Idea 🟡 (sin nombre) |
|---|---:|---|
| Aturdimiento | 3 de 123 (0 de los 84 normales) | Enemigos que se aturden al recibir un pogo o tras su embestida (la tortuga ya lo hace). |
| Enfado | 1 | Grupos de dos: si cae uno, el otro se enfada (más rápido, otro color). |
| Rugido / llamada | 3 | Un enemigo que avisa con un grito y despierta a los dormidos de la sala. |
| Caparazón con movimiento | 0 | Enemigos con coraza que embisten o saltan (familia de la tortuga). |
| Burla | 2 | Un ladrón o mono que te provoca y huye con la moneda (encaja con el pirata codicioso; ❓ historia). |
| Contraataque | 4 | Enemigo con guardia que solo responde a golpes de frente: enseña a usar el arriba/abajo del alfanje. |
| Invisibles | — | Criaturas que solo se ven con **ver lo invisible** (✅ poder del diseño). |
| Viento / planeo | — | Voladores que crean corrientes o persiguen en el aire mientras se **planea** (✅). |
| No ve detrás | casi ninguno | Regla del Ewaipanoma: espalda ciega como enseñanza de colocación. |

#### Señales de aviso 🟡

- **Toda acción con daño lleva pose propia y se para o gira antes de golpear** (HK: pose 95 %, se para ~50 %). Así se entiende en silencio, como exige la demo actual.
- Avisos de **0,4–0,6 s** en normales y **0,5–0,7 s** en pesados; por debajo de 0,2 s solo dentro de secuencias de jefe ya presentadas.
- El rugido de presentación (1–2,5 s) y la inmovilización solo en jefes, y siempre con la opción de reducir vibración de cámara.

## 5. Archivos y cómo regenerar

Todo en `referencias-locales/hollow-knight/analisis/enemigos/` (fuera de Git, en el disco E):

| Archivo | Qué es |
|---|---|
| `catalogo.py` | Clasifica los 194 tipos (rol, movimiento, ataques, defensas, reacciones, zona, variantes). Escribe `catalogo-tipos.json` y `.csv`. |
| `catalogo_tablas.py` | Genera las tablas tipo a tipo (`catalogo-tablas.md`) y las cifras de unicidad (`catalogo-cifras.json`). |
| `catalogo_tiempos.py` | Tiempos por clase de ataque, señales, rugidos y reacciones por grupo (`catalogo-tiempos.json`). |
| `montar_catalogo.py` | Monta este documento a partir de `catalogo-borrador.md` y las tablas. |

```powershell
cd E:\canaima\referencias-locales\hollow-knight\analisis\enemigos
$py = 'E:\canaima\referencias-locales\hollow-knight\herramientas\python\Scripts\python.exe'
& $py -I catalogo.py; & $py -I catalogo_tablas.py; & $py -I catalogo_tiempos.py
& $py -I montar_catalogo.py C:\Users\Pruebas\Desktop\apps\juego-pirata-canaima\docs\catalogo-enemigos-referencia.md
```
