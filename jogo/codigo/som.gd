class_name Som extends Node3D
## Som do carro do jogador: motor em camadas de rotacao (com e sem gas), turbo, escape, pneus por piso, travoes, suspensao e embates.
## So le valores do Carro. Todos os leitores sao criados em preparar(). O som das ruas esta em ambiente.gd.
const CAMADAS := [800, 1250, 1800, 2500, 3400, 4500, 5800, 7300, 8800]
## um motor por carro. alto: volume; turbo e valvula: volume do assobio e da descarga; tom_t, tom_v e tom_e: tom do turbo, da valvula e dos estouros; caixa: pancada das mudancas;
## estouros: quantos, no maximo, ao largar o gas. i4 = A 180, i4s = A 45, d4 = Leon, i6 = R34, v8 = Estrela GT; os outros tem o id do carro
const TIPOS := {
	i4 = {alto = 1.7, turbo = .10, valvula = .16, caixa = .10, estouros = 0},
	i4s = {alto = 1.9, turbo = .26, valvula = .42, caixa = .2, estouros = 5},
	v8 = {alto = 1.9, turbo = .18, valvula = .42, caixa = .2, estouros = 5},
	d4 = {alto = 1.6, turbo = .16, valvula = 0.0, caixa = .10, estouros = 0},      # gasoleo: nao tem valvula de descarga nem estouros
	serie1 = {alto = 1.65, turbo = .13, valvula = 0.0, caixa = .14, estouros = 0, tom_t = 1.15},      # BMW 118d, gasoleo
	i6 = {alto = 1.9, turbo = .28, valvula = .50, caixa = .2, estouros = 5, tom_v = 1.12},
	clio = {alto = 1.45, turbo = 0.0, valvula = 0.0, caixa = .12, estouros = 0},      # sem turbo
	corsaa = {alto = 1.5, turbo = 0.0, valvula = 0.0, caixa = .15, estouros = 0},      # Opel Corsa A; 'corsa' e o Estrela Corsa
	canidio = {alto = 1.65, turbo = 0.0, valvula = 0.0, caixa = .13, estouros = 0},      # Honda Civic 1.4
	punto = {alto = 1.8, turbo = 0.0, valvula = 0.0, caixa = .13, estouros = 0},
	golf = {alto = 1.7, turbo = .22, valvula = .34, caixa = .12, estouros = 0, tom_t = .82, tom_v = .80},
	turbo = {alto = 1.95, turbo = .20, valvula = .46, caixa = .2, estouros = 3, tom_t = .9, tom_v = .72, tom_e = .85},
	deriva = {alto = 1.95, turbo = .24, valvula = .55, caixa = .22, estouros = 7, tom_t = 1.1, tom_v = 1.25, tom_e = 1.1},
	s2000 = {alto = 2.1, turbo = 0.0, valvula = 0.0, caixa = .16, estouros = 0},
	m2 = {alto = 1.85, turbo = .12, valvula = .20, caixa = .16, estouros = 4, tom_t = .9, tom_v = .9, tom_e = .75},
	lancia = {alto = 2.0, turbo = .34, valvula = .60, caixa = .30, estouros = 9, tom_t = 1.15, tom_v = .95, tom_e = 1.2},
	corsa = {alto = 2.05, turbo = .16, valvula = .30, caixa = .30, estouros = 6, tom_v = 1.1, tom_e = 1.3}}
