class_name Trabalhos extends Node3D
## Trabalhos, provas, servicos, dinheiro e GPS. O mapa e o minimapa leem daqui as marcas e o percurso; as regras das provas estao em provas.gd.
signal aviso(t: String); signal passagem(n: int, t: float); signal premio(euros: int, xp: int, texto: String)
const DIA := Vector2(7, 20); const NOITE := Vector2(21, 5)
const LITRO := 1.75; const REPARAR := 1800.0; const REBOQUE := 40; const REBOQUE_KM := 10.0; const FIADO := 10.0; const LITROS_KM := 1.0      # euros por chamada e por km; litros que se metem mesmo sem dinheiro
var p; var rede := Rede.new(); var dia := 1; var dinheiro := 500; var medalhas := {}; var feitos := 0; var vitorias := 0; var recordes := {}
var lista: Array = []; var servicos: Array = []; var ativo := {}; var etapa := 0; var resta := 0.0; var destino := Vector3.INF; var destino_nome := ""; var rota := PackedVector3Array(); var t_rota := 0.0; var dano0 := 0.0
var prova := Provas.new(); var missoes := Missoes.new(); var eventos := Eventos.new(); var feixes: Array[MeshInstance3D] = []; var mat := {}; var resultado := {}; var brusco := 0.0
var provas: Array:
	get: return prova.lista
var fase: String:
	get: return prova.fase

func preparar(principal) -> void:
	p = principal; rede.preparar(p.mundo.estradas, p.mundo.grelha_estr); add_child(prova); _servicos(); prova.preparar(p, self); eventos.preparar(p, self); add_child(missoes); missoes.preparar(p, self); novo_dia(); missoes.novo_dia()
	for i in 24: var m := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 3.2; c.bottom_radius = 3.2; c.height = 14; c.cap_top = false; c.cap_bottom = false; c.radial_segments = 24; m.mesh = c; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.visible = false; add_child(m); feixes.append(m)
func de_dia() -> bool: return p.hora >= DIA.x and p.hora < DIA.y
func de_noite() -> bool: return p.hora >= NOITE.x or p.hora < NOITE.y
const SO_NOITE := ["corrida", "elimina", "arranque"]; const SO_DIA := ["corrida_dia", "circuito"]
func aberto(m: Dictionary) -> bool: return true if m.has("f") else aberto(m.prova) if m.has("taca") and m.has("prova") else de_noite() if m.t in SO_NOITE or m.t in Missoes.DE_NOITE else de_dia() if m.t in SO_DIA or not m.t in Provas.TIPOS else true
func horario(m: Dictionary) -> String: return horario(m.prova) if m.has("prova") else "21:00 às 05:00" if m.t in SO_NOITE or m.t in Missoes.DE_NOITE else "07:00 às 20:00"
static func num(x: float) -> String:
	var t := str(int(absf(round(x)))); var r := ""
	while t.length() > 3: r = " " + t.right(3) + r; t = t.left(-3)
	return ("-" if x <= -.5 else "") + t + r
static func eur(x: float) -> String: return num(x) + " €"

# ------------------------------------------------------------------ geracao
func _na_rua(x: float, z: float) -> Dictionary:
	var q := rede.perto(Vector3(x, p.mundo.altura(x, z), z), 2)
	if q.is_empty() or q.d > 90: return {}
	var e: Dictionary = p.mundo.estradas[q.i]; return {p = q.p, nome = String(e.n) if String(e.n) != "" else _lugar(q.p)}
## rua sem nome nos dados: usa a localidade mais proxima
func _lugar(q: Vector3) -> String:
	var n := ""; var m := 1e9
	for l in p.mundo.info.localidades:
		var k := Vector2(l.x - q.x, l.z - q.z).length()
		if k < m: m = k; n = l.n
	return "Rua em " + n
