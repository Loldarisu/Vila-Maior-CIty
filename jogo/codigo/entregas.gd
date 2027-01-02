class_name Entregas extends Node3D
## Missoes de dealer, pedidas pelo telemovel: ir buscar a encomenda a um ponto escondido e leva-la aos clientes, com o risco de a GNR aparecer.
## E tudo ficcao: pessoas, alcunhas e pontos sao inventados, e os clientes esperam longe de casas e de negocios reais. O dinheiro, o GPS e a missao em curso (tr.ativo) continuam no Trabalhos.
const DEALER := "Corvo"
## sitios na rede de ruas do GPS e a mais de 150 m de moradas, negocios e estradas principais
const PONTOS := [
	{p = Vector2(-2655.5, 73.8), nome = "Rua do Tojal", pista = "na Rua do Tojal, para poente"},
	{p = Vector2(-1576.7, -727.7), nome = "Rua do Lobel", pista = "ao fundo da Rua do Lobel"},
	{p = Vector2(-1855.8, 1216.6), nome = "Rua das Fontainhas", pista = "na Rua das Fontainhas, lá em cima"},
	{p = Vector2(-536.7, -235.5), nome = "Rua da Toqueira", pista = "na Rua da Toqueira, no meio do mato"}]
## risco: probabilidade de a GNR aparecer; conf: confianca que o Corvo exige; km: euros por quilometro
const MISSOES := [
	{id = "rapida", n = "Entrega rápida", clientes = 1, longe = 1300, conf = 0, risco = .25, base = 90, km = 70.0, carros = 1, txt = "Um cliente só, aqui perto. Bom para começar."},
	{id = "ronda", n = "Ronda pelas aldeias", clientes = 3, conf = 1, risco = .45, base = 210, km = 75.0, carros = 1, txt = "Três clientes seguidos. Ninguém gosta de esperar."},
	{id = "quente", n = "Encomenda quente", clientes = 1, conf = 2, risco = 1.0, base = 320, km = 130.0, carros = 2, txt = "A GNR anda de olho nesta. Vão aparecer, de certeza."},
	{id = "volta", n = "Volta grande", clientes = 4, conf = 4, risco = .65, base = 380, km = 85.0, carros = 2, txt = "Quatro clientes de uma ponta à outra. Só para quem é de confiança."}]
const ALCUNHAS := ["Faísca", "Tainha", "Boina", "Mocho", "Pirata", "Nórdico", "Cenoura", "Grilo", "Sete Vidas", "Bigodes"]
const FALAS := ["Chegaste. Já não era sem tempo.", "Está certo. Não me viste aqui.", "Impecável. Diz ao Corvo que está pago.", "Rápido e calado, como eu gosto."]
const MAX_CONF := 6; const ESPERA := 60.0; const BONUS_FUGA := .25; const NOITE := 1.3; const PERTO := 9.0      # segundos de atraso que um cliente aguenta; premio por despistar a GNR
var p; var tr: Trabalhos; var confianca := 0; var feitas: Array = []; var ofertas: Array = []; var a_gerar := false; var bonus := 0; var forcar := -1      # forcar: 0 nunca ha GNR, 1 ha sempre (testes)
var _vez := 0; var _t_perna := 0.0; var _perna := 0.0; var _t_cen := 0.0; var _cenas := {}; var _cliente_no: Node3D; var _cliente_e := -1; var _t_volta := -1.0

func preparar(principal, trab: Trabalhos) -> void: p = principal; tr = trab
func em_curso() -> bool: return tr.ativo.get("t", "") == "dealer"
func tem_carga() -> bool: return em_curso() and tr.etapa > 0
static func missao(id: String) -> Dictionary:
	for m in MISSOES: if m.id == id: return m
	return {}