const LACOS := ["turbo", "marcha_atras", "chiar_frente", "chiar_tras", "rolar_asfalto", "rolar_paralelo", "rolar_terra", "rolar_erva", "derrapar_terra", "derrapar_asfalto", "travar", "vento_carro"]
const TOQUES := ["valvula", "caixa", "abs", "travao_mao", "arranque", "estouro_0", "estouro_1", "estouro_2", "suspensao_0", "suspensao_1", "suspensao_2", "embate_leve_0", "embate_leve_1", "embate_leve_2", "embate_forte_0", "embate_forte_1", "embate_forte_2"]
const ROLAR := {rolar_asfalto = [1, 6], rolar_paralelo = [2], rolar_terra = [3], rolar_erva = [0, 4, 5]}
var carro: Carro; var pai: Node; var p := {}; var tipo := "i4"; var cam: Array = []      # cam: [rotacao, com gas, sem gas]
var ult_pisca := false; var _r := 800.0; var _c := 0.0; var _g := {}; var _ligado := true; var _ac := 0.0; var _tb := 0.0; var _muda := false; var _mao := false
var _tiros := 0; var _t_tiro := 0.0; var _t_abs := 0.0; var _t_susp := 0.0; var _t_bate := 9.0; var _toque := 0.0; var _comp := [-1.0, -1.0, -1.0, -1.0]; var _ar := [0.0, 0.0, 0.0, 0.0]; var _onda := 0.0; var _den := 0.0; var _lento := 0.0; var _amb := 0.0
var contas := {}      # quantas vezes tocou cada som pontual: serve para os testes

## canais 'Carro' (motor, pneus) e 'Rua' (tudo o que vem de fora): dentro do habitaculo ficam abafados
static func canais() -> void:
	for n in ["Carro", "Rua"]:
		if AudioServer.get_bus_index(n) >= 0: continue
		var i := AudioServer.bus_count; AudioServer.add_bus(i); AudioServer.set_bus_name(i, n); AudioServer.set_bus_send(i, "Master")
		var f := AudioEffectLowPassFilter.new(); f.cutoff_hz = 20000; f.resonance = .5; f.db = AudioEffectFilter.FILTER_12DB; AudioServer.add_bus_effect(i, f)
	if AudioServer.get_bus_effect_count(0) == 0: var l := AudioEffectHardLimiter.new(); l.ceiling_db = -.5; AudioServer.add_bus_effect(0, l)      # varios sons fortes ao mesmo tempo nao distorcem
static func laco(n: String) -> AudioStream:
	var s: AudioStream = load("res://sons/%s.%s" % [n, "ogg" if n.begins_with("amb_") else "wav"])
	if s is AudioStreamWAV: s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = roundi(s.get_length() * s.mix_rate)
	else: s.loop = true
	return s
func _leitor(s: AudioStream, canal: String, toca: bool) -> AudioStreamPlayer:
	var a := AudioStreamPlayer.new(); a.stream = s; a.bus = canal; a.volume_db = -80 if toca else 0; add_child(a)
	if toca: a.play()
	return a
## 'som' em dados.json escolhe o motor; sem essa chave, ou se faltarem os ficheiros, decide pelo modelo e pelo binario
static func tipo_de(d: Dictionary) -> String:
	var t := String(d.get("som", "")); if TIPOS.has(t) and ResourceLoader.exists("res://sons/motor_%s_800_ac.wav" % t): return t
	var m := 0.0; for q in d.binario: m = maxf(m, q[1])
	return "v8" if String(d.modelo).contains("estrela") else "i4s" if m > 290 else "i4"
func preparar(c: Carro) -> void:
	carro = c; pai = c.get_parent(); canais(); tipo = tipo_de(c.d); _ligado = c.motor_ligado
	for r in CAMADAS:      # todas arrancam no mesmo instante e tem ciclos inteiros: ficam em fase quando se misturam
		if ResourceLoader.exists("res://sons/motor_%s_%d_ac.wav" % [tipo, r]): cam.append([float(r), _leitor(laco("motor_%s_%d_ac" % [tipo, r]), "Carro", true), _leitor(laco("motor_%s_%d_sol" % [tipo, r]), "Carro", true)])
	for n in LACOS: p[n] = _leitor(laco(n), "Carro", true)
	p.buzina = _leitor(laco("buzina"), "Carro", true)
	for n in TOQUES: p[n] = _leitor(load("res://sons/%s.wav" % n), "Carro", false); p[n].max_polyphony = 3
	for n in ["pisca", "passagem", "premio"]: p[n] = _leitor(load("res://sons/%s.wav" % n), "Master", false)
	c.embateu.connect(_embate)
	if pai and not pai.has_node("Ambiente"): var a := Ambiente.new(); a.name = "Ambiente"; pai.add_child(a); a.preparar(pai)

