class_name Operacao extends Node3D
## Operacao stop depois dos finos no Jardim Bar, pedida pelo dono do projeto. A certa altura da viagem, ao acaso, aparece a GNR de sirene ligada.
## Quem para e abordado por um agente em cuecas; quem nao para leva com o dedo do meio pela janela. Nao ha multa nem castigo.
const ESPERA := Vector2(6, 35); const PACIENCIA := 13.0; const CENA := ["sai", "mostra", "pede", "entrega", "le", "agradece", "volta", "recua"]
var p; var estado := ""; var t := 0.0; var falta := 0.0; var q: Perseguicao.Patrulha; var agente: Agente; var som: AudioStreamPlayer3D; var pneus: AudioStreamPlayer3D; var fumo: Array[GPUParticles3D] = []
var rasto := PackedVector3Array(); var perto := 0.0; var parado := 0.0; var dedo: Node3D; var _dedo_t := 0.0; var _t_rota := 0.0; var _passo: Array[Vector3] = []; var _ip := 0; var _marca := [null, null]; var _modo := 0; var _livre := false; var _avisou := false; var _cam := Vector3.ZERO; var _olha := Vector3.ZERO

func preparar(principal) -> void:
	p = principal
	if not p.esplanada.existe: return
	agente = Agente.new(); add_child(agente); agente.preparar(p.esplanada)
	som = AudioStreamPlayer3D.new(); som.stream = load("res://sons/sirene.wav"); som.unit_size = 11; som.max_distance = 420; som.volume_db = -9; add_child(som); pneus = AudioStreamPlayer3D.new(); pneus.stream = Som.laco("chiar_tras"); pneus.unit_size = 9; pneus.max_distance = 200; pneus.volume_db = -3; add_child(pneus)
	for i in 2:
		var f: GPUParticles3D = p.efeitos.fumo[0].duplicate(); f.process_material = p.efeitos.fumo[0].process_material.duplicate(); f.process_material.color = Color(.025, .025, .028, .95); f.process_material.scale_min = 1.5; f.process_material.scale_max = 3.2; f.process_material.gravity = Vector3(0, 1.5, 0); f.process_material.initial_velocity_max = 2.6; f.amount = 130; f.lifetime = 2.6; f.emitting = false; add_child(f); fumo.append(f)
func armar() -> void: if agente and estado == "": estado = "espera"; falta = randf_range(ESPERA.x, ESPERA.y)
func ativa() -> bool: return not estado in ["", "espera"]
func filma() -> bool: return estado in CENA and not _livre
func acabar() -> void:
	if ativa(): _solta_camara(); if is_instance_valid(q): q.queue_free()
	if ativa() and p.trab.fase == "": p.transito.ligar(true)
	q = null; estado = ""
	if agente: agente.visible = false; som.stop(); pneus.stop(); for f in fumo: f.emitting = false
func diz(x: String, quem := "Agente da GNR") -> void: p.trab.missoes.dizer(quem, x)
func tecla_f() -> bool:
	if estado == "pede": _muda("entrega"); agente.faz("recebe")
	return ativa()
func linha() -> Dictionary:
	if estado == "segue": return {titulo = "Operação stop", txt = "Encosta e para o carro", tecla = "GNR a %d m" % int(q.global_position.distance_to(p.carro.global_position))}
	if estado == "pede": return {titulo = "Os documentos, faça favor", txt = "Agente da GNR", tecla = "F para entregar"}
	return {}
func _muda(e: String) -> void: estado = e; t = 0

# ------------------------------------------------------------------ na estrada
func passo(dt: float) -> void:
	if estado == "": return
	var c: Carro = p.carro; var v := c.linear_velocity.length(); t += dt
	if estado == "espera":
		if p.trab.fase != "" or p.trab.ativo.size() or p.trab.missoes.perseguicao.ativa() or p.esplanada.ativa(): return
		if v > 4: falta -= dt
		if falta <= 0: _aparece()
		return
	if not is_instance_valid(q): acabar(); return
	if p.transito.ligado: p.transito.ligar(false)
	som.global_position = q.global_position; pneus.global_position = q.global_position; var d := q.global_position.distance_to(c.global_position)
	if estado != "segue": _pisca(dt)
	if estado in CENA and v > 2.5 and not _livre:      # arrancou a meio da conversa
		if estado in ["volta", "recua"]: _livre = true; _solta_camara()
		else: _goza(); return
	call("_e_" + estado, dt, c, v, d)
	if agente.visible: agente.passo(dt)
