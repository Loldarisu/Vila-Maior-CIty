class_name Missoes extends Node3D
## Missoes especiais: servicos do Mario das Casas, encontro no Hollywood, reboque, teste de carro, entrega de um carro raro e fuga a GNR.
## O Trabalhos continua a tratar do dinheiro, do GPS e das marcas; as corridas (desafios e rali) correm no Provas. Os textos das conversas estao em menus.gd.
const TIPOS := ["mario", "encontro", "reboque", "teste", "raro", "fuga"]
const DE_NOITE := ["encontro", "raro", "fuga"]
const HOLLYWOOD := Vector2(-1328, 2822)      # patio plano e livre, feito em tools/lobao.py
const MARIO := Vector2(-2331.6, -501.6)      # em frente ao portao do 651, tools/gassamar.py
## donos dos carros do encontro: cada vitoria torna-os um pouco mais rapidos, ate a terceira
const DONOS := [
	{id = "mane", n = "Tó Mané", carro = "clio", cor = 4, pericia = .84, destino = ["Hollywood", "São Miguel", "Gião"], txt = "O meu Clio é pequeno, mas conhece estas ruas todas."},
	{id = "sandra", n = "Sandra", carro = "turbo", cor = 9, pericia = .89, destino = ["Hollywood", "Corga de Lobão", "Vila Maior"], txt = "Só paro quando te vir no retrovisor."},
	{id = "ze", n = "Zé Pedro", carro = "r34", cor = 3, pericia = .93, destino = ["Hollywood", "Azevedo", "Gião", "Fagilde"], txt = "Um Skyline não se empresta nem se vende. Ganha-se-lhe, se puderes."},
	{id = "nelo", n = "Nelo", carro = "lancia", cor = 1, pericia = .97, destino = ["Hollywood", "Corga de Lobão", "Vila Maior", "Fagilde"], txt = "Aqui ninguém me ganha há dois anos. Traz dinheiro."}]
const APOSTAS := [100, 250, 500, 1000]
## noites do Hollywood: roda uma por dia, e nessa o premio leva mais metade da aposta. Os tres modos estao sempre abertos
const MODOS := [["desafio", "Corrida", "Noite de corridas"], ["arranque", "Arranque", "Noite de arranques"], ["drift", "Drift", "Noite de drift"]]
const REI := {id = "rei", n = "Os quatro"}; const REI_ENTRADA := 1000; const REI_PREMIO := 4000
const RAROS := ["estrela", "lancia", "r34", "m2", "corsa"]
const TOQUE := .15      # parte do pagamento que se perde em cada toque no carro raro
const VEL_CORDA := 70.0; const CORDA_AGUENTA := 6.0      # km/h com um carro a reboque, e segundos acima disso ate a corda partir
var p; var tr: Trabalhos; var lista: Array = []; var garagens: Array = []; var rng := RandomNumberGenerator.new()
var etapa_mario := 0; var vencidos := {}; var fugas := 0; var feitas: Array = []      # guardado com o jogo
var fala := {}      # {n, t, resta}: o que alguem esta a dizer
var guardado := {}      # estado do carro do jogador enquanto conduz um emprestado
var toques := 0; var corda := 0.0; var brusco := 0.0; var dano0 := 0.0; var avariado: Rebocado; var carros_enc: Array[Node3D] = []; var destinos := {}
var perseguicao := Perseguicao.new()

func preparar(principal, trab: Trabalhos) -> void:
	p = principal; tr = trab; rng.randomize(); add_child(perseguicao); perseguicao.preparar(p, self)
	for d in DONOS: var r := _percurso_dono(d); if r.size() > 8: destinos[d.id] = r
	_preparar_modos()
	for g in Garagem.GARAGENS:
		garagens.append(tr._servico_novo("garagem", g, "Guardar e trocar de carro"))

# ------------------------------------------------------------------ lista de missoes
func _ponto(x: float, z: float, nome: String) -> Dictionary:
	var o := tr._na_rua(x, z); if o.size() and nome != "": o.nome = nome
	return o
