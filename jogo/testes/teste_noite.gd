extends RefCounted
## noite: luz dos candeeiros, janelas, lojas e recheio das ruas. Sem argumentos faz as contas (sem ecra). Com ecra, fotografa: "x,z,altura,olha_x,olha_z,olha_altura,hora" ou "carro,x,z,hora", para a pasta da variavel FOTOS.
func correr(t, op) -> void:
	if op.size(): await _fotos(t, op)
	else: await _contas(t)
func _fotos(t, op) -> void:
	var p = t.principal; var v: Viewport = t.get_viewport(); var pasta := OS.get_environment("FOTOS") if OS.has_environment("FOTOS") else "/tmp"; p.jogar(); p.jogando = false; p.hud.visible = false; p.painel.visible = false; p.transito.ligar(false); v.use_taa = false; p.carrega.visible = false; var i := 0
	for o in op:
		v.disable_3d = true; var a: PackedStringArray = o.split(","); var car := a[0] == "carro"; var x := float(a[1 if car else 0]); var z := float(a[2 if car else 1]); p.hora = float(a[3 if car else 6]); var y: float = p.mundo.altura(x, z); p.set_process(car)
		if car: var e: Dictionary = p.mundo.estrada_para(Vector2(x, z)); var s := -1.0 if a.size() > 4 else 1.0; p.carro.repor(e.p + Vector3(0, .35, 0), atan2(-e.dir.x * s, -e.dir.z * s)); x = e.p.x; z = e.p.z; p._cam(0, true)
		p.mundo.actualizar(Vector3(x, y, z), true)
		while p.mundo.pedidos.size(): await t.get_tree().process_frame; p.mundo.actualizar(Vector3(x, y, z), true)
		for k in 3: p.mundo.actualizar(Vector3(x, y, z), true)
		p.carro.luz = 1 if p.hora > 19.3 or p.hora < 7 else 0; await t.passos(50 if car else 4)
		if not car: p.set_process(false); p.cam.global_position = Vector3(x, y + float(a[2]), z); var q := Vector3(float(a[3]), 0, float(a[4])); q.y = p.mundo.altura(q.x, q.z) + float(a[5]); p.cam.look_at(q); p.cam.fov = 62
		p.cam.fov = float(a[7]) if a.size() > 7 else p.cam.fov; p._ceu(); p.mundo.luzes_publicas(Vector3(x, y, z), p.mundo.noite); v.disable_3d = false
		for k in 4: await t.get_tree().process_frame
		await RenderingServer.frame_post_draw; v.get_texture().get_image().save_jpg("%s/%d.jpg" % [pasta, i], .9); print("foto %d %s: %.2f Mtri, %d chamadas, %d MB" % [i, o, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576]); i += 1
func _contas(t) -> void:
	var p = t.principal; var m: Mundo = p.mundo
	t.ok("janelas: muitas ao serao, poucas de madrugada", Noite.janelas(21) > .5 and Noite.janelas(3) < .06 and Noite.janelas(23.99) < .2)
	t.ok("um ponto de luz por candeeiro", m.brilho.multimesh.instance_count == m.candeeiros.size(), m.candeeiros.size())
	p.hora = 21.0; p._ceu(); t.ok("a noite os candeeiros acendem", m.noite > .95 and m.brilho.visible, "%.2f" % m.noite); p.hora = 12.0; p._ceu(); t.ok("de dia estao apagados", m.noite < .01 and not m.brilho.visible and not m.luzes.any(func(l): return l.visible))
	t.ok("os carros das casas saem de dia", Noite.ca_esta("noite", 22) and not Noite.ca_esta("noite", 12) and Noite.ca_esta("dia", 12) and Noite.ca_esta("", 12))
	# nada do recheio em cima da faixa de rodagem: as caixas de choque e os carros parados medidos contra as ruas
	var n := 0; var mau := []; var ruas := {}
	for e in m.estradas:
		if e.c in ["track", "pedestrian", "service", "unknown"]: continue
		for k in e.p.size() - 1: var a := Vector2(e.p[k][0], e.p[k][2]); var b := Vector2(e.p[k + 1][0], e.p[k + 1][2]); var c := Vector2i((a / 64).floor()); ruas.get_or_add(c, []).append([a, b, float(e.w) / 2])
	var perto := func(q: Vector2, folga: float) -> bool:
		var c := Vector2i((q / 64).floor())
		for dx in range(-1, 2): for dz in range(-1, 2): for s in ruas.get(c + Vector2i(dx, dz), []): if Geometry2D.get_closest_point_to_segment(q, s[0], s[1]).distance_to(q) < s[2] + folga: return true
		return false
	for c: Vector2i in m.ha_bloco:
		var r := {}; var f := PackedVector3Array(); Recheio.ler(m, c, r, f)
		for i in range(0, f.size(), 3): n += 1; var q := f[i]; var s := Vector2(q.x + c.x * 256 - m.tam * .5 + 128, q.z + c.y * 256 - m.tam * .5 + 128); if perto.call(s, -.05): mau.append(s.round())
	t.ok("contentores, caixotes e pecas fora do alcatrao", n > 1000 and mau.is_empty(), "%d triangulos, %d mal: %s" % [n, mau.size(), mau.slice(0, 6)])
	var cs: Array = m.info["adereços"].filter(func(a): return a.t == "carro" and a.has("h")); mau = []
	for a in cs: for s in [-1.8, 0.0, 1.8]: var q := Vector2(a.x + sin(a.r) * s, a.z + cos(a.r) * s); if perto.call(q, .75): mau.append(q.round())
	t.ok("carros parados fora do alcatrao", cs.size() > 300 and mau.is_empty(), "%d carros, mal: %s" % [cs.size(), mau.slice(0, 6)])
