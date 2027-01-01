class_name Transito extends Node3D
## Transito: poucas dezenas de carros a volta do jogador, reciclados quando ficam longe. Cada um decide 12 vezes por segundo.
class Civil extends CarroIA:
	var malhas: Array[MeshInstance3D] = []; var luz := Vector3.ZERO; var no_ := 0; var fila := 0.0; var pressa := 1.0; var pc := 0; var passa := 0.0; var buz := 0.0; var pisca := 0.0; var avaria := false; var classe := 0; var cede := 0.0; var ignora: Object = null; var ignora_t := 0.0; var obst: Object = null; var folga := 0.0; var direito := true; var chega := Vector2.ZERO; var espera := false
	var cruz: Array[Cruz] = []; var prox: Cruz; var contorna: Node3D; var parou := 0.0; var cheio := 0.0; var onda := 0.0      # cruzamentos do percurso e o proximo; o carro que esta a contornar; segundos parado num STOP
	func retomar(t: Transform3D) -> bool:
		if super.retomar(t): avaria = false; passa = 0; return true
		avaria = true; return false
## um cruzamento no caminho de um carro: onde fica, a importancia da rua por onde chega e da mais importante das que la se encontram
class Cruz:
	var p: Vector3; var s := 0.0; var no_ := 0; var minha := 2; var outra := 2; var meia := 3.0; var stop := false; var feito := false
const COMP := 4.6
## movimento ao longo do dia: de madrugada quase ninguem, pontas as 8:30 e as 18:00, almoco, serao calmo
const HORAS := [[0.0, .16], [2.0, .08], [5.0, .08], [6.5, .35], [8.0, 1.0], [9.5, .85], [11.0, .70], [12.5, .90], [14.5, .70], [16.5, .85], [17.5, 1.0], [19.0, .95], [20.5, .60], [22.0, .36], [24.0, .16]]
static func movimento(h: float) -> float:
	h = fposmod(h, 24)
	for i in HORAS.size() - 1: if h < HORAS[i + 1][0]: return remap(h, HORAS[i][0], HORAS[i + 1][0], HORAS[i][1], HORAS[i + 1][1])
	return HORAS[0][1]
const MODELOS := [["utilitario", Vector3(1, 1, 1), 1435.0, .60], ["utilitario", Vector3(.95, 1.07, .86), 1050.0, .56], ["utilitario", Vector3(1.05, 1.19, 1.05), 1700.0, .68], ["carrinha", Vector3(1, 1, 1), 1950.0, 0.0]]
const CORES := [Color(.72, .72, .71), Color(.42, .43, .44), Color(.10, .105, .11), Color(.02, .02, .022), Color(.03, .07, .20), Color(.35, .02, .02), Color(.52, .50, .44), Color(.05, .12, .07)]
const PRIOR := {motorway = 6, primary = 5, secondary = 4, tertiary = 3, unclassified = 2, residential = 2}
var p; var rede: Rede; var carros: Array[Civil] = []; var saidas := {}; var maximo := 14; var ligado := true; var extras: Array = []; var rng := RandomNumberGenerator.new(); var malhas := {}; var mat: ShaderMaterial; var vez := 0; var t_nasce := 0.0; var focos: Array[SpotLight3D] = []; var buzina: AudioStreamPlayer3D; var us := 0; var np := 0; var peoes: Node; var batidas := 0; var nos_cruz := {}; var stops: Array[Vector3] = []

