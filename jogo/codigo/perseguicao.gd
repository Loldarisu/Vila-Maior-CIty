class_name Perseguicao extends Node3D
## Perseguicao da GNR: um ou dois carros seguem pelas ruas ate ao jogador. Acaba quando ficam longe tempo suficiente ou quando o jogador para com eles ao lado.
const LONGE := 130.0; const T_ESCAPAR := 9.0; const PERTO := 9.0; const T_APANHAR := 2.5; const HIPOTESE := .35      # metros e segundos; hipotese de aparecerem numa corrida noturna
var p; var ms: Missoes; var carros: Array[Patrulha] = []; var tempo := 0.0; var fugir := 0.0; var apanhar := 0.0; var dist := 0.0; var forcar := -1; var sorteio := -1.0; var prova_id := ""; var som: AudioStreamPlayer3D
static var _mats := {}; static var _caixa: BoxMesh

func preparar(principal, missoes: Missoes) -> void: p = principal; ms = missoes; som = AudioStreamPlayer3D.new(); som.stream = load("res://sons/sirene.wav"); som.unit_size = 11; som.max_distance = 420; som.volume_db = -9; add_child(som)
func ativa() -> bool: return carros.size() > 0
static func malha_caixa() -> BoxMesh:
	if _caixa == null: _caixa = BoxMesh.new()
	return _caixa
## cores, barra de luzes e letras da GNR por cima de um carro ja vestido; serve as patrulhas e os carros parados do posto. Devolve as duas luzes
static func pintar_gnr(no: Node3D) -> Array[MeshInstance3D]:
	var corpo: MeshInstance3D; var luzes: Array[MeshInstance3D] = []
	for f in no.get_children(): if f is MeshInstance3D: corpo = f; break
	corpo.set_instance_shader_parameter("cor", Color(.80, .80, .79)); corpo.set_instance_shader_parameter("luz", Vector3(1, 0, 0))
	var cx := func(s: Vector3, q: Vector3, k: String): var m := MeshInstance3D.new(); m.mesh = malha_caixa(); m.scale = s; m.position = q; m.material_override = material(k); no.add_child(m); return m
	cx.call(Vector3(1.16, .05, .26), Vector3(0, 1.43, .1), "escuro")
	for x in [-.36, .36]: luzes.append(cx.call(Vector3(.40, .10, .22), Vector3(x, 1.49, .1), "luz"))
	for x in [-1, 1]:
		cx.call(Vector3(.02, .17, 2.1), Vector3(x * .885, .66, .1), "azul"); var l := Label3D.new(); l.text = "GNR"; l.font_size = 64; l.pixel_size = .0034; l.modulate = Color(.02, .10, .42); l.outline_size = 0; l.position = Vector3(x * .9, .86, -.25); l.rotation.y = x * PI / 2; no.add_child(l)
	return luzes
## materiais partilhados por todas as patrulhas; aquecer.gd mostra-os no carregamento
static func material(k: String) -> StandardMaterial3D:
	if not _mats.has(k):
		var m := StandardMaterial3D.new(); m.roughness = .5; m.albedo_color = {escuro = Color(.03, .03, .035), azul = Color(.02, .10, .42), luz = Color(.05, .15, .9)}[k]
		if k == "luz": m.emission_enabled = true; m.emission = Color(.08, .25, 1); m.emission_energy_multiplier = 9
		_mats[k] = m
	return _mats[k]