## ponto a meio de uma rua com este nome, perto de Vila Maior
func _rua(nome: String) -> Dictionary:
	var k := 1e9; var r := {}
	for e in p.mundo.estradas:
		if e.n != nome or int(e.s) == 3 or float(e.w) < 5: continue
		var q: Array = e.p[e.p.size() / 2]; var d := Vector2(q[0] - p.mundo.info.partida[0], q[2] - p.mundo.info.partida[2]).length()
		if d < k: k = d; r = _ponto(q[0], q[2], nome)
	return r
func _local(n: String) -> Dictionary:
	var k := 1e9; var r := {}; var o: Array = p.mundo.info.partida
	for l in p.mundo.info.localidades: var d := Vector2(l.x - o[0], l.z - o[2]).length(); if l.n == n and d < k: k = d; r = _ponto(l.x, l.z, n)
	return r
func _fechar(m: Dictionary, base: float, por_km: float, vel: float) -> Dictionary:
	if m.paragens.any(func(q): return q.is_empty()): return {}
	var L := 0.0
	for i in m.paragens.size() - 1: L += Rede.comprimento(tr.rede.tracar(m.paragens[i].p, m.paragens[i + 1].p))
	if L < 1 and m.paragens.size() > 1: return {}
	m.dist = L; m.pag = int(round((base + por_km * L / 1000) / 10) * 10); m.tempo = L / vel + 25 + 12 * m.paragens.size(); return m
## as missoes de cada dia: sempre as mesmas para o mesmo dia, para poderem ser gravadas
func novo_dia(limpa := true) -> void:
	if limpa: feitas = []
	var r := RandomNumberGenerator.new(); r.seed = 104729 * tr.dia + 7; lista = []; var ms: Array = [_mario(), _encontro(), _reboque(r), _teste(r), _raro(r), _fuga(r)]
	for m in ms: if m.size() and not m.id in feitas: lista.append(m)
func _mario() -> Dictionary:
	var casa := _ponto(MARIO.x, MARIO.y, "Mário das Casas"); var m := {id = "mario", t = "mario", titulo = "Mário das Casas"}
	match etapa_mario:
		0: m.merge({titulo = "Mário das Casas: a visita", conforto = true, paragens = [casa, _rua("Avenida do Padrão"), _rua("Rua do Marzido"), _rua("Rua do Larvão"), casa], falas = ["Os clientes estão na Avenida do Padrão. Conduz com calma!", "Boa tarde! Vamos ver a primeira casa, na Rua do Marzido?", "Gostámos muito. Falta a da Rua do Larvão.", "É esta! Leva-nos ao Mário, queremos ficar com ela."]}, true); return _fechar(m, 120, 50, 9.0)
		1: m.merge({titulo = "Mário das Casas: as chaves", paragens = [casa, _local("Fagilde"), _local("Framil")], falas = ["As chaves ficaram em Fagilde e o dono está à espera em Framil. Despacha-te!", "Aqui tens as chaves. Leva-as depressa a Framil!"]}, true); return _fechar(m, 150, 60, 13.0)
		2: m.merge({titulo = "Mário das Casas: a escritura", conforto = true, paragens = [casa, _rua("Rua de Cedofeita"), _local("Gião"), casa], falas = ["Hoje é a escritura! Os compradores estão na Rua de Cedofeita.", "Estamos atrasados. Para Gião, depressa, mas sem sustos!", "Assinado! Vamos dar a notícia ao Mário."]}, true); return _fechar(m, 200, 60, 11.0)
	m.merge({titulo = "Mário das Casas: garagens", paragens = [casa], loja = true}, true); return _fechar(m, 0, 0, 1) if casa.size() else {}
