extends Node
## Testes automaticos: godot --headless --path jogo --fixed-fps 120 -- --teste=fisica|rota|jogo|provas|garagem|transito|fluxo   (com ecra: fotos|menus)
## CARRO=0..13 escolhe o carro da garagem; PISO=3 faz o teste de fisica em terra (os limites sao os do asfalto); QUAL=0..3 a qualidade
var principal; var manda := false
func comecar(args: PackedStringArray) -> void:
	var t := args[0].get_slice("=", 1); var op := args.slice(1); manda = true; await call(t, op); get_tree().quit(int(falhas > 0))
var falhas := 0
func _ready() -> void:
	if OS.has_environment("SEM_3D"): get_viewport().disable_3d = true      # so com Vulkan sem placa grafica: ai o render_loop_enabled nao poupa nada
	if OS.has_environment("SEM_AQUECER"): Aquecer.feito = true      # imagens dos ecras: salta a preparacao dos materiais
	RenderingServer.render_loop_enabled = OS.has_environment("AQUECE"); principal.d.qualidade = int(OS.get_environment("QUAL")) if OS.has_environment("QUAL") else 2; for c in Garagem.CARROS: principal.gar.meus[c.id] = principal.gar._novo(); principal.gar.meus[c.id].cor = c.get("cor", 0)
	principal.gar.atual = Garagem.CARROS[int(OS.get_environment("CARRO"))].id
	if OS.has_environment("PECAS"): var v := OS.get_environment("PECAS").split("."); principal.gar.xp = 999999; for t in Pecas.TIPOS.size(): principal.gar.por_peca(t, int(v[t * 2]), int(v[t * 2 + 1]), 999999)      # PECAS=4.2.3.0.3.0.3.0.2.0: conjunto montado (ver pecas.gd)
	principal.d.transito = int(OS.get_environment("TRANS")); principal.atualizar_carro(); principal.aplicar(); principal.mundo.raio = 900.0; get_viewport().use_taa = false
