class_name Totem
extends Node2D
## Tótem corrompido: tras GOLPES tajos se purifica y emite `purificado`.

signal golpeado
signal purificado

const GOLPES := 3
const ESCALA := 0.34
const VIOLETA := Color("b07cff")

var esta_purificado := false
var _golpes := 0
var _sprite: Sprite2D
var _aura: Sprite2D
var _ojos: Array[Sprite2D] = []


func _ready() -> void:
	var tex: Texture2D = load("res://arte/juego/totem.png")
	var alto := tex.get_height() * ESCALA

	_aura = Pirata.crear_brillo(Color.WHITE, 256)
	_aura.self_modulate = VIOLETA
	_aura.position = Vector2(0, -alto * 0.55)
	_aura.scale = Vector2(1.1, 1.9)
	_aura.modulate.a = 0.4
	add_child(_aura)

	_sprite = Sprite2D.new()
	_sprite.texture = tex
	_sprite.scale = Vector2.ONE * ESCALA
	_sprite.offset = Vector2(0, -tex.get_height() / 2.0)
	_sprite.modulate = Pirata.TINTA
	add_child(_sprite)

	for x in [-21.0, 21.0]:
		var ojo := Pirata.crear_brillo(Color.WHITE, 48)
		ojo.self_modulate = VIOLETA
		ojo.position = Vector2(x, -tex.get_height() + 118.0) * ESCALA
		ojo.scale = Vector2.ONE * 0.9
		add_child(ojo)
		_ojos.append(ojo)

	var zona := Area2D.new()
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(90, alto)
	forma.shape = rect
	forma.position = Vector2(0, -alto / 2.0)
	zona.add_child(forma)
	add_child(zona)


func _process(_delta: float) -> void:
	var t := Time.get_ticks_msec() / 1000.0
	var pulso := 0.85 + sin(t * (2.0 if esta_purificado else 5.0)) * 0.15
	for ojo in _ojos:
		ojo.modulate.a = pulso


func recibir_golpe(_atacante: Node) -> void:
	if esta_purificado:
		return
	_golpes += 1
	golpeado.emit()
	_sprite.modulate = Color(2.0, 1.6, 2.4)
	var tw := create_tween()
	tw.tween_property(_sprite, "modulate", Pirata.TINTA, 0.25)
	var base := _sprite.position
	var sacudida := create_tween()
	for i in 4:
		sacudida.tween_property(_sprite, "position", base + Vector2(randf_range(-9, 9), 0), 0.03)
	sacudida.tween_property(_sprite, "position", base, 0.03)
	if _golpes >= GOLPES:
		esta_purificado = true
		var tw2 := create_tween().set_parallel()
		for ojo in _ojos:
			tw2.tween_property(ojo, "self_modulate", Pirata.TURQUESA, 1.2)
		tw2.tween_property(_aura, "self_modulate", Pirata.TURQUESA, 1.5)
		tw2.tween_property(_aura, "scale", Vector2(1.4, 2.3), 1.5)
		purificado.emit()