func _encontro() -> Dictionary: return {id = "encontro", t = "encontro", titulo = "Encontro no Hollywood", paragens = [{p = Vector3(HOLLYWOOD.x, p.mundo.altura(HOLLYWOOD.x, HOLLYWOOD.y), HOLLYWOOD.y), nome = "Rua do Comércio, Lobão"}], dist = 0.0, pag = 2 * int(APOSTAS[-1]), tempo = 0.0, loja = true}
## carro parado na berma de uma rua larga, a uma distancia razoavel de uma oficina ou de umas bombas
func _reboque(r: RandomNumberGenerator) -> Dictionary:
	var of: Array = p.mundo.info.pontos.filter(func(q): return q.t in ["oficina", "posto"] and p.mundo.na_zona(q.x, q.z, 60)); var mor: Array = p.mundo.info.moradas
	for _k in 80:
		var a: Array = mor[r.randi() % mor.size()]
		if not p.mundo.na_zona(a[0], a[1], 100): continue
		var q := tr.rede.perto(Vector3(a[0], p.mundo.altura(a[0], a[1]), a[1]), 2)
		if q.is_empty() or q.d > 60 or float(p.mundo.estradas[q.i].w) < 5.5 or p.mundo.estradas[q.i].o or absf(q.dir.y) > .06 or _perto_de_marca(q.p, 30): continue
		var o: Dictionary = of[r.randi() % of.size()]; var of_p := _ponto(o.x, o.z, ""); if of_p.is_empty(): continue
		var cam := tr.rede.tracar(q.p, of_p.p); if cam.size() < 3: continue
		if (cam[1] - cam[0]).dot(q.dir) < 0: q.dir = -q.dir      # ja virado para a oficina, para nao ter de inverter a marcha com a corda
		var m := _fechar({id = "reboque", t = "reboque", titulo = "Reboque: carro avariado", dir = q.dir, larg = float(p.mundo.estradas[q.i].w), paragens = [_ponto(q.p.x, q.p.z, ""), _ponto(o.x, o.z, "Oficina" if o.t == "oficina" else "Bombas")], falas = ["Obrigado! Vai devagar, abaixo dos %d, senão a corda parte." % int(VEL_CORDA)]}, 130, 80, 7.0)
		if m.size() and m.dist > 900 and m.dist < 3500: return m
	return {}
func _teste(r: RandomNumberGenerator) -> Dictionary:
	var of: Array = tr.servicos.filter(func(q): return q.t == "stand").map(func(q): return q.paragens[0].p); var nomes := ["Fagilde", "Framil", "Póvoas", "Gião", "Vila Maior", "Canedinho", "Corga de Lobão"]
	var ids := Garagem.CARROS.map(func(c): return c.id).filter(func(i): return not i in ["vale", "corsa", Garagem.INICIAL]); var id: String = ids[r.randi() % ids.size()]
	for _k in 80:
		var o: Vector3 = of[r.randi() % of.size()]; var st := _ponto(o.x + r.randf_range(-70, 70), o.z + r.randf_range(-70, 70), "Stand")      # na rua do stand, sem tapar a marca dele
		if st.is_empty() or _perto_de_marca(st.p, 25): continue
		var a := _local(nomes[r.randi() % nomes.size()]); var b := _local(nomes[r.randi() % nomes.size()])
		if a.is_empty() or b.is_empty() or a.nome == b.nome: continue
		var m := _fechar({id = "teste", t = "teste", titulo = "Teste de carro: " + Garagem.ficha(id).n, carro = id, paragens = [st, a, b, st.duplicate()], falas = ["Dá uma volta com ele e devolve-mo como está. Nem um risco!", "Primeira passagem feita. Que tal a caixa?", "Agora traz-mo de volta, com juízo."]}, 160, 55, 13.0)
		if m.size() and m.dist > 2500 and m.dist < 9000: return m
	return {}
func _raro(r: RandomNumberGenerator) -> Dictionary:
	var loc: Array = p.mundo.info.localidades.filter(func(l): return p.mundo.no_mapa(l.x, l.z, 300)); var id: String = RAROS[r.randi() % RAROS.size()]
	for _k in 400:
		var a: Dictionary = loc[r.randi() % loc.size()]; var b: Dictionary = loc[r.randi() % loc.size()]
		if not p.mundo.na_zona(a.x, a.z, 100) or Vector2(a.x - b.x, a.z - b.z).length() < 2600: continue
		var o := _ponto(a.x, a.z, a.n)
		if o.is_empty() or _perto_de_marca(o.p, 30): continue
		var m := _fechar({id = "raro", t = "raro", titulo = "Carro raro: " + Garagem.ficha(id).n, carro = id, paragens = [o, _ponto(b.x, b.z, b.n)], falas = ["Tem de estar lá a horas. Cada toque sai do teu pagamento."]}, 500, 130, 14.0)
		if m.size() and m.dist < 9000: return m
	return {}