func ok(nome: String, c: bool, v = "") -> void: print(("  OK    " if c else "  FALHA ") + nome + "  " + str(v)); falhas += int(not c)
func passos(n: int) -> void: for i in n: await get_tree().physics_frame
## foto: x,z,altura,rumo(graus),inclinacao,hora  | "carro",camara,hora
func fotos(op: PackedStringArray) -> void:
	var p = principal; var i := 0; p.hud.visible = OS.has_environment("HUD"); p.painel.visible = false
	for o in op:
		var a := o.split(","); await passos(20)
		if a[0] == "em":      # em,x,z,camara,hora,orbita: carro na estrada mais proxima
			p.jogando = false; p.carro.repor(Vector3(float(a[1]), p.mundo.altura(float(a[1]), float(a[2])), float(a[2])), deg_to_rad(float(a[6]) if a.size() > 6 else 0.0)); p._repor_estrada(); p.mundo.actualizar(p.carro.global_position, true)
			while p.mundo.pedidos.size(): await get_tree().process_frame; p.mundo.actualizar(p.carro.global_position, true)
			for k in 3: p.mundo.actualizar(p.carro.global_position, true)
			p.carro.alvo_trav = .4; await passos(60); a = PackedStringArray(["carro", a[3], a[4], a[5]])
		if a[0] == "acao":      # acao,x,z,hora,tipo: derrapagem, transito ou mossa, fotografados em andamento
			Engine.max_physics_steps_per_frame = 40; RenderingServer.render_loop_enabled = false; p.hora = float(a[3]); p.jogar(); var c: Carro = p.carro; c.repor(Vector3(float(a[1]), p.mundo.altura(float(a[1]), float(a[2])), float(a[2])), 0); p._repor_estrada(); p.set_process(true); await passos(30)
			while p.mundo.pedidos.size(): await get_tree().process_frame; p.mundo.actualizar(c.global_position, true)
			p.mundo.actualizar(c.global_position, true)
			if a[4] == "queima": p.jogando = false; c.alvo_trav = 1; c.alvo_acel = 1; for k in 160: await passos(1); p.efeitos.passo(1 / 120.0); p.cam.passo(1 / 120.0)
			if a[4] == "drift": p.jogando = false; c.alvo_trav = 0; for k in 520: p.efeitos.passo(1 / 120.0); c.alvo_acel = 1.0; c.guiar(0.0 if k < 330 else .9, 1 / 120.0, false); c.mao = 1.0 if k > 345 and k < 400 else 0.0; await passos(1); p.cam.passo(1 / 120.0)
			if a[4] == "mossa": c.bater(Vector3(-.4, .55, -2.0), Vector3(0, 0, 1), 9.0); c.bater(Vector3(.9, .6, .3), Vector3(-1, 0, 0), 7.0); p.jogando = false; for k in 900: if p.efeitos.malha.mesh == p.efeitos.orig: p.efeitos.passo(.1); OS.delay_msec(20); await get_tree().process_frame
			if a[4] == "mossa": for e in [0, 1, 2, 3]: var f: GPUParticles3D = p.efeitos.fumo[e]; f.emitting = e > 1; f.amount_ratio = 1; f.preprocess = 1.0; f.global_position = c.rodas[e].contacto + Vector3(0, .12, 0); f.process_material.color = Color(.86, .87, .89, .95); f.restart()
			if a[4] == "transito": p.transito.maximo = 20; p.transito.repovoar(); for k in 900: await passos(1)
			if a[4] == "transito":
				var z: Array = p.transito.carros.filter(func(x): return x.visible); z.sort_custom(func(u, w): return u.global_position.distance_to(c.global_position) < w.global_position.distance_to(c.global_position)); var u: Node3D = z[0]; print("transito ", z.size(), " mais perto ", u.global_position.distance_to(c.global_position)); p.jogando = false; p.set_process(false); for r in p.transito.carros: r.freeze = true
				p.cam.global_transform = u.global_transform * Transform3D(Basis(), Vector3(3.5, 1.9, -6.5)); p.cam.look_at(u.global_position + Vector3(0, .6, 0)); p.cam.fov = 55; p.mundo.actualizar(p.cam.global_position, true)
			else:
				if a[4] == 'mossa': RenderingServer.render_loop_enabled = true; for k in 9: await get_tree().process_frame
				print('mossa ', p.efeitos.malha.mesh != p.efeitos.orig, ' ', c.zonas); p._cam(0, true); p.cam.orb = Vector2(deg_to_rad(float(a[5]) if a.size() > 5 else 0.0), 0); p.cam.orb_t = 99
		elif a[0] == "carro": p._cam(int(a[1]), true); p.hora = float(a[2]); p.hud.visible = OS.has_environment("HUD"); p.carro.luz = 1 if p.hora > 19.5 or p.hora < 7 else 0; p.cam.orb = Vector2(deg_to_rad(float(a[3]) if a.size() > 3 else 0.0), 0); p.cam.orb_t = 99
		else:
			p.set_process(false); p.hora = float(a[5]); var x := float(a[0]); var z := float(a[1]); p.cam.global_position = Vector3(x, p.mundo.altura(x, z) + float(a[2]), z); p.cam.rotation = Vector3(deg_to_rad(float(a[4])), deg_to_rad(-float(a[3])), 0); p.cam.fov = 62; p._ceu(); p.mundo.luzes_publicas(p.cam.global_position, p.mundo.noite); p.mundo.actualizar(p.cam.global_position, true)
			while p.mundo.pedidos.size(): await get_tree().process_frame; p.mundo.actualizar(p.cam.global_position, true)
			p.mundo.actualizar(p.cam.global_position, true)
		RenderingServer.render_loop_enabled = true
		for k in 4: await get_tree().process_frame
		await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_jpg("/tmp/foto_%d.jpg" % i, .9); print("foto ", i, " ", Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, " Mtri ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " chamadas ", int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576), " MB VRAM"); i += 1; p.set_process(true)
const LIM := {xf17 = [-1.0, .01, 84, 98, .80, 1.10], ktm = [4.0, 6.5, 135, 160, .85, 1.10], mini = [8.8, 11.2, 172, 200, .85, 1.10], polo = [11.3, 14.6, 152, 178, .78, 1.02], canidio = [7.0, 9.0, 202, 226, .88, 1.12], serie1 = [8.0, 10.2, 192, 220, .85, 1.12], f20 = [7.8, 9.8, 198, 224, .90, 1.16], corsaa = [15.5, 19.5, 135, 152, .78, .98], golf = [6.2, 8.2, 215, 245, .88, 1.12], s2000 = [5.6, 7.0, 230, 255, .95, 1.20], punto = [10.4, 13.4, 160, 186, .80, 1.06], m2 = [4.3, 5.6, 245, 285, 1.0, 1.2], clio = [11.5, 14.5, 155, 180, .80, 1.02], lancia = [4.0, 6.0, 190, 225, .88, 1.10], leon = [6.8, 8.4, 215, 240, .90, 1.12], r34 = [4.7, 6.0, 240, 275, 1.0, 1.22], vale = [8.0, 11.0, 180, 215, .80, 1.05], golf3 = [7.6, 9.8, 188, 215, .85, 1.08], a45 = [3.8, 5.2, 240, 300, 1.0, 1.25], supra = [4.4, 6.0, 245, 285, 1.0, 1.25]}
func fisica(_op) -> void:
	var c: Carro = principal.carro; var m: Mundo = principal.mundo; c.alvo_trav = .35; await passos(240); ok("repousa sobre as 4 rodas", c.rodas.all(func(r): return r.toca), "vel %.3f m/s" % c.linear_velocity.length()); ok("parado sem escorregar", c.linear_velocity.length() < .05, "%.3f m/s" % c.linear_velocity.length()); var pf: float = (c.rodas[0].fz + c.rodas[1].fz) / maxf(1, c.rodas.reduce(func(a, r): return a + r.fz, 0.0)); ok("peso dianteiro como nos dados", absf(pf - c.d.peso_frente) < .04, "%.1f%%" % (pf * 100))
	# pista plana virtual para medir desempenho puro
	var alt := m.alt.duplicate(); m.alt.fill(500.0); var sup := m.sup.duplicate(); m.sup.fill(int(OS.get_environment("PISO")) if OS.has_environment("PISO") else 1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	c.repor(Vector3(0, 500.1, 1900), 0); c.alvo_trav = 0; await passos(120); c.alvo_acel = 1; var t := 0.0; var t100 := 0.0; var p0 := c.global_position; var t400 := 0.0
	while t < 45:
		await get_tree().physics_frame; t += 1 / 120.0
		if t100 == 0 and c.vel > 27.78: t100 = t
		if t400 == 0 and c.global_position.distance_to(p0) > 400: t400 = t
		if c.global_position.z < -1850: c.global_position.z = 1900
	var L: Array = LIM[principal.gar.atual]; ok("0-100 km/h entre %.1f e %.1f s" % [L[0], L[1]], t100 > L[0] and t100 < L[1], "%.2f s" % t100); ok("velocidade maxima %d-%d km/h" % [L[2], L[3]], c.vel * 3.6 > L[2] and c.vel * 3.6 < L[3], "%.0f km/h aos 45 s" % (c.vel * 3.6)); print("        0-400 m: %.2f s" % t400)
	for modo in [true, false]:
		c.abs_on = modo; c.repor(Vector3(0, 500.05, 1800), 0); c.linear_velocity = Vector3(0, 0, -27.78)
		for r in c.rodas: r.w = 27.78 / c.d.raio
		c.mudanca = 4; c.we = 250; c.alvo_acel = 0; await passos(6); var q := c.global_position; c.alvo_trav = 1; t = 0
		while c.vel > .3 and t < 9: await get_tree().physics_frame; t += 1 / 120.0
		var dd := c.global_position.distance_to(q); ok("travagem 100-0 %s ABS" % ("com" if modo else "sem"), dd > 29 and dd < (44 if modo else 58), "%.1f m, desvio %.2f m" % [dd, c.global_position.x]); c.alvo_trav = 0
	c.abs_on = true; c.repor(Vector3(0, 500.05, 0), 0); c.linear_velocity = Vector3(0, 0, -22)
	for r in c.rodas: r.w = 22 / c.d.raio
	c.mudanca = 3; c.we = 300; var gm := 0.0; c.alvo_acel = .45
	for k in 480: c.alvo_dir = minf(k / 240.0, 1) * .30; await get_tree().physics_frame; gm = maxf(gm, absf(c.acel_g.x))
	ok("aceleracao lateral %.2f-%.2f g" % [L[4], L[5]], gm > L[4] and gm < L[5], "%.2f g" % gm); ok("nao capota em curva", c.global_transform.basis.y.y > .9, "inclinacao %.1f graus" % rad_to_deg(acos(c.global_transform.basis.y.y)))
	await _manobras(c); m.alt = alt; m.sup = sup
func _lancar(c: Carro, v: float, mu: int) -> void:
	c.repor(Vector3(0, 500.05, 500), 0); c.linear_velocity = Vector3(0, 0, -v); c.angular_velocity = Vector3.ZERO; c.alvo_acel = 0; c.alvo_trav = 0; c.mao = 0; c.mudanca = mu
	for r in c.rodas: r.w = v / c.d.raio
	c.we = v / c.d.raio * c.d.caixa[mu - 1] * c.d.final; await passos(10)
## sensacao de conducao: mergulho, rolamento, volante a varias velocidades, travao de mao, drift e recuperacao, sempre pela funcao do teclado
func _manobras(c: Carro) -> void:
	var dt := 1 / 120.0; c.auto = true; c.solto = true; c.esc_on = true; c.tc_on = true
	await _lancar(c, 25, 4); var mg := 0.0; c.alvo_trav = 1
	for i in 100: c.guiar(0, dt, false); await passos(1); mg = maxf(mg, rad_to_deg(asin(c.global_transform.basis.z.y)))
	ok("mergulha ao travar 0,5 a 4 graus", mg > .5 and mg < 4, "%.1f graus" % mg)      # medido a partir do carro nivelado
	for v in [14.0, 22.0, 33.0, 45.0]:      # tecla a fundo durante 1,6 s e depois largar
		await _lancar(c, v, 3 if v < 20 else 4 if v < 30 else 5); var bm := 0.0; var rm := 0.0; var gm := 0.0
		for i in 190: c.guiar(1, dt, false); c.alvo_acel = .3; await passos(1); bm = maxf(bm, absf(c.beta)); rm = maxf(rm, rad_to_deg(asin(absf(c.global_transform.basis.x.y)))); gm = maxf(gm, absf(c.acel_g.x) if i > 40 else 0.0)
		var y0 := c.global_rotation.y; for i in 150: c.guiar(0, dt, false); c.alvo_acel = .2; await passos(1)
		ok("volante a fundo a %.0f km/h" % (v * 3.6), bm < .5 and gm > .5 and absf(c.beta) < .06 and c.global_transform.basis.y.y > .97, "%.2f g, rola %.1f, deriva max %.0f e no fim %.0f graus" % [gm, rm, rad_to_deg(bm), rad_to_deg(c.beta)])
	for v in [30.0]:      # zigue-zague rapido
		await _lancar(c, v, 4); var bm := 0.0
		for i in 480: c.guiar(1 if int(i / 60) % 2 else -1, dt, false); c.alvo_acel = .4; await passos(1); bm = maxf(bm, absf(c.beta))
		ok("zigue-zague a 108 km/h sem perder o carro", bm < .6 and c.vel > 15, "deriva max %.0f graus, sai a %.0f km/h" % [rad_to_deg(bm), c.vel * 3.6])
	await _lancar(c, 16, 2); var a0 := c.global_rotation.y; var giro := 0.0; var ant := a0
	for i in 200: c.guiar(1, dt, false); c.mao = 1.0 if i < 110 else 0.0; await passos(1); giro += wrapf(c.global_rotation.y - ant, -PI, PI); ant = c.global_rotation.y
	ok("travao de mao vira o carro", absf(giro) > .9 and absf(giro) < 4.2, "%.0f graus em 1,7 s" % rad_to_deg(giro)); c.mao = 0
	# drift: entra com o travao de mao e aguenta com o acelerador e pequenos toques
	await _lancar(c, 17, 2); var td := 0.0; var piao := false; var bs := 0.0; var n := 0
	for i in 720:
		var b := absf(c.beta); var s := 1.0 if b < .42 else 0.0 if b < .6 else -.6; c.mao = 1.0 if i < 60 else 0.0; c.alvo_acel = 0.0 if i < 60 else 1.0 if b < .55 else .5; c.guiar(s, dt, false); await passos(1); td += dt * float(b > .17); piao = piao or absf(c.beta) > 1.4; bs += b; n += 1
	print("        drift: %.1f s de 6 com mais de 10 graus, media %.0f graus, piao: %s, sai a %.0f km/h" % [td, rad_to_deg(bs / n), "sim" if piao else "nao", c.vel * 3.6]); if principal.gar.atual == "s2000": ok("aguenta o drift mais de 3 s sem piao", td > 3 and not piao)
	for i in 240: c.guiar(0, dt, false); c.alvo_acel = 0; await passos(1)
	ok("endireita sozinho ao largar tudo", absf(c.beta) < .08 or c.vel < 3, "%.1f graus" % rad_to_deg(c.beta))
	c.repor(Vector3(0, 501.2, 500), 0); c.global_transform.basis = Basis(Vector3.BACK, PI)
	for i in 240: await passos(1); if OS.has_environment("TRACO") and i % 20 == 0: print("   v ", c.global_position.y, " ", c.linear_velocity, " up ", c.global_transform.basis.y.y)
	ok("capotado pousa no chao sem o atravessar", c.global_position.y > 499.9 and c.global_position.y < 502.5 and c.linear_velocity.length() < .6, "altura %.2f m, %.2f m/s" % [c.global_position.y - 500, c.linear_velocity.length()]); await passos(200); ok("o jogo endireita o carro capotado", c.global_transform.basis.y.y > .9); c.reparar()

## conduz sozinho por estradas do mapa, para apanhar buracos, degraus e quedas
func rota(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; c.auto = true; var viz := {}
	for i in m.estradas.size():
		if m.estradas[i].s == 3: continue
		for k in m.estradas[i].k:
			if not viz.has(int(k)): viz[int(k)] = []
			viz[int(k)].append(i)
	var est := []      # eixos com pontos de 3 em 3 metros, para o piloto nao cortar curvas
	for e0 in m.estradas:
		var q := []; var pp: Array = e0.p
		for a in pp.size() - 1:
			var A := Vector3(pp[a][0], pp[a][1], pp[a][2]); var B := Vector3(pp[a + 1][0], pp[a + 1][1], pp[a + 1][2]); var ns := maxi(1, int(A.distance_to(B) / 3.0))
			for b in ns: var C := A.lerp(B, float(b) / ns); q.append([C.x, C.y, C.z])
		q.append(pp[-1]); var e1: Dictionary = e0.duplicate(); e1.p = q; est.append(e1)
	if op.size() > 3: c.repor(Vector3(float(op[2]), m.altura(float(op[2]), float(op[3])), float(op[3])), 0); await _carregado(c.global_position); principal._repor_estrada(); await passos(60)
	var at := m.estrada_proxima(c.global_position); var i: int = at.i; var dirp := 1 if at.dir.dot(-c.global_transform.basis.z) > 0 else -1; var k := 0; var man := 0; var inv := 0; var re := 0.0; var pos_man := Vector3.INF; var bd := 1e9
	for a in est[i].p.size():
		var dd := Vector2(est[i].p[a][0] - c.global_position.x, est[i].p[a][2] - c.global_position.z).length()
		if dd < bd: bd = dd; k = a
	var T := float(op[0]) if op.size() else 240.0; var t := 0.0; var presos := 0; var par := 0.0; var visto := {}; var maxg := 0.0; var ncap := 0; var rng := RandomNumberGenerator.new(); rng.seed = int(op[1]) if op.size() > 1 else 1; var ur := {}
	while t < T:
		await get_tree().physics_frame; t += 1 / 120.0; var e = est[i]; var pts: Array = e.p; ur[e.n] = 1; var alvo := Vector3(pts[k][0], pts[k][1], pts[k][2]); var olh := 4.0 + absf(c.vel) * .42
		while Vector2(alvo.x - c.global_position.x, alvo.z - c.global_position.z).length() < olh:
			k += dirp
			if k < 0 or k >= pts.size():
				var no: int = int(e.b if dirp > 0 else e.a); var ops: Array = viz.get(no, []).filter(func(q): return q != i and not (m.estradas[q].o and int(m.estradas[q].a) != no)); ops.sort_custom(func(a, b): return visto.get(a, 0) < visto.get(b, 0)); var i2: int = ops[0] if ops.size() else i; visto[i2] = visto.get(i2, 0) + 1; e = est[i2]; pts = e.p; var u := Vector3(alvo)
				if i2 == i: dirp = -dirp; k = clampi(k, 0, pts.size() - 1)
				else:       # o cruzamento pode ficar a meio do segmento: entrar no ponto mais proximo
					k = 0; var bk := 1e9
					for a in pts.size():
						var dk := Vector2(pts[a][0] - u.x, pts[a][2] - u.z).length()
						if dk < bk: bk = dk; k = a
					dirp = -1 if k >= pts.size() - 2 else 1 if (k <= 1 or e.o or rng.randf() < .5) else -1
				i = i2
			alvo = Vector3(pts[k][0], pts[k][1], pts[k][2])
			if not m.no_mapa(alvo.x, alvo.z, 58): dirp = -dirp; k = clampi(k + dirp * 3, 0, pts.size() - 1); break
		var l := c.global_transform.affine_inverse() * alvo; var ang := atan2(l.x, -l.z); c.alvo_dir = clampf(ang * 1.7, -1, 1); var vm := clampf(13.5 - absf(ang) * 16, 2.8, 13.5); c.alvo_acel = clampf((vm - c.vel) * .4, 0, .8); c.alvo_trav = clampf((c.vel - vm - 1) * .25, 0, .8)
		if OS.has_environment("TECLADO") and re <= 0:      # como quem joga: teclas todas a fundo ou largadas
			vm = clampf(19 - absf(ang) * 24, 4, 19); c.alvo_acel = float(c.vel < vm); c.alvo_trav = float(c.vel > vm + 2.5); c.guiar(signf(ang) if absf(ang) > .05 else 0.0, 1 / 120.0, false)
			var bg := rad_to_deg(absf(c.beta)) if c.vel > 5 else 0.0; set_meta("bm", maxf(get_meta("bm", 0.0), bg)); set_meta("bt", get_meta("bt", 0.0) + float(bg > 6) / 120)
		if t > 1.0 and absf(c.acel_g.y) > 2.0 and OS.has_environment("TRACO"): print("PANCADA %.1f g t %.2f em %s a %.0f km/h comp %s sup %s dano %.2f chao %.2f" % [c.acel_g.y, t, c.global_position.snapped(Vector3.ONE * .1), c.vel * 3.6, c.rodas.map(func(q): return snappedf(q.comp, .01)), c.rodas.map(func(q): return q.sup), c.dano, m.altura(c.global_position.x, c.global_position.z)])
		maxg = maxf(maxg, absf(c.acel_g.y) if t > 1.0 and absf(c.vel) > 1.0 else 0.0)
		par = par + 1 / 120.0 if absf(c.vel) < .5 else 0.0
		if re > 0:       # manobra: recuar com a direccao ao contrario, como faria uma pessoa
			re -= 1 / 120.0; c.mudanca = -1; c.alvo_trav = 0; c.alvo_acel = .35 if c.vel > -2.2 else 0.0; c.alvo_dir = -clampf(ang * 1.7, -1, 1); par = 0
		elif par > 1.2 and pos_man.distance_to(c.global_position) > 3.0: man += 1; re = 3.2; pos_man = c.global_position
		elif c.mudanca == -1 and re <= 0: c.mudanca = 1
		if absf(ang) > 1.9 and re <= 0:
			inv += 1; var w2 := c.global_transform.basis.z; var en := m.estrada_proxima(c.global_position); var pe: Vector3 = en.p if en.has("p") else c.global_position
			c.repor(Vector3(pe.x, m.altura(pe.x, pe.z) + .3, pe.z) if absf(pe.y - c.global_position.y) < 2 and en.d < 14 else c.global_position, atan2(-w2.x, -w2.z)); continue
		if fmod(t,1.0) < 1/120.0 and OS.has_environment("TRACO"): print("T %.0f pos %.0f %.0f v %.1f alvo %.0f %.0f k %d/%d d%d i%d %s ang %.1f rpm %.0f w %s fz %s sup %s dir %.2f" % [t, c.global_position.x, c.global_position.z, c.vel, alvo.x, alvo.z, k, pts.size(), dirp, i, e.n, ang, c.rpm, c.rodas.map(func(q): return snappedf(q.w, .1)), c.rodas.map(func(q): return int(q.fz)), c.rodas.map(func(q): return q.sup), c.alvo_dir])
		if par > 5: presos += 1; var pr := m.estrada_proxima(c.global_position); print("  preso em ", c.global_position.round(), " a ", snappedf(pr.get("d", 99), .1), " m do eixo; largura ", e.w, "; toca em ", c.get_colliding_bodies().size(), " (", c.get_colliding_bodies().map(func(q): return q.name + "/" + str(q.get_parent().name)), ") alvo ", alvo.round(), " mud ", c.mudanca, " ac ", snappedf(c.acel, .1), " ", e.n, " via ", e.c, " up ", c.global_transform.basis.y.y); par = 0; var f := Vector3(pts[clampi(k + dirp, 0, pts.size() - 1)][0], 0, pts[clampi(k + dirp, 0, pts.size() - 1)][2]) - Vector3(pts[k][0], 0, pts[k][2]); c.repor(alvo + Vector3(0, .5, 0), atan2(-f.x, -f.z) if f.length() > .1 else 0.0)
		if c.global_transform.basis.y.y < .3: ncap += 1; c.repor(alvo + Vector3(0, .5, 0), 0)
	c._t_med()
	print("  %.1f km em %d ruas; dano %.2f; consumo medio %.1f L/100" % [c.dist / 1000, ur.size(), c.dano, c.gasto / maxf(c.dist, 1) * 1e5]); print("  teclado: escorrega ate %.0f graus, %.1f s acima de 6" % [get_meta("bm", 0.0), get_meta("bt", 0.0)]); print("  manobras de marcha atras: ", man, "; inversoes de marcha: ", inv); ok("sem ficar preso", presos <= 1, presos); ok("sem capotar", ncap == 0, ncap); ok("sem quedas no vazio", c.global_position.y > m.altura(c.global_position.x, c.global_position.z) - 1); ok("impactos verticais < 4 g", maxg < 4, "%.1f g" % maxg)

func luz(_op) -> void:
	var p = principal; p.hora = 22.0; p.carro.repor(Vector3(-902, p.mundo.altura(-902, 552), 552), 0); await passos(30); for k in 5: await get_tree().process_frame
	print("noite ", p.mundo.noite, " cand ", p.mundo.candeeiros.size()); for l in p.mundo.luzes.slice(0, 3): print(l.visible, " ", l.global_position, " ", l.light_energy, " ", p.carro.global_position, " chao ", p.mundo.altura(l.global_position.x, l.global_position.z), " ", -l.global_transform.basis.z)

## fotografa os menus, o mapa, um trabalho e uma corrida
func menus(op) -> void:
	var p = principal; p.fps_v = true; p.fps_l.visible = true; RenderingServer.render_loop_enabled = true; var t: Trabalhos = p.trab; var i := 0
	for q in (op if op.size() else ["inicio", "novo", "def", "mapa", "corridas", "trabalho", "corrida", "garagem", "melhorias", "pintura", "contra", "drift", "estaciona", "resultado"]):
		match q:
			"inicio": p.hora = 18.2; p.para_inicio()
			"novo", "carregar", "def": p.para_inicio(); p.menus.mostrar(q)
			"pausa", "guardar", "controlos", "creditos": p.hora = 17.0; p.jogar(); await passos(90); p.pausa(); await get_tree().create_timer(1.2, true, false, true).timeout; p.menus.mostrar("raiz" if q == "pausa" else q)
			"mapa": p.hora = 10.0; p.jogar(); p.abrir_mapa(true); p.mapa.sel = t.lista[0]; p.mapa._ficha(); t.ir_para(t.lista[0].paragens[0].p, "x"); p.mapa.zoom = .42; p.mapa.centro = Vector2.ZERO
			"saltar": p.hora = 10.0; p.jogar(); t.limpar_destino(); p.mapa.sitios = [{n = "Talho", x = -1500, z = 300}]; p.abrir_mapa(true); p.mapa._por_ponto(Vector2(-1500, 300), ""); p.mapa.zoom = 1.2; p.mapa.centro = p.mapa.ponto
			"corridas": p.hora = 22.0; p.jogar(); t.limpar_destino(); p.abrir_mapa(true); p.mapa.sel = t.provas[3]; p.mapa._ficha(); p.mapa.zoom = .55; p.mapa.centro = Vector2(300, 0)
			"garagem", "melhorias", "pintura", "jantes", "pecas":
				p.hora = 17.0; p.jogar(); t.dinheiro = 26400; p.gar.meus = {vale = p.gar._novo()}; p.gar.atual = "vale"; p.gar.xp = 1100; p.pausa(); p.menus.aba = "carros" if q == "garagem" else q; p.menus.antes = p.gar.atual; p.menus.mostrar("garagem")
				if q == "jantes": p.menus._ver_jante(8, 0); await passos(40)
				if q == "pecas":      # VER=tipo de peca a mostra (0 a 4), com o conjunto todo por comprar
					p.menus.tipo_p = int(OS.get_environment("VER")); p.menus.ver_p = p.gar.pecas(); for k in [[4, 2, 0], [2, 2, 0], [3, 2, 0], [1, 2, 0], [0, 4, 2]]: p.menus._ver_peca(k[0], k[1], k[2])
					await passos(40)
				if q == "garagem": p.menus._ver_carro("m2" if OS.get_environment("VER") == "" else OS.get_environment("VER")); await passos(40)
			"contra", "drift", "estaciona", "resultado":
				p.hora = 16.0; p.jogar(); var m: Dictionary = t.provas.filter(func(x): return x.t == (q if q != "resultado" else "contra"))[0]; p.carro.repor(m.paragens[0].p + Vector3(0, .3, 0), 0); await passos(20); p.mundo.actualizar(p.carro.global_position, true)
				while p.mundo.pedidos.size(): await get_tree().process_frame; p.mundo.actualizar(p.carro.global_position, true)
				t.resultado = {}; t.aceitar(); t.prova.cont = .02; await passos(20); if q == "drift": t.prova.der_p = 1840; t.prova.der_t = 4; t.prova.der_fim = .9; t.prova.der_soma = 950
				if q == "resultado": t.prova._fim(3, "Tempo 1:24.5", 84.5, false); await passos(30)
			"trabalho", "corrida":
				p.hora = 10.0 if q == "trabalho" else 21.8; p.jogar(); t.limpar_destino(); var m: Dictionary = t.lista[0] if q == "trabalho" else t.provas[0]; var pr := t.rede.perto(m.paragens[0].p); p.carro.luz = int(q == "corrida"); p.carro.repor(m.paragens[0].p - pr.dir * (16 if q == "trabalho" else 0) + Vector3(0, .3, 0), atan2(-pr.dir.x, -pr.dir.z)); p.mundo.actualizar(p.carro.global_position, true)
				while p.mundo.pedidos.size(): await get_tree().process_frame; p.mundo.actualizar(p.carro.global_position, true)
				if q == "corrida": t.aceitar(); t.prova.cont = .02
		for k in 8: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg(("/tmp/menu_%d%s.jpg" % [i, OS.get_environment("VER")]), .9); print("menu ", i, " ", q, "  ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), " chamadas, ", int(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576), " MB VRAM"); i += 1
## trabalhos de ponta a ponta e gravacao do progresso
func jogo(_op) -> void:
	var p = principal; var t: Trabalhos = p.trab; var c: Carro = p.carro; p.jogar(); ok("ha 4 trabalhos", t.lista.size() == 4, t.lista.map(func(m): return "%s %.1f km %d €" % [m.t, m.dist / 1000, m.pag])); var cont := {}
	for m in t.provas: cont[m.t] = cont.get(m.t, 0) + 1
	ok("ha provas de todos os tipos", Provas.TIPOS.all(func(k): return k == "desafio" or cont.get(k, 0) >= (2 if k == "arranque" else 3)), cont); ok("ha postos e oficinas na rua", t.servicos.size() >= 5, t.servicos.size()); var maus := 0
	for dd in range(1, 15): t.dia = dd; t.novo_dia(); maus += int(t.lista.size() != 4)
	ok("14 dias com trabalhos", maus == 0); t.dia = 1; t.novo_dia(); p.hora = 10.0; ok("de dia nao ha corridas noturnas", t.marcas().all(func(m): return m.t != "corrida")); p.hora = 23.0; ok("de noite nao ha trabalhos nem corridas de dia", t.marcas().all(func(m): return m.t in Provas.TIPOS and m.t != "corrida_dia" or m.t in Missoes.DE_NOITE or m.t in ["refeicao", "taxi"])); p.hora = 10.0; c.auto = true; c.alvo_acel = 0; c.alvo_trav = 1
	for tipo in ["encomenda", "refeicao", "taxi", "ctt"]:
		var m: Dictionary = t.lista.filter(func(x): return x.t == tipo)[0]; var d0 := t.dinheiro; var x0: int = p.gar.xp; if tipo == "refeicao": p.hora = 20.0
		c.repor(m.paragens[0].p + Vector3(0, .3, 0), 0); await passos(60); t.aceitar(); var com := t.ativo.size() > 0; p.hora = 10.0
		for q in m.paragens.slice(1): c.repor(q.p + Vector3(0, .3, 0), 0); await passos(90)
		ok("trabalho " + tipo, com and t.ativo.is_empty() and t.dinheiro > d0 and p.gar.xp > x0, "+%d €, +%d reputacao" % [t.dinheiro - d0, p.gar.xp - x0]); t.resultado = {}
	ok("ha outra vez um de cada", t.lista.size() == 4); ok("partidas em sitios diferentes", t.provas.all(func(a): return t.provas.all(func(b): return a == b or a.paragens[0].p.distance_to(b.paragens[0].p) > 18)))
	var po: Dictionary = t.servicos.filter(func(x): return x.t == "posto")[0]; c.comb = c.d.deposito * .2; c.repor(po.paragens[0].p + Vector3(0, .3, 0), 0); await passos(60); var pp := t.perto(); var d1 := t.dinheiro; if pp.has("preco"): t.aceitar()
	ok("abastecer no posto", c.comb > c.d.deposito - 1 and t.dinheiro < d1, "%d €" % (d1 - t.dinheiro)); c.dano = .2; c.zonas[0] = .4; var of: Dictionary = t.servicos.filter(func(x): return x.t == "oficina" and not x.f.has("faz") and not t.marcas().any(func(q): return q.paragens[0].p.distance_to(x.paragens[0].p) < 15))[0]; c.repor(of.paragens[0].p + Vector3(0, .3, 0), 0); await passos(60); d1 = t.dinheiro; pp = t.perto(); t.dinheiro += 2000; if pp.has("preco"): t.aceitar()
	ok("reparar na oficina", c.dano == 0 and c.zonas[0] == 0, "%d €" % (d1 + 2000 - t.dinheiro)); c.comb = 0; c.repor(Vector3(p.mundo.info.partida[0], p.mundo.info.partida[1] + .3, p.mundo.info.partida[2]), 0); await passos(60); d1 = t.dinheiro; await t.aceitar(); while p.a_saltar: await get_tree().process_frame
	await passos(60); t.aceitar(); ok("reboque sem combustivel", c.comb > c.d.deposito - 1 and t.dinheiro < d1 - 40, "%d €" % (d1 - t.dinheiro))
	var na := t.lista.size(); t.medalhas["framil"] = 2; var g := t.guardar(); var j = JSON.parse_string(JSON.stringify(g)); t.ler(j); ok("gravar e ler", t.dinheiro == int(g.dinheiro) and t.lista.size() == na and t.feitos == 4 and int(t.medalhas.framil) == 2, "%d €, %d trabalhos" % [t.dinheiro, t.lista.size()])

## um condutor automatico faz as provas com a fisica verdadeira do carro. provas [tipo ou id]
var olha := float(OS.get_environment("OLHA")) if OS.has_environment("OLHA") else 5.0      # metros que o piloto ve a frente quando vai devagar
func _piloto(c: Carro, prc: Dictionary, s: float, per: float) -> float:
	var i: int = clampi(prc.acum.bsearch(s) - 1, 0, prc.pts.size() - 2); var k := 1e9; var q := i
	for a in range(maxi(i - 3, 0), mini(i + 8, prc.pts.size())): var d: float = c.global_position.distance_squared_to(prc.pts[a]); if d < k: k = d; q = a
	s = prc.acum[q]; var al: Vector3 = prc.pts[clampi(prc.acum.bsearch(s + olha + c.vel * .38), 0, prc.pts.size() - 1)]; var l := c.global_transform.affine_inverse() * al; var an := atan2(l.x, -l.z); c.guiar(clampf(an * 3.2, -1, 1), 1 / 120.0, false); var v: float = prc.vel[clampi(prc.acum.bsearch(s + c.vel * .25), 0, prc.vel.size() - 1)] * per
	c.alvo_acel = clampf((v - c.vel) * .6, 0, 1) if absf(an) < .6 else .25; c.alvo_trav = clampf((c.vel - v) * .5, 0, 1); return s
## terra: pista virtual de terra (arranque, travagem, curva, subidas de 15 a 35 %) e caminhos de terra verdadeiros do mapa, com o mesmo piloto. PISO=0 repete em erva
func terra(op) -> void:
	var c: Carro = principal.carro; var m: Mundo = principal.mundo; var nome: String = Garagem.CARROS[int(OS.get_environment("CARRO"))].n; c.auto = true; var dt := 1 / 120.0; var linha := ""; var sobe := true
	var alt := m.alt.duplicate(); var sup := m.sup.duplicate(); m.alt.fill(500.0); m.sup.fill(int(OS.get_environment("PISO")) if OS.has_environment("PISO") else 3); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	await _lancar(c, 0, 1); await passos(60); var t := 0.0; c.alvo_acel = 1
	while c.vel < 22.2 and t < 40: c.guiar(0, dt, false); await passos(1); t += dt
	linha += "0-80 %.1f s" % t; await _lancar(c, 22.2, 3); var q := c.global_position; c.alvo_trav = 1; t = 0
	while c.vel > .3 and t < 15: await passos(1); t += dt
	linha += "; 80-0 %.0f m" % c.global_position.distance_to(q); await _lancar(c, 14, 2); var gm := 0.0
	for i in 420: c.guiar(1, dt, false); c.alvo_acel = clampf((14 - c.vel) * .5, 0, 1); await passos(1); if i > 180: gm += absf(c.acel_g.x) / 240.0
	linha += "; curva %.2f g" % gm
	for g in [15, 20, 25, 30, 35]:      # parado a meio da subida: arranca e sobe durante 8 s
		var i0 := int(-m.org.y / 2); var j0 := int(-m.org.x / 2); for i in range(i0 - 140, i0 + 260): for j in range(j0 - 12, j0 + 13): m.alt[i * m.n + j] = 500.0 + (260 - (i - i0)) * 2 * g / 100.0
		c.repor(Vector3(0, m.altura(0, 300) + .3, 300), 0); c.global_transform.basis = Basis(Vector3.RIGHT, atan(g / 100.0)); c.alvo_acel = 0; c.mao = 1; c.alvo_trav = 1; await passos(150); c.mao = 0; c.alvo_trav = 0; c.alvo_acel = 1; q = c.global_position
		for i in 960:
			c.guiar(0, dt, false); await passos(1)
			if OS.has_environment("TRACO") and g == 25 and i % 48 == 0: print("   %.1f s v %.2f rpm %.0f m %d gas %.2f tck %.2f kap %s fx %s fz %s lim %.0f ag %.0f" % [i / 120.0, c.vel, c.rpm, c.mudanca, c.carga, c.tc_k, c.rodas.map(func(q): return snappedf(q.kappa, .01)), c.rodas.map(func(q): return int(q.fx)), c.rodas.map(func(q): return int(q.fz)), c.rodas[2].mufz, c.ag_f])
			if c.global_position.z < -200: break
		var anda := (q.z - c.global_position.z); linha += "; sobe %d%%: %.0f m" % [g, anda]; if g <= 25: sobe = sobe and anda > 15
	c.alvo_acel = 0; m.alt = alt; m.sup = sup; m.process_mode = Node.PROCESS_MODE_INHERIT; print("  TERRA %s: %s" % [nome, linha]); if OS.has_environment("SO_PISTA"): return
	var L0: Array = [1271, 2466, 1257]; if op.size(): L0 = Array(op).map(func(x): return int(x))
	ok("sobe ate 25 % em terra", sobe)
	for ix in L0:
		var pp: Array = m.estradas[ix].p.duplicate(); if pp[0][1] > pp[-1][1]: pp.reverse()
		var pv := PackedVector3Array(); for a in pp: pv.append(Vector3(a[0], a[1], a[2]))
		var mu: float = c.d.aderencia * c.agarra(3); var prc := CarroIA.medir(pv, 9.81 * mu * .5, PackedFloat32Array([40.0]), 9.81 * mu * .4); var dr: Vector3 = prc.pts[2] - prc.pts[0]
		c.repor(prc.pts[0] + Vector3(0, .4, 0), atan2(-dr.x, -dr.z)); c.reparar(); await _carregado(c.global_position); c.repor(prc.pts[0] + Vector3(0, .4, 0), atan2(-dr.x, -dr.z)); await passos(60); var s := 0.0; t = 0; var vm := 0.0; var fora := 0.0; var fim: float = prc.acum[-1] - 25; var pior := 9.0; var par := 0.0
		while s < fim and t < 200 and par < 6:
			s = _piloto(c, prc, s, 1.0); if c.vel < 4: c.alvo_acel = maxf(c.alvo_acel, .8)
			if OS.has_environment("TRACO") and int(t * 120) % 90 == 0: print("   c %.1f s v %.2f s %.0f rpm %.0f ac %.2f gas %.2f dir %.2f mud %d kap %s fz %s sup %s incl %.2f trav %.2f lado %.2f toca %d" % [t, c.vel, s, c.rpm, c.acel, c.carga, c.dirc, c.mudanca, c.rodas.map(func(q): return snappedf(q.kappa, .1)), c.rodas.map(func(q): return int(q.fz)), c.rodas.map(func(q): return q.sup), -c.global_transform.basis.z.y, c.trav, c.global_transform.basis.x.y, c.get_contact_count()])
			await passos(1); t += dt; vm = maxf(vm, c.vel); fora = maxf(fora, Vector2(c.global_position.x, c.global_position.z).distance_to(Vector2(prc.pts[clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 1)].x, prc.pts[clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 1)].z))); par = par + dt if c.vel < .5 else 0.0
		print("  CAMINHO %s %s: %.0f m em %.1f s, media %.0f km/h, maxima %.0f, saiu ate %.1f m, dano %.2f" % [nome, m.estradas[ix].n if m.estradas[ix].n else str(ix), prc.acum[-1], t, s / t * 3.6, vm * 3.6, fora, c.dano]); ok("chega ao fim do caminho %d" % ix, s >= fim, "" if s >= fim else "%s sup %s " % [c.get_colliding_bodies().map(func(q): return q.name + "/" + str(q.get_parent().name)), c.rodas.map(func(q): return q.sup)] + "aos %.0f de %.0f m" % [s, fim])

func provas(op) -> void:
	var p = principal; var t: Trabalhos = p.trab; var c: Carro = p.carro; p.jogar()
	for m in t.provas:
		if op.size() and not m.t in op and not m.id in op and not op.has(m.titulo.get_slice(" ", 0)): continue
		p.hora = 23.0 if m.t in Trabalhos.SO_NOITE else 10.0; t.resultado = {}; c.reparar(); c.comb = 40; c.repor(m.paragens[0].p + Vector3(0, .3, 0), 0); c.alvo_trav = 1; c.alvo_acel = 0; await passos(40); var pt := t.perto(); if pt.get("id") != m.id: ok("chega a partida de " + m.titulo, false, pt.get("titulo", "nada")); continue
		t.aceitar(); await passos(4); c.alvo_trav = 0; var n := 0; var va: Array = t.prova.alvos.duplicate()
		if m.t == "estaciona":      # poe o carro no lugar: verifica as medidas e a medalha
			var l: Dictionary = t.prova.lugar; await passos(300); ok("lugar livre: " + m.titulo, t.prova.t_cor > 0 and not t.prova.dentro()); c.repor(l.p + Vector3(0, p.mundo.altura(l.p.x, l.p.z) - l.p.y + .1, 0), atan2(-l.dir.x, -l.dir.z)); c.alvo_trav = 1; await passos(260); ok("estacionar: " + m.titulo, t.ativo.is_empty() and int(t.resultado.get("medalha", 0)) > 0, "%s %s" % [t.resultado.get("titulo", ""), Provas.MEDALHA[int(t.resultado.get("medalha", 0))]]); c.alvo_trav = 0; continue
		var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var s := 0.0; var rv: Array = t.prova.rivais.duplicate(); var bat := [0]; for r in rv: r.bateu.connect(func(_f, _q): bat[0] += 1)
		var pr := 0; var rep := 0; var ritmo := float(OS.get_environment("RITMO")) if OS.has_environment("RITMO") else .98      # RITMO=.8: piloto mais calmo
		while t.ativo.size() and n < 120 * 700:
			var dn: float = c.dano; await passos(1); n += 1; if c.dano > dn + .03 and OS.has_environment("TRACO"): print("   bateu em ", c.global_position.round(), " s %.0f a %.0f km/h, dano %.2f " % [s, c.vel * 3.6, c.dano], c.get_colliding_bodies().map(func(q): return q.name + "/" + str(q.get_parent().name)))
			if t.fase == "prova": s = _piloto(c, prc, s, sqrt(c.d.aderencia / 1.04) * ritmo)
			pr = pr + 1 if t.fase == "prova" and absf(c.vel) < 1 else 0
			if t.prova.falhou < -5.9: pr = 301; c.linear_velocity = Vector3.ZERO
			if pr > 300: pr = 0; rep += 1; if OS.has_environment("TRACO"): print("   preso em ", c.global_position.round(), " s ", s, " prox ", t.prova.prox, " ", t.prova.pc_s[t.prova.prox], " toca ", c.get_colliding_bodies())
			if pr == 0 and rep > 0 and absf(c.vel) < 1: p._repor_estrada(); s = minf(s, t.prova.pc_s[mini(t.prova.prox, t.prova.pc_s.size() - 1)])
		if rep: print("        voltou a estrada %d vezes" % rep)
		ok(m.titulo, t.resultado.size() > 0 and (t.resultado.titulo != "Tempo esgotado" or m.t == "drift"), "%.1f km: %s, %s; alvos %s; dano %.2f; toques de rivais %d" % [m.dist / 1000, t.resultado.get("titulo"), Provas.MEDALHA[int(t.resultado.get("medalha", 0))], va.map(func(x): return snappedf(x, .1)), c.dano, bat[0]])
	ok("nao sobram adversarios nem carros parados", t.prova.rivais.is_empty() and t.prova.parados.is_empty())

func garagem(_op) -> void:
	var g := Garagem.new(); ok("comeca com um carro e a mota, no nivel 1", g.meus.size() == 2 and g.meus.has(Garagem.MOTA) and g.nivel() == 1); ok("nao compra sem nivel nem dinheiro", g.comprar_carro("golf3", 99999) == -1 and g.razao != ""); g.xp = Garagem.xp_do_nivel(3); ok("nivel 3", g.nivel() == 3); ok("nao compra sem dinheiro", g.comprar_carro("golf3", 100) == -1); ok("compra", g.comprar_carro("golf3", 4200) == 4200 and g.meus.has("golf3")); ok("nao compra duas vezes", g.comprar_carro("golf3", 99999) == -1)
	g.xp = 5000; g.atual = "golf3"
	for k in Garagem.MELHORIAS: for i in Garagem.maximo(k[0]): ok("melhoria %s %d" % [k[1], i + 1], g.melhorar(k[0], 999999) > 0)
	ok("melhorias param no 3", g.melhorar("motor", 999999) == -1); g.pintar(7, 9999); var h := Garagem.new(); h.ler(JSON.parse_string(JSON.stringify(g.guardar()))); ok("gravar e ler a garagem", h.guardar() == g.guardar() or (h.xp == g.xp and h.meus.golf3.motor == 3 and h.meus.golf3.cor == 7 and h.atual == "golf3"))
	for c in Garagem.CARROS:
		var a := Garagem.resumo(Garagem.dados(c.id)); var b := Garagem.resumo(Garagem.dados(c.id, {motor = 3, travoes = 3, suspensao = 3, pneus = 3})); ok("%s: melhorias fazem diferenca" % c.n, b.cv > a.cv * 1.2 and b.curva > a.curva and b.trav > a.trav, "%.0f para %.0f cv" % [a.cv, b.cv])
	var p = principal
	for c in Garagem.CARROS: p.gar.atual = c.id; p.atualizar_carro(); await passos(130); ok("carrega " + c.n, p.carro.d.nome == c.n and p.carro.rodas.all(func(r): return r.toca), "%d nos" % p.carro.get_child_count())
	p.trab.ler({dinheiro = 120, dia = 3}, 2); ok("jogo da 0.2 converte o dinheiro", p.trab.dinheiro == 1200 and p.trab.dia == 3)
	# embate: o carro bate noutro, estraga a frente, a chapa deforma e a reparacao repoe tudo
	p.gar.atual = "vale"; p.atualizar_carro(); p.jogar(); await passos(60); var c: Carro = p.carro; var orig: Mesh = p.efeitos.malha.mesh; for f in [[Vector3(-.4, .6, -2.1), Vector3(0, 0, 1), 7.0], [Vector3(.9, .6, .2), Vector3(-1, 0, 0), 4.0]]: c.bater(f[0], f[1], f[2])
	for i in 300: await passos(1); await get_tree().process_frame; if p.efeitos.malha.mesh != orig: break
	ok("a chapa deforma", p.efeitos.malha.mesh != orig and c.zonas[0] > 0 and c.zonas[3] > 0, "zonas %s" % [c.zonas.map(func(x): return snappedf(x, .01))]); var dm := 0.0; var va: PackedVector3Array = orig.surface_get_arrays(0)[0]
	for i in orig.get_surface_count(): var u: PackedVector3Array = orig.surface_get_arrays(i)[0]; var w: PackedVector3Array = p.efeitos.malha.mesh.surface_get_arrays(i)[0]; for k in range(0, u.size(), 7): dm = maxf(dm, u[k].distance_to(w[k]))
	ok("mossa visivel e limitada", dm > .02 and dm < .3, "%.0f cm" % (dm * 100)); c.reparar(); await passos(4); ok("reparar repoe a chapa", p.efeitos.malha.mesh == orig and c.dano == 0)

## transito: SEG segundos com o jogador a andar pelo mapa; mede choques, bloqueios, saidas de faixa e tempo de calculo
func transito(op) -> void:
	var p = principal; var tr: Transito = p.transito; var c: Carro = p.carro; tr.maximo = 20; if OS.has_environment("SEMENTE"): tr.rng.seed = int(OS.get_environment("SEMENTE"))
	p.hora = 17.5; p.jogar(); tr.repovoar(); var T := float(op[0]) if op.size() else 120.0; var t := 0.0; var fora := 0; var med := 0; var parv := {}; var pres := 0; var smax := 0.0; var orf := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT); var sitios: Array = [[-195, 80], [634, 552], [1500, 270], [-300, -900]] if not OS.has_environment("SITIOS") else JSON.parse_string(OS.get_environment("SITIOS")); var onde := -1; var nmed := 0; var soma := 0; var vs := 0.0; var pares := {}; var quem := [0, 0]
	for x in tr.carros: x.bateu.connect(func(f, q): quem[int(q == c)] += _novo_par(pares, x, q); if OS.has_environment("TRACO"): if q is CarroIA or q is Carro: print("  toque %.1f em %s, v %.1f alvo %.1f dir %.2v lat %.1f cede %.1f folga %.1f obst %s | outro: %s v %.1f dir %.2v eixo %.1v" % [f, x.global_position.round(), x.v, x.alvo_v, x.dir, x.lat, x.cede, x.folga, x.obst == q, q.get_instance_id() % 10000, q.linear_velocity.length(), -q.global_transform.basis.z, x.eixo(q.global_position)]))
	c.alvo_trav = 1
	while t < T:
		if int(t / (T / sitios.size())) != onde: onde = mini(int(t / (T / sitios.size())), sitios.size() - 1); var s: Array = sitios[onde]; c.repor(Vector3(s[0], p.mundo.altura(s[0], s[1]), s[1]), 0); var e: Dictionary = p.mundo.estrada_proxima(c.global_position, 90); var ld: Vector3 = e.dir.cross(Vector3.UP).normalized(); var q: Vector3 = e.p + ld * (float(p.mundo.estradas[e.i].w) * .5 + 2.5); q.y = p.mundo.altura(q.x, q.z) + .3; c.repor(q, 0); tr.repovoar(); await passos(4)
		await passos(12); t += .1; var at := tr.carros.filter(func(x): return x.visible); nmed += 1; soma += at.size()
		for x in at:
			vs += x.v; med += 1; if x.solto <= 0: var er: float = Vector2(x.global_position.x - x.caminho(0).x, x.global_position.z - x.caminho(0).z).length(); smax = maxf(smax, er); fora += int(er > .6)
			parv[x] = parv.get(x, 0.0) + .1 if x.v < .3 else 0.0; if parv[x] > 20: pres += 1; parv[x] = 0.0; print("  parado 20 s em ", x.global_position.round(), " cede ", x.cede, " fila ", x.fila, " avaria ", x.avaria, " fim ", x.acum[-1] - x.s)
	print("  %.1f carros em media, %.0f km/h em media, %.3f ms por passo a decidir" % [float(soma) / nmed, vs / med * 3.6, tr.us / 1000.0 / tr.np]); ok("anda transito", soma / nmed >= 10 and vs / med > 4); ok("poucos choques entre carros", quem[0] <= T / 30, quem[0]); ok("sem bloqueios longos", pres <= 1, pres); ok("seguem a faixa", fora < med * .01, "%d de %d, max %.1f m" % [fora, med, smax]); ok("decisao abaixo de 0,6 ms", tr.us / 1000.0 / tr.np < .6)
	# jogador parado na faixa: os outros param atras e contornam
	var v: CarroIA = null
	for x in tr.carros: if x.visible and x.v > 5 and x.acum[-1] - x.s > 80 and not tr.carros.any(func(o): return o != x and o.visible and (o.global_position.distance_to(x.caminho(45)) < 14 or o.global_position.distance_to(x.caminho(25)) < 14)): v = x; break      # sem ninguem no sitio onde o jogador vai aparecer, nem pelo meio
	if v:
		var q := v.caminho(45); var d := v._dir(v.s + 45); c.repor(q + Vector3(0, .2, 0), atan2(-d.x, -d.z)); var tq := [0]; v.bateu.connect(func(_f, o): tq[0] += int(o == c)); var mn := 1e9; var pas := false
		for i in 400:
			await passos(12); if not v.visible or pas: print("  reciclado" if not pas else "  passou"); break
			if OS.has_environment("TRACO") and i % 10 == 0: print("  contorna %d: %s v %.1f alvo %.1f lat %.1f lado %.1f solto %.1f passa %.1f fila %.1f cede %.1f folga %.1f esp %s eixo %.1v obst %s" % [i, v.global_position.round(), v.v, v.alvo_v, v.lat, v.lado, v.solto, v.passa, v.fila, v.cede, v.folga, v.espera, v.eixo(c.global_position), "jogador" if v.obst == c else ("%.1v v %.1f alvo %.1f passa %.1f" % [v.eixo(v.obst.global_position), v.obst.v, v.obst.alvo_v, v.obst.passa] if v.obst is CarroIA else "-")])
			mn = minf(mn, v.global_position.distance_to(c.global_position)); pas = pas or v.eixo(c.global_position).y < -4
		ok("nao bate no jogador parado e contorna", tq[0] == 0 and pas, "aproximou-se a %.1f m" % mn)
	c.repor(c.global_position + Vector3(0, .1, 0), 0); ok("sem nos orfaos", Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT) <= orf + 2, Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	# pancada: o jogador bate a 50 km/h num carro do transito
	for x in tr.carros: if x.visible and x.v > 4 and x.solto <= 0 and x.s > 12 and x.acum[-1] - x.s > 60 and x._dir(x.s - 9).dot(x._dir(x.s + 25)) > .98: v = x; break      # numa reta: numa curva o jogador, sem mexer no volante, passava ao lado
	var d := v._dir(v.s); c.repor(v.caminho(-9) + Vector3(0, .1, 0), atan2(-d.x, -d.z)); c.reparar(); c.linear_velocity = d * (v.v + 13); for r in c.rodas: r.w = (v.v + 13) / c.d.raio
	var v0 := v.v + 13; c.alvo_trav = 0; await passos(150); ok("pancada credivel por tras", c.dano > 0 and v.pancada >= 0 and c.vel < v0 - 2 and c.vel > -3 and v.global_transform.basis.y.y > .5, "%.0f para %.0f km/h, dano %.2f, outro a %.0f km/h" % [v0 * 3.6, c.vel * 3.6, c.dano, v.linear_velocity.length() * 3.6])

## percorre o fluxo dos menus: novo jogo, gravar, menu inicial, carregar, trocar de carro (usa o espaco 4 e apaga-o no fim)
func fluxo(_op) -> void:
	var p = principal; p.teste = null; p.para_inicio(); ok("menu inicial visivel e jogo parado", p.menus.visible and not p.jogando and p.carro.freeze); await p.novo(4); ok("novo jogo no espaco 4", p.jogando and p.espaco == 4 and p.ler_espaco(4).size() > 0)
	var c: Vector3 = p.carro.global_position; p.trab.dinheiro = 777; p.hora = 13.5; p.carro.repor(p.trab.provas[0].paragens[0].p + Vector3(0, .3, 0), 1.0); await passos(120); var q: Vector3 = p.carro.global_position; p.pausa(); ok("pausa", p.menus.visible and not p.jogando); p.para_inicio(); p.carro.repor(c, 0); p.trab.dinheiro = 0
	await p.carregar(4); await passos(10); ok("carregar repoe lugar, dinheiro e hora", p.carro.global_position.distance_to(q) < 1.5 and p.trab.dinheiro == 777 and absf(p.hora - 13.5) < .3, "%.2f m, %d €, %.2f h" % [p.carro.global_position.distance_to(q), p.trab.dinheiro, p.hora])
	p.pausa(); p.menus.mostrar("garagem"); p.menus.antes = Garagem.INICIAL; p.menus._ver_carro("supra"); await passos(130); ok("ver um carro que nao e meu", p.carro.d.nome == "Toyota Supra Mk4" and not p.gar.meus.has("supra")); ok("sem dinheiro nao compra", p.gar.comprar_carro("supra", 777) == -1); p.menus.voltar(); await passos(130); ok("sair da garagem volta ao meu carro", p.carro.d.nome == "Honda Civic Canidio" and p.gar.atual == Garagem.INICIAL); p.trab.dinheiro = 5000; p.menus._pagar(p.gar.melhorar("motor", 5000)); await passos(130); ok("comprar melhoria", p.trab.dinheiro < 5000 and p.carro.d.binario[3][1] > 120); p.jogar()
	p.abrir_mapa(true); p.avancar_hora(21.0); ok("avancar para a noite", p.trab.de_noite() and p.mapa.visible); p.avancar_hora(8.0); ok("avancar para a manha muda o dia", p.trab.dia == 2 and p.trab.lista.size() == 4); p.jogar(); ok("fechar o mapa", p.jogando and (not p.mapa.visible or p.a_fechar(p.mapa)))
	p.teste = self; DirAccess.remove_absolute(p.JOGO % 4)

## pontos de um drift simples (travao de mao, acelerador e contrabrecagem) numa pista plana virtual
func deriva(_op) -> void:
	var c: Carro = principal.carro; var m: Mundo = principal.mundo; var v: Provas = principal.trab.prova; m.alt.fill(500.0); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	c.repor(Vector3(0, 500.1, 1500), 0); c.alvo_trav = 0; await passos(120); var tot := 0.0; var n := 0; v.deriva.connect(func(q): tot += q; print("   drift de ", q)); v.der_soma = 0
	for k in 120 * 40:
		var t := fmod(k / 120.0, 8.0); var lado := 1.0 if fmod(k / 120.0, 16.0) < 8 else -1.0; var alvo := lado if t > 3.6 and t < 7.2 else 0.0; c.alvo_acel = clampf((17 - c.vel) * .5, 0, 1) if t < 3.6 or t > 7.2 else (.9 if absf(c.beta) < .55 else .45); c.mao = 1.0 if t > 3.7 and t < 4.15 else 0.0; c.guiar(alvo * (1.0 if absf(c.beta) < .5 else .3), 1 / 120.0, false); await passos(1); v._deriva(1 / 120.0)
	ok("um drift simples da pontos", v.der_soma > 700, "%d pontos em 5 tentativas; bronze numa zona de 640 m: %d a %d" % [v.der_soma, 640 * 1.12, 640 * 1.4])

## conta uma vez cada par de carros que se toca
func _novo_par(pares: Dictionary, a: Object, b: Object) -> int:
	var i := a.get_instance_id(); var j := b.get_instance_id() if b else 0; var k := Vector2i(mini(i % 1000003, j % 1000003), maxi(i % 1000003, j % 1000003)); var n := int(not pares.has(k)); pares[k] = 1; return n

## imprime o percurso de uma prova entre dois metros, com o que ha a volta:  percurso ID DE ATE
func percurso(op) -> void:
	var p = principal; p.jogar(); await passos(5)
	for m in p.trab.provas:
		if m.t == op[0] and (op[1] in m.titulo):
			var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0)
			for i in prc.pts.size():
				if prc.acum[i] > float(op[2]) and prc.acum[i] < float(op[3]): var e: Dictionary = p.mundo.estrada_proxima(prc.pts[i], 12); print("%.0f m %s  v %.0f  sup %d  alt %.1f  %s w %s" % [prc.acum[i], prc.pts[i].round(), prc.vel[i], p.mundo.superficie(prc.pts[i].x, prc.pts[i].z), p.mundo.altura(prc.pts[i].x, prc.pts[i].z), e.get("nome", p.mundo.estradas[e.i].get("n", "")) if e.size() else "SEM ESTRADA", p.mundo.estradas[e.i].w if e.size() else 0])