func preparar(principal) -> void:
	p = principal; rede = p.trab.rede; rng.randomize()
	for k in rede.arcos:
		if not saidas.has(k.x): saidas[k.x] = []
		saidas[k.x].append(k.y)
	for n in saidas:      # cruzamentos a serio: onde se encontram tres ou mais ramos por onde anda transito
		var ramos := {}; var cima := 0; var larg := 0.0
		for x in saidas[n]: var e: Dictionary = rede.est[rede.arcos[Vector2i(n, x)][0]]; if _conta(e): ramos[x] = true; cima = maxi(cima, PRIOR[e.c]); larg = maxf(larg, float(e.w))
		if ramos.size() >= 3: nos_cruz[n] = [cima, larg * .5]
	for a in p.mundo.info["adereços"]: if a.t == "stop": stops.append(Vector3(a.x, a.y, a.z))
	var cena: Node3D = load("res://carros/transito/transito.glb").instantiate(); mat = ShaderMaterial.new(); mat.shader = load("res://shaders/transito.gdshader")
	for n in ["utilitario", "carrinha", "roda"]: malhas[n] = cena.find_child(n, true, false).mesh
	cena.free()
	for i in 3: var l := SpotLight3D.new(); l.spot_range = 32; l.spot_angle = 33; l.light_energy = 6; l.light_color = Color(1, .96, .88); l.light_volumetric_fog_energy = .4; l.visible = false; add_child(l); focos.append(l)
	buzina = AudioStreamPlayer3D.new(); buzina.stream = load("res://sons/buzina.wav"); buzina.unit_size = 9; buzina.volume_db = -6; buzina.pitch_scale = 1.08; add_child(buzina)

# ------------------------------------------------------------------ percursos
func _conta(e: Dictionary) -> bool: return int(e.s) != 3 and PRIOR.has(e.c) and float(e.w) >= 4.8 and int(e.s) == 1
func _vmax(e: Dictionary) -> float: return minf(float(e.v), 100) / 3.6 * (.92 if e.c != "residential" else .78)
## faixa da direita: desloca o troco para o lado certo
func _faixa(r: PackedVector3Array, e: Dictionary) -> PackedVector3Array:
	var d := 0.0 if e.o else float(e.w) * .25; var q := PackedVector3Array()
	if e.o and float(e.w) >= 9: d = float(e.get("f", float(e.w) * .25))      # f: meio da via da direita das autoestradas, medido no mapa
	for i in r.size(): var u := r[mini(i + 1, r.size() - 1)] - r[maxi(i - 1, 0)]; u.y = 0; q.append(r[i] + u.normalized().cross(Vector3.UP) * d)
	return q
var voltas := 0
## acrescenta ruas ao percurso ate ter 'comp' metros; escolhe o caminho em cada cruzamento, sem inversoes
func _estender(pt: PackedVector3Array, vm: PackedFloat32Array, no_: int, de: int, comp: float, minha := 0) -> Array:
	var L := 0.0; voltas = 0; novos = []
	while L < comp and voltas < 5000:
		voltas += 1
		var ops: Array = saidas.get(no_, []).filter(func(x): return x != de and _conta(rede.est[rede.arcos[Vector2i(no_, x)][0]]))
		if ops.is_empty(): break
		var pesos := ops.map(func(x): return float(PRIOR[rede.est[rede.arcos[Vector2i(no_, x)][0]].c]) ** 1.6); var x: int = ops[rng.rand_weighted(PackedFloat32Array(pesos))]; var a: Array = rede.qualquer(Vector2i(no_, x), rng); var e: Dictionary = rede.est[a[0]]; var tr := _faixa(rede._troco(a[0], a[1], a[2]), e)
		if nos_cruz.has(no_): _cruzar(no_, minha if minha else int(PRIOR.get(e.c, 1)), pt)
		minha = PRIOR.get(e.c, 1)
		if pt.size() and tr.size() and pt.size() > 1:      # nas curvas apertadas tira o excesso das duas faixas
			var u := (pt[-1] - pt[-2]).normalized()
			while tr.size() > 1 and (tr[0] - pt[-1]).dot(u) < -.4 and tr[0].distance_to(pt[-1]) < 5: tr.remove_at(0)
		for q in tr:
			if pt.is_empty() or pt[-1].distance_to(q) > .6: L += pt[-1].distance_to(q) if pt.size() else 0.0; pt.append(q); vm.append(_vmax(e))
		de = no_; no_ = x
	return [no_, de]
var novos: Array[Cruz] = []
func _cruzar(n: int, minha: int, pt: PackedVector3Array) -> void:
	var k := Cruz.new(); k.no_ = n; k.p = rede.get_point_position(n); k.minha = minha; k.outra = nos_cruz[n][0]; k.meia = nos_cruz[n][1]; novos.append(k)
	if pt.size() > 1 and minha <= k.outra:      # o sinal de STOP esta a direita de quem chega, a poucos metros do cruzamento
		var u := k.p - pt[maxi(pt.size() - 4, 0)]; u.y = 0; u = u.normalized(); var ld := u.cross(Vector3.UP)
		for q in stops: var g := q - k.p; if absf(g.y) < 4 and g.dot(u) < 1 and g.dot(u) > -16 and g.dot(ld) > .5 and g.dot(ld) < 9: k.stop = true