func _fuga(r: RandomNumberGenerator) -> Dictionary:
	for _k in 40:
		var l := _local(["Fagilde", "Gião", "Póvoas", "Framil", "Canedinho"][r.randi() % 5]); if l.is_empty(): continue
		var o := _ponto(l.p.x + r.randf_range(-120, 120), l.p.z + r.randf_range(-120, 120), l.nome)
		if o.size() and not _perto_de_marca(o.p, 20): return {id = "fuga", t = "fuga", titulo = "Fuga à GNR", paragens = [o], dist = 0.0, pag = 600, tempo = 0.0}
	return {}
func _perto_de_marca(q: Vector3, d: float) -> bool:
	for m in tr.lista + tr.provas + tr.servicos + lista + garagens: if m.paragens[0].p.distance_to(q) < d: return true
	return false
func texto(m: Dictionary) -> String:
	match m.t:
		"mario": return "Compra garagens para teres lugar para mais carros." if m.has("loja") else "Serviço %d de 3. No fim há uma garagem para ti." % (etapa_mario + 1)
		"encontro": return MODOS[tema()][2] + ": vê os carros, desafia um deles e aposta."
		"reboque": return "Leva o carro avariado à oficina. Acima de %d km/h a corda parte." % int(VEL_CORDA)
		"teste": return "Faz o percurso num carro que não é teu e devolve-o sem um risco."
		"raro": return "Atravessa o mapa contra o tempo. Cada toque baixa o pagamento."
	return "Dois carros da GNR atrás de ti. Despista-os para ganhares o prémio."

# ------------------------------------------------------------------ comecar
func comecar(m: Dictionary) -> void:
	if m.t == "encontro": p.abrir_conversa("encontro"); return
	if m.t == "mario": p.abrir_conversa("mario"); return
	iniciar(m)
func iniciar(m: Dictionary) -> void:
	tr.ativo = m; tr.resultado = {}; tr.etapa = 1; tr.resta = m.tempo; toques = 0; corda = 0; brusco = 0; dano0 = p.carro.dano; tr.limpar_destino()
	match m.t:
		"teste", "raro": _emprestar(m.carro)
		"reboque": _engatar(m)
		"fuga": perseguicao.comecar(2, 75.0); dizer("Rádio", "Dois carros da GNR atrás de ti. Afasta-te até te perderem de vista!"); return
	if m.has("falas"): dizer("Mário" if m.t == "mario" else "Dono" if m.t != "teste" else "Vendedor", m.falas[0])
	tr.ir_para(m.paragens[1].p, m.paragens[1].nome)
func dizer(n: String, t: String) -> void: fala = {n = n, t = t, resta = 3.0 + t.length() * .06}
func _emprestar(id: String) -> void:
	var c: Carro = p.carro; guardado = {comb = c.comb, dist = c.dist, dano = c.dano, zonas = c.zonas.duplicate()}; p.corte(); p.gar.emprestar(id); p.atualizar_carro(); c = p.carro; c.reparar(); c.comb = c.d.deposito * .8; c.freeze = p.parado(); dano0 = 0
	c.embateu.connect(_toque)
func _toque(_a: Vector3, _b: Vector3, f: float) -> void: if f > 1.2 and tr.ativo.size() and tr.ativo.t in ["raro", "teste"]: toques += 1; tr.aviso.emit("Toque no carro!")
## volta ao carro do jogador, com o combustivel e os danos que tinha
func _devolver() -> void:
	if p.gar.emprestado.is_empty(): guardado = {}; return
	var g := guardado; guardado = {}; p.corte(); p.gar.devolver(); p.atualizar_carro(); var c: Carro = p.carro; c.reparar(); c.comb = g.comb; c.dist = g.dist; c.dano = g.dano; c.zonas = g.zonas; c.freeze = p.parado()
## o que se grava do carro: sempre o do jogador
func estado_carro() -> Dictionary: var c: Carro = p.carro; return guardado if guardado.size() else {comb = c.comb, dist = c.dist, dano = c.dano, zonas = c.zonas}