## fluidez: conduz percursos reais e mede cortes do motor, rodas no ar, pancadas verticais e solavancos
func fluidez(op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); p.hora = 10; var tot := {}; var lm := 0
	for m in p.trab.provas:
		if not m.t in ["contra", "corrida"]: continue
		lm += 1; if lm > (int(op[0]) if op.size() else 4): break
		c.reparar(); c.comb = 40; var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var s := 4.0; var dr: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-dr.x, -dr.z)); c.alvo_acel = 0; await passos(60); c.alvo_trav = 0
		var a := {n = 0, gas = 0, tc = 0, esc = 0, muda = 0, trocas = 0, ar = 0, ar4 = 0, sol = 0, nv = 0, gz = 0.0, gmax = 0.0, cort = 0, bat = 0, qb = 0}; var cg := []; var mu := c.mudanca; var va := c.linear_velocity; var ax0 := 0.0; var par := 0; var alt_ar := 0.0; var hist := []
		while s < prc.acum[-1] - 25 and a.n < 120 * 100 and par < 240:
			s = _piloto(c, prc, s, .93); await passos(1); a.n += 1; par = par + 1 if absf(c.vel) < 1 else 0
			var ac := (c.linear_velocity - va) * 120; va = c.linear_velocity; var no_ar: int = c.rodas.reduce(func(q, r): return q + int(not r.toca), 0); var ax: float = -ac.dot(c.global_transform.basis.z)
			if c.alvo_acel > .5: a.gas += 1; a.tc += int(c.tc_act); a.esc += int(c.esc_act); a.muda += int(c.t_muda > 0); a.cort += int(c.carga < .6 * c.acel)
			cg.append(c.carga if c.alvo_acel > .5 else -1.0); if cg.size() > 7: var c0: float = cg[-7]; if c0 > .3 and c.carga < c0 * .65 and c.carga >= 0 and c.alvo_acel > .5: a.qb += 1; cg.clear(); if OS.has_environment("TRACO"): print("   quebra s %.0f %.0f km/h mud %d rpm %.0f muda %.2f esc_k %.2f tc_k %.2f ag %.0f carga %.2f de %.2f acel %.2f tc %s" % [s, c.vel * 3.6, c.mudanca, c.rpm, c.t_muda, c.esc_k, c.tc_k, c.ag_f, c.carga, c0, c.acel, c.tc_act])
			if c.mudanca != mu: a.trocas += 1; mu = c.mudanca
			a.ar += int(no_ar > 0); a.ar4 += int(no_ar == 4); a.nv += 1; a.gz += ac.y * ac.y; a.gmax = maxf(a.gmax, absf(ac.y) / 9.81); a.sol += int(absf(ax - ax0) > 2.5); ax0 = ax
			if OS.has_environment("TRACO") and absf(ac.y) > 14 and (hist.is_empty() or s - hist[-1] > 6): hist.append(s); print("   salto %.1f g a %.0f km/h em %s sup %d s %.0f no ar %d" % [ac.y / 9.81, c.vel * 3.6, c.global_position.round(), c.rodas[0].sup, s, no_ar])
		print("  %-28s %.0f m, %.0f km/h med | a acelerar: cortado %.1f%% (TC %.1f ESC %.1f caixa %.1f) quebras bruscas %d | trocas %d | roda no ar %.1f%% (4: %.1f%%) | vertical rms %.2f g max %.1f g | solavancos %.1f/s | dano %.2f" % [m.titulo.left(28), s, s / a.n * 432, 100.0 * a.cort / maxf(a.gas, 1), 100.0 * a.tc / maxf(a.gas, 1), 100.0 * a.esc / maxf(a.gas, 1), 100.0 * a.muda / maxf(a.gas, 1), a.qb, a.trocas, 100.0 * a.ar / a.n, 100.0 * a.ar4 / a.n, sqrt(a.gz / a.n) / 9.81, a.gmax, a.sol * 120.0 / a.n, c.dano])

func perfil(op) -> void:
	var p = principal; p.jogar(); var m: Dictionary = p.trab.provas.filter(func(x): return op[0] in x.titulo)[0]; var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 1.0); var ant := 0.0; var gr := 0.0; var s := float(op[1])
	var i0: int = prc.acum.bsearch(s); p.carro.freeze = true; p.carro.global_position = prc.pts[i0] + Vector3(0, 1, 0); p.mundo.actualizar(prc.pts[i0], true); await passos(10)
	while s < float(op[2]):
		var k: int = prc.acum.bsearch(s) - 1; var f: float = (s - prc.acum[k]) / (prc.acum[k + 1] - prc.acum[k]); var q: Vector3 = prc.pts[k].lerp(prc.pts[k + 1], f); var y: float = p.mundo.altura(q.x, q.z); var h: Dictionary = p.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(q.x, y + 4, q.z), Vector3(q.x, y - 1, q.z), 2)); var yy: float = maxf(y, h.position.y) if h else y
		var g := (yy - ant) / 2.0; print("%.0f (%.0f,%.0f) terreno %.2f solido %s declive %.1f%% muda %.1f%%" % [s, q.x, q.z, y, "%.2f" % h.position.y if h else "-", g * 100, (g - gr) * 100]); ant = yy; gr = g; s += 2

## engasgos: tempo real de cada quadro enquanto o carro percorre uma prova (sem --fixed-fps os numeros incluem a espera do relogio)
func engasgos(op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); p.hora = 10; var m: Dictionary = p.trab.provas.filter(func(x): return x.t == "contra")[0]; var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var dr: Vector3 = (prc.pts[1] - prc.pts[0]).normalized()
	c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-dr.x, -dr.z)); p.mundo.actualizar(c.global_position, true); await passos(120); var s := 4.0; var t := []; var u := Time.get_ticks_usec(); var fim := int(op[0]) * 120 if op.size() else 5400
	var pior := []; CaixaNegra.partes()
	while s < prc.acum[-1] - 25 and t.size() < fim: s = _piloto(c, prc, s, .93); await passos(1); var x := Time.get_ticks_usec(); t.append((x - u) / 1000.0); pior.append([t[-1], t.size(), CaixaNegra.partes().slice(0, 12)]); u = Time.get_ticks_usec()
	if DisplayServer.get_name() != "headless":      # sem placa grafica o desenho tapa tudo: mostra as partes do mapa e do jogo que mais demoraram
		var mx := {}; for q in pior: for z in q[2]: if z[0] > mx.get(z[1], [0])[0]: mx[z[1]] = [z[0], q[1]]
		for k in mx: print("    maximo de %s: %.1f ms no quadro %d" % [k, mx[k][0], mx[k][1]])
	pior.sort_custom(func(a, b): return a[0] > b[0]); for q in pior.slice(0, 25): print("    %.1f ms no quadro %d: %s" % [q[0], q[1], ", ".join(q[2].slice(0, 4).map(func(z): return "%s %.1f" % [z[1], z[0]]))])
	print("    transito: %d carros" % p.transito.carros.filter(func(z): return z.visible).size()); t.sort(); var n := t.size(); print("  %d quadros em %.0f m: medio %.1f ms, 99%% %.1f ms, 99,9%% %.1f ms, pior %.1f ms" % [n, s, t[n / 2], t[int(n * .99)], t[int(n * .999)], t[-1]]); ok("ritmo das imagens", [p.cadencia(240, 174, 0), p.cadencia(165, 160, 0), p.cadencia(165, 110, 0), p.cadencia(60, 50, 0), p.cadencia(240, 119, 120), p.cadencia(-1, 90, 0), p.cadencia(240, 90, 120), p.cadencia(240, 61, 80), p.cadencia(240, 80, 80, 9.9), p.cadencia(240, 80, 80, 5.0), p.cadencia(240, 120, 120, 2.5), p.cadencia(240, 60, 0), p.cadencia(240, 101, 0), p.cadencia(240, 100, 120)] == [120, 0, 83, 0, 120, 0, 80, 80, 80, 120, 0, 0, 120, 120]); _ritmo(p); _presas(); ok("sem paragens acima de 20 ms", t[-1] < 20, "%.1f ms" % t[-1])

## numeros do registo do PC do dono: a 0.38 na primeira abertura e a 0.37, que correu bem. [segundo, ms, preparar, placa]
func _presas() -> void:
	var mau := [[56.85, 189.0, 173.7, 5.1], [57.81, 144.0, 130.4, 5.0], [59.23, 66.0, 53.1, 5.5], [60.66, 99.0, 84.9, 5.3], [64.2, 157.0, 142.9, 5.4], [65.19, 179.0, 165.7, 5.4], [65.53, 105.0, 94.1, 6.1], [66.19, 201.0, 187.6, 5.7]]
	var bom := [[18.22, 81.0, 3.2, 7.1], [18.35, 136.0, 3.2, 6.7], [18.4, 53.0, 1.6, 5.9], [18.46, 52.0, 1.8, 5.9], [18.64, 144.0, 1.5, 5.9], [20.33, 93.0, 1.7, 7.0], [296.1, 51.0, 1.2, 6.6], [313.0, 59.0, 1.5, 6.3], [326.36, 59.0, 1.3, 6.6]]
	var espacadas := mau.map(func(q): return [q[0] * 30, q[1], q[2], q[3]])
	ok("a procura do que esta a vista fica num so fio", int(ProjectSettings.get_setting("rendering/limits/spatial_indexer/threaded_cull_minimum_instances")) >= 65536)      # ver docs/notas/conducao.md
	ok("reconhece as paragens da primeira abertura", CaixaNegra.presas(mau, []) == 8 and CaixaNegra.presas(bom, []) == 0 and CaixaNegra.presas(espacadas, []) < 8)

## o limite de FPS ao longo do tempo: consegue = o que o PC daria sem limite em cada 5 s, num ecra de 240 Hz
func _ritmo(p) -> void:
	var corre := func(consegue: Array, custo: float) -> Array:
		p.j_cad = 0; p.calma = 1; var a := 0; var l := []
		for c in consegue: a = p.passo_cad(240.0, minf(c, a if a > 0 else 240), a, custo); l.append(a)
		return l
	var dono: Array = corre.call([135, 140, 101, 115, 118, 108, 96, 125, 130, 130], 7.8); ok("uma descida curta nao baixa o limite", dono.all(func(x): return x == 120), dono)
	var volta: Array = corre.call([135, 85, 85, 85] + range(16).map(func(_i): return 140), 11.0); ok("depois de uma zona pesada volta aos 120", 80 in volta and volta[-1] == 120, volta)
	var pesado: Array = corre.call(range(120).map(func(_i): return 88), 11.0); var trocas := 0; for i in range(1, pesado.size()): trocas += int(pesado[i] != pesado[i - 1])
	ok("numa zona sempre pesada nao anda a saltar", trocas <= 8, "%d trocas em 10 minutos" % trocas)

## pancadas: conduz a primeira prova e escreve o movimento vertical entre dois pontos do percurso
func pancadas(op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); p.hora = 10; var m: Dictionary = p.trab.provas.filter(func(x): return op[0] in x.titulo)[0]; var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 5.0); var s := float(op[1]) - 250; var i0: int = prc.acum.bsearch(s); var dr: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized()
	c.repor(prc.pts[i0] + Vector3(0, .3, 0), atan2(-dr.x, -dr.z)); p.mundo.actualizar(c.global_position, true); await passos(60); c.mudanca = 4; c.linear_velocity = dr * float(op[3]) / 3.6; for r in c.rodas: r.w = float(op[3]) / 3.6 / c.d.raio
	var va := c.linear_velocity.y; var n := 0; var ma := 0.0; var mi := 0.0
	while s < float(op[2]):
		s = _piloto(c, prc, s, .93); await passos(1); n += 1; var g := (c.linear_velocity.y - va) * 120 / 9.81; va = c.linear_velocity.y
		if s > float(op[1]): ma = maxf(ma, g); mi = minf(mi, g); if n % 3 == 0 and op.size() > 4: print("s %.0f %.0f km/h vy %.2f g %.2f falta %.2f altura %.2f comp %s" % [s, c.vel * 3.6, va, g, c.falta if "falta" in c else 0.0, c.global_position.y - p.mundo.altura(c.global_position.x, c.global_position.z), c.rodas.map(func(r): return snappedf(r.comp, .01))])
	print("  %.0f km/h: vertical de %.2f a %.2f g" % [c.vel * 3.6, mi, ma])

## arranque: queima pneu parado 3 s e larga o travao; compara com um arranque normal
func arranque(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; await passos(60); m.alt.fill(500.0); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	c.auto = true; await _lancar(c, 0, 1); await passos(60)
	c.alvo_acel = 1; c.alvo_trav = 1; var p0 := c.global_position; var dz := 0.0; var rm := 0.0; var wm := 0.0; var n := 0
	for i in 360:
		await passos(1)
		if i > 120: n += 1; rm += c.rpm; pass
		if i > 120: dz += float(c.rodas.any(func(r): return r.desliza > .8)); wm = maxf(wm, c.rodas.reduce(func(a, r): return maxf(a, r.w * c.d.raio), 0.0))
	ok("queima pneu parado", dz / n > .95 and c.queima, "%.0f%% do tempo a patinar, rodas a %.0f km/h, %.0f rpm" % [100 * dz / n, wm * 3.6, rm / n]); ok("fica no sitio enquanto queima", p0.distance_to(c.global_position) < 1.2, "%.2f m em 3 s" % p0.distance_to(c.global_position))
	c.alvo_trav = 0; var t := 0; var pat := 0; var ry := c.global_rotation.y; p0 = c.global_position
	while c.vel < 16.67 and t < 1200: c.guiar(0, 1 / 120.0, false); await passos(1); t += 1; pat += int(c.rodas.any(func(r): return r.puxa and r.kappa > .3))
	ok("arranca a patinar e segue direito", pat > 40 and t < 1200 and absf(wrapf(c.global_rotation.y - ry, -PI, PI)) < .15, "%.2f s a patinar, 0-60 em %.2f s, desvio %.0f graus" % [pat / 120.0, t / 120.0, rad_to_deg(wrapf(c.global_rotation.y - ry, -PI, PI))])
	await _lancar(c, 0, 1); await passos(60); c.alvo_acel = 1; t = 0
	while c.vel < 16.67 and t < 1200: await passos(1); t += 1
	print("        arranque normal: 0-60 em %.2f s" % (t / 120.0)); c.alvo_acel = 0; c.alvo_trav = 1
	for i in 600: await passos(1)
	ok("travar sem acelerar continua a parar o carro", absf(c.vel) < .1 and not c.queima)

	# sem controlo de tracao: arranca a patinar so com o acelerador e aguenta um drift
	p.d.tc = false; p.ajudas(); c.auto = true; await _lancar(c, 0, 1); await passos(60); c.alvo_acel = 1; t = 0; pat = 0; ry = c.global_rotation.y
	while c.vel < 16.67 and t < 1200: c.guiar(0, 1 / 120.0, false); await passos(1); t += 1; pat += int(c.rodas.any(func(r): return r.puxa and r.kappa > .3))
	print("        TC desligado: %.2f s a patinar, 0-60 em %.2f s, desvio %.0f graus" % [pat / 120.0, t / 120.0, rad_to_deg(wrapf(c.global_rotation.y - ry, -PI, PI))])
	for tc in [true, false]:
		p.d.tc = tc; p.ajudas(); c.auto = true; await _lancar(c, 15, 2); var bm := 0.0; var td := 0.0
		for i in 480: var b := absf(c.beta); c.guiar(1.0 if b < .5 else 0.0 if b < .75 else -.8, 1 / 120.0, false); c.alvo_acel = 1.0 if b < .7 else .4; await passos(1); bm = maxf(bm, b); td += float(b > .17) / 120
		print("        curva a fundo com TC %s: deriva max %.0f graus, %.1f s de 4 a derrapar, sai a %.0f km/h" % ["ligado" if tc else "desligado", rad_to_deg(bm), td, c.vel * 3.6])

## obstaculos: procura solidos dentro da faixa em todos os percursos das provas
## um jogo gravado na 0.8 (outro centro do mapa) tem de abrir na mesma rua
func gravacao_antiga(_op) -> void:
	var p = principal; var o: Array = p.mundo.info.origem_epsg3763; var q: Array = p.mundo.info.partida; var dx: float = o[0] - p.ORIGEM_08[0]; var dz: float = p.ORIGEM_08[1] - o[1]
	var f := FileAccess.open(p.JOGO % 3, FileAccess.WRITE); f.store_string(JSON.stringify({v = 4, quando = 0, p = [q[0] + dx, q[1], q[2] + dz], ry = q[3], comb = 30.0, dist = 0.0, dano = 0.0, hora = 10.0})); f.close(); p.jogar(); p.carregar(3); await passos(120)
	var c: Vector3 = p.carro.global_position; ok("jogo da 0.8 abre no mesmo sitio", Vector2(c.x - q[0], c.z - q[2]).length() < 3, "%s e a partida em %s" % [c.round(), q]); DirAccess.remove_absolute(p.JOGO % 3)
## abre um jogo gravado mesmo pela 0.36 (testes/gravacao_036.json), com carros que sairam na 0.37, grava-o outra vez e volta a abrir
func gravacao_036(_op) -> void:
	var p = principal; var base: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://testes/gravacao_036.json")); p.jogar(); await passos(30)
	var escreve := func(j: Dictionary): var f := FileAccess.open(p.JOGO % 3, FileAccess.WRITE); f.store_string(JSON.stringify(j)); f.close()
	escreve.call(base); await p.carregar(3); await passos(60); var g: Garagem = p.gar; var esperado := 4321 + (9500 - int(Garagem.ficha("golf3").preco)) + (34000 - int(Garagem.ficha("supra").preco)) + 13500 + 62000
	ok("os outros carros ficam iguais", g.atual == "golf" and int(g.meus.golf.motor) == 3 and int(g.meus.golf.travoes) == 2 and int(g.meus.golf.cor) == 5 and g.meus.golf.matricula == "11-AA-11" and int(g.meus.leon.suspensao) == 2 and g.meus.has("clio") and g.meus.has("a45"))
	ok("os que sairam foram trocados", int(g.meus.golf3.motor) == 2 and int(g.meus.golf3.cor) == 7 and g.meus.has("supra") and not ["turbo", "estrela", "deriva", "corsa"].any(func(q): return g.meus.has(q)), g.meus.keys())
	ok("dinheiro, dia, hora, nivel e garagens", p.trab.dinheiro == esperado and p.trab.dia == 6 and absf(p.hora - 15.5) < .1 and g.xp == 5000 and g.garagens == ["vm"], [p.trab.dinheiro, esperado, p.trab.dia, p.hora, g.xp, g.garagens])
	var c: Vector3 = p.carro.global_position; ok("abre no mesmo sitio e com a mesma gasolina", Vector2(c.x - base.p[0], c.z - base.p[2]).length() < 3 and absf(p.carro.comb - 20) < .5 and absf(p.carro.dist - 12345) < 50, [c.round(), p.carro.comb, p.carro.dist]); ok("explica o que aconteceu aos carros", "Vale Turbo 4" in p.aviso.text, p.aviso.text)
	var j2: Dictionary = p.estado(); escreve.call(j2); await p.carregar(3); await passos(30); ok("gravar e abrir outra vez nao paga duas vezes", p.trab.dinheiro == esperado and p.gar.meus.has("golf3") and int(p.gar.meus.golf3.motor) == 2, p.trab.dinheiro)
	var b := base.duplicate(true); b.garagem.atual = "deriva"; escreve.call(b); await p.carregar(3); await passos(120); ok("quem ia no Deriva abre noutro carro e anda", p.gar.meus.has(p.gar.atual) and not p.carro.freeze and p.trab.dinheiro == esperado, p.gar.atual)
	var d := base.duplicate(true); d.garagem.meus.golf3 = d.garagem.meus.leon.duplicate(true); d.garagem.meus.supra = d.garagem.meus.clio.duplicate(true); escreve.call(d); await p.carregar(3); await passos(30); ok("quem ja tinha Golf 3 e Supra fica com os seus e recebe o que gastou nos outros", int(p.gar.meus.golf3.suspensao) == 2 and p.trab.dinheiro >= 4321 + 9500 + 34000 + 13500 + 62000, p.trab.dinheiro)
	var s := base.duplicate(true); s.garagem.meus.s2000 = s.garagem.meus.leon.duplicate(true); s.garagem.meus.s2000.aberta = true; s.garagem.atual = "s2000"; escreve.call(s); await p.carregar(3); await passos(30); ok("S2000 gravado de capota aberta abre aberto", p.carro.capota != null and p.carro.capota.aberta); DirAccess.remove_absolute(p.JOGO % 3)
## vai de Vila Maior a cada acesso da autoestrada pelo percurso do GPS e volta (acessos [so o destino n])
func acessos(op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); var casa := Vector2(-1746, 80); var D := [["Sandim, A41", Vector2(-2786, -2200)], ["portagem de Sandim", Vector2(-2868, -2330)], ["Gião, A32", Vector2(164, 2200)], ["portagem de Gião", Vector2(-96, 2165)], ["Inha, paragem", Vector2(2866, -1170)], ["Ponte do Inha", Vector2(2965, -1620)]]
	for i in D.size():
		if op.size() and int(op[0]) != i: continue
		var a := Vector3(casa.x, p.mundo.altura(casa.x, casa.y), casa.y); var b := Vector3(D[i][1].x, p.mundo.altura(D[i][1].x, D[i][1].y), D[i][1].y)
		for volta in (2 if "portagem" in D[i][0] or "Inha" in D[i][0] else 1):      # nas faixas da autoestrada so ha um sentido
			var rt: PackedVector3Array = p.trab.rede.tracar(b if volta else a, a if volta else b); var nome: String = D[i][0] + (" para Vila Maior" if volta else ""); ok("ha caminho: " + nome, rt.size() > 2, "%.1f km" % (Rede.comprimento(rt) / 1000))
			if rt.size() < 3: continue
			var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([25.0]), 3.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d.x, -d.z)); p.mundo.actualizar(c.global_position, true); await passos(120); var s := 2.0; var t := 0.0; var par := 0.0; var salto := 0.0; var onde := Vector3.ZERO
			while s < prc.acum[-1] - 25 and par < 8 and t < 900:
				s = _piloto(c, prc, s, .85); await passos(1); t += 1 / 120.0; par = par + 1 / 120.0 if c.vel < .5 else 0.0; 
				if t > 1 and absf(c.acel_g.y) > salto: salto = absf(c.acel_g.y); onde = c.global_position.round()
			ok("chega: " + nome, s >= prc.acum[-1] - 25, "%.0f de %.0f m em %.0f s, em %s, vertical max %.1f g em %s" % [s, prc.acum[-1], t, c.global_position.round(), salto, onde])