## distancia de cada cruzamento ao longo do percurso ja alisado
func _medir_cruz(c: Civil) -> void:
	var de := 0
	for k in c.cruz:
		var m := 1e9; var x := de
		for i in range(de, c.pts.size()):
			var d := c.pts[i].distance_squared_to(k.p)
			if d < m: m = d; x = i
			elif m < 400 and c.acum[i] > c.acum[x] + 60: break
		k.s = c.acum[x]; de = x; if m > 400: k.feito = true
func _percurso(c: Civil, pt: PackedVector3Array, vm: PackedFloat32Array, no_: int, de: int, minha := 0) -> bool:
	var f := _estender(pt, vm, no_, de, 420, minha); c.no_ = f[0]; c.pc = f[1]; c.cruz = novos
	if pt.size() < 2: return false
	c.seguir(CarroIA.medir(pt, 2.6, vm, 2.2)); c.prox = null; _medir_cruz(c); return c.acum[-1] > 60
func _classe_em(de: int, no_: int) -> int: var a := Vector2i(de, no_); return PRIOR.get(rede.est[rede.arcos[a][0]].c, 2) if rede.arcos.has(a) else 0
func _prolongar(c: Civil) -> bool:
	var i := maxi(c.indice(c.s) - 3, 0); var pt := c.pts.slice(i); var vm := PackedFloat32Array(); var base := c.acum[i]
	for k in pt.size(): vm.append(c.vel[i + k])
	vm[-1] = 14; var n := pt.size(); var f := _estender(pt, vm, c.no_, c.pc, 300, _classe_em(c.pc, c.no_))
	if pt.size() == n: return false
	c.cruz = c.cruz.filter(func(x): return not x.feito and x.s > c.s - 20); c.cruz.append_array(novos)
	c.no_ = f[0]; c.pc = f[1]; for k in n: vm[k] = maxf(vm[k], 12)
	var e := c.s - base; c.seguir(CarroIA.medir(pt, 2.6, vm, 2.2)); c.s = clampf(e, 0, c.acum[-1]); _medir_cruz(c); return true

# ------------------------------------------------------------------ nascer e reciclar
func _novo_carro() -> Civil:
	var c := Civil.new(); var cl := rng.rand_weighted(PackedFloat32Array([4, 3, 2.4, 1.6])); var m: Array = MODELOS[cl]; c.classe = cl; c.mundo = p.mundo; var van: bool = m[0] == "carrinha"; var e: Vector3 = m[1]; c.corpo(m[2], Vector3(1.9, 2.0, 5.0) if van else Vector3(1.76, 1.42, 4.25) * e)
	c.raio = .322; vestir(c, cl)
	c.visible = false; add_child(c); c.bateu.connect(func(f, _q): c.fila = 0; if f > .8: batidas += 1); return c
## poe a carrocaria, as rodas e a cor num corpo: serve para os carros do transito e para os estacionados
func vestir(no_: Node3D, cl: int) -> void:
	var m: Array = MODELOS[cl]; var van: bool = m[0] == "carrinha"; var e: Vector3 = m[1]; var c := no_ as Civil; var pai: Node3D = c.casca if c else no_; var ch := MeshInstance3D.new(); ch.mesh = malhas[m[0]]; ch.scale = e; ch.material_override = mat; pai.add_child(ch); var pecas: Array[MeshInstance3D] = [ch]; var via := .80 if van else .775 * e.x; var ex := [1.79, 1.60] if van else [1.35 * e.z, 1.35 * e.z]
	for i in 4: var r := MeshInstance3D.new(); r.mesh = malhas.roda; r.material_override = mat; r.position = Vector3(via if i % 2 else -via, .322, -ex[0] if i < 2 else ex[1]); no_.add_child(r); pecas.append(r); if c: c.rodas.append(r)
	ch.set_instance_shader_parameter("cor", CORES[0] if van and rng.randf() < .7 else CORES[rng.rand_weighted(PackedFloat32Array([5, 4, 3, 3, 2, 1.6, 1, .8]))])
	if c: c.malhas = pecas