static func risco_txt(r: float) -> String: return "baixo" if r < .3 else "médio" if r < .5 else "alto" if r < 1 else "GNR certa"
static func risco_cor(r: float) -> Color: return Color(.45, .90, .55) if r < .3 else Color(1, .80, .30) if r < .5 else Color(1, .52, .26) if r < 1 else Color(1, .33, .30)

# ------------------------------------------------------------------ ofertas do dia
func novo_dia() -> void: feitas = []; ofertas = []; _vez += 1; a_gerar = false
## as ofertas sao sempre as mesmas para o mesmo dia. Faz-se um pouco em cada imagem, para o telemovel abrir sem prender o jogo
func pedir_ofertas() -> void:
	if a_gerar or ofertas.size(): return
	a_gerar = true; _vez += 1; var v := _vez; var l := []; var dia: int = tr.dia
	for k in MISSOES.size():
		var r := RandomNumberGenerator.new(); r.seed = 15485863 * dia + 31 * k + 5; var m := await _gerar(MISSOES[k], r)
		if v != _vez: return      # mudou o dia ou o jogo entretanto
		if m.size(): l.append(m)
	ofertas = l; a_gerar = false
func livres() -> Array: return ofertas.filter(func(m): return not m.id in feitas)
func _gerar(q: Dictionary, r: RandomNumberGenerator) -> Dictionary:
	for _t in 6:
		var pt: Dictionary = PONTOS[r.randi() % PONTOS.size()]; var o := _na_estrada(Vector3(pt.p.x, p.mundo.altura(pt.p.x, pt.p.y), pt.p.y)); if o.is_empty(): continue
		o.nome = "Recolha: " + pt.nome; o.pista = pt.pista; var par: Array = [o]; var dist := 0.0; var nomes := ALCUNHAS.duplicate()
		for i in int(q.clientes):
			await get_tree().process_frame
			var c := await _cliente(par, r, q.get("longe", 2200)); if c.is_empty(): break
			var n: String = nomes.pop_at(r.randi() % nomes.size()); c.nome = "%s, %s" % [n, c.rua]; c.quem = n; dist += c.dist; par.append(c)
		if par.size() != int(q.clientes) + 1: continue
		return {id = "dealer-%d-%s" % [tr.dia, q.id], t = "dealer", tipo = q.id, titulo = q.n, paragens = par, dist = dist, pag = int(round((q.base + q.km * dist / 1000.0) / 10) * 10), tempo = roundf(dist / 10.0 + 45 + 15 * int(q.clientes)), risco = q.risco}
	return {}
func _na_estrada(q: Vector3) -> Dictionary:
	var e := tr.rede.perto(q, 2)
	return {} if e.is_empty() or e.d > 60 else {p = e.p, dir = e.dir, larg = float(p.mundo.estradas[e.i].w), rua = String(p.mundo.estradas[e.i].n)}
## um ponto numa rua com nome, longe de moradas e de negocios, a uma distancia boa do anterior
func _cliente(par: Array, r: RandomNumberGenerator, longe: float) -> Dictionary:
	var de: Vector3 = par[-1].p; var es: Array = p.mundo.estradas; var contas := 0
	for k in 1500:
		if k % 150 == 149: await get_tree().process_frame
		var e: Dictionary = es[r.randi() % es.size()]; var q := _v(e.p[r.randi() % e.p.size()]); var d := Vector2(q.x - de.x, q.z - de.z).length()
		if d < 400 or d > longe or int(e.l) != 0 or String(e.n) == "" or not e.c in ["residential", "unclassified", "tertiary"] or not p.mundo.na_zona(q.x, q.z, 60) or par.any(func(u): return u.p.distance_to(q) < 250) or not _isolado(q): continue
		var o := _na_estrada(q); if o.is_empty() or o.p.distance_to(q) > 6: continue
		if contas == 8: return {}
		contas += 1; var L := Rede.comprimento(tr.rede.tracar(de, o.p)); await get_tree().process_frame
		if L < 400 or L > longe * 2: continue
		o.rua = String(e.n); o.dist = L; return o
	return {}
