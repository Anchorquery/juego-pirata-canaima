extends Node2D
## Prueba vertical: la Gran Sabana corrompida. Purifica el tótem para restaurarla.
## Modo demo (para grabar vídeo): godot --path . -- --demo

const ANCHO_NIVEL := 5200.0
const SUELO_Y := 960.0
const ALTO_PANTALLA := 1080.0
const POS_TOTEM := 3720.0

const SHADER_FONDO := preload("res://shaders/restaurar_fondo.gdshader")
const SHADER_SILUETA := preload("res://shaders/restaurar_silueta.gdshader")

var _meta: Dictionary
var _pirata: Pirata
var _totem: Totem
var _camara: Camera2D
var _materiales: Array[ShaderMaterial] = []
var _radio := 0.0
var _ceniza: CPUParticles2D
var _chispas: CPUParticles2D
var _motas: CPUParticles2D
var _titulo: Label
var _subtitulo: Label
var _temblor := 0.0
var _demo: Array = []
var _demo_activo := false
var _demo_t := 0.0


func _ready() -> void:
	_meta = JSON.parse_string(FileAccess.get_file_as_string("res://arte/juego/meta.json"))
	RenderingServer.set_default_clear_color(Color("1e1830"))
	_crear_fondo()
	_crear_capa_siluetas("res://arte/juego/capa-palmas.png", 0.28, 0.55, 965.0, false,
		Color(0.24, 0.19, 0.34, 0.75), Color(0.62, 0.52, 0.33, 0.7))
	_crear_capa_siluetas("res://arte/juego/capa-palmas.png", 0.55, 0.85, 990.0, true,
		Color(0.12, 0.09, 0.19, 0.95), Color(0.30, 0.27, 0.16, 1.0))
	_crear_suelo()
	_crear_plataforma(Vector2(1450, SUELO_Y - 215))
	_crear_plataforma(Vector2(2000, SUELO_Y - 400))
	_crear_plataforma(Vector2(2800, SUELO_Y - 230))

	_totem = Totem.new()
	_totem.position = Vector2(POS_TOTEM, SUELO_Y)
	add_child(_totem)
	_totem.golpeado.connect(_al_golpear_totem)
	_totem.purificado.connect(_restaurar)

	_pirata = Pirata.new()
	_pirata.position = Vector2(320, SUELO_Y - 2)
	add_child(_pirata)

	_crear_camara()
	_crear_particulas()
	_crear_hierba_frontal()
	_crear_interfaz()

	if "--demo" in OS.get_cmdline_user_args():
		_iniciar_demo()


func _process(delta: float) -> void:
	# centro de la onda de restauración = el tótem en pantalla
	var vista := get_viewport().get_visible_rect().size
	var en_pantalla := get_viewport().get_canvas_transform() * (_totem.global_position + Vector2(0, -150))
	var centro := en_pantalla / vista
	for m in _materiales:
		m.set_shader_parameter("centro", centro)
		m.set_shader_parameter("radio", _radio)

	_camara.position = _camara.position.lerp(_pirata.position + Vector2(160 * _pirata._mirando, -300), minf(1.0, delta * 4.0))
	if _temblor > 0.0:
		_temblor = maxf(0.0, _temblor - delta * 30.0)
		_camara.offset = Vector2(randf_range(-1, 1), randf_range(-1, 1)) * _temblor
	else:
		_camara.offset = Vector2.ZERO
	if _demo_activo:
		_avanzar_demo(delta)


# ---------------------------------------------------------------- capas

func _crear_fondo() -> void:
	var p := Parallax2D.new()
	p.scroll_scale = Vector2(0.12, 0.0)
	p.z_index = -100
	add_child(p)
	var s := Sprite2D.new()
	s.texture = load("res://arte/juego/fondo-corrompido.png")
	s.centered = false
	var escala := ALTO_PANTALLA / s.texture.get_height()
	s.scale = Vector2.ONE * escala
	s.position = Vector2(-80, 0)
	var m := ShaderMaterial.new()
	m.shader = SHADER_FONDO
	m.set_shader_parameter("tex_sano", load("res://arte/juego/fondo-sano.png"))
	s.material = m
	_materiales.append(m)
	p.add_child(s)


func _crear_capa_siluetas(ruta: String, desplazamiento: float, escala: float, base_y: float,
		espejo: bool, color_corr: Color, color_sano: Color) -> void:
	var p := Parallax2D.new()
	p.scroll_scale = Vector2(desplazamiento, 0.0)
	p.z_index = -90 + int(desplazamiento * 10)
	add_child(p)
	var tex: Texture2D = load(ruta)
	var ancho := tex.get_width() * escala
	p.repeat_size = Vector2(ancho, 0)
	p.repeat_times = 3
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.flip_h = espejo
	s.scale = Vector2.ONE * escala
	s.position = Vector2(0, base_y - tex.get_height() * escala)
	var m := ShaderMaterial.new()
	m.shader = SHADER_SILUETA
	m.set_shader_parameter("color_corrompido", color_corr)
	m.set_shader_parameter("color_sano", color_sano)
	s.material = m
	_materiales.append(m)
	p.add_child(s)


