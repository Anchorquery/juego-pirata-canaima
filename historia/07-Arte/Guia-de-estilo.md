# Guía de estilo (art bible) — v0.1

> Decidida el 2026-12-05: **mezcla A+C**. La siguen tanto las personas como la IA (prompts) para que todo el juego parezca hecho por la misma mano.

## 1. Los tres pilares
1. **Se lee al instante:** el jugador siempre distingue lo que puede tocar de lo que solo decora.
2. **La belleza se gana:** el mundo empieza corrompido y se restaura (ver [[El-Conflicto]]).
3. **Canaima es real:** tepuyes, sabana, ríos rojizos, palma moriche, heliamphoras, guácharos. Nada de jungla genérica.

## 2. La regla de las dos capas
| Capa | Qué contiene | Cómo se pinta |
|---|---|---|
| **Juego** (lo que se toca) | Pirata, enemigos, suelo, plataformas, hierba de primer plano | **Silueta sólida** casi negra, borde limpio. Sin detalle interior. |
| **Fondo** (lo que se admira) | Cielo, tepuyes, río, sabana lejana | **Pintado**, atmosférico, con niebla y luz. |

- Entre las dos capas puede haber **siluetas intermedias** (palmas, árboles) teñidas con el color de la niebla: cuanto más lejos, más claras y más del color del cielo.
- El color dentro de las siluetas es **escaso y con significado**: solo lo que brilla o importa.

## 3. Paleta
**Tinta de siluetas:** `#0B0D1A` (negro azulado, nunca negro puro)

**Acentos del pirata**
- Faja: rojo `#B3202A`
- Colgante y ojos: turquesa brillante `#3FF5D8` (es su "vida": el colgante de su esposa)

**Mundo sano**
- Cielo y luz: `#F3E3B8` → `#E8C27A`
- Sabana: dorado `#C9A25A`, verde oliva `#5C6B35`
- Río: rojo-marrón `#9A4E3C` (aguas oscuras reales de Canaima)
- Partículas: motas doradas

**Mundo corrompido**
- Cielo: violeta `#5B4A7A` → negro morado `#1E1830`
- Luces enfermas: violeta `#B07CFF`
- Ceniza: `#0A0810`
- Río: tinta negra con reflejos violetas

**Kanaima / la maldición:** violeta, negro y ceniza. **El turquesa es lo opuesto:** vida y esperanza.

## 4. El pirata
- Joven (unos 28 años), delgado y ágil. **No viejo.**
- Tricornio de alas marcadas, pelo por los hombros y desordenado, abrigo largo cuyas colas se abren hacia atrás, botas altas, alfanje.
- Ver la referencia oficial: `arte/fuentes/pirata-referencia.png` (variante 22).
- Siempre se dibuja **de perfil** en el juego. La silueta debe reconocerse incluso en miniatura.

## 5. Enemigos y criaturas
- También en silueta, con **ojos o marcas violetas** si están corrompidos.
- Su forma debe anunciar su ataque (cuernos que embisten, alas que se lanzan...).

## 6. Cómo pedirle arte a la IA (plantillas)
**Fondos pintados:** `Wide panoramic hand-painted background for a 2D side-scrolling game, no characters. [LUGAR] ... painterly, atmospheric, misty layered depth ... No text.`

**Cualquier silueta (personajes, suelo, plantas):** termina siempre con
`Solid pure black flat silhouette shapes only, no shading, no gradients, crisp clean edges, on a plain pure flat white background, no text.`
El script la convierte en transparencia y Godot la tiñe con el color de la paleta.

**Versión corrompida de un fondo:** se pasa el fondo sano como referencia (`--ref`) con `Edit image 1: keep exactly the same composition ... corrupted by a dark curse ...`

## 7. Lo que NO hacemos
- Pixel art.
- Personajes con detalle pintado dentro de la silueta (salvo ojos y acentos).
- Negro puro `#000000` en siluetas.
- Jungla genérica, pirámides mayas o templos "de película" que no correspondan a Canaima.
- Usar símbolos pemón reales y sagrados como decoración sin documentarlos (ver [[Kanaima]]).

## 8. Pendiente
- [ ] Entrenar un LoRA del estilo cuando haya ~20-30 imágenes aprobadas.
- [ ] Hoja de expresiones y poses del pirata.
- [ ] Diseñar la figura de la máscara de jaguar.