func _pisca(dt: float) -> void: q.fase = fmod(q.fase + dt, .5); q.luzes[0].visible = q.fase < .25; q.luzes[1].visible = q.fase >= .25; q.azul.light_energy = 5.0 if fmod(q.fase, .25) < .13 else 1.0
func _aparece() -> void:
	var o: Dictionary = p.trab.missoes.perseguicao.achar(70.0)
	if o.is_empty(): falta = 3; return
	p.transito.ligar(false); q = Perseguicao.Patrulha.new(); add_child(q); q.preparar(p, 1.7); q.nascer(o.p, p.carro.global_position); _por_dedo(); som.play(); rasto.clear(); perto = 0; parado = 0; _livre = false; _avisou = false; _muda("segue"); diz("GNR! Encoste a viatura, faça favor!", "Altifalante")
func _por_dedo() -> void:
	dedo = Node3D.new(); q.casca.add_child(dedo); dedo.visible = false; dedo.position = Vector3(-1.02, 1.0, .10); dedo.scale = Vector3.ONE * 2.5;      # exagerado, para se ver de tras
	var a := MeshInstance3D.new(); a.mesh = Agente.malha_dedo(); a.material_override = p.esplanada._cor; dedo.add_child(a); a.basis = Basis(Vector3.BACK, PI + .62) * Basis(Vector3.UP, PI)
	var b := MeshInstance3D.new(); b.mesh = agente.malha_braco(); b.material_override = p.esplanada._cor; b.position = Vector3(.22, 0, 0); b.basis = Basis(Vector3.BACK, -PI / 2); dedo.add_child(b)
func _e_segue(dt: float, _c: Carro, v: float, d: float) -> void:
	q.passo(dt, [q], t)
	if rasto.is_empty() or rasto[-1].distance_to(q.global_position) > .6: rasto.append(q.global_position); if rasto.size() > 200: rasto.remove_at(0)
	if d < 28 and v > 3: perto += dt
	if perto > 5 and not _avisou: _avisou = true; diz("Não ouves a sirene? Encosta!", "Altifalante")
	parado = parado + dt if v < 1 and d < 13 and absf(q.v) < .8 else 0.0
	if parado > .9: _para()
	elif perto > PACIENCIA or t > 50 and v > 3: _goza()
	elif t > 80: acabar()

# ------------------------------------------------------------------ nao parou: ultrapassa de dedo esticado
func _goza() -> void:
	_solta_camara(); agente.visible = false; som.play()
	if q.global_position.distance_to(p.carro.global_position) > 60: var o: Dictionary = p.trab.missoes.perseguicao.achar(35.0); if o.size(): q.nascer(o.p, p.carro.global_position)
	_larga(); dedo.visible = true; _dedo_t = 0; _t_rota = 0; _muda("goza")
func _larga() -> void: q.freeze = false; q.collision_layer = 0; q.collision_mask = 0; q.solto = 0; q.forte = 0; q.v = maxf(q.v, 1)
## percurso para a frente do jogador, pelas ruas
func _frente(dt: float) -> void:
	_t_rota -= dt
	if _t_rota > 0: return
	_t_rota = 1.3; var c: Carro = p.carro; var f := -c.global_transform.basis.z; f.y = 0; f = f.normalized(); var rede: Rede = p.trab.rede
	for k in [260.0, 170.0, 100.0, 60.0]:
		var r := rede.tracar(q.global_position, c.global_position + f * k)
		if r.size() < 2: continue
		var L := Rede.comprimento(r); if L < k * .6 or L > k * 2.5 + 60: continue
		var m := CarroIA.medir(r, 7.0, PackedFloat32Array([44.0]), 6.0); if m.pts.size() < 3 or m.acum[-1] < 20: continue
		q.seguir(m); q.s = 0; q.projetar(q.global_position); return
