extends RefCounted
## As pessoas da vila. --teste=pessoas   (com ecra: --teste=pessoas fotos PASTA; numeros de varios sitios: --teste=pessoas conta)
var t; var p; var g: Pessoas
func correr(teste, op) -> void:
	t = teste; p = t.principal; g = p.pessoas; p.jogar(); p.transito.ligar(false)
	if op.size(): await call(op[0], op.slice(1))
func vai(q: Vector3, hora: float) -> void: var r: Dictionary = p.mundo.estrada_proxima(q, 60); q = r.p if r else q; await t._carregado(q); p.carro.repor(q + Vector3(0, .35, 0), atan2(-r.dir.x, -r.dir.z)); p.hora = hora; g.repovoar(); await t.passos(250)
func sitios() -> Array: var l := []; l.append_array(p.esplanada.sitios.map(func(s): return [s.n, s.o0])); return l
func conta(_op) -> void:
	var nomes := ["parado", "anda", "senta"]
	for s in sitios():
		if _op.size() and s[0] != _op[0]: continue
		for h in [3.0, 8.5, 13.0, 18.0]:
			await vai(s[1], h); var n0: int = g.np; g.us = 0; var c := {}; await t.passos(200)
			for x in g.vivas: var k := "%s %s" % [nomes[x.est], x.sitio.tipo if x.sitio else "rua"]; c[k] = c.get(k, 0) + 1
			print("%s %4.1f h  %d pessoas  %.0f us  %s" % [s[0], h, g.vivas.size(), float(g.us) / maxi(g.np - n0, 1), c])
			for k in g.cels: for s2 in g.cels[k].sitios: if s2.cad.size(): var d: Array = g.cels[k].gente.filter(func(x): return x.agenda[g._seg(x)][1] == s2 and x.agenda[g._seg(x)][2] >= 4); print("      %s: %d deviam estar sentados, %d a vista, %d sentados, mau %s" % [s2.nome, d.size(), d.filter(func(x): return x.vivo).size(), s2.cad.filter(func(c): return c.quem != null).size(), s2.mau])
		var tipos := {}; for k in g.cels: for s2 in g.cels[k].sitios: var q: Array = tipos.get_or_add(s2.tipo, [0, 0, 0, 0]); q[0] += 1; q[1] += int(s2.pronto); q[2] += int(s2.mau); q[3] += s2.cad.size()
		print("   sitios [total, vistos, maus, cadeiras]: ", tipos); var rm := 0; for r in g._rotas.values(): rm += int(r.mau)
		print(g.medo)
		print("   rotas %d, mas %d; gente %d" % [g._rotas.size(), rm, g.cels.values().reduce(func(a, k): return a + k.gente.size(), 0)])
## fotos PASTA sitio hora [dist altura angulo]: com ecra, a olhar para o sitio. Com o nome de um tipo ("cafe") usa o sitio desse tipo mais perto
func fotos(op) -> void:
	t.ceu_simples(); var nome: String = op[1]; var h := float(op[2]); var o := Vector3.ZERO
	for s in sitios(): if s[0] == nome: o = s[1]
	if "," in nome: o = Vector3(float(nome.get_slice(",", 0)), 0, float(nome.get_slice(",", 1)))
	await vai(o, h); await t.passos(240); var v: Array = g.vivas.duplicate(); print("vivas ", v.size())
	p.set_process(false); p.set_physics_process(false); p.hud.visible = false; p.painel.visible = false; p.carro.freeze = true
	if op.size() > 4: v = v.filter(func(z): return (z.sitio.tipo if z.sitio else "rua") == op[4] or op[4] == "senta" and z.est == Pessoas.SENTA)
	for k in mini(int(op[3]) if op.size() > 3 else 3, v.size()):      # de frente para os grupos mais diferentes
		v.sort_custom(func(a, b): return v.filter(func(z): return z.pos.distance_to(a.pos) < 9).size() > v.filter(func(z): return z.pos.distance_to(b.pos) < 9).size()); var x = v[0]; var f := Vector3(-sin(x.ang), 0, -cos(x.ang)).rotated(Vector3.UP, .6); var q: Vector3 = x.pos + f * 6.5
		for a in [0.0, .8, -.8, 1.6, -1.6, 2.6]: var w: Vector3 = x.pos + f.rotated(Vector3.UP, a) * 6.5; w.y = g._solo(w); if absf(w.y - x.pos.y) < 1.5 and g._raio(w + Vector3.UP * 1.9, x.pos + Vector3.UP * 1.3).is_empty(): q = w; break
		p.cam.global_position = q + Vector3.UP * 1.9; p.cam.look_at(x.pos + Vector3.UP * .9); p.cam.fov = 60; p.amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; p.amb.environment.ambient_light_color = Color(.55, .62, .72); p.amb.environment.ambient_light_energy = .5 if h > 7 and h < 19 else .1; p.mundo.actualizar(p.cam.global_position, true); for z in g.vivas: z.d2 = z.pos.distance_squared_to(p.cam.global_position)
		g._desenha(); RenderingServer.render_loop_enabled = true; for n in 4: await t.get_tree().process_frame
		t.get_viewport().get_texture().get_image().save_png("%s/%s_%s_%d.png" % [op[0], nome.replace(" ", ""), op[2], k]); print("foto ", k, " ", x.sitio.tipo if x.sitio else "rua", " ", x.pos); RenderingServer.render_loop_enabled = false; v = v.filter(func(z): return z.pos.distance_to(x.pos) > 12)
		if v.is_empty(): break