## larvao: percorre a Travessa do Larvao nos dois sentidos, em frente a casa 74, e bate nos muros da frente para ver se seguram o carro
func larvao(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.transito.ligar(false); p.jogar(); var P := []
	for e in m.estradas: if e.n == "Travessa do Larvão": P = Array(e.p).map(func(q): return Vector3(q[0], q[1], q[2])).filter(func(q): return q.z > 172 and q.z < 262 and q.x < -1300); if P.size() > 8: break
	ok("ha travessa", P.size() > 8, P.size()); if P.size() < 9: return
	for volta in 2:
		var rt := PackedVector3Array(P); if volta: rt.reverse()
		var prc := CarroIA.medir(rt, 3.0, PackedFloat32Array([9.0]), 1.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); await _carregado(prc.pts[0]); c.repor(prc.pts[0] + Vector3(0, .4, 0), atan2(-d.x, -d.z)); await _carregado(prc.pts[0]); await passos(120); c.reparar(); var s := 1.0; var t := 0.0; var salto := 0.0
		while s < prc.acum[-1] - 8 and t < 60: s = _piloto(c, prc, s, .6); await passos(1); t += 1 / 120.0; salto = maxf(salto, absf(c.acel_g.y))
		ok("passa a volta" if volta else "passa a ida", s >= prc.acum[-1] - 8 and c.dano < .01, "%.0f de %.0f m em %.0f s, em %s, vertical max %.1f g" % [s, prc.acum[-1], t, c.global_position.round(), salto])
	for z in [208.0, 215.0, 222.0, 230.9]:      # o muro da rua e o portao dos carros
		var o := Vector3(-1324.4, 0, z); o.y = m.altura(o.x, o.z); c.repor(o + Vector3(0, .4, 0), atan2(-1.0, 0.0)); await passos(60); c.linear_velocity = Vector3(9, 0, 0); await passos(150); ok("segura o carro em z %.0f" % z, c.global_position.x < -1319.5 and c.global_position.y < o.y + 1.6, c.global_position.round()); c.reparar()

## entra no estadio de Lobao pelo portao aberto, vai ao meio do campo e volta a sair
func estadio(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); var P := [Vector2(-1590, 1474.3), Vector2(-1606, 1479.6), Vector2(-1618.3, 1483.6), Vector2(-1626, 1500), Vector2(-1630.6, 1529.7)]; await _carregado(Vector3(P[0].x, m.altura(P[0].x, P[0].y), P[0].y))
	for volta in 2:
		var rt := PackedVector3Array(); for q in P: rt.append(Vector3(q.x, m.altura(q.x, q.y), q.y))
		if volta: rt.reverse()
		var prc := CarroIA.medir(rt, 3.0, PackedFloat32Array([8.0]), 1.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .5, 0), atan2(-d.x, -d.z)); await _carregado(prc.pts[0]); await passos(120); var s := 1.0; var t := 0.0; var salto := 0.0
		while s < prc.acum[-1] - 6 and t < 60: s = _piloto(c, prc, s, .5); await passos(1); t += 1 / 120.0; salto = maxf(salto, absf(c.acel_g.y))
		ok("sai do estadio" if volta else "entra no estadio", s >= prc.acum[-1] - 6 and c.dano < .01, "%.0f de %.0f m em %.0f s, em %s, vertical max %.1f g" % [s, prc.acum[-1], t, c.global_position.round(), salto])

## sem placa grafica (OpenGL por software) a passagem das nuvens a meia resolucao sai preta: nas imagens de ensaio usa-se o mesmo ceu sem ela
func ceu_simples() -> void:
	if RenderingServer.get_current_rendering_method() != "gl_compatibility": return
	var sh := Shader.new(); sh.code = principal.ceu_mat.shader.code.replace("render_mode use_half_res_pass;", "").replace("if (AT_HALF_RES_PASS)", "if (false)").replace("HALF_RES_COLOR", "vec4(0.0)"); principal.ceu_mat.shader = sh
func _carregado(o: Vector3) -> void:
	var m: Mundo = principal.mundo; await passos(2)
	while m.pedidos.size(): await get_tree().process_frame; m.actualizar(o, true)
	for k in 3: m.actualizar(o, true); await passos(2)

## ajuste X Z: com o desenho ligado, muda os graficos em andamento pela ordem do ajuste automatico e mede cada quadro
func ajuste(op) -> void:
	var p = principal; var c: Carro = p.carro; var e: Dictionary = p.mundo.estrada_proxima(Vector3(float(op[0]), p.mundo.altura(float(op[0]), float(op[1])), float(op[1])), 200); p.jogar(); p.hora = 12.0; c.repor(e.p + Vector3(0, .35, 0), atan2(-e.dir.x, -e.dir.z)); await _carregado(e.p); RenderingServer.render_loop_enabled = true
	for x in [["antes", 2, 0], ["alivio", 2, 0], ["alivio", 2, 0], ["FSR", 2, 1], ["qualidade 1", 1, 1], ["qualidade 0", 0, 1], ["FSR maximo", 0, 2], ["volta ao normal", 2, 0]]:
		p.d.qualidade = x[1]; p.d.escala = x[2]; var u := Time.get_ticks_usec(); if x[0] == "alivio": p.aliviar(); p.d.qualidade = x[1]; p.d.escala = x[2]
		elif x[0] != "antes": p.aplicar()
		var l := []
		for i in 7: c.linear_velocity = -c.global_transform.basis.z * 20; await get_tree().process_frame; var w := Time.get_ticks_usec(); l.append(int((w - u) / 1000)); u = w
		print("  %s: quadros de %s ms, video %d MB, zonas %d" % [x[0], l, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576, p.mundo.blocos.size()])
	ok("mudou os graficos em andamento", true)

## materiais X Z X Z...: com o desenho ligado, aparece em cada sitio e conta que preparacoes a placa grafica teve de fazer a meio do jogo
func _prep() -> Array: return [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION].map(func(m): return int(Performance.get_monitor(m)))
func materiais(op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); p.hora = 12.0; print("  depois de carregar: ecra, malha, superficie, desenho, afinacao = ", _prep()); var mau := 0
	for k in op.size() / 2:
		RenderingServer.render_loop_enabled = false; var a := Vector2(float(op[k * 2]), float(op[k * 2 + 1])); var e: Dictionary = p.mundo.estrada_proxima(Vector3(a.x, p.mundo.altura(a.x, a.y), a.y), 200); c.repor(e.p + Vector3(0, .35, 0), atan2(-e.dir.x, -e.dir.z)); await _carregado(e.p); p.cam.saltar() if p.cam.has_method("saltar") else null; RenderingServer.render_loop_enabled = true; var u := Time.get_ticks_usec(); var x := _prep(); var l := []; var z := x
		for i in 5: await get_tree().process_frame; var w := Time.get_ticks_usec(); l.append(int((w - u) / 1000)); u = w
		z = _prep(); mau += (z[3] - x[3]) if k else 0; print("  %s: quadros de %s ms, preparou %s" % [a, l, range(5).map(func(i): return z[i] - x[i])])
	ok("nada por preparar a meio do jogo", mau == 0, "%d" % mau)

## bloqueio: prende o jogo 6 s de proposito; a caixa negra tem de escrever onde ficou
## ida X Z KMH: jogo novo, com o carro escolhido, desde a partida ate um sitio, com tudo desenhado (precisa de ecra e AQUECE=1)
func ida(op) -> void:
	var p = principal; var id: String = p.gar.atual; await p.novo(3); if not p.gar.meus.has(id): p.gar.meus[id] = p.gar._novo(); p.gar.atual = id; p.atualizar_carro(); p._estado(true)
	var c: Carro = p.carro; manda = true; var v := float(op[2]) / 3.6
	var prc := CarroIA.medir(Rede.limpar(p.trab.rede.tracar(c.global_position, Vector3(float(op[0]), 0, float(op[1])))), 60.0, PackedFloat32Array([v]), 9.0); var s := 2.0; var t := 0; var u := Time.get_ticks_msec(); var pior := 0; var u0 := u; var mat0 := Aquecer.contas()
	var guia := [s]; var passo := func(): guia[0] = _piloto(c, prc, guia[0], 1.0)
	get_tree().physics_frame.connect(passo)
	while s < prc.acum[-1] - 12 and t < 3000:
		s = guia[0]; await get_tree().process_frame; t += 1; var w := Time.get_ticks_msec(); if t > 5: pior = maxi(pior, w - u)
		u = w
	ok("chegou sem parar", s >= prc.acum[-1] - 14, "%.0f de %.0f m, %d imagens em %d s, pior %d ms, materiais novos %d, em %s" % [s, prc.acum[-1], t, (u - u0) / 1000, pior, Aquecer.contas() - mat0, c.global_position.round()])
## reabrir: conduz, prende o jogo de proposito e ve se ele abre outra vez no mesmo sitio (correr dentro da pasta do projeto)
func reabrir(_op) -> void:
	var p = principal; await p.novo(3); manda = false; Input.action_press("acel"); p.teste = null
	for i in 500: await get_tree().process_frame
	Input.action_release("acel"); print("Parado de proposito em %s" % p.carro.global_position.round()); OS.delay_msec(60000)
func bloqueio(_op) -> void: principal.jogar(); await passos(300); CaixaNegra.fase = "bloqueio de teste"; OS.delay_msec(6000); await passos(120); ok("chegou ao fim", true); var f := "user://teste_dx12.cfg"; ok("troca para DirectX 12", CaixaNegra.usar_dx12(true, f) and CaixaNegra.tem_dx12(f) and FileAccess.get_file_as_string(f).contains("driver.windows=\"d3d12\"") and CaixaNegra.usar_dx12(false, f) and not CaixaNegra.tem_dx12(f) and FileAccess.get_file_as_string(f).contains("driver.windows=\"vulkan\"") and CaixaNegra.tem_dx12("user://nao_ha.cfg"))