func _e_goza(dt: float, c: Carro, v: float, d: float) -> void:
	_frente(dt); var frente := -q.eixo(c.global_position).y; q.ac = 10; q.tr = 9
	if frente > -5 and d < 30 and _dedo_t < 5.5:
		if _dedo_t == 0: diz("Olha, vai mas é…")
		_dedo_t += dt
	if _dedo_t < 5.5: q.lado = -2.3; q.alvo_v = maxf(v + clampf((7.0 - frente) * 1.1, -5, 13), 2.5)
	else: q.lado = .6; q.alvo_v = maxf(v + 16, 30)
	q.alvo_v = minf(q.alvo_v, q.limite() * 1.4 + 2); dedo.rotation.x = .10 * sin(t * 9); dedo.position.y = 1.0 + .05 * absf(sin(t * 6))
	if _dedo_t > 5.5 and (d > 130 or _dedo_t > 15) or t > 45: acabar()
	elif _dedo_t > 5.5: _dedo_t += dt

# ------------------------------------------------------------------ parou: a abordagem
func _para() -> void:
	var c: Carro = p.carro; som.stop(); q.freeze_mode = RigidBody3D.FREEZE_MODE_KINEMATIC; q.freeze = true; q.v = 0; var a := q.global_transform; var b := c.global_transform
	_passo = [a * Vector3(-1.45, 0, -.3), a * Vector3(-1.75, 0, -2.3), b * Vector3(-1.75, 0, 2.6), b * Vector3(-1.42, 0, .10)]; _ip = 1; agente.global_position = _passo[0]; agente.global_position.y = p.esplanada.solo(_passo[0] + Vector3.UP * .3); agente.ang = atan2(a.basis.z.x, a.basis.z.z); agente.visible = true; agente.papel.visible = false; agente.faz("")
	_modo = p.cam.modo; p._cam(0, true); _livre = false; _cam = p.cam.global_position; _olha = c.global_position + Vector3.UP; _muda("sai")
func _e_sai(dt: float, c: Carro, _v: float, _d: float) -> void:
	if _ip < _passo.size():
		if agente.anda(_passo[_ip], dt): _ip += 1
	else: agente.vira(c.global_position, dt); if t > .4 and _ip >= _passo.size(): _muda("mostra"); agente.faz("distintivo"); var h: float = p.hora; diz("%s! GNR. Cá está o meu distintivo!" % ("Boa noite" if h >= 20 or h < 6 else "Bom dia" if h < 12 else "Boa tarde"))
func _e_mostra(dt: float, c: Carro, _v: float, _d: float) -> void:
	agente.vira(c.global_position, dt); if t > .9 and t - dt <= .9: p.som.toque("premio")
	if t > 5.0: agente.faz(""); _muda("pede"); diz("Os documentos da viatura, faça favor.")
func _janela() -> Vector3: return p.carro.global_transform * Vector3(-.82, 1.08, .05)
func _e_pede(dt: float, c: Carro, _v: float, _d: float) -> void: agente.vira(c.global_position, dt); agente.mao = _janela(); if t > 22: t = 0; diz("Então? Os documentos!")
func _e_entrega(dt: float, c: Carro, _v: float, _d: float) -> void:
	agente.vira(c.global_position, dt); agente.mao = _janela(); agente.papel.visible = t > .55
	if t > 1.3: agente.faz("le"); _muda("le"); diz("Ora deixa cá ver isto…")
func _e_le(_dt: float, _c: Carro, _v: float, _d: float) -> void: if t > 3.6: agente.faz("devolve"); _muda("agradece"); diz("Obrigado! Estás à vontade, és filho do presidente da junta de Vila Maior!")
func _e_agradece(_dt: float, _c: Carro, _v: float, _d: float) -> void:
	agente.mao = _janela(); agente.papel.visible = t < 1.2
	if t > 1.6 and t - _dt <= 1.6: agente.faz("pala")
	if t > 6.0: agente.faz(""); _ip = 2; _muda("volta")
func _e_volta(dt: float, _c: Carro, _v: float, _d: float) -> void:
	if agente.anda(_passo[_ip], dt, 1.7): _ip -= 1
	if _ip < 0: agente.visible = false; _marca = [null, null]; pneus.play(); _muda("recua")