func _crear_suelo() -> void:
	var tex: Texture2D = load("res://arte/juego/suelo.png")
	var borde: float = _meta["suelo_borde"]
	var x := -tex.get_width() * 0.5
	var i := 0
	while x < ANCHO_NIVEL + tex.get_width():
		var s := Sprite2D.new()
		s.texture = tex
		s.centered = false
		s.flip_h = i % 2 == 1
		s.position = Vector2(x, SUELO_Y - borde)
		s.modulate = Pirata.TINTA
		add_child(s)
		x += tex.get_width()
		i += 1
	var cuerpo := StaticBody2D.new()
	add_child(cuerpo)
	_rect_colision(cuerpo, Rect2(-200, SUELO_Y, ANCHO_NIVEL + 400, 400))
	_rect_colision(cuerpo, Rect2(-200, -1000, 200, 2400))
	_rect_colision(cuerpo, Rect2(ANCHO_NIVEL, -1000, 200, 2400))


func _crear_plataforma(centro_superior: Vector2) -> void:
	var tex: Texture2D = load("res://arte/juego/plataforma.png")
	var escala := 0.6
	var borde: float = _meta["plataforma_borde"]
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.scale = Vector2.ONE * escala
	s.position = centro_superior - Vector2(tex.get_width() * escala / 2.0, (borde + 30.0) * escala)
	s.modulate = Pirata.TINTA
	add_child(s)
	var cuerpo := StaticBody2D.new()
	add_child(cuerpo)
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(tex.get_width() * escala * 0.82, 24)
	forma.shape = rect
	forma.one_way_collision = true
	forma.position = centro_superior + Vector2(0, 12)
	cuerpo.add_child(forma)


func _crear_hierba_frontal() -> void:
	var p := Parallax2D.new()
	p.scroll_scale = Vector2(1.35, 0.0)
	p.z_index = 50
	add_child(p)
	var tex: Texture2D = load("res://arte/juego/hierba-frente.png")
	var escala := 0.55
	p.repeat_size = Vector2(tex.get_width() * escala * 1.6, 0)
	p.repeat_times = 4
	var s := Sprite2D.new()
	s.texture = tex
	s.centered = false
	s.scale = Vector2.ONE * escala
	s.position = Vector2(0, ALTO_PANTALLA - tex.get_height() * escala + 60)
	s.modulate = Color("06070f")
	p.add_child(s)


func _rect_colision(cuerpo: StaticBody2D, r: Rect2) -> void:
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = r.size
	forma.shape = rect
	forma.position = r.get_center()
	cuerpo.add_child(forma)


func _crear_camara() -> void:
	_camara = Camera2D.new()
	_camara.position = _pirata.position + Vector2(0, -260)
	_camara.limit_left = 0
	_camara.limit_right = int(ANCHO_NIVEL)
	_camara.limit_top = 0
	_camara.limit_bottom = int(ALTO_PANTALLA)
	add_child(_camara)
	_camara.make_current()


# ---------------------------------------------------------------- ambiente

func _crear_particulas() -> void:
	_ceniza = _emisor(70, Color(0.05, 0.03, 0.08, 0.9), Vector2(0, 1), 25.0, 60.0, 5.0, 11.0)
	_ceniza.gravity = Vector2(-10, 20)
	_ceniza.texture = _punto()
	_ceniza.scale_amount_min = 0.2
	_ceniza.scale_amount_max = 0.5
	_chispas = _emisor(40, Color("b07cff"), Vector2(0, -1), 10.0, 30.0, 2.0, 5.0)
	_chispas.material = _aditivo()
	_chispas.texture = _punto()
	_chispas.scale_amount_min = 0.15
	_chispas.scale_amount_max = 0.45
	_motas = _emisor(60, Color(1.0, 0.85, 0.5), Vector2(0, -1), 6.0, 22.0, 2.0, 6.0)
	_motas.material = _aditivo()
	_motas.texture = _punto()
	_motas.scale_amount_min = 0.12
	_motas.scale_amount_max = 0.5
	_motas.emitting = false


func _emisor(cantidad: int, color: Color, dir: Vector2, vmin: float, vmax: float,
		tmin: float, tmax: float) -> CPUParticles2D:
	var e := CPUParticles2D.new()
	e.amount = cantidad
	e.lifetime = 7.0
	e.preprocess = 7.0
	e.local_coords = false
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(1100, 600)
	e.direction = dir
	e.spread = 50.0
	e.gravity = Vector2.ZERO
	e.initial_velocity_min = vmin
	e.initial_velocity_max = vmax
	e.scale_amount_min = tmin
	e.scale_amount_max = tmax
	var g := Gradient.new()
	g.set_color(0, Color(color, 0.0))
	g.set_color(1, Color(color, 0.0))
	g.add_point(0.2, color)
	g.add_point(0.8, color)
	e.color_ramp = g
	e.z_index = 40
	_camara.add_child(e)
	return e