func toque(n: String, tom := 1.0) -> void: _bate(n, .355, tom)
func _bate(n: String, vol: float, tom := 1.0) -> void:
	if not is_inside_tree(): return      # o carro foi trocado no instante do embate
	var a: AudioStreamPlayer = p[n]; a.pitch_scale = tom; a.volume_db = linear_to_db(clampf(vol, .0001, 1.5)); a.play(); contas[n] = contas.get(n, 0) + 1
func _vario(n: String, vol: float, tom := 1.0) -> void: _bate("%s_%d" % [n, randi() % 3], vol, tom * randf_range(.92, 1.08))
func v(n: String, x: float) -> void: volume(p[n], linear_to_db(clampf(x, .0001, 1.5)))
## so mexe no volume quando se nota: cada mudanca obriga o fio do som a trocar de dados, e sao dezenas de leitores por imagem
static func volume(a: Node, db: float) -> void:
	if db < -66: db = -80
	if absf(a.volume_db - db) > (.15 if db > -40 else 1.0): a.volume_db = db
## aproxima devagar um valor guardado, para nenhum volume saltar
func _s(n: String, x: float, dt: float, sobe := .05, desce := .12) -> float: var a: float = _g.get(n, 0.0); a = lerpf(a, x, 1 - exp(-dt / (sobe if x > a else desce))); _g[n] = a; return a

## A mistura do som espera enquanto se mudam volumes. Sem esta tranca, com o processador cheio, o motor lia dados ja apagados e o jogo fechava-se.
func actualizar(dentro: bool, _noite: float) -> void: AudioServer.lock(); _tudo(dentro); AudioServer.unlock()
func _tudo(dentro: bool) -> void:
	var c := carro; var dt := minf(get_process_delta_time(), .05); var vel := absf(c.vel); var jogo: bool = pai.get("jogando") if pai and "jogando" in pai else true; var lento: float = pai.tr_v if pai and "tr_v" in pai and not pai.parado() else 0.0; var dr: float = pai.dt_real if pai and "dt_real" in pai else dt      # na pausa dt e 0
	_r = lerpf(_r, c.rpm, 1 - exp(-dt / .035)); _c = lerpf(_c, c.carga, 1 - exp(-dt / .09)); _den = move_toward(_den, float(dentro), dt * 5); _amb = lerpf(_amb, 1.0 if jogo else .3, 1 - exp(-dr / .25)); _lento = lento
	var df: Dictionary = pai.d if pai and "d" in pai and pai.d is Dictionary else {}
	for q in [["Carro", 2600.0, -2.5, "vol_carro"], ["Rua", 1300.0, -9.0, "vol_rua"]]: var i := AudioServer.get_bus_index(q[0]); (AudioServer.get_bus_effect(i, 0) as AudioEffectFilter).cutoff_hz = 20000 * pow(q[1] / 20000, _den) * pow(.06, lento); AudioServer.set_bus_volume_db(i, q[2] * _den + linear_to_db(maxf(_amb * float(df.get(q[3], 1.0)), .0001)))
	_motor(dt); _pneus(dt, vel); _pontuais(dt, vel)
	v("vento_carro", pow(clampf(vel / 58, 0, 1), 1.8) * lerpf(.85, .75, _den)); p.vento_carro.pitch_scale = .75 + vel / 110
	v("buzina", _s("buzina", .4 if c.buzina else 0.0, dt, .01, .03))
	var on := fmod(c.fase, .7) < .35 and c.pisca != 0
	if on != ult_pisca: ult_pisca = on; _bate("pisca", .2 if dentro else .1, 1.0 if on else .8)

