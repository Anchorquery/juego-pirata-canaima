# Diseño del juego (GDD) — v0.1

> Documento vivo. Es la **memoria del proyecto**: Claude y Codex lo leen antes de programar jugabilidad, y cada decisión nueva se anota en [[Decisiones]].
> Marcas: ✅ **decidido** · 🟡 **propuesta** (pendiente de que la apruebes) · ❓ **abierto**.

## 1. Qué juego es
- ✅ **Metroidvania de acción 2D** en la línea de *Hollow Knight*: mundo interconectado, combate cuerpo a cuerpo exigente, poderes que abren caminos, jefes por zona.
- ✅ **Con elementos de rol**: el pirata se hace más fuerte con mejoras, amuletos y poderes; hay personajes, comercio y misiones secundarias.
- ✅ Historia: un pirata roba una reliquia (un sello), desata la maldición sobre [[Canaima]] y pierde sus poderes. Ver [[00-Vision]] y [[El-Conflicto]].
- ✅ Arte: siluetas de tinta sobre fondos pintados; cada zona en versión corrompida y sana. Ver [[Guia-de-estilo]].
- ✅ Motor: Godot 4.7.2. Plataforma prevista: PC (Steam), con mando y teclado.

## 2. Pilares de diseño
1. **El control se siente perfecto**: respuesta inmediata, golpes con peso (hitstop, retroceso, vibración). Si algo se siente "flotante", está mal.
2. **Explorar se recompensa**: cada rincón esconde algo (mejora, amuleto, trasfondo, atajo).
3. **La belleza se gana**: sanar una zona cambia el mundo de forma visible.
4. **Morir enseña, no castiga de más**: los jefes son difíciles pero justos y legibles.

## 3. Bucle de juego
Explorar → encontrar obstáculo → luchar/recoger → recuperar un poder o mejora → volver a zonas anteriores por caminos nuevos → jefe → **zona sanada** → siguiente zona.

## 4. Movimiento
- ✅ Correr, salto variable, coyote time y buffer de salto (ya en el prototipo).
- 🟡 Media gravedad en el ápice, caída rápida con tope, corrección de esquinas, aceleración distinta en el aire. Valores de referencia en `docs/investigacion-herramientas.md`.
- Habilidades que se **recuperan** (el prólogo las da todas y la trampa las quita). Tabla en [[Poderes]]:
  - ✅ Trepar paredes (garra de jaguar), Planear (alas de guácharo), Ver lo invisible (ojos de los Mawari), Nadar contra corriente (río Carrao).
  - 🟡 Añadir **Dash** (¿espíritu del viento de la sabana?) y **Doble salto** como habilidades de movilidad base de mitad de juego.

## 5. Combate
- ✅ Arma: **alfanje** (ataque lateral, arriba, abajo).
- 🟡 **Pogo**: golpear hacia abajo sobre enemigos o pinchos te impulsa hacia arriba.
- 🟡 Sensación: hitstop 30–100 ms, retroceso para ambos, destello, vibración de cámara, invulnerabilidad ~1,3 s tras recibir daño.
- 🟡 **Recurso de espíritu** (como el alma de Hollow Knight): se llena golpeando enemigos. Sirve para **curarse** y para lanzar **poderes de combate**.
- 🟡 **Curación con el colgante**: el colgante turquesa de su esposa canaliza el espíritu para curar. Une mecánica e historia: lo que lo mantiene vivo es ella.
- 🟡 Poderes de combate (consumen espíritu), por ejemplo: llamarada turquesa a distancia, golpe de tierra hacia abajo, grito que empuja.
- Enemigos y jefes: IA con LimboAI; cada jefe con fases y ataques anunciados.

## 6. Elementos de rol
- 🟡 **Vida por fragmentos**: corazones de vida que se amplían juntando fragmentos escondidos.
- 🟡 **Moneda**: ❓ nombre (propuestas: *doblones* —irónico, el pirata codicioso— o *ámbar de moriche*). Se gana con enemigos y cofres; se gasta con mercaderes y el herrero.
- 🟡 **Amuletos** (como los amuletos de Hollow Knight): tallas pemonas que se equipan en **ranuras limitadas** y cambian el estilo de juego (más alcance, curación rápida, atraer monedas…). Se encuentran, se compran o se ganan en misiones.
- 🟡 **Mejoras del alfanje** con un herrero, usando materiales raros.
- ❓ **Progresión de personaje**. Tres caminos:
  - A) Como Hollow Knight: **sin niveles**, todo por objetos y mejoras encontradas.
  - B) **Niveles con experiencia** y puntos de atributo (vida, fuerza, espíritu).
  - C) 🟡 *Recomendado*: **sin niveles, con un árbol de habilidades de [[Wadaka-arbol-vida|Wadaka]]** que se alimenta con semillas encontradas al explorar y al vencer jefes. Da sensación de rol sin obligar a farmear.
- 🟡 **Personajes y misiones secundarias**: pemones, espíritus y otros perdidos en Canaima, con diálogos (Dialogic) y encargos cortos que dan amuletos o trasfondo.
- 🟡 **Diario**: bestiario de criaturas y notas de trasfondo que se completan explorando.

## 7. Morir y volver
- ✅ Tema central: él muere y vuelve una y otra vez, como quiere que vuelva ella ([[00-Vision]]).
- 🟡 Al morir reaparece en el último punto de descanso y deja **un eco maldito** donde murió, con la moneda que llevaba. Si lo vence, la recupera; si muere antes, la pierde. Es la mecánica de la sombra de Hollow Knight, pero con significado propio: cada muerte alimenta un poco la maldición.
- 🟡 **Puntos de descanso**: guardan partida, recuperan vida y permiten cambiar amuletos. ❓ ¿Qué son en Canaima? (¿fogatas pemonas, piedras sagradas, raíces de Wadaka?)

## 8. Mundo y mapa
- ✅ Zonas: Prólogo (templo), Gran Sabana, Selva del Carrao, Salto Ángel, Cuevas, Cima del Auyantepui. Ver `01-Guion`.
- ✅ Salas y mapa con MetSys; cámara con Phantom Camera.
- 🟡 Mapa como en Hollow Knight: hay que **comprar o encontrar** el mapa de cada zona; se completa al descansar.
- 🟡 Atajos que se abren desde un solo lado y viajes rápidos entre puntos lejanos.

## 9. Interfaz
- 🟡 Mínima durante el juego: vida (iconos turquesa), espíritu, moneda. Menús de inventario, amuletos, mapa y diario.
- Accesibilidad básica: reasignar controles, mando, subtítulos, opción de reducir vibración y destellos.

## 10. Alcance de la primera demo
- 🟡 Gran Sabana completa (corrompida → sanada), 1 jefe, 1 poder recuperado, 3–4 enemigos, 1 punto de descanso, 2–3 amuletos, 1 personaje con diálogo. Duración: 20–30 minutos.

## 11. Preguntas abiertas
- ❓ Progresión: A, B o C (ver sección 6).
- ❓ Nombre de la moneda y de los puntos de descanso.
- ❓ Final: dilema elegido por el jugador o final único (ver [[El-Conflicto]]).
- ❓ Dificultad: ¿un solo nivel, como Hollow Knight, o modo más accesible?