func novo_dia() -> void:
	var r := RandomNumberGenerator.new(); r.seed = 7919 * dia + 13; lista = []; var pt: Array = p.mundo.info.pontos; var mor: Array = p.mundo.info.moradas; var loc: Array = p.mundo.info.localidades.filter(func(l): return p.mundo.na_zona(l.x, l.z, 60)); var pi := pt.filter(func(q): return p.mundo.na_zona(q.x, q.z, 60))
	var tipos := [["encomenda", ["mercado", "farmacia"]], ["refeicao", ["restaurante", "cafe", "padaria"]], ["taxi", []], ["peca", ["oficina"]]]
	for n in 10:
		var tp: Array = tipos[n % 4]; var t: String = tp[0]
		for _k in 30:
			var ori := {}; var par := []
			if t == "taxi":
				var l: Dictionary = loc[r.randi() % loc.size()]
				ori = _na_rua(l.x + r.randf_range(-80, 80), l.z + r.randf_range(-80, 80))
				if not ori.is_empty(): ori.nome = l.n
			else:
				var c := pi.filter(func(q): return q.t in tp[1]); if c.is_empty(): break
				var q: Dictionary = c[r.randi() % c.size()]; ori = _na_rua(q.x, q.z)
			if ori.is_empty() or lista.any(func(m): return m.paragens[0].p.distance_to(ori.p) < 60) or provas.any(func(m): return m.paragens[0].p.distance_to(ori.p) < 25): continue
			var nd: int = {encomenda = 3, refeicao = 1, taxi = 1, peca = 1}[t]; var at: Vector3 = ori.p; var dist := 0.0; var bom := true
			for _i in nd:
				var achou := false
				for _j in 25:
					var a := {}
					if t == "taxi":
						var l2: Dictionary = loc[r.randi() % loc.size()]
						a = _na_rua(l2.x, l2.z)
						if not a.is_empty(): a.nome = l2.n
					elif t == "peca": var o2 := pt.filter(func(q): return q.t in ["oficina", "posto"]); var q2: Dictionary = o2[r.randi() % o2.size()]; a = _na_rua(q2.x, q2.z)
					else: var m: Array = mor[r.randi() % mor.size()]; if Vector2(m[0] - at.x, m[1] - at.z).length() < 4500 and p.mundo.no_mapa(m[0], m[1], 60): a = _na_rua(m[0], m[1])
					if a.is_empty(): continue
					var rt := rede.tracar(at, a.p); var L := Rede.comprimento(rt)
					if L > (350 if nd == 3 else 900) and L < (1500 if nd == 3 else 4500): dist += L; par.append(a); at = a.p; achou = true; break
				if not achou: bom = false; break
			if not bom: continue
			var g: Dictionary = {n = {encomenda = "Distribuir encomendas", refeicao = "Entregar refeição quente", taxi = "Serviço de táxi", peca = "Levar peças urgentes"}[t], b = {encomenda = 90, refeicao = 50, taxi = 50, peca = 70}[t], k = {encomenda = 60.0, refeicao = 50.0, taxi = 55.0, peca = 65.0}[t]}
			lista.append({id = "%d-%d" % [dia, n], t = t, titulo = g.n, paragens = [ori] + par, dist = dist, pag = int(round(g.b + g.k * dist / 1000.0)), tempo = dist / (11.5 if t in ["refeicao", "peca"] else 9.5) + 35 + 15 * nd}); break
## oficinas, stands e bombas (ver locais.gd): o lugar fica fora da estrada
func _servico_novo(t: String, f: Dictionary, txt: String) -> Dictionary: var o := Locais.lugar(p.mundo.info, f); return {t = t, id = f.id, titulo = f.n, loja = true, dist = 0.0, txt = txt, f = f, r = o[2], paragens = [{p = Vector3(o[0], p.mundo.altura(o[0], o[1]), o[1]), nome = txt}]}
func _servicos() -> void:
	for f in Locais.OFICINAS: servicos.append(_servico_novo("oficina", f, f.get("txt", "Só reparações")))
	for f in Locais.STANDS: servicos.append(_servico_novo("stand", f, f.txt))
	for f in Locais.BOMBAS: servicos.append(_servico_novo("posto", f, "Gasolina"))