func _motor(dt: float) -> void:
	var c := carro; var viva := smoothstep(250, 600, _r); var g := _c; var rmax: float = c.d.rpm_max; var n := cam.size(); var k := 0
	while k < n - 2 and _r > cam[k + 1][0]: k += 1
	var x := clampf(log(maxf(_r, 200) / cam[k][0]) / log(cam[k + 1][0] / cam[k][0]), 0, 1); var corte := 1.0
	if _r > rmax - 90 and c.acel > .6: corte = .92 + .08 * signf(sin(c.fase * TAU * 16))      # no limitador vibra um pouco, sem parecer que o motor falha
	var alto: float = TIPOS[tipo].alto * lerpf(.42, 1.0, smoothstep(700, 3200, _r + 1500 * g)); var com := pow(g, .7) * corte; var sem := pow(1 - g, .7) * 1.25
	for i in n:
		var w := pow(1 - x, .7) if i == k else pow(x, .7) if i == k + 1 else 0.0; var l: Array = cam[i]; var tom := clampf(_r / l[0] * (1 - .28 * _lento), .12, 4)
		for j in 2: l[1 + j].pitch_scale = tom; volume(l[1 + j], linear_to_db(clampf(w * viva * alto * (com if j == 0 else sem), .0001, 2.5)))
	var fz := TIPOS[tipo].turbo as float; var sopro := c.turbo * smoothstep(1300, 4200, _r)
	v("turbo", _s("turbo", sopro * sopro * fz * viva, dt)); p.turbo.pitch_scale = clampf((.45 + .55 * c.turbo + .45 * _r / rmax) * TIPOS[tipo].get("tom_t", 1.0), .3, 2.0)
	v("marcha_atras", _s("ma", clampf(absf(c.vel) / 5, 0, 1) * .22 if c.mudanca == -1 else 0.0, dt)); p.marcha_atras.pitch_scale = clampf(absf(c.vel) / 5, .1, 2.5)
	if c.motor_ligado and not _ligado and c.comb > 0: _bate("arranque", .8)
	_ligado = c.motor_ligado
	# largar o gas: valvula do turbo e estouros nos desportivos
	if _ac > .55 and c.acel < .3:
		if _tb > .5 and TIPOS[tipo].valvula > 0: _bate("valvula", _tb * TIPOS[tipo].valvula, randf_range(.95, 1.05) * TIPOS[tipo].get("tom_v", 1.0))
		if TIPOS[tipo].estouros > 0 and _r > rmax * .55: _tiros = randi_range(mini(2, TIPOS[tipo].estouros), TIPOS[tipo].estouros); _t_tiro = .06
		_ac = 0
	elif c.acel > .55: _ac = c.acel; _tb = c.turbo
	elif c.acel < .3: _ac = 0
	if _tiros > 0:
		_t_tiro -= dt
		if _t_tiro <= 0: _tiros -= 1; _t_tiro = randf_range(.05, .19); _vario("estouro", randf_range(.25, .6) * viva, TIPOS[tipo].get("tom_e", 1.0))
	var m := c.t_muda > 0
	if m and not _muda and absf(c.vel) > .5: _bate("caixa", TIPOS[tipo].caixa, randf_range(.9, 1.1))
	_muda = m