## procura uma rua a 90-240 m, de preferencia fora da vista
func _nascer(c: Civil, ini := false) -> bool:
	var o: Vector3 = p.carro.global_position; var cam: Camera3D = p.cam
	for _k in 6:
		var a := rng.randf() * TAU; var r := rng.randf_range(45 if ini else 110, 240); var q := rede.perto(o + Vector3(cos(a) * r, 0, sin(a) * r), 1)
		if q.is_empty() or not _conta(rede.est[q.i]): continue
		var e: Dictionary = rede.est[q.i]; var dd: float = q.p.distance_to(o)
		if dd < (35 if ini else 85) or (not ini and dd < 190 and cam.is_position_in_frustum(q.p + Vector3.UP)) or carros.any(func(x): return x != c and x.visible and x.global_position.distance_to(q.p) < 22): continue
		var s := rede._saidas(q, false)
		if s.is_empty(): continue
		var f: Array = s[rng.randi() % s.size()]; var t := PackedVector3Array([q.p]); t.append_array(rede._troco(q.i, q.k, f[0]) if f[2] else rede._troco(q.i, q.k + 1, f[0])); t = _faixa(Rede.limpar(t), e)
		if t.size() < 2: continue
		var vm := PackedFloat32Array(); vm.resize(t.size()); vm.fill(_vmax(e)); var de := -1
		for x in rede.nos[q.i]: if x[1] != f[1] and (x[0] <= q.k) != f[2]: de = x[1]
		if not _percurso(c, t, vm, f[1], de, PRIOR[e.c]): continue
		c.contorna = null; c.parou = 0; c.onda = rng.randf() * TAU; c.suave = true; c.ac_a = 0
		c.s = 1; c.lado = 0; c.solto = 0; c.forte = 0; c.avaria = false; c.passa = 0; c.fila = 0; c.cede = 0; c.collision_mask = 5; c.pressa = rng.randf_range(.86, 1.1); c.v = c.limite() * .8; c.alvo_v = c.v; c.freeze = false; c.colocar(); c.visible = true; c.set_physics_process(true); return true
	return false
func _guardar(c: Civil) -> void: c.visible = false; c.pts = PackedVector3Array(); c.freeze = true; c.global_position = Vector3(0, -900 - carros.find(c) * 5, 0)
func densidade() -> int:
	if not ligado: return 0
	return maxi(1, roundi(maximo * movimento(p.hora))) if maximo > 0 else 0
func ligar(v: bool) -> void:
	ligado = v
	if not v: for c in carros: if c.visible: _guardar(c)
func repovoar() -> void:
	for c in carros: if c.visible: _guardar(c)
	while carros.size() < maximo: carros.append(_novo_carro())
	for i in densidade(): _nascer(carros[i], true)

# ------------------------------------------------------------------ ciclo
func passo(dt: float) -> void:
	var t0 := Time.get_ticks_usec(); np += 1; vez += 1; t_nasce -= dt; var ativos := carros.filter(func(c): return c.visible); var o: Vector3 = p.carro.global_position
	if t_nasce < 0:
		t_nasce = .25; var n := 0
		for c in ativos:
			var d: float = c.global_position.distance_to(o)
			if d > 300 or (c.avaria and (d > 120 or d > 45 and not p.cam.is_position_in_frustum(c.global_position + Vector3.UP))) or c.global_position.y < o.y - 400: _guardar(c)
			else: n += 1
		if n < densidade():
			for c in carros: if not c.visible: _nascer(c); break
			if carros.size() < maximo and not carros.any(func(c): return not c.visible): carros.append(_novo_carro())
	for i in ativos.size(): if (vez + i) % 10 == 0 and ativos[i].visible: _decidir(ativos[i], ativos, dt * 10)
	us += Time.get_ticks_usec() - t0