# ------------------------------------------------------------------ marcas e GPS
func marcas() -> Array:
	var r := []
	if not ativo.is_empty(): return r
	if missoes.perseguicao.ativa(): return r
	for m in lista + provas + missoes.lista: if aberto(m): r.append(m)
	return r
func ir_para(pos: Vector3, nome: String) -> void: destino = pos; destino_nome = nome; t_rota = 0; _gps()
func limpar_destino() -> void: destino = Vector3.INF; destino_nome = ""; rota = PackedVector3Array()
func _gps() -> void: rota = rede.tracar(p.carro.global_position, destino) if destino != Vector3.INF else PackedVector3Array()
func dist_rota() -> float: return Rede.comprimento(rota)

# ------------------------------------------------------------------ ciclo
func perto() -> Dictionary:
	var c: Vector3 = p.carro.global_position
	if missoes.perseguicao.ativa(): return {}
	var sv := {}; var ds := Locais.RAIO      # a oficina, o stand, a garagem ou as bombas onde o carro esta
	for m in servicos + missoes.garagens: var d: float = m.paragens[0].p.distance_to(c); if d < ds: ds = d; sv = m
	if p.carro.comb > 0: for m in marcas(): var d: float = m.paragens[0].p.distance_to(c); if d < 9 and (sv.is_empty() or d < ds): return m
	if not ativo.is_empty() and (ativo.t in Provas.TIPOS or ativo.t == "fuga"): return {}
	if sv.size() and (ativo.is_empty() or sv.t == "posto") and (sv.t != "garagem" or p.gar.tem_garagem(sv.id)):
		if sv.t == "posto" and p.carro.d.deposito - p.carro.comb < 1: return {}
		if sv.t == "oficina" and not sv.f.has("faz") and p.carro.dano <= .005: return {}      # so repara, e o carro esta bom
		return {t = sv.t, titulo = sv.titulo, txt = sv.txt, f = sv.f, preco = preco_servico(sv.t), local = true}
	if p.carro.comb <= 0 and absf(p.carro.vel) < 2: var b := bomba_perto(); return {t = "posto", titulo = "Ficaste sem gasolina", reboque = true, preco = b.preco, bomba = b.m, dist = b.d}
	return {}
func preco_servico(t: String) -> int: return maxi(0, ceili((p.carro.d.deposito - p.carro.comb) * LITRO)) if t == "posto" else ceili(p.carro.dano * REPARAR) if p.carro.dano > .005 else 0
## bombas mais perto por estrada e o preco do reboque ate la
func bomba_perto() -> Dictionary:
	var c: Vector3 = p.carro.global_position; var l := servicos.filter(func(m): return m.t == "posto"); l.sort_custom(func(a, b): return a.paragens[0].p.distance_squared_to(c) < b.paragens[0].p.distance_squared_to(c))
	if _bp.size() and _bp.c.distance_to(c) < 5: return _bp      # o carro esta parado: nao volta a tracar o percurso em cada imagem
	var r := {}
	for m in l.slice(0, 3):
		var v := rede.tracar(c, m.paragens[0].p); var d := Rede.comprimento(v) if v.size() > 1 else c.distance_to(m.paragens[0].p) * 1.4
		if r.is_empty() or d < r.d: r = {m = m, d = d, c = c, preco = REBOQUE + int(round(d / 1000.0 * REBOQUE_KM))}
	_bp = r; return r