# ------------------------------------------------------------------ vai-se embora: marcha atras a patinar e arranque, com fumo preto e borracha no chao
func _queima(sim: bool, risca := true) -> void:
	for i in 2:
		var o := q.global_transform * Vector3([-.74, .74][i], .04, 1.32); fumo[i].emitting = sim; fumo[i].amount_ratio = 1; fumo[i].global_position = o + Vector3.UP * .10
		if sim and risca: o.y = p.mundo.altura(o.x, o.z) + .025; if _marca[i] == null: _marca[i] = o
		if sim and risca and _marca[i].distance_to(o) > .30: p.efeitos.riscar(_marca[i], o, p.mundo.normal(o.x, o.z)); _marca[i] = o
## ponto do caminho por onde veio, a x metros para tras
func _atras(x: float) -> Vector3:
	var a := q.global_position if rasto.is_empty() else rasto[-1]; var i := rasto.size() - 2
	while i >= 0:
		var l := a.distance_to(rasto[i])
		if l >= x: return a.lerp(rasto[i], x / maxf(l, .01))
		x -= l; a = rasto[i]; i -= 1
	var z := q.global_transform.basis.z; var r := a + z * x; r.y = p.mundo.altura(r.x, r.z) + a.y - p.mundo.altura(a.x, a.z); return r
func _e_recua(dt: float, _c: Carro, _v: float, _d: float) -> void:
	var x0 := 15.0 * smoothstep(.7, 3.2, t - dt); var x := 15.0 * smoothstep(.7, 3.2, t); q.v = -14.0 if t < 3.0 else 0.0; _queima(t < 3.3)
	if x > .02: var a := _atras(x); var f := _atras(maxf(x - 1.4, 0)) - _atras(x + 1.4); if f.length() > .3: q.global_transform = Transform3D(q.global_transform.basis.orthonormalized().slerp(Basis.looking_at(f.normalized(), Vector3.UP), 1 - exp(-dt * 10)), a)
	q.casca.rotation.x = -.05 * (x - x0) / maxf(dt, .001) / 9.0
	if t > 3.5: _solta_camara(); _livre = true; _larga(); q.v = .5; _t_rota = 0; _marca = [null, null]; som.play(); _muda("arranca")
func _e_arranca(dt: float, _c: Carro, _v: float, d: float) -> void:
	_frente(dt); q.lado = -1.9 if t < 5 else .6; q.ac = 7.5; q.tr = 8; q.alvo_v = minf(34, q.limite() * 1.3 + 2); _queima(t < 2.8)
	if t > 2.8 and pneus.playing: pneus.stop()
	if t > 6 and d > 120 or t > 14: acabar()

# ------------------------------------------------------------------ camara: de frente para o agente, com o carro ao lado
func _solta_camara() -> void: if estado in CENA and not _livre: p._cam(_modo, true)
func camara(dt: float) -> void:
	var g: Transform3D = p.carro.get_global_transform_interpolated(); var a := agente.global_position; var sitio := g * Vector3(-3.5, 1.45, -2.5); var alvo := a + Vector3.UP * 1.12
	match estado:
		"sai", "volta": sitio = g * Vector3(-3.7, 1.75, -4.0); alvo = a + Vector3.UP * .95
		"mostra": sitio = g * Vector3(1.5, 1.85, -3.1); alvo = a + Vector3.UP * 1.45      # por cima do capo, para o palhaco ficar de frente
		"recua": sitio = g * Vector3(-3.0, 1.8, -4.2); alvo = q.global_position + Vector3.UP * .5
	var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(alvo, sitio, 2)); if h: sitio = alvo.lerp(h.position, .88)
	sitio.y = maxf(sitio.y, p.mundo.altura(sitio.x, sitio.z) + .5); var k := 1 - exp(-dt * 3.2); _cam = _cam.lerp(sitio, k); _olha = _olha.lerp(alvo, 1 - exp(-dt * 5)); p.cam.global_position = _cam; if _cam.distance_to(_olha) > .2: p.cam.look_at(_olha)
	p.cam.fov = p.d.fov * .88
