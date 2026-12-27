# Hollow Knight: tamaño y escala

Análisis del 2026-12-09 sobre la copia local 1.5.12459 (la misma de [analisis-hollow-knight.md](analisis-hollow-knight.md)). Mide cuánto ocupa el personaje en pantalla, cuánto salta y corre en proporción a su cuerpo y qué tamaño tienen las salas, y lo compara con las dos demos de Canaima.

![Escala en pantalla y tamaño de salas](../referencias-locales/hollow-knight/analisis/graficos/escala-hollow-knight.png)

## Resultado principal

**El pirata ya tiene en pantalla el tamaño del Knight; lo que no tiene es su escala de movimiento.** En la quebrada pintada el dibujo del pirata ocupa el 13,1 % del alto de pantalla y el Knight el 12,5 %. En cambio, el Knight salta 2,8 veces su altura y corre 4,1 cuerpos por segundo; el pirata salta 1,1 veces su altura y corre 2,5 cuerpos por segundo. El tiempo en el aire es parecido (1,0 s frente a 0,8 s), así que el salto del pirata no es más lento: es más bajo.

La segunda diferencia es el tamaño de las salas: ninguna sala de Hollow Knight cabe en una sola pantalla (la mediana es 3,0 × 3,3 pantallas) y la quebrada mide exactamente una.

## Cómo se midió

| Dato | Valor | Procedencia |
|---|---|---|
| Cámara de juego | Perspectiva, FOV vertical 24°, a z = −38,1 del plano de juego | Prefab `tk2dCamera` en `resources.assets` |
| Pantalla visible | 28,8 × 16,2 unidades (2 · 38,1 · tan 12° de alto, 16:9) | Cálculo; coincide con los topes de `CameraController` (centro ≥ 14,6 / 8,3) |
| Knight dibujado (reposo) | 0,95 × 2,03 unidades (`idle_still_02`, 9 dibujos) | `tk2dSpriteCollectionData` «Knight», `boundsData` |
| Colisionador del Knight | 0,5 × 1,28 unidades | `BoxCollider2D` del objeto del `HeroController` |
| Arte del Knight | 64 píxeles de textura por unidad (`texelSize` 1/64) | Colección tk2d |
| Salto, carrera, gravedad | `JUMP_SPEED` 16,65 durante 9 pasos; `RUN_SPEED` 8,3; gravedad 60 × 0,79 | `heroe-constantes.json`, `Physics2DSettings`, paso fijo 0,02 s |
| Tamaño de sala | Ancho y alto del `tk2dTileMap` (1 celda = 1 unidad) | Las 501 escenas; la cámara usa ese mismo tamaño como límite |

El salto se simuló paso a paso con el código de `HeroController.Jump()` (velocidad fija mientras se mantiene el botón, luego caída libre). Las salas se filtraron: se quitan menús, cinemáticas, el Panteón (`GG_`) y los interiores (`Room_`); quedan 350 salas de exploración. Las escenas de jefe que se cargan encima de otra sala no tienen mapa propio y no cuentan.

En Canaima se midieron el dibujo del pirata en cada clip (alto de los píxeles opacos × escala del sprite), las constantes de `pirata_demo.gd`, el aumento de cámara de cada demo y el tamaño de sus salas.

Scripts y datos (fuera de Git): `referencias-locales/hollow-knight/analisis/examinar_escala_*.py`, `simular_salto.py`, `resumir_escala_salas.py`, `graficar_escala.py`, `escala-*.json`.

## Comparación

Las medidas se expresan en **alturas del personaje** (alto del dibujo en reposo) y en **pantallas**, que son las unidades que se pueden comparar entre los dos juegos.

| Medida | Hollow Knight | Quebrada pintada | Mapa largo (demo) |
|---|---|---|---|
| Alto del dibujo en reposo | 2,03 u | 185 px | 185 px |
| Alto del personaje / alto de pantalla | **12,5 %** | **13,1 %** | 10,6 % |
| Ancho de pantalla, en alturas del personaje | 14,2 | 13,6 | 16,7 |
| Altura del salto completo | 5,59 u = **2,8 alturas** | 208 px = **1,1 alturas** | igual |
| Salto mínimo (toque corto) | 1,57 u = 0,8 alturas | 48 px = 0,26 alturas | igual |
| Tiempo en el aire (salto completo) | 1,02 s | 0,83 s | igual |
| Velocidad de carrera | 8,3 u/s = **4,1 alturas/s** | 470 px/s = **2,5 alturas/s** | igual |
| Carrera, en anchos de pantalla por segundo | 0,29 | 0,19 | 0,15 |
| Caída máxima | 20 u/s = 9,9 alturas/s | 1450 px/s = 7,8 alturas/s | igual |
| Colisionador / dibujo (alto) | 63 % | 86 % (cápsula de 160 px) | igual |
| Tamaño de la sala | mediana 3,0 × 3,3 pantallas | 1 × 1 | 4,3 × 1,4 |

## Hallazgos

### 1. El tamaño del personaje en pantalla ya es el de Hollow Knight

Con el aumento de la quebrada (0,766) el pirata ocupa el 13,1 % del alto, a medio punto del Knight. El mapa largo usa un aumento de 0,62 y lo deja en el 10,6 %: un 20 % más lejos. El aumento que daría exactamente el 12,5 % es **0,73**.