var _bp := {}
var divida := 0      # reboque e gasolina fiados: metade de cada pagamento seguinte abate
func _pagar_ou_fiar(x: int) -> void: var a := mini(x, dinheiro); dinheiro -= a; divida += x - a
func _servico(m: Dictionary) -> void:
	if m.t == "oficina" and not m.f.has("faz"):
		if reparar(): p.som.toque("passagem", .9); p.gravar()
	elif m.t in ["garagem", "stand", "oficina"]: p.abrir_local(m)
	if m.t != "posto": return
	if m.has("reboque"): _pagar_ou_fiar(m.preco); if ativo.size(): resta -= 60 + m.dist / 12.0      # num trabalho, a viagem do reboque conta
	if m.has("reboque"): await p.rebocar(m.bomba); _bp = {}
	var falta: float = p.carro.d.deposito - p.carro.comb; var l := minf(falta, dinheiro / LITRO); var fiado := clampf(FIADO - p.carro.comb - l, 0, falta - l)
	if m.has("reboque") and fiado <= 0: aviso.emit("Estás em: %s. Carrega em F para abastecer" % m.bomba.titulo); return
	_pagar_ou_fiar(ceili((l + fiado) * LITRO)); p.carro.comb += l + fiado; aviso.emit("Abasteceste %.0f litros" % (l + fiado) + (". Deves %s" % eur(divida) if fiado > 0 else "")); p.som.toque("passagem", .9)
	if not p.teste: p.gravar()
func reparar() -> bool:
	var pr := preco_servico("oficina")
	if pr > dinheiro: aviso.emit("Falta dinheiro para a reparação"); return false
	dinheiro -= pr; p.carro.reparar(); aviso.emit("Carro reparado"); return true
func aceitar() -> void:
	if resultado.size(): resultado = {}; return
	var m := perto()
	if ativo.size() and not m.has("preco"): return
	if m.is_empty(): return
	if absf(p.carro.vel) > 2: aviso.emit("Para o carro para começar"); return
	if m.has("preco"): _servico(m); return
	if m.t in Missoes.TIPOS: missoes.comecar(m); return
	if m.t in Provas.TIPOS and m.t != "estaciona" and p.carro.comb < gasta(m) and _pouca != m.id: _pouca = m.id; aviso.emit("Tens pouca gasolina para esta prova. F outra vez para arriscar"); return
	if m.t in Provas.TIPOS: m = eventos.entrar(m)
	_pouca = ""; ativo = m; dano0 = p.carro.dano; brusco = 0
	if m.t in Provas.TIPOS: prova.comecar(m)
	else: etapa = 1; resta = m.tempo; ir_para(m.paragens[1].p, m.paragens[1].nome); aviso.emit(m.titulo)
## litros que uma prova pode gastar, a fundo
var _pouca := ""
func gasta(m: Dictionary) -> float: return m.dist / 1000.0 * LITROS_KM * float(p.carro.d.get("gasta", 1.0)) * maxf(1.0, p.carro.d.massa / 1400.0)
func desistir() -> void:
	if ativo.is_empty(): return
	if ativo.t == "fuga": missoes.perseguicao.parar()
	_limpar(); aviso.emit("Desististe")
func _limpar() -> void: prova.limpar(); missoes.limpar(); ativo = {}; limpar_destino(); p.carro.freeze = p.parado()
var _res := 2
## avisa uma vez quando entra na reserva e outra quando acaba
func _reserva() -> void:
	var c: Carro = p.carro; var k := 0 if c.comb <= 0 else 1 if c.comb < c.d.deposito * .15 else 2
	if k < _res: aviso.emit("Ficaste sem gasolina. Para o carro e carrega em F para chamar o reboque" if k == 0 else "Estás na reserva. As bombas estão no mapa")
	_res = k
func passo(dt: float) -> void:
	t_rota -= dt; _reserva()
	if destino != Vector3.INF and fase == "" and t_rota < 0:
		t_rota = 1.5; _gps()
		if ativo.is_empty() and p.carro.global_position.distance_to(destino) < 9: limpar_destino(); aviso.emit("Chegaste ao destino")
	prova.passo(dt); missoes.passo(dt)
	if ativo.size() and not ativo.t in Provas.TIPOS and not ativo.t in Missoes.TIPOS: _passo_trabalho(dt)
	_feixes()