## passagem SEGUNDOS SEMENTE X Z KMH: em tempo real, passa vezes sem conta por um sitio a alta velocidade, com transito, e mede o pior quadro e o pior passo de fisica
func passagem(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; seed(int(op[1])); var o := Vector3(float(op[2]), 0, float(op[3])); o.y = m.altura(o.x, o.z); var v := float(op[4]) / 3.6; p.jogar(); p.hora = 12.0; manda = false; RenderingServer.render_loop_enabled = OS.has_environment("DESENHA"); p.transito.repovoar(); var t0 := Time.get_ticks_msec(); var n := 0; var pior := 0; var onde := ""; var qd := 0; var u := Time.get_ticks_usec()
	while Time.get_ticks_msec() - t0 < int(op[0]) * 1000:
		var a := randf() * TAU; var ini := m.estrada_proxima(o + Vector3(cos(a), 0, sin(a)) * randf_range(600, 1500), 90); if ini.is_empty(): continue
		var fim := m.estrada_proxima(o - Vector3(cos(a), 0, sin(a)) * 500, 90); if fim.is_empty(): continue
		var r1: PackedVector3Array = p.trab.rede.tracar(ini.p, o); r1.append_array(p.trab.rede.tracar(o, fim.p)); if r1.size() < 5: continue
		var prc := CarroIA.medir(Rede.limpar(r1), 60.0, PackedFloat32Array([v]), 9.0); var dr: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-dr.x, -dr.z)); c.linear_velocity = dr * v; var s := 2.0; var t := 0; n += 1; c.reparar(); u = Time.get_ticks_usec()
		while s < prc.acum[-1] - 25 and t < 3600 and Time.get_ticks_msec() - t0 < int(op[0]) * 1000:
			s = _piloto(c, prc, s, 1.0); await get_tree().process_frame; t += 1; qd += 1; if OS.has_environment("DESENHA") and qd % 40 == 0: print("q %d %.0f s %s %.0f km/h blocos %d vram %d" % [qd, (Time.get_ticks_msec() - t0) / 1000.0, c.global_position.round(), c.vel * 3.6, m.blocos.size(), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
			var w := Time.get_ticks_usec(); if w - u > pior and t > 5: pior = w - u; onde = "%s a %.0f km/h" % [c.global_position.round(), c.vel * 3.6]
			u = w
	ok("sem bloqueios", pior < 200000, "%d passagens, %d quadros, pior quadro %.0f ms em %s" % [n, qd, pior / 1000.0, onde])

## caminhos: em todos os cruzamentos pede aos carros do transito que escolham caminho, e mede quantas ruas juntam ate chegar ao comprimento
func caminhos(op) -> void:
	var p = principal; var tr: Transito = p.transito; var pior := 0; var onde := []; var n := 0; var presos := 0; var lento := 0.0; tr.rng.seed = 7
	for no_ in tr.saidas:
		for de in [-1] + tr.saidas[no_]:
			for k in (int(op[0]) if op.size() else 6):
				var pt := PackedVector3Array(); var vm := PackedFloat32Array(); var u := Time.get_ticks_usec(); tr._estender(pt, vm, no_, de, 420); var ms := (Time.get_ticks_usec() - u) / 1000.0; n += 1; lento = maxf(lento, ms)
				if tr.voltas > pior: pior = tr.voltas; onde = [no_, de, pt[0] if pt.size() else Vector3.INF]
				if tr.voltas >= 5000: presos += 1; if presos < 12: print("    preso no cruzamento %d vindo de %d em %s, %d pontos" % [no_, de, pt[0].round() if pt.size() else "?", pt.size()])
	ok("os caminhos do transito acabam sempre", presos == 0, "%d presos em %d; pior %d ruas em %s; mais lento %.1f ms" % [presos, n, pior, onde, lento])

## embates SEGUNDOS SEMENTE X Z KMH: atira o carro contra casas, muros e transito a volta de um sitio, com amolgadelas, para apanhar fechos do jogo
func embates(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; seed(int(op[1])); var o := Vector2(float(op[2]), float(op[3])); var v := float(op[4]) / 3.6; p.jogar(); p.hora = 14.0; var n := 0; var t := 0.0; var dmax := 0.0
	while t < float(op[0]):
		var a := o + Vector2(randf_range(-350, 350), randf_range(-350, 350)); var e := m.estrada_proxima(Vector3(a.x, m.altura(a.x, a.y), a.y), 90); if e.is_empty(): continue
		c.reparar() if n % 6 == 5 else null; var d: Vector3 = e.dir * (1 if randf() > .5 else -1); c.repor(e.p + Vector3(0, .35, 0), atan2(-d.x, -d.z)); await passos(2); c.linear_velocity = d * v; c.alvo_acel = 1.0; c.alvo_dir = randf_range(-.6, .6); n += 1
		for i in 360:
			await passos(1); t += 1 / 120.0
			if not c.global_position.is_finite() or not c.linear_velocity.is_finite(): ok("valores finitos", false, "%s %s" % [c.global_position, c.linear_velocity]); return
			if i % 60 == 59: c.alvo_dir = randf_range(-1, 1)
		dmax = maxf(dmax, c.dano)
	ok("aguenta embates", true, "%d lancamentos, dano max %.2f" % [n, dmax])

## veloz SEGUNDOS SEMENTE KMH: vai de um lado ao outro do mapa pelas estradas principais, muito depressa, com transito e carregamento normal das zonas
func veloz(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; seed(int(op[1])); var alvo := float(op[2]) / 3.6; p.jogar(); p.hora = 14.0; var t := 0.0; var fim := float(op[0]); var km := 0.0; var vm := 0.0; var viagens := 0
	var casas := [Vector2(-1746, 80), Vector2(-2786, -2200), Vector2(164, 2200), Vector2(-96, 2165), Vector2(2866, -1170), Vector2(2965, -1620), Vector2(-2453, -3400), Vector2(450, 1519)]
	while t < fim:
		var a: Vector2 = casas[randi() % casas.size()]; var b: Vector2 = casas[randi() % casas.size()]; if a.distance_to(b) < 800: continue
		var rt: PackedVector3Array = p.trab.rede.tracar(Vector3(a.x, m.altura(a.x, a.y), a.y), Vector3(b.x, m.altura(b.x, b.y), b.y)); if rt.size() < 3: continue
		var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([alvo]), 6.0); var s := 2.0; viagens += 1
		while s < prc.acum[-1] - 30 and t < fim:      # carro levado pelo eixo da rua a velocidade pedida, com a fisica ligada
			s += alvo / 120.0; var i := clampi(prc.acum.bsearch(s), 1, prc.pts.size() - 1); var q: Vector3 = prc.pts[i - 1].lerp(prc.pts[i], inverse_lerp(prc.acum[i - 1], prc.acum[i], s)); var d: Vector3 = (prc.pts[i] - prc.pts[i - 1]).normalized()
			c.global_transform = Transform3D(Basis.looking_at(d), q + Vector3(0, .35, 0)); c.linear_velocity = d * alvo; c.angular_velocity = Vector3.ZERO; c.alvo_acel = 1.0; await passos(1); t += 1 / 120.0; km += alvo / 120000.0; vm = maxf(vm, c.linear_velocity.length() * 3.6)
	ok("aguenta velocidade", true, "%.1f km em %d viagens, max %.0f km/h, %d blocos" % [km, viagens, vm, m.blocos.size()])

## pousa o carro em todas as pontes e ve se o tabuleiro o segura
func pontes(_op) -> void:
	var p = principal; var m: Mundo = p.mundo; var c: Carro = p.carro; p.jogar(); var n := 0; var caiu := []
	for i in m.estradas.size():
		var pp: Array = m.estradas[i].p; var ult := -99.0; var ac := 0.0
		for k in range(1, pp.size()):
			ac += Vector2(pp[k][0] - pp[k - 1][0], pp[k][2] - pp[k - 1][2]).length()
			if ac - ult < 12.0 or not m.no_mapa(pp[k][0], pp[k][2], 60) or pp[k][1] - m.altura(pp[k][0], pp[k][2]) < 1.5: continue
			ult = ac; n += 1; var d := Vector3(pp[k][0] - pp[k - 1][0], 0, pp[k][2] - pp[k - 1][2]).normalized(); var a := Vector3(pp[k][0], pp[k][1], pp[k][2])
			c.repor(a + Vector3(0, .35, 0), atan2(-d.x, -d.z)); m.actualizar(a, true); await _carregado(a); c.repor(a + Vector3(0, .35, 0), atan2(-d.x, -d.z)); c.mao = 1.0; await passos(90)
			if c.global_position.y < a.y - 1.0: caiu.append("%d %s (%.0f, %.0f) %.1f m abaixo" % [i, m.estradas[i].c, a.x, a.z, a.y - c.global_position.y])
	ok("o tabuleiro segura o carro", caiu.is_empty(), "%d de %d pontos" % [caiu.size(), n])
	for t in caiu: print("    ", t)

## mede o piso das pontes com raios, de meio em meio metro e em tres faixas, a procura de buracos
func tabuleiros(_op) -> void:
	var p = principal; var m: Mundo = p.mundo; var c: Carro = p.carro; p.jogar(); var esp := p.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D; var n := 0; var maus := {}
	for i in m.estradas.size():
		var pp: Array = m.estradas[i].p; var w: float = m.estradas[i].w; var alto := pp.map(func(q): return q[1] - m.altura(q[0], q[2]) > .8)      # conta tambem as pontas: a terra da encosta ja tapou a saida de uma ponte
		for k in range(1, pp.size()):
			var a := Vector3(pp[k - 1][0], pp[k - 1][1], pp[k - 1][2]); var b := Vector3(pp[k][0], pp[k][1], pp[k][2]); if not m.no_mapa(b.x, b.z, 60) or not true in alto.slice(maxi(k - 3, 0), k + 3): continue
			if c.global_position.distance_to(b) > 60: c.repor(b + Vector3(0, .35, 0), 0); m.actualizar(b, true); await _carregado(b)
			var la := (b - a).normalized().cross(Vector3.UP).normalized(); var ns := maxi(1, int(a.distance_to(b) * 2))
			for j in ns:
				for f: float in [-.3, 0.0, .3]:
					var q := a.lerp(b, float(j) / ns) + la * w * f; var r := PhysicsRayQueryParameters3D.create(q + Vector3(0, 1.2, 0), q - Vector3(0, 30, 0)); r.exclude = [c.get_rid()]; var h := esp.intersect_ray(r); n += 1; var dy: float = q.y - maxf(h.position.y if h else q.y - 30, m.altura(q.x, q.z))      # o terreno nao se ve nos raios
					if absf(dy) > .3:
						if not maus.has(i): maus[i] = [0, 0.0, q]
						maus[i][0] += 1; if absf(dy) > absf(maus[i][1]): maus[i][1] = dy; maus[i][2] = q
	ok("piso das pontes sem buracos", maus.is_empty(), "%d estradas, %d raios" % [maus.size(), n])
	for i in maus: print("    %d %s w%.1f: %d raios, pior %.1f m em %s" % [i, m.estradas[i].c, m.estradas[i].w, maus[i][0], maus[i][1], maus[i][2].round()])

func obstaculos(_op) -> void:
	var p = principal; p.jogar(); p.carro.freeze = true; var esp: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state; var vistos := []
	for m in p.trab.provas:
		if not m.has("percurso") or m.percurso.size() < 3: continue
		var prc := CarroIA.medir(m.percurso, 6.2, PackedFloat32Array([55.0]), 2.0); var q: Array = Array(prc.pts)
		for i in q.size() - 1:
			if i % 40 == 0: p.carro.global_position = q[i] + Vector3(0, 1, 0); p.mundo.actualizar(q[i], true); await passos(2)
			var a: Vector3 = q[i] + Vector3(0, .9, 0); var b: Vector3 = q[i + 1] + Vector3(0, .9, 0); var r := PhysicsRayQueryParameters3D.create(a, b, 2); r.hit_back_faces = true; r.hit_from_inside = true; var h := esp.intersect_ray(r)
			if h and not vistos.any(func(x): return x.distance_to(h.position) < 6): vistos.append(h.position); print("  %s a %.0f m: solido em %s" % [m.titulo, prc.acum[i], h.position.round()])
	ok("percursos sem solidos no eixo", vistos.is_empty(), str(vistos.size()))
## tempo para preparar cada bloco (noutra thread) e para o montar (no fio principal)
func montagem(_op) -> void:
	var m: Mundo = principal.mundo; var tc := []; var tm := []
	for b in m.blocos.values(): b.no.free()
	m.blocos.clear(); m.prontos.clear(); m.fila.clear(); var pt := []; var ps := []
	for x in range(m.tam / 512 - 8, m.tam / 512 + 8):
		for z in range(m.tam / 512 - 8, m.tam / 512 + 8):
			var c := Vector2i(x, z); var t0 := Time.get_ticks_usec(); m._construir(c); var t1 := Time.get_ticks_usec(); var r: Dictionary = m.prontos.pop_back(); var n := 0; var pq := Time.get_ticks_usec()
			while not m._malhas(r, false): var ag := Time.get_ticks_usec(); pt.append((ag - pq) / 1000.0); pq = Time.get_ticks_usec(); n += 1
			ps.append(n); t1 = Time.get_ticks_usec(); m._montar(r); var t2 := Time.get_ticks_usec(); tc.append((t1 - t0) / 1000.0); tm.append((t2 - t1) / 1000.0); m.blocos[c].no.free(); m.blocos.erase(c)
	pt.append(0.0); pt.sort(); ps.sort(); print("  malhas:   por fotograma p95 %.2f ms, pior %.2f; fotogramas por bloco ate %d" % [pt[int(pt.size() * .95)], pt[-1], ps[-1]])
	tc.sort(); tm.sort(); print("  preparar: mediana %.1f ms, p95 %.1f, pior %.1f" % [tc[128], tc[243], tc[255]]); print("  montar:   mediana %.2f ms, p95 %.2f, pior %.2f" % [tm[128], tm[243], tm[255]]); ok("montar abaixo de 8 ms", tm[255] < 8, "%.2f ms" % tm[255])


## custo de desenhar as mesmas vistas: x,z,altura,rumo,inclinacao,hora ...
func custo(op) -> void:
	var p = principal; p.hud.visible = false; p.painel.visible = false; p.set_process(false)
	for o in op:
		var a: PackedStringArray = o.split(","); var x := float(a[0]); var z := float(a[1]); p.hora = float(a[5]); p.cam.global_position = Vector3(x, p.mundo.altura(x, z) + float(a[2]), z); p.cam.rotation = Vector3(deg_to_rad(float(a[4])), deg_to_rad(-float(a[3])), 0); p.cam.fov = 62; p._ceu(); p.mundo.actualizar(p.cam.global_position, true)
		while p.mundo.pedidos.size(): await get_tree().process_frame; p.mundo.actualizar(p.cam.global_position, true)
		RenderingServer.render_loop_enabled = true; for k in 3: await get_tree().process_frame
		var t := []; for k in 7: var u := Time.get_ticks_usec(); await get_tree().process_frame; t.append((Time.get_ticks_usec() - u) / 1000.0)
		t.sort(); RenderingServer.render_loop_enabled = false; print("custo ", o, " %.0f ms, %.2f Mtri, %d chamadas, %d MB VRAM" % [t[3], Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])

## som: ver teste_som.gd
func turnos(op) -> void: await load("res://testes/teste_turnos.gd").new().correr(self, op)
func missoes(op) -> void: await load("res://testes/teste_missoes.gd").new().correr(self, op)
func eventos(op) -> void: await load("res://testes/teste_eventos.gd").new().correr(self, op)
func policia(op) -> void: await load("res://testes/teste_policia.gd").new().correr(self, op)
func portagens(op) -> void: await load("res://testes/teste_portagens.gd").new().correr(self, op)
func operacao(op) -> void: await load("res://testes/teste_operacao.gd").new().correr(self, op)
func esplanada(op) -> void: await load("res://testes/teste_esplanada.gd").new().correr(self, op)
func pessoas(op) -> void: await load("res://testes/teste_pessoas.gd").new().correr(self, op)
func parque(op) -> void: await load("res://testes/teste_parque.gd").new().correr(self, op)
func teclas(op) -> void: await load("res://testes/teste_teclas.gd").new().correr(self, op)
func locais(op) -> void: await load("res://testes/teste_locais.gd").new().correr(self, op)
func pausa(op) -> void: await load("res://testes/teste_pausa.gd").new().correr(self, op)
func guia(_op) -> void: await load("res://testes/teste_hud.gd").new().guia(self)
func peso(_op) -> void: await load("res://testes/teste_hud.gd").new().peso(self)
func ligacao(op) -> void: await load("res://testes/teste_ligacao.gd").new().correr(self, op)
func desenho(op) -> void: await load("res://testes/teste_desenho.gd").new().correr(self, op)
func frota(op) -> void: await load("res://testes/teste_frota.gd").new().correr(self, op)
func lombas(op) -> void: await load("res://testes/teste_lombas.gd").new().correr(self, op)
func ficha(_op) -> void: await load("res://testes/teste_hud.gd").new().ficha(self)
func menusfoto(op) -> void: await load("res://testes/teste_hud.gd").new().menusfoto(self, op)
func percorre(op) -> void: await load("res://testes/teste_percorre.gd").new().corre(self, op)
func apertos(op) -> void: await load("res://testes/teste_apertos.gd").new().correr(self, op)
func cruzamentos(op) -> void: await load("res://testes/teste_cruzamentos.gd").new().correr(self, op)
func toques(op) -> void: await load("res://testes/teste_toques.gd").new().correr(self, op)
func motapresa(op) -> void: await load("res://testes/teste_apertos.gd").new().motapresa(self, op)
func troncos(op) -> void: await load("res://testes/teste_apertos.gd").new().troncos(self, op)
func arvores(op) -> void: await load("res://testes/teste_apertos.gd").new().arvores(self, op)
func oque(op) -> void: await load("res://testes/teste_apertos.gd").new().oque(self, op)
func hud(op) -> void: await load("res://testes/teste_hud.gd").new().correr(self, op)
func som(op) -> void: await load("res://testes/teste_som.gd").new().correr(self, op)
func radio(op) -> void: await load("res://testes/teste_radio.gd").new().correr(self, op)

## camara: depois de varias voltas com o rato, regressa pelo caminho mais curto
func camara(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); c.auto = true; await passos(60)
	var alt := m.alt.duplicate(); m.alt.fill(500.0); var sup := m.sup.duplicate(); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED      # pista plana, como em fisica
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	var angulo := func() -> float: var f: Vector3 = p.cam.global_basis.z; return wrapf(atan2(f.x, f.z) - c.global_rotation.y, -PI, PI)
	for modo in 4:
		for voltas in [3.0, -3.0, 2.25, -2.75]:
			await _lancar(c, 16, 3); p._cam(modo, true); await passos(2)
			for i in 60: p.cam.rato(Vector2(-voltas * TAU / 60 / .004, 0)); await get_tree().process_frame
			var a: float = angulo.call(); var curto := absf(wrapf(voltas * TAU, -PI, PI)); var virou := absf(wrapf(a - voltas * TAU, -PI, PI)) < .2; var soma := 0.0
			for i in 420: await get_tree().process_frame; var b: float = angulo.call(); soma += absf(wrapf(b - a, -PI, PI)); a = b
			ok("camara %d, %.2f voltas" % [modo, voltas], virou and soma < curto + .3 and absf(a) < .1 and c.vel > 2, "rodou %.0f graus a voltar, ficou a %.0f, a %.0f km/h" % [rad_to_deg(soma), rad_to_deg(a), c.vel * 3.6])
	m.alt = alt; m.sup = sup; m.process_mode = Node.PROCESS_MODE_INHERIT

## visual: as rodas estao no sitio, rodam e viram, e as luzes acendem
func mota(op) -> void: await load("res://testes/teste_mota.gd").new().correr(self, op)
func condutor(op) -> void: await load("res://testes/teste_condutor.gd").new().correr(self, op)
func visual(_op) -> void:
	var p = principal; var c: Carro = p.carro; ok("rodas no sitio no menu", _rodas_bem(c), str(c.rodas.map(func(r): return r.no.position.snapped(Vector3.ONE * .01)))); p.jogar(); await passos(60); c.repor(c.global_position, c.global_rotation.y); await passos(60); var a0: float = c.rodas[0].no.get_meta("gira").rotation.x; c.alvo_acel = .5
	var pior := 0.0; var gira := 0.0; c.alvo_trav = 0
	for i in 240:
		c.guiar(.6, 1 / 120.0, false); await get_tree().process_frame; pior += float(not _rodas_bem(c)); gira += absf(wrapf(c.rodas[0].no.get_meta("gira").rotation.x - a0, -PI, PI)); a0 = c.rodas[0].no.get_meta("gira").rotation.x
	ok("rodas no sitio em andamento", pior == 0, "%.0f km/h" % (c.vel * 3.6)); ok("rodas giram", gira > 3, "%.0f rad" % gira); ok("rodas da frente viram", absf(c.rodas[0].no.rotation.y) > .05 and c.rodas[2].no.rotation.y == 0.0, "%.2f rad" % c.rodas[0].no.rotation.y); ok("volante vira", c.volante == null or absf(c.direc) > .1 and not c.volante.basis.is_equal_approx(Basis(Vector3.RIGHT, .384)))
	c.luz = 1; c.alvo_acel = 0; c.alvo_trav = 1; await passos(30); await get_tree().process_frame; ok("farois e travoes acendem", c.farois[0].visible and c.farois[0].light_energy > 1 and c.get_node("tr0").light_energy > .2)
	c.luz = 0; c.alvo_trav = 0; await passos(60); await get_tree().process_frame; ok("farois apagam", not c.farois[0].visible)
func _rodas_bem(c: Carro) -> bool: return c.rodas.all(func(r): return absf(r.no.position.x - r.ponto.x) < .02 and absf(r.no.position.z - r.ponto.z) < .02 and r.no.position.y > c.d.raio - .16 and r.no.position.y < c.d.raio + .16)

## resposta: mede como o carro responde as teclas (direcao, peso, travao) e como a camara o acompanha
func resposta(_op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); await _pista(); p.set_process(false); p.set_physics_process(false); var dt := 1 / 120.0
	for kmh in [40, 70, 100, 140]:
		var v: float = kmh / 3.6; await _lancar(c, v, 2 if kmh < 50 else 3 if kmh < 90 else 4 if kmh < 120 else 5); c.auto = true; c.linear_velocity = Vector3(0, 0, -v); p.cam._seco = true
		var g := []; var la := []; var rol := []; var cam := []; var prx := 0.0
		for i in 60: c.alvo_acel = .25; c.guiar(0, dt, false); await passos(1); p.cam.passo(dt)
		for i in 300:
			c.guiar(1 if i < 180 else 0, dt, false); c.alvo_acel = clampf((v - c.vel) * .4 + .15, 0, 1); await passos(1); p.cam.passo(dt)
			var b := c.global_transform.basis; g.append(absf(c.angular_velocity.y)); la.append(absf(c.acel_g.x)); rol.append(rad_to_deg(asin(absf(b.x.y)))); var f := -b.z; var k: Vector3 = -p.cam.global_basis.z; cam.append(absf(rad_to_deg(wrapf(atan2(f.x, f.z) - atan2(k.x, k.z), -PI, PI))))
		var fim := 0.0; for i in range(140, 180): fim += g[i] / 40
		var t63 := -1; var t90 := -1; var pico := 0.0; for i in 180:
			pico = maxf(pico, g[i]); if t63 < 0 and g[i] > fim * .63: t63 = i
			if t90 < 0 and g[i] > fim * .9: t90 = i
		var t10 := 120; for i in range(180, 300):
			if g[i] < fim * .1: t10 = i - 180; break
		var sob := 0.0; for i in range(180 + t10, 300): sob = maxf(sob, g[i])
		print("  %3d km/h tecla a fundo: 63%% em %3d ms, 90%% em %3d ms, pico %.2fx, %.1f graus/s, %.2f g, rola %.1f; largar: %3d ms ate 10%%, resto %.0f%%; camara atrasada %.0f graus" % [kmh, t63 * 1000 / 120, t90 * 1000 / 120, pico / fim, rad_to_deg(fim), la[170], rol[170], t10 * 1000 / 120, 100 * sob / fim, cam.slice(0, 180).max()])
		await _lancar(c, v, 3); c.linear_velocity = Vector3(0, 0, -v); var r0 := c.global_rotation.y; var x0 := c.global_position.x
		for i in 180: c.guiar(1 if i < 12 else 0, dt, false); c.alvo_acel = .25; await passos(1)
		print("           toque de 100 ms: roda %.1f graus, desvia %.2f m em 1,5 s" % [absf(rad_to_deg(wrapf(c.global_rotation.y - r0, -PI, PI))), absf(c.global_position.x - x0)])
	await _lancar(c, 100 / 3.6, 4); await passos(30); c.alvo_trav = 1; c.alvo_acel = 0; var tb := -1; var mg := 0.0; var pit := 0.0
	for i in 240: c.guiar(0, dt, false); await passos(1); mg = maxf(mg, c.acel_g.z); pit = maxf(pit, rad_to_deg(asin(c.global_transform.basis.z.y))); if tb < 0 and c.acel_g.z > .8: tb = i
	print("  travar a fundo: 0,8 g em %d ms, maximo %.2f g, mergulha %.1f graus" % [tb * 1000 / 120, mg, pit]); await _lancar(c, 100 / 3.6, 4); c.alvo_acel = 0; await passos(240); print("  largar tudo a 100: perde %.1f km/h por segundo" % ((100 - c.vel * 3.6) / 2))
func _pista() -> void:
	var m: Mundo = principal.mundo; await passos(60); m.alt.fill(500.0); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
func traco(op) -> void:
	var p = principal; var c: Carro = p.carro; p.jogar(); await _pista(); p.set_process(false); p.set_physics_process(false); var dt := 1 / 120.0; var v := float(op[0]) / 3.6; await _lancar(c, v, 4); c.linear_velocity = Vector3(0, 0, -v); await passos(20)
	for i in 330:
		c.guiar(1 if i < 220 else 0, dt, false); c.alvo_acel = clampf((v - c.vel) * .4 + .15, 0, 1); await passos(1)
		if i % 10 == 0: print("%4d ms v %.0f direc %.2f roda %.1f guinada %.1f beta %.1f vr %.2f g  ay %.2f esc %s k %.2f desl %s fy %s" % [i * 1000 / 120, c.vel * 3.6, c.direc, rad_to_deg(c.rodas[0].dir), rad_to_deg(c.angular_velocity.y), rad_to_deg(c.beta), c.vel * c.angular_velocity.y / 9.81, c.acel_g.x, c.esc_act, c.esc_k, c.rodas.map(func(r): return snappedf(r.desliza, .01)), c.rodas.map(func(r): return int(r.fy))])

## zonas SEGUNDOS: salta sem parar entre zonas distantes, com transito, para apertar com o carregamento das ruas em segundo plano
func zonas(op) -> void:
	var p = principal; var m: Mundo = p.mundo; var t0 := Time.get_ticks_msec(); var n := 0; var ale := RandomNumberGenerator.new(); ale.randomize(); p.jogar()
	while Time.get_ticks_msec() - t0 < float(op[0] if op.size() else 60) * 1000:
		var x := ale.randf_range(-1700, 1700); var z := ale.randf_range(-1700, 1700); p.carro.repor(Vector3(x, m.altura(x, z) + .4, z), ale.randf() * TAU); p.carro.alvo_acel = 1; await passos(ale.randi_range(20, 160)); n += 1
	ok("saltar entre zonas sem fechar", true, "%d saltos" % n)

## trocas SEGUNDOS: troca de carro sem parar, com o jogo a andar, para apertar com o que se cria e apaga em cada troca
func trocas(op) -> void:
	var p = principal; var t0 := Time.get_ticks_msec(); var n := 0; p.jogar(); var ids: Array = Garagem.CARROS.map(func(c): return c.id)
	while Time.get_ticks_msec() - t0 < float(op[0] if op.size() else 40) * 1000:
		var id: String = ids[n % ids.size()]; p.gar.meus[id] = p.gar.meus.get(id, {motor = 0, travoes = 0, suspensao = 0, pneus = 0, cor = 0}); p.gar.atual = id; p.atualizar_carro(); n += 1; await passos(randi_range(3, 30))
	ok("trocar de carro sem fechar", true, "%d trocas" % n)

## solta: quanto o carro escorrega sem travao de mao, so com teclas (acelerar, travar, levantar o pe, trocar de lado) e se volta a direito quando se larga tudo
func solta(_op) -> void:
	await _pista(); var c: Carro = principal.carro; var dt := 1 / 120.0; c.auto = true
	var man := [["acelerar", 11.0, 2, .5, 2.4], ["travar", 27.0, 4, .7, 1.3], ["levantar", 24.0, 3, 1.0, 1.4], ["trocar", 21.0, 3, .8, .9]]
	for m in man:
		await _lancar(c, m[1], m[2]); var bm := 0.0; var td := 0.0; var lat := 0.0; var n1 := int(m[3] * 120); var n2 := int((m[3] + m[4]) * 120); var v2 := 0.0
		for i in n2 + 300:
			var fase := 0 if i < n1 else 1 if i < n2 else 2; var lado := 0.0 if fase == 2 else (-1.0 if fase == 1 and m[0] == "trocar" else 1.0); c.alvo_trav = 0
			match [m[0], fase]:
				["acelerar", 0]: c.alvo_acel = .3
				["acelerar", 1]: c.alvo_acel = 1
				["travar", 1]: c.alvo_acel = 0; c.alvo_trav = 1
				["levantar", 0]: c.alvo_acel = 1
				["levantar", 1]: c.alvo_acel = 0
				_: c.alvo_acel = .5
			c.guiar(lado, dt, false); await passos(1); bm = maxf(bm, absf(c.beta)); td += dt * float(absf(c.beta) > deg_to_rad(8)); lat = maxf(lat, absf(c.acel_g.x)); if i == n2: v2 = c.vel
		var fim := rad_to_deg(absf(c.beta)); ok("%s: solta e volta" % m[0], bm < 1.0 and fim < 4, "escorrega %.0f graus, %.1f s acima de 8, %.2f g, fim %.1f graus a %.0f km/h" % [rad_to_deg(bm), td, lat, fim, c.vel * 3.6])

## teletransporte pelo mapa: varios pontos, o carro fica na estrada, direito e parado; e proibido a meio de um trabalho e com a opcao desligada
func saltar(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); await passos(30); var rng := RandomNumberGenerator.new(); rng.seed = 4; var mau := 0; var pior := 0
	for k in 14:
		var q := Vector2(rng.randf_range(-3580, 3580), rng.randf_range(-3580, 3580)) if k else Vector2(3583, -3583); if k % 3 == 1: c.linear_velocity = -c.global_transform.basis.z * 40
		p.abrir_mapa(true); await passos(3); p.mapa._carregar(p.mapa.ecra(q)); if p.mapa.ponto == Vector2.INF: p.mapa._por_ponto(q, "")
		var u := Time.get_ticks_msec(); p.mapa._saltar(); while p.a_saltar: await get_tree().process_frame
		pior = maxi(pior, Time.get_ticks_msec() - u); c.alvo_trav = 1; await passos(240); var e := m.estrada_proxima(c.global_position, 20); var bom: bool = p.jogando and not p.mapa.visible and not c.freeze and e.size() and e.d < 4 and c.global_transform.basis.y.y > .85 and c.linear_velocity.length() < .3 and c.dano == 0 and absf(e.dir.dot(-c.global_transform.basis.z)) > .9 and c.rodas.all(func(r): return r.toca)
		if not bom: mau += 1; print("   mau %s: %s estrada %s de pe %.2f v %.2f dano %.2f rodas %s" % [q.round(), c.global_position.round(), [e.get("d"), m.estradas[e.i].c if e.size() else ""], c.global_transform.basis.y.y, c.linear_velocity.length(), c.dano, c.rodas.map(func(r): return r.toca)])
	ok("14 saltos pelo mapa, direito e parado na estrada", mau == 0, "%d maus, o mais demorado %d ms" % [mau, pior]); p.transito.maximo = 14; p.saltar(Vector2(-1536, 300)); while p.a_saltar: await get_tree().process_frame
	await passos(600); ok("o transito volta a andar", p.transito.ligado and p.transito.carros.any(func(x): return x.visible), str(p.transito.carros.filter(func(x): return x.visible).size()) + " carros")
	var a := c.global_position; p.d.saltar = false; ok("desligado nas definicoes nao salta", not p.pode_saltar()); p.d.saltar = true; p.trab.ativo = {t = "taxi", titulo = "x"}; ok("a meio de um trabalho nao salta", not await p.saltar(Vector2(0, 0)) and c.global_position.distance_to(a) < 1); p.trab.ativo = {}
	p.trab.missoes.perseguicao.comecar(1, 60.0); ok("com a GNR atras nao salta", not p.pode_saltar()); p.trab.missoes.perseguicao.parar(); ok("depois da fuga ja salta", p.pode_saltar()); c.alvo_trav = 0
	p.abrir_mapa(true); p.mapa._escolher(p.trab.provas[0]); var o: Vector3 = p.trab.provas[0].paragens[0].p; p.mapa._saltar(); while p.a_saltar: await get_tree().process_frame
	ok("salta para a marca de uma prova", c.global_position.distance_to(o) < 30, "%.0f m" % c.global_position.distance_to(o))

## visita todos os sitios da lista do mapa: o carro tem de pousar a menos de 60 m, direito e sem bater em nada; faz=1 de N reparte o trabalho
func visitar(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); await passos(30); var mau := []
	for i in p.mapa.sitios.size():
		if op.size() > 1 and i % int(op[1]) != int(op[0]): continue
		var s: Dictionary = p.mapa.sitios[i]; p.saltar(Vector2(s.x, s.z)); while p.a_saltar: await get_tree().process_frame
		c.alvo_trav = 1; await passos(240); var d := Vector2(c.global_position.x - s.x, c.global_position.z - s.z).length(); var livre := 0; c.alvo_trav = 0
		var q0 := c.global_position; for k in 240:
			c.guiar(0, 1 / 120.0, false); c.alvo_acel = (float(op[2]) if op.size() > 2 else .5); await passos(1); if OS.has_environment("TRACO") and k % 24 == 0: print("      v %.2f rpm %.0f mud %d ac %.2f gas %.2f trav %.2f mao %.1f fx %s incl %.2f lad %.2f toca %s comb %.0f" % [c.vel, c.rpm, c.mudanca, c.acel, c.carga, c.trav, c.mao, c.rodas.map(func(r): return int(r.fx)), -c.global_transform.basis.z.y, c.ladeira, c.get_colliding_bodies().size(), c.comb])      # e tem de conseguir sair dali
		if OS.has_environment("TRACO"):
			var st := PhysicsServer3D.body_get_direct_state(c.get_rid()); print("      em %s rumo %s largura %.1f chao %.2f" % [c.global_position, -c.global_transform.basis.z, m.estrada_proxima(c.global_position).d, m.altura(c.global_position.x, c.global_position.z)])
			for z in st.get_contact_count(): print("      toca ", st.get_contact_collider_object(z), " em ", st.get_contact_collider_position(z), " no carro ", c.global_transform.affine_inverse() * st.get_contact_collider_position(z), " normal ", st.get_contact_local_normal(z), " malha ", (st.get_contact_collider_object(z) as Node).get_children())
		c.alvo_acel = 0; var anda := c.global_position.distance_to(q0); var bom: bool = d < 60 and c.global_transform.basis.y.y > .85 and anda > 2.5; print("   %s: a %.0f m, anda %.1f m, dano %.2f" % [s.n, d, anda, c.dano]); c.reparar(); if not bom: mau.append(s.n)
	ok("todos os sitios da lista", mau.is_empty(), mau)

## ecras: nenhum menu pode passar do ecra, com qualquer carro escolhido, e o botao de comprar tem de estar a vista
func ecras(_op) -> void:
	var p = principal; var me = p.menus; p.jogar(); await passos(5); p.pausa(); p.gar.meus = {vale = p.gar._novo()}; p.gar.atual = "vale"; p.atualizar_carro(); me.antes = p.gar.atual; p.gar.xp = 0; p.trab.dinheiro = 0; print("   ecra ", me.get_viewport_rect().size)
	for tela in ["raiz", "def", "controlos", "guardar", "carregar"]: me.mostrar(tela); await _cabe(tela)
	for q in me.ABAS_D: me.aba_d = q[0]; me.mostrar("def"); await _cabe("def " + q[0])
	me.aba_d = "graficos"; me.mostrar("def"); await passos(2); var rs: Array = me.coluna.find_children("*", "HSlider", true, false).filter(func(x): return x.min_value == .2 and x.max_value == 3.0); ok("sensibilidade da camara nas definicoes", rs.size() == 1 and p.d.rato == rs[0].value, p.d.rato); var de: float = p.d.rato; var rodou := []
	for x in [1.0, .2, 3.0]: rs[0].value = x; p.cam.orb = Vector2.ZERO; p.cam.rato(Vector2(100, 50)); rodou.append(p.cam.orb)
	ok("a sensibilidade muda a rotacao com o rato", rodou[0].is_equal_approx(Vector2(-.4, -.15)) and rodou[1].is_equal_approx(rodou[0] * .2) and rodou[2].is_equal_approx(rodou[0] * 3), rodou); var cf := ConfigFile.new(); cf.load(p.DEF); ok("a sensibilidade fica gravada", is_equal_approx(cf.get_value("d", "rato", 0.0), 3.0)); rs[0].value = de; p.cam.orb = Vector2.ZERO
	for c in Garagem.CARROS:
		for a in ["carros", "melhorias", "pintura", "jantes", "pecas"]:
			me.aba = a; p.gar.atual = me.antes; me.mostrar("garagem")
			if a == "jantes": me._ver_jante(9, 9)      # o pior caso: preco, nivel e aviso
			if a == "carros": me._ver_carro(c.id)
			if a == "pecas":      # o pior caso: tudo por comprar, preco, nivel e aviso
				p.gar.atual = me.antes; p.atualizar_carro(); me.ver_p = [3, 1, 3, 1, 3, 1, 3, 1, 5, 0]
				for t in Pecas.TIPOS.size(): me.tipo_p = t; me.mostrar("garagem"); await _cabe("pecas %s %s" % [Pecas.TIPOS[t].id, c.id])
				me.tipo_p = 0; me.ver_p = []
			await _cabe(a + " " + c.id)
	for e in 4: p.trab.missoes.etapa_mario = e; p.trab.missoes.novo_dia(); p.trab.dinheiro = 9999999 if e == 3 else 0; me.mostrar("mario"); await _cabe("mario %d" % e)
	for d in [0, 9999]: p.trab.dinheiro = d; me.mostrar("encontro"); await _cabe("encontro com %d" % d)
	p.gar.garagens = []; p.gar.xp = 999999; p.trab.dinheiro = 9999999; me.aba = "carros"
	for g in Garagem.GARAGENS: p.gar.garagens.append(g.id)      # com as garagens todas ha lugar para os carros todos
	for c in Garagem.CARROS:
		if p.gar.meus.has(c.id) or Garagem.e_mota(c.id): continue
		me._ver_carro(c.id); await _cabe("comprar " + c.id); var bs: Array = me.coluna.get_children().filter(func(q): return q is Button and q.text.begins_with("Comprar")); ok("botao de comprar " + c.id, bs.size() == 1 and not bs[0].disabled and bs[0].get_global_rect().end.y < 1060); bs[0].pressed.emit(); await passos(3); ok("comprou " + c.id, p.gar.meus.has(c.id))
func _cabe(n: String) -> void:
	for i in 4: await get_tree().process_frame
	var fim := 0.0
	for q in principal.menus.coluna.get_children(): fim = maxf(fim, q.get_global_rect().end.y)
	ok("cabe no ecra: " + n, fim <= 1060, "%.0f de 1080" % fim)

## viragem: tecla a fundo a partir da reta; metros em frente e segundos ate rodar 90 graus, sem acelerador, com meio e com o acelerador a fundo
func viragem(_op) -> void:
	await _pista(); var c: Carro = principal.carro; var dt := 1 / 120.0; c.auto = true
	for kmh in [25, 40, 55, 75, 100, 130]:
		var t := "  %3d km/h:" % kmh
		for ac in [0.0, .4, 1.0]:
			var v: float = kmh / 3.6; await _lancar(c, v, 1 if kmh < 30 else 2 if kmh < 65 else 3 if kmh < 90 else 4 if kmh < 120 else 5); var z0 := c.global_position.z; var x0 := c.global_position.x; var fr := 0.0; var bm := 0.0; var n := 0; var rodou := 0.0; var ry := c.global_rotation.y
			while n < 960 and rodou < PI / 2:
				c.alvo_acel = ac; c.guiar(1, dt, false); await passos(1); n += 1; fr = maxf(fr, z0 - c.global_position.z); bm = maxf(bm, absf(c.beta)); rodou += absf(wrapf(c.global_rotation.y - ry, -PI, PI)); ry = c.global_rotation.y
			t += "   %s frente %4.1f m lado %4.1f m %.2f s %2.0f gr" % ["solto" if ac == 0 else "meio " if ac < 1 else "fundo", fr, absf(c.global_position.x - x0), n / 120.0, rad_to_deg(bm)]
		print(t)

## balanco: depois de um salto o carro tem de assentar logo. Queda de 25 e 50 cm parado, lomba e degrau de estrada em andamento: conta as oscilacoes da carrocaria e da camara
func balanco(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); await _pista(); p.set_process(false); p.set_physics_process(false); var dt := 1 / 120.0; c.auto = true
	for caso in [["queda 25 cm", 0.0, .25], ["queda 50 cm", 0.0, .5], ["lomba 8 cm a 40", 40.0, .08], ["lomba 15 cm a 60", 60.0, .15], ["lomba 30 cm a 80", 80.0, .3], ["buraco 10 cm a 60", 60.0, -.10]]:
		m.alt.fill(500.0); var v: float = caso[1] / 3.6
		if v > 0: for j in m.n: for i in range(-1, 2): m.alt[int((460 - m.org.y) / 2.0 + i) * m.n + j] = 500.0 + caso[2] * (1.0 if i == 0 else .5)      # lomba atravessada em z = 460
		await _lancar(c, v, 2 if v < 14 else 3); p.cam._seco = true
		if v == 0: c.repor(Vector3(0, 500 + caso[2], 500), 0); c.alvo_trav = 1
		var ys := []; var ps := []; var cs := []; var ar := 0; var t0 := -1
		for i in 540:
			c.guiar(0, dt, false); c.alvo_acel = clampf((v - c.vel) * .4 + .1, 0, 1) if v > 0 else 0.0; await passos(1); p.cam.passo(dt); if t0 < 0 and (v == 0 or c.global_position.z < 461): t0 = i
			if t0 >= 0: ys.append(c.global_position.y - 500); ps.append(rad_to_deg(asin(c.global_transform.basis.z.y))); cs.append(p.cam.global_position.y - 500); ar += int(c.rodas.all(func(r): return not r.toca))
		var a := _osc(ys, .008); var b := _osc(ps, .25); var k := _osc(cs, .01); ok("%s: assenta" % caso[0], a[0] <= 3 and b[0] <= 3 and a[1] < 1.4, "altura %d voltas em %.2f s, inclinacao %d voltas em %.2f s, camara %d em %.2f s, no ar %.2f s" % [a[0], a[1], b[0], b[1], k[0], k[1], ar * dt])
		if OS.has_environment("TRACO"): print("   y cm ", range(0, mini(ys.size(), 300), 8).map(func(i): return snappedf((ys[i] - ys[-1]) * 100, .1))); print("   incl ", range(0, mini(ps.size(), 300), 8).map(func(i): return snappedf(ps[i] - ps[-1], .1)))
## numero de extremos acima de um limiar em relacao ao valor final e segundos ate ficar dentro dele
func _osc(x: Array, lim: float) -> Array:
	var f: float = x[-1]; var n := 0; var ult := 0; var s := 0
	for i in x.size():
		var d: float = x[i] - f
		if absf(d) > lim:
			ult = i
			if int(signf(d)) != s: s = int(signf(d)); n += 1
	return [n, ult / 120.0]

## jantes: compra, cores, gravacao e montagem de todos os modelos em todos os carros
func jantes(_op) -> void:
	var g := Garagem.new(); ok("comeca com as de origem", g.jante() == 0 and g.jante_cor() == 0); ok("nao compra sem dinheiro", g.por_jante(1, 0, 10) == -1 and g.razao != ""); ok("nao compra sem nivel", g.por_jante(9, 0, 99999) == -1 and g.jante() == 0)
	ok("compra com a cor incluida", g.por_jante(1, 6, 450) == 450 and g.jante() == 1 and g.jante_cor() == 6); ok("pintar paga-se", g.por_jante(1, 9, 1000) == Jantes.CORES[9][5]); ok("cor de fabrica gratis", g.por_jante(1, 0, 0) == 0); g.por_jante(1, 6, 1000); ok("voltar as de origem gratis", g.por_jante(0, 0, 0) == 0); ok("remontar as compradas gratis", g.por_jante(1, 6, 0) == 0)
	var h := Garagem.new(); h.ler(JSON.parse_string(JSON.stringify(g.guardar()))); ok("grava e le", h.jante() == 1 and h.jante_cor() == 6 and h.tem_jante(0) and not h.tem_jante(2))
	h.ler({meus = {vale = {motor = 2, cor = 3}}, atual = "vale", xp = 100}); ok("gravacao da 0.8 abre", h.jante() == 0 and int(h.meu().motor) == 2 and int(h.meu().cor) == 3); h.ler({meus = {vale = {jante = 77, jantes = {"77": 3, "2": 99}}}}); ok("gravacao estragada nao rebenta", h.jante() == 0 and h.tem_jante(2) and int(h.meu().jantes["2"]) < Jantes.CORES.size()); h.ler({meus = {vale = {jante = 3, jantes = "x"}}}); ok("jantes sem formato", h.jante() == 0)
	var p = principal
	for c in Garagem.CARROS:
		if Garagem.e_mota(c.id): continue      # a mota nao leva pecas de carro
		p.gar.atual = c.id; p.atualizar_carro(); var car: Carro = p.carro; var n0: int = _nos_rodas(car); var rr: float = car.d.raio; var bem := true; var orig := Jantes._orig(car.rodas[0].no.get_meta("gira").get_child(0)); var k := Jantes.medir(orig, car)
		ok("%s: medidas" % c.n, k.raio > .17 and k.raio < rr - .03 and k.face > .07 and k.pneu.get_surface_count() > 0, "aro %.3f de %.3f, borda %.3f, folga ate a pinca %.3f, fundo %.3f" % [k.raio, rr, k.face, k.folga, k.fundo])
		for m in range(1, Jantes.MODELOS.size()):
			car.por_jantes(m, m % Jantes.CORES.size())
			for r in car.rodas:
				var nova: Node3D = r.no.get_meta("gira").get_child(0).get_node_or_null("jante_nova"); bem = bem and nova != null and nova.get_child_count() == 3 and not Jantes._orig(r.no.get_meta("gira").get_child(0)).visible
				var cx := AABB()
				for q in nova.find_children("*", "MeshInstance3D", true, false): var b: AABB = (r.no.global_transform.affine_inverse() * q.global_transform) * q.get_aabb(); cx = b if cx.size == Vector3.ZERO else cx.merge(b)
				bem = bem and absf(cx.size.y - 2 * rr) < .03 and absf(cx.get_center().y) < .02 and (cx.end.x if not r.esq else -cx.position.x) < k.face + .03
		ok("%s: 9 modelos nas 4 rodas, sem crescer a roda" % c.n, bem); car.por_jantes(0, 0); await get_tree().process_frame; ok("%s: repoe as de origem" % c.n, orig.visible and _nos_rodas(car) == n0); car.por_jantes(0, 7); ok("%s: pinta as de origem" % c.n, range(orig.mesh.get_surface_count()).any(func(i): return orig.get_active_material(i) == Jantes._mats.get("aro_face 7 false") or orig.get_active_material(i) == Jantes._mats.get("aro 7 false")))
	# no menu: ver nao compra, sair repoe, comprar fica e resiste a troca de carro e a gravacao
	var me = p.menus; p.jogar(); await passos(5); p.gar.meus = {vale = p.gar._novo(), clio = p.gar._novo()}; p.gar.atual = "vale"; p.atualizar_carro(); p.gar.xp = 999999; p.trab.dinheiro = 5000; p.pausa(); me.antes = "vale"; me.aba = "jantes"; me.ver = Vector2i.ZERO; me.mostrar("garagem"); me._ver_jante(8, 0); ok("ve antes de comprar", p.carro.jantes == Vector2i(8, 0) and p.gar.jante() == 0); me.voltar(); ok("sair sem comprar repoe", p.carro.jantes == Vector2i.ZERO)
	me.mostrar("garagem"); var bt: Button = me.coluna.find_children("*", "Button", true, false).filter(func(q): return q.text.begins_with("Dez raios"))[0]; bt.pressed.emit(); ok("o foco fica no botao escolhido", p.carro.jantes == Vector2i(2, 0) and me.get_viewport().gui_get_focus_owner().text.begins_with("Dez raios"))
	me._ver_jante(8, 0); var bs: Array = me.coluna.get_children().filter(func(q): return q is Button and q.text.begins_with("Comprar")); ok("botao de comprar", bs.size() == 1); bs[0].pressed.emit(); ok("pagou e montou", p.trab.dinheiro == 5000 - 1900 and p.gar.jante() == 8 and p.carro.jantes == Vector2i(8, 0)); p.gar.melhorar("motor", 99999); p.atualizar_carro(); ok("melhorar o motor mantem as jantes", p.carro.jantes == Vector2i(8, 0)); p.gar.atual = "clio"; p.atualizar_carro(); ok("cada carro tem as suas", p.carro.jantes == Vector2i.ZERO); p.gar.atual = "vale"; p.atualizar_carro(); ok("voltam com o carro", p.carro.jantes == Vector2i(8, 0))
## imagens de perto: JANTE=modelo,cor
func rodasfoto(op) -> void:
	var p = principal; p.hud.visible = false; p.painel.visible = false; p.hora = 15.0; p.set_process(false); var i := 0; await passos(90); print("pronto ", Time.get_ticks_msec())
	for o in op:
		var a: PackedStringArray = o.split(","); p.gar.atual = a[0]; p.atualizar_carro(); await passos(100); p.set_process(false); p.carro.por_jantes(int(a[1]), int(a[2])); var c: Carro = p.carro; var cam: Camera3D = p.cam; c.freeze = true; var lado := -1.0 if a.size() > 3 and a[3] == "e" else 1.0; await passos(2)
		cam.global_position = c.global_transform * Vector3(lado * 3.1, .75, -2.7); cam.look_at(c.global_transform * Vector3(lado * .5, .42, -.75)); cam.fov = 42; p._ceu(); p.mundo.actualizar(cam.global_position, true); RenderingServer.render_loop_enabled = true
		for k in 5: await get_tree().process_frame
		await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; get_viewport().get_texture().get_image().save_jpg("/tmp/roda_%s_%d_%d%s.jpg" % [a[0], int(a[1]), int(a[2]), "e" if lado < 0 else ""], .9); print("foto ", i, " ", Time.get_ticks_msec()); i += 1
func _nos_rodas(c: Carro) -> int: return c.rodas.reduce(func(x, r): return x + r.no.find_children("*", "", true, false).size(), 0)
## semaforos: um carro do transito chega a cada um no vermelho, outro fica atras; param antes da linha, esperam e arrancam no verde. Depois o jogador espera e ninguem buzina.
func semaforos(_op) -> void:
	var p = principal; var tr: Transito = p.transito; var sm: Semaforos = p.semaforos; p.hora = 12.0; tr.maximo = 0; p.jogar(); tr.ligar(false); tr.ligado = true; tr.maximo = 3; ok("ha semaforos no mapa", sm.sinais.size() >= 6, sm.sinais.size())
	while tr.carros.size() < 3: tr.carros.append(tr._novo_carro())
	var g := {}
	for s in sm.sinais: g.get_or_add(s.g, []).append(s)
	for k in 480:      # nunca ha verde nos dois eixos de um cruzamento
		sm.passo(.25)
		for v in g.values(): for a in v: for b in v: if a.fase != b.fase and a.estado != Semaforos.VERMELHO and b.estado != Semaforos.VERMELHO: ok("fases sem conflito", false, a.linha)
	for s in sm.sinais:
		var o: Vector3 = s.linha - s.dir * 75; var e: Dictionary = tr.rede.perto(s.linha); var rt: PackedVector3Array = tr.rede.tracar(o, s.linha + s.dir * 25); var lado: Vector3 = s.dir.cross(Vector3.UP); p.carro.repor(s.linha + lado * 9 + Vector3(0, .5, 0), 0); p.carro.alvo_trav = 1; await _carregado(s.linha)
		if Rede.comprimento(rt) < 70 or Rede.comprimento(rt) > 160: ok("percurso ate ao semaforo", false, s.linha); continue
		var pt := tr._faixa(rt, tr.rede.est[e.i]); var vm := PackedFloat32Array(); vm.resize(pt.size()); vm.fill(13.0)
		while sm._estado(s) == Semaforos.VERMELHO: sm.passo(.25)
		while sm._estado(s) != Semaforos.VERMELHO: sm.passo(.25)
		var L := 0.0; var md := CarroIA.medir(pt, 2.6, vm, 2.2); var mm := 1e9
		for i in md.pts.size(): var dd: float = md.pts[i].distance_to(s.linha); if dd < mm: mm = dd; L = md.acum[i]
		for i in 2: var c: Transito.Civil = tr.carros[i]; c.seguir(md); c.no_ = -1; c.pc = -1; c.s = maxf(L - 34 - i * 11, 1); c.lado = 0; c.solto = 0; c.passa = 0; c.fila = 0; c.cede = 0; c.espera = false; c.pressa = 1.0; c.v = 6.0; c.freeze = false; c.colocar(); c.visible = true; c.set_physics_process(true)
		var a: Transito.Civil = tr.carros[0]; var b: Transito.Civil = tr.carros[1]; var passou := false; var minimo := 1e9; var pior := -99.0; var n := 0
		while sm._estado(s) == Semaforos.VERMELHO and n < 6000: await passos(1); n += 1; pior = maxf(pior, a.s - L + 2.1); minimo = minf(minimo, a.v)
		ok("para no vermelho em %s" % s.linha.round(), pior < .3 and n > 200, "frente a %.1f m da linha, %.1f s de espera, v %.1f" % [-pior, n / 120.0, minimo]); ok("o de tras espera na fila", b.s < a.s - 4 and b.ignora == null and b.passa <= 0, "%.1f m atras" % (a.s - b.s)); n = 0
		while a.s < L + 6 and n < 1400 and a.visible: await passos(1); n += 1
		ok("arranca no verde", a.s >= L + 6 or not a.visible, "%.1f s" % (n / 120.0))
		for c in tr.carros: if c.visible: tr._guardar(c)
	# jogador primeiro na fila, com um carro atras
	var s: Semaforos.Sinal = sm.sinais[0]; var lado: Vector3 = s.dir.cross(Vector3.UP); p.carro.repor(s.linha - s.dir * 3.2 + Vector3(0, .2, 0), atan2(-s.dir.x, -s.dir.z)); p.carro.alvo_trav = 1; await _carregado(s.linha); var c: Transito.Civil = tr.carros[0]; var pt := tr._faixa(tr.rede.tracar(s.linha - s.dir * 75, s.linha + s.dir * 25), tr.rede.est[tr.rede.perto(s.linha).i]); var vm := PackedFloat32Array(); vm.resize(pt.size()); vm.fill(13.0)
	while sm._estado(s) == Semaforos.VERMELHO: sm.passo(.25)
	while sm._estado(s) != Semaforos.VERMELHO: sm.passo(.25)
	c.seguir(CarroIA.medir(pt, 2.6, vm, 2.2)); c.s = 8; c.no_ = -1; c.v = 8; c.fila = 0; c.cede = 0; c.passa = 0; c.buz = 0; c.freeze = false; c.colocar(); c.visible = true; c.set_physics_process(true); var mau := false; var n := 0; p.transito.buzina.stop()      # o som corre em tempo real e o teste muito mais depressa: uma buzinadela de antes ainda se ouvia aqui
	while sm._estado(s) == Semaforos.VERMELHO: await passos(1); n += 1; mau = mau or c.passa > 0 or c.fila > .5 or p.transito.buzina.playing
	ok("nao buzina nem ultrapassa o jogador no vermelho", not mau and c.v < .5 and n > 200, "%.1f s, folga %.1f m" % [n / 120.0, c.folga]); n = 0
	while c.fila <= 2.5 and n < 1800: await passos(1); n += 1
	ok("no verde volta a perder a paciencia", c.fila > 2.5, "%.1f s" % (n / 120.0)); tr.ligar(false)
## ilhas e rotundas: nada solido nas faixas do transito a volta delas, e o lancil faz o carro saltar sem o capotar
func ilhas(op) -> void:
	var p = principal; var m: Mundo = p.mundo; var tr: Transito = p.transito; tr.ligar(false); p.jogar(); var c: Carro = p.carro; var esp: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state; var maus := 0; var pontos := 0; var nl := 0; c.freeze = true
	for q in m.info.ilhas:
		var o := Vector3(q[0], m.altura(q[0], q[1]), q[1]); c.global_position = o + Vector3(0, 2, 0); m.actualizar(o, true); await _carregado(o); await passos(2); nl += int(q[4] > 0)
		for k in tr.rede.arcos:
			var a: Array = tr.rede.arcos[k]; var e: Dictionary = tr.rede.est[a[0]]
			if not tr._conta(e) or tr.rede.get_point_position(k.x).distance_to(o) > q[3] + 120: continue
			for x in tr.saidas.get(k.y, []):
				if x == k.x: continue
				var b: Array = tr.rede.arcos[Vector2i(k.y, x)]; var e2: Dictionary = tr.rede.est[b[0]]
				if not tr._conta(e2): continue
				var pt := tr._faixa(tr.rede._troco(a[0], a[1], a[2]), e); var t2 := tr._faixa(tr.rede._troco(b[0], b[1], b[2]), e2); var u := (pt[-1] - pt[-2]).normalized() if pt.size() > 1 else Vector3.ZERO
				while t2.size() > 1 and (t2[0] - pt[-1]).dot(u) < -.4 and t2[0].distance_to(pt[-1]) < 5: t2.remove_at(0)
				pt.append_array(t2); pt = Rede.limpar(pt)
				if pt.size() < 2: continue
				var vm := PackedFloat32Array(); vm.resize(pt.size()); vm.fill(14); var md := CarroIA.medir(pt, 2.6, vm, 2.2)
				for i in md.pts.size() - 1:
					if md.pts[i].distance_to(o) > q[3] + 3: continue
					var d: Vector3 = (md.pts[i + 1] - md.pts[i]).normalized().cross(Vector3.UP)
					for l in [-.85, 0.0, .85]:
						var w: Vector3 = md.pts[i] + d * l; pontos += 1; var h := m.altura(w.x, w.z); var r := esp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(w.x, h + 1.2, w.z), Vector3(w.x, h + .13, w.z), 2))
						if r: maus += 1; if maus < 12: print("  solido na faixa em ", w.round(), " a ", snappedf(r.position.y - h, .01), " m, ilha ", q)
	ok("ha ilhas com lancil", nl > 40, nl); ok("faixas livres a volta das ilhas", maus == 0, "%d de %d pontos" % [maus, pontos]); c.freeze = false
	for v in [10.0, 18.0, 28.0]:      # por cima de uma rotunda sem arvores nem relevo grande, a norte
		var q: Array = m.info.ilhas.filter(func(x): return x[2] == "rotunda" and Vector2(x[0], x[1]).distance_to(Vector2(932, -2180)) < 25)[0]; var o := Vector3(q[0], 0, q[1]); var d := Vector3(1, 0, 0); var i: Vector3 = o - d * (q[3] + 8); i.y = m.altura(i.x, i.z) + .2; c.repor(i, atan2(-d.x, -d.z)); await _carregado(i); c.reparar(); c.alvo_trav = 0; c.linear_velocity = d * v; var alto := 0.0
		for r in c.rodas: r.w = v / c.d.raio
		for k in 170:
			var va := c.linear_velocity.length(); await passos(1)
			if va - c.linear_velocity.length() > 1.5: print("  pancada a ", (c.global_position - o).round(), " de ", snappedf(va, .1), " para ", snappedf(c.linear_velocity.length(), .1), " com ", c.get_colliding_bodies())
			alto = maxf(alto, c.global_position.y - m.altura(c.global_position.x, c.global_position.z))
		ok("sobe a rotunda a %.0f km/h sem capotar" % (v * 3.6), c.global_transform.basis.y.y > .8 and alto < 1.6, "saltou %.2f m, dano %.2f, sai a %.0f km/h" % [alto, c.dano, c.vel * 3.6])

## pecas: compra, gravacao, montagem em todos os carros, asa de origem, amolgadelas e menu
func pecas(_op) -> void:
	var g := Garagem.new(); ok("comeca de origem", g.pecas() == Pecas.vazio()); ok("nao compra sem dinheiro", g.por_peca(0, 2, 0, 10) == -1 and g.razao != ""); ok("nao compra sem nivel", g.por_peca(1, 3, 0, 99999) == -1 and g.pecas() == Pecas.vazio())
	ok("compra com o acabamento incluido", g.por_peca(0, 2, 2, 300) == 300 and g.pecas()[0] == 2 and g.pecas()[1] == 2); ok("mudar acabamento paga-se", g.por_peca(0, 2, 1, 1000) == 100); ok("cor do carro gratis", g.por_peca(0, 2, 0, 0) == 0); ok("de origem gratis", g.por_peca(0, 0, 0, 0) == 0); ok("remontar gratis", g.por_peca(0, 2, 0, 0) == 0); ok("peliculas", g.por_peca(4, 2, 0, 200) == 200 and g.pecas()[8] == 2)
	var h := Garagem.new(); h.ler(JSON.parse_string(JSON.stringify(g.guardar()))); ok("grava e le", h.pecas() == g.pecas() and h.tem_peca(0, 2) and not h.tem_peca(0, 3))
	h.ler({meus = {vale = {motor = 2, cor = 3, jante = 1, jantes = {"0": 0, "1": 4}}}, atual = "vale", xp = 100}); ok("gravacao da 0.12 abre", h.pecas() == Pecas.vazio() and int(h.meu().motor) == 2 and h.jante() == 1)
	for mau in ["x", {aileron = 3}, {aileron = {m = 77, t = {"77": 1, "2": 99}}}, {frente = {m = 2}}, {vidros = {m = 1, t = {"1": 2}}}]: h.ler({meus = {vale = {pecas = mau}}}); var v := h.pecas(); ok("gravacao estragada nao rebenta: " + str(mau), v.size() == 10 and v[0] == 0 and v[2] == 0 and v[9] == 0)
	var p = principal
	for c in Garagem.CARROS:
		if Garagem.e_mota(c.id): continue      # a mota nao leva pecas de carro
		p.gar.atual = c.id; p.atualizar_carro(); var car: Carro = p.carro; var orig := car.malha.mesh; var cx := orig.get_aabb(); var bem := true; var pior := 0; var maus := []
		for t in 4:
			for m in range(1, Pecas.TIPOS[t].itens.size()):
				var v := Pecas.vazio(); v[t * 2] = m; v[t * 2 + 1] = m % 3; p.ver_pecas(v); var q: MeshInstance3D = car.malha.get_node_or_null("pecas")
				if Pecas.TIPOS[t].itens[m].no == "-": bem = bem and q == null; continue
				var b := q.mesh.get_aabb(); var certo: bool = q.mesh.get_surface_count() <= 2 and q.layers == 2 and b.position.y > .10 and b.end.y < cx.end.y + .35 and b.position.x > -1.12 and b.end.x < 1.12 and absf(b.get_center().x) < .02 and b.position.z > cx.position.z - .16 and b.end.z < cx.end.z + .26
				if t == 0: certo = certo and b.position.z > .6 and b.position.y > .75
				if t == 1: certo = certo and b.end.z < 0
				if t == 2: certo = certo and b.position.z > -float(car.d.eixos) * .5 + float(car.d.raio) and b.end.z < float(car.d.eixos) * .5 - float(car.d.raio)
				if t == 3: certo = certo and b.position.z > 0
				if not certo: maus.append([t, m, b])
				bem = bem and certo
		p.ver_pecas([4, 2, 3, 0, 3, 0, 3, 1, 3, 0]); var k: MeshInstance3D = car.malha.get_node("pecas"); for i in k.mesh.get_surface_count(): pior += k.mesh.surface_get_array_index_len(i) / 3
		ok("%s: pecas no sitio" % c.n, bem, maus if maus else "conjunto maior %d triangulos em %d superficies" % [pior, k.mesh.get_surface_count()])
		ok("%s: carrocaria com os materiais do carro" % c.n, range(car.malha.mesh.get_surface_count()).all(func(i): return car.malha.get_active_material(i) == car.mats[car.malha.mesh.surface_get_material(i).resource_name]) and car.mats.peca_cor.albedo_color == car.mats.pintura.albedo_color)
		p.ver_pecas(Pecas.vazio()); ok("%s: volta ao de origem" % c.n, car.malha.mesh == orig and car.malha.get_node_or_null("pecas") == null and car.asas.all(func(a): return a.visible) and p.efeitos.orig == orig)
	# amolgadelas: a chapa e as pecas amolgam-se juntas, trocar de peca nao as perde e reparar repoe tudo
	p.gar.atual = "r34"; p.atualizar_carro(); var c: Carro = p.carro; p.jogar(); await passos(5); p.ver_pecas([0, 0, 2, 0, 0, 0, 0, 0, 0, 0]); var limpa: Mesh = c.malha.mesh; var pl: Mesh = c.malha.get_node("pecas").mesh; c.bater(Vector3(-.4, .4, -2.1), Vector3(0, 0, 1), 9.0)
	for i in 300: await passos(1); await get_tree().process_frame; if p.efeitos.malha.mesh != limpa: break
	ok("a peca amolga com a chapa", c.malha.mesh != limpa and c.malha.get_node("pecas").mesh != pl); var va: PackedVector3Array = c.malha.mesh.surface_get_arrays(0)[0]; p.ver_pecas([4, 0, 0, 0, 0, 0, 0, 0, 0, 0]); var vb: PackedVector3Array = c.malha.mesh.surface_get_arrays(0)[0]; var dif := 0.0
	for i in va.size(): dif = maxf(dif, va[i].distance_to(vb[i]))
	ok("trocar o aileron mantem as amolgadelas", va.size() == vb.size() and dif < .001 and c.malha.mesh != p.efeitos.orig, dif); c.reparar(); await passos(3); ok("reparar mantem o aileron novo", c.malha.mesh == p.efeitos.orig and c.sem_asa and c.malha.get_node("pecas").mesh == p.efeitos.extra_orig)
	# no menu: ver nao compra, sair repoe, comprar uma ou todas
	var me = p.menus; p.gar.meus = {vale = p.gar._novo(), clio = p.gar._novo()}; p.gar.atual = "vale"; p.atualizar_carro(); p.gar.xp = 999999; p.trab.dinheiro = 5000; p.pausa(); me.antes = "vale"; me.aba = "pecas"; me.ver_p = []; me.mostrar("garagem"); me._ver_peca(1, 2, 0); ok("ve antes de comprar", p.carro.pecas[2] == 2 and p.gar.pecas()[2] == 0); me.voltar(); ok("sair sem comprar repoe", p.carro.pecas == Pecas.vazio())
	me.ver_p = []; me.tipo_p = 0; me.mostrar("garagem"); var bt: Button = me.coluna.find_children("*", "Button", true, false).filter(func(q): return q.text.begins_with("Rua"))[0]; bt.pressed.emit(); ok("o foco fica no botao escolhido", p.carro.pecas[0] == 3 and me.get_viewport().gui_get_focus_owner().text.begins_with("Rua"))
	me._ver_peca(2, 1, 1); me._ver_peca(4, 2, 0); var bs := func(x: String) -> Array: return me.coluna.get_children().filter(func(q): return q is Button and q.text.begins_with(x))
	ok("botoes de comprar", bs.call("Comprar").size() == 1 and bs.call("Montar tudo").size() == 1); bs.call("Comprar")[0].pressed.emit(); ok("pagou so o aileron", p.trab.dinheiro == 5000 - 650 and p.gar.pecas()[0] == 3 and p.gar.pecas()[4] == 0); ok("o resto continua a vista", p.carro.pecas[4] == 1 and p.carro.pecas[8] == 2)
	bs.call("Montar tudo")[0].pressed.emit(); ok("pagou o resto", p.trab.dinheiro == 5000 - 650 - 300 - 200 and p.gar.pecas()[4] == 1 and p.gar.pecas()[8] == 2 and bs.call("Montar tudo").is_empty())
	p.gar.melhorar("motor", 99999); p.atualizar_carro(); ok("melhorar o motor mantem as pecas", p.carro.pecas == p.gar.pecas() and p.carro.pecas[0] == 3); p.gar.atual = "clio"; p.atualizar_carro(); ok("cada carro tem as suas", p.carro.pecas == Pecas.vazio()); p.gar.atual = "vale"; p.atualizar_carro(); p.gar.pintar(4, 0); p.atualizar_carro(); ok("voltam com o carro e seguem a pintura", p.carro.pecas[0] == 3 and p.carro.mats.peca_cor.albedo_color == Garagem.CORES[4][1])
## pecas_desenho: com ecra e AQUECE=1; montar um conjunto a meio do jogo nao pode obrigar a placa a preparar nada, e mede o que ele custa
func pecas_desenho(_op) -> void:
	var p = principal; var c: Carro = p.carro; p.hora = 12.0; p.jogar(); p.set_process(false); c.freeze = true; await _carregado(c.global_position); p.cam.global_position = c.global_transform * Vector3(3.5, 1.6, 5); p.cam.look_at(c.global_position + Vector3(0, .6, 0)); var med := []; var x := []
	for v in [Pecas.vazio(), [0, 0, 3, 0, 3, 1, 3, 0, 3, 0], [2, 0, 2, 1, 2, 2, 2, 0, 5, 0]]:
		x.append(_prep()); var u := Time.get_ticks_usec(); p.ver_pecas(v); print("   montar demorou %.0f ms" % ((Time.get_ticks_usec() - u) / 1000.0)); for i in 6: await get_tree().process_frame
		await RenderingServer.frame_post_draw; med.append([Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)])
	var z := _prep(); print("   preparacoes ", x, " ", z); ok("nada por preparar ao montar pecas", z[3] == x[1][3] and z[2] == x[1][2]); print("   chamadas e triangulos: de origem %s, competicao %s, rua %s" % med)