# ------------------------------------------------------------------ reboque
func _engatar(m: Dictionary) -> void:
	_por_avariado(m); p.corte(); var d: Vector3 = m.dir; var q: Vector3 = avariado.global_position + d * (Rebocado.CORDA + 2.2); p.carro.repor(Vector3(q.x, p.mundo.altura(q.x, q.z) + .25, q.z), atan2(-d.x, -d.z)); avariado.engatar(p.carro)
func _por_avariado(m: Dictionary) -> void:
	if avariado: return
	var d: Vector3 = m.dir; d.y = 0; d = d.normalized(); var q: Vector3 = m.paragens[0].p + d.cross(Vector3.UP) * (m.larg * .5 - 1.1); avariado = Rebocado.new(); avariado.mundo = p.mundo; add_child(avariado); p.transito.vestir(avariado, 0); avariado.colocar(q, d); p.transito.extras = [avariado]
func _tirar_avariado() -> void:
	if avariado: avariado.queue_free(); avariado = null; p.transito.extras = []

# ------------------------------------------------------------------ encontro
func _montar_encontro() -> void:
	var c := HOLLYWOOD; var i := 0
	for d in DONOS:
		var f := Garagem.dados(d.carro); var b := StaticBody3D.new(); b.collision_layer = 2; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(1.78, 1.4, 4.25); cs.shape = bx; cs.position.y = .75; b.add_child(cs); add_child(b); Rival.vestir(b, b, load(f.modelo), Garagem.CORES[d.cor][1], f)
		# meia-lua virada para quem chega: os carros ficam atras da marca
		var a := deg_to_rad(-48.0 + 32.0 * i); var q := c + Vector2(-cos(a), sin(a)) * 13.0; b.global_transform = Transform3D(Basis.looking_at(Vector3(c.x - q.x, 0, c.y - q.y).normalized(), Vector3.UP), Vector3(q.x, p.mundo.altura(q.x, q.y), q.y)); b.reset_physics_interpolation(); carros_enc.append(b); i += 1
	for k in [1, 3]: var l := OmniLight3D.new(); l.position.y = .25; l.omni_range = 3.2; l.light_energy = 2.2; l.light_color = Color(.2, .5, 1) if k == 1 else Color(.8, .2, 1); carros_enc[k].add_child(l)
func _tirar_encontro() -> void:
	for b in carros_enc: b.queue_free()
	carros_enc.clear()
func _percurso_dono(d: Dictionary) -> PackedVector3Array:
	var loc := {Hollywood = {x = -1268.0, z = 2815.0}}
	for n in d.destino.slice(1): var o := _local(n); if o.size(): loc[n] = {x = o.p.x, z = o.p.z}
	return tr.prova._ligar(d.destino, loc)
func pericia(d: Dictionary) -> float: return d.pericia + .02 * mini(int(vencidos.get(d.id, 0)), 3)
func tema() -> int: return (tr.dia - int(p.hora < 12)) % MODOS.size()      # a noite e a mesma depois da meia-noite
var reta := {}; var curvas := PackedVector3Array()
## a reta da Rua do Comercio e o troco com mais curvas a sair do Hollywood
func _preparar_modos() -> void:
	reta = tr.eventos.prova("ar-lobao"); var melhor := 0.0
	for r in destinos.values():
		var q := CarroIA.medir(r, 6.4, PackedFloat32Array([45.0]), 5.5); var x := 0.0
		while x + 560 < q.acum[-1] and x < 1300:
			var n := 0.0; var y := 0.0
			for k in range(q.acum.bsearch(x), q.acum.bsearch(x + 560)): n += 1; y += float(q.vel[k] > 8.5 and q.vel[k] < 20)
			if y / n > melhor: melhor = y / n; curvas = Provas._cortar(r, x, x + 560)
			x += 40