## o proximo cruzamento: abranda quando vem de uma rua menos importante, para no STOP e nao entra se do outro lado nao ha lugar para sair. Devolve a velocidade e os metros ate onde tem de parar
func _no_cruzamento(c: Civil, alvo: float, livre: float, vf: float, obst: Object, dt: float) -> Vector2:
	if c.prox == null or c.prox.feito or c.s > c.prox.s + c.prox.meia + COMP * .5:
		c.prox = null; c.parou = 0; c.cheio = 0
		for k in c.cruz: if not k.feito and c.s < k.s + k.meia + COMP * .5: c.prox = k; break
	var k := c.prox
	if k == null or k.s - c.s > 90: return Vector2(alvo, 1e9)
	var linha := k.s - k.meia - 1.2 - COMP * .5 - c.s; var para := 1e9      # metros que a frente do carro ainda pode andar sem entrar
	if linha < -.8: return Vector2(alvo, para)
	if k.minha < k.outra: alvo = minf(alvo, sqrt(4.2 * 4.2 + 2 * 1.9 * maxf(linha, 0)))
	elif k.minha <= 2: alvo = minf(alvo, sqrt(64.0 + 2 * 1.9 * maxf(linha, 0)))      # ruas iguais: vale a direita, por isso passa-se com cuidado
	if k.stop and c.parou < .9:
		para = maxf(linha, .0); if linha < 2.8 and c.v < .4: c.parou += dt
	if c.passa <= 0 and c.cheio < (16.0 if obst == p.carro else 9.0) and (obst is Civil and obst.v < 1.5 and not obst.avaria or obst == p.carro and p.carro.linear_velocity.length() < 1.5) and livre > linha and c.s + livre < k.s + k.meia + 2.0:      # do outro lado nao ha lugar: espera ca atras, mas nao para sempre
		para = minf(para, maxf(linha, 0)); if c.v < .5: c.cheio += dt
	return Vector2(alvo, para)