func _v(a: Array) -> Vector3: return Vector3(a[0], a[1], a[2])
func _isolado(q: Vector3) -> bool:
	for m in p.mundo.info.moradas: if absf(m[0] - q.x) < 35 and absf(m[1] - q.z) < 35: return false
	for l in p.mundo.info.pontos: if absf(l.x - q.x) < 60 and absf(l.z - q.z) < 60: return false
	return true

# ------------------------------------------------------------------ comecar e acabar
## porque nao se pode aceitar agora; vazio quer dizer que se pode
func impede(m: Dictionary) -> String:
	if tr.ativo.size() or tr.fase != "": return "Acaba primeiro o que estás a fazer"
	if tr.missoes.perseguicao.ativa(): return "Com a GNR atrás não"
	var q := missao(m.tipo).conf as int; return "O %s ainda não confia em ti" % DEALER if confianca < q else ""
func paga(m: Dictionary) -> int: return int(round(m.pag * (NOITE if tr.de_noite() else 1.0)))
func aceitar(m: Dictionary) -> bool:
	if impede(m) != "": return false
	m = m.duplicate(true); m.pag = paga(m); _por(m, 0); var o: Dictionary = m.paragens[0]; tr.resultado = {}
	tr.missoes.dizer(DEALER, "Vai buscar a encomenda %s. O tempo só conta depois de a teres." % o.pista); return true
func _por(m: Dictionary, etapa: int) -> void:
	tr.ativo = m; tr.etapa = etapa; tr.resta = m.tempo; bonus = 0; _t_volta = -1; tr.ir_para(m.paragens[etapa].p, m.paragens[etapa].nome); _nova_perna()
func _nova_perna() -> void: _t_perna = 0; _perna = maxf(tr.dist_rota(), 1)
func limpar() -> void: bonus = 0; _t_volta = -1; _tirar_cliente()
func desistiu() -> void:
	if tem_carga(): _conf(-1); tr.missoes.dizer(DEALER, "Deixa a encomenda onde a foste buscar. Assim não contas comigo tão cedo.")
	else: tr.missoes.dizer(DEALER, "Está bem. Fica para outro dia.")
func _conf(d: int) -> void: confianca = clampi(confianca + d, 0, MAX_CONF)
func _falhou(t: String, porque: String, valor := "", total := 0) -> void: _conf(-1); feitas.append(tr.ativo.id); tr.resultado = {titulo = t, linhas = [[porque, valor], ["Confiança do " + DEALER, "%d de %d" % [confianca, MAX_CONF]]], total = total}; tr._limpar(); p.gravar()

func passo(dt: float) -> void:
	_cenario(dt)
	if not em_curso(): return
	var m: Dictionary = tr.ativo; var c: Carro = p.carro; var g: Perseguicao = tr.missoes.perseguicao; _por_cliente(m)
	if g.ativa(): return      # com a GNR atras o tempo para, e ninguem recebe a encomenda
	if tr.etapa > 0: tr.resta -= dt; _t_perna += dt; _gnr(m, dt)
	if tr.resta < -ESPERA: _falhou("O cliente foi-se embora", "Demoraste demais"); return
	if g.ativa() or m.paragens[tr.etapa].p.distance_to(c.global_position) >= PERTO or absf(c.vel) >= 1: return
	tr.etapa += 1; p.som.toque("passagem")
	if tr.etapa == 1: _sortear(m); tr.missoes.dizer(DEALER, "Já tens a encomenda. Leva-a a %s e não dês nas vistas." % m.paragens[1].quem)
	elif tr.etapa < m.paragens.size(): tr.missoes.dizer(m.paragens[tr.etapa - 1].quem, FALAS[tr.etapa % FALAS.size()])
	if tr.etapa < m.paragens.size(): tr.ir_para(m.paragens[tr.etapa].p, m.paragens[tr.etapa].nome); _nova_perna(); return
	_concluir(m)
