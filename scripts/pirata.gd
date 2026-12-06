class_name Pirata
extends CharacterBody2D
## Pirata jugable con animación por piezas (cutout) generada en código.
## Torso y faldón vienen del arte IA; brazos, piernas y alfanje son siluetas Polygon2D.

const VELOCIDAD := 560.0
const ACELERACION := 4200.0
const FRICCION := 5600.0
const GRAVEDAD := 2900.0
const SALTO := -1180.0
const CORTE_SALTO := 0.45
const COYOTE := 0.10
const BUFFER_SALTO := 0.12
const DURACION_ATAQUE := 0.26
const ESCALA := 0.25

const TINTA := Color("0b0d1a")
const TINTA_LEJOS := Color("1a1f36")
const TURQUESA := Color("3ff5d8")

## Píxeles del arte original donde está el punto entre los pies (origen del rig).
const PIE := Vector2(245, 1090)

## Hoja de la carrera dibujada (herramientas/animar_poses.py): 8 dibujos en una fila.
const HOJA_CORRER := "res://arte/juego/pirata/correr.png"
const DIBUJOS_CORRER := 8
const ESCALA_CORRER := 0.52
## Desplazamiento del dibujo (en píxeles de la hoja) para que el cuerpo quede sobre el origen.
const OFFSET_CORRER := Vector2(-45, -232)
## Brillo del colgante sobre el dibujo (píxeles de la hoja, desde el origen del sprite).
const PECHO_CORRER := Vector2(31, -323)
## A partir de qué fracción de la velocidad máxima se usa la carrera dibujada en vez del rig.
const UMBRAL_CORRER := 0.25

## Entrada virtual para el modo demo: {"eje": float, "saltar": bool, "atacar": bool}
var entrada_virtual: Dictionary = { }
var usar_entrada_virtual := false

var _rig: Node2D
var _cuerpo: Node2D
var _cintura: Node2D
var _muslo_d: Node2D
var _muslo_t: Node2D
var _espinilla_d: Node2D
var _espinilla_t: Node2D
var _brazo_d: Node2D
var _antebrazo_d: Node2D
var _brazo_t: Node2D
var _antebrazo_t: Node2D
var _espada: Node2D
var _tajo: Polygon2D
var _brillo_colgante: Sprite2D
var _golpe: Area2D
var _correr: Sprite2D
var _brillo_correr: Sprite2D

var _fase := 0.0
var _tiempo := 0.0
var _mirando := 1.0
var _ataque := 0.0
var _coyote := 0.0
var _buffer := 0.0
var _salto_previo := false
var _ataque_previo := false
var _golpeados: Array[Node] = []


func _ready() -> void:
	_configurar_entrada()
	var forma := CollisionShape2D.new()
	var capsula := CapsuleShape2D.new()
	capsula.radius = 32.0
	capsula.height = 245.0
	forma.shape = capsula
	forma.position = Vector2(0, -122)
	add_child(forma)
	_construir_rig()
	_construir_correr()
	_construir_golpe()

# ---------------------------------------------------------------- entrada


static func _configurar_entrada() -> void:
	var mapa := {
		"izquierda": [KEY_A, KEY_LEFT],
		"derecha": [KEY_D, KEY_RIGHT],
		"saltar": [KEY_SPACE, KEY_W, KEY_UP, KEY_K],
		"atacar": [KEY_J, KEY_X],
	}
	for accion: String in mapa:
		if InputMap.has_action(accion):
			continue
		InputMap.add_action(accion)
		for tecla in mapa[accion]:
			var ev := InputEventKey.new()
			ev.physical_keycode = tecla
			InputMap.action_add_event(accion, ev)
	var clic := InputEventMouseButton.new()
	clic.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("atacar", clic)


func _eje() -> float:
	if usar_entrada_virtual:
		return float(entrada_virtual.get("eje", 0.0))
	return Input.get_axis("izquierda", "derecha")


