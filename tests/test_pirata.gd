extends GutTest
## Física básica del pirata sobre un suelo plano, usando la entrada virtual del modo demo.

var _pirata: Pirata


func before_each() -> void:
	var suelo := StaticBody2D.new()
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(4000, 100)
	forma.shape = rect
	forma.position = Vector2(0, 50)
	suelo.add_child(forma)
	add_child_autofree(suelo)
	_pirata = Pirata.new()
	_pirata.position = Vector2(0, -2)
	_pirata.usar_entrada_virtual = true
	add_child_autofree(_pirata)
	await wait_physics_frames(10)


func test_se_queda_en_el_suelo() -> void:
	assert_true(_pirata.is_on_floor())


func test_camina_a_la_derecha() -> void:
	_pirata.entrada_virtual = { "eje": 1.0 }
	await wait_physics_frames(30)
	assert_gt(_pirata.position.x, 100.0)
	assert_almost_eq(_pirata.velocity.x, Pirata.VELOCIDAD, 1.0)


func test_salta_y_vuelve_a_caer() -> void:
	_pirata.entrada_virtual = { "saltar": true }
	await wait_physics_frames(10)
	assert_false(_pirata.is_on_floor(), "debería estar en el aire")
	assert_lt(_pirata.position.y, -50.0)
	_pirata.entrada_virtual = { }
	await wait_physics_frames(90)
	assert_true(_pirata.is_on_floor(), "debería haber aterrizado")


func test_soltar_salto_lo_acorta() -> void:
	_pirata.entrada_virtual = { "saltar": true }
	await wait_physics_frames(3)
	_pirata.entrada_virtual = { }
	var altura_min := 0.0
	for i in 60:
		await wait_physics_frames(1)
		altura_min = minf(altura_min, _pirata.position.y)
	# un salto completo sube ~240 px; uno cortado debe quedarse claramente por debajo
	assert_gt(altura_min, -150.0)


func test_corriendo_usa_la_carrera_dibujada() -> void:
	var correr := _pirata.get_node("Correr") as Sprite2D
	var rig := _pirata.get_node("Rig") as Node2D
	assert_false(correr.visible, "quieto se ve el rig")
	assert_true(rig.visible)
	_pirata.entrada_virtual = { "eje": -1.0 }
	await wait_physics_frames(30)
	await wait_process_frames(2)
	assert_true(correr.visible, "corriendo se ve la hoja de correr")
	assert_false(rig.visible)
	assert_true(correr.flip_h, "corre hacia la izquierda: el dibujo se voltea")
	_pirata.entrada_virtual = { }
	await wait_physics_frames(30)
	await wait_process_frames(2)
	assert_false(correr.visible, "al pararse vuelve el rig")