func comecar(n: int, atras: float) -> void:
	parar(); tempo = 0; fugir = 0; apanhar = 0; p.transito.ligar(false); var c: Carro = p.carro; var rede: Rede = p.trab.rede; var f := -c.global_transform.basis.z; f.y = 0; f = f.normalized()
	for i in n:
		var q := Patrulha.new(); add_child(q); q.preparar(p, float(c.d.rival) * (1.0 - .05 * i)); var o := {}
		var melhor := 2.0
		for k in 11:      # atras do jogador ou, se dai nao se chegar ca depressa pelas ruas, noutro lado. Sem isto andavam as voltas e quem estivesse parado escapava
			var w := rede.perto(c.global_position - f.rotated(Vector3.UP, [0, .5, -.5, 1.1, -1.1, 1.7, -1.7, 2.3, -2.3, 2.8, -2.8][k]) * (atras + i * 14), 2)
			if w.is_empty(): continue
			var reta: float = w.p.distance_to(c.global_position); if reta < atras * .6: continue
			var r := rede.tracar(w.p, c.global_position); var volta := Rede.comprimento(r) / reta if r.size() > 1 else 99.0
			if volta < melhor: melhor = volta; o = w
			if volta < 1.5: break
		if o.is_empty(): q.free(); continue
		q.nascer(o.p, c.global_position); while q.s < q.acum[-1] - 12 and carros.any(func(x): return x.global_position.distance_to(q.global_position) < 8): q.s += 9; q.colocar()      # nunca um em cima do outro
		carros.append(q)
	if carros.is_empty(): p.transito.ligar(true); return
	som.play()
## um sitio na rua, atras do jogador, de onde se chega ca depressa
func achar(atras: float) -> Dictionary:
	var c: Carro = p.carro; var f := -c.global_transform.basis.z; f.y = 0; f = f.normalized(); var o := {}; var melhor := 2.0
	for k in [0, .5, -.5, 1.1, -1.1, 1.7, -1.7, 2.3, -2.3, 2.8, -2.8]:
		var w: Dictionary = p.trab.rede.perto(c.global_position - f.rotated(Vector3.UP, k) * atras, 2); if w.is_empty(): continue
		var reta: float = w.p.distance_to(c.global_position); if reta < atras * .6: continue
		var r: PackedVector3Array = p.trab.rede.tracar(w.p, c.global_position); var volta := Rede.comprimento(r) / reta if r.size() > 1 else 99.0
		if volta < melhor: melhor = volta; o = w
		if volta < 1.5: break
	return o
func parar() -> void:
	if carros.is_empty(): return
	for c in carros: c.queue_free()
	carros.clear(); som.stop(); if p.trab.fase == "": p.transito.ligar(true)
func passo(dt: float) -> void:
	_corrida()
	if carros.is_empty(): return
	tempo += dt; p.transito.ligar(false) if p.transito.ligado else null; var c: Carro = p.carro; dist = 1e9; var perto: Patrulha
	for q in carros: q.passo(dt, carros, tempo); var d := q.global_position.distance_to(c.global_position); if d < dist: dist = d; perto = q
	som.global_position = perto.global_position
	fugir = fugir + dt if dist > LONGE else maxf(0, fugir - dt * 2); apanhar = apanhar + dt if dist < PERTO and c.linear_velocity.length() < 1.5 else maxf(0, apanhar - dt)
	if fugir > T_ESCAPAR: parar(); ms.fim_fuga(true, tempo)
	elif apanhar > T_APANHAR: parar(); ms.fim_fuga(false, tempo)
## nas corridas noturnas a GNR pode aparecer a partir de um terco do percurso. Nunca antes da primeira vitoria, para se aprender a correr.
func _corrida() -> void:
	var v: Provas = p.trab.prova
	if v.m.is_empty() or not v.tipo() in ["corrida", "desafio"] or v.fase != "prova": sorteio = -1; return
	if sorteio < 0: sorteio = ms.rng.randf() if p.trab.vitorias > 0 else 1.0; if forcar >= 0: sorteio = float(forcar)
	if sorteio < HIPOTESE and carros.is_empty() and v.t_cor > 12 and v.progresso_jogador() > v.prog[-1] * .33: sorteio = 1.0; comecar(1, 90.0); if ativa(): ms.dizer("Rádio", "GNR atrás de ti! Acaba a corrida e despista-os.")