func _punto() -> Texture2D:
	return Pirata.crear_brillo(Color.WHITE, 32).texture


func _aditivo() -> CanvasItemMaterial:
	var m := CanvasItemMaterial.new()
	m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	return m


func _crear_interfaz() -> void:
	var capa := CanvasLayer.new()
	add_child(capa)
	_titulo = _etiqueta(capa, "GRAN SABANA", 64, Vector2(0, 150))
	_subtitulo = _etiqueta(capa, "la tierra que tu robo condenó", 28, Vector2(0, 235))
	_titulo.modulate.a = 0.0
	_subtitulo.modulate.a = 0.0
	var tw := create_tween()
	tw.tween_interval(0.6)
	tw.tween_property(_titulo, "modulate:a", 1.0, 1.2)
	tw.parallel().tween_property(_subtitulo, "modulate:a", 0.8, 1.6)
	tw.tween_interval(2.2)
	tw.tween_property(_titulo, "modulate:a", 0.0, 1.0)
	tw.parallel().tween_property(_subtitulo, "modulate:a", 0.0, 1.0)
	var ayuda := _etiqueta(capa, "A/D mover   ·   Espacio saltar   ·   J atacar   ·   purifica el tótem", 22, Vector2(0, 1030))
	ayuda.modulate = Color(1, 1, 1, 0.55)


func _etiqueta(capa: CanvasLayer, texto: String, tam: int, pos: Vector2) -> Label:
	var l := Label.new()
	l.text = texto
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.size = Vector2(1920, tam * 1.5)
	l.position = pos
	l.add_theme_font_size_override("font_size", tam)
	l.add_theme_color_override("font_color", Color("f3e3b8"))
	l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	l.add_theme_constant_override("shadow_offset_y", 3)
	capa.add_child(l)
	return l


# ---------------------------------------------------------------- restauración

func _al_golpear_totem() -> void:
	_temblor = 14.0


func _restaurar() -> void:
	_temblor = 28.0
	_pirata.destello()
	var tw := create_tween()
	tw.tween_interval(0.35)
	tw.tween_method(func(v: float) -> void: _radio = v, 0.0, 2.6, 4.5).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
	_ceniza.emitting = false
	_chispas.emitting = false
	_motas.emitting = true
	var tw2 := create_tween()
	tw2.tween_interval(1.4)
	tw2.tween_callback(_textos_restaurada)
	tw2.tween_property(_titulo, "modulate:a", 1.0, 1.0)
	tw2.parallel().tween_property(_subtitulo, "modulate:a", 0.85, 1.4)
	tw2.tween_interval(2.5)
	tw2.tween_property(_titulo, "modulate:a", 0.0, 1.2)
	tw2.parallel().tween_property(_subtitulo, "modulate:a", 0.0, 1.2)


func _textos_restaurada() -> void:
	_titulo.text = "LA SABANA DESPIERTA"
	_subtitulo.text = "el pirata recupera su primer poder"


# ---------------------------------------------------------------- demo grabable

func _iniciar_demo() -> void:
	_pirata.usar_entrada_virtual = true
	_demo = [
		["esperar", 2.4],
		["ir", 1230.0],
		["saltar_hasta", 1440.0],
		["esperar", 0.35],
		["atacar", 0.0],
		["esperar", 0.5],
		["ir", 1600.0],
		["saltar_hasta", 1990.0],
		["esperar", 0.5],
		["ir", 2560.0],
		["saltar_hasta", 2790.0],
		["esperar", 0.3],
		["ir", 3100.0],
		["ir", 3540.0],
		["esperar", 0.3],
		["atacar", 0.0], ["esperar", 0.45],
		["atacar", 0.0], ["esperar", 0.45],
		["atacar", 0.0],
		["esperar", 5.5],
		["ir", 4700.0],
		["esperar", 1.5],
		["fin", 0.0],
	]
	_demo_activo = true


func _avanzar_demo(delta: float) -> void:
	if _demo.is_empty():
		return
	var paso: Array = _demo[0]
	var tipo: String = paso[0]
	var valor: float = paso[1]
	var e := {"eje": 0.0, "saltar": false, "atacar": false}
	var terminado := false
	_demo_t += delta
	match tipo:
		"esperar":
			terminado = _demo_t >= valor
		"ir":
			e["eje"] = signf(valor - _pirata.position.x)
			terminado = absf(valor - _pirata.position.x) < 14.0
		"saltar_hasta":
			e["eje"] = signf(valor - _pirata.position.x)
			e["saltar"] = _demo_t < 0.32
			terminado = absf(valor - _pirata.position.x) < 14.0 or (_demo_t > 0.2 and _pirata.is_on_floor())
		"atacar":
			e["atacar"] = _demo_t < 0.05
			terminado = _demo_t >= 0.06
		"fin":
			get_tree().quit()
			terminado = true
	_pirata.entrada_virtual = e
	if terminado:
		_demo.pop_front()
		_demo_t = 0.0