## choques KMH...: o jogador bate num carro do transito por tras, de frente, de lado e de canto, em ruas planas, inclinadas e em pontes; mede se ele salta, fica no ar ou passa para baixo do chao
func choques(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; var tr: Transito = p.transito; p.jogar(); p.hora = 14.0; tr.ligar(false); var espaco: PhysicsDirectSpaceState3D = c.get_world_3d().direct_space_state
	var vs: Array = Array(op).map(func(x): return float(x)) if op.size() else [50.0, 100.0, 160.0, 220.0]; var sitios := [[-1700, 65], [-2336, -549], [1457, 530], [-1521, 118], [15, 2189]]; var nomes := ["por tras", "de frente", "de lado", "de canto"]; var maus := 0; var tot := 0; var falhou := 0; var alto := 0.0; var fundo := 0.0; var roda := 0.0; var piores := []
	for st in sitios:
		var e: Dictionary = m.estrada_proxima(Vector3(st[0], m.altura(st[0], st[1]), st[1]), 90); var ponte: bool = absf(e.p.y - m.altura(e.p.x, e.p.z)) > 1.0
		c.repor(e.p + Vector3(0, .4, 0), 0); await passos(10)
		while m.pedidos.size(): await get_tree().process_frame; m.actualizar(c.global_position, true)
		for k in 3: m.actualizar(c.global_position, true); await passos(2)
		for tipo in 4: for kmh in vs:
			var x: Transito.Civil = tr._novo_carro(); var d: Vector3 = Vector3(e.dir.x, 0, e.dir.z).normalized(); var ld := d.cross(Vector3.UP); var pt := PackedVector3Array()
			for k in range(-3, 14): var q: Vector3 = e.p + d * k * 5.0; q.y = m.altura(q.x, q.z) if not ponte else e.p.y; pt.append(q)
			x.seguir(CarroIA.medir(pt, 3.0, PackedFloat32Array([15.0]), 3.0)); x.s = 15; x.v = 9.0; x.alvo_v = 9.0; x.freeze = false; x.colocar(); x.visible = true
			var v: float = kmh / 3.6; c.reparar(); c.alvo_trav = 0; c.alvo_acel = 0; c.alvo_dir = 0; var o := x.global_position; var dp := d
			match tipo:
				0: o -= d * 7
				1: o += d * 9; dp = -d
				2: o += ld * 4.5 + d * 9.0 * 1.4 / v; dp = -ld
				3: o -= d * 7; o += ld * .95
			c.repor(o + Vector3(0, .15, 0), atan2(-dp.x, -dp.z)); await passos(1); c.linear_velocity = dp * v; for r in c.rodas: r.w = v / c.d.raio
			var mx := 0.0; var mn := 0.0; var wm := 0.0; var bateu := false; var perto := 99.0
			for i in 600:
				await passos(1); perto = minf(perto, x.global_position.distance_to(c.global_position)); if i == 90: c.alvo_trav = 1
				var g := x.global_position; var chao := m.altura(g.x, g.z); var h := espaco.intersect_ray(PhysicsRayQueryParameters3D.create(g + Vector3(0, 1.2, 0), g - Vector3(0, 30, 0), 2, [x.get_rid()])); if h and h.position.y > chao: chao = h.position.y
				var centro := (x.global_transform * Vector3(0, .75, 0)).y - chao; bateu = bateu or x.solto > 0; if bateu: mx = maxf(mx, centro - .75); mn = minf(mn, centro - .0); wm = maxf(wm, x.angular_velocity.length())
			if not bateu: falhou += 1
			tot += 1; var mau := mx > 2.5 or mn < -.1; maus += int(mau); alto = maxf(alto, mx); fundo = minf(fundo, mn); roda = maxf(roda, wm)
			if mau or OS.has_environment("TRACO"): print("  %s a %d km/h em %s%s: sobe %.1f m, desce %.1f m, roda %.1f rad/s, bateu %s (%.1f m), fim de pe %.2f a %.1f m do chao" % [nomes[tipo], kmh, st, " (ponte)" if ponte else "", mx, mn, wm, bateu, perto, x.global_transform.basis.y.y, x.global_position.y - m.altura(x.global_position.x, x.global_position.z)])
			x.queue_free(); tr.carros.erase(x)
	ok("os carros batidos nem voam nem passam o chao", maus <= 1 and falhou < 8, "%d maus em %d, %d sem contacto; pior subida %.1f m, pior descida %.1f m, rotacao %.1f rad/s" % [maus, tot, falhou, alto, fundo, roda])

## capota do S2000: so mexe devagar, some a lona e os vidros, ve-se o interior, e fica gravada
func capota(_op) -> void:
	var p = principal; p.gar.atual = "s2000"; p.gar.meu().erase("aberta"); p.atualizar_carro(); p.jogar(); var c: Carro = p.carro; await passos(30)
	ok("o S2000 tem capota e comeca fechada", c.capota != null and not c.capota.aberta and c.mats.capota.albedo_color.a == 1)
	var e := InputEventAction.new(); e.action = "capota"; e.pressed = true
	await _lancar(c, 60 / 3.6, 3); p._unhandled_input(e); ok("a 60 km/h nao mexe", not c.capota.aberta)
	c.linear_velocity = Vector3.ZERO; c.vel = 0; p._unhandled_input(e); ok("parado abre", c.capota.aberta)
	for i in 40: await get_tree().process_frame
	ok("a meio ve-se a lona a dobrar", c.capota.pano.visible, c.capota.x)
	for i in 400: await get_tree().process_frame
	ok("aberta: sem lona nem vidro, com o interior a vista", c.capota.x == 1 and c.mats.capota.albedo_color.a == 0 and c.mats.vidro.albedo_color.a == 0 and c.interior.visible and not c.capota.pano.visible)
	p._cam(2, true); p._cam(0, true); ok("trocar de camara nao esconde o interior", c.interior.visible)
	var g := Garagem.new(); g.ler(JSON.parse_string(JSON.stringify(p.gar.guardar()))); ok("fica gravada", g.meus.s2000.get("aberta", false) == true)
	p.gar.atual = "golf"; p.atualizar_carro(); ok("os outros nao tem", p.carro.capota == null); p.gar.atual = "s2000"; p.atualizar_carro(); ok("volta aberta", p.carro.capota.x == 1 and p.carro.mats.capota.albedo_color.a == 0)
	p.carro.capota.mudar(); for i in 400: await get_tree().process_frame
	ok("fecha outra vez", p.carro.capota.x == 0 and p.carro.mats.vidro.albedo_color.a == 1 and not p.carro.interior.visible)
## fumo preto: so nos carros que o tem, so perto do corte e com o pe a fundo, e nada na qualidade mais baixa
func fumo(op) -> void:
	if op.size() and op[0] == "fotos": await load("res://testes/teste_fumo.gd").new().fotos(self, op[1]); return
	var p = principal; var f: Efeitos = p.efeitos; var bolas := {}
	for id in ["golf", "golf3", "leon"]:
		p.gar.atual = id; p.atualizar_carro(); var c: Carro = p.carro; c.motor_ligado = true; var tem: bool = id != "leon"; bolas[id] = f.preto.amount
		for x in [[.97, 1.0, tem], [.60, 1.0, false], [.97, 0.0, false]]:
			c.rpm = c.d.rpm_max * x[0]; c.acel = x[1]; c.turbo = 1.0; for i in 200: f._preto(c, 1 / 60.0, 2)
			ok("%s a %.0f%% das rotacoes, pedal %.0f: %s" % [id, x[0] * 100, x[1] * 100, "fuma" if x[2] else "limpo"], f.preto.emitting == x[2], snappedf(f.preto_k, .01))
		c.rpm = c.d.rpm_max; c.acel = 1; for i in 200: f._preto(c, 1 / 60.0, 0)
		ok("%s: qualidade baixa sem fumo" % id, not f.preto.emitting)
	ok("o Golf IV fuma mais do que o Golf 3, e menos do que os pneus", bolas.golf > bolas.golf3 * 2 and bolas.golf3 <= 30 and bolas.golf <= f.fumo[0].amount * 3, bolas)
	p.gar.atual = "golf"; p.atualizar_carro(); var g: Carro = p.carro; g.motor_ligado = true; g.rpm = g.d.rpm_max; g.acel = 1; g.turbo = 1; var med := []
	for v in [0.0, 25.0]:
		g.vel = v; for i in 200: f._preto(g, 1 / 60.0, 2)
		med.append([f.preto.amount * f.preto.amount_ratio, f.preto.lifetime])
	ok("Golf IV: parado nao junta mais bolas, a andar deixa um rasto de mais de 3 s", med[0][0] < 73 and med[0][1] < 1.8 and med[1][1] > 3 and not f.preto.local_coords, med)
	g.vel = 25; for i in 60: f._preto(g, 1 / 60.0, 2)
	g.vel = 0; g.acel = 0; for i in 170: f._preto(g, 1 / 60.0, 2)
	ok("Golf IV: parar depressa nao apaga o rasto", f.preto.lifetime > 3, f.preto.lifetime); for i in 300: f._preto(g, 1 / 60.0, 2)
	ok("Golf IV: algum tempo depois de parar volta a nuvem curta", f.preto.lifetime < 1.8, f.preto.lifetime)
	# tecla F: fuma enquanto esta carregada, mas so quando nao ha nada para aceitar
	var tecla := func(v: bool): var e := InputEventKey.new(); e.physical_keycode = KEY_F; e.keycode = KEY_F; e.pressed = v; Input.parse_input_event(e)
	p.jogar(); await passos(60); manda = false; var q0: int = p.d.qualidade; p.d.qualidade = 2
	for id in ["golf", "golf3", "leon"]:
		p.gar.atual = id; p.atualizar_carro(); await passos(60); var c: Carro = p.carro; c.motor_ligado = true; p.trab.resultado = {}; await passos(120)
		ok("%s: ao ralenti e sem tecla nao fuma" % id, not f.preto.emitting); tecla.call(true); await passos(60); ok("%s: com a F carregada %s" % [id, "fuma" if id != "leon" else "nada muda"], f.preto.emitting == (id != "leon"), snappedf(f.preto_k, .01))
		tecla.call(false); await passos(240); ok("%s: ao largar para" % id, not f.preto.emitting)
	p.gar.atual = "golf"; p.atualizar_carro(); await passos(60); p.carro.motor_ligado = true; p.trab.resultado = {titulo = "x", linhas = [], total = 1}; tecla.call(true); await passos(60); ok("com um resultado aberto a F fecha-o e nao fuma", p.trab.resultado.is_empty() and not f.preto.emitting); tecla.call(false); await passos(5)
	p.d.qualidade = 0; tecla.call(true); await passos(3); ok("na qualidade Baixa avisa e nao fuma", not p.carro.pede_fumo and p.aviso.text.contains("Baixa"), p.aviso.text); tecla.call(false); p.d.qualidade = q0; manda = true
## nitro: de 60 a 120 km/h com cada garrafa, e se o carro continua direito. Nos de tracao atras com mais de 280 cv quem manda e a aderencia, por isso as garrafas empatam
func nitro(_op) -> void:
	var p = principal; p.jogar(); await _pista(); p.set_process(false); p.set_physics_process(false); var ts := []; var torto := 0.0; var cv := 0.0; var fs := []
	for n in 4:
		p.gar.meu().nitro = n; p.atualizar_carro(); var c: Carro = p.carro; c.freeze = false; c.auto = true; cv = Garagem.resumo(c.d).cv; fs.append(float(c.d.get("nitro", 0.0))); await _lancar(c, 55 / 3.6, 2); c.garrafa = 1; var i := 0; var t0 := 0; var t1 := 0
		while i < 4800 and t1 == 0:
			c.alvo_trav = 0; c.alvo_acel = 1; c.guiar(0, 1 / 120.0, false); c.pede_nitro = n > 0 and c.garrafa > 0; await passos(1); i += 1
			if t0 == 0 and c.vel * 3.6 >= 60: t0 = i
			if c.vel * 3.6 >= 120: t1 = i
			torto = maxf(torto, absf(c.beta))
		ts.append((t1 - t0) / 120.0 if t1 else 99.0)
	var des: String = "%s %.0f cv, forca extra %s, 60 a 120: %s s, ganho %s %%" % [p.gar.atual, cv, fs.map(func(x): return snappedf(x, .01)), ts.map(func(x): return snappedf(x, .1)), ts.map(func(x): return roundi((1 - x / ts[0]) * 100))]
	p.gar.meu().nitro = 0; p.atualizar_carro(); var k: Carro = p.carro; k.freeze = false; k.auto = true; await _lancar(k, 55 / 3.6, 2); k.zonas[0] = 1.0; var j := 0; var j0 := 0
	while j < 6000 and k.vel * 3.6 < 120: k.alvo_acel = 1; k.guiar(0, 1 / 120.0, false); await passos(1); j += 1; j0 = j if k.vel * 3.6 < 60 else j0
	ok("com a frente partida ainda anda", (j - j0) / 120.0 < ts[0] * 1.45, "60 a 120 em %.1f s, em bom estado %.1f" % [(j - j0) / 120.0, ts[0]])
	ok("cada garrafa anda mais do que a anterior", ts[3] < ts[2] + .15 and ts[2] < ts[1] + .15 and ts[1] < ts[0] and fs[3] > fs[2] and fs[2] > fs[1], des); ok("continua direito", torto < .06, "%.3f" % torto)
## tracao: em curva a 45 km/h acelera a fundo. Tracao a frente alarga (roda menos), atras solta a traseira, as quatro ficam no meio. Mede quem patina e o que muda na rotacao
func tracao(op) -> void:
	await _pista(); var c: Carro = principal.carro; var dt := 1 / 120.0; c.auto = true; var vi := float(op[0]) / 3.6 if op.size() else 12.5
	for tc in [true, false]:
		await _lancar(c, vi, 2 if vi < 16 else 3); c.tc_on = tc; c.livre = not tc; var yr0 := 0.0; var pf := 0.0; var pt := 0.0; var bm := 0.0; var graus := 0.0; var g0 := 0.0
		for i in 360:
			c.alvo_trav = 0; c.alvo_acel = .25 if i < 120 else 1.0; c.guiar(1.0, dt, false); await passos(1); var w := absf(c.angular_velocity.y)
			if i > 60 and i < 120: yr0 += c.linear_velocity.length() / maxf(w, .05) / 59.0; g0 += w * dt
			if i > 160 and i < 320: graus += c.linear_velocity.length() / maxf(w, .05) / 159.0; pf = maxf(pf, maxf(c.rodas[0].kappa, c.rodas[1].kappa)); pt = maxf(pt, maxf(c.rodas[2].kappa, c.rodas[3].kappa)); bm = maxf(bm, absf(c.beta))
		print("  %s, %s, controlo %s: raio da curva de %.0f para %.0f m; patina a frente %.2f, atras %.2f; deriva %.0f graus; sai a %.0f km/h" % [c.d.nome, c.d.traccao, "ligado" if tc else "desligado", yr0, graus, pf, pt, rad_to_deg(bm), c.vel * 3.6])
		var f: bool = c.d.traccao != "tras"; var a: bool = c.d.traccao != "frente"; ok("so patinam as rodas com motor", (f or pf < .35) and (a or pt < .35))
## sitios [N]: vai pelo GPS a cada sitio feito a pedido, nos dois sentidos quando interessa; nas oficinas e nos stands entra no lugar, para e volta a sair para a rua
func sitios(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); p.transito.ligar(false); var pasta: String = m.pasta
	var V := func(x: float, z: float) -> Vector3: return Vector3(x, m.altura(x, z), z)
	var D := [["N222 ate a Inha", V.call(2905, -1535), V.call(2989, -1660)], ["Inha ate a N222", V.call(2989, -1660), V.call(2880, -1533)], ["Rua de Valcova ate a estrada nova", V.call(2200, -1500), V.call(3200, -1800)], ["estrada nova ate a Rua de Valcova", V.call(3200, -1800), V.call(2200, -1500)],
		["escolas de Canedo", V.call(170, -100), V.call(-60, -390)], ["BP de Giao", V.call(-1330, 1180), V.call(-1130, 1290)], ["Lobao, igreja ate aos predios", V.call(-1900, 2600), V.call(-2290, 2790)], ["Rua Principal de Canedo", V.call(260, 160), V.call(-300, 420)], ["reta de Giao", V.call(-690, 940), V.call(-400, 1720)]]
	for i in D.size():
		if op.size() and int(op[0]) != i: continue
		var rt: PackedVector3Array = p.trab.rede.tracar(D[i][1], D[i][2]); ok("ha caminho: " + D[i][0], rt.size() > 2, "%.0f m, de %s a %s" % [Rede.comprimento(rt), rt[0].round() if rt.size() else "", rt[-1].round() if rt.size() else ""])
		if rt.size() > 2: await _leva(D[i][0], CarroIA.medir(rt, 5.0, PackedFloat32Array([18.0]), 3.0), .85)
	var L: Array = JSON.parse_string(FileAccess.get_file_as_string(pasta + "/mapa.json")).get("locais_jogo", [])
	for i in L.size():
		if op.size() and int(op[0]) != i + 20: continue
		if L[i].id == "tx_carro": continue       # e onde esta o taxi estacionado
		var l: Dictionary = L[i]; var q: Vector3 = V.call(l.x, l.z); var f := Vector3(-sin(l.r), 0, -cos(l.r)); await _carregado(q); c.repor(q + Vector3(0, .3, 0), l.r); await passos(240)
		ok(l.id + ": lugar direito e livre", c.global_basis.y.y > .9975 and Vector2(c.global_position.x - q.x, c.global_position.z - q.z).length() < 1.2 and absf(q.y - l.y) < .15, "inclinado %.1f graus, em %s" % [rad_to_deg(acos(minf(c.global_basis.y.y, 1))), c.global_position])
		var e: Dictionary = m.estrada_proxima(q, 60); if e.is_empty(): ok(l.id + ": rua perto", false); continue
		var longe := PackedVector3Array(); var melhor := 0.0; var volta := 9.0
		for k in 12:       # um ponto da rede a uns 150 m, para chegar pela rua
			var a := k * TAU / 12; var x := m.estrada_proxima(q + Vector3(cos(a), 0, sin(a)) * 150, 60); if x.is_empty(): continue
			var r: PackedVector3Array = p.trab.rede.tracar(x.p, e.p); var n := Rede.comprimento(r); var k2 := _volta(r); if r.size() > 2 and n > 80 and n < 700 and k2 < volta: volta = k2; melhor = n; longe = r       # o caminho com a curva menos apertada: o condutor de teste nao faz manobras
		ok(l.id + ": ha rua ate la", longe.size() > 2, "%.0f m; a rua passa a %.1f m do lugar" % [melhor, e.p.distance_to(q)]); if longe.size() < 3: continue
		var ent := longe.duplicate(); while ent.size() > 2 and ent[-1].distance_to(e.p) < (2 if l.id == "of_lobao" else 7): ent.remove_at(ent.size() - 1)
		if l.id == "tx_jorge":       # rua estreita e portao de 4,2 m: como qualquer condutor, abre para o meio da rua, passa um pouco a frente e so entao vira
			var fora: Vector3 = (e.p - q).normalized(); var anda: Vector3 = (e.p - ent[-1]).slide(fora).normalized(); ent.append(e.p + fora * 1.8 - anda * 3.0); ent.append(e.p + fora * 1.1 + anda * 3.5)
		if l.id == "of_lobao": ent.append(e.p)       # portao entre dois muros: vai ate a frente dele e so depois vira, sem cortar a esquina
		ent.append(e.p.lerp(q, .5)); ent.append(q); await _leva(l.id + ": entra", CarroIA.medir(ent, 4.0, PackedFloat32Array([6.0]), 2.0), .7, 2.5)
		c.repor(q + Vector3(0, .3, 0), l.r); var sai := longe.duplicate(); sai.reverse(); while sai.size() > 2 and sai[0].distance_to(q) < 14: sai.remove_at(0)
		var frente: bool = f.dot(sai[0] - q) > 0; sai.insert(0, e.p); 
		if frente: sai.insert(0, q + f * 3); sai.insert(0, q)
		if frente: await _leva(l.id + ": sai de frente", CarroIA.medir(sai, 4.0, PackedFloat32Array([6.0]), 2.0), .7)
		else: print("    ", l.id, ": sai de marcha atras")
## canedo [SITIO]: passa a conduzir, nos dois sentidos, a frente de cada sitio refeito em Canedo, e entra e sai do patio do posto da GNR
func canedo(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); p.transito.ligar(false)
	var V := func(x: float, z: float) -> Vector3: return Vector3(x, m.altura(x, z), z)
	for l in [["posto da GNR", 300, -180, 540, -275], ["escola", 170, -300, -60, -430], ["Senhora da Piedade", 445, -400, 400, -600], ["Santa Ana", 1230, -1020, 1420, -1100], ["Senhora das Dores", 1760, -1760, 1850, -1900], ["Santa Luzia", -430, -1230, -600, -1340], ["capela mortuaria", 270, 170, 400, 130], ["igreja", -40, 30, 140, -30], ["estadio", 1645, -225, 1960, -101]]:
		if op.size() and not op[0] in l[0]: continue
		for v in 2:
			var a: Vector3 = V.call(l[1 + 2 * v], l[2 + 2 * v]); var b: Vector3 = V.call(l[3 - 2 * v], l[4 - 2 * v]); var rt: PackedVector3Array = p.trab.rede.tracar(a, b); var n: String = l[0] + (", ida" if v == 0 else ", volta")
			ok("ha caminho: " + n, rt.size() > 2, "%.0f m" % Rede.comprimento(rt))
			if rt.size() > 2: c.dano = 0; await _leva(n, CarroIA.medir(rt, 5.0, PackedFloat32Array([14.0]), 3.0), .85); ok("sem bater: " + n, c.dano < .005, "dano %.3f" % c.dano)
	var pt := PackedVector3Array([V.call(478, -248.2), V.call(472, -246), V.call(467.5, -243), V.call(465.6, -239), V.call(465, -234), V.call(465.6, -226), V.call(468, -216)])
	c.dano = 0; olha = 2.5; await _leva("patio da GNR, entra", CarroIA.medir(pt, 4.0, PackedFloat32Array([4.0]), 2.0), .7, 2.5); pt.reverse(); await _leva("patio da GNR, sai", CarroIA.medir(pt, 4.0, PackedFloat32Array([4.0]), 2.0), .7, 2.5); olha = 5.0; ok("portao da GNR livre", c.dano == 0, "dano %.3f" % c.dano)
	if op.size() and not op[0] in "estadio": return
	pt = PackedVector3Array([V.call(1770.0, -85.3), V.call(1778.6, -91.9), V.call(1784.8, -95.9), V.call(1789.7, -97.2), V.call(1794.1, -96.5), V.call(1798.9, -92.9), V.call(1804.7, -88.9), V.call(1810.0, -89.2), V.call(1815.2, -92.7), V.call(1822.7, -100.9), V.call(1837.2, -104.9), V.call(1847.2, -104.8)])
	c.dano = 0; olha = 2.5; await _leva("estadio das Valadas, entra no campo", CarroIA.medir(pt, 4.0, PackedFloat32Array([4.0]), 2.0), .7, 2.5); pt.reverse(); await _leva("estadio das Valadas, sai", CarroIA.medir(pt, 4.0, PackedFloat32Array([4.0]), 2.0), .7, 2.5); olha = 5.0; ok("portao do estadio livre", c.dano == 0, "dano %.3f" % c.dano)
func _volta(r: PackedVector3Array) -> float:
	var q := PackedVector2Array(); var maior := 0.0
	for x in r: if q.is_empty() or q[-1].distance_to(Vector2(x.x, x.z)) > 3: q.append(Vector2(x.x, x.z))
	for i in range(2, q.size() - 2): maior = maxf(maior, absf((q[i] - q[i - 2]).angle_to(q[i + 2] - q[i])))
	return maior
## leva o carro por um percurso ja medido; diz se chegou, e o maior solavanco
func _leva(nome: String, prc: Dictionary, forca: float, fim := 12.0) -> void:
	var c: Carro = principal.carro; var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await _carregado(prc.pts[0]); c.alvo_acel = 0; c.alvo_trav = 1; await passos(120); c.alvo_trav = 0; var s := 1.0; var t := 0.0; var par := 0.0; var salto := 0.0; var onde := Vector3.ZERO; var dano := c.dano
	while s < prc.acum[-1] - fim and par < 8 and t < 300:
		s = _piloto(c, prc, s, forca); await passos(1)
		if c.dano > dano: dano = 9.0; print("    bateu em ", c.global_position, " a ", roundf(c.vel * 3.6), " km/h, contra ", c.get_colliding_bodies().map(func(b): return b.get_parent().name + "/" + b.name))
		t += 1 / 120.0; par = par + 1 / 120.0 if c.vel < .4 else 0.0
		if t > 1 and absf(c.acel_g.y) > salto: salto = absf(c.acel_g.y); onde = c.global_position.round()
	ok("chega: " + nome, s >= prc.acum[-1] - fim and salto < 2.5, "%.0f de %.0f m em %.0f s, em %s, vertical max %.1f g em %s" % [s, prc.acum[-1], t, c.global_position.round(), salto, onde]); c.alvo_acel = 0.0
## faixas [PARTE DE]: em todas as ruas alcatroadas ou em paralelo, nos dois sentidos, ve se ha muros, casas ou pilares na faixa da direita (carro de 1,9 m a um quarto da largura do eixo; ao meio nas ruas com menos de 4 m, onde so cabe um)
func faixas(op) -> void:
	var p = principal; var m: Mundo = p.mundo; p.transito.ligar(false); p.jogar(); p.carro.freeze = true; var esp: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state; var qual := int(op[0]) if op.size() else 0; var de := int(op[1]) if op.size() > 1 else 1
	var zonas_ := {}; var n := 0; var maus := []
	var bar: Array = p.portagens.vias.filter(func(v): return not v.verde).map(func(v): return v.forma.get_parent().get_rid())
	for i in m.estradas.size():
		var e: Dictionary = m.estradas[i]
		if int(e.s) == 3 or e.c in ["pedestrian", "footway", "steps", "path", "cycleway", "track"]: continue
		for a in e.p.size() - 1:
			var A := Vector3(e.p[a][0], e.p[a][1], e.p[a][2]); var B := Vector3(e.p[a + 1][0], e.p[a + 1][1], e.p[a + 1][2]); var L := A.distance_to(B); var t := (B - A); t.y = 0; if t.length() < .1: continue
			var lado := t.normalized().cross(Vector3.UP); var s := 0.0
			while s < L:
				var q := A.lerp(B, s / L); var z := Vector2i(floori(q.x / 160.0), floori(q.z / 160.0)); if not zonas_.has(z): zonas_[z] = []
				zonas_[z].append([q, lado, i]); s += 1.0
	var ch := zonas_.keys(); ch.sort()
	for k in range(floori(ch.size() * qual / float(de)), floori(ch.size() * (qual + 1) / float(de))):
		var z: Vector2i = ch[k]; var o := Vector3(z.x * 160.0 + 80, 0, z.y * 160.0 + 80); o.y = m.altura(o.x, o.z); p.carro.global_position = o + Vector3(0, 60, 0); await _carregado(o)
		for x in zonas_[z]:
			var e: Dictionary = m.estradas[x[2]]; var d := float(e.w) * .25
			for l in ([0.0] if e.o or float(e.w) < 4.0 else [-d, d]):
				n += 1; var c: Vector3 = x[0] + x[1] * l + Vector3(0, .75, 0); var r := PhysicsRayQueryParameters3D.create(c - x[1] * .95, c + x[1] * .95, 2); r.exclude = bar; r.hit_from_inside = true; r.hit_back_faces = true; var h := esp.intersect_ray(r)
				if h and not h.collider is AnimatableBody3D and not maus.any(func(u): return u.distance_to(h.position) < 5): maus.append(h.position); print("  mau %.1f %.1f %.1f | %s | largura %.1f | a %.2f m do eixo | %s" % [h.position.x, h.position.y, h.position.z, e.n, e.w, absf((h.position - x[0]).dot(x[1])), str(h.collider.get_path()).right(70) + " " + str(h.collider.get_child(0).shape if h.collider.get_child_count() else null)])
	ok("faixas livres", maus.is_empty(), "%d sitios em %d pontos" % [maus.size(), n])

## batidas x,z x,z ...: o que ha a volta de um sitio onde o carro bateu (sitios tirados do registo do jogo)
func batidas(op) -> void:
	var p = principal; var m: Mundo = p.mundo; p.transito.ligar(false); p.jogar(); p.carro.freeze = true; var esp: PhysicsDirectSpaceState3D = p.get_world_3d().direct_space_state
	for o in op:
		var a: PackedStringArray = o.split(","); var q := Vector3(float(a[0]), 0, float(a[1])); q.y = m.altura(q.x, q.z); p.carro.global_position = q + Vector3(0, 60, 0); await _carregado(q)
		var e: Dictionary = m.estrada_para(Vector2(q.x, q.z)); var es: Dictionary = m.estradas[e.i]; q.y = e.p.y; print("sitio %s: %s, largura %.1f, a %.1f m do eixo, chao %.1f estrada %.1f" % [o, es.n, es.w, e.d, m.altura(q.x, q.z), e.p.y])
		for h in [.45, 1.0]:
			var v := []
			for k in 24:
				var d := Vector3(sin(k * TAU / 24), 0, cos(k * TAU / 24)); var c: Vector3 = q + Vector3(0, h, 0); var r := PhysicsRayQueryParameters3D.create(c, c + d * 9, 0xffffffff, [p.carro.get_rid()]); var x := esp.intersect_ray(r)
				if x: var u: Dictionary = m.estrada_para(Vector2(x.position.x, x.position.z)); v.append("%d graus %.1f m (%.1f, %.1f), a %.1f do eixo de %.1f, normal y %.1f" % [k * 15, c.distance_to(x.position), x.position.x, x.position.z, u.d, m.estradas[u.i].w, x.normal.y])
			print("  a %.2f m: " % h); for x in v: print("     ", x)
	ok("batidas vistas", true)

## arrasto: com ecra, mede o mapa aberto parado e a ser arrastado e aproximado (sem o 3D, para so contar o mapa)
func arrasto(op) -> void:
	var p = principal; p.hora = 10.0; p.jogar(); p.abrir_mapa(true); get_viewport().disable_3d = true
	for z in [.25, .6, 1.4, 3.0]:
		p.mapa.zoom = z; p.mapa.centro = Vector2(-1500, 200); for i in 8: await get_tree().process_frame
		for modo in ["parado", "arrastar", "zoom"]:
			var u := Time.get_ticks_usec(); var pior := 0; var n := 40
			for i in n:
				if modo == "arrastar": p.mapa.centro += Vector2(9, 4) / z
				elif modo == "zoom": p.mapa.zoom = z * (1 + .01 * i)
				var a := Time.get_ticks_usec(); await get_tree().process_frame; pior = maxi(pior, Time.get_ticks_usec() - a)
			print("  mapa zoom %.2f %s: %.1f ms por imagem, pior %.1f" % [z, modo, (Time.get_ticks_usec() - u) / 1000.0 / n, pior / 1000.0])
			if modo == "arrastar" and op.size(): await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_jpg("%s/arrasto_%.0f.jpg" % [op[0], z * 100], .9)
	get_viewport().disable_3d = false; ok("mapa mede", true)
## o carro com que se comeca: pintura que nao se muda, jogo novo, jogos antigos e venda do A 180
func canidio(_op) -> void:
	var p = principal; var g := Garagem.new(); var me = p.menus
	ok("jogo novo: so o Civic Canidio e a mota, de graca e prontos a andar", g.atual == "canidio" and g.meus.keys() == ["canidio", "ktm"] and g.lugares() == 3 + 1 and Garagem.ficha("canidio").preco == 0, g.meus.keys())
	ok("vem com a pintura de origem, que se pode mudar e a que se volta", g.de_origem() and g.cor() == Garagem.ficha("canidio").origem and g.pintar(7, 99999) == 250 and g.cor() == Garagem.CORES[7][1] and g.pintar(-1, 0) == 0 and g.de_origem(), g.razao)
	var v := Garagem.new(); v.ler(JSON.parse_string(JSON.stringify({meus = {vale = {motor = 2, cor = 7}, clio = {cor = 3}, golf = {}}, atual = "vale", xp = 500, base = 3, garagens = ["vm"]})))
	ok("jogo antigo: ficam os carros, as cores e o carro em uso", v.atual == "vale" and v.meus.size() == 5 and int(v.meus.vale.motor) == 2 and int(v.meus.vale.cor) == 7 and int(v.meus.clio.cor) == 3, v.meus.keys())
	ok("jogo antigo: o Civic e a mota trazem os lugares deles", v.meus.has("canidio") and v.lugares() == 3 + 1 + 1 + 2, v.lugares()); var w := Garagem.new(); w.ler(JSON.parse_string(JSON.stringify(v.guardar()))); ok("e so uma vez", w.lugares() == v.lugares() and w.meus.size() == 5)
	# carros que sairam na 0.37: trocados ou pagos, e so uma vez
	var u := Garagem.new(); u.ler(JSON.parse_string(JSON.stringify({meus = {canidio = {}, turbo = {motor = 2, cor = 7, cores = [7]}, estrela = {pneus = 1}, deriva = {}, corsa = {motor = 1}}, atual = "turbo", xp = 900, base = 6})))
	var pago: int = (9500 - int(Garagem.ficha("golf3").preco)) + (34000 - int(Garagem.ficha("supra").preco)) + 13500 + 62000 + int(round(900 * (1 + 62000 / 30000.0) / 50.0)) * 50
	ok("carros que sairam: Golf 3 e Supra ficam com as melhorias e a cor", u.atual == "golf3" and int(u.meus.golf3.motor) == 2 and int(u.meus.golf3.cor) == 7 and int(u.meus.supra.pneus) == 1 and not ["turbo", "estrela", "deriva", "corsa"].any(func(q): return u.meus.has(q)), u.meus.keys())
	ok("carros que sairam: o dinheiro volta", u.devolver_dinheiro == pago and u.saidos.size() == 4 and u.lugares() == 6 + 1, [u.devolver_dinheiro, pago, u.lugares()]); var u2 := Garagem.new(); u2.ler(JSON.parse_string(JSON.stringify(u.guardar()))); ok("  e so uma vez", u2.devolver_dinheiro == 0 and u2.saidos.is_empty() and u2.meus.size() == u.meus.size())
	u.ler(JSON.parse_string(JSON.stringify({meus = {canidio = {}, deriva = {}}, atual = "deriva", base = 3}))); ok("quem ia no Deriva fica com um carro que tem", u.atual == Garagem.INICIAL and u.devolver_dinheiro == 13500)
	# jogo que ja nao tem o Civic nem a mota: nao voltam sozinhos, e recuperam-se de graca no stand
	var f := Garagem.new(); f.ler(JSON.parse_string(JSON.stringify({meus = {golf3 = {motor = 1}}, fora = ["canidio", "ktm"], atual = "golf3", base = 8, xp = 3747}))); var f2 := Garagem.new(); f2.ler(JSON.parse_string(JSON.stringify(f.guardar())))
	ok("garagem so com o Golf 3", [f, f2].all(func(q): return q.meus.keys() == ["golf3"] and q.atual == "golf3" and q.lugares() == 8), [f2.meus.keys(), f2.lugares()])
	ok("o Civic e a mota voltam de graca", f2.comprar_carro("ktm", 0) == 0 and f2.comprar_carro("canidio", 0) == 0 and f2.fora.is_empty() and f2.lugares() == 9 and f2.meus.size() == 3, [f2.razao, f2.fora, f2.lugares()])
	f.ler({meus = {}, fora = ["canidio", "ktm"], base = 3}); ok("nunca se fica sem carro", f.meus.keys() == ["canidio"] and f.atual == "canidio"); f.ler({meus = {ktm = {}}, fora = ["canidio"], atual = "ktm", base = 3}); ok("so com a mota tambem da", f.meus.size() == 1 and f.meus.has("ktm") and f.atual == "ktm"); f.ler({}); ok("um jogo novo comeca com os dois", f.meus.size() == 2 and f.fora.is_empty())
	g.xp = 99999; ok("jogo novo: o A 180 compra-se", g.comprar_carro("vale", 99999) == Garagem.ficha("vale").preco and g.meus.has("vale")); g.garagens = ["vm", "fagilde", "giao"]
	for c in Garagem.CARROS: g.comprar_carro(c.id, 999999)
	ok("ha lugar para todos os carros", g.meus.size() == Garagem.CARROS.filter(func(q): return not q.get("achado", false)).size() and not g.meus.has("xf17"), "%d em %d lugares" % [g.meus.size(), g.lugares()])
	await p.novo(3); await passos(30); ok("Jogar abre com ele", p.gar.atual == "canidio" and p.carro.d.nome == "Honda Civic Canidio" and p.carro.mats.pintura.albedo_color == p.gar.cor())
	ok("as tres cores da pintura estao no carro", ["pintura_laranja", "pintura_verde", "pintura_verde2"].all(func(n): return p.carro.mats.has(n) and p.carro.mats[n].clearcoat_enabled))
	p.gar.xp = 99999; p.trab.dinheiro = 50000; p.pausa(); me.antes = p.gar.atual; me.aba = "pintura"; me.mostrar("garagem"); await passos(3); var bs: Array = me.coluna.find_children("*", "Button", true, false).filter(func(b): return b.text.contains("Azul") or b.text.contains("Pintar") or b.text.contains("Laranja"))
	ok("na oficina de pintura ha cores para ele", bs.size() > 0, bs.map(func(b): return b.text)); me.aba = "jantes"; me.mostrar("garagem"); await passos(3); ok("mas as jantes montam-se", me.coluna.find_children("*", "Button", true, false).size() > 5)
	p.gar.meus.vale = p.gar._novo(); p.gar.atual = "vale"; p.atualizar_carro(); me.antes = "vale"; me.aba = "pintura"; me.mostrar("garagem"); await passos(3); ok("nos outros carros as cores continuam la", me.coluna.find_children("*", "Button", true, false).size() >= Garagem.CORES.size()); p.voltar_ao_jogo() if p.has_method("voltar_ao_jogo") else p.jogar(); DirAccess.remove_absolute(p.JOGO % 3)

## mede o piso das autoestradas e dos acessos, de metro a metro e em tres faixas, tal como o carro o le (terreno ou tabuleiro), a procura de lombas, degraus e buracos
## autoestradas K N mede so a parte K de N. Falha acima de 0,5 g ou com degraus de mais de 8 cm; os melhores asfaltos do mapa andam por 0,05 g
func autoestradas(op) -> void:
	var p = principal; var m: Mundo = p.mundo; var c: Carro = p.carro; p.jogar(); c.freeze = true; var esp := p.get_world_3d().direct_space_state as PhysicsDirectSpaceState3D; var km := 0.0; var maus := []; var pior := 0.0; var soma := 0.0; var ns := 0; var deg := 0.0
	var A := m.estradas.filter(func(e): return e.c == "motorway")
	var bar: Array = [c.get_rid()] + p.portagens.vias.filter(func(v): return not v.verde).map(func(v): return v.forma.get_parent().get_rid())      # as barreiras fechadas nao sao piso
	var kk := 0
	for e: Dictionary in A:
		kk += 1; if op.size() > 1 and kk % int(op[1]) != int(op[0]): continue
		var q: Array = e.p.map(func(v): return Vector3(v[0], v[1], v[2]))
		var pontas := [[0.0, e.w], [0.0, e.w]]      # comprimento juntado em cada ponta e largura que la ha: onde a estrada estreita mede-se so a parte que continua
		for volta in 2:      # junta 40 m do troco que segue em cada ponta, para medir tambem as ligacoes
			var melhor := .8; var junta := []; var lj: float = e.w; var d0: Vector3 = (q[-1] - q[-2]).normalized()
			for o: Dictionary in A:
				if o == e: continue
				var w: Array = o.p.map(func(v): return Vector3(v[0], v[1], v[2]))
				for k in 2:
					if k: w.reverse()
					if w[0].distance_to(q[-1]) < .3 and (w[1] - w[0]).normalized().dot(d0) > melhor: melhor = (w[1] - w[0]).normalized().dot(d0); junta = w.duplicate(); lj = minf(e.w, o.w)
			var ac := 0.0
			for k in range(1, junta.size()):
				if ac > 40: break
				ac += junta[k].distance_to(junta[k - 1]); q.append(junta[k])
			pontas[1 - volta] = [ac, lj]; q.reverse()
		var cur := Curve3D.new(); cur.bake_interval = .5; for v in q: cur.add_point(v)
		var L := cur.get_baked_length(); km += L / 1000
		var ys := [[], [], []]; var ps := []
		for s in int(L):
			var a := cur.sample_baked(s); var b := cur.sample_baked(minf(s + 1.0, L)); var t := (b - a).normalized(); var la := t.cross(Vector3.UP).normalized(); ps.append(a)
			if c.global_position.distance_to(a) > 130 and m.no_mapa(a.x, a.z, 60): c.global_position = a + Vector3(0, 1, 0); m.actualizar(a, true); await _carregado(a)
			var larg: float = pontas[0][1] if s < pontas[0][0] + 3 else pontas[1][1] if s > L - pontas[1][0] - 3 else e.w
			for f in 3:
				var meia: float = minf(larg * .3, 1.3) if p.portagens.centros.any(func(o): return o.distance_to(a) < 27) else larg * .3; var x: Vector3 = a + la * meia * float([-1, 0, 1][f]);      # entre as ilhas da portagem a via e mais estreita
				var y: float = m.altura(x.x, x.z); var r := PhysicsRayQueryParameters3D.create(Vector3(x.x, a.y + 1.2, x.z), Vector3(x.x, y - 1, x.z), 2); r.exclude = bar; var h := esp.intersect_ray(r)
				if h and h.position.y > y: y = h.position.y
				ys[f].append(y)
		var v: float = (120.0 if e.w > 8 else 80.0) / 3.6
		for f in 3:
			var Y: Array = ys[f]
			for i in range(4, Y.size() - 5):
				if not m.no_mapa(ps[i].x, ps[i].z, 60): continue
				var g: float = absf(Y[i - 4] - 2 * Y[i] + Y[i + 4]) / 16.0 * v * v / 9.81; var dg: float = absf(Y[i + 1] - Y[i] - (Y[i] - Y[i - 1] + Y[i + 2] - Y[i + 1]) * .5); soma += g * g; ns += 1; pior = maxf(pior, g); deg = maxf(deg, dg)
				if g > .5 or dg > .08: maus.append([snappedf(g, .01), snappedf(dg, .01), ps[i].round(), e.w, f])
	maus.sort_custom(func(a, b): return a[0] > b[0]); var sit := []
	for x in maus: if not sit.any(func(o): return o[2].distance_to(x[2]) < 25): sit.append(x)
	ok("piso das autoestradas liso", maus.is_empty(), "%.1f km, %d sitios; a 120 km/h (80 nos acessos) media %.3f g, pior %.2f g; pior degrau %.2f m" % [km, sit.size(), sqrt(soma / ns), pior, deg])
	for x in sit.slice(0, 70): print("    %.2f g, degrau %.2f m, em %s, largura %.1f, faixa %d" % x)
## conduz as faixas principais da A32 e da A41 a 120 km/h, de ponta a ponta, e mede as pancadas (autoestrada_a_fundo [so o percurso n])
func autoestrada_a_fundo(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); var lim: float = m.tam * .5 - 120; var A := m.estradas.filter(func(e): return e.c == "motorway" and e.w > 8); var usados := {}; var rt := []
	for i in A.size():      # junta os trocos pelos nos: comeca nos que nao tem outro antes
		if A.any(func(o): return o.b == A[i].a): continue
		var q: Array = []; var k := i
		while k >= 0 and not usados.has(k):
			usados[k] = 1; q.append_array(A[k].p); var b: int = A[k].b; k = -1
			for j in A.size(): if A[j].a == b: k = j; break
		q = q.map(func(v): return Vector3(v[0], v[1], v[2])).filter(func(v): return absf(v.x) < lim and absf(v.z) < lim); if q.size() > 100: rt.append(q)
	for n in rt.size():
		if op.size() and int(op[0]) != n: continue
		var pts := PackedVector3Array(); for v in rt[n]: if pts.is_empty() or pts[-1].distance_to(v) > 1: pts.append(v)
		var prc := CarroIA.medir(pts, 5.0, PackedFloat32Array([33.3]), 3.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .4, 0), atan2(-d.x, -d.z)); await _carregado(prc.pts[0]); await passos(120)
		var s := 2.0; var t := 0.0; var par := 0.0; var pior := 0.0; var onde := Vector3.ZERO; var sg := 0.0; var ng := 0; var ar := 0; var vm := 0.0; var panc := 0; var ult := -99.0
		while s < prc.acum[-1] - 40 and par < 8 and t < 600:
			s = _piloto(c, prc, s, 1.0); await passos(1); t += 1 / 120.0; par = par + 1 / 120.0 if c.vel < .5 else 0.0; vm = maxf(vm, c.vel)
			if t < 3: continue
			var g := absf(c.acel_g.y); sg += g * g; ng += 1; ar += int(c.rodas.all(func(r): return not r.toca)); if g > pior: pior = g; onde = c.global_position.round()
			if g > .5 and s - ult > 20: panc += 1; ult = s
		ok("percurso %d ate ao fim" % n, s >= prc.acum[-1] - 40, "%s a %s, %.0f de %.0f m, max %.0f km/h" % [prc.pts[0].round(), prc.pts[-1].round(), s, prc.acum[-1], vm * 3.6]); ok("percurso %d sem pancadas" % n, panc == 0, "%d acima de 0,5 g, pior %.2f g em %s, media %.3f g, sem rodas no chao %.2f s, dano %.2f" % [panc, pior, onde, sqrt(sg / maxi(ng, 1)), ar / 120.0, c.dano])