func _saltar_mantenido() -> bool:
	if usar_entrada_virtual:
		return bool(entrada_virtual.get("saltar", false))
	return Input.is_action_pressed("saltar")


func _atacar_mantenido() -> bool:
	if usar_entrada_virtual:
		return bool(entrada_virtual.get("atacar", false))
	return Input.is_action_pressed("atacar")

# ---------------------------------------------------------------- física


func _physics_process(delta: float) -> void:
	var eje := _eje()
	var salto := _saltar_mantenido()
	var salto_pulsado := salto and not _salto_previo
	_salto_previo = salto
	var atacar := _atacar_mantenido()
	var ataque_pulsado := atacar and not _ataque_previo
	_ataque_previo = atacar

	if is_on_floor():
		_coyote = COYOTE
	else:
		_coyote -= delta
		velocity.y += GRAVEDAD * delta
	_buffer = BUFFER_SALTO if salto_pulsado else _buffer - delta

	if _buffer > 0.0 and _coyote > 0.0:
		velocity.y = SALTO
		_buffer = 0.0
		_coyote = 0.0
	# soltar el botón corta el salto (salto de altura variable)
	if not salto and velocity.y < SALTO * CORTE_SALTO:
		velocity.y = SALTO * CORTE_SALTO

	if absf(eje) > 0.1:
		velocity.x = move_toward(velocity.x, eje * VELOCIDAD, ACELERACION * delta)
		if _ataque <= 0.0:
			_mirando = signf(eje)
	else:
		velocity.x = move_toward(velocity.x, 0.0, FRICCION * delta)

	if ataque_pulsado and _ataque <= 0.0:
		_ataque = DURACION_ATAQUE
		_golpeados.clear()
		_tajo.modulate.a = 1.0
	move_and_slide()
	_revisar_golpe()


func _revisar_golpe() -> void:
	_golpe.position.x = 115.0 * _mirando
	if _ataque <= 0.0 or _ataque < DURACION_ATAQUE * 0.25 or _ataque > DURACION_ATAQUE * 0.8:
		return
	for area in _golpe.get_overlapping_areas():
		var objetivo := area.get_parent()
		if objetivo in _golpeados or not objetivo.has_method("recibir_golpe"):
			continue
		_golpeados.append(objetivo)
		objetivo.call("recibir_golpe", self)

# ---------------------------------------------------------------- animación