func _concluir(m: Dictionary) -> void:
	var pag: int = m.pag; var linhas := [["Pagamento", Trabalhos.eur(pag)]]; var atraso := int(pag * .6 * clampf(-tr.resta / ESPERA, 0, 1)); var x := 25 + int(m.dist / 100) + (25 if bonus > 0 else 0)
	if atraso > 0: linhas.append(["Atraso", Trabalhos.eur(-atraso)])
	if bonus > 0: linhas.append(["Despistaste a GNR", "+" + Trabalhos.eur(bonus)])
	_conf(1); feitas.append(m.id); tr.feitos += 1; linhas.append_array([["Reputação", "+%d" % x], ["Confiança do " + DEALER, "%d de %d" % [confianca, MAX_CONF]]]); var tot := pag - atraso + bonus
	for q in MISSOES: if q.conf == confianca and q.conf > 0: tr.tele.avisar(DEALER, "Trabalhas bem. Já te posso dar: %s." % q.n, {app = "dealer"})
	linhas.append_array(tr._ganhar(tot, x, m.titulo)); tr.resultado = {titulo = m.titulo + ": feito", linhas = linhas, total = tot}; tr._limpar(); p.gravar()

# ------------------------------------------------------------------ GNR
## decide-se quando se recebe a encomenda, e fica guardado: gravar e voltar a carregar nao muda a sorte
func _sortear(m: Dictionary) -> void:
	var vem := randf() < float(m.risco); if forcar >= 0: vem = forcar == 1
	m.gnr = 0 if not vem else 1 if m.tipo == "quente" else randi_range(1, m.paragens.size() - 1); m.gnr_em = randf_range(.2, .5)
func _gnr(m: Dictionary, dt: float) -> void:
	if _t_volta > 0: _t_volta -= dt; if _t_volta <= 0: m.gnr = tr.etapa; m.gnr_em = 0.0      # jogo carregado a meio de uma fuga
	if int(m.get("gnr", 0)) != tr.etapa or absf(p.carro.vel) < 5: return
	if 1.0 - tr.dist_rota() / _perna < float(m.gnr_em) and _t_perna < 60: return
	tr.missoes.perseguicao.comecar(int(missao(m.tipo).carros), 95.0)
	if tr.missoes.perseguicao.ativa(): m.gnr = 0; tr.missoes.dizer(DEALER, "A GNR! Despista-os antes de ires ter com o cliente. Se parares, perdes tudo.")
	else: _t_perna = 0; m.gnr_em = 1.0      # nao havia rua para nascerem: tenta daqui a um minuto
## chamado por missoes.fim_fuga, no fim de uma perseguicao com a entrega em curso
func fim_fuga(escapou: bool) -> void:
	if escapou: tr.missoes.fugas += 1; bonus = int(round(tr.ativo.pag * BONUS_FUGA / 10) * 10); tr.missoes.dizer(DEALER, "Boa! Despistaste-os. Segue para o cliente."); tr.aviso.emit("Despistaste a GNR"); _nova_perna(); return
	var multa := mini(clampi(int(tr.dinheiro * .08), 60, 800), tr.dinheiro); tr.dinheiro -= multa
	_falhou("Apanhado pela GNR", "Multa" + (" e encomenda apreendida" if tem_carga() else ""), Trabalhos.eur(-multa), -multa)

# ------------------------------------------------------------------ o que se ve na rua
static func _mat(k: String) -> StandardMaterial3D:
	if not _mats.has(k):
		var m := StandardMaterial3D.new(); m.roughness = .85; m.albedo_color = {ganga = Color(.10, .13, .20), sola = Color(.05, .05, .055), capuz = Color(.13, .14, .16), sombra = Color(.012, .012, .015), madeira = Color(.30, .20, .11), luz = Color(.2, 1, .45)}[k]; _mats[k] = m
		if k == "luz": m.emission_enabled = true; m.emission = m.albedo_color; m.emission_energy_multiplier = 3
	return _mats[k]
