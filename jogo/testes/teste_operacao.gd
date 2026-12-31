extends RefCounted
## Operacao stop depois dos finos. --teste=operacao   (com ecra: --teste=operacao fotos PASTA)
var t; var p; var o: Operacao; var c: Carro; var pasta := ""
func correr(teste, op) -> void:
	t = teste; p = t.principal; o = p.operacao; c = p.carro; p.jogar()
	if op.size() > 1: pasta = op[1]; RenderingServer.render_loop_enabled = true; p.hud.visible = true; p.painel.visible = true; p.set_process_unhandled_input(false); p.hora = 11.0
	print("-- para"); await para()
	print("-- foge"); await foge()
func foto(n: String) -> void: if pasta != "": await RenderingServer.frame_post_draw; p.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, n], .9)
func para() -> void:
	c.alvo_trav = 1; await t.passos(120); o.armar(); t.ok("fica a espera", o.estado == "espera" and o.falta >= 6 and o.falta <= 35, o.falta); o.falta = 0; await t.passos(3); t.ok("aparece a GNR", o.estado == "segue" and o.som.playing, o.estado)
	var viu := []; var x := 0; var riscos: int = 0; var ix0: int = p.efeitos.ix; var q0 := Vector3.ZERO; var recuo := 0.0
	while o.estado != "" and x < 14000:
		if viu.is_empty() or viu[-1] != o.estado: viu.append(o.estado); print("        %s aos %.1f s" % [o.estado, x / 120.0])
		if o.estado == "sai" and x % 60 == 0 and o.t > 2 and o.t < 2.6: await foto("sai")
		if o.estado == "mostra" and o.t > 1.9 and o.t < 1.91: await foto("palhaco")
		if o.estado == "mostra" and o.t > 3.4 and o.t < 3.41: await foto("palhaco2")
		if o.estado == "pede" and o.t > 1: await foto("pede"); o.tecla_f()
		if o.estado == "le" and o.t > 1.5 and o.t < 1.51: await foto("le")
		if o.estado == "agradece" and o.t > 3 and o.t < 3.01: await foto("agradece")
		if o.estado == "recua" and q0 == Vector3.ZERO: q0 = o.q.global_position
		if o.estado == "recua": recuo = maxf(recuo, o.q.global_position.distance_to(q0)); if o.t > 2.4 and o.t < 2.41: await foto("recua")
		if o.estado == "arranca" and o.t > 1.5 and o.t < 1.51: await foto("arranca")
		await t.passos(1); x += 1
	riscos = posmod(p.efeitos.ix - ix0, Efeitos.MAX); t.ok("passa por tudo e acaba", viu == ["segue"] + Operacao.CENA + ["arranca"] and o.estado == "", viu); t.ok("faz marcha atras", recuo > 8, recuo); t.ok("deixa borracha no chao", riscos > 30, riscos); t.ok("o transito volta", p.transito.ligado); t.ok("o carro do jogador ficou onde estava", c.linear_velocity.length() < .3)
func perto_do_dedo() -> void:
	if pasta == "": return
	p.set_process(false); var g: Transform3D = o.q.global_transform; p.cam.global_position = g * Vector3(-2.2, 1.9, 4.2); p.cam.look_at(g * Vector3(-.8, 1.3, 0)); p.cam.fov = 50; for i in 2: await t.get_tree().process_frame
	await foto("dedo_perto"); p.set_process(true)
func foge() -> void:
	var rt := PackedVector3Array(); var f := -c.global_transform.basis.z
	for a in [0.0, .6, -.6, 1.2, -1.2, PI]: rt = p.trab.rede.tracar(c.global_position, c.global_position + f.rotated(Vector3.UP, a) * 1500); if rt.size() > 1 and Rede.comprimento(rt) > 1300: break
	var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([14.0]), 3.0); var d0: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); await t._carregado(prc.pts[0]); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d0.x, -d0.z)); await t.passos(60); o.armar(); o.falta = .5; var s := 0.0; var viu := []; var x := 0; var dedo := false; var perto := 1e9
	var tirou := false
	while x < 12000:
		s = t._piloto(c, prc, s, 1.0); await t.passos(1); x += 1
		if o.estado != "" and (viu.is_empty() or viu[-1] != o.estado): viu.append(o.estado); print("        %s aos %.1f s" % [o.estado, x / 120.0])
		if o.estado == "goza": dedo = dedo or o.dedo.visible; if o._dedo_t > 3.0 and not tirou: tirou = true; await foto("dedo"); await perto_do_dedo()
		if o.estado == "goza": perto = minf(perto, o.q.global_position.distance_to(c.global_position))
		if o.estado == "" or s > prc.acum[-1] - 30: break
	t.ok("quem foge leva com o dedo", "goza" in viu and dedo and perto < 14, [viu, perto]); t.ok("e eles vao-se embora", o.estado == "", o.estado); o.acabar()