func _process(delta: float) -> void:
	_tiempo += delta
	var r := clampf(absf(velocity.x) / VELOCIDAD, 0.0, 1.0)
	var en_suelo := is_on_floor()
	_rig.scale = Vector2(ESCALA * _mirando, ESCALA)

	if en_suelo:
		_fase += delta * 11.5 * r
		var s := sin(_fase)
		_muslo_d.rotation = lerp_angle(_muslo_d.rotation, -s * 0.6 * r, 0.5)
		_muslo_t.rotation = lerp_angle(_muslo_t.rotation, s * 0.6 * r, 0.5)
		_espinilla_d.rotation = lerp_angle(
			_espinilla_d.rotation,
			maxf(0.0, sin(_fase - 1.3)) * 1.0 * r,
			0.5,
		)
		_espinilla_t.rotation = lerp_angle(
			_espinilla_t.rotation,
			maxf(0.0, -sin(_fase - 1.3)) * 1.0 * r,
			0.5,
		)
		_cuerpo.position.y = -absf(cos(_fase)) * 16.0 * r + sin(_tiempo * 2.2) * 4.0 * (1.0 - r)
		_cuerpo.rotation = lerp_angle(_cuerpo.rotation, 0.06 * r, 0.2)
		_cintura.rotation = lerp_angle(
			_cintura.rotation,
			0.10 * r + sin(_fase * 2.0) * 0.03 * r,
			0.25,
		)
		_cintura.scale.y = lerpf(_cintura.scale.y, 1.0, 0.3)
		_brazo_t.rotation = lerp_angle(_brazo_t.rotation, s * 0.45 * r + 0.1, 0.4)
	else:
		var subiendo := velocity.y < 0.0
		_muslo_d.rotation = lerp_angle(_muslo_d.rotation, -0.9 if subiendo else -0.3, 0.25)
		_espinilla_d.rotation = lerp_angle(_espinilla_d.rotation, 1.3 if subiendo else 0.5, 0.25)
		_muslo_t.rotation = lerp_angle(_muslo_t.rotation, 0.3 if subiendo else 0.15, 0.25)
		_espinilla_t.rotation = lerp_angle(_espinilla_t.rotation, 0.9 if subiendo else 0.3, 0.25)
		_cuerpo.position.y = lerpf(_cuerpo.position.y, 0.0, 0.3)
		_cintura.rotation = lerp_angle(_cintura.rotation, 0.05 if subiendo else 0.22, 0.15)
		_cintura.scale.y = lerpf(_cintura.scale.y, 1.04 if subiendo else 0.93, 0.2)
		_brazo_t.rotation = lerp_angle(_brazo_t.rotation, -0.9 if subiendo else 0.6, 0.2)

	if _ataque > 0.0:
		_ataque -= delta
		var t := 1.0 - clampf(_ataque / DURACION_ATAQUE, 0.0, 1.0)
		var e := 1.0 - pow(1.0 - t, 3.0)
		_brazo_d.rotation = lerpf(-2.9, -0.35, e)
		_antebrazo_d.rotation = lerpf(-0.5, 0.0, e)
		_espada.rotation = lerpf(-0.4, -0.9, e)
		_tajo.modulate.a = clampf(1.0 - t * 1.1, 0.0, 1.0) if t > 0.25 else 0.0
	else:
		var s2 := sin(_fase)
		_brazo_d.rotation = lerp_angle(_brazo_d.rotation, -0.3 - s2 * 0.35 * r, 0.3)
		_antebrazo_d.rotation = lerp_angle(_antebrazo_d.rotation, -0.4, 0.3)
		_espada.rotation = lerp_angle(_espada.rotation, -0.6, 0.3)
		_tajo.modulate.a = 0.0

	_brillo_colgante.modulate.a = 0.55 + sin(_tiempo * 3.0) * 0.15
	_actualizar_correr(en_suelo, r)


## Corriendo por el suelo se ve la carrera dibujada; quieto, en el aire o atacando, el rig.
## El dibujo sigue a `_fase`, así que va más rápido cuanto más rápido corre.
func _actualizar_correr(en_suelo: bool, r: float) -> void:
	if _correr == null:
		return
	var corriendo := en_suelo and r > UMBRAL_CORRER and _ataque <= 0.0
	_correr.visible = corriendo
	_rig.visible = not corriendo
	if corriendo:
		_correr.flip_h = _mirando < 0.0
		_correr.offset.x = OFFSET_CORRER.x * _mirando
		_correr.frame = int(fposmod(_fase, TAU) / TAU * DIBUJOS_CORRER) % DIBUJOS_CORRER
		_brillo_correr.position = Vector2(PECHO_CORRER.x * _mirando, PECHO_CORRER.y)
		_brillo_correr.modulate.a = _brillo_colgante.modulate.a * 0.8


func _construir_correr() -> void:
	var textura := load(HOJA_CORRER) as Texture2D
	if textura == null:
		push_warning("Falta la hoja de correr: %s" % HOJA_CORRER)
		return
	_correr = Sprite2D.new()
	_correr.name = "Correr"
	_correr.texture = textura
	_correr.hframes = DIBUJOS_CORRER
	_correr.offset = OFFSET_CORRER
	_correr.scale = Vector2.ONE * ESCALA_CORRER
	_correr.visible = false
	add_child(_correr)
	# El brillo turquesa del colgante, un poco más pequeño que el del rig: aquí no lo tapa el torso.
	_brillo_correr = crear_brillo(TURQUESA, 64)
	_brillo_correr.scale = Vector2.ONE * 1.8 * ESCALA / ESCALA_CORRER
	_correr.add_child(_brillo_correr)