func _pneus(dt: float, vel: float) -> void:
	var c := carro; var dz := [0.0, 0.0]; var mole := 0.0; var no_chao := {}; var fase := clampf(vel / 3, 0, 1)
	for i in 4:
		var r := c.rodas[i]
		if not r.toca: continue
		no_chao[r.sup] = no_chao.get(r.sup, 0.0) + .25
		if r.sup in [1, 2, 6]: dz[i / 2] = maxf(dz[i / 2], r.desliza)
		else: mole = maxf(mole, r.desliza)
	# primeiro a borracha arrasta, grave e sem nota; so chia quando desliza muito. O tom nao sobe com a velocidade: desce um pouco e oscila devagar
	_onda += dt; var pior := maxf(dz[0], dz[1]); v("derrapar_asfalto", _s("da", smoothstep(.03, .50, pior) * 1.15, dt, .05, .12)); p.derrapar_asfalto.pitch_scale = clampf(.82 + vel / 220, .8, 1.0)
	for i in 2:
		var n: String = ["chiar_frente", "chiar_tras"][i]; var x := smoothstep(.45, 1.0, dz[i]) * (1.0 if dz[i] >= pior else .6)
		v(n, _s(n, x * .20, dt, .07, .13)); p[n].pitch_scale = [.84, .77][i] - .07 * clampf(dz[i], 0, 1) + .035 * sin(_onda * [2.3, 1.7][i] + i * 2.0) + .02 * sin(_onda * 7.1 + i)
	v("derrapar_terra", _s("dt", (clampf(mole * 1.2, 0, 1) * .8), dt))
	for n in ROLAR:
		var f := 0.0; for s in ROLAR[n]: f += no_chao.get(s, 0.0)
		var forca: float = {rolar_asfalto = pow(clampf(vel / 45, 0, 1), .9) * .85, rolar_paralelo = clampf(vel / 16, 0, 1) * .85, rolar_terra = clampf(vel / 14, 0, 1) * .8, rolar_erva = clampf(vel / 14, 0, 1) * .7}[n]
		v(n, _s(n, f * forca * fase, dt, .06, .10)); p[n].pitch_scale = clampf(.55 + vel / 38 if n != "rolar_paralelo" else vel / 9, .4, 2.2)
	v("travar", _s("travar", c.trav * smoothstep(.6, 9, vel) * (.10 + .16 * c.calor), dt)); p.travar.pitch_scale = clampf(.6 + vel / 45, .5, 1.6)

func _pontuais(dt: float, vel: float) -> void:
	var c := carro; _t_abs -= dt; _t_bate += dt; _t_susp -= dt
	if c.abs_act and vel > 2.5 and _t_abs <= 0: _t_abs = .068; _bate("abs", .30, randf_range(.95, 1.05))
	var m := c.mao > .5
	if m and not _mao: _bate("travao_mao", .35)
	_mao = m
	# 'body_entered' poe ult_impacto a 1 em qualquer toque: so conta como roce se nao houve um embate medido
	if c.ult_impacto > .1: c.ult_impacto = 0; _toque = .1
	if _toque > 0:
		_toque -= dt
		if _t_bate < .25: _toque = 0
		elif _toque <= 0: _t_bate = 0; _vario("embate_leve", .14)
func _embate(_ponto: Vector3, _normal: Vector3, forca: float) -> void:
	if forca <= 0 or _t_bate < .08: return
	_t_bate = 0; _vario("embate_leve" if forca < 3.2 else "embate_forte", clampf(.22 + forca / 9, .25, 1.0))

## suspensao: olha para o curso de cada roda ao passo da fisica, porque uma pancada dura poucos milissegundos
func _physics_process(dt: float) -> void:
	if dt <= 0: return
	if carro == null or carro.freeze or carro.rodas.is_empty(): _comp.fill(-1.0); _ar.fill(0.0); return
	var pior := 0.0
	for i in 4:
		var r := carro.rodas[i]
		if not r.toca: _ar[i] += dt; _comp[i] = -1.0; continue
		if _comp[i] >= 0: pior = maxf(pior, (r.comp - _comp[i]) / dt * (1.5 if r.comp > .15 else 1.0))
		elif _ar[i] > .12: pior = maxf(pior, .9 + _ar[i] * 3)      # aterragem
		_ar[i] = 0.0; _comp[i] = r.comp
	if pior > .65 and _t_susp <= 0 and absf(carro.vel) > 1.5: _t_susp = .13; _vario("suspensao", clampf((pior - .5) * .42, .06, .8))
