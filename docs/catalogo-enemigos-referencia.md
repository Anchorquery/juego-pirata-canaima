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

#### Tabla 1. Clasificación de los 194 tipos

Movimiento, daño y defensas: M/I. Rol y amenaza: I (reglas de la sección 1.1). Zona y momento: C (de las escenas medidas). «Var. de» = variante (M si la FSM o el diario coinciden, C si es conocimiento general).

| Tipo | Rol | Mov. | Vida | Daño | Amen. | Ataques | Tipos de ataque | Defensas | Zona | Momento | Var. de |
|---|---|---|---:|---:|:-:|:-:|---|---|---|---|---|
| Violent Husk (`Bursting Zombie`) | carne de cañón | caminante | 40 | 2 | 3 | 1 | explosión, contacto | — | Cruce Olvidado | pronto |  |
| Durandoo (`Acid Walker`) | carne de cañón | caminante | 30 | 1 | 2 | 0 | contacto | escudo/guardia (dir 4), caparazón | Sendero Verde | pronto |  |
| Slobbering Husk (`Spitting Zombie`) | carne de cañón | caminante | 30 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil, contacto | — | Cruce Olvidado | pronto |  |
| Husk Miner (`Zombie Myla`) | carne de cañón | caminante | 25 | 1 | 2 | 2 | cuerpo a cuerpo, proyectil, contacto | esquiva/huida | Cruce Olvidado | pronto |  |
| Volatile Mosskin (`Mossman_Shaker`) | carne de cañón | caminante | 15 | 1 | 2 | 1 | cuerpo a cuerpo, contacto | — | Sendero Verde | pronto |  |
| Mosscreep (`Moss Walker`) | carne de cañón | caminante | 10 | 1 | 1 | 0 | — | invulnerable en fases, contraataque | Sendero Verde | pronto |  |
| Tiktik (`Climber`) | carne de cañón | trepador | 8 | 1 | 1 | 0 | contacto | — | Cruce Olvidado | pronto |  |
| Crawlid (`Crawler`) | carne de cañón | caminante | 8 | 1 | 1 | 0 | contacto | — | Cruce Olvidado | pronto |  |
| Garden Zombie | carne de cañón | caminante | 44 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil, invocación, contacto | — | Cañón de Niebla / Jardines | medio |  |
| Glimback (`Crystal Crawler`) | carne de cañón | trepador | 35 | 1 | 2 | 0 | contacto | caparazón, invulnerable en fases | Pico de Cristal | medio | Crawler |
| Flip Hopper | carne de cañón | caminante | 30 | 1 | 2 | 1 | salto/pisotón, contacto | — | Canales Reales | medio |  |
| Gluttonous Husk (`Royal Zombie Fat`) | carne de cañón | caminante | 30 | 1 | 2 | 1 | cuerpo a cuerpo, embestida, contacto | — | Ciudad de las Lágrimas | medio | Royal Zombie |
| Flukeman | carne de cañón | caminante | 25 | 1 | 2 | 0 | contacto | — | Canales Reales | medio |  |
| Husk Sentry (`Ruins Sentry`) | carne de cañón | caminante | 25 | 1 | 2 | 2 | cuerpo a cuerpo, embestida, invocación, contacto | esquiva/huida | Ciudad de las Lágrimas | medio |  |
| Husk Miner (`Zombie Miner`) | carne de cañón | caminante | 25 | 1 | 2 | 2 | cuerpo a cuerpo, proyectil, contacto | esquiva/huida | Pico de Cristal | medio | Zombie Myla |
| Husk Dandy (`Royal Zombie`) | carne de cañón | caminante | 20 | 1 | 2 | 1 | cuerpo a cuerpo, embestida, contacto | — | Ciudad de las Lágrimas | medio |  |
| Cowardly Husk (`Royal Zombie Coward`) | carne de cañón | caminante | 20 | 1 | 2 | 1 | embestida, contacto | — | Ciudad de las Lágrimas | medio |  |
| Shardmite (`Mines Crawler`) | carne de cañón | trepador | 15 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil | invulnerable en fases | Pico de Cristal | medio |  |
| Fungified Husk (`Zombie Fungus`) | carne de cañón | caminante | 15 | 1 | 2 | 1 | cuerpo a cuerpo, contacto | — | Páramos Fúngicos | medio | Mossman_Shaker |
| Ambloom (`Fung Crawler`) | carne de cañón | trepador | 12 | 1 | 1 | 0 | contacto | — | Páramos Fúngicos | medio |  |
| Shrumeling (`Mushroom Baby`) | carne de cañón | caminante | 5 | 0 | 1 | 0 | — | — | Páramos Fúngicos | medio |  |
| Shadow Creeper (`Abyss Crawler`) | carne de cañón | trepador | 20 | 1 | 2 | 0 | contacto | — | Abismo / Cuenca Antigua | tarde | Climber |
| Corpse Creeper (`Zombie Spider`) | carne de cañón | caminante | 18 | 1 | 2 | 1 | área/onda | — | Nido Profundo | tarde |  |
| Deepling (`Tiny Spider`) | carne de cañón | caminante | 15 | 1 | 1 | 0 | contacto | invulnerable en fases | Nido Profundo | tarde |  |
| Eternal Ordeal (`Zote Balloon`) | carne de cañón | fijo | 30 | 1 | 2 | 1 | invocación, explosión, contacto | — | Hogar de los Dioses | posjuego |  |
| Eternal Ordeal (`Zote Balloon Ordeal`) | carne de cañón | fijo | 30 | 1 | 2 | 1 | invocación, explosión, contacto | — | Hogar de los Dioses | posjuego |  |
| Flukeman (mitad) (`Flukeman Bot`) | carne de cañón | caminante | 15 | 1 | 2 | 1 | salto/pisotón | — | (prefab/invocado) | — |  |
| Furious Vengefly (`Angry Buzzer`) | hostigador | volador | 40 | 1 | 2 | 0 | contacto | — | Cruce Olvidado | pronto | Buzzer |
| Duranda (`Acid Flyer`) | hostigador | volador | 30 | 1 | 2 | 0 | contacto | caparazón | Sendero Verde | pronto | Acid Walker |
| Loodle (`Grass Hopper`) | hostigador | saltador | 30 | 1 | 2 | 1 | salto/pisotón, contacto | — | Sendero Verde | pronto |  |
| Fool Eater (`Plant Trap`) | hostigador | enterrado | 16 | 1 | 1 | 0 | contacto | — | Sendero Verde | pronto |  |
| Moss Charger | hostigador | caminante | 15 | 1 | 2 | 2 | embestida, área/onda, contacto | invulnerable en fases | Sendero Verde | pronto |  |
| Mosskin (`Mossman_Runner`) | hostigador | caminante | 15 | 1 | 2 | 1 | embestida, contacto | — | Sendero Verde | pronto | Zombie Hornhead |
| Baldur (`Roller`) | hostigador | caminante | 15 | 1 | 2 | 1 | embestida, contacto | — | Cruce Olvidado | pronto |  |
| Husk Bully (`Zombie Barger`) | hostigador | caminante | 15 | 1 | 2 | 1 | embestida, contacto | — | Cruce Olvidado | pronto | Zombie Hornhead |
| Husk Hornhead (`Zombie Hornhead`) | hostigador | caminante | 15 | 1 | 2 | 1 | embestida, contacto | — | Cruce Olvidado | pronto |  |
| Leaping Husk (`Zombie Leaper`) | hostigador | saltador | 15 | 1 | 2 | 1 | embestida, contacto | — | Cruce Olvidado | pronto |  |
| Wandering Husk (`Zombie Runner`) | hostigador | caminante | 15 | 1 | 2 | 1 | embestida, contacto | — | Cruce Olvidado | pronto | Zombie Hornhead |
| Squit (`Mosquito`) | hostigador | volador | 10 | 1 | 1 | 1 | cuerpo a cuerpo, embestida, contacto | — | Sendero Verde | pronto |  |
| Vengefly (`Buzzer`) | hostigador | volador | 8 | 1 | 1 | 0 | contacto | — | Cruce Olvidado | pronto |  |
| Gruzzer (`Fly`) | hostigador | volador | 8 | 1 | 1 | 0 | contacto | — | Cruce Olvidado | pronto |  |
| Aspid Hatchling (`Hatcher Baby`) | hostigador | volador | 5 | 1 | 1 | 0 | contacto | — | Cruce Olvidado | pronto |  |
| Entombed Husk (`Grave Zombie`) | hostigador | caminante | 45 | 2 | 3 | 1 | embestida, contacto | — | Tierras del Descanso | medio |  |
| Grub Mimic | hostigador | enterrado | 45 | 1 | 2 | 2 | salto/pisotón, área/onda | — | Pico de Cristal | medio |  |
| Infected Balloon (`Inflater`) | hostigador | volador | 25 | 1 | 2 | 0 | contacto | — | Canales Reales | medio |  |
| Winged Sentry (`Ruins Flying Sentry`) | hostigador | volador | 25 | 1 | 2 | 1 | cuerpo a cuerpo, contacto | — | Ciudad de las Lágrimas | medio |  |
| Shrumal Ogre (`Mushroom Roller`) | hostigador | caminante | 20 | 1 | 2 | 2 | embestida, salto/pisotón, proyectil, contacto | — | Páramos Fúngicos | medio |  |
| Mantis Youth (`Mantis Flyer Child`) | hostigador | volador | 15 | 1 | 2 | 1 | cuerpo a cuerpo, contacto | — | Páramos Fúngicos | medio |  |
| Mossfly (`Moss Flyer`) | hostigador | volador | 15 | 1 | 1 | 0 | — | — | Cañón de Niebla / Jardines | medio |  |
| Flukefey (`Fluke Fly`) | hostigador | volador | 13 | 1 | 1 | 0 | contacto | — | Canales Reales | medio |  |
| Folly (`Mage Balloon`) | hostigador | volador | 13 | 1 | 2 | 2 | invocación, contacto | — | Ciudad de las Lágrimas | medio |  |
| Mistake (`Mage Blob`) | hostigador | volador | 13 | 1 | 2 | 2 | embestida, invocación, contacto | — | Ciudad de las Lágrimas | medio |  |
| Fungling (`Fungoon Baby`) | hostigador | volador | 10 | 1 | 1 | 0 | contacto | — | Páramos Fúngicos | medio |  |
| Belfly (`Ceiling Dropper`) | hostigador | volador | 5 | 1 | 1 | 2 | salto/pisotón, explosión, contacto | — | Canales Reales | medio |  |
| Blow Fly | hostigador | volador | 40 | 1 | 2 | 0 | contacto | — | Borde del Reino | tarde |  |
| Carver Hatcher (`Centipede Hatcher`) | hostigador | volador | 35 | 1 | 2 | 2 | invocación, contacto | — | Nido Profundo | tarde |  |
| Little Weaver (`Spider Flyer`) | hostigador | volador | 30 | 1 | 2 | 2 | invocación, contacto | — | Nido Profundo | tarde |  |
| Mossy Vagabond (`Moss Knight Fat`) | hostigador | caminante | 25 | 1 | 2 | 2 | salto/pisotón | — | Jardines de la Reina | tarde |  |
| Sibling (`Shade Sibling`) | hostigador | volador | 25 | 2 | 3 | 2 | explosión, contacto | esquiva/huida | Abismo / Cuenca Antigua | tarde |  |
| Dirtcarver (`Baby Centipede`) | hostigador | enterrado | 20 | 1 | 2 | 3 | cuerpo a cuerpo, salto/pisotón, contacto | invulnerable en fases, esquiva/huida | Nido Profundo | tarde |  |
| Hiveling (`Bee Hatchling`) | hostigador | volador | 20 | 1 | 2 | 0 | contacto | — | Colmena | tarde |  |
| Hiveling | hostigador | volador | 20 | 1 | 2 | 0 | contacto | — | Colmena | tarde | Bee Hatchling |
| Infected Balloon (naranja) (`Parasite Balloon`) | hostigador | volador | 15 | 1 | 2 | 2 | invocación, contacto | — | Abismo / Cuenca Antigua | tarde | Inflater |
| Wingmould (`White Palace Fly`) | hostigador | volador | 10 | 1 | 1 | 0 | contacto | — | Palacio Blanco | tarde |  |
| Death Loodle (`Colosseum Grass Hopper`) | hostigador | saltador | 45 | 1 | 2 | 1 | salto/pisotón, contacto | — | (prefab/invocado) | — | Grass Hopper |
| Armoured Squit (`Colosseum_Armoured_Mosquito`) | hostigador | volador | 40 | 1 | 2 | 1 | cuerpo a cuerpo, embestida, contacto | — | (prefab/invocado) | — | Mosquito |
| Baldur (`Spawn Roller v2`) | hostigador | caminante | 15 | 1 | 2 | 1 | embestida, contacto | — | (prefab/invocado) | — | Roller |
| Volatile Gruzzer (`Bursting Bouncer`) | a distancia | fijo | 40 | 1 | 2 | 1 | proyectil, contacto | — | Cruce Olvidado | pronto | Fly |
| Aspid Mother (`Hatcher`) | a distancia | volador | 20 | 1 | 2 | 1 | proyectil, invocación, contacto | — | Cruce Olvidado | pronto |  |
| Aspid Hunter (`Spitter`) | a distancia | volador | 15 | 1 | 2 | 1 | proyectil, contacto | — | Cruce Olvidado | pronto |  |
| Obble (`Fat Fly`) | a distancia | volador | 10 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil, contacto | — | Sendero Verde | pronto |  |
| Gulka (`Plant Turret`) | a distancia | fijo | 10 | 0 | 2 | 1 | proyectil | invulnerable en fases | Sendero Verde | pronto |  |
| Mantis Petra (`Mantis Heavy Flyer`) | a distancia | volador | 45 | 1 | 2 | 1 | proyectil, contacto | — | Cañón de Niebla / Jardines | medio |  |
| Soul Twister (`Mage`) | a distancia | volador | 35 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil, invocación, contacto | esquiva/huida | Ciudad de las Lágrimas | medio |  |
| Crystal Hunter (`Crystal Flyer`) | a distancia | volador | 25 | 1 | 2 | 1 | proyectil, contacto | — | Pico de Cristal | medio |  |
| Sporg (`Mushroom Turret`) | a distancia | fijo | 25 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil, contacto | — | Páramos Fúngicos | medio |  |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | a distancia | volador | 25 | 1 | 2 | 2 | embestida, proyectil, contacto | — | Ciudad de las Lágrimas | medio | Ruins Flying Sentry |
| Crystal Crawler (`Crystallised Lazer Bug`) | a distancia | fijo | 15 | 1 | 2 | 1 | área/onda, contacto | invulnerable | Pico de Cristal | medio |  |
| Fungoon (`Fungus Flyer`) | a distancia | volador | 15 | 1 | 2 | 1 | cuerpo a cuerpo, proyectil, contacto | — | Páramos Fúngicos | medio |  |
| Primal Aspid (`Super Spitter`) | a distancia | volador | 35 | 1 | 2 | 1 | proyectil, contacto | — | Borde del Reino | tarde | Spitter |
| Deephunter (`Spider Mini`) | a distancia | fijo | 18 | 1 | 2 | 2 | proyectil, contacto | esquiva/huida | Nido Profundo | tarde |  |
| Eternal Ordeal (`Zoteling`) | a distancia | volador | 20 | 1 | 2 | 1 | salto/pisotón, proyectil, contacto | invulnerable en fases | Sueños | posjuego |  |
| Volatile Gruzzer (`Bursting Bouncer Recycle Variant`) | a distancia | fijo | 40 | 1 | 2 | 1 | proyectil, contacto | — | (prefab/invocado) | — | Fly |
| Shade (`Hollow Shade`) | a distancia | volador | 10 | 1 | 2 | 3 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil, área/onda, contacto | esquiva/huida | (prefab/invocado) | — |  |
| Elder Baldur (`Blocker`) | tanque | caminante | 60 | 0 | 3 | 1 | embestida, proyectil | invulnerable en fases | Cruce Olvidado | pronto |  |
| Moss Knight | tanque | caminante | 50 | 1 | 3 | 2 | cuerpo a cuerpo, embestida, proyectil, contacto | escudo/guardia, invulnerable en fases, contraataque, esquiva/huida | Sendero Verde | pronto |  |
| Husk Warrior (`Zombie Shield`) | tanque | caminante | 15 | 1 | 2 | 1 | cuerpo a cuerpo, embestida, contacto | escudo/guardia (dir 5,6), invulnerable en fases, contraataque | Cruce Olvidado | pronto |  |
| Cap Hit | tanque | caminante | 99 | 0 | 2 | 0 | — | invulnerable | Páramos Fúngicos | medio |  |
| Shrumal Warrior (`Mushroom Brawler`) | tanque | caminante | 80 | 1 | 3 | 2 | cuerpo a cuerpo, proyectil, contacto | caparazón, invulnerable en fases | Páramos Fúngicos | medio |  |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque | caminante | 35 | 1 | 2 | 3 | cuerpo a cuerpo, embestida, salto/pisotón, invocación, contacto | esquiva/huida | Ciudad de las Lágrimas | medio |  |
| Crystallised Husk (`Zombie Beam Miner`) | tanque | caminante | 35 | 2 | 3 | 1 | cuerpo a cuerpo, área/onda, contacto | — | Pico de Cristal | medio |  |
| Mantis Warrior (`Gate Mantis`) | tanque | caminante | 20 | 1 | 2 | 2 | cuerpo a cuerpo, contacto | — | Páramos Fúngicos | medio | Mantis |
| Mantis Warrior (`Mantis`) | tanque | caminante | 20 | 1 | 2 | 2 | cuerpo a cuerpo, contacto | — | Páramos Fúngicos | medio |  |
| Volt Twister (`Electric Mage`) | tanque | volador | 80 | 1 | 2 | 1 | invocación, contacto | esquiva/huida | Coliseo de los Necios | tarde |  |
| Hive Soldier (`Bee Stinger`) | tanque | volador | 65 | 1 | 2 | 1 | contacto | — | Colmena | tarde |  |
| Lesser Mawlek | tanque | caminante | 60 | 1 | 3 | 2 | cuerpo a cuerpo, proyectil, contacto | — | Abismo / Cuenca Antigua | tarde |  |
| Husk Hive (`Zombie Hive`) | tanque | caminante | 60 | 1 | 3 | 3 | salto/pisotón, invocación, contacto | — | Colmena | tarde |  |
| Hopper | tanque | saltador | 50 | 1 | 2 | 1 | salto/pisotón, contacto | — | Borde del Reino | tarde |  |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque | volador | 60 | 1 | 3 | 1 | salto/pisotón, proyectil, invocación, contacto | invulnerable en fases | Hogar de los Dioses | posjuego | Zoteling |
| Grimmkin Master (`Flamebearer Med`) | tanque | volador | 80 | 1 | 3 | 4 | cuerpo a cuerpo, embestida, proyectil, área/onda, invocación, explosión, contacto | esquiva/huida | (prefab/invocado) | — | Flamebearer Small |
| Winged Fool (`Colosseum_Flying_Sentry`) | tanque | volador | 70 | 1 | 2 | 1 | cuerpo a cuerpo, contacto | — | (prefab/invocado) | — | Ruins Flying Sentry |
| Sharp Baldur (`Colosseum_Armoured_Roller`) | tanque | caminante | 65 | 1 | 2 | 1 | embestida, contacto | — | (prefab/invocado) | — | Roller |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque | caminante | 65 | 1 | 3 | 1 | cuerpo a cuerpo, embestida, contacto | escudo/guardia (dir 5,6), esquiva/huida | (prefab/invocado) | — | Zombie Shield |
| Grimmkin Novice (`Flamebearer Small`) | tanque | volador | 50 | 1 | 3 | 4 | cuerpo a cuerpo, embestida, proyectil, área/onda, invocación, explosión, contacto | esquiva/huida | (prefab/invocado) | — |  |
| Husk Guard (`Zombie Guard`) | élite | caminante | 70 | 2 | 3 | 2 | cuerpo a cuerpo, salto/pisotón, contacto | — | Cruce Olvidado | pronto |  |
| Great Husk Sentry (`Great Shield Zombie`) | élite | caminante | 170 | 2 | 4 | 2 | cuerpo a cuerpo, contacto | escudo/guardia, contraataque | Ciudad de las Lágrimas | medio |  |
| Mantis Traitor (`Mantis Heavy`) | élite | caminante | 74 | 1 | 3 | 4 | cuerpo a cuerpo, salto/pisotón, invocación, contacto | — | Cañón de Niebla / Jardines | medio |  |
| Kingsmould (`Royal Gaurd`) | élite | caminante | 170 | 2 | 4 | 1 | cuerpo a cuerpo, embestida, proyectil, contacto | esquiva/huida | Palacio Blanco | tarde |  |
| Mawlek (torreta) (`Mawlek Turret`) | élite | fijo | 135 | 1 | 3 | 1 | proyectil, contacto | — | Abismo / Cuenca Antigua | tarde |  |
| Great Hopper (`Giant Hopper`) | élite | saltador | 130 | 1 | 3 | 2 | salto/pisotón, contacto | — | Borde del Reino | tarde | Hopper |
| Hive Guardian (`Big Bee`) | élite | volador | 100 | 2 | 3 | 1 | cuerpo a cuerpo, embestida, contacto | — | Colmena | tarde |  |
| Stalking Devout (`Slash Spider`) | élite | enterrado | 100 | 2 | 4 | 2 | cuerpo a cuerpo, contacto | escudo/guardia | Nido Profundo | tarde |  |
| Heavy Fool (`Colosseum_Miner`) | élite | caminante | 80 | 1 | 3 | 2 | cuerpo a cuerpo, proyectil, contacto | esquiva/huida | Coliseo de los Necios | tarde |  |
| Eternal Ordeal (`Zote Crew Fat`) | élite | caminante | 190 | 1 | 3 | 2 | salto/pisotón, área/onda, invocación, contacto | invulnerable en fases | Hogar de los Dioses | posjuego |  |
| Flukemunga (`Fat Fluke`) | élite | caminante | 150 | 2 | 3 | 1 | embestida, contacto | — | Hogar de los Dioses | posjuego |  |
| Eternal Ordeal (`Zote Crew Tall`) | élite | volador | 150 | 1 | 3 | 3 | cuerpo a cuerpo, salto/pisotón, invocación, contacto | invulnerable en fases | Hogar de los Dioses | posjuego | Zote Crew Normal |
| Eternal Ordeal (`Zote Thwomp`) | élite | caminante | 150 | 1 | 3 | 3 | salto/pisotón, área/onda, contacto | — | Hogar de los Dioses | posjuego |  |
| Eternal Ordeal (`Zote Crew Normal`) | élite | volador | 120 | 1 | 3 | 3 | cuerpo a cuerpo, salto/pisotón, invocación, contacto | invulnerable en fases | Hogar de los Dioses | posjuego |  |
| Eternal Ordeal (`Zote Fluke`) | élite | caminante | 100 | 1 | 3 | 1 | contacto | — | Hogar de los Dioses | posjuego |  |
| Eternal Ordeal (`Zote Salubra`) | élite | caminante | 100 | 0 | 2 | 0 | — | — | Hogar de los Dioses | posjuego |  |
| Eternal Ordeal (`Zote Turret`) | élite | fijo | 100 | 1 | 3 | 1 | proyectil | — | Hogar de los Dioses | posjuego |  |
| Grimmkin Nightmare (`Flamebearer Large`) | élite | volador | 100 | 2 | 4 | 4 | cuerpo a cuerpo, embestida, proyectil, área/onda, invocación, explosión, contacto | esquiva/huida | (prefab/invocado) | — | Flamebearer Small |
| Colosseum_Worm | élite | caminante | 91 | 1 | 3 | 3 | cuerpo a cuerpo, embestida, salto/pisotón, contacto | esquiva/huida | (prefab/invocado) | — | Ruins Sentry Fat |
| Massive Moss Charger (`Mega Moss Charger`) | minijefe | caminante | 100 | 1 | 4 | 2 | embestida, salto/pisotón, contacto | invulnerable en fases | Sendero Verde | pronto | Moss Charger |
| Soul Warrior (`Mage Knight`) | minijefe | caminante | 180 | 1 | 4 | 3 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil | esquiva/huida | Ciudad de las Lágrimas | medio |  |
| Oblobble (`Mega Fat Bee`) | minijefe | caminante | 260 | 1 | 4 | 2 | cuerpo a cuerpo, proyectil, contacto | — | Coliseo de los Necios | tarde |  |
| Pale Lurker | minijefe | caminante | 200 | 1 | 4 | 5 | cuerpo a cuerpo, salto/pisotón, proyectil, área/onda, contacto | esquiva/huida | Hogar de los Dioses | posjuego |  |
| Shell | jefe | fijo | 9999 | 0 | 5 | 0 | — | invulnerable | Sendero Verde | pronto |  |
| Brooding Mawlek (`Mawlek Body`) | jefe | caminante | 300 | 1 | 4 | 2 | cuerpo a cuerpo, salto/pisotón, proyectil, contacto | — | Cruce Olvidado | pronto |  |
| Hornet (`Hornet Boss`) | jefe | caminante | 225 | 1 | 4 | 7 | embestida, salto/pisotón, proyectil, contacto | invulnerable en fases, contraataque, esquiva/huida | Sendero Verde | pronto |  |
| No Eyes (`Ghost Warrior No Eyes`) | jefe | volador | 200 | 1 | 4 | 1 | cuerpo a cuerpo, proyectil, invocación, contacto | esquiva/huida | Sendero Verde | pronto |  |
| Gorb (`Ghost Warrior Slug`) | jefe | volador | 200 | 1 | 4 | 1 | cuerpo a cuerpo, proyectil, contacto | esquiva/huida | Riscos Aulladores | pronto | Ghost Warrior No Eyes |
| Gruz Mother (`Giant Fly`) | jefe | volador | 90 | 1 | 4 | 2 | embestida, salto/pisotón, contacto | invulnerable en fases | Cruce Olvidado | pronto |  |
| False Knight | jefe | caminante | 65 | 1 | 4 | 8 | cuerpo a cuerpo, salto/pisotón, proyectil, contacto | invulnerable en fases, esquiva/huida | Cruce Olvidado | pronto |  |
| Vengefly King (`Giant Buzzer`) | jefe | volador | 55 | 1 | 4 | 2 | proyectil, invocación, contacto | — | Sendero Verde | pronto |  |
| Hollow Knight (`Hollow Knight Boss`) | jefe | volador | 1000 | 1 | 5 | 15 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil, área/onda, contacto | escudo/guardia (dir 8,9), contraataque, esquiva/huida | Interiores | medio |  |
| Traitor Lord (`Mantis Traitor Lord`) | jefe | volador | 800 | 2 | 5 | 7 | cuerpo a cuerpo, salto/pisotón, proyectil, área/onda, contacto | — | Cañón de Niebla / Jardines | medio |  |
| The Collector (`Jar Collector`) | jefe | caminante | 750 | 1 | 5 | 4 | embestida, salto/pisotón, proyectil, invocación, contacto | invulnerable en fases, contraataque | Ciudad de las Lágrimas | medio |  |
| Dung Defender | jefe | caminante | 700 | 1 | 5 | 4 | embestida, salto/pisotón, proyectil, contacto | invulnerable en fases, contraataque, esquiva/huida | Canales Reales | medio |  |
| Flukemarm (`Fluke Mother`) | jefe | fijo | 350 | 1 | 4 | 1 | proyectil, invocación, contacto | — | Canales Reales | medio |  |
| Uumuu (`Mega Jellyfish`) | jefe | volador | 300 | 1 | 4 | 3 | cuerpo a cuerpo, área/onda, contacto | invulnerable en fases | Archivos (Cañón de Niebla) | medio |  |
| Crystal Guardian (`Mega Zombie Beam Miner`) | jefe | caminante | 280 | 1 | 4 | 3 | salto/pisotón, proyectil, área/onda | — | Pico de Cristal | medio |  |
| Soul Master (`Mage Lord`) | jefe | caminante | 275 | 1 | 4 | 3 | embestida, salto/pisotón, proyectil, invocación | invulnerable en fases, contraataque, esquiva/huida | Ciudad de las Lágrimas | medio |  |
| Watcher Knight (`Black Knight`) | jefe | caminante | 220 | 1 | 4 | 4 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil | invulnerable en fases | Ciudad de las Lágrimas | medio |  |
| Mantis Lords (`Mantis Lord`) | jefe | volador | 210 | 1 | 4 | 2 | cuerpo a cuerpo, embestida, proyectil, contacto | — | Páramos Fúngicos | medio | Mantis Lord S1 |
| Elder Hu (`Ghost Warrior Hu`) | jefe | volador | 200 | 1 | 4 | 2 | cuerpo a cuerpo, contacto | esquiva/huida | Páramos Fúngicos | medio |  |
| Xero (`Ghost Warrior Xero`) | jefe | volador | 200 | 1 | 4 | 5 | cuerpo a cuerpo, proyectil, invocación, contacto | esquiva/huida | Tierras del Descanso | medio | Ghost Warrior No Eyes |
| Mantis Lords (`Mantis Lord S1`) | jefe | volador | 160 | 1 | 4 | 2 | cuerpo a cuerpo, embestida, proyectil, contacto | — | Páramos Fúngicos | medio |  |
| Mantis Lords (`Mantis Lord S2`) | jefe | volador | 160 | 1 | 4 | 2 | cuerpo a cuerpo, embestida, proyectil, contacto | — | Páramos Fúngicos | medio | Mantis Lord S1 |
| Soul Master (`Mage Lord Phase2`) | jefe | volador | 110 | 1 | 4 | 2 | salto/pisotón, proyectil, invocación | invulnerable en fases, esquiva/huida | Ciudad de las Lágrimas | medio |  |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe | caminante | 1500 | 2 | 5 | 8 | cuerpo a cuerpo, embestida, proyectil, área/onda, invocación, explosión | invulnerable en fases, contraataque, esquiva/huida | Carpa de Grimm | tarde |  |
| Hive Knight | jefe | caminante | 800 | 1 | 4 | 5 | cuerpo a cuerpo, embestida, salto/pisotón, contacto | contraataque, esquiva/huida | Colmena | tarde |  |
| Troupe Master Grimm (`Grimm Boss`) | jefe | caminante | 750 | 1 | 5 | 7 | cuerpo a cuerpo, embestida, proyectil, área/onda, invocación, explosión | invulnerable en fases, contraataque, esquiva/huida | Carpa de Grimm | tarde |  |
| Nosk (`Mimic Spider`) | jefe | volador | 680 | 1 | 4 | 5 | embestida, salto/pisotón, proyectil, área/onda, contacto | contraataque | Nido Profundo | tarde |  |
| God Tamer (`Lancer`) | jefe | caminante | 600 | 1 | 4 | 2 | cuerpo a cuerpo | — | Coliseo de los Necios | tarde |  |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe | caminante | 525 | 1 | 4 | 5 | cuerpo a cuerpo, embestida, salto/pisotón, invocación | contraataque, esquiva/huida | Abismo / Cuenca Antigua | tarde |  |
| God Tamer (bestia) (`Lobster`) | jefe | caminante | 450 | 1 | 4 | 2 | embestida, proyectil, contacto | invulnerable en fases, esquiva/huida | Coliseo de los Necios | tarde |  |
| Galien (`Ghost Warrior Galien`) | jefe | volador | 200 | 1 | 4 | 1 | cuerpo a cuerpo, invocación, contacto | esquiva/huida | Nido Profundo | tarde | Ghost Warrior No Eyes |
| Markoth (`Ghost Warrior Markoth`) | jefe | volador | 200 | 1 | 4 | 2 | cuerpo a cuerpo, proyectil, invocación, contacto | esquiva/huida | Borde del Reino | tarde | Ghost Warrior No Eyes |
| Marmu (`Ghost Warrior Marmu`) | jefe | volador | 200 | 1 | 4 | 1 | embestida, proyectil, contacto | esquiva/huida | Jardines de la Reina | tarde |  |
| Absolute Radiance | jefe | caminante | 3000 | 2 | 5 | 7 | cuerpo a cuerpo, proyectil, área/onda, invocación, explosión | esquiva/huida | Hogar de los Dioses | posjuego |  |
| The Radiance (`Radiance`) | jefe | caminante | 3000 | 2 | 5 | 7 | cuerpo a cuerpo, proyectil, área/onda, invocación | esquiva/huida | Sueños | posjuego |  |
| Pure Vessel (`HK Prime`) | jefe | caminante | 1600 | 2 | 5 | 10 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil, área/onda, contacto | escudo/guardia (dir 8,9), contraataque, esquiva/huida | Hogar de los Dioses | posjuego |  |
| White Defender | jefe | caminante | 1600 | 1 | 5 | 6 | embestida, salto/pisotón, proyectil, área/onda, contacto | invulnerable en fases, esquiva/huida | Sueños | posjuego |  |
| Grey Prince Zote (`Grey Prince`) | jefe | caminante | 1200 | 1 | 5 | 6 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil, área/onda | contraataque | Sueños | posjuego |  |
| Lost Kin | jefe | caminante | 1200 | 1 | 4 | 5 | cuerpo a cuerpo, embestida, salto/pisotón, invocación | invulnerable en fases, contraataque, esquiva/huida | Sueños | posjuego | Infected Knight |
| Brothers Oro & Mato (`Mato`) | jefe | caminante | 1000 | 1 | 5 | 6 | cuerpo a cuerpo, embestida, salto/pisotón, invocación, explosión | escudo/guardia, invulnerable en fases, esquiva/huida | Hogar de los Dioses | posjuego | Oro |
| Paintmaster Sheo (`Sheo Boss`) | jefe | caminante | 950 | 1 | 5 | 6 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil, contacto | contraataque, esquiva/huida | Hogar de los Dioses | posjuego |  |
| Soul Tyrant (`Dream Mage Lord`) | jefe | caminante | 900 | 1 | 4 | 3 | embestida, salto/pisotón, proyectil, invocación | invulnerable en fases, contraataque, esquiva/huida | Sueños | posjuego | Mage Lord |
| Great Nailsage Sly (`Sly Boss`) | jefe | volador | 800 | 2 | 5 | 8 | cuerpo a cuerpo, embestida, salto/pisotón, proyectil, invocación, explosión, contacto | invulnerable en fases, contraataque, esquiva/huida | Hogar de los Dioses | posjuego |  |
| Winged Nosk (`Hornet Nosk`) | jefe | volador | 750 | 1 | 4 | 3 | proyectil, área/onda, invocación, contacto | — | Hogar de los Dioses | posjuego |  |
| Sisters of Battle (`Mantis Lord S3`) | jefe | volador | 750 | 1 | 4 | 2 | cuerpo a cuerpo, embestida, proyectil, contacto | — | Hogar de los Dioses | posjuego | Mantis Lord S1 |
| Brothers Oro & Mato (`Oro`) | jefe | caminante | 500 | 1 | 4 | 6 | cuerpo a cuerpo, embestida, salto/pisotón, invocación, explosión, contacto | escudo/guardia, invulnerable en fases, esquiva/huida | Hogar de los Dioses | posjuego |  |
| Failed Champion (`False Knight Dream`) | jefe | caminante | 360 | 2 | 5 | 7 | cuerpo a cuerpo, salto/pisotón, proyectil, contacto | invulnerable en fases | Sueños | posjuego | False Knight |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe | volador | 350 | 1 | 4 | 2 | salto/pisotón, proyectil, invocación | invulnerable en fases, contraataque, esquiva/huida | Sueños | posjuego | Mage Lord Phase2 |
| Zote (Coliseo) (`Zote Boss`) | jefe | volador | 200 | 1 | 4 | 2 | cuerpo a cuerpo, salto/pisotón, contacto | — | Hogar de los Dioses | posjuego |  |
| Brooding Mawlek (`Mawlek`) | jefe | caminante | 300 | 1 | 4 | 2 | cuerpo a cuerpo, salto/pisotón, proyectil, contacto | — | (prefab/invocado) | — | Mawlek Body |
| Bluggsac (`Egg Sac`) | fauna / no hostil | fijo | 20 | 0 | 1 | 0 | — | — | Cruce Olvidado | pronto |  |
| Maskfly (`Lazy Flyer Enemy`) | fauna / no hostil | caminante | 1 | 1 | 1 | 0 | contacto | — | Sendero Verde | pronto |  |
| Menderbug (`Mender Bug`) | fauna / no hostil | fijo | 1 | 0 | 1 | 0 | — | — | Cruce Olvidado | pronto |  |
| Maskfly/paloma (`Pigeon`) | fauna / no hostil | fijo | 1 | 0 | 1 | 0 | — | — | Sendero Verde | pronto |  |
| Prayer Slug | fauna / no hostil | caminante | 1 | 0 | 1 | 0 | — | — | Cruce Olvidado | pronto |  |
| Gorgeous Husk | fauna / no hostil | caminante | 220 | 1 | 1 | 1 | cuerpo a cuerpo, embestida, contacto | — | Ciudad de las Lágrimas | medio | Royal Zombie |
| Ooma (`Jellyfish`) | fauna / no hostil | caminante | 1 | 1 | 1 | 2 | salto/pisotón, proyectil, contacto | — | Archivos (Cañón de Niebla) | medio |  |
| Uoma (`Jellyfish Baby`) | fauna / no hostil | volador | 1 | 1 | 1 | 0 | contacto | — | Archivos (Cañón de Niebla) | medio | Jellyfish |
| Flukefey (cria) (`fluke_baby`) | fauna / no hostil | fijo | 1 | 0 | 1 | 0 | — | — | Canales Reales | medio |  |
| Royal Retainer (`Enemy`) | fauna / no hostil | fijo | 5 | 0 | 1 | 0 | — | — | Palacio Blanco | tarde |  |
| Real Bat | fauna / no hostil | caminante | 0 | 0 | 1 | 0 | — | — | Carpa de Grimm | tarde |  |
| Tinger | fauna / no hostil | fijo | 0 | 0 | 1 | 0 | — | invulnerable | Sueños | posjuego |  |
| Ooma (nucleo) (`Lil Jellyfish`) | fauna / no hostil | volador | 1 | 2 | 1 | 2 | explosión, contacto | — | (prefab/invocado) | — |  |
| Head | otro (objeto, maniquí, parte de jefe) | fijo | 60 | 0 | 2 | 0 | — | — | Cruce Olvidado | pronto |  |
| (maniqui de prueba) (`Dummy Mantis`) | otro (objeto, maniquí, parte de jefe) | caminante | 999999 | 1 | 1 | 1 | contacto | — | Cañón de Niebla / Jardines | medio |  |
| Blobble | otro (objeto, maniquí, parte de jefe) | fijo | 70 | 1 | 3 | 1 | cuerpo a cuerpo, proyectil, contacto | — | (prefab/invocado) | — | Fat Fly |
| Corpse Garden Zombie | otro (objeto, maniquí, parte de jefe) | fijo | 20 | 1 | 2 | 0 | — | invulnerable | (prefab/invocado) | — |  |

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