Que el personaje ocupe una octava parte de la pantalla deja ver unas 14 alturas de personaje a lo ancho: suficiente para leer un enemigo antes de llegar a él sin que el héroe pierda detalle.

### 2. La diferencia está en el movimiento

En proporción a su cuerpo, el pirata salta a menos de la mitad de altura (1,1 frente a 2,8 alturas) y corre al 60 % (2,5 frente a 4,1 alturas por segundo). Su gravedad, también en alturas, es la mitad (13 frente a 23 alturas/s²), por eso el tiempo en el aire es parecido aunque suba mucho menos.

Esto explica la sensación de «pirata pequeño» del vídeo aunque su dibujo mida lo mismo que el Knight: lo que hace grande a un personaje en un metroidvania es cuánto espacio domina con un salto o un segundo de carrera. En Hollow Knight un salto completo cubre un tercio del alto de pantalla (34 %); en la quebrada, el 15 %.

Hollow Knight consigue un salto alto que no flota con dos cosas: velocidad constante mientras se mantiene el botón (hasta 10 pasos de 0,02 s) y una gravedad fuerte en la caída. Al soltar, la velocidad vertical pasa a cero de golpe (`JumpReleased`), así que el control de altura es muy fino: el toque más corto sube 0,8 alturas y el completo 2,8, un rango de 3,6 veces. El pirata va de 0,26 a 1,1 alturas.

### 3. El colisionador es más pequeño que el dibujo

El colisionador del Knight mide el 63 % del alto de su dibujo y la mitad de su ancho: los cuernos y la capa no chocan. El del pirata mide el 86 % (el sombrero choca con los techos) y su zona de daño el 76 %. Un cuerpo físico más pequeño que el dibujo hace que pasar por huecos y esquivar se sienta justo a favor del jugador.

### 4. Ninguna sala cabe en una pantalla

- Las 350 salas de exploración miden **3,0 × 3,3 pantallas** de mediana; la más estrecha mide 1,04 pantallas de ancho y la más baja 1,11 de alto. La cámara siempre se desplaza.
- La primera zona grande, los Cruces Olvidados, tiene salas más pequeñas: mediana **2,4 × 2,2 pantallas**. Las zonas posteriores crecen (Abismo 5,2 × 3,7; Palacio Blanco 5,6 × 8,6).
- Las formas se reparten casi por igual: 29 % de salas claramente horizontales, 34 % claramente verticales y el resto, cuadradas. El alto más repetido es de 25 unidades (1,5 pantallas), que es el pasillo típico.
- Ejemplos: King’s Pass (`Tutorial_01`) 7,0 × 4,9; Bocasucia (`Town`) 9,1 × 4,3; `Crossroads_01` 3,5 × 2,6.

La quebrada pintada es un diorama de una pantalla con la cámara fija: funciona como prueba de acabado, pero no como sala de metroidvania. El mapa largo (4,3 × 1,4) ya está dentro del rango, aunque es más bajo que la mayoría.

### 5. El arte del Knight se dibuja a su tamaño de pantalla

El Knight tiene 64 píxeles de textura por unidad y a 1080p una unidad ocupa 67 píxeles: el dibujo se ve prácticamente a 1:1. Los dibujos del pirata miden unos 410 px de alto y se muestran a 142 px en la quebrada (a 1080p): se reducen casi 3 veces, y 3,6 en el mapa largo. Para la pintura no es un defecto grave, pero gasta memoria y emborrona los contornos finos. Si se fija la escala, conviene generar los dibujos a unas 1,5 veces su tamaño final, no a 3.

## Propuestas para Canaima (🟡, decide el autor)

1. **Fijar el tamaño del pirata en pantalla en el 12–13 % del alto** (aumento 0,73–0,77 para un dibujo de 185 px) y usarlo en todas las salas. El mapa largo, a 0,62, se acercaría.
2. **Revisar el salto y la carrera.** Para igualar la proporción de Hollow Knight: salto completo de unas 2,5–2,8 alturas (460–510 px), salto corto de algo menos de 1 altura y carrera de unas 4 alturas por segundo (≈ 750 px/s). Es un cambio grande: las plataformas de la quebrada se midieron para el salto actual y habría que revisarlas. Un punto intermedio (unas 2 alturas, 600 px/s) cambia menos el terreno.
3. **Salas de al menos una pantalla y media con cámara que se desplaza**, con la primera zona en 2–3 pantallas por sala, como los Cruces.
4. **Colisionador al 65–75 % del dibujo**, sin el sombrero.
5. **Generar los dibujos del pirata a 1,5 veces su tamaño en pantalla** una vez fijada la escala.

## Límites

- Se mide el reposo; el Knight cambia de alto en otras animaciones (agachado al aterrizar, estirado al atacar), igual que el pirata.
- El tamaño de sala es el del mapa de tiles, que la cámara usa como límite; no se descuentan zonas vacías o solo decorativas.
- No se midieron distancias entre plataformas ni la anchura de los huecos; eso depende del salto que se elija y es el siguiente paso si se cambia.
- Las relaciones en «alturas del personaje» comparan figuras distintas (el Knight es casi todo cabeza; el pirata, una figura completa con sombrero). Sirven para el diseño de niveles, no para comparar estilos de dibujo.