## Destello del colgante (usado al restaurar la zona).
func destello() -> void:
	var tw := create_tween()
	tw.tween_property(_brillo_colgante, "scale", Vector2.ONE * 9.0, 0.25)
	tw.tween_property(_brillo_colgante, "scale", Vector2.ONE * 2.4, 1.2)

# ---------------------------------------------------------------- construcción del rig


func _construir_rig() -> void:
	_rig = Node2D.new()
	_rig.name = "Rig"
	_rig.scale = Vector2(ESCALA, ESCALA)
	add_child(_rig)
	_cuerpo = Node2D.new()
	_rig.add_child(_cuerpo)

	# Brazo trasero (detrás de todo)
	var hombro_t := _a_rig(Vector2(252, 305))
	_brazo_t = _segmento(_cuerpo, hombro_t, _poly_brazo(), TINTA_LEJOS)
	_antebrazo_t = _segmento(_brazo_t, Vector2(0, 165), _poly_antebrazo(), TINTA_LEJOS)
	_segmento(_antebrazo_t, Vector2(0, 148), _poly_mano(), TINTA_LEJOS)

	# Piernas
	_muslo_t = _segmento(_cuerpo, _a_rig(Vector2(228, 720)), _poly_muslo(), TINTA_LEJOS)
	_espinilla_t = _segmento(_muslo_t, Vector2(0, 190), _poly_espinilla(), TINTA_LEJOS)
	_muslo_d = _segmento(_cuerpo, _a_rig(Vector2(268, 720)), _poly_muslo(), TINTA)
	_espinilla_d = _segmento(_muslo_d, Vector2(0, 190), _poly_espinilla(), TINTA)

	# Faldón (gira desde la cintura) y torso
	_cintura = Node2D.new()
	_cintura.position = _a_rig(Vector2(270, 560))
	_cuerpo.add_child(_cintura)
	var faldon := Sprite2D.new()
	faldon.texture = load("res://arte/juego/pirata-faldon.png")
	faldon.centered = false
	faldon.position = Vector2(0, 543) - Vector2(270, 560)
	_cintura.add_child(faldon)
	var torso := Sprite2D.new()
	torso.texture = load("res://arte/juego/pirata-torso.png")
	torso.centered = false
	torso.position = -PIE
	_cuerpo.add_child(torso)

	_brillo_colgante = crear_brillo(TURQUESA, 64)
	_brillo_colgante.position = _a_rig(Vector2(348, 335))
	_brillo_colgante.scale = Vector2.ONE * 2.4
	_cuerpo.add_child(_brillo_colgante)

	# Brazo delantero con alfanje
	_brazo_d = _segmento(_cuerpo, _a_rig(Vector2(268, 300)), _poly_brazo(), TINTA)
	_antebrazo_d = _segmento(_brazo_d, Vector2(0, 165), _poly_antebrazo(), TINTA)
	var mano := _segmento(_antebrazo_d, Vector2(0, 148), _poly_mano(), TINTA)
	_espada = Node2D.new()
	_espada.position = Vector2(0, 22)
	mano.add_child(_espada)
	var hoja := Polygon2D.new()
	hoja.polygon = PackedVector2Array(
		[
			Vector2(-9, 8),
			Vector2(9, 8),
			Vector2(16, 90),
			Vector2(26, 170),
			Vector2(34, 245),
			Vector2(24, 285),
			Vector2(8, 250),
			Vector2(0, 170),
			Vector2(-6, 90),
		]
	)
	hoja.color = Color("2c3554")
	hoja.antialiased = true
	_espada.add_child(hoja)
	var filo := Line2D.new()
	filo.points = PackedVector2Array(
		[Vector2(9, 10), Vector2(16, 92), Vector2(26, 172), Vector2(33, 246)]
	)
	filo.width = 5.0
	filo.default_color = Color("7d8bb5")
	_espada.add_child(filo)
	var guarda := Polygon2D.new()
	guarda.polygon = PackedVector2Array(
		[Vector2(-26, -2), Vector2(26, -2), Vector2(22, 12), Vector2(-22, 12)]
	)
	guarda.color = TINTA
	_espada.add_child(guarda)

	# Estela del tajo (aditiva, turquesa)
	_tajo = Polygon2D.new()
	_tajo.polygon = _poly_tajo()
	_tajo.color = Color(TURQUESA, 0.55)
	_tajo.position = _a_rig(Vector2(268, 300))
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_tajo.material = mat
	_tajo.modulate.a = 0.0
	_cuerpo.add_child(_tajo)