#### Tabla 2.1. Ataques y cómo los elige

Raíces de ataque = nombres de estado de la FSM sin *Antic/Recover/L/R* (M). Tiempos = mediana de las cadenas medidas del tipo, en segundos (M).

| Tipo | Rol | Cuerpo a cuerpo | Embestida | Salto/pisotón | Proyectil | Área/onda | Invocación | Explosión | Contacto | Elige | Aviso / activo / recup. |
|---|---|---|---|---|---|---|---|---|:-:|---|---|
| Violent Husk (`Bursting Zombie`) | carne de cañón |  |  |  |  |  |  | explode, explota | ✓ | un solo ataque | — / — / — |
| Durandoo (`Acid Walker`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Slobbering Husk (`Spitting Zombie`) | carne de cañón | attack, attack wait [golpe simple] |  |  | shoot, spawn bullet [dirigido, en arco/abanico] |  |  |  | ✓ | un solo ataque | 0.42 / — / — |
| Husk Miner (`Zombie Myla`) | carne de cañón | attack, slash [barrido] |  |  | shoot, spawn bullet [dirigido] |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.42 / 0.08 / 0.42 |
| Volatile Mosskin (`Mossman_Shaker`) | carne de cañón | attack, attack delay [golpe simple] |  |  |  |  |  |  | ✓ | un solo ataque | 0.75 / 0.8 / 0.5 |
| Mosscreep (`Moss Walker`) | carne de cañón |  |  |  |  |  |  |  |  |  | — / — / — |
| Tiktik (`Climber`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Crawlid (`Crawler`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Garden Zombie | carne de cañón | attack [golpe simple] |  |  | attack fire, fire [en arco/abanico, recto] |  | invoca, spawn |  | ✓ | un solo ataque | — / — / — |
| Glimback (`Crystal Crawler`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Flip Hopper | carne de cañón |  |  | hop |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Gluttonous Husk (`Royal Zombie Fat`) | carne de cañón | attack [golpe simple] | charge, dash |  |  |  |  |  | ✓ | un solo ataque | 0.33 / 0 / — |
| Flukeman | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Husk Sentry (`Ruins Sentry`) | carne de cañón | attack, attack stop, single swipe, trip swipe [barrido] | single dash, trip dash |  |  |  | invoca |  | ✓ | al azar; por distancia; por posición del jugador | 0.35 / 0.08 / 0.79 |
| Husk Miner (`Zombie Miner`) | carne de cañón | attack, slash [barrido] |  |  | shoot, spawn bullet [dirigido] |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.42 / 0.08 / 0.42 |
| Husk Dandy (`Royal Zombie`) | carne de cañón | attack, swipe [barrido] | charge, dash |  |  |  |  |  | ✓ | un solo ataque | 0.33 / 1.83 / 0.69 |
| Cowardly Husk (`Royal Zombie Coward`) | carne de cañón |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.33 / 1.67 / 0.17 |
| Shardmite (`Mines Crawler`) | carne de cañón | attack [golpe simple] |  |  | fire [recto] |  |  |  |  | un solo ataque | 0.3 / — / 0.17 |
| Fungified Husk (`Zombie Fungus`) | carne de cañón | attack [golpe simple] |  |  |  |  |  |  | ✓ | un solo ataque | 0.75 / 0.8 / 0.5 |
| Ambloom (`Fung Crawler`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Shrumeling (`Mushroom Baby`) | carne de cañón |  |  |  |  |  |  |  |  |  | — / — / — |
| Shadow Creeper (`Abyss Crawler`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Corpse Creeper (`Zombie Spider`) | carne de cañón |  |  |  |  | burst |  |  |  | un solo ataque | — / — / — |
| Deepling (`Tiny Spider`) | carne de cañón |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Eternal Ordeal (`Zote Balloon`) | carne de cañón |  |  |  |  |  | invoca | explode, explota | ✓ | un solo ataque | — / — / — |
| Eternal Ordeal (`Zote Balloon Ordeal`) | carne de cañón |  |  |  |  |  | invoca | explode, explota | ✓ | un solo ataque | — / — / — |
| Flukeman (mitad) (`Flukeman Bot`) | carne de cañón |  |  | hop |  |  |  |  |  | un solo ataque | — / — / — |
| Furious Vengefly (`Angry Buzzer`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Duranda (`Acid Flyer`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Loodle (`Grass Hopper`) | hostigador |  |  | jump |  |  |  |  | ✓ | un solo ataque | 0 / 0 / — |
| Fool Eater (`Plant Trap`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Moss Charger | hostigador |  | charge |  |  | burst |  |  | ✓ | al azar; por distancia; por posición del jugador | — / — / — |
| Mosskin (`Mossman_Runner`) | hostigador |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.42 / 0.58 / 0.25 |
| Baldur (`Roller`) | hostigador |  | roll |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Husk Bully (`Zombie Barger`) | hostigador |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.4 / 0.2 / 0.1 |
| Husk Hornhead (`Zombie Hornhead`) | hostigador |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.42 / 1 / 0.08 |
| Leaping Husk (`Zombie Leaper`) | hostigador |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.25 / — / 0.13 |
| Wandering Husk (`Zombie Runner`) | hostigador |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.42 / 0.67 / 0.08 |
| Squit (`Mosquito`) | hostigador | attack [golpe simple] | lunge |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Vengefly (`Buzzer`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Gruzzer (`Fly`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Aspid Hatchling (`Hatcher Baby`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Entombed Husk (`Grave Zombie`) | hostigador |  | lunge |  |  |  |  |  | ✓ | un solo ataque | 0.4 / 0.3 / 0.08 |
| Grub Mimic | hostigador |  |  | hop |  | burst |  |  |  | al azar | — / — / — |
| Infected Balloon (`Inflater`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Winged Sentry (`Ruins Flying Sentry`) | hostigador | slash, slash forward [barrido] |  |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Shrumal Ogre (`Mushroom Roller`) | hostigador |  | roll, roll last | jump | in air [recto] |  |  |  | ✓ | azar con límite de repeticiones; por posición del jugador | — / 0 / — |
| Mantis Youth (`Mantis Flyer Child`) | hostigador | attack [golpe simple] |  |  |  |  |  |  | ✓ | un solo ataque | 0.58 / 0.15 / 0.83 |
| Mossfly (`Moss Flyer`) | hostigador |  |  |  |  |  |  |  |  |  | — / — / — |
| Flukefey (`Fluke Fly`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Folly (`Mage Balloon`) | hostigador |  |  |  |  |  | invoca, spawn |  | ✓ | por distancia | — / — / — |
| Mistake (`Mage Blob`) | hostigador |  | charge, stop charge |  |  |  | invoca, spawn |  | ✓ | por distancia | — / — / — |
| Fungling (`Fungoon Baby`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Belfly (`Ceiling Dropper`) | hostigador |  |  | dive |  |  |  | explode, explota | ✓ | al azar; por distancia | — / — / — |
| Blow Fly | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Carver Hatcher (`Centipede Hatcher`) | hostigador |  |  |  |  |  | birth, invoca |  | ✓ | al azar; por distancia | — / — / — |
| Little Weaver (`Spider Flyer`) | hostigador |  |  |  |  |  | invoca, spawn |  | ✓ | por distancia | — / — / — |
| Mossy Vagabond (`Moss Knight Fat`) | hostigador |  |  | jump, jump air, wait to jump |  |  |  |  |  | al azar; por distancia | — / — / — |
| Sibling (`Shade Sibling`) | hostigador |  |  |  |  |  |  | explode, explota | ✓ | al azar; por distancia | — / — / — |
| Dirtcarver (`Baby Centipede`) | hostigador | attack [golpe simple] |  | leap |  |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.5 / 0 / — |
| Hiveling (`Bee Hatchling`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Hiveling | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Infected Balloon (naranja) (`Parasite Balloon`) | hostigador |  |  |  |  |  | invoca, spawn |  | ✓ | por distancia | — / — / — |
| Wingmould (`White Palace Fly`) | hostigador |  |  |  |  |  |  |  | ✓ |  | — / — / — |
| Death Loodle (`Colosseum Grass Hopper`) | hostigador |  |  | jump |  |  |  |  | ✓ | un solo ataque | 0 / 0 / — |
| Armoured Squit (`Colosseum_Armoured_Mosquito`) | hostigador | attack [golpe simple] | lunge |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Baldur (`Spawn Roller v2`) | hostigador |  | roll |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Volatile Gruzzer (`Bursting Bouncer`) | a distancia |  |  |  | drip [recto] |  |  |  | ✓ | un solo ataque | — / — / — |
| Aspid Mother (`Hatcher`) | a distancia |  |  |  | fire [dirigido, en arco/abanico] |  | invoca |  | ✓ | un solo ataque | 0.34 / 0.2 / — |
| Aspid Hunter (`Spitter`) | a distancia |  |  |  | fire, fire dribble [dirigido, en arco/abanico] |  |  |  | ✓ | un solo ataque | 0.75 / — / — |
| Obble (`Fat Fly`) | a distancia | attack [golpe simple] |  |  | attack [en arco/abanico] |  |  |  | ✓ | un solo ataque | 0.77 / 0.25 / 0.5 |
| Gulka (`Plant Turret`) | a distancia |  |  |  | fire, shoot [dirigido] |  |  |  |  | un solo ataque | 0.25 / 0.08 / — |
| Mantis Petra (`Mantis Heavy Flyer`) | a distancia |  |  |  | shoot, shot position [dirigido, recto] |  |  |  | ✓ | un solo ataque | 0.42 / 0.33 / 0.62 |
| Soul Twister (`Mage`) | a distancia | attack [golpe simple] |  |  | fire [dirigido] |  | invoca, summon, summoned |  | ✓ | un solo ataque | — / 0.39 / 0.85 |
| Crystal Hunter (`Crystal Flyer`) | a distancia |  |  |  | fire [dirigido] |  |  |  | ✓ | un solo ataque | 0.33 / 0.08 / 2 |
| Sporg (`Mushroom Turret`) | a distancia | attack [golpe simple] |  |  | fire [dirigido] |  |  |  | ✓ | un solo ataque | 0.42 / 0.17 / — |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | a distancia |  | charge |  | throw [dirigido] |  |  |  | ✓ | azar con límite de repeticiones; por distancia | 0.42 / 0.84 / — |
| Crystal Crawler (`Crystallised Lazer Bug`) | a distancia |  |  |  |  | beam, beam off |  |  | ✓ | un solo ataque | — / — / — |
| Fungoon (`Fungus Flyer`) | a distancia | attack [golpe simple] |  |  | spit [recto] |  |  |  | ✓ | un solo ataque | 0.39 / 1 / 1.08 |
| Primal Aspid (`Super Spitter`) | a distancia |  |  |  | fire, fire dribble [dirigido, en arco/abanico, ráfaga] |  |  |  | ✓ | un solo ataque | 0.33 / — / — |
| Deephunter (`Spider Mini`) | a distancia |  |  |  | fire, spit [dirigido, en arco/abanico] |  |  |  | ✓ | al azar; por distancia; por posición del jugador | — / — / — |
| Eternal Ordeal (`Zoteling`) | a distancia |  |  | hopper, hopper air, hopper jump, toward jump | ball, buzzer [dirigido] |  |  |  | ✓ | un solo ataque | 0.08 / 0 / — |
| Volatile Gruzzer (`Bursting Bouncer Recycle Variant`) | a distancia |  |  |  | drip [recto] |  |  |  | ✓ | un solo ataque | — / — / — |
| Shade (`Hollow Shade`) | a distancia | slash, slash box [barrido] | cast charge, charge wait | quake, will quake | cast, killed [dirigido, recto] | shoot |  |  | ✓ | al azar; por distancia | 0.5 / 0 / — |
| Elder Baldur (`Blocker`) | tanque |  | roller, roller assign |  | fire, shot [dirigido, en arco/abanico, recto] |  |  |  |  | un solo ataque | 0.2 / 0 / 0.27 |
| Moss Knight | tanque | attack, attack hitbox off, attack hitbox on, attack slash… [barrido, combo] | attack lunge |  | shoot [dirigido, recto] |  |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.21 / 0.04 / 0.75 |
| Husk Warrior (`Zombie Shield`) | tanque | a slash, attack, attack slash [barrido, combo] | a lunge, attack lunge |  |  |  |  |  | ✓ | un solo ataque | 0.46 / 0.56 / 0.5 |
| Cap Hit | tanque |  |  |  |  |  |  |  |  |  | — / — / — |
| Shrumal Warrior (`Mushroom Brawler`) | tanque | smash, smashing [golpe simple] |  |  | spit [dirigido, en arco/abanico] |  |  |  | ✓ | al azar; por distancia | 0.42 / 1.25 / 0.62 |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque | attack, single swipe, swipe [barrido] | charge, charge instant | finish jump calc, get jump distance, jump |  |  | invoca |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.42 / 0.52 / 0.6 |
| Crystallised Husk (`Zombie Beam Miner`) | tanque | attack cancel [golpe simple] |  |  |  | beam, beam off, rotate beam |  |  | ✓ | un solo ataque | — / — / — |
| Mantis Warrior (`Gate Mantis`) | tanque | attack, attack swipe, slash [barrido] |  |  |  |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.46 / 0.08 / 0.67 |
| Mantis Warrior (`Mantis`) | tanque | attack, attack swipe, slash [barrido] |  |  |  |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.46 / 0.08 / 0.67 |
| Volt Twister (`Electric Mage`) | tanque |  |  |  |  |  | invoca |  | ✓ | un solo ataque | — / — / — |
| Hive Soldier (`Bee Stinger`) | tanque |  |  |  |  |  |  |  | ✓ | un solo ataque | 1.25 / 0 / — |
| Lesser Mawlek | tanque | slash [barrido] |  |  | spit [dirigido, en arco/abanico] |  |  |  | ✓ | por distancia | 0.62 / 0.11 / 0.61 |
| Husk Hive (`Zombie Hive`) | tanque |  |  | jump |  |  | hatch, hatched amount, invoca |  | ✓ | azar con límite de repeticiones; por distancia | 0.25 / 0 / — |
| Hopper | tanque |  |  | jump |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque |  |  | hopper, hopper air, hopper jump, toward jump | ball, buzzer [dirigido] |  | invoca |  | ✓ | un solo ataque | 0.08 / 0 / — |
| Grimmkin Master (`Flamebearer Med`) | tanque | attack, flash [barrido] | dash |  | shoot, shoot dir, shoot lv, spiral large… [dirigido, en arco/abanico, recto, ráfaga] | pillar, spawn pillar | invoca, spawn spiral | explode, explota | ✓ | azar con límite de repeticiones | 0.5 / 0 / 0.75 |
| Winged Fool (`Colosseum_Flying_Sentry`) | tanque | slash, slash forward [barrido] |  |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Sharp Baldur (`Colosseum_Armoured_Roller`) | tanque |  | roll |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque | a slash, attack, attack slash [barrido, combo] | a lunge, attack lunge |  |  |  |  |  | ✓ | un solo ataque | 0.38 / 0.51 / 0.72 |
| Grimmkin Novice (`Flamebearer Small`) | tanque | attack, flash [barrido] | dash |  | shoot, shoot dir, shoot lv, spiral large… [dirigido, en arco/abanico, recto, ráfaga] | pillar, spawn pillar | invoca, spawn spiral | explode, explota | ✓ | azar con límite de repeticiones | 0.5 / 0 / 0.75 |
| Husk Guard (`Zombie Guard`) | élite | attack, attack recoil [golpe simple] |  | jump, stomp, stomp jump |  |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.42 / 0.2 / — |
| Great Husk Sentry (`Great Shield Zombie`) | élite | attack, attack slash, attack u, attacku… [barrido, combo] |  |  |  |  |  |  | ✓ | al azar; por distancia | 0.58 / 0.25 / 0.44 |
| Mantis Traitor (`Mantis Heavy`) | élite | attack, attack swipe, dslash, slash [barrido, hacia abajo] |  | jump |  |  | invoca |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.38 / 0.22 / 0.58 |
| Kingsmould (`Royal Gaurd`) | élite | slash, slash attack, slash step [barrido, combo] | charge |  | throw, throw catch [dirigido] |  |  |  | ✓ | un solo ataque | 0.58 / 0.72 / 0.17 |
| Mawlek (torreta) (`Mawlek Turret`) | élite |  |  |  | fire [dirigido, en arco/abanico] |  |  |  | ✓ | un solo ataque | — / — / — |
| Great Hopper (`Giant Hopper`) | élite |  |  | jump, jump alert |  |  |  |  | ✓ | al azar; por distancia | 0 / 0 / — |
| Hive Guardian (`Big Bee`) | élite | attack bounce [golpe simple] | charge |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Stalking Devout (`Slash Spider`) | élite | attack, attack quick, attack run [golpe simple] |  |  |  |  |  |  | ✓ | al azar; por distancia; por posición del jugador | — / — / — |
| Heavy Fool (`Colosseum_Miner`) | élite | attack, slash [barrido] |  |  | shoot, spawn bullet [dirigido] |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 1.08 / 0.07 / 0.42 |
| Eternal Ordeal (`Zote Crew Fat`) | élite |  |  | jump |  | land waves | invoca, spawn |  | ✓ | al azar | 0.25 / 0 / — |
| Flukemunga (`Fat Fluke`) | élite |  | charge |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Eternal Ordeal (`Zote Crew Tall`) | élite | attack, attack chase [golpe simple] |  | jump |  |  | invoca, spawn |  | ✓ | azar con límite de repeticiones | 0.25 / 2.25 / — |
| Eternal Ordeal (`Zote Thwomp`) | élite |  |  | slam |  | waves |  |  | ✓ | al azar | 0.5 / — / — |
| Eternal Ordeal (`Zote Crew Normal`) | élite | attack, attack chase [golpe simple] |  | jump |  |  | invoca, spawn |  | ✓ | azar con límite de repeticiones | 0.25 / 2.25 / — |
| Eternal Ordeal (`Zote Fluke`) | élite |  |  |  |  |  |  |  | ✓ | un solo ataque | — / — / — |
| Eternal Ordeal (`Zote Salubra`) | élite |  |  |  |  |  |  |  |  |  | — / — / — |
| Eternal Ordeal (`Zote Turret`) | élite |  |  |  | fire [dirigido] |  |  |  |  | un solo ataque | 0.5 / 0.33 / — |
| Grimmkin Nightmare (`Flamebearer Large`) | élite | attack, flash [barrido] | dash |  | shoot, shoot dir, shoot lv, spiral large… [dirigido, en arco/abanico, recto, ráfaga] | pillar, spawn pillar | invoca, spawn spiral | explode, explota | ✓ | azar con límite de repeticiones | 0.5 / 0 / 0.75 |
| Colosseum_Worm | élite | attack, single swipe, swipe [barrido] | charge, charge instant | finish jump calc, get jump distance, jump |  |  |  |  | ✓ | azar con límite de repeticiones; por posición del jugador | 0.53 / 0.52 / 0.71 |
| Massive Moss Charger (`Mega Moss Charger`) | minijefe |  | charge | leap |  |  |  |  | ✓ | azar con límite de repeticiones; por distancia | — / — / — |
| Soul Warrior (`Mage Knight`) | minijefe | slash [barrido] | dash | stomp, stomp air, stomp slash | shoot [dirigido, recto] |  |  |  |  | azar con límite de repeticiones; por distancia; por posición del jugador | 0.47 / 0.5 / 0.25 |
| Oblobble (`Mega Fat Bee`) | minijefe | attack [golpe simple] |  |  | attack, shoot anim [en arco/abanico, ráfaga] |  |  |  | ✓ | al azar | 0.59 / — / 0.5 |
| Pale Lurker | minijefe | slash [barrido, combo] |  | hop, hop air, hopthrow, jump air… | throw, wallthrow [en arco/abanico, recto] | burst |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.17 / 0.67 / 0.6 |
| Shell | jefe |  |  |  |  |  |  |  |  |  | — / — / — |
| Brooding Mawlek (`Mawlek Body`) | jefe | re attack, swipe [barrido] |  | jump, super jump, wake jump | shoot, super spit [dirigido, en arco/abanico] |  |  |  | ✓ | al azar; por distancia | 0.81 / 0.42 / — |
| Hornet (`Hornet Boss`) | jefe |  | a dash, adash, g dash, gdash | jump, sphere jump | fire, throw, thrown [dirigido] |  |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.33 / 0 / 0.25 |
| No Eyes (`Ghost Warrior No Eyes`) | jefe | attack stop, attacking [golpe simple] |  |  | attack, double, triple [ráfaga] |  | invoca, spawn |  | ✓ | un solo ataque | 0 / 0.75 / 0.5 |
| Gorb (`Ghost Warrior Slug`) | jefe | attack stop, attacking [golpe simple] |  |  | attack, double, triple [dirigido, ráfaga] |  |  |  | ✓ | un solo ataque | 0.58 / 0.25 / 0.5 |
| Gruz Mother (`Giant Fly`) | jefe |  | charge, charge d, charge u | slam |  |  |  |  | ✓ | azar con límite de repeticiones; por distancia | 0.75 / — / — |
| False Knight | jefe | attack, s attack [golpe simple] |  | esc jump, ja jump, ja slam, jump… | floor break [dirigido, en arco/abanico] |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.3 / 0 / 0.17 |
| Vengefly King (`Giant Buzzer`) | jefe |  |  |  | unfurl [dirigido] |  | invoca, summon |  | ✓ | al azar; por posición del jugador | 0.4 / — / — |
| Hollow Knight (`Hollow Knight Boss`) | jefe | cslash, dstab, dstab air, h stab… [barrido, combo, estocada, hacia abajo] | dash, h dash to, try dash | dstab jump, jump, puppetslam, stomp… | chest shot, chestshot fall, chestshot rise, impact… [dirigido, en arco/abanico] | burst, wave |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.33 / 0.77 / 0.33 |
| Traitor Lord (`Mantis Traitor Lord`) | jefe | attack, attack swipe, dslash, smash… [barrido, estocada, hacia abajo] |  | jump, slam, slamming | sickle throw [ráfaga] | stab, waves |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.31 / 0.32 / 1.23 |
| The Collector (`Jar Collector`) | jefe |  | lunge, lunge air, lunge swipe, roller | hop, hop wall, jump, slam | spitter [recto] |  | invoca, resummon, spawn |  | ✓ | azar con límite de repeticiones | 0.25 / — / 0.42 |
| Dung Defender | jefe |  | rj unroll, roll speed, roll voice | dive in, dolph dives, quaked out | ball hit, erupt out, evade ball, throw [dirigido, ráfaga] |  |  |  | ✓ | azar con límite de repeticiones; por distancia | 0.53 / 0 / — |
| Flukemarm (`Fluke Mother`) | jefe |  |  |  | spit [recto] |  | invoca, spawn, spawn cancel |  | ✓ | un solo ataque | — / 0 / 0 |
| Uumuu (`Mega Jellyfish`) | jefe | attack, slash [barrido] |  |  |  | burst |  |  | ✓ | azar con límite de repeticiones | 0.61 / 0.39 / 3 |
| Crystal Guardian (`Mega Zombie Beam Miner`) | jefe |  |  | jump | shoot [recto] | beam, lasers |  |  |  | azar con límite de repeticiones; por distancia | 0.25 / 0 / — |
| Soul Master (`Mage Lord`) | jefe |  | charge, charge stop, tele charge | quake, quake waves | hs orb, shot, tele shoot [dirigido] |  | hs summon, invoca, silhouette summon, spawn |  |  | azar con límite de repeticiones; por distancia | 0.56 / 0.82 / — |
| Watcher Knight (`Black Knight`) | jefe | slash [barrido, combo] | charge, roll | jump, jump air | hit wall [dirigido] |  |  |  |  | azar con límite de repeticiones; por distancia; por posición del jugador | 0.49 / 0.43 / 0.7 |
| Mantis Lords (`Mantis Lord`) | jefe | dstab arrive, dstab attack, dstab leave [estocada, hacia abajo] | dash, dash arrive, dash attack, dash hit off… |  | narrow throw, s throw, throw, throw pos… [dirigido, recto, ráfaga] |  |  |  | ✓ | azar con límite de repeticiones | 0.42 / 0.83 / — |
| Elder Hu (`Ghost Warrior Hu`) | jefe | attack, attack stop, attacking [golpe simple] |  |  |  |  |  |  | ✓ | azar con límite de repeticiones | 0.55 / 0.25 / 0 |
| Xero (`Ghost Warrior Xero`) | jefe | attack, attack stop, attacking [combo] |  |  | shoot [dirigido] |  | invoca, summon |  | ✓ | al azar | 0.6 / 0.5 / — |
| Mantis Lords (`Mantis Lord S1`) | jefe | dstab arrive, dstab attack, dstab leave [estocada, hacia abajo] | dash, dash arrive, dash attack, dash hit off… |  | narrow throw, s throw, throw, throw pos… [dirigido, recto, ráfaga] |  |  |  | ✓ | azar con límite de repeticiones | 0.42 / 0.83 / — |
| Mantis Lords (`Mantis Lord S2`) | jefe | dstab arrive, dstab attack, dstab leave [estocada, hacia abajo] | dash, dash arrive, dash attack, dash hit off… |  | narrow throw, s throw, throw, throw pos… [dirigido, recto, ráfaga] |  |  |  | ✓ | azar con límite de repeticiones | 0.42 / 0.83 / — |
| Soul Master (`Mage Lord Phase2`) | jefe |  |  | quake | orb summon, shoot, shot, spawn fireball [dirigido, recto] |  | invoca, spawn |  |  | al azar; por distancia | 0.7 / — / — |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe | slash, slash height, slash high, slash low… [barrido, combo] | g dash |  | ad fire, alt, balloon, balloon retry… [dirigido, en arco/abanico, recto, ráfaga] | constrain, constrain only, extra bat, firebat… | call bats, invoca | explode, exploded, explota |  | azar con límite de repeticiones; por distancia | 0.4 / 0.47 / 0.5 |
| Hive Knight | jefe | glob strike, slash [barrido, combo] | dash | jump |  |  |  |  | ✓ | azar con límite de repeticiones; por posición del jugador | 0.6 / 0.58 / 0.23 |
| Troupe Master Grimm (`Grimm Boss`) | jefe | slash, slash retry, slash tele in [barrido, combo] | g dash |  | ad fire, alt, balloon, balloon retry… [dirigido, en arco/abanico, recto, ráfaga] | constrain, constrain only, firebat, spike… | call bats, invoca | explode, exploded, explota |  | azar con límite de repeticiones; por distancia | 0.45 / 0.47 / 0.5 |
| Nosk (`Mimic Spider`) | jefe |  | charge, charge init | jump, jump init, jump land, jump wait… | roof drop, spit [dirigido, en arco/abanico, ráfaga] | constrain, constrain only, trans |  |  | ✓ | azar con límite de repeticiones; por distancia | 0.4 / 2.88 / — |
| God Tamer (`Lancer`) | jefe | slash [barrido, combo] |  |  |  |  |  |  |  |  | 0.12 / — / 0.33 |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe | dstab, dstab fall, inc dstab, ohead slashing [barrido, estocada, hacia abajo] | dash, dash attack, evade dash | jump |  |  | invoca, shaking spawn, spawn, spawning |  |  | azar con límite de repeticiones; por distancia; por posición del jugador | 0.4 / 0.35 / 0.25 |
| God Tamer (bestia) (`Lobster`) | jefe |  | rc charge |  | fire globs, spit [dirigido, en arco/abanico, recto] |  |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.8 / 0.08 / 0.08 |
| Galien (`Ghost Warrior Galien`) | jefe | attack, attacking [golpe simple] |  |  |  |  | invoca, summon |  | ✓ | un solo ataque | — / — / — |
| Markoth (`Ghost Warrior Markoth`) | jefe | attack stop, attacking, send attack [golpe simple] |  |  | nail [recto] |  | invoca, send summon |  | ✓ | azar con límite de repeticiones | — / — / — |
| Marmu (`Ghost Warrior Marmu`) | jefe |  | unroll |  | fire [dirigido] |  |  |  | ✓ | un solo ataque | 0.75 / 0 / — |
| Absolute Radiance | jefe | attack idle, flash, intro attack, nail sweep… [barrido] |  |  | a cast, ball, casting, ccw fire… [dirigido, ráfaga] | abyss final burst, ascend cast, beam sweep, eye beam… | ccw spawn, cw spawn, invoca | explota, final explode |  | azar con límite de repeticiones; por distancia | 0.33 / 0 / 0.3 |
| The Radiance (`Radiance`) | jefe | flash, intro attack, nail sweep, nail top sweep… [barrido] |  |  | a cast, ball, ball tween, casting… [dirigido, ráfaga] | ascend cast, beam sweep, eye beam, fire | ccw spawn, cw spawn, invoca |  |  | azar con límite de repeticiones; por distancia | 0.33 / 0 / 0.3 |
| Pure Vessel (`HK Prime`) | jefe | cslash, dstab, dstab air, slash… [barrido, combo, estocada, hacia abajo] | dash, focus charge | dstab jump, jump, stomp, stomp land | ball, smallshot, smallshot distance, smallshot highlow… [dirigido] | focus burst, tendril burst, wave |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.27 / 0.15 / 0.35 |
| White Defender | jefe |  | rj unroll, roll speed, roll voice | air dive, dive in, dolph dives, g slam | ball hit, erupt out, evade ball, throw [dirigido, ráfaga] | constrain, constrain only, pillar, pillar increment |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.43 / 0.75 / 0.5 |
| Grey Prince Zote (`Grey Prince`) | jefe | slash [barrido] | charge, charge fall, charge slam, charge through | ft slam, js jump, jump, stomp… | spit [dirigido] | constrain, constrain only, ft waves, land waves… |  |  |  | azar con límite de repeticiones; por posición del jugador | 0.25 / 0.05 / 0.33 |
| Lost Kin | jefe | dstab, dstab fall, inc dstab, ohead slashing [barrido, estocada, hacia abajo] | dash, dash attack, evade dash | jump |  |  | invoca, shaking spawn, spawn |  |  | azar con límite de repeticiones; por distancia; por posición del jugador | 0.33 / 0.35 / 0.25 |
| Brothers Oro & Mato (`Mato`) | jefe | combo, combo slash, cross combo, d slash… [barrido, combo, estocada, hacia abajo] | dash, dash combo, dash forward, dashing… | cross stomp, do stomp, jump, jump away… |  |  | call mato, invoca | explode, explota |  | azar con límite de repeticiones; por distancia; por posición del jugador | 0.4 / 0.1 / 0.4 |
| Paintmaster Sheo (`Sheo Boss`) | jefe | dstab, gslash, gslash distance, slash… [barrido, combo, estocada, hacia abajo] | dash, dash combo, gslash charge, gslash charged | jump, jump to, jumpslash | drops, gslash, redshot, s [dirigido, en arco/abanico, ráfaga] |  |  |  | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.3 / 0.31 / 0.35 |
| Soul Tyrant (`Dream Mage Lord`) | jefe |  | charge, charge stop, tele charge | quake, quake waves | hs orb, shot, tele shoot [dirigido] |  | hs summon, invoca, spawn |  |  | azar con límite de repeticiones; por distancia | 0.41 / 0.5 / — |
| Great Nailsage Sly (`Sly Boss`) | jefe | bslash, bslash face, bslash s, d slash s… [barrido, combo, estocada, hacia abajo] | bslash dash, cyc charge, cyc charged, dash air… | cyc jump, jump, jump to, spinstomp… | fire, fire d, fire u [dirigido, recto] |  | call, invoca | explosion, explota | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.29 / 0.58 / 0.25 |
| Winged Nosk (`Hornet Nosk`) | jefe |  |  |  | spit [en arco/abanico, ráfaga] | burst | invoca, resummon, summon, summon roar |  | ✓ | azar con límite de repeticiones; por posición del jugador | 0.3 / 1.48 / 0.62 |
| Sisters of Battle (`Mantis Lord S3`) | jefe | dstab arrive, dstab attack, dstab leave [estocada, hacia abajo] | dash, dash arrive, dash attack, dash hit off… |  | narrow throw, s throw, throw, throw pos… [dirigido, recto, ráfaga] |  |  |  | ✓ | azar con límite de repeticiones | 0.42 / 0.83 / — |
| Brothers Oro & Mato (`Oro`) | jefe | combo, combo slash, cross combo, d slash… [barrido, combo, estocada, hacia abajo] | dash, dash combo, dash forward, dashing… | cross stomp, do stomp, jump, jump away… |  |  | call mato, invoca | explode, explota | ✓ | azar con límite de repeticiones; por distancia; por posición del jugador | 0.4 / 0.1 / 0.4 |
| Failed Champion (`False Knight Dream`) | jefe | attack, s attack [golpe simple] |  | ja jump, ja slam, jump, rage jump… | cough, floor break, steam [dirigido, en arco/abanico] |  |  |  | ✓ | al azar; por distancia; por posición del jugador | 0.3 / 0.1 / 0.17 |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe |  |  | quake, quake waves | orb summon, shoot, shot, spawn fireball [dirigido, recto] |  | invoca, spawn |  |  | azar con límite de repeticiones; por distancia | 0.3 / — / — |
| Zote (Coliseo) (`Zote Boss`) | jefe | attack, attack chase [golpe simple] |  | jump |  |  |  |  | ✓ | azar con límite de repeticiones | 0.25 / 2.25 / — |
| Brooding Mawlek (`Mawlek`) | jefe | re attack, swipe [barrido] |  | jump, super jump, wake jump | shoot, super spit [dirigido, en arco/abanico] |  |  |  | ✓ | al azar; por distancia | 0.81 / 0.42 / — |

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

#### Tabla 2.2. Defensa

Solo los tipos con alguna defensa (M: `SetInvincible`, `HealthManager`, estados de bloqueo; I: esquiva por nombre de estado). Direcciones: ver la sección 5 del censo (1 → derecha, 4 ↓ desde arriba, 5 → y ↑...).

| Tipo | Rol | Escudo / guardia | Caparazón | Invulnerable en fases (estados) | Durante el rugido | Contraataque | Esquiva / huida |
|---|---|---|:-:|---|:-:|:-:|---|
| Durandoo (`Acid Walker`) | carne de cañón | sí (dir 4) | ✓ |  |  |  |  |
| Husk Miner (`Zombie Myla`) | carne de cañón |  |  |  |  |  | evade |
| Mosscreep (`Moss Walker`) | carne de cañón |  |  | Hide |  | ✓ |  |
| Glimback (`Crystal Crawler`) | carne de cañón |  | ✓ | Left, Right |  |  |  |
| Husk Sentry (`Ruins Sentry`) | carne de cañón |  |  |  |  |  | evade |
| Husk Miner (`Zombie Miner`) | carne de cañón |  |  |  |  |  | evade |
| Shardmite (`Mines Crawler`) | carne de cañón |  |  | Attack |  |  |  |
| Deepling (`Tiny Spider`) | carne de cañón |  |  | In Air |  |  |  |
| Duranda (`Acid Flyer`) | hostigador |  | ✓ |  |  |  |  |
| Moss Charger | hostigador |  |  | Submerge CD |  |  |  |
| Sibling (`Shade Sibling`) | hostigador |  |  |  |  |  | retreat |
| Dirtcarver (`Baby Centipede`) | hostigador |  |  | Become Dormant, Choose Dig Point, Dig |  |  | warp |
| Gulka (`Plant Turret`) | a distancia |  |  | Hide |  |  |  |
| Soul Twister (`Mage`) | a distancia |  |  |  |  |  | tele, teleport |
| Crystal Crawler (`Crystallised Lazer Bug`) | a distancia |  |  |  |  |  |  |
| Deephunter (`Spider Mini`) | a distancia |  |  |  |  |  | retreat |
| Eternal Ordeal (`Zoteling`) | a distancia |  |  | Ball |  |  |  |
| Shade (`Hollow Shade`) | a distancia |  |  |  |  |  | retreat |
| Elder Baldur (`Blocker`) | tanque |  |  | Close, Init, Sleep 1 |  |  |  |
| Moss Knight | tanque | sí |  | Sleep |  | ✓ | evade |
| Husk Warrior (`Zombie Shield`) | tanque | sí (dir 5,6) |  | Attack 1 Antic, Attack 3 Antic |  | ✓ |  |
| Cap Hit | tanque |  |  |  |  |  |  |
| Shrumal Warrior (`Mushroom Brawler`) | tanque |  | ✓ | Smash Recover, Spit, Wake | ✓ |  |  |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque |  |  |  |  |  | evade |
| Volt Twister (`Electric Mage`) | tanque |  |  |  |  |  | tele, teleport |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque |  |  | Ball |  |  |  |
| Grimmkin Master (`Flamebearer Med`) | tanque |  |  |  |  |  | tele |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque | sí (dir 5,6) |  |  |  |  | evade |
| Grimmkin Novice (`Flamebearer Small`) | tanque |  |  |  |  |  | tele |
| Great Husk Sentry (`Great Shield Zombie`) | élite | sí |  |  |  | ✓ |  |
| Kingsmould (`Royal Gaurd`) | élite |  |  |  |  |  | evade |
| Stalking Devout (`Slash Spider`) | élite | sí |  |  |  |  |  |
| Heavy Fool (`Colosseum_Miner`) | élite |  |  |  |  |  | evade |
| Eternal Ordeal (`Zote Crew Fat`) | élite |  |  | Spawn Antic |  |  |  |
| Eternal Ordeal (`Zote Crew Tall`) | élite |  |  | Spawn Antic |  |  |  |
| Eternal Ordeal (`Zote Crew Normal`) | élite |  |  | Spawn Antic |  |  |  |
| Grimmkin Nightmare (`Flamebearer Large`) | élite |  |  |  |  |  | tele |
| Colosseum_Worm | élite |  |  |  |  |  | evade |
| Massive Moss Charger (`Mega Moss Charger`) | minijefe |  |  | Submerge CD |  |  |  |
| Soul Warrior (`Mage Knight`) | minijefe |  |  |  |  |  | evade, tele |
| Pale Lurker | minijefe |  |  |  |  |  | tele, teleport |
| Shell | jefe |  |  |  |  |  |  |
| Hornet (`Hornet Boss`) | jefe |  |  | GG Intro 1 | ✓ | ✓ | evade, run away |
| No Eyes (`Ghost Warrior No Eyes`) | jefe |  |  |  |  |  | warp |
| Gorb (`Ghost Warrior Slug`) | jefe |  |  |  |  |  | warp |
| Gruz Mother (`Giant Fly`) | jefe |  |  | Invincible |  |  |  |
| False Knight | jefe |  |  | JA Antic 2, Stun Start |  |  | escape |
| Hollow Knight (`Hollow Knight Boss`) | jefe | sí (dir 8,9) |  |  |  | ✓ | evade, tele |
| The Collector (`Jar Collector`) | jefe |  |  | Roof |  | ✓ |  |
| Dung Defender | jefe |  |  | Underground |  | ✓ | evade |
| Uumuu (`Mega Jellyfish`) | jefe |  |  | Recover |  |  |  |
| Soul Master (`Mage Lord`) | jefe |  |  | HS Tele Out |  | ✓ | tele, teleport |
| Watcher Knight (`Black Knight`) | jefe |  |  | Charge Antic, Jump Antic, Roll |  |  |  |
| Elder Hu (`Ghost Warrior Hu`) | jefe |  |  |  |  |  | warp |
| Xero (`Ghost Warrior Xero`) | jefe |  |  |  |  |  | warp |
| Soul Master (`Mage Lord Phase2`) | jefe |  |  | Quake Land |  |  | tele, teleport |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe |  |  | Inflate |  | ✓ | evade, tele |
| Hive Knight | jefe |  |  |  |  | ✓ | tele |
| Troupe Master Grimm (`Grimm Boss`) | jefe |  |  | Inflate |  | ✓ | evade, tele |
| Nosk (`Mimic Spider`) | jefe |  |  |  |  | ✓ |  |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe |  |  |  |  | ✓ | evade |
| God Tamer (bestia) (`Lobster`) | jefe |  |  | RC Antic |  |  | retreat |
| Galien (`Ghost Warrior Galien`) | jefe |  |  |  |  |  | warp |
| Markoth (`Ghost Warrior Markoth`) | jefe |  |  |  |  |  | warp |
| Marmu (`Ghost Warrior Marmu`) | jefe |  |  |  |  |  | warp |
| Absolute Radiance | jefe |  |  |  |  |  | tele |
| The Radiance (`Radiance`) | jefe |  |  |  |  |  | tele |
| Pure Vessel (`HK Prime`) | jefe | sí (dir 8,9) |  |  |  | ✓ | evade, tele |
| White Defender | jefe |  |  | Under, Underground |  |  | evade |
| Grey Prince Zote (`Grey Prince`) | jefe |  |  |  |  | ✓ |  |
| Lost Kin | jefe |  |  | Waiting |  | ✓ | evade |
| Brothers Oro & Mato (`Mato`) | jefe | sí |  | Cyclone Chill, D Slash Chill, Death Start |  |  | evade |
| Paintmaster Sheo (`Sheo Boss`) | jefe |  |  |  |  | ✓ | evade |
| Soul Tyrant (`Dream Mage Lord`) | jefe |  |  | HS Tele Out, Quake Land |  | ✓ | tele, teleport |
| Great Nailsage Sly (`Sly Boss`) | jefe |  |  | Death Reset |  | ✓ | evade |
| Brothers Oro & Mato (`Oro`) | jefe | sí |  | Cyclone Chill, D Slash Chill, Death Start |  |  | evade |
| Failed Champion (`False Knight Dream`) | jefe |  |  | JA Antic 2, Stun Start |  |  |  |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe |  |  | Quake Land |  | ✓ | tele, teleport |
| Tinger | fauna / no hostil |  |  |  |  |  |  |
| Corpse Garden Zombie | otro (objeto, maniquí, parte de jefe) |  |  |  |  |  |  |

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

#### Tabla 2.3. Provocación y reacciones

Rugido: de rugidos.json (M), con momento, duración y si bloquea al jugador. Retroceso = componente `Recoil` (M). Aturdimiento = estados *Stun/Stagger/Tumble* (M). Interrumpible = transición global con *TOOK DAMAGE/HIT/STUN* (M).

| Tipo | Rol | Sobresalto | Rugido | Enfado / fase | Burla | Retroceso | Aturdimiento | Interrumpible | Muerte |
|---|---|---|---|:-:|---|:-:|:-:|:-:|---|
| Violent Husk (`Bursting Zombie`) | carne de cañón |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte, explota |
| Durandoo (`Acid Walker`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Slobbering Husk (`Spitting Zombie`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Miner (`Zombie Myla`) | carne de cañón | alert, startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Volatile Mosskin (`Mossman_Shaker`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mosscreep (`Moss Walker`) | carne de cañón | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Tiktik (`Climber`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Crawlid (`Crawler`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Garden Zombie | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Glimback (`Crystal Crawler`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Flip Hopper | carne de cañón |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Gluttonous Husk (`Royal Zombie Fat`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Flukeman | carne de cañón | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Sentry (`Ruins Sentry`) | carne de cañón | alert, startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Miner (`Zombie Miner`) | carne de cañón | alert, startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Dandy (`Royal Zombie`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Cowardly Husk (`Royal Zombie Coward`) | carne de cañón |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Shardmite (`Mines Crawler`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Fungified Husk (`Zombie Fungus`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Ambloom (`Fung Crawler`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Shrumeling (`Mushroom Baby`) | carne de cañón | startle, wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Shadow Creeper (`Abyss Crawler`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Corpse Creeper (`Zombie Spider`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Deepling (`Tiny Spider`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Eternal Ordeal (`Zote Balloon`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, explota, muerte especial |
| Eternal Ordeal (`Zote Balloon Ordeal`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, explota, muerte especial |
| Flukeman (mitad) (`Flukeman Bot`) | carne de cañón |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Furious Vengefly (`Angry Buzzer`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Duranda (`Acid Flyer`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Loodle (`Grass Hopper`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Fool Eater (`Plant Trap`) | hostigador |  |  |  |  |  |  |  | cadáver/efecto de muerte |
| Moss Charger | hostigador |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Mosskin (`Mossman_Runner`) | hostigador |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Baldur (`Roller`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Bully (`Zombie Barger`) | hostigador |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Husk Hornhead (`Zombie Hornhead`) | hostigador |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Leaping Husk (`Zombie Leaper`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Wandering Husk (`Zombie Runner`) | hostigador |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Squit (`Mosquito`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Vengefly (`Buzzer`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Gruzzer (`Fly`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Aspid Hatchling (`Hatcher Baby`) | hostigador |  |  |  |  |  |  |  | cadáver/efecto de muerte |
| Entombed Husk (`Grave Zombie`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Grub Mimic | hostigador |  | combate/fase 1 s |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Infected Balloon (`Inflater`) | hostigador | alert |  |  |  |  |  |  | cadáver/efecto de muerte |
| Winged Sentry (`Ruins Flying Sentry`) | hostigador | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Shrumal Ogre (`Mushroom Roller`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mantis Youth (`Mantis Flyer Child`) | hostigador | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mossfly (`Moss Flyer`) | hostigador | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Flukefey (`Fluke Fly`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte, desaparece sin cadáver |
| Folly (`Mage Balloon`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mistake (`Mage Blob`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Fungling (`Fungoon Baby`) | hostigador | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Belfly (`Ceiling Dropper`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte, explota |
| Blow Fly | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Carver Hatcher (`Centipede Hatcher`) | hostigador | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Little Weaver (`Spider Flyer`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mossy Vagabond (`Moss Knight Fat`) | hostigador | spot |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Sibling (`Shade Sibling`) | hostigador | startle |  |  |  | ✓ |  |  | explota, muerte especial |
| Dirtcarver (`Baby Centipede`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Hiveling (`Bee Hatchling`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, desaparece sin cadáver |
| Hiveling | hostigador |  |  |  |  | ✓ |  |  | desaparece sin cadáver |
| Infected Balloon (naranja) (`Parasite Balloon`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, desaparece sin cadáver, muerte especial |
| Wingmould (`White Palace Fly`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Death Loodle (`Colosseum Grass Hopper`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Armoured Squit (`Colosseum_Armoured_Mosquito`) | hostigador | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Baldur (`Spawn Roller v2`) | hostigador |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Volatile Gruzzer (`Bursting Bouncer`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Aspid Mother (`Hatcher`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Aspid Hunter (`Spitter`) | a distancia | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Obble (`Fat Fly`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Gulka (`Plant Turret`) | a distancia | wake |  |  |  |  |  |  | cadáver/efecto de muerte |
| Mantis Petra (`Mantis Heavy Flyer`) | a distancia | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Soul Twister (`Mage`) | a distancia | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Crystal Hunter (`Crystal Flyer`) | a distancia | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Sporg (`Mushroom Turret`) | a distancia | wake |  |  |  |  |  |  | cadáver/efecto de muerte |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | a distancia | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Crystal Crawler (`Crystallised Lazer Bug`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Fungoon (`Fungus Flyer`) | a distancia | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Primal Aspid (`Super Spitter`) | a distancia | alert |  | ✓ |  | ✓ |  |  | cadáver/efecto de muerte |
| Deephunter (`Spider Mini`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Eternal Ordeal (`Zoteling`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, muerte especial |
| Volatile Gruzzer (`Bursting Bouncer Recycle Variant`) | a distancia |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Shade (`Hollow Shade`) | a distancia | startle | combate/fase 0 s; combate/fase 0 s |  |  | ✓ |  |  | cadáver/efecto de muerte, muerte especial |
| Elder Baldur (`Blocker`) | tanque |  |  |  |  |  |  | ✓ | cadáver/efecto de muerte |
| Moss Knight | tanque | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Warrior (`Zombie Shield`) | tanque |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Cap Hit | tanque |  |  |  |  |  |  |  | cadáver/efecto de muerte |
| Shrumal Warrior (`Mushroom Brawler`) | tanque | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque | alert, startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Crystallised Husk (`Zombie Beam Miner`) | tanque |  |  |  |  | ✓ |  | ✓ | cadáver/efecto de muerte |
| Mantis Warrior (`Gate Mantis`) | tanque |  |  |  | bow | ✓ |  |  | cadáver/efecto de muerte |
| Mantis Warrior (`Mantis`) | tanque |  |  |  | bow | ✓ |  |  | cadáver/efecto de muerte |
| Volt Twister (`Electric Mage`) | tanque | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Hive Soldier (`Bee Stinger`) | tanque | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Lesser Mawlek | tanque | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Husk Hive (`Zombie Hive`) | tanque | alert, spot, startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Hopper | tanque | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, muerte especial |
| Grimmkin Master (`Flamebearer Med`) | tanque | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte, explota, suelta algo al morir, muerte especial |
| Winged Fool (`Colosseum_Flying_Sentry`) | tanque |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Sharp Baldur (`Colosseum_Armoured_Roller`) | tanque |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Grimmkin Novice (`Flamebearer Small`) | tanque | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte, explota, suelta algo al morir, muerte especial |
| Husk Guard (`Zombie Guard`) | élite | alert, startle, wake |  |  |  |  |  |  | cadáver/efecto de muerte |
| Great Husk Sentry (`Great Shield Zombie`) | élite |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mantis Traitor (`Mantis Heavy`) | élite |  |  |  |  |  |  |  | cadáver/efecto de muerte |
| Kingsmould (`Royal Gaurd`) | élite | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mawlek (torreta) (`Mawlek Turret`) | élite |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Great Hopper (`Giant Hopper`) | élite | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Hive Guardian (`Big Bee`) | élite |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Stalking Devout (`Slash Spider`) | élite | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Heavy Fool (`Colosseum_Miner`) | élite | startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Eternal Ordeal (`Zote Crew Fat`) | élite |  |  |  |  |  | ✓ |  | cadáver/efecto de muerte, suelta algo al morir, muerte especial |
| Flukemunga (`Fat Fluke`) | élite |  | combate/fase 0.333 s |  |  |  |  |  | cadáver/efecto de muerte |
| Eternal Ordeal (`Zote Crew Tall`) | élite |  |  |  |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte, suelta algo al morir, muerte especial |
| Eternal Ordeal (`Zote Thwomp`) | élite |  |  |  |  |  |  |  | muerte especial |
| Eternal Ordeal (`Zote Crew Normal`) | élite |  |  |  |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte, suelta algo al morir, muerte especial |
| Eternal Ordeal (`Zote Fluke`) | élite |  |  |  |  | ✓ |  |  | muerte especial |
| Eternal Ordeal (`Zote Salubra`) | élite |  |  |  |  | ✓ |  |  | muerte especial |
| Eternal Ordeal (`Zote Turret`) | élite |  |  |  |  |  |  |  | muerte especial |
| Grimmkin Nightmare (`Flamebearer Large`) | élite | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte, explota, suelta algo al morir, muerte especial |
| Colosseum_Worm | élite | alert, startle |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Massive Moss Charger (`Mega Moss Charger`) | minijefe |  | presentación 2 s · bloquea · onda |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Soul Warrior (`Mage Knight`) | minijefe | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Oblobble (`Mega Fat Bee`) | minijefe |  | combate/fase 1 s; combate/fase 0 s; combate/fase 1.667 s · onda | ✓ |  | ✓ |  |  | cadáver/efecto de muerte |
| Pale Lurker | minijefe | alert |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Shell | jefe |  |  |  |  |  |  |  |  |
| Brooding Mawlek (`Mawlek Body`) | jefe | wake | presentación 2.417 s · bloquea · onda |  |  |  |  |  | cadáver/efecto de muerte |
| Hornet (`Hornet Boss`) | jefe | wake |  |  | flourish | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| No Eyes (`Ghost Warrior No Eyes`) | jefe |  |  | ✓ |  | ✓ |  |  | desaparece sin cadáver |
| Gorb (`Ghost Warrior Slug`) | jefe |  |  | ✓ |  | ✓ |  |  | desaparece sin cadáver |
| Gruz Mother (`Giant Fly`) | jefe | wake |  |  |  |  |  |  | cadáver/efecto de muerte |
| False Knight | jefe |  | combate/fase 0.3 s; combate/fase 0.75 s; combate/fase 0.249 s | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, muerte especial |
| Vengefly King (`Giant Buzzer`) | jefe |  | presentación 1.25 s · bloquea · onda; combate/fase 0.5 s · onda; combate/fase 0.5 s · onda |  |  |  |  |  | cadáver/efecto de muerte |
| Hollow Knight (`Hollow Knight Boss`) | jefe |  | combate/fase 2.083 s · bloquea · onda; combate/fase 1.833 s · bloquea · onda; combate/fase 0 s | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, muerte especial |
| Traitor Lord (`Mantis Traitor Lord`) | jefe |  | presentación 1.7 s · bloquea · onda; combate/fase 0.2 s | ✓ |  |  |  |  | cadáver/efecto de muerte |
| The Collector (`Jar Collector`) | jefe |  | presentación 0.75 s; presentación 4.5 s · bloquea · onda | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, suelta algo al morir, muerte especial |
| Dung Defender | jefe | wake | presentación 3.75 s · bloquea · onda; combate/fase 0.25 s; combate/fase 3.75 s · bloquea · onda | ✓ |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Flukemarm (`Fluke Mother`) | jefe |  | presentación 6 s · onda | ✓ |  | ✓ |  |  | cadáver/efecto de muerte |
| Uumuu (`Mega Jellyfish`) | jefe | wake |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Crystal Guardian (`Mega Zombie Beam Miner`) | jefe | wake | presentación 0 s; combate/fase 1.25 s · onda |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Soul Master (`Mage Lord`) | jefe |  | presentación 3.4 s · bloquea · onda |  |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Watcher Knight (`Black Knight`) | jefe |  | presentación 0.75 s; presentación 1.25 s · bloquea · onda |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mantis Lords (`Mantis Lord`) | jefe |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Elder Hu (`Ghost Warrior Hu`) | jefe |  |  | ✓ |  | ✓ |  |  | desaparece sin cadáver |
| Xero (`Ghost Warrior Xero`) | jefe |  | combate/fase 0 s; combate/fase 0.1 s | ✓ |  | ✓ |  |  | desaparece sin cadáver |
| Mantis Lords (`Mantis Lord S1`) | jefe |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Mantis Lords (`Mantis Lord S2`) | jefe |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Soul Master (`Mage Lord Phase2`) | jefe |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe |  |  | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, explota, muerte especial |
| Hive Knight | jefe | wake | combate/fase 2.4 s; presentación 2.25 s · onda | ✓ |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Troupe Master Grimm (`Grimm Boss`) | jefe |  | combate/fase 1.667 s · bloquea · onda | ✓ | bow |  | ✓ | ✓ | cadáver/efecto de muerte, explota, muerte especial |
| Nosk (`Mimic Spider`) | jefe | wake | presentación 3 s · bloquea · onda; presentación 1.75 s · bloquea · onda | ✓ |  | ✓ |  |  | cadáver/efecto de muerte |
| God Tamer (`Lancer`) | jefe |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte, muerte especial |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe |  | presentación 0.333 s; presentación 2.567 s · bloquea · onda | ✓ |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| God Tamer (bestia) (`Lobster`) | jefe | wake |  |  |  |  |  |  | cadáver/efecto de muerte |
| Galien (`Ghost Warrior Galien`) | jefe |  |  | ✓ |  | ✓ |  |  | desaparece sin cadáver |
| Markoth (`Ghost Warrior Markoth`) | jefe |  | combate/fase 0 s; combate/fase 1.5 s | ✓ |  | ✓ |  |  | desaparece sin cadáver |
| Marmu (`Ghost Warrior Marmu`) | jefe |  |  |  |  | ✓ |  |  | desaparece sin cadáver |
| Absolute Radiance | jefe |  | combate/fase 2.183 s; combate/fase 0 s; combate/fase 1.5 s; combate/fase 0 s | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, explota, suelta algo al morir, muerte especial |
| The Radiance (`Radiance`) | jefe |  | combate/fase 2.333 s; combate/fase 0 s; combate/fase 1.5 s | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, muerte especial |
| Pure Vessel (`HK Prime`) | jefe |  | presentación 3.267 s · bloquea · onda | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte |
| White Defender | jefe | wake | presentación 3.75 s · bloquea · onda; combate/fase 0.25 s; combate/fase 3.75 s · bloquea · onda; presentación 3 s · bloquea · onda | ✓ |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Grey Prince Zote (`Grey Prince`) | jefe |  | combate/fase 0 s · bloquea · onda; presentación 0.333 s; combate/fase 1.5 s · onda |  |  |  | ✓ | ✓ | cadáver/efecto de muerte |
| Lost Kin | jefe |  | presentación 0.333 s; presentación 2.567 s · bloquea · onda | ✓ |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Brothers Oro & Mato (`Mato`) | jefe | wake | presentación 2.967 s · bloquea · onda; combate/fase 0.083 s; presentación 2.75 s · bloquea · onda | ✓ | bow |  |  |  | cadáver/efecto de muerte, explota, muerte especial |
| Paintmaster Sheo (`Sheo Boss`) | jefe |  | combate/fase 2.967 s · bloquea · onda | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte |
| Soul Tyrant (`Dream Mage Lord`) | jefe |  | presentación 2.4 s · bloquea · onda |  |  |  | ✓ | ✓ | cadáver/efecto de muerte |
| Great Nailsage Sly (`Sly Boss`) | jefe | wake | combate/fase 2.25 s · bloquea · onda; combate/fase 2.75 s · bloquea · onda; combate/fase 1 s | ✓ | bow | ✓ | ✓ | ✓ | cadáver/efecto de muerte, explota, muerte especial |
| Winged Nosk (`Hornet Nosk`) | jefe |  | combate/fase 0.3 s; combate/fase 0.6 s; combate/fase 0.2 s | ✓ |  |  |  |  | cadáver/efecto de muerte |
| Sisters of Battle (`Mantis Lord S3`) | jefe |  |  |  |  | ✓ |  |  | cadáver/efecto de muerte |
| Brothers Oro & Mato (`Oro`) | jefe | wake | presentación 2.967 s · bloquea · onda; combate/fase 0.083 s; presentación 2.75 s · bloquea · onda | ✓ | bow |  |  |  | cadáver/efecto de muerte, explota, muerte especial |
| Failed Champion (`False Knight Dream`) | jefe |  | combate/fase 0.3 s; combate/fase 0.75 s; combate/fase 0.249 s | ✓ |  |  | ✓ | ✓ | cadáver/efecto de muerte, muerte especial |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe |  |  |  |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Zote (Coliseo) (`Zote Boss`) | jefe |  | combate/fase 4 s · onda |  |  | ✓ | ✓ | ✓ | cadáver/efecto de muerte |
| Brooding Mawlek (`Mawlek`) | jefe | wake |  |  |  |  |  |  | cadáver/efecto de muerte |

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

#### Tabla 2.4. Movimiento y percepción

Detecta: `LineOfSightDetector`/`CheckCanSeeHero` = línea de visión (M); objetos hijos con *Range/Detect/Alert* = zonas de alerta (M, el tamaño no se midió). «Ve detrás»: I por los nombres de las zonas (*Front/Back*); «alrededor» es C.

| Tipo | Rol | Movimiento | Patrulla | Persigue | Gira | Emboscada / dormido | Se entierra | Teletransporte | Detecta | Ve detrás |
|---|---|---|:-:|:-:|:-:|:-:|:-:|:-:|---|---|
| Violent Husk (`Bursting Zombie`) | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Durandoo (`Acid Walker`) | carne de cañón | caminante | ✓ |  | ✓ |  |  |  | zona de alerta: Enemy Range, Wall Range | sí (zona alrededor, C) |
| Slobbering Husk (`Spitting Zombie`) | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Hero Detector | sí (zona alrededor, C) |
| Husk Miner (`Zombie Myla`) | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Attack Range, Evade Range, Floor Detector, Slash Range | sí (zona alrededor, C) |
| Volatile Mosskin (`Mossman_Shaker`) | carne de cañón | caminante | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Mosscreep (`Moss Walker`) | carne de cañón | caminante | ✓ |  | ✓ | ✓ |  |  | zona de alerta: Wake Range | sí (zona alrededor, C) |
| Tiktik (`Climber`) | carne de cañón | trepador |  |  |  |  |  |  |  | — |
| Crawlid (`Crawler`) | carne de cañón | caminante | ✓ |  |  |  |  |  |  | — |
| Garden Zombie | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Attack Range | sí (zona alrededor, C) |
| Glimback (`Crystal Crawler`) | carne de cañón | trepador | ✓ |  |  |  |  |  |  | — |
| Flip Hopper | carne de cañón | caminante | ✓ |  | ✓ |  |  |  | zona de alerta: Hero Range | sí (zona alrededor, C) |
| Gluttonous Husk (`Royal Zombie Fat`) | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Attack Range | sí (zona alrededor, C) |
| Flukeman | carne de cañón | caminante | ✓ | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Husk Sentry (`Ruins Sentry`) | carne de cañón | caminante | ✓ | ✓ | ✓ |  |  |  | zona de alerta: Alert Region, Unalert Region | sí (zona alrededor, C) |
| Husk Miner (`Zombie Miner`) | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Attack Range, Evade Range, Floor Detector, Slash Range | sí (zona alrededor, C) |
| Husk Dandy (`Royal Zombie`) | carne de cañón | caminante | ✓ |  |  |  |  |  | zona de alerta: Attack Range | sí (zona alrededor, C) |
| Cowardly Husk (`Royal Zombie Coward`) | carne de cañón | caminante | ✓ |  | ✓ |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Shardmite (`Mines Crawler`) | carne de cañón | trepador | ✓ |  | ✓ |  |  |  | zona de alerta: Wake Range | sí (zona alrededor, C) |
| Fungified Husk (`Zombie Fungus`) | carne de cañón | caminante | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Ambloom (`Fung Crawler`) | carne de cañón | trepador | ✓ |  |  |  |  |  |  | — |
| Shrumeling (`Mushroom Baby`) | carne de cañón | caminante |  |  |  | ✓ |  |  |  | — |
| Shadow Creeper (`Abyss Crawler`) | carne de cañón | trepador |  |  |  |  |  |  |  | — |
| Corpse Creeper (`Zombie Spider`) | carne de cañón | caminante |  | ✓ | ✓ | ✓ |  |  |  | — |
| Deepling (`Tiny Spider`) | carne de cañón | caminante | ✓ |  |  |  |  |  |  | — |
| Eternal Ordeal (`Zote Balloon`) | carne de cañón | fijo |  |  |  | ✓ |  |  |  | — |
| Eternal Ordeal (`Zote Balloon Ordeal`) | carne de cañón | fijo |  |  |  | ✓ |  |  |  | — |
| Flukeman (mitad) (`Flukeman Bot`) | carne de cañón | caminante |  | ✓ |  |  |  |  |  | — |
| Furious Vengefly (`Angry Buzzer`) | hostigador | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Duranda (`Acid Flyer`) | hostigador | volador |  |  |  |  |  |  |  | — |
| Loodle (`Grass Hopper`) | hostigador | saltador |  |  |  |  |  |  |  | — |
| Fool Eater (`Plant Trap`) | hostigador | enterrado |  |  |  |  |  |  | zona de alerta: Detector | sí (zona alrededor, C) |
| Moss Charger | hostigador | caminante |  |  |  | ✓ | ✓ |  | zona de alerta: Attack Range, Range Grass | sí (zona alrededor, C) |
| Mosskin (`Mossman_Runner`) | hostigador | caminante | ✓ |  | ✓ |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Baldur (`Roller`) | hostigador | caminante |  |  |  | ✓ |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Husk Bully (`Zombie Barger`) | hostigador | caminante | ✓ |  | ✓ |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Husk Hornhead (`Zombie Hornhead`) | hostigador | caminante | ✓ |  | ✓ |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Leaping Husk (`Zombie Leaper`) | hostigador | saltador | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Wandering Husk (`Zombie Runner`) | hostigador | caminante | ✓ |  | ✓ |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Squit (`Mosquito`) | hostigador | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Vengefly (`Buzzer`) | hostigador | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Gruzzer (`Fly`) | hostigador | volador |  |  |  |  |  |  |  | — |
| Aspid Hatchling (`Hatcher Baby`) | hostigador | volador |  | ✓ |  | ✓ |  |  |  | — |
| Entombed Husk (`Grave Zombie`) | hostigador | caminante | ✓ |  | ✓ |  |  |  | línea de visión; zona de alerta: Attack Range | sí (zona alrededor, C) |
| Grub Mimic | hostigador | enterrado |  | ✓ |  |  |  |  |  | — |
| Infected Balloon (`Inflater`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Winged Sentry (`Ruins Flying Sentry`) | hostigador | volador |  | ✓ |  |  |  |  |  | — |
| Shrumal Ogre (`Mushroom Roller`) | hostigador | caminante |  |  | ✓ | ✓ | ✓ |  |  | — |
| Mantis Youth (`Mantis Flyer Child`) | hostigador | volador |  | ✓ |  | ✓ |  |  | zona de alerta: Attack Range | sí (zona alrededor, C) |
| Mossfly (`Moss Flyer`) | hostigador | volador |  | ✓ |  | ✓ |  |  | zona de alerta: Wake Range | sí (zona alrededor, C) |
| Flukefey (`Fluke Fly`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Folly (`Mage Balloon`) | hostigador | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range, Spawn Range | sí (zona alrededor, C) |
| Mistake (`Mage Blob`) | hostigador | volador | ✓ |  |  | ✓ |  |  | zona de alerta: Attack Range, Spawn Range | sí (zona alrededor, C) |
| Fungling (`Fungoon Baby`) | hostigador | volador |  |  |  | ✓ |  |  |  | — |
| Belfly (`Ceiling Dropper`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Blow Fly | hostigador | volador |  |  |  | ✓ |  |  |  | — |
| Carver Hatcher (`Centipede Hatcher`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Attack Range | sí (zona alrededor, C) |
| Little Weaver (`Spider Flyer`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Spawn Range | sí (zona alrededor, C) |
| Mossy Vagabond (`Moss Knight Fat`) | hostigador | caminante |  |  | ✓ |  |  |  | zona de alerta: Alert Range, Attack Range, Bounce Range | sí (zona alrededor, C) |
| Sibling (`Shade Sibling`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Dirtcarver (`Baby Centipede`) | hostigador | enterrado | ✓ | ✓ |  | ✓ | ✓ | ✓ | zona de alerta: Attack Range, Dig Away Range, Wake Range | sí (zona alrededor, C) |
| Hiveling (`Bee Hatchling`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Hero Range | sí (zona alrededor, C) |
| Hiveling | hostigador | volador |  | ✓ |  | ✓ |  |  |  | — |
| Infected Balloon (naranja) (`Parasite Balloon`) | hostigador | volador |  | ✓ |  |  |  |  | zona de alerta: Spawn Range | sí (zona alrededor, C) |
| Wingmould (`White Palace Fly`) | hostigador | volador |  |  |  |  |  |  |  | — |
| Death Loodle (`Colosseum Grass Hopper`) | hostigador | saltador |  |  |  |  |  |  |  | — |
| Armoured Squit (`Colosseum_Armoured_Mosquito`) | hostigador | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Baldur (`Spawn Roller v2`) | hostigador | caminante |  |  |  | ✓ |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Volatile Gruzzer (`Bursting Bouncer`) | a distancia | fijo |  |  |  |  |  |  |  | — |
| Aspid Mother (`Hatcher`) | a distancia | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Aspid Hunter (`Spitter`) | a distancia | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range, Unalert Range | sí (zona alrededor, C) |
| Obble (`Fat Fly`) | a distancia | volador |  |  |  | ✓ |  |  |  | — |
| Gulka (`Plant Turret`) | a distancia | fijo |  |  |  | ✓ |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Mantis Petra (`Mantis Heavy Flyer`) | a distancia | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range, Shoot Range | sí (zona alrededor, C) |
| Soul Twister (`Mage`) | a distancia | volador |  | ✓ |  | ✓ |  | ✓ | zona de alerta: Firing Range, Roam Range | sí (zona alrededor, C) |
| Crystal Hunter (`Crystal Flyer`) | a distancia | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Sporg (`Mushroom Turret`) | a distancia | fijo |  |  |  | ✓ |  |  | zona de alerta: Hero Detect | sí (zona alrededor, C) |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | a distancia | volador |  | ✓ |  |  |  |  |  | — |
| Crystal Crawler (`Crystallised Lazer Bug`) | a distancia | fijo |  |  |  |  |  |  |  | — |
| Fungoon (`Fungus Flyer`) | a distancia | volador |  |  |  | ✓ |  |  |  | — |
| Primal Aspid (`Super Spitter`) | a distancia | volador |  | ✓ |  | ✓ |  |  | línea de visión; zona de alerta: Alert Range, Unalert Range | sí (zona alrededor, C) |
| Deephunter (`Spider Mini`) | a distancia | fijo | ✓ |  | ✓ | ✓ |  |  | zona de alerta: Hero Detect | sí (zona alrededor, C) |
| Eternal Ordeal (`Zoteling`) | a distancia | volador |  | ✓ |  | ✓ |  |  |  | — |
| Volatile Gruzzer (`Bursting Bouncer Recycle Variant`) | a distancia | fijo |  |  |  |  |  |  |  | — |
| Shade (`Hollow Shade`) | a distancia | volador |  | ✓ |  |  |  |  | línea de visión; zona de alerta: Alert Range, Alert Range Lake, Quake Range, Scream Range | sí (zona alrededor, C) |
| Elder Baldur (`Blocker`) | tanque | caminante |  |  |  | ✓ |  |  | zona de alerta: Alert Range, Attack Range, Unalert Range | sí (zona alrededor, C) |
| Moss Knight | tanque | caminante | ✓ |  |  | ✓ |  |  | línea de visión; zona de alerta: Alert Range, Attack Range, Evade Range, Lake Range | sí (zona alrededor, C) |
| Husk Warrior (`Zombie Shield`) | tanque | caminante | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Alert Range, Attack Range | sí (zona alrededor, C) |
| Cap Hit | tanque | caminante |  | ✓ |  |  |  |  |  | — |
| Shrumal Warrior (`Mushroom Brawler`) | tanque | caminante |  | ✓ | ✓ | ✓ |  |  |  | — |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque | caminante | ✓ | ✓ | ✓ |  |  |  | zona de alerta: Alert Region, Unalert Region | sí (zona alrededor, C) |
| Crystallised Husk (`Zombie Beam Miner`) | tanque | caminante | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Alert Range, Beam Range, Beam Range L, Hero Range | sí (zona alrededor, C) |
| Mantis Warrior (`Gate Mantis`) | tanque | caminante |  |  | ✓ |  |  |  | zona de alerta: Above Range, Back Range, Bow Range, Front Range | sí (rango propio detrás) |
| Mantis Warrior (`Mantis`) | tanque | caminante |  |  | ✓ |  |  |  | zona de alerta: Above Range, Back Range, Bow Range, Front Range | sí (rango propio detrás) |
| Volt Twister (`Electric Mage`) | tanque | volador |  |  |  |  |  | ✓ | zona de alerta: Firing Range, Roam Range | sí (zona alrededor, C) |
| Hive Soldier (`Bee Stinger`) | tanque | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range, Unalert Range | sí (zona alrededor, C) |
| Lesser Mawlek | tanque | caminante |  |  |  | ✓ |  |  | zona de alerta: Alert Range, Slash Range | sí (zona alrededor, C) |
| Husk Hive (`Zombie Hive`) | tanque | caminante | ✓ |  |  |  |  |  | zona de alerta: Alert Range, Unalert Range | sí (zona alrededor, C) |
| Hopper | tanque | saltador |  |  | ✓ | ✓ |  |  |  | — |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque | volador |  | ✓ |  | ✓ |  |  |  | — |
| Grimmkin Master (`Flamebearer Med`) | tanque | volador |  | ✓ |  |  |  | ✓ |  | — |
| Winged Fool (`Colosseum_Flying_Sentry`) | tanque | volador |  | ✓ |  |  |  |  |  | — |
| Sharp Baldur (`Colosseum_Armoured_Roller`) | tanque | caminante |  |  |  | ✓ |  |  | línea de visión; zona de alerta: Alert Range | sí (zona alrededor, C) |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque | caminante | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Alert Range, Attack Range | sí (zona alrededor, C) |
| Grimmkin Novice (`Flamebearer Small`) | tanque | volador |  | ✓ |  |  |  | ✓ |  | — |
| Husk Guard (`Zombie Guard`) | élite | caminante | ✓ | ✓ | ✓ | ✓ |  |  | línea de visión; zona de alerta: Alert Range, Attack Range, Overhead Detect | sí (zona alrededor, C) |
| Great Husk Sentry (`Great Shield Zombie`) | élite | caminante | ✓ |  |  |  |  |  | línea de visión; zona de alerta: Alert Range, Attack Range | sí (zona alrededor, C) |
| Mantis Traitor (`Mantis Heavy`) | élite | caminante | ✓ | ✓ | ✓ |  |  |  | zona de alerta: Above Range, Back Range, Front Range, Walk Range | sí (rango propio detrás) |
| Kingsmould (`Royal Gaurd`) | élite | caminante |  | ✓ |  | ✓ |  |  | zona de alerta: Alert Range, Evade Range, Ground Detect, Slash Range | sí (zona alrededor, C) |
| Mawlek (torreta) (`Mawlek Turret`) | élite | fijo |  |  |  |  |  |  | zona de alerta: Hero Detector | sí (zona alrededor, C) |
| Great Hopper (`Giant Hopper`) | élite | saltador |  |  |  |  |  |  | zona de alerta: Alert Range, Unalert Range | sí (zona alrededor, C) |
| Hive Guardian (`Big Bee`) | élite | volador |  | ✓ |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Stalking Devout (`Slash Spider`) | élite | enterrado |  |  | ✓ | ✓ |  |  | zona de alerta: Alert Range, Attack Range, Patrol Range | sí (zona alrededor, C) |
| Heavy Fool (`Colosseum_Miner`) | élite | caminante | ✓ |  |  |  |  |  | zona de alerta: Evade Detector, Floor Detector, Hero Detector, Slash Detector | sí (zona alrededor, C) |
| Eternal Ordeal (`Zote Crew Fat`) | élite | caminante |  |  |  | ✓ |  |  |  | — |
| Flukemunga (`Fat Fluke`) | élite | caminante | ✓ |  | ✓ |  |  |  | zona de alerta: Alert Range, Behind Range, Long Behind Range | sí (rango propio detrás) |
| Eternal Ordeal (`Zote Crew Tall`) | élite | volador |  | ✓ | ✓ | ✓ |  |  |  | — |
| Eternal Ordeal (`Zote Thwomp`) | élite | caminante |  |  |  | ✓ |  |  |  | — |
| Eternal Ordeal (`Zote Crew Normal`) | élite | volador |  | ✓ | ✓ | ✓ |  |  |  | — |
| Eternal Ordeal (`Zote Fluke`) | élite | caminante |  |  |  | ✓ | ✓ |  |  | — |
| Eternal Ordeal (`Zote Salubra`) | élite | caminante |  |  |  | ✓ |  |  |  | — |
| Eternal Ordeal (`Zote Turret`) | élite | fijo |  |  |  | ✓ |  |  |  | — |
| Grimmkin Nightmare (`Flamebearer Large`) | élite | volador |  | ✓ |  |  |  | ✓ |  | — |
| Colosseum_Worm | élite | caminante | ✓ | ✓ | ✓ |  |  |  | zona de alerta: Alert Region | sí (zona alrededor, C) |
| Massive Moss Charger (`Mega Moss Charger`) | minijefe | caminante |  |  |  | ✓ | ✓ |  | zona de alerta: Attack Range, Range Grass, Wake Range | sí (zona alrededor, C) |
| Soul Warrior (`Mage Knight`) | minijefe | caminante |  |  |  | ✓ |  | ✓ | zona de alerta: Alert Range, Dash Range, Dash Range L, Evade Range | sí (zona alrededor, C) |
| Oblobble (`Mega Fat Bee`) | minijefe | caminante |  |  |  | ✓ |  |  |  | — |
| Pale Lurker | minijefe | caminante |  | ✓ | ✓ | ✓ | ✓ | ✓ | zona de alerta: Range, Range L | sí (zona alrededor, C) |
| Shell | jefe | fijo |  | ✓ |  |  |  |  |  | — |
| Brooding Mawlek (`Mawlek Body`) | jefe | caminante | ✓ |  |  | ✓ |  |  | zona de alerta: Alert Range, Attack Range | sí (zona alrededor, C) |
| Hornet (`Hornet Boss`) | jefe | caminante |  | ✓ | ✓ | ✓ |  |  | zona de alerta: A Dash Range, A Sphere Range, Evade Range, Refight Range | sí (zona alrededor, C) |
| No Eyes (`Ghost Warrior No Eyes`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Gorb (`Ghost Warrior Slug`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Gruz Mother (`Giant Fly`) | jefe | volador |  |  | ✓ | ✓ |  |  | zona de alerta: Battle Range | sí (zona alrededor, C) |
| False Knight | jefe | caminante |  |  | ✓ | ✓ |  |  |  | — |
| Vengefly King (`Giant Buzzer`) | jefe | volador |  | ✓ |  |  |  |  |  | — |
| Hollow Knight (`Hollow Knight Boss`) | jefe | volador | ✓ | ✓ | ✓ |  |  | ✓ | zona de alerta: Above Range, DStab Range, Dash Range, Evade Range | sí (zona alrededor, C) |
| Traitor Lord (`Mantis Traitor Lord`) | jefe | volador | ✓ | ✓ | ✓ |  | ✓ |  | zona de alerta: Above Range, Back Range, Front Range, Walk Range | sí (rango propio detrás) |
| The Collector (`Jar Collector`) | jefe | caminante |  |  | ✓ | ✓ |  |  |  | — |
| Dung Defender | jefe | caminante |  |  | ✓ | ✓ | ✓ |  | zona de alerta: Evade Range | sí (zona alrededor, C) |
| Flukemarm (`Fluke Mother`) | jefe | fijo |  |  |  |  |  |  | zona de alerta: Alert Range | sí (zona alrededor, C) |
| Uumuu (`Mega Jellyfish`) | jefe | volador |  | ✓ |  | ✓ |  |  |  | — |
| Crystal Guardian (`Mega Zombie Beam Miner`) | jefe | caminante |  |  |  | ✓ |  |  | zona de alerta: Beam Range, Beam Range L, Hero Range | sí (zona alrededor, C) |
| Soul Master (`Mage Lord`) | jefe | caminante |  | ✓ | ✓ | ✓ |  | ✓ | zona de alerta: Start Range | sí (zona alrededor, C) |
| Watcher Knight (`Black Knight`) | jefe | caminante |  |  | ✓ | ✓ |  |  | zona de alerta: Attack Range, Slash Range | sí (zona alrededor, C) |
| Mantis Lords (`Mantis Lord`) | jefe | volador |  | ✓ | ✓ | ✓ |  |  |  | — |
| Elder Hu (`Ghost Warrior Hu`) | jefe | volador |  | ✓ | ✓ |  |  | ✓ |  | — |
| Xero (`Ghost Warrior Xero`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Mantis Lords (`Mantis Lord S1`) | jefe | volador |  | ✓ | ✓ | ✓ |  |  |  | — |
| Mantis Lords (`Mantis Lord S2`) | jefe | volador |  | ✓ | ✓ | ✓ |  |  |  | — |
| Soul Master (`Mage Lord Phase2`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe | caminante |  |  |  | ✓ |  | ✓ | zona de alerta: Behind Range, Uppercut Range | sí (rango propio detrás) |
| Hive Knight | jefe | caminante |  |  |  | ✓ |  | ✓ |  | — |
| Troupe Master Grimm (`Grimm Boss`) | jefe | caminante |  |  |  | ✓ |  | ✓ | zona de alerta: Behind Range, Uppercut Range | sí (rango propio detrás) |
| Nosk (`Mimic Spider`) | jefe | volador |  | ✓ |  | ✓ |  |  | zona de alerta: Alert Range, Alert Range Encountered | sí (zona alrededor, C) |
| God Tamer (`Lancer`) | jefe | caminante |  |  |  |  |  |  |  | — |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe | caminante |  |  | ✓ | ✓ |  |  | zona de alerta: Dash Range, Dstab Range, Evade Range, Ohead Range | sí (zona alrededor, C) |
| God Tamer (bestia) (`Lobster`) | jefe | caminante |  |  | ✓ | ✓ |  |  |  | — |
| Galien (`Ghost Warrior Galien`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Markoth (`Ghost Warrior Markoth`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Marmu (`Ghost Warrior Marmu`) | jefe | volador |  | ✓ |  |  |  | ✓ |  | — |
| Absolute Radiance | jefe | caminante |  |  |  | ✓ |  | ✓ |  | — |
| The Radiance (`Radiance`) | jefe | caminante |  |  |  | ✓ |  | ✓ |  | — |
| Pure Vessel (`HK Prime`) | jefe | caminante |  |  | ✓ |  |  | ✓ | zona de alerta: Above Range, DStab Range, Dash Range, Evade Range | sí (zona alrededor, C) |
| White Defender | jefe | caminante |  |  | ✓ | ✓ | ✓ |  | zona de alerta: Evade Range | sí (zona alrededor, C) |
| Grey Prince Zote (`Grey Prince`) | jefe | caminante |  |  | ✓ | ✓ |  |  |  | — |
| Lost Kin | jefe | caminante |  |  | ✓ | ✓ |  |  | zona de alerta: Dash Range, Dstab Range, Evade Range, Ohead Range | sí (zona alrededor, C) |
| Brothers Oro & Mato (`Mato`) | jefe | caminante |  | ✓ | ✓ | ✓ |  |  | zona de alerta: Evade Range | sí (zona alrededor, C) |
| Paintmaster Sheo (`Sheo Boss`) | jefe | caminante |  |  |  |  |  |  | zona de alerta: Evade Range | sí (zona alrededor, C) |
| Soul Tyrant (`Dream Mage Lord`) | jefe | caminante |  | ✓ | ✓ | ✓ |  | ✓ | zona de alerta: Start Range | sí (zona alrededor, C) |
| Great Nailsage Sly (`Sly Boss`) | jefe | volador |  | ✓ | ✓ |  |  |  | zona de alerta: Behind Range | sí (rango propio detrás) |
| Winged Nosk (`Hornet Nosk`) | jefe | volador |  | ✓ |  | ✓ |  |  |  | — |
| Sisters of Battle (`Mantis Lord S3`) | jefe | volador |  | ✓ | ✓ | ✓ |  |  |  | — |
| Brothers Oro & Mato (`Oro`) | jefe | caminante |  | ✓ | ✓ | ✓ |  |  | zona de alerta: Evade Range | sí (zona alrededor, C) |
| Failed Champion (`False Knight Dream`) | jefe | caminante |  |  | ✓ | ✓ |  |  |  | — |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe | volador |  | ✓ |  |  |  | ✓ | zona de alerta: Start Range | sí (zona alrededor, C) |
| Zote (Coliseo) (`Zote Boss`) | jefe | volador |  | ✓ | ✓ |  |  |  |  | — |
| Brooding Mawlek (`Mawlek`) | jefe | caminante | ✓ |  |  | ✓ |  |  | zona de alerta: Alert Range, Attack Range | sí (zona alrededor, C) |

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

#### Tabla 2.5. Señales de aviso (cadenas de ataque medidas)

% de los ataques medidos del tipo cuyo aviso incluye cada señal (M). n = ataques medidos.

| Tipo | Rol | n | Cambio de pose | Sonido | Se para | Gira hacia el jugador | Aviso mediano (s) |
|---|---|---:|---:|---:|---:|---:|---:|
| Slobbering Husk (`Spitting Zombie`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 100 % | 0.42 |
| Husk Miner (`Zombie Myla`) | carne de cañón | 1 | 100 % | 0 % | 100 % | 100 % | 0.42 |
| Volatile Mosskin (`Mossman_Shaker`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 0 % | 0.75 |
| Gluttonous Husk (`Royal Zombie Fat`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 100 % | 0.33 |
| Husk Sentry (`Ruins Sentry`) | carne de cañón | 4 | 50 % | 0 % | 75 % | 0 % | 0.35 |
| Husk Miner (`Zombie Miner`) | carne de cañón | 1 | 100 % | 0 % | 100 % | 100 % | 0.42 |
| Husk Dandy (`Royal Zombie`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 100 % | 0.33 |
| Cowardly Husk (`Royal Zombie Coward`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 0 % | 0.33 |
| Shardmite (`Mines Crawler`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 0 % | 0.3 |
| Fungified Husk (`Zombie Fungus`) | carne de cañón | 1 | 100 % | 100 % | 100 % | 0 % | 0.75 |
| Loodle (`Grass Hopper`) | hostigador | 1 | 100 % | 0 % | 0 % | 0 % | 0 |
| Mosskin (`Mossman_Runner`) | hostigador | 1 | 100 % | 100 % | 100 % | 0 % | 0.42 |
| Husk Bully (`Zombie Barger`) | hostigador | 1 | 100 % | 100 % | 100 % | 0 % | 0.4 |
| Husk Hornhead (`Zombie Hornhead`) | hostigador | 1 | 100 % | 100 % | 100 % | 0 % | 0.42 |
| Leaping Husk (`Zombie Leaper`) | hostigador | 1 | 100 % | 100 % | 100 % | 0 % | 0.25 |
| Wandering Husk (`Zombie Runner`) | hostigador | 1 | 100 % | 100 % | 100 % | 0 % | 0.42 |
| Entombed Husk (`Grave Zombie`) | hostigador | 1 | 100 % | 100 % | 100 % | 0 % | 0.4 |
| Shrumal Ogre (`Mushroom Roller`) | hostigador | 1 | 100 % | 100 % | 0 % | 0 % | — |
| Mantis Youth (`Mantis Flyer Child`) | hostigador | 1 | 100 % | 100 % | 0 % | 0 % | 0.58 |
| Dirtcarver (`Baby Centipede`) | hostigador | 3 | 100 % | 67 % | 100 % | 0 % | 0.5 |
| Death Loodle (`Colosseum Grass Hopper`) | hostigador | 1 | 100 % | 0 % | 0 % | 0 % | 0 |
| Aspid Mother (`Hatcher`) | a distancia | 1 | 100 % | 0 % | 100 % | 0 % | 0.34 |
| Aspid Hunter (`Spitter`) | a distancia | 1 | 100 % | 0 % | 0 % | 100 % | 0.75 |
| Obble (`Fat Fly`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | 0.77 |
| Gulka (`Plant Turret`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | 0.25 |
| Mantis Petra (`Mantis Heavy Flyer`) | a distancia | 1 | 100 % | 100 % | 0 % | 0 % | 0.42 |
| Soul Twister (`Mage`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | — |
| Crystal Hunter (`Crystal Flyer`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | 0.33 |
| Sporg (`Mushroom Turret`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | 0.42 |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | a distancia | 2 | 100 % | 100 % | 0 % | 50 % | 0.42 |
| Fungoon (`Fungus Flyer`) | a distancia | 1 | 100 % | 100 % | 0 % | 0 % | 0.39 |
| Primal Aspid (`Super Spitter`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | 0.33 |
| Eternal Ordeal (`Zoteling`) | a distancia | 1 | 100 % | 0 % | 0 % | 0 % | 0.08 |
| Shade (`Hollow Shade`) | a distancia | 1 | 100 % | 0 % | 100 % | 0 % | 0.5 |
| Elder Baldur (`Blocker`) | tanque | 1 | 100 % | 0 % | 0 % | 0 % | 0.2 |
| Moss Knight | tanque | 3 | 67 % | 100 % | 0 % | 0 % | 0.21 |
| Husk Warrior (`Zombie Shield`) | tanque | 2 | 100 % | 0 % | 0 % | 0 % | 0.46 |
| Shrumal Warrior (`Mushroom Brawler`) | tanque | 2 | 100 % | 50 % | 100 % | 0 % | 0.42 |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque | 3 | 100 % | 100 % | 33 % | 33 % | 0.42 |
| Mantis Warrior (`Gate Mantis`) | tanque | 2 | 100 % | 0 % | 100 % | 0 % | 0.46 |
| Mantis Warrior (`Mantis`) | tanque | 2 | 100 % | 0 % | 100 % | 0 % | 0.46 |
| Hive Soldier (`Bee Stinger`) | tanque | 1 | 100 % | 100 % | 0 % | 0 % | 1.25 |
| Lesser Mawlek | tanque | 2 | 100 % | 100 % | 100 % | 50 % | 0.62 |
| Husk Hive (`Zombie Hive`) | tanque | 3 | 100 % | 0 % | 100 % | 0 % | 0.25 |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque | 1 | 100 % | 0 % | 0 % | 0 % | 0.08 |
| Grimmkin Master (`Flamebearer Med`) | tanque | 3 | 100 % | 67 % | 33 % | 0 % | 0.5 |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque | 2 | 100 % | 100 % | 0 % | 0 % | 0.38 |
| Grimmkin Novice (`Flamebearer Small`) | tanque | 3 | 100 % | 67 % | 33 % | 0 % | 0.5 |
| Husk Guard (`Zombie Guard`) | élite | 2 | 100 % | 100 % | 100 % | 0 % | 0.42 |
| Great Husk Sentry (`Great Shield Zombie`) | élite | 2 | 100 % | 100 % | 0 % | 0 % | 0.58 |
| Mantis Traitor (`Mantis Heavy`) | élite | 4 | 100 % | 0 % | 100 % | 25 % | 0.38 |
| Kingsmould (`Royal Gaurd`) | élite | 1 | 100 % | 100 % | 100 % | 100 % | 0.58 |
| Great Hopper (`Giant Hopper`) | élite | 1 | 100 % | 0 % | 100 % | 100 % | 0 |
| Heavy Fool (`Colosseum_Miner`) | élite | 1 | 100 % | 0 % | 100 % | 100 % | 1.08 |
| Eternal Ordeal (`Zote Crew Fat`) | élite | 1 | 100 % | 100 % | 0 % | 0 % | 0.25 |
| Eternal Ordeal (`Zote Crew Tall`) | élite | 2 | 100 % | 50 % | 0 % | 50 % | 0.25 |
| Eternal Ordeal (`Zote Thwomp`) | élite | 1 | 0 % | 100 % | 0 % | 0 % | 0.5 |
| Eternal Ordeal (`Zote Crew Normal`) | élite | 2 | 100 % | 50 % | 0 % | 50 % | 0.25 |
| Eternal Ordeal (`Zote Turret`) | élite | 1 | 100 % | 0 % | 0 % | 0 % | 0.5 |
| Grimmkin Nightmare (`Flamebearer Large`) | élite | 3 | 100 % | 67 % | 33 % | 0 % | 0.5 |
| Colosseum_Worm | élite | 3 | 100 % | 67 % | 33 % | 33 % | 0.53 |
| Soul Warrior (`Mage Knight`) | minijefe | 4 | 100 % | 50 % | 75 % | 50 % | 0.47 |
| Oblobble (`Mega Fat Bee`) | minijefe | 2 | 100 % | 100 % | 0 % | 0 % | 0.59 |
| Pale Lurker | minijefe | 4 | 100 % | 25 % | 0 % | 0 % | 0.17 |
| Brooding Mawlek (`Mawlek Body`) | jefe | 2 | 100 % | 100 % | 0 % | 0 % | 0.81 |
| Hornet (`Hornet Boss`) | jefe | 7 | 71 % | 43 % | 43 % | 57 % | 0.33 |
| No Eyes (`Ghost Warrior No Eyes`) | jefe | 1 | 100 % | 0 % | 0 % | 0 % | 0 |
| Gorb (`Ghost Warrior Slug`) | jefe | 1 | 100 % | 0 % | 0 % | 0 % | 0.58 |
| Gruz Mother (`Giant Fly`) | jefe | 1 | 100 % | 0 % | 0 % | 100 % | 0.75 |
| False Knight | jefe | 8 | 100 % | 0 % | 12 % | 0 % | 0.3 |
| Vengefly King (`Giant Buzzer`) | jefe | 1 | 100 % | 0 % | 100 % | 0 % | 0.4 |
| Hollow Knight (`Hollow Knight Boss`) | jefe | 15 | 80 % | 20 % | 33 % | 40 % | 0.33 |
| Traitor Lord (`Mantis Traitor Lord`) | jefe | 7 | 100 % | 57 % | 71 % | 43 % | 0.31 |
| The Collector (`Jar Collector`) | jefe | 3 | 67 % | 67 % | 67 % | 33 % | 0.25 |
| Dung Defender | jefe | 2 | 100 % | 50 % | 0 % | 100 % | 0.53 |
| Flukemarm (`Fluke Mother`) | jefe | 4 | 0 % | 100 % | 0 % | 0 % | — |
| Uumuu (`Mega Jellyfish`) | jefe | 1 | 100 % | 100 % | 0 % | 0 % | 0.61 |
| Crystal Guardian (`Mega Zombie Beam Miner`) | jefe | 2 | 100 % | 0 % | 0 % | 100 % | 0.25 |
| Soul Master (`Mage Lord`) | jefe | 2 | 100 % | 100 % | 0 % | 50 % | 0.56 |
| Watcher Knight (`Black Knight`) | jefe | 3 | 100 % | 100 % | 67 % | 33 % | 0.49 |
| Mantis Lords (`Mantis Lord`) | jefe | 3 | 100 % | 0 % | 0 % | 0 % | 0.42 |
| Elder Hu (`Ghost Warrior Hu`) | jefe | 1 | 0 % | 100 % | 0 % | 0 % | 0.55 |
| Xero (`Ghost Warrior Xero`) | jefe | 4 | 0 % | 100 % | 100 % | 0 % | 0.6 |
| Mantis Lords (`Mantis Lord S1`) | jefe | 3 | 100 % | 0 % | 0 % | 0 % | 0.42 |
| Mantis Lords (`Mantis Lord S2`) | jefe | 3 | 100 % | 0 % | 0 % | 0 % | 0.42 |
| Soul Master (`Mage Lord Phase2`) | jefe | 1 | 100 % | 100 % | 0 % | 100 % | 0.7 |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe | 7 | 100 % | 71 % | 29 % | 43 % | 0.4 |
| Hive Knight | jefe | 5 | 60 % | 40 % | 40 % | 60 % | 0.6 |
| Troupe Master Grimm (`Grimm Boss`) | jefe | 7 | 100 % | 100 % | 29 % | 43 % | 0.45 |
| Nosk (`Mimic Spider`) | jefe | 5 | 60 % | 60 % | 60 % | 40 % | 0.4 |
| God Tamer (`Lancer`) | jefe | 2 | 50 % | 100 % | 0 % | 50 % | 0.12 |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe | 8 | 75 % | 25 % | 75 % | 38 % | 0.4 |
| God Tamer (bestia) (`Lobster`) | jefe | 2 | 100 % | 100 % | 100 % | 50 % | 0.8 |
| Marmu (`Ghost Warrior Marmu`) | jefe | 1 | 100 % | 0 % | 0 % | 100 % | 0.75 |
| Absolute Radiance | jefe | 15 | 93 % | 7 % | 13 % | 0 % | 0.33 |
| The Radiance (`Radiance`) | jefe | 16 | 88 % | 12 % | 6 % | 0 % | 0.33 |
| Pure Vessel (`HK Prime`) | jefe | 10 | 80 % | 50 % | 50 % | 60 % | 0.27 |
| White Defender | jefe | 4 | 100 % | 75 % | 0 % | 50 % | 0.43 |
| Grey Prince Zote (`Grey Prince`) | jefe | 5 | 100 % | 40 % | 100 % | 80 % | 0.25 |
| Lost Kin | jefe | 8 | 75 % | 25 % | 75 % | 38 % | 0.33 |
| Brothers Oro & Mato (`Mato`) | jefe | 8 | 88 % | 38 % | 88 % | 50 % | 0.4 |
| Paintmaster Sheo (`Sheo Boss`) | jefe | 9 | 89 % | 44 % | 89 % | 67 % | 0.3 |
| Soul Tyrant (`Dream Mage Lord`) | jefe | 2 | 100 % | 100 % | 0 % | 50 % | 0.41 |
| Great Nailsage Sly (`Sly Boss`) | jefe | 8 | 88 % | 38 % | 50 % | 62 % | 0.29 |
| Winged Nosk (`Hornet Nosk`) | jefe | 3 | 100 % | 100 % | 33 % | 0 % | 0.3 |
| Sisters of Battle (`Mantis Lord S3`) | jefe | 3 | 100 % | 0 % | 0 % | 0 % | 0.42 |
| Brothers Oro & Mato (`Oro`) | jefe | 8 | 88 % | 38 % | 88 % | 50 % | 0.4 |
| Failed Champion (`False Knight Dream`) | jefe | 7 | 100 % | 0 % | 14 % | 0 % | 0.3 |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe | 1 | 100 % | 100 % | 0 % | 100 % | 0.3 |
| Zote (Coliseo) (`Zote Boss`) | jefe | 2 | 100 % | 50 % | 0 % | 50 % | 0.25 |
| Brooding Mawlek (`Mawlek`) | jefe | 2 | 100 % | 100 % | 0 % | 0 % | 0.81 |
| Gorgeous Husk | fauna / no hostil | 1 | 100 % | 100 % | 100 % | 100 % | 0.33 |
| Blobble | otro (objeto, maniquí, parte de jefe) | 1 | 100 % | 0 % | 0 % | 0 % | 0.77 |

### 2.6 Resumen: cada enemigo frente a cada comportamiento

Esta matriz muestra de un vistazo **qué combinaciones existen**. Una columna casi vacía es un comportamiento raro; una fila llena, un enemigo muy completo.

#### Tabla 2.6. Resumen: cada enemigo frente a cada comportamiento

CaC cuerpo a cuerpo · Emb embestida · Sal salto/pisotón · Pro proyectil · Áre área/onda · Inv invocación · Exp explosión · Con daño por contacto · Esc escudo/guardia · Cap caparazón · InvF invulnerable en fases · Ctr contraataque · Esq esquiva/huida · Sob sobresalto · Rug rugido · Enf enfado/fase · Bur burla · Atu aturdimiento · Pat patrulla · Per persigue · Emb. emboscada · Ent se entierra · Tel teletransporte · Azar/Dist/Pos = elige ataque al azar / por distancia / por posición.

| Tipo | Rol | CaC | Emb | Sal | Pro | Áre | Inv | Exp | Con | Esc | Cap | InvF | Ctr | Esq | Sob | Rug | Enf | Bur | Atu | Pat | Per | Emb. | Ent | Tel | Azar | Dist | Pos |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Violent Husk (`Bursting Zombie`) | carne de cañón |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Durandoo (`Acid Walker`) | carne de cañón |  |  |  |  |  |  |  | ● | ● | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Slobbering Husk (`Spitting Zombie`) | carne de cañón | ● |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Husk Miner (`Zombie Myla`) | carne de cañón | ● |  |  | ● |  |  |  | ● |  |  |  |  | ● | ● |  |  |  |  | ● |  |  |  |  | ● | ● | ● |
| Volatile Mosskin (`Mossman_Shaker`) | carne de cañón | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Mosscreep (`Moss Walker`) | carne de cañón |  |  |  |  |  |  |  |  |  |  | ● | ● |  | ● |  |  |  |  | ● |  | ● |  |  |  |  |  |
| Tiktik (`Climber`) | carne de cañón |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Crawlid (`Crawler`) | carne de cañón |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Garden Zombie | carne de cañón | ● |  |  | ● |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Glimback (`Crystal Crawler`) | carne de cañón |  |  |  |  |  |  |  | ● |  | ● | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Flip Hopper | carne de cañón |  |  | ● |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Gluttonous Husk (`Royal Zombie Fat`) | carne de cañón | ● | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Flukeman | carne de cañón |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  | ● | ● |  |  |  |  |  |  |
| Husk Sentry (`Ruins Sentry`) | carne de cañón | ● | ● |  |  |  | ● |  | ● |  |  |  |  | ● | ● |  |  |  |  | ● | ● |  |  |  | ● | ● | ● |
| Husk Miner (`Zombie Miner`) | carne de cañón | ● |  |  | ● |  |  |  | ● |  |  |  |  | ● | ● |  |  |  |  | ● |  |  |  |  | ● | ● | ● |
| Husk Dandy (`Royal Zombie`) | carne de cañón | ● | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Cowardly Husk (`Royal Zombie Coward`) | carne de cañón |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Shardmite (`Mines Crawler`) | carne de cañón | ● |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Fungified Husk (`Zombie Fungus`) | carne de cañón | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Ambloom (`Fung Crawler`) | carne de cañón |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Shrumeling (`Mushroom Baby`) | carne de cañón |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |
| Shadow Creeper (`Abyss Crawler`) | carne de cañón |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Corpse Creeper (`Zombie Spider`) | carne de cañón |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Deepling (`Tiny Spider`) | carne de cañón |  |  |  |  |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Eternal Ordeal (`Zote Balloon`) | carne de cañón |  |  |  |  |  | ● | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Eternal Ordeal (`Zote Balloon Ordeal`) | carne de cañón |  |  |  |  |  | ● | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Flukeman (mitad) (`Flukeman Bot`) | carne de cañón |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Furious Vengefly (`Angry Buzzer`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Duranda (`Acid Flyer`) | hostigador |  |  |  |  |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Loodle (`Grass Hopper`) | hostigador |  |  | ● |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Fool Eater (`Plant Trap`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Moss Charger | hostigador |  | ● |  |  | ● |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  | ● | ● |  | ● | ● | ● |
| Mosskin (`Mossman_Runner`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Baldur (`Roller`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Husk Bully (`Zombie Barger`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Husk Hornhead (`Zombie Hornhead`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Leaping Husk (`Zombie Leaper`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Wandering Husk (`Zombie Runner`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Squit (`Mosquito`) | hostigador | ● | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Vengefly (`Buzzer`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Gruzzer (`Fly`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Aspid Hatchling (`Hatcher Baby`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Entombed Husk (`Grave Zombie`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Grub Mimic | hostigador |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  | ● |  |  |
| Infected Balloon (`Inflater`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Winged Sentry (`Ruins Flying Sentry`) | hostigador | ● |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Shrumal Ogre (`Mushroom Roller`) | hostigador |  | ● | ● | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  | ● |  | ● |
| Mantis Youth (`Mantis Flyer Child`) | hostigador | ● |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Mossfly (`Moss Flyer`) | hostigador |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Flukefey (`Fluke Fly`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Folly (`Mage Balloon`) | hostigador |  |  |  |  |  | ● |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  | ● |  |
| Mistake (`Mage Blob`) | hostigador |  | ● |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  | ● |  |  |  | ● |  |
| Fungling (`Fungoon Baby`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |
| Belfly (`Ceiling Dropper`) | hostigador |  |  | ● |  |  |  | ● | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  | ● | ● |  |
| Blow Fly | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Carver Hatcher (`Centipede Hatcher`) | hostigador |  |  |  |  |  | ● |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  | ● | ● |  |
| Little Weaver (`Spider Flyer`) | hostigador |  |  |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  | ● |  |
| Mossy Vagabond (`Moss Knight Fat`) | hostigador |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | ● | ● |  |
| Sibling (`Shade Sibling`) | hostigador |  |  |  |  |  |  | ● | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  |  | ● | ● |  |
| Dirtcarver (`Baby Centipede`) | hostigador | ● |  | ● |  |  |  |  | ● |  |  | ● |  | ● |  |  |  |  |  | ● | ● | ● | ● | ● | ● | ● | ● |
| Hiveling (`Bee Hatchling`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Hiveling | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Infected Balloon (naranja) (`Parasite Balloon`) | hostigador |  |  |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  | ● |  |
| Wingmould (`White Palace Fly`) | hostigador |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Death Loodle (`Colosseum Grass Hopper`) | hostigador |  |  | ● |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Armoured Squit (`Colosseum_Armoured_Mosquito`) | hostigador | ● | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Baldur (`Spawn Roller v2`) | hostigador |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Volatile Gruzzer (`Bursting Bouncer`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Aspid Mother (`Hatcher`) | a distancia |  |  |  | ● |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Aspid Hunter (`Spitter`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Obble (`Fat Fly`) | a distancia | ● |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Gulka (`Plant Turret`) | a distancia |  |  |  | ● |  |  |  |  |  |  | ● |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |
| Mantis Petra (`Mantis Heavy Flyer`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Soul Twister (`Mage`) | a distancia | ● |  |  | ● |  | ● |  | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● | ● |  | ● |  |  |  |
| Crystal Hunter (`Crystal Flyer`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Sporg (`Mushroom Turret`) | a distancia | ● |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |
| Lance Sentry (`Ruins Flying Sentry Javelin`) | a distancia |  | ● |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  | ● | ● |  |
| Crystal Crawler (`Crystallised Lazer Bug`) | a distancia |  |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Fungoon (`Fungus Flyer`) | a distancia | ● |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |
| Primal Aspid (`Super Spitter`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  | ● |  |  |  | ● | ● |  |  |  |  |  |
| Deephunter (`Spider Mini`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  | ● |  |  |  |  |  | ● |  | ● |  |  | ● | ● | ● |
| Eternal Ordeal (`Zoteling`) | a distancia |  |  | ● | ● |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Volatile Gruzzer (`Bursting Bouncer Recycle Variant`) | a distancia |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Shade (`Hollow Shade`) | a distancia | ● | ● | ● | ● | ● |  |  | ● |  |  |  |  | ● | ● | ● |  |  |  |  | ● |  |  |  | ● | ● |  |
| Elder Baldur (`Blocker`) | tanque |  | ● |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Moss Knight | tanque | ● | ● |  | ● |  |  |  | ● | ● |  | ● | ● | ● | ● |  |  |  |  | ● |  | ● |  |  | ● | ● | ● |
| Husk Warrior (`Zombie Shield`) | tanque | ● | ● |  |  |  |  |  | ● | ● |  | ● | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Cap Hit | tanque |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Shrumal Warrior (`Mushroom Brawler`) | tanque | ● |  |  | ● |  |  |  | ● |  | ● | ● |  |  | ● |  |  |  |  |  | ● | ● |  |  | ● | ● |  |
| Heavy Sentry (`Ruins Sentry Fat`) | tanque | ● | ● | ● |  |  | ● |  | ● |  |  |  |  | ● | ● |  |  |  |  | ● | ● |  |  |  | ● | ● | ● |
| Crystallised Husk (`Zombie Beam Miner`) | tanque | ● |  |  |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Mantis Warrior (`Gate Mantis`) | tanque | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● | ● | ● |
| Mantis Warrior (`Mantis`) | tanque | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● | ● | ● |
| Volt Twister (`Electric Mage`) | tanque |  |  |  |  |  | ● |  | ● |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  | ● |  |  |  |
| Hive Soldier (`Bee Stinger`) | tanque |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |
| Lesser Mawlek | tanque | ● |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  | ● |  |
| Husk Hive (`Zombie Hive`) | tanque |  |  | ● |  |  | ● |  | ● |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  |  | ● | ● |  |
| Hopper | tanque |  |  | ● |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  |  |
| Eternal Ordeal (`Ordeal Zoteling`) | tanque |  |  | ● | ● |  | ● |  | ● |  |  | ● |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Grimmkin Master (`Flamebearer Med`) | tanque | ● | ● |  | ● | ● | ● | ● | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  | ● | ● |  |  |
| Winged Fool (`Colosseum_Flying_Sentry`) | tanque | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Sharp Baldur (`Colosseum_Armoured_Roller`) | tanque |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Shielded Fool (`Colosseum_Shield_Zombie`) | tanque | ● | ● |  |  |  |  |  | ● | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |
| Grimmkin Novice (`Flamebearer Small`) | tanque | ● | ● |  | ● | ● | ● | ● | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  | ● | ● |  |  |
| Husk Guard (`Zombie Guard`) | élite | ● |  | ● |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  | ● | ● | ● |  |  | ● | ● | ● |
| Great Husk Sentry (`Great Shield Zombie`) | élite | ● |  |  |  |  |  |  | ● | ● |  |  | ● |  |  |  |  |  |  | ● |  |  |  |  | ● | ● |  |
| Mantis Traitor (`Mantis Heavy`) | élite | ● |  | ● |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  | ● | ● | ● |
| Kingsmould (`Royal Gaurd`) | élite | ● | ● |  | ● |  |  |  | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● | ● |  |  |  |  |  |
| Mawlek (torreta) (`Mawlek Turret`) | élite |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Great Hopper (`Giant Hopper`) | élite |  |  | ● |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | ● | ● |  |
| Hive Guardian (`Big Bee`) | élite | ● | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Stalking Devout (`Slash Spider`) | élite | ● |  |  |  |  |  |  | ● | ● |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  | ● | ● | ● |
| Heavy Fool (`Colosseum_Miner`) | élite | ● |  |  | ● |  |  |  | ● |  |  |  |  | ● | ● |  |  |  |  | ● |  |  |  |  | ● | ● | ● |
| Eternal Ordeal (`Zote Crew Fat`) | élite |  |  | ● |  | ● | ● |  | ● |  |  | ● |  |  |  |  |  |  | ● |  |  | ● |  |  | ● |  |  |
| Flukemunga (`Fat Fluke`) | élite |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |
| Eternal Ordeal (`Zote Crew Tall`) | élite | ● |  | ● |  |  | ● |  | ● |  |  | ● |  |  |  |  |  |  | ● |  | ● | ● |  |  | ● |  |  |
| Eternal Ordeal (`Zote Thwomp`) | élite |  |  | ● |  | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  | ● |  |  |
| Eternal Ordeal (`Zote Crew Normal`) | élite | ● |  | ● |  |  | ● |  | ● |  |  | ● |  |  |  |  |  |  | ● |  | ● | ● |  |  | ● |  |  |
| Eternal Ordeal (`Zote Fluke`) | élite |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |
| Eternal Ordeal (`Zote Salubra`) | élite |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Eternal Ordeal (`Zote Turret`) | élite |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |
| Grimmkin Nightmare (`Flamebearer Large`) | élite | ● | ● |  | ● | ● | ● | ● | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  | ● | ● |  |  |
| Colosseum_Worm | élite | ● | ● | ● |  |  |  |  | ● |  |  |  |  | ● | ● |  |  |  |  | ● | ● |  |  |  | ● |  | ● |
| Massive Moss Charger (`Mega Moss Charger`) | minijefe |  | ● | ● |  |  |  |  | ● |  |  | ● |  |  |  | ● |  |  |  |  |  | ● | ● |  | ● | ● |  |
| Soul Warrior (`Mage Knight`) | minijefe | ● | ● | ● | ● |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  | ● |  | ● | ● | ● | ● |
| Oblobble (`Mega Fat Bee`) | minijefe | ● |  |  | ● |  |  |  | ● |  |  |  |  |  |  | ● | ● |  |  |  |  | ● |  |  | ● |  |  |
| Pale Lurker | minijefe | ● |  | ● | ● | ● |  |  | ● |  |  |  |  | ● | ● |  |  |  |  |  | ● | ● | ● | ● | ● | ● | ● |
| Shell | jefe |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |
| Brooding Mawlek (`Mawlek Body`) | jefe | ● |  | ● | ● |  |  |  | ● |  |  |  |  |  | ● | ● |  |  |  | ● |  | ● |  |  | ● | ● |  |
| Hornet (`Hornet Boss`) | jefe |  | ● | ● | ● |  |  |  | ● |  |  | ● | ● | ● | ● |  |  | ● | ● |  | ● | ● |  |  | ● | ● | ● |
| No Eyes (`Ghost Warrior No Eyes`) | jefe | ● |  |  | ● |  | ● |  | ● |  |  |  |  | ● |  |  | ● |  |  |  | ● |  |  | ● |  |  |  |
| Gorb (`Ghost Warrior Slug`) | jefe | ● |  |  | ● |  |  |  | ● |  |  |  |  | ● |  |  | ● |  |  |  | ● |  |  | ● |  |  |  |
| Gruz Mother (`Giant Fly`) | jefe |  | ● | ● |  |  |  |  | ● |  |  | ● |  |  | ● |  |  |  |  |  |  | ● |  |  | ● | ● |  |
| False Knight | jefe | ● |  | ● | ● |  |  |  | ● |  |  | ● |  | ● |  | ● | ● |  | ● |  |  | ● |  |  | ● | ● | ● |
| Vengefly King (`Giant Buzzer`) | jefe |  |  |  | ● |  | ● |  | ● |  |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  | ● |  | ● |
| Hollow Knight (`Hollow Knight Boss`) | jefe | ● | ● | ● | ● | ● |  |  | ● | ● |  |  | ● | ● |  | ● | ● |  | ● | ● | ● |  |  | ● | ● | ● | ● |
| Traitor Lord (`Mantis Traitor Lord`) | jefe | ● |  | ● | ● | ● |  |  | ● |  |  |  |  |  |  | ● | ● |  |  | ● | ● |  | ● |  | ● | ● | ● |
| The Collector (`Jar Collector`) | jefe |  | ● | ● | ● |  | ● |  | ● |  |  | ● | ● |  |  | ● | ● |  | ● |  |  | ● |  |  | ● |  |  |
| Dung Defender | jefe |  | ● | ● | ● |  |  |  | ● |  |  | ● | ● | ● | ● | ● | ● |  | ● |  |  | ● | ● |  | ● | ● |  |
| Flukemarm (`Fluke Mother`) | jefe |  |  |  | ● |  | ● |  | ● |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |
| Uumuu (`Mega Jellyfish`) | jefe | ● |  |  |  | ● |  |  | ● |  |  | ● |  |  | ● |  |  |  |  |  | ● | ● |  |  | ● |  |  |
| Crystal Guardian (`Mega Zombie Beam Miner`) | jefe |  |  | ● | ● | ● |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  | ● | ● |  |
| Soul Master (`Mage Lord`) | jefe |  | ● | ● | ● |  | ● |  |  |  |  | ● | ● | ● |  | ● |  |  | ● |  | ● | ● |  | ● | ● | ● |  |
| Watcher Knight (`Black Knight`) | jefe | ● | ● | ● | ● |  |  |  |  |  |  | ● |  |  |  | ● |  |  |  |  |  | ● |  |  | ● | ● | ● |
| Mantis Lords (`Mantis Lord`) | jefe | ● | ● |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  | ● |  |  |
| Elder Hu (`Ghost Warrior Hu`) | jefe | ● |  |  |  |  |  |  | ● |  |  |  |  | ● |  |  | ● |  |  |  | ● |  |  | ● | ● |  |  |
| Xero (`Ghost Warrior Xero`) | jefe | ● |  |  | ● |  | ● |  | ● |  |  |  |  | ● |  | ● | ● |  |  |  | ● |  |  | ● | ● |  |  |
| Mantis Lords (`Mantis Lord S1`) | jefe | ● | ● |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  | ● |  |  |
| Mantis Lords (`Mantis Lord S2`) | jefe | ● | ● |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  | ● |  |  |
| Soul Master (`Mage Lord Phase2`) | jefe |  |  | ● | ● |  | ● |  |  |  |  | ● |  | ● |  |  |  |  |  |  | ● |  |  | ● | ● | ● |  |
| Nightmare King Grimm (`Nightmare Grimm Boss`) | jefe | ● | ● |  | ● | ● | ● | ● |  |  |  | ● | ● | ● |  |  | ● |  | ● |  |  | ● |  | ● | ● | ● |  |
| Hive Knight | jefe | ● | ● | ● |  |  |  |  | ● |  |  |  | ● | ● | ● | ● | ● |  | ● |  |  | ● |  | ● | ● |  | ● |
| Troupe Master Grimm (`Grimm Boss`) | jefe | ● | ● |  | ● | ● | ● | ● |  |  |  | ● | ● | ● |  | ● | ● | ● | ● |  |  | ● |  | ● | ● | ● |  |
| Nosk (`Mimic Spider`) | jefe |  | ● | ● | ● | ● |  |  | ● |  |  |  | ● |  | ● | ● | ● |  |  |  | ● | ● |  |  | ● | ● |  |
| God Tamer (`Lancer`) | jefe | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Broken Vessel / Lost Kin (`Infected Knight`) | jefe | ● | ● | ● |  |  | ● |  |  |  |  |  | ● | ● |  | ● | ● |  | ● |  |  | ● |  |  | ● | ● | ● |
| God Tamer (bestia) (`Lobster`) | jefe |  | ● |  | ● |  |  |  | ● |  |  | ● |  | ● | ● |  |  |  |  |  |  | ● |  |  | ● | ● | ● |
| Galien (`Ghost Warrior Galien`) | jefe | ● |  |  |  |  | ● |  | ● |  |  |  |  | ● |  |  | ● |  |  |  | ● |  |  | ● |  |  |  |
| Markoth (`Ghost Warrior Markoth`) | jefe | ● |  |  | ● |  | ● |  | ● |  |  |  |  | ● |  | ● | ● |  |  |  | ● |  |  | ● | ● |  |  |
| Marmu (`Ghost Warrior Marmu`) | jefe |  | ● |  | ● |  |  |  | ● |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  | ● |  |  |  |
| Absolute Radiance | jefe | ● |  |  | ● | ● | ● | ● |  |  |  |  |  | ● |  | ● | ● |  | ● |  |  | ● |  | ● | ● | ● |  |
| The Radiance (`Radiance`) | jefe | ● |  |  | ● | ● | ● |  |  |  |  |  |  | ● |  | ● | ● |  | ● |  |  | ● |  | ● | ● | ● |  |
| Pure Vessel (`HK Prime`) | jefe | ● | ● | ● | ● | ● |  |  | ● | ● |  |  | ● | ● |  | ● | ● |  | ● |  |  |  |  | ● | ● | ● | ● |
| White Defender | jefe |  | ● | ● | ● | ● |  |  | ● |  |  | ● |  | ● | ● | ● | ● |  | ● |  |  | ● | ● |  | ● | ● | ● |
| Grey Prince Zote (`Grey Prince`) | jefe | ● | ● | ● | ● | ● |  |  |  |  |  |  | ● |  |  | ● |  |  | ● |  |  | ● |  |  | ● |  | ● |
| Lost Kin | jefe | ● | ● | ● |  |  | ● |  |  |  |  | ● | ● | ● |  | ● | ● |  | ● |  |  | ● |  |  | ● | ● | ● |
| Brothers Oro & Mato (`Mato`) | jefe | ● | ● | ● |  |  | ● | ● |  | ● |  | ● |  | ● | ● | ● | ● | ● |  |  | ● | ● |  |  | ● | ● | ● |
| Paintmaster Sheo (`Sheo Boss`) | jefe | ● | ● | ● | ● |  |  |  | ● |  |  |  | ● | ● |  | ● | ● |  | ● |  |  |  |  |  | ● | ● | ● |
| Soul Tyrant (`Dream Mage Lord`) | jefe |  | ● | ● | ● |  | ● |  |  |  |  | ● | ● | ● |  | ● |  |  | ● |  | ● | ● |  | ● | ● | ● |  |
| Great Nailsage Sly (`Sly Boss`) | jefe | ● | ● | ● | ● |  | ● | ● | ● |  |  | ● | ● | ● | ● | ● | ● | ● | ● |  | ● |  |  |  | ● | ● | ● |
| Winged Nosk (`Hornet Nosk`) | jefe |  |  |  | ● | ● | ● |  | ● |  |  |  |  |  |  | ● | ● |  |  |  | ● | ● |  |  | ● |  | ● |
| Sisters of Battle (`Mantis Lord S3`) | jefe | ● | ● |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  | ● |  |  |
| Brothers Oro & Mato (`Oro`) | jefe | ● | ● | ● |  |  | ● | ● | ● | ● |  | ● |  | ● | ● | ● | ● | ● |  |  | ● | ● |  |  | ● | ● | ● |
| Failed Champion (`False Knight Dream`) | jefe | ● |  | ● | ● |  |  |  | ● |  |  | ● |  |  |  | ● | ● |  | ● |  |  | ● |  |  | ● | ● | ● |
| Soul Tyrant (`Dream Mage Lord Phase2`) | jefe |  |  | ● | ● |  | ● |  |  |  |  | ● | ● | ● |  |  |  |  | ● |  | ● |  |  | ● | ● | ● |  |
| Zote (Coliseo) (`Zote Boss`) | jefe | ● |  | ● |  |  |  |  | ● |  |  |  |  |  |  | ● |  |  | ● |  | ● |  |  |  | ● |  |  |
| Brooding Mawlek (`Mawlek`) | jefe | ● |  | ● | ● |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  | ● |  | ● |  |  | ● | ● |  |

#### Tabla 2.7. Cuántos enemigos de cada rol tienen cada comportamiento

| Comportamiento | carne de cañón | hostigador | a distancia | tanque | élite | minijefe | jefe | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CaC | 10/27 | 5/40 | 5/17 | 12/20 | 11/19 | 3/4 | 33/50 | 79 |
| Emb | 4/27 | 13/40 | 2/17 | 8/20 | 5/19 | 2/4 | 27/50 | 61 |
| Sal | 2/27 | 7/40 | 2/17 | 4/20 | 8/19 | 3/4 | 28/50 | 54 |
| Pro | 5/27 | 1/40 | 16/17 | 7/20 | 5/19 | 3/4 | 38/50 | 75 |
| Áre | 1/27 | 2/40 | 2/17 | 3/20 | 3/19 | 1/4 | 13/50 | 25 |
| Inv | 4/27 | 5/40 | 2/17 | 6/20 | 5/19 | 0/4 | 21/50 | 43 |
| Exp | 3/27 | 2/40 | 0/17 | 2/20 | 1/19 | 0/4 | 6/50 | 14 |
| Con | 22/27 | 37/40 | 16/17 | 18/20 | 17/19 | 3/4 | 34/50 | 147 |
| Esc | 1/27 | 0/40 | 0/17 | 3/20 | 2/19 | 0/4 | 4/50 | 10 |
| Cap | 2/27 | 1/40 | 0/17 | 1/20 | 0/19 | 0/4 | 0/50 | 4 |
| InvF | 4/27 | 2/40 | 2/17 | 5/20 | 3/19 | 1/4 | 20/50 | 37 |
| Ctr | 1/27 | 0/40 | 0/17 | 2/20 | 1/19 | 0/4 | 17/50 | 21 |
| Esq | 3/27 | 2/40 | 3/17 | 6/20 | 4/19 | 2/4 | 29/50 | 49 |
| Sob | 6/27 | 15/40 | 10/17 | 10/20 | 7/19 | 2/4 | 14/50 | 64 |
| Rug | 0/27 | 1/40 | 1/17 | 0/20 | 1/19 | 2/4 | 31/50 | 36 |
| Enf | 0/27 | 0/40 | 1/17 | 0/20 | 0/19 | 1/4 | 28/50 | 30 |
| Bur | 0/27 | 0/40 | 0/17 | 2/20 | 0/19 | 0/4 | 5/50 | 7 |
| Atu | 0/27 | 0/40 | 0/17 | 0/20 | 3/19 | 0/4 | 22/50 | 25 |
| Pat | 20/27 | 8/40 | 1/17 | 6/20 | 6/19 | 0/4 | 4/50 | 45 |
| Per | 4/27 | 20/40 | 9/17 | 8/20 | 8/19 | 1/4 | 27/50 | 77 |
| Emb. | 5/27 | 12/40 | 8/17 | 7/20 | 10/19 | 4/4 | 31/50 | 77 |
| Ent | 0/27 | 3/40 | 0/17 | 0/20 | 1/19 | 2/4 | 3/50 | 9 |
| Tel | 0/27 | 1/40 | 1/17 | 3/20 | 1/19 | 2/4 | 18/50 | 26 |
| Azar | 3/27 | 8/40 | 3/17 | 8/20 | 12/19 | 4/4 | 43/50 | 81 |
| Dist | 3/27 | 10/40 | 3/17 | 7/20 | 6/19 | 3/4 | 29/50 | 61 |
| Pos | 3/27 | 3/40 | 1/17 | 4/20 | 5/19 | 2/4 | 19/50 | 37 |

#### Tabla 2.8. Combinaciones en enemigos que no son jefes (normales y pesados, 123 tipos)

Número de enemigos que no son jefe ni minijefe y combinan dos comportamientos (M/I). 0 = combinación que HK no usa fuera de los jefes.

| | CaC | Emb | Sal | Pro | Áre | Inv | Exp | Con | Esc | Cap | InvF | Ctr | Esq | Sob | Rug | Enf | Bur | Atu |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **CaC** | · | 16 | 8 | 18 | 5 | 10 | 3 | 42 | 5 | 1 | 7 | 3 | 15 | 23 | 1 | 0 | 2 | 2 |
| **Emb** | 16 | · | 4 | 9 | 5 | 6 | 3 | 31 | 3 | 0 | 4 | 2 | 10 | 12 | 2 | 0 | 0 | 0 |
| **Sal** | 8 | 4 | · | 4 | 4 | 7 | 1 | 20 | 0 | 0 | 6 | 0 | 4 | 9 | 2 | 0 | 0 | 3 |
| **Pro** | 18 | 9 | 4 | · | 4 | 7 | 3 | 30 | 1 | 1 | 7 | 1 | 11 | 20 | 1 | 1 | 0 | 0 |
| **Áre** | 5 | 5 | 4 | 4 | · | 4 | 3 | 9 | 0 | 0 | 2 | 0 | 4 | 4 | 2 | 0 | 0 | 1 |
| **Inv** | 10 | 6 | 7 | 7 | 4 | · | 5 | 22 | 0 | 0 | 4 | 0 | 7 | 10 | 0 | 0 | 0 | 3 |
| **Exp** | 3 | 3 | 1 | 3 | 3 | 5 | · | 8 | 0 | 0 | 0 | 0 | 4 | 5 | 0 | 0 | 0 | 0 |
| **Con** | 42 | 31 | 20 | 30 | 9 | 22 | 8 | · | 6 | 4 | 12 | 3 | 18 | 43 | 2 | 1 | 2 | 3 |
| **Esc** | 5 | 3 | 0 | 1 | 0 | 0 | 0 | 6 | · | 1 | 2 | 3 | 2 | 2 | 0 | 0 | 0 | 0 |
| **Cap** | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 4 | 1 | · | 2 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| **InvF** | 7 | 4 | 6 | 7 | 2 | 4 | 0 | 12 | 2 | 2 | · | 3 | 2 | 4 | 0 | 0 | 0 | 3 |
| **Ctr** | 3 | 2 | 0 | 1 | 0 | 0 | 0 | 3 | 3 | 0 | 3 | · | 1 | 2 | 0 | 0 | 0 | 0 |
| **Esq** | 15 | 10 | 4 | 11 | 4 | 7 | 4 | 18 | 2 | 0 | 2 | 1 | · | 15 | 1 | 0 | 0 | 0 |
| **Sob** | 23 | 12 | 9 | 20 | 4 | 10 | 5 | 43 | 2 | 1 | 4 | 2 | 15 | · | 1 | 1 | 0 | 0 |
| **Rug** | 1 | 2 | 2 | 1 | 2 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 1 | 1 | · | 0 | 0 | 0 |
| **Enf** | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | · | 0 | 0 |
| **Bur** | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | · | 0 |
| **Atu** | 2 | 0 | 3 | 0 | 1 | 3 | 0 | 3 | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | · |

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
