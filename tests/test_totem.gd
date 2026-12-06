extends GutTest
## El tótem corrompido se purifica tras Totem.GOLPES tajos, y solo una vez.


func _crear_totem() -> Totem:
	var totem := Totem.new()
	add_child_autofree(totem)
	return totem


func test_no_se_purifica_antes_de_tiempo() -> void:
	var totem := _crear_totem()
	watch_signals(totem)
	for i in Totem.GOLPES - 1:
		totem.recibir_golpe(null)
	assert_false(totem.esta_purificado)
	assert_signal_emit_count(totem, "golpeado", Totem.GOLPES - 1)
	assert_signal_not_emitted(totem, "purificado")


func test_se_purifica_con_el_ultimo_golpe() -> void:
	var totem := _crear_totem()
	watch_signals(totem)
	for i in Totem.GOLPES:
		totem.recibir_golpe(null)
	assert_true(totem.esta_purificado)
	assert_signal_emit_count(totem, "purificado", 1)


func test_golpes_extra_no_repiten_la_purificacion() -> void:
	var totem := _crear_totem()
	watch_signals(totem)
	for i in Totem.GOLPES + 3:
		totem.recibir_golpe(null)
	assert_signal_emit_count(totem, "purificado", 1)
	assert_signal_emit_count(totem, "golpeado", Totem.GOLPES)