func _passo_trabalho(dt: float) -> void:
	resta -= dt; if ativo.t == "taxi" and p.carro.acel_g.length() > .75: brusco += dt
	var q: Dictionary = ativo.paragens[etapa]
	if q.p.distance_to(p.carro.global_position) < 9 and absf(p.carro.vel) < 1:
		etapa += 1
		if etapa < ativo.paragens.size(): ir_para(ativo.paragens[etapa].p, ativo.paragens[etapa].nome); aviso.emit("Entregue. Faltam %d" % (ativo.paragens.size() - etapa))
		else:
			var pag: int = ativo.pag; var gorj := int(round(pag * .35 * clampf(resta / ativo.tempo * 2, 0, 1))) if resta > 0 else 0; if resta < 0: pag = int(pag * maxf(.4, 1 + resta / ativo.tempo))
			var dan := int(round((p.carro.dano - dano0) * 600)); gorj = maxi(0, gorj - int(brusco * 20)); var tot := maxi(0, pag + gorj - dan); var x := 20 + int(ativo.dist / 100); feitos += 1; var niv := _ganhar(tot, x, "Trabalho concluído"); resultado = {titulo = "Trabalho concluído", linhas = [["Pagamento", eur(pag)], ["Gorjeta", eur(gorj)], ["Danos", eur(-dan)], ["Reputação", "+%d" % x]] + niv, total = tot}
			var id: String = ativo.id; lista = lista.filter(func(m): return m.id != id); _limpar(); p.gravar()
			if lista.is_empty(): aviso.emit("Fizeste todos os trabalhos de hoje")

## junta dinheiro e reputacao; devolve as linhas a mostrar quando se sobe de nivel
func _ganhar(euros: int, x: int, texto: String) -> Array:
	var n0: int = p.gar.nivel(); var ab := mini(divida, euros / 2); divida -= ab; dinheiro += euros - ab; var li := [["Dívida do reboque", eur(-ab)]] if ab > 0 else []; p.gar.xp += x; premio.emit(euros, x, texto); var n1: int = p.gar.nivel()
	if n1 == n0: return li
	var novos := Garagem.CARROS.filter(func(c): return c.nivel > n0 and c.nivel <= n1).map(func(c): return c.n); return li + [["Subiste ao nível %d" % n1, ("Nos stands: " + ", ".join(PackedStringArray(novos))) if novos.size() else ""]]
## resultado de uma prova. A primeira vez que se ganha cada medalha paga o premio inteiro; repetir paga cerca de um terco.
func fim_prova(m: Dictionary, med: int, texto: String, valor: float, maior: bool, pos: int, t: float) -> void:
	if m.t == "desafio": missoes.fim_desafio(m, pos, texto, t); return
	var ant := int(medalhas.get(m.id, 0)); var ganho := int(m.pag * [0.0, .3, .6, 1.0][med] * (1.0 if med > ant else .35)); var x := int([5, 20, 40, 70][med] * (1 + m.pag / 2500.0) * (1.0 if med > ant else .5)); var linhas := []; var dob := med > 0 and eventos.dobra(m); if dob: ganho *= 2; eventos.dobrou = dia
	if m.has("taca"): x += 15
	if pos > 0: linhas.append(["Tempo", tempo(t)]); vitorias += int(pos == 1)
	if valor >= 0:
		var rec: float = recordes.get(m.id, -1.0); var novo := rec < 0 or (valor > rec if maior else valor < rec); if novo: recordes[m.id] = valor
		linhas.append(["Recorde", marca_txt(m.t, recordes[m.id]) + (" (novo)" if novo else "")])
	linhas.append_array([["Medalha", Provas.MEDALHA[med]], ["Reputação", "+%d" % x]]); medalhas[m.id] = maxi(ant, med)
	if dob: linhas.append(["Prova do dia", "prémio a dobrar"])
	if m.has("taca"):
		var ordem := []
		if prova.rivais.size() or prova.saiu.size(): ordem = prova.classificacao() if pos > 0 else []
		elif valor >= 0: var tp := eventos.tempos(m, prova.alvos); tp[Eventos.EU] = valor; ordem = tp.keys(); ordem.sort_custom(func(a, b): return tp[a] < tp[b])
		var s := eventos.somar(m, ordem); linhas.append_array(s.linhas); ganho += s.premio
	linhas.append_array(_ganhar(ganho, x, texto)); resultado = {titulo = texto, linhas = linhas, total = ganho, medalha = med}; _limpar(); p.gravar()
