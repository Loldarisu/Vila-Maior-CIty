extends RefCounted
## Carros do transito e estacionados: todos os modelos completos, leves, com o tamanho certo, sempre iguais no mesmo sitio e com luzes. Com "fotos PASTA": uma imagem de todos, de dia, e outra de noite
func correr(t, op: PackedStringArray) -> void:
	var p = t.principal; var tr: Transito = p.transito; Frota.preparar(); var n := func(m: Mesh) -> int: return m.surface_get_array_index_len(0) / 3
	t.ok("ha pelo menos 12 modelos, com carrinhas", Frota.lista.size() >= 12 and Frota.lista.any(func(f): return f.tipo == "carrinha"), Frota.lista.size())
	for f in Frota.lista:
		var id: String = f.id; var faltam := ["", "_parado", "_longe", "_rd", "_re"].filter(func(s): return not Frota.malhas.has(id + s))
		if faltam.size(): t.ok(id + " completo", false, faltam); continue
		var b: Mesh = Frota.malhas[id]; var c := b.get_aabb(); var perto: int = n.call(b) + 4 * n.call(Frota.malhas[id + "_rd"]); var longe: int = n.call(Frota.malhas[id + "_longe"])
		t.ok(id + " leve", perto < 6800 and longe < 1300 and b.get_surface_count() == 1, "%d triangulos perto, %d longe" % [perto, longe])
		t.ok(id + " do tamanho real", c.size.z > 3.5 and c.size.z < 5.5 and absf(c.size.z - (f.cauda - f.nariz)) < .25 and c.size.x > 1.55 and c.size.x < 2.6 and f.raio > .27 and f.raio < .37, c.size)
	var a := StaticBody3D.new(); var b := StaticBody3D.new(); var v := StaticBody3D.new(); var no := Node3D.new(); p.add_child(no); for k in [a, b, v]: no.add_child(k); k.position = Vector3(40, 0, 7)
	tr.vestir(a, 1); tr.vestir(b, 1); tr.vestir(v, 3); var ca := Frota.casca(a); var cb := Frota.casca(b)
	t.ok("no mesmo sitio, o mesmo carro e a mesma cor", ca.mesh == cb.mesh and ca.get_instance_shader_parameter("cor") == cb.get_instance_shader_parameter("cor"))
	t.ok("parado gasta uma malha perto e outra longe", a.find_children("*", "MeshInstance3D", true, false).size() == 2); t.ok("o numero 3 do mapa e carrinha", Frota.carrinha(Frota.casca(v).get_meta("frota"))); no.queue_free()
	var c := tr._novo_carro(); t.ok("a andar tem quatro rodas soltas e condutor", c.rodas.size() == 4 and c.malhas[0].get_instance_shader_parameter("quem").y == 1); c.alvo_v = 0; c.v = 5; tr._luzes(c, 1.0, false); var l: Vector3 = c.malhas[0].get_instance_shader_parameter("luz"); t.ok("de noite acende medios e travao", l.x == 1 and l.y == 1 and c.malhas[0].get_node("brilho").visible, l)
	tr._luzes(c, 0.0, false); t.ok("de dia apaga o clarao", not c.malhas[0].get_node("brilho").visible); c.queue_free()
	var vistos := {}; for k in 400: vistos[Frota.sortear(tr.rng)] = true
	t.ok("todos os modelos aparecem", vistos.size() == Frota.lista.size(), vistos.size())