## emendas [PERCURSO SENTIDO KMH]: segue com o carro o caminho que o GPS da, por ruas que passam da parte de sempre do mapa para uma faixa nova. Sem opcoes faz tudo: cada percurso nos dois sentidos, devagar (25) e depressa (90).
## Ve se chega ao fim, se nunca cai nem fica preso, se nao ha pancadas e se o GPS continua a dar caminho a partir de cada sitio.
## Porto Carvoeiro: descer da rua ao cais, dar a volta la ao fundo e voltar a subir; depois cair a agua e voltar a estrada
func porto(_op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; c.auto = true; p.transito.ligar(false); p.jogar()
	var ida := [[1790, -4442], [1771, -4470], [1757, -4493], [1746, -4517], [1742.4, -4535.8], [1746.5, -4534.0], [1770.3, -4514.8], [1797.5, -4485.4], [1823.2, -4454.7], [1829.6, -4447.1], [1830.9, -4444.7], [1831.2, -4441.9], [1830.4, -4439.3], [1828.7, -4437.2], [1826.3, -4435.9], [1823.6, -4435.6], [1821.0, -4436.4], [1818.9, -4438.1], [1814.4, -4447.4], [1812.9, -4459.2], [1795.2, -4483.5], [1769.6, -4514.2], [1748.3, -4530.3], [1746, -4517], [1757, -4493], [1771, -4470], [1790, -4442]]
	var pt := PackedVector3Array(); for v in ida: pt.append(Vector3(v[0], m.altura(v[0], v[1]), v[1]))
	var prc := CarroIA.medir(pt, 1.0, PackedFloat32Array([4.0]), 3.0); var d: Vector3 = prc.pts[1] - prc.pts[0]; c.repor(pt[0] + Vector3(0, .4, 0), atan2(-d.x, -d.z)); await _carregado(pt[0]); await passos(120)
	var s := 0.0; var t := 0.0; var pior := 0.0; var par := 0.0; var rio := 0
	while s < prc.acum[-1] - 6 and t < 200 and par < 8: s = _piloto(c, prc, s, 1.0); await passos(1); t += 1 / 120.0; par = par + 1 / 120.0 if c.vel < .3 else 0.0; pior = maxf(pior, absf(c.acel_g.y)) if t > 2 else 0.0; rio += int(m.no_rio(c.global_position))
	ok("desce ao cais, da a volta e sobe", s >= prc.acum[-1] - 6 and rio == 0 and c.dano < .02, "%.0f de %.0f m em %.0f s, pior %.2f g, dano %.2f, parou em %s" % [s, prc.acum[-1], t, pior, c.dano, c.global_position.round()])
	c.repor(Vector3(1800, 14.4, -4480), atan2(-.767, .641)); await passos(60); ok("parado no cais fica em cima dele", absf(c.global_position.y - 14.1) < .5, c.global_position)
	var v := Vector3(.767, 0, -.641) * 9; c.linear_velocity = v; var caiu := false
	for i in 1200:
		c.alvo_acel = .5; await passos(1); caiu = caiu or c.global_position.y < 13
		if caiu and c.global_position.y > 13.5: break
	await passos(120); var e := m.estrada_proxima(c.global_position, 12.0); ok("cai ao rio e volta a estrada", caiu and not m.no_rio(c.global_position) and e.size() > 0 and c.global_transform.basis.y.y > .8, c.global_position)
## ribeirinha: o carro ou a moto fica em cima do cais do Inha, sai dele para a rua entre os dois bancos (so a moto cabe) e quem cai ao rio volta a estrada
func ribeirinha(op) -> void:
	var p = principal; if op.size() and op[0] == "moto": p.gar.atual = "ktm"; p.atualizar_carro(); await passos(50)
	var c: Carro = p.carro; var m: Mundo = p.mundo; c.auto = true; p.transito.ligar(false); p.jogar(); var v := Vector3(sin(deg_to_rad(123.0)), 0, -cos(deg_to_rad(123.0))); var i := Vector3(2985.9, 0, -2670.4) + v * 6.1; var q := i + v * 2.55
	c.repor(Vector3(q.x, 13.5, q.z), atan2(-v.z, v.x)); await _carregado(q); await passos(240); var y := (c.rodas[0].contacto as Vector3).y; ok("parado em cima do tabuado", absf(y - 13.03) < .06 and c.global_transform.basis.y.y > .97 and c.linear_velocity.length() < .1, "roda a %.2f m, %s" % [y, c.global_position])
	if p.gar.atual == "ktm":
		var pt := PackedVector3Array(); for k: float in [2.6, 1.0, -1.0, -3.0, -4.6]: var w: Vector3 = i + v * k; w.y = 13.05 if k > 0 else m.altura(w.x, w.z); pt.append(w)
		var prc := CarroIA.medir(pt, 1.0, PackedFloat32Array([2.0]), 1.0); c.repor(pt[0] + Vector3(0, .4, 0), atan2(v.x, v.z)); await passos(120); var s := 0.0; var t := 0.0; var pior := 0.0
		while s < prc.acum[-1] - 1.5 and t < 25: s = _piloto(c, prc, s, 1.0); await passos(1); t += 1 / 120.0; pior = maxf(pior, absf(c.acel_g.y)) if t > 1 else 0.0
		ok("sai do cais para a rua sem degrau", s >= prc.acum[-1] - 1.5 and pior < .8 and c.dano < .02, "%.1f de %.1f m em %.0f s, pior %.2f g" % [s, prc.acum[-1], t, pior])
	c.repor(q + v * 3.5 + Vector3(0, 13.3, 0), atan2(-v.x, -v.z)); c.linear_velocity = v * 5; var caiu := false
	for k in 1200:
		await passos(1); caiu = caiu or c.global_position.y < 12.2
		if caiu and c.global_position.y > 12.6: break
	await passos(120); var e := m.estrada_proxima(c.global_position, 12.0); ok("cai ao rio e volta a estrada", caiu and not m.no_rio(c.global_position) and e.size() > 0 and c.global_transform.basis.y.y > .8, c.global_position)
const EMENDAS := [["Tabuaca, Castanheira, Agrela, Gaeta", [[-3530, 1533], [-3650, 946], [-3129, 390]]], ["Lobao, ponte de Gaeta, Agrela, Vila Maior", [[-3082, 1196], [-3462, 822], [-3702, 527], [-3129, 390], [-1956, 425]]], ["Mosteiro, Sousa Alves, Porto Carvoeiro", [[1652, -3480], [1562, -3928], [1722, -4530]]], ["N223, Rua de Carvoeiro", [[1285, -3534], [1408, -3997], [1712, -4404]]], ["Guisande, 25 de Abril, Bomfim, campo de jogos", [[-600, 3295], [-603, 3600], [-252, 3613]]], ["Guisande, volta ao campo em terra", [[-249.8, 3614.2], [-125.3, 3682.9], [-108.7, 3660.1], [-83.6, 3609.7], [-82.4, 3606.3], [-81.9, 3602.7], [-82.3, 3598.8], [-83.9, 3595.1], [-86.8, 3591.8], [-95.2, 3586.2], [-183.7, 3537.5], [-188.1, 3535.6], [-191.7, 3533.9], [-195.4, 3533.8], [-198.6, 3535.0], [-201.4, 3537.7], [-206.6, 3546.1], [-249.8, 3614.2]], true], ["Guisande, do portao ate ao campo", [[-256.9, 3617.0], [-251.2, 3615.1], [-246.5, 3613.4], [-241.8, 3611.8], [-238.0, 3610.4], [-235.2, 3609.4], [-232.0, 3602.1], [-223.8, 3588.4], [-208.0, 3562.8], [-200.6, 3549.7], [-197.2, 3545.4], [-193.5, 3543.4], [-188.5, 3543.9], [-180.1, 3547.4], [-169.5, 3553.0], [-165.9, 3555.8], [-164.3, 3559.6], [-164.9, 3563.3], [-166.7, 3568.6], [-168.0, 3579.2], [-165.1, 3604.9]], true, [10, 15]], ["N222, Rua da Ribeirinha, cais do Inha", [[2890, -1465], [2800, -2046], [2986, -2670]], false, [25, 50]]]
func emendas(op) -> void:
	var p = principal; var c: Carro = p.carro; var m: Mundo = p.mundo; var rd = p.trab.rede; c.auto = true; p.transito.ligar(false); p.jogar(); await passos(5)
	for n in EMENDAS.size():
		for sen in 2:
			for kmh in (EMENDAS[n][3] if EMENDAS[n].size() > 3 else [15, 35] if EMENDAS[n].size() > 2 else [25, 90]):       # a entrada do campo tem curvas de 90 graus entre muros: so devagar
				if op.size() > 2 and (int(op[0]) != n or int(op[1]) != sen or int(op[2]) != kmh): continue
				var terra: bool = EMENDAS[n].size() > 2 and EMENDAS[n][2]; var w: Array = EMENDAS[n][1].duplicate() if terra else EMENDAS[n][1].map(func(v): var u: Vector3 = m.estrada_proxima(Vector3(v[0], m.altura(v[0], v[1]), v[1])).p; return [u.x, u.z]); if sen: w.reverse()
				var pt := PackedVector3Array()
				if terra: for v in w: pt.append(Vector3(v[0], m.altura(v[0], v[1]), v[1]))      # caminho de terra: fora do GPS, segue os pontos
				else: for i in w.size() - 1:
					for v in rd.tracar(Vector3(w[i][0], m.altura(w[i][0], w[i][1]), w[i][1]), Vector3(w[i + 1][0], m.altura(w[i + 1][0], w[i + 1][1]), w[i + 1][1])): if pt.is_empty() or pt[-1].distance_to(v) > .5: pt.append(v)
				var nome: String = "%s, sentido %d a %d km/h" % [EMENDAS[n][0], sen, kmh]; if pt.size() < 10: ok(nome + ": o GPS da caminho", false, pt.size()); continue
				var prc := CarroIA.medir(pt, 3.0, PackedFloat32Array([kmh / 3.6]), 3.0); var d: Vector3 = prc.pts[1] - prc.pts[0]; c.reparar(); c.comb = 1e6 if c.comb > 1e5 else c.comb; c.repor(prc.pts[0] + Vector3(0, .4, 0), atan2(-d.x, -d.z)); await _carregado(prc.pts[0]); await passos(120)
				var s := 0.0; var t := 0.0; var par := 0.0; var pior := 0.0; var onde := Vector3.ZERO; var panc := 0; var ult := -99.0; var ar := 0.0; var baixo := 0.0; var gps := 0; var fora := 0; var lim_: float = 4.0 * prc.acum[-1] / (kmh / 3.6) + 60; var dest: Vector3 = prc.pts[-1]; var no := 0; var faixa_ := 0.0
				while s < prc.acum[-1] - 12 and par < 10 and t < lim_:
					s = _piloto(c, prc, s, 1.0); await passos(1); t += 1 / 120.0; no += 1; par = par + 1 / 120.0 if c.vel < .4 else 0.0; var q := c.global_position; faixa_ += float(maxf(absf(q.x), absf(q.z)) > m.tam * .5) / 120.0
					if t < 2: continue
					var g := absf(c.acel_g.y); ar += float(c.rodas.all(func(r): return not r.toca)) / 120.0
					if g > pior: pior = g; onde = q.round()
					if g > .8 and s - ult > 15: panc += 1; ult = s; print("   pancada %.2f g em %s a %.0f km/h" % [g, q.round(), c.vel * 3.6])
					baixo = minf(baixo, q.y - prc.pts[clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 1)].y)
					if no % 360 == 0 and not terra: gps += 1; var r: PackedVector3Array = rd.tracar(q, dest); if r.size() < 2 or Vector2(r[0].x - q.x, r[0].z - q.z).length() > 25: fora += 1; print("   sem GPS em ", q.round())
				ok(nome + ": chega ao fim", s >= prc.acum[-1] - 12 and c.global_transform.basis.y.y > .8, "%.0f de %.0f m em %.0f s, %.0f s na faixa nova, dano %.2f, parou em %s" % [s, prc.acum[-1], t, faixa_, c.dano, c.global_position.round()])
				ok(nome + ": nao cai", baixo > -1.5, "%.2f m abaixo do caminho, %.2f s sem rodas no chao" % [baixo, ar]); ok(nome + ": sem pancadas", panc == 0, "%d, pior %.2f g em %s" % [panc, pior, onde])
				if not terra: ok(nome + ": GPS sempre com caminho", fora == 0 and gps > 0, "%d de %d" % [gps - fora, gps])