func pode(modo: String, d: Dictionary) -> bool: return destinos.has(d.id) if modo == "desafio" else reta.size() > 0 if modo == "arranque" else curvas.size() > 8
func desafiar(d: Dictionary, aposta: int, modo := "desafio") -> bool:
	if aposta > tr.dinheiro or not pode(modo, d): return false
	var bonus := aposta / 2 if modo == MODOS[tema()][0] else 0
	if modo != "desafio":
		var r: PackedVector3Array = reta.percurso if modo == "arranque" else curvas; var pe := pericia(d); tr.dinheiro -= aposta; tr.resultado = {}
		tr.ativo = {id = "%s-%s" % [modo, d.id], t = "desafio", modo = modo, titulo = "%s: %s" % ["Arranque" if modo == "arranque" else "Drift", d.n], paragens = [{p = r[0], nome = "Hollywood"}, {p = r[-1], nome = "Meta"}], percurso = r, dist = float(reta.dist) if modo == "arranque" else Rede.comprimento(r), pag = aposta, bonus = bonus, rivais = int(modo == "arranque"), pericia = pe, via = "Lobão", dono = d}
		if modo == "arranque": tr.ativo.merge({grau = DONOS.find(d) if DONOS.find(d) < 3 else 2, ritmo = minf(pe + .02, .99)})
		else: tr.ativo.meta = roundi(tr.ativo.dist * remap(pe, .84, 1.03, 1.6, 5.2) * {frente = .45, integral = .8, tras = 1.0}[p.carro.d.traccao] / 10) * 10
		tr.prova.comecar(tr.ativo); return true
	var r: PackedVector3Array = destinos[d.id]; tr.dinheiro -= aposta; tr.resultado = {}
	tr.ativo = {id = "desafio-" + d.id, t = "desafio", titulo = "Desafio: " + d.n, paragens = [{p = r[0], nome = "Hollywood"}, {p = r[-1], nome = d.destino[-1]}], percurso = r, dist = Rede.comprimento(r), pag = aposta, rivais = 1, pericia = pericia(d), via = " › ".join(PackedStringArray(d.destino)), dono = d, bonus = bonus}; tr.prova.comecar(tr.ativo); return true
## a final: abre depois de se ganhar a cada um dos quatro, em qualquer modo
func rei_aberto() -> bool: return DONOS.all(func(d): return int(vencidos.get(d.id, 0)) > 0)
func desafiar_rei() -> bool:
	if not rei_aberto() or tr.dinheiro < REI_ENTRADA or not destinos.has("nelo"): return false
	var r: PackedVector3Array = destinos.nelo; tr.dinheiro -= REI_ENTRADA; tr.resultado = {}
	tr.ativo = {id = "desafio-rei", t = "desafio", titulo = "Rei do Hollywood", paragens = [{p = r[0], nome = "Hollywood"}, {p = r[-1], nome = "Meta"}], percurso = r, dist = Rede.comprimento(r), pag = REI_ENTRADA, bonus = REI_PREMIO - REI_ENTRADA * 2, rivais = DONOS.size(), pericia = .93 + .015 * mini(int(vencidos.get("rei", 0)), 3), via = "Lobão", dono = REI, donos = DONOS}; tr.prova.comecar(tr.ativo); return true
func fim_desafio(m: Dictionary, pos: int, texto_: String, t: float) -> void:
	var g := pos == 1; var x := 60 if g else 10; var linhas := [["Tempo", Trabalhos.tempo(t)], ["Aposta", Trabalhos.eur(m.pag)], ["Reputação", "+%d" % x]]; if g: tr.vitorias += 1; vencidos[m.dono.id] = int(vencidos.get(m.dono.id, 0)) + 1
	var b := int(m.get("bonus", 0)) if g else 0; var rei: bool = m.dono.id == "rei"; if m.has("modo") and pos > 0: linhas[0] = ["Resultado", texto_]
	if b > 0: linhas.insert(2, ["Prémio da final" if rei else MODOS[tema()][2], "+" + Trabalhos.eur(b)])
	linhas.append_array(tr._ganhar(2 * m.pag + b if g else 0, x, texto_)); tr.resultado = {titulo = ("És o Rei do Hollywood" if rei else "Ganhaste a aposta") if g else "Perdeste a aposta" if pos > 0 else texto_, linhas = linhas, total = m.pag + b if g else -m.pag}
	if rei: dizer("Nelo", "Ganhaste aos quatro. A partir de hoje, quem manda aqui és tu." if g else "Quatro contra um não é para todos.")
	else: dizer(m.dono.n, "Está bem, hoje foste melhor. Quero a desforra!" if g else "Volta quando quiseres. E traz mais dinheiro!")
	linhas = []; tr._limpar(); p.gravar()