func _decidir(c: Civil, todos: Array, dt: float) -> void:
	c.buz -= dt; var noite: float = p.mundo.noite; c.pisca = 0
	if c.solto > 0: _luzes(c, noite, true); return
	if c.acum[-1] - c.s < 110 and not _prolongar(c):
		if c.acum[-1] - c.s < 12: 
			if c.global_position.distance_to(p.carro.global_position) > 70 or not p.cam.is_position_in_frustum(c.global_position): _guardar(c); return
	var fim := c.acum[-1] - c.s; var alvo := minf(c.limite() * c.pressa, sqrt(2 * 2.0 * maxf(fim - 4, 0))); c.ac = clampf(2.4 - c.v * .06, .7, 2.4); c.tr = 4.5; var livre := 1e9; var direito := c._dir(minf(c.s + 5 + c.v * 1.3, c.acum[-1])).dot(c.dir) > .93 and c._dir(minf(c.s + 4 + c.v * .5, c.acum[-1])).dot(c.dir) > .95; c.direito = direito; var vf := 0.0; var jog: Carro = p.carro; var obst: Object = null
	var tapete := []      # o que a carrocaria vai ocupar ate conseguir parar; so se calcula se houver alguem perto
	# quem vai a frente no meu caminho
	for o in todos + [jog] + extras:
		if o == c or o == c.ignora: continue
		var op: Vector3 = o.global_position; var r := op - c.global_position; var dist := r.length()
		var ov: Vector3 = o.linear_velocity; var vo := ov.length()
		if dist > 14 + maxf(c.v, vo) * 3.2 or absf(r.y) > 5: continue
		var e := c.eixo(op); if e.y < -1.5 and (vo < 3 or e.y < -14 or ov.dot(c.dir) > vo * .85): continue      # quem vem de lado, um pouco atras, tambem conta
		var cp := c.caminho(dist); var perp := Vector2(cp.x - op.x, cp.z - op.z).length(); var lim := 1.95 if c.passa <= 0 else 1.6; var no_meu := perp < lim
		if not no_meu and perp < 4.5 and e.y > 0:      # atravessado: conta tambem com a frente e a traseira dele
			for k in [-1.5, 1.5]: var x: Vector3 = op - o.global_transform.basis.z * k; var dk := x.distance_to(c.global_position); var ck := c.caminho(dk); if Vector2(ck.x - x.x, ck.z - x.z).length() < lim - .3: no_meu = true; dist = minf(dist, dk + .6)
		if no_meu:
			var g := dist - COMP - .4; if g < livre: livre = g; vf = maxf(ov.dot(c._dir(c.s + dist)), 0); obst = o
		elif dist < 9 + c.v * 2.0 and (ov.length() <= 1.5 or o is Civil and o.solto <= 0 and o.alvo_v < .6):      # quase parado ao lado do caminho: conta a carrocaria inteira, tenha ou nao prioridade
			if tapete.is_empty(): tapete = _tapete(c)
			var g := _livre_ate(c, tapete, [_caixa(op + ov * ov.length() * .11, -o.global_transform.basis.z, o)]) - .5
			if g < livre: livre = g; vf = 0; obst = o
		elif dist < 9 + maxf(c.v, vo) * 2.4 and ov.length() > 1.2 and not (o is Civil and o.espera):      # caminhos que se cruzam: cede a quem tem prioridade
			var vd := ov.normalized(); if absf(vd.dot(c.dir)) > .8 and perp > 2.4 and direito and (not o is Civil or o.direito): continue
			for t in [.4, .9, 1.4, 2.0, 2.6, 3.2]:
				var eu := c.caminho(maxf(c.v, 2.5) * t); var ele: Vector3 = o.caminho(o.v * t) if o is Civil and o.solto <= 0 else op + ov * t
				if eu.distance_to(ele) < 3.8:
					if o == jog or _primeiro(o, c, vd) or (t < 1.0 and o is Civil and o.alvo_v > 1): 
						if tapete.is_empty(): tapete = _tapete(c)
						var g: float = maxf(c.v, 2.5) * t - COMP * .9 - 1; var cx := []; for k in 7: var a: float = o.v * t * k / 4.0 if o is Civil else 0.0; cx.append(_caixa(o.caminho(a), o._dir(minf(o.s + a, o.acum[-1])), o) if o is Civil and o.solto <= 0 else _caixa(op + ov * t * k / 4.0, vd, o))
						var z: float = _livre_ate(c, tapete, cx) - .8; if z < 1e8: g = z if z > 0 or g > z else g      # para antes da zona onde os dois se cruzam
						if g < livre: livre = g; vf = 0; obst = o
					break
	# semaforo: a linha de paragem conta como um carro parado; quem espera na fila nao se impacienta
	var ds: float = minf(p.semaforos.distancia(c), p.portagens.distancia(c)) - 2.1; c.espera = ds < 1e8
	if ds < livre: livre = ds; vf = 0; obst = null
	elif livre < 14 and (obst is Civil and obst.espera or obst == jog and jog.linear_velocity.length() < 1.5 and _jogador_espera(todos)): c.espera = true
	var lc := _no_cruzamento(c, alvo, livre, vf, obst, dt); alvo = lc.x
	var tras := obst == jog and c.cheio > 0 and lc.y < livre      # o jogador esta parado logo a seguir ao cruzamento: contorna-o daqui, sem ir tapar o meio
	if lc.y < livre: livre = lc.y; vf = 0; obst = null; c.espera = not tras
	var pes = peoes if peoes else p.get("pessoas"); var ap = pes.get("a_atravessar") if pes else null
	if ap:      # alguem a atravessar: para antes, com calma
		for q in ap:
			var e := c.eixo(q)
			if e.y < 1.5 or e.y > 9 + c.v * 2.6 or absf(q.y - c.global_position.y) > 4: continue
			var cp := c.caminho(e.y); if Vector2(cp.x - q.x, cp.z - q.z).length() < 2.1 and e.y - 4.2 < livre: livre = maxf(e.y - 4.2, .3); vf = 0; obst = null; c.espera = true
	if c.espera: c.cede = 0; c.fila = 0
	if obst and vf < .5 and livre < 6 and not c.espera: c.cede += dt
	elif c.v > 3: c.cede = maxf(0, c.cede - dt * 2)
	if livre < 1e8:      # modelo de condutor inteligente: distancia de seguranca que depende da velocidade
		var seg := (4.2 if obst == jog or obst is Civil and obst.avaria else 1.6) + c.v * 1.05 + c.v * (c.v - vf) / (2 * sqrt(c.ac * 3.0)); var a := c.ac * (1 - pow(c.v / maxf(alvo, .5), 4) - pow(maxf(seg, 0) / maxf(livre, .3), 2)); alvo = clampf(c.v + a * dt * 1.6, 0, alvo); if livre < 1.0: alvo = 0
		c.tr = clampf(-a, 2, 8.5)
	# dois carros a travarem-se um ao outro: passado um bocado, um deles segue
	c.ignora_t -= dt
	if c.ignora and c.ignora_t < 0 and is_instance_valid(c.ignora) and c.ignora.visible and c.ignora.global_position.distance_to(c.global_position) < 5.5: c.ignora_t = .5      # so volta a contar com ele depois de o passar
	if c.ignora and c.ignora_t < 0: if is_instance_valid(c.ignora): c.remove_collision_exception_with(c.ignora)
	if c.ignora_t < 0: c.ignora = null
	if c.cede > 6 and obst is Civil and obst.v < .5 and obst.solto <= 0 and c.get_instance_id() < obst.get_instance_id(): c.ignora = obst; c.ignora_t = 7; c.cede = 0; c.add_collision_exception_with(obst)
	# jogador ou carro acidentado, parado a frente: espera, buzina e contorna quando a outra faixa esta livre
	var q: Node3D = jog
	if c.passa > 0 and is_instance_valid(c.contorna): q = c.contorna
	elif obst is Civil and obst.avaria: q = obst
	if obst == q and q.linear_velocity.length() < 1.5 and livre < 11 and not c.espera: c.fila += dt
	elif tras and c.passa <= 0: c.fila += dt
	elif c.passa <= 0: c.fila = maxf(0, c.fila - dt)
	if c.fila > 2.5 and c.buz < 0 and c.passa <= 0 and q == jog: _buzinar(c)
	if c.fila > 4.0 and c.passa <= 0 and _outra_livre(c, todos, q): c.passa = 10 if tras else 7; c.contorna = q
	var e := c.eixo(q.global_position); var fr := jog.linear_velocity.dot(c.dir)
	if c.passa > 0:
		c.passa -= dt; c.pisca = -1
		if c.passa <= 0 and c.lat < -1 and q.linear_velocity.length() < 1.5 and absf(e.y) < 6.5 and absf(e.x) < 4.5: c.passa = .5      # ainda ao lado do jogador: nao volta ja a faixa
		c.lado = -2.55 - minf(absf(q.global_transform.basis.z.dot(c._dir(c.s + clampf(e.y, -5, 12)).cross(Vector3.UP).normalized())) * 1.6, .7)      # numa curva ou atravessado, o jogador ocupa mais largura
		alvo = (2.0 if e.y > 0 and e.y < 11 and absf(e.x) < 2.1 else 6.0) if obst == q or obst == null else minf(alvo, 6.0)
		if e.y < -7 or e.length() > 40: c.passa = 0; c.fila = 0; c.contorna = null
	elif q == jog and fr < -3 and e.y > 0 and e.y < 12 - fr * 2.2 and absf(e.x) < 2.4:      # o jogador vem de frente na faixa errada
		c.lado = .75; alvo = minf(alvo, 4.0); c.tr = 7
		if c.buz < 0: _buzinar(c)
	elif q == jog and jog.buzina and e.y < 0 and e.y > -25 and absf(e.x) < 4: c.lado = .7; alvo *= 1.12      # abre caminho a quem buzina atras
	else: c.lado = sin(vez / 120.0 * .35 + c.onda) * .10      # ninguem vai sempre ao centimetro
	if c.pisca == 0 and c.v < 13:
		var u := c._dir(c.s + 4); var w := c._dir(minf(c.s + 24, c.acum[-1])); var an := u.signed_angle_to(w, Vector3.UP); if absf(an) > .6: c.pisca = -signf(an)
	c.alvo_v = alvo; c.obst = obst; c.folga = livre; _luzes(c, noite, false)