static var _mats := {}
static func _peca(pai: Node3D, malha: Mesh, q: Vector3, k: String, escala := Vector3.ONE) -> MeshInstance3D: var i := MeshInstance3D.new(); i.mesh = malha; i.position = q; i.scale = escala; i.material_override = _mat(k); pai.add_child(i); return i
static func _membro(pai: Node3D, a: Vector3, b: Vector3, r: float, k: String) -> void:
	var c := CapsuleMesh.new(); c.radius = r; c.height = a.distance_to(b) + r * 2; c.radial_segments = 12; c.rings = 3; var i := _peca(pai, c, (a + b) * .5, k); var y := (b - a).normalized(); var x := y.cross(Vector3.BACK).normalized(); i.basis = Basis(x, y, x.cross(y))
## pessoa de capuz e maos nos bolsos, sem cara, com 1,8 m
static func _figura(pai: Node3D, q: Vector3) -> void:
	var no := Node3D.new(); no.position = q; pai.add_child(no); var t := CapsuleMesh.new(); t.radius = .215; t.height = .78; t.radial_segments = 16; t.rings = 4; _peca(no, t, Vector3(0, 1.17, 0), "capuz", Vector3(1, 1, .72)); var c := SphereMesh.new(); c.radius = .15; c.height = .36; c.radial_segments = 16; c.rings = 8
	_peca(no, c, Vector3(0, 1.64, 0), "capuz"); _peca(no, c, Vector3(0, 1.63, .055), "sombra", Vector3(.68, .68, .72)); _peca(no, c, Vector3(0, 1.49, -.03), "capuz", Vector3(1.2, .5, 1.0))
	for x in [-1.0, 1.0]:
		_membro(no, Vector3(x * .10, .82, 0), Vector3(x * .13, .10, 0), .085, "ganga"); _peca(no, c, Vector3(x * .13, .05, .05), "sola", Vector3(.62, .32, 1.05))
		_membro(no, Vector3(x * .25, 1.38, 0), Vector3(x * .33, 1.10, -.02), .066, "capuz"); _membro(no, Vector3(x * .33, 1.10, -.02), Vector3(x * .17, .93, .14), .06, "capuz")
## deita a carrinha com a inclinacao do chao, para as rodas ficarem todas pousadas
func _assentar(b: Node3D) -> void:
	var c := b.global_position; var z := b.global_basis.z; var x := b.global_basis.x; var h := func(d: Vector3) -> Vector3: var q := c + d; return Vector3(q.x, p.mundo.altura(q.x, q.z), q.z)
	var fr: Vector3 = h.call(z * 1.7); var tr: Vector3 = h.call(z * -1.7); var d: Vector3 = h.call(x * .8); var e: Vector3 = h.call(x * -.8); var nz := (fr - tr).normalized(); var ny := nz.cross(d - e).normalized(); b.global_transform = Transform3D(Basis(ny.cross(nz), ny, nz), (fr + tr + d + e) * .25)
## carrinha parada, alguem ao lado e uma lanterna verde, na berma e virados para a estrada. As arvores saem dali em locais.zonas_livres
func _montar(o: Dictionary) -> Node3D:
	var no := Node3D.new(); add_child(no); _virar(no, o, 2.4); var b := StaticBody3D.new(); b.collision_layer = 2; b.collision_mask = 0; b.position = Vector3(-2.6, 0, -.4); b.rotation.y = PI / 2; no.add_child(b); var cs := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = Vector3(1.9, 1.8, 4.9); cs.shape = f; cs.position.y = 1.0; b.add_child(cs)
	p.transito.vestir(b, 3); Frota.pintar(b, Color(.30, .34, .29, 0)); _assentar(b)
	_figura(no, Vector3(1.0, 0, .3)); _peca(no, Perseguicao.malha_caixa(), Vector3(1.75, .2, .1), "madeira", Vector3(.55, .40, .40)); _peca(no, Perseguicao.malha_caixa(), Vector3(1.75, .49, .1), "luz", Vector3(.10, .18, .10))
	var l := OmniLight3D.new(); l.position = Vector3(1.75, .85, .35); l.light_color = Color(.3, 1, .5); l.light_energy = .7; l.omni_range = 7; no.add_child(l); return no