static func tempo(t: float) -> String: return "%d:%04.1f" % [int(t / 60), fmod(t, 60)] if t >= 0 and t < 1e8 else "-"
static func marca_txt(t: String, v: float) -> String: return "-" if v < 0 else "%.2f s" % v if t == "arranque" else "%.0f km/h" % v if t == "velocidade" else num(v) + " pontos" if t == "drift" else tempo(v)

# ------------------------------------------------------------------ marcas no mundo
func _mat(t: String) -> ShaderMaterial:
	if not mat.has(t): var m := ShaderMaterial.new(); m.shader = load("res://shaders/feixe.gdshader"); m.set_shader_parameter("cor", Icones.COR[t]); mat[t] = m
	return mat[t]
func _feixes() -> void:
	var l := []; var c: Vector3 = p.carro.global_position
	if ativo.size() and ativo.t in ["estaciona", "fuga"] or missoes.perseguicao.ativa() and ativo.is_empty(): pass
	elif ativo.size() and ativo.t in Provas.TIPOS:
		for k in range(prova.prox, mini(prova.prox + 2, prova.pc_s.size())): l.append([prova.ponto(prova.pc_s[k]), ativo.t, 1.7])
	elif ativo.size(): l.append([ativo.paragens[etapa].p, "destino", 1.0])
	else:
		for m in marcas(): l.append([m.paragens[0].p, m.t, 1.0])
		for m in servicos + missoes.garagens: if m.paragens[0].p.distance_to(c) < 160 and (m.t != "garagem" or p.gar.tem_garagem(m.id)): l.append([m.paragens[0].p, m.t, .75])
		if destino != Vector3.INF: l.append([destino, "destino", 1.0])
	l = l.filter(func(q): var d: float = q[0].distance_to(c); return d < 700 and (d > 5 or not q[1] in ["encontro", "mario", "garagem", "oficina", "stand", "posto"]))      # quem ja la esta parado quer ver os carros, nao a luz
	for i in feixes.size():
		feixes[i].visible = i < l.size()
		if i < l.size(): feixes[i].global_position = l[i][0] + Vector3(0, 6.5, 0); feixes[i].scale = Vector3(l[i][2], 1, l[i][2]); feixes[i].material_override = _mat(l[i][1])

# ------------------------------------------------------------------ gravacao
func guardar() -> Dictionary: return {dia = dia, dinheiro = dinheiro, divida = divida, feitos = feitos, vitorias = vitorias, recordes = recordes, medalhas = medalhas, restantes = lista.map(func(m): return m.id), missoes = missoes.guardar(), eventos = eventos.guardar(), multas = p.policia.guardar()}
## 'v' e a versao do jogo gravado: ate a 2 o dinheiro valia dez vezes menos
func ler(j: Dictionary, v := 3) -> void:
	_limpar(); missoes.arrumar(); resultado = {}; dia = int(j.get("dia", 1)); dinheiro = int(j.get("dinheiro", 500 if v > 2 else 50)) * (1 if v > 2 else 10); divida = maxi(0, int(j.get("divida", 0))); feitos = int(j.get("feitos", 0)); vitorias = int(j.get("vitorias", 0)); recordes = j.get("recordes", {}); medalhas = j.get("medalhas", {}); novo_dia()
	missoes.ler(j.get("missoes", {})); eventos.ler(j.get("eventos", {})); p.policia.ler(j.get("multas", {}))
	if j.has("restantes"): lista = lista.filter(func(m): return m.id in j.restantes)