## caixa vista de cima: centro, frente, meio comprimento e meia largura, com 12 cm de folga
func _caixa(q: Vector3, d: Vector3, o: Object) -> Array:
	var van: bool = o is Civil and o.classe == 3; return [Vector2(q.x, q.z), Vector2(d.x, d.z).normalized(), 2.62 if van else 2.27, 1.07 if van else 1.0]
func _tapete(c: Civil) -> Array:
	var r := []; var x := 0.0; var ate := clampf(5 + c.v * .6 + c.v * c.v / 6.0, 7, 30)
	while x < ate: r.append(_caixa(c.caminho(x), c._dir(minf(c.s + x, c.acum[-1])), c)); x += 1.0
	return r
## metros que a carrocaria pode andar ate tocar numa das caixas
func _livre_ate(_c: Civil, tapete: Array, cx: Array) -> float:
	for i in tapete.size():
		var a: Array = tapete[i]
		for b in cx:
			var d: Vector2 = b[0] - a[0]; if d.length_squared() > 27: continue
			var co := absf(a[1].dot(b[1])); var se := absf(a[1].cross(b[1]))
			if absf(d.dot(a[1])) < a[2] + b[2] * co + b[3] * se and absf(d.cross(a[1])) < a[3] + b[2] * se + b[3] * co and absf(d.dot(b[1])) < b[2] + a[2] * co + a[3] * se and absf(d.cross(b[1])) < b[3] + a[2] * se + a[3] * co: return float(i)
	return 1e9