class Patrulha extends CarroIA:
	var p; var forca := 1.0; var pericia := 1.0; var t_rota := 0.0; var luzes: Array[MeshInstance3D] = []; var azul: OmniLight3D; var fase := 0.0; var perdido := 0.0
	func preparar(principal, rival: float) -> void:
		p = principal; mundo = p.mundo; forca = rival ** 2; pericia = .93 * sqrt(rival); corpo(1500, Vector3(1.78, 1.45, 4.3)); livre_min = 1.0; vlat = 3.0; var n0 := get_child_count(); p.transito.vestir(self, 0); var pecas := get_children().slice(n0); pecas[0].reparent(casca, false); for r in pecas.slice(1): rodas.append(r)
		luzes = Perseguicao.pintar_gnr(casca)
		azul = OmniLight3D.new(); azul.position.y = 2.0; azul.omni_range = 16; azul.light_specular = 0; azul.light_color = Color(.15, .35, 1); azul.light_energy = 5; add_child(azul); var f := SpotLight3D.new(); f.position = Vector3(0, .7, -2.1); f.rotation.x = -.05; f.spot_range = 45; f.spot_angle = 36; f.light_energy = 8; add_child(f)
	func _tracar(de: Vector3) -> bool:
		var c: Carro = p.carro; var r: PackedVector3Array = p.trab.rede.tracar(de, c.global_position + c.linear_velocity * .5)
		if r.size() < 2: return false
		var u := (r[-1] - r[-2]).normalized(); r.append(r[-1] + u * 12); var m := CarroIA.medir(r, 6.4, PackedFloat32Array([42.0]), 5.5)
		if m.pts.size() < 2 or m.acum[-1] <= 6: return false      # em cima do alvo o percurso fica so com um ponto: mantem o que tinha
		seguir(m); return true
	func nascer(q: Vector3, _alvo: Vector3) -> void:
		if not _tracar(q): seguir(CarroIA.medir(PackedVector3Array([q, q + Vector3(0, 0, 8)]), 6.4, PackedFloat32Array([8.0]), 5.5))
		s = 0; v = 12; lado = 1.1; colocar()
	func passo(dt: float, todos: Array, tempo: float) -> void:
		t_rota -= dt; var c: Carro = p.carro; var d := global_position.distance_to(c.global_position)
		if t_rota < 0 and solto <= 0:
			t_rota = .7 + .13 * (get_index() % 3)
			if _tracar(global_position): s = 0; projetar(global_position)
		var cansa := clampf((tempo - 60) / 120, 0, .25)      # quanto mais dura, mais facil fica
		alvo_v = limite() * pericia * (1 - cansa) * (1 + clampf((d - 60) / 900, -.03, .06)); ac = 3.3 * forca * clampf(1.25 - v / 48.0, .2, 1); tr = 7.0
		alvo_v = minf(alvo_v, maxf(c.linear_velocity.dot(dir), 0) + sqrt(9.0 * maxf(0, d - 6.5)))      # trava a tempo e encosta atras, sem bater em quem parou
		perdido = perdido + dt if solto > 0 else 0.0
		if perdido > 2.5: perdido = 0; solto = 0; forte = 0; collision_mask = 5; v = 0; t_rota = 0      # nas descidas ficava a escorregar sem nunca parar: volta ao caminho
		if acum[-1] - s < 14: alvo_v = minf(alvo_v, maxf(acum[-1] - s - 3, 0))
		for o in todos: if o != self: var e := eixo(o.global_position); if e.y > 0 and e.y < 8 + v * .5 and absf(e.x) < 2.2: alvo_v = minf(alvo_v, maxf(o.v + (e.y - 7), 0))
		fase = fmod(fase + dt, .5); luzes[0].visible = fase < .25; luzes[1].visible = fase >= .25; azul.light_energy = 5.0 if fmod(fase, .25) < .13 else 1.0
	func retomar(t: Transform3D) -> bool: projetar(t.origin); t_rota = 0; return true
	func _process(dt: float) -> void: animar(dt)