# ------------------------------------------------------------------ decorrer
func passo(dt: float) -> void:
	if fala.size(): fala.resta -= dt; if fala.resta < 0: fala = {}
	perseguicao.passo(dt); _cenario()
	if tr.ativo.is_empty() or not tr.ativo.t in TIPOS or tr.ativo.t == "fuga": return
	var m := tr.ativo; tr.resta -= dt; var c: Carro = p.carro
	if m.has("conforto") and c.acel_g.length() > .75: brusco += dt
	if m.t == "reboque":
		avariado.passo(dt)
		corda = corda + dt if absf(c.vel) * 3.6 > VEL_CORDA else maxf(0, corda - dt * .5)
		if corda > CORDA_AGUENTA: _falhar("A corda partiu", "Ias depressa demais com um carro atrás."); return
	if m.t == "teste" and c.dano > .15: _falhar("Carro estragado", "O vendedor viu os danos e ficou com o carro.", int(round(c.dano * 1500))); return
	if tr.resta < -m.tempo: _falhar("Demoraste demais", "Já não estavam à espera."); return
	if m.paragens[tr.etapa].p.distance_to(c.global_position) < 9 and absf(c.vel) < 1:
		tr.etapa += 1
		if tr.etapa < m.paragens.size(): tr.ir_para(m.paragens[tr.etapa].p, m.paragens[tr.etapa].nome); p.som.toque("passagem"); dizer("Mário das Casas" if m.t == "mario" and tr.etapa == 1 else "Clientes" if m.t == "mario" else "Vendedor", m.falas[tr.etapa - 1])
		else: _concluir()
## poe e tira os carros parados (avariado e encontro) conforme a distancia; os modelos sao lidos do disco antes, sem prender o jogo
var _t_cen := 0.0; var _pedidos := {}
func _cenario() -> void:
	_t_cen -= get_physics_process_delta_time(); if _t_cen > 0: return
	_t_cen = .4; var o: Vector3 = p.carro.global_position; var d := Vector2(o.x, o.z).distance_to(HOLLYWOOD); var ver: bool = tr.de_noite() and d < 330 and (tr.ativo.is_empty() or tr.ativo.t in ["encontro", "desafio"])
	if ver and carros_enc.is_empty():
		if d < 60 or DONOS.all(func(q): return _lido(Garagem.ficha(q.carro).pasta)): _montar_encontro()
	elif not ver and carros_enc.size() and (d > 380 or not tr.de_noite() and d > 90): _tirar_encontro()
	for m in lista:
		var k: float = m.paragens[0].p.distance_to(o)
		if m.t == "reboque" and (tr.ativo.is_empty() or tr.ativo.id != m.id):
			if k < 260 and tr.de_dia(): _por_avariado(m)
			elif k > 320 or not tr.de_dia(): _tirar_avariado()
		elif m.has("carro") and k < 200: _lido(Garagem.ficha(m.carro).pasta)
func _lido(pasta: String) -> bool:
	var f := pasta + "/" + String(JSON.parse_string(FileAccess.get_file_as_string(pasta + "/dados.json")).modelo) if not _pedidos.has(pasta) else String(_pedidos[pasta])
	if not _pedidos.has(pasta): _pedidos[pasta] = f; ResourceLoader.load_threaded_request(f)
	return ResourceLoader.load_threaded_get_status(f) != ResourceLoader.THREAD_LOAD_IN_PROGRESS