## regra da direita, com desempate sempre igual para os dois lados: nunca cedem ambos nem avancam ambos
func _primeiro(o: CarroIA, c: Civil, vd: Vector3) -> bool:
	var r := vd.dot(c.dir.cross(Vector3.UP))
	if o.solto > 0: return true
	if o is Civil and o.prox and c.prox and o.prox.no_ == c.prox.no_ and o.prox.minha != c.prox.minha: return o.prox.minha > c.prox.minha      # quem vem na rua mais importante passa primeiro
	if absf(r) > .35: return r < 0
	if vd.dot(c.dir) > 0: return c.eixo(o.global_position).y > 0
	var va := absf(c._dir(c.s + 14).dot(c.dir)); var vb := absf(o._dir(o.s + 14).dot(o.dir)); return vb > va if absf(va - vb) > .05 else o.get_instance_id() < c.get_instance_id()      # de frente: cede quem vai virar
func _jogador_espera(todos: Array) -> bool:
	var j: Carro = p.carro; var f := -j.global_transform.basis.z; if p.semaforos.espera(j.global_position, f) or p.portagens.espera(j.global_position): return true
	return todos.any(func(o): var r: Vector3 = o.global_position - j.global_position; return o.espera and o.dir.dot(f) > .7 and r.dot(f) > 0 and r.length() < 10)
func _outra_livre(c: Civil, todos: Array, q: Node3D) -> bool:
	var ate := 45.0 if c.fila < 12 else 28.0      # quem ja espera ha muito aceita um espaco mais curto
	for o in todos:
		if o == c or o == q: continue
		var e := c.eixo(o.global_position); if e.y <= -4 or e.y >= ate or e.x >= -.8 or e.x <= -6: continue
		if e.y > 13 and o.dir.dot(c.dir) > .5 and o.v > 2: continue      # vai para o mesmo lado e ja se afasta
		if e.y > 24 and o.v < .5 and o.alvo_v < .5: continue      # parado la ao fundo
		return false
	return true
func _buzinar(c: Civil) -> void: c.buz = 3.5; if not buzina.playing and c.global_position.distance_to(p.carro.global_position) < 60: buzina.global_position = c.global_position; buzina.play()
func _luzes(c: Civil, noite: float, avaria: bool) -> void:
	var on := fmod(vez / 120.0, .7) < .35; var x := Vector3(smoothstep(.2, .5, noite), 1.0 if c.alvo_v < c.v - .15 or c.v < .1 else 0.0, 0.0)
	if on: x.z = c.pisca if not avaria else 0.0
	if x != c.luz: c.luz = x; c.malhas[0].set_instance_shader_parameter("luz", x)
func _process(dt: float) -> void:
	if p == null or p.carro == null: return
	var o: Vector3 = p.cam.global_position; var perto := []
	for c in carros:
		if not c.visible: continue
		var d: float = c.global_position.distance_squared_to(o); if d < 14400: c.animar(dt)
		if p.mundo.noite > .3 and d < 8100: perto.append([d, c])
	perto.sort_custom(func(a, b): return a[0] < b[0])
	for i in 3:
		focos[i].visible = i < perto.size()
		if focos[i].visible: var t: Transform3D = perto[i][1].get_global_transform_interpolated(); focos[i].global_transform = t * Transform3D(Basis(Vector3.RIGHT, -.05), Vector3(0, .7, -2.2))