func _virar(no: Node3D, o: Dictionary, fora: float) -> void:
	var u := Vector3(o.dir.x, 0, o.dir.z).normalized().cross(Vector3.UP); var q := Vector3.ZERO; var melhor := 1e9
	for s in [1.0, -1.0]:      # a berma mais plana dos dois lados
		var a: Vector3 = o.p + u * s * (o.larg * .5 + fora); a.y = p.mundo.altura(a.x, a.z); var d := absf(a.y - o.p.y); if d < melhor - .05: melhor = d; q = a
	no.global_position = q; no.rotation.y = atan2(o.p.x - q.x, o.p.z - q.z)
func _cenario(dt: float) -> void:
	_t_cen -= dt; if _t_cen > 0: return
	_t_cen = .5; var c: Vector3 = p.carro.global_position
	for i in PONTOS.size():
		var d: float = PONTOS[i].p.distance_to(Vector2(c.x, c.z))
		if d < 280 and not _cenas.has(i): var o := _na_estrada(Vector3(PONTOS[i].p.x, p.mundo.altura(PONTOS[i].p.x, PONTOS[i].p.y), PONTOS[i].p.y)); if o.size(): _cenas[i] = _montar(o)
		elif d > 340 and _cenas.has(i): _cenas[i].queue_free(); _cenas.erase(i)
func _por_cliente(m: Dictionary) -> void:
	if _cliente_e == tr.etapa: return
	_tirar_cliente(); _cliente_e = tr.etapa; if tr.etapa > 0: _cliente_no = Node3D.new(); add_child(_cliente_no); _virar(_cliente_no, m.paragens[tr.etapa], .8); _figura(_cliente_no, Vector3.ZERO)
func _tirar_cliente() -> void:
	if _cliente_no: _cliente_no.queue_free(); _cliente_no = null
	_cliente_e = -1

# ------------------------------------------------------------------ gravacao
## a entrega em curso tambem se grava: ao carregar, continua na mesma paragem e com o mesmo tempo
func guardar() -> Dictionary:
	var r := {confianca = confianca, feitas = feitas}
	if em_curso():
		var m: Dictionary = tr.ativo.duplicate(true); for q in m.paragens: for k in ["p", "dir"]: q[k] = [q[k].x, q[k].y, q[k].z]
		r.ativa = m; r.etapa = tr.etapa; r.resta = tr.resta; r.bonus = bonus; r.fuga = tr.missoes.perseguicao.ativa()
	return r
func ler(j: Dictionary) -> void:
	novo_dia(); confianca = clampi(int(j.get("confianca", 0)), 0, MAX_CONF); feitas = j.get("feitas", []); var m: Dictionary = j.get("ativa", {})
	if m.is_empty() or missao(String(m.get("tipo", ""))).is_empty() or m.get("paragens", []).size() < 2: return
	m = m.duplicate(true); for q in m.paragens: for k in ["p", "dir"]: q[k] = _v(q[k])
	m.pag = int(m.pag); _por(m, clampi(int(j.get("etapa", 0)), 0, m.paragens.size() - 1)); tr.resta = float(j.get("resta", m.tempo)); bonus = int(j.get("bonus", 0)); if j.get("fuga", false) and tr.etapa > 0: _t_volta = 6.0      # quem gravou com a GNR atras volta a te-la