## volta [PASTA]: o verde a volta do mapa existe, cobre tudo o que o mapa pode mostrar e nenhuma rua de fora anda por dentro. Com ecra e uma pasta, fotografa o mapa inteiro, as pontas e o mapa pequeno.
func volta(op) -> void:
	var p = principal; var v: Volta = p.mapa.volta; p.hora = 10.0; if op.size(): get_viewport().disable_3d = true
	p.jogar(); ok("ha verde a volta do mapa", v.tex != null, v.area.size); ok("cobre o mapa todo e folga a volta", v.area.encloses(p.mapa.area.grow(5000)))
	var mau := 0; for r in v.ruas: for q in r.v: mau += int(p.mundo.no_mapa(q.x, q.y, 30))
	ok("%d ruas saem do mapa, nenhuma por dentro" % v.ruas.size(), v.ruas.size() > 50 and mau == 0, mau); if op.is_empty(): return
	p.abrir_mapa(true); get_viewport().disable_3d = true; var i := 0
	for q in [[-250, -500, .12], [-250, -500, .16], [2000, -3600, .35], [-3700, 600, .5], [0, 3500, .9], [3500, -1500, 2.0]]:
		p.mapa.zoom = q[2]; p.mapa.centro = Vector2(q[0], q[1]); for k in 6: await get_tree().process_frame
		await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/volta_%d.png" % [op[0], i]); i += 1
	# mapa pequeno, com o carro quase a sair do mapa numa estrada que continua la fora
	p.jogar(); var r: Dictionary = v.ruas.filter(func(x): return x.c in ["primary", "secondary"] and x.cores[0].a > .99 and absf(x.v[0].x) < 3700)[0]; var a: Vector2 = r.v[0]; var d: Vector2 = (r.v[mini(2, r.v.size() - 1)] - a).normalized(); a -= d * 70
	p.carro.freeze = true; p.carro.global_transform = Transform3D(Basis(Vector3.UP, atan2(-d.x, -d.y)), Vector3(a.x, p.mundo.altura(a.x, a.y) + 1, a.y)); p.carro.reset_physics_interpolation(); for k in 8: await get_tree().process_frame
	await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png(op[0] + "/volta_mini.png"); p.carro.freeze = false; get_viewport().disable_3d = false
func noite(op) -> void: await load("res://testes/teste_noite.gd").new().correr(self, op)