# ------------------------------------------------------------------ fim
func _concluir() -> void:
	var m := tr.ativo; var pag: int = m.pag; var linhas := [["Pagamento", Trabalhos.eur(pag)]]; var c: Carro = p.carro; var desc := 0
	if tr.resta < 0: var a := int(pag * minf(.6, -tr.resta / m.tempo)); desc += a; linhas.append(["Atraso", Trabalhos.eur(-a)])
	if m.t == "raro": var a := int(pag * minf(.9, toques * TOQUE)); desc += a; linhas.append(["%d toques" % toques if toques != 1 else "1 toque", Trabalhos.eur(-a)])
	elif m.t == "teste" and toques: var a := int(pag * minf(.8, toques * .25)); desc += a; linhas.append(["Riscos", Trabalhos.eur(-a)])
	elif m.t in ["mario", "reboque"]: var a := mini(int(round(maxf(0, c.dano - dano0) * 600)), pag / 2); desc += a; linhas.append(["Danos", Trabalhos.eur(-a)])
	if m.has("conforto"): var b := int(pag * .3) - int(brusco * 15); if b > 0 and tr.resta > 0: desc -= b; linhas.append(["Gorjeta", Trabalhos.eur(b)])
	var tot := maxi(0, pag - desc); var x := 35 + int(m.dist / 90); tr.feitos += 1; linhas.append(["Reputação", "+%d" % x]); var nome: String = m.titulo.get_slice(":", 0)
	if m.t == "mario":
		etapa_mario += 1
		if etapa_mario == 3: p.gar.garagens.append("vm"); linhas.append(["Garagem em Vila Maior", "é tua"]); dizer("Mário das Casas", "Trabalhas bem! Esta garagem em Vila Maior é tua. Quando quiseres outra, passa por cá.")
		else: dizer("Mário das Casas", ["", "Ficaram com a casa! Tenho mais um serviço para ti, quando quiseres.", "Salvaste-me o dia. Falta só um serviço."][etapa_mario])
	else: feitas.append(m.id)
	linhas.append_array(tr._ganhar(tot, x, nome)); tr.resultado = {titulo = nome + ": feito", linhas = linhas, total = tot}; tr._limpar(); novo_dia(false); p.gravar()
## a missao fica no mapa para se tentar outra vez
func _falhar(t: String, porque: String, custo := 0) -> void:
	custo = mini(custo, tr.dinheiro); tr.dinheiro -= custo; tr.resultado = {titulo = t, linhas = [[porque, ""]], total = -custo}; tr._limpar(); p.gravar()
## chamado pela perseguicao. Pode acontecer durante uma corrida, em passeio ou na missao de fuga.
func fim_fuga(escapou: bool, tempo: float) -> void:
	var missao: bool = tr.ativo.size() and tr.ativo.t == "fuga"
	if escapou:
		fugas += 1; var x := 40; var e: int = (int(tr.ativo.pag) if missao else 150)
		if tr.fase != "": tr._ganhar(e, x, "Despistaste a GNR"); tr.aviso.emit("Despistaste a GNR"); return
		var l := tr._ganhar(e, x, "Despistaste a GNR"); tr.resultado = {titulo = "Despistaste a GNR", linhas = [["Tempo", Trabalhos.tempo(tempo)], ["Reputação", "+%d" % x]] + l, total = e}
		if missao: feitas.append(tr.ativo.id); tr._limpar(); novo_dia(false)
	else:
		var multa := mini(clampi(int(tr.dinheiro * .08), 60, 800), tr.dinheiro); tr.dinheiro -= multa
		if tr.ativo.size() and tr.ativo.t == "desafio": multa += int(tr.ativo.pag)
		tr.resultado = {titulo = "Apanhado pela GNR", linhas = [["Multa" if tr.ativo.get("t") != "desafio" else "Multa e aposta", Trabalhos.eur(-multa)]], total = -multa}; tr._limpar()
	p.gravar()
func limpar() -> void: _devolver(); _tirar_avariado()
## a caminho do carregamento ou do menu inicial
func arrumar() -> void: perseguicao.parar(); fala = {}; _tirar_encontro()

# ------------------------------------------------------------------ gravacao
func guardar() -> Dictionary: return {mario = etapa_mario, vencidos = vencidos, fugas = fugas, feitas = feitas}
func ler(j: Dictionary) -> void:
	etapa_mario = clampi(int(j.get("mario", 0)), 0, 3); vencidos = j.get("vencidos", {}); fugas = int(j.get("fugas", 0)); feitas = j.get("feitas", []); novo_dia(false)