func _construir_golpe() -> void:
	_golpe = Area2D.new()
	_golpe.monitorable = false
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(185, 210)
	forma.shape = rect
	_golpe.add_child(forma)
	_golpe.position = Vector2(115, -150)
	add_child(_golpe)


func _a_rig(p_arte: Vector2) -> Vector2:
	return p_arte - PIE


func _segmento(padre: Node2D, pos: Vector2, puntos: PackedVector2Array, color: Color) -> Node2D:
	var n := Node2D.new()
	n.position = pos
	padre.add_child(n)
	var p := Polygon2D.new()
	p.polygon = puntos
	p.color = color
	p.antialiased = true
	n.add_child(p)
	return n


func _poly_muslo() -> PackedVector2Array:
	return PackedVector2Array(
		[Vector2(-36, -30), Vector2(36, -30), Vector2(31, 196), Vector2(-27, 196)]
	)


func _poly_espinilla() -> PackedVector2Array:
	return PackedVector2Array(
		[
			Vector2(-28, -6),
			Vector2(30, -6),
			Vector2(28, 92),
			Vector2(40, 98),
			Vector2(40, 150),
			Vector2(66, 158),
			Vector2(92, 170),
			Vector2(94, 182),
			Vector2(-34, 182),
			Vector2(-38, 150),
			Vector2(-34, 98),
		]
	)


func _poly_brazo() -> PackedVector2Array:
	return PackedVector2Array(
		[Vector2(-34, -24), Vector2(32, -26), Vector2(27, 172), Vector2(-25, 172)]
	)


func _poly_antebrazo() -> PackedVector2Array:
	return PackedVector2Array(
		[
			Vector2(-25, -6),
			Vector2(27, -6),
			Vector2(25, 112),
			Vector2(38, 124),
			Vector2(36, 150),
			Vector2(-34, 150),
			Vector2(-36, 124),
			Vector2(-23, 112),
		]
	)


func _poly_mano() -> PackedVector2Array:
	return PackedVector2Array(
		[Vector2(-20, -4), Vector2(20, -4), Vector2(24, 26), Vector2(4, 46), Vector2(-20, 32)]
	)


func _poly_tajo() -> PackedVector2Array:
	var externo := PackedVector2Array()
	var interno := PackedVector2Array()
	var n := 18
	for i in n + 1:
		var t := float(i) / n
		var ang := lerpf(-2.9, -0.35, t)
		var dir := Vector2(-sin(ang), cos(ang))
		var grosor := sin(t * PI) * 130.0
		externo.append(dir * 560.0)
		interno.append(dir * (560.0 - grosor))
	interno.reverse()
	externo.append_array(interno)
	return externo


## Sprite de brillo radial aditivo reutilizable.
static func crear_brillo(color: Color, tam: int) -> Sprite2D:
	var g := Gradient.new()
	g.set_color(0, Color(color, 1.0))
	g.set_color(1, Color(color, 0.0))
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = tam
	tex.height = tam
	var s := Sprite2D.new()
	s.texture = tex
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	s.material = mat
	return s
