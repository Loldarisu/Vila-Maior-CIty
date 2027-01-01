class_name Turnos extends Node3D
## Os quatro trabalhos do dia a dia, pedidos pelo dono do projeto em 31/12/2026: taxista, refeicoes, encomendas e cartas. Escolhem-se os clientes e as moradas; o dinheiro, o GPS e o trabalho em curso (tr.ativo) ficam no Trabalhos.
## Clientes inventados, so com o nome proprio. As moradas sao as do mapa. Cada paragem traz o que se faz la: passo (o objetivo no ecra), quem e fala (o que dizem quando se chega) e tempo (segundos para la chegar com gorjeta).
const HORAS := {taxi = Vector2(0, 24), refeicao = Vector2(19, 2), encomenda = Vector2(9, 20), ctt = Vector2(8, 17)}
const TITULO := {taxi = "Turno de táxi", refeicao = "Uber Eats: 3 entregas", encomenda = "Amazon Prime", ctt = "Volta dos CTT"}
const REMETENTE := {taxi = "Jorge Taxista", refeicao = "Uber Eats", encomenda = "Amazon Prime", ctt = "Ponto CTT Canedo"}
const REGRA := {taxi = "Começa em casa do Jorge, em Vila Maior, a qualquer hora. Vai buscar cada cliente e leva-o ao destino, e olha ao feitio de cada um: há quem tenha pressa e quem peça calma. O turno acaba ao fim de 4.", refeicao = "São três pedidos. Vai buscar cada um ao restaurante e entrega-o antes que arrefeça. Os avisos da cozinha são para levar a sério.", encomenda = "Vai buscar as encomendas à loja e entrega-as em três casas. O que é frágil não se paga partido.", ctt = "Começa no Ponto CTT de Canedo. São 8 cartas para 8 casas, e as registadas têm pressa."}
const LEMBRA := 16; const CLIENTES := 4; const CARTAS := 8; const REFEICOES := 3; const ENCOMENDAS := 3; const PERTO := 9.0
const NOMES := ["Amélia", "Rosa", "Joaquim", "Fernanda", "Beatriz", "Alberto", "Lurdes", "Rui", "Sónia", "Manuel", "Teresa", "Diogo", "Conceição", "Hélder", "Inês", "Abílio", "Graça", "Tomás", "Celeste", "Vítor", "Márcia", "Armindo", "Patrícia", "Nuno", "Olinda", "Filipe", "Daniela", "Américo"]
const HOMENS := ["Joaquim", "Alberto", "Rui", "Manuel", "Diogo", "Hélder", "Abílio", "Tomás", "Vítor", "Armindo", "Nuno", "Filipe", "Américo"]      # nas falas, {o} passa a "o" ou "a" conforme quem fala
static func fala(t: String, nome: String) -> String: return t.replace("{o}", "o" if nome in HOMENS else "a")
## taxi. de e para: um sitio de SITIOS ou "" para uma casa do mapa. pede: ao entrar; fim: ao sair
const SITIOS := {igreja_vm = ["Parque da igreja, Vila Maior", -1720, 30], escola_vm = ["Escola de Vila Maior", -1589, 256], centro = ["Centro social de Vila Maior", -1503, -3], campo = ["Campo de futebol de Vila Maior", -1435, -135], igreja_c = ["Igreja de Canedo", 38, -12], piscina = ["Piscina de Canedo", 15, -385], gnr = ["Posto da GNR de Canedo", 452, -236], valadas = ["Estádio das Valadas, Canedo", 1784, -99], igreja_l = ["Praça da igreja de Lobão", -1946, 2632], estadio_l = ["Estádio de Lobão", -1590, 1477], casal = ["Restaurante Casal, Gião", -1191, 1104], industrial = ["Rua da Zona Industrial", -825, -155], luzia = ["Capela de Santa Luzia", -502, -1305], bar = ["Jardim Bar, Canedo", 221, 88], papillon = ["Café Papillon, Vila Maior", -1608, -107]}
const VIAGENS := [
	{tipo = "pressa", de = "", para = "igreja_c", pede = "Leve-me à igreja de Canedo, que a minha neta casa hoje e as alianças vão no meu bolso!", fim = "Cheguei antes da noiva. Fique com o troco."},
	{de = "", para = "gnr", pede = "Para o posto da GNR. Calma, só vou levantar uma carteira que perdi na feira.", fim = "Se lá dentro estiver o dinheiro também, pago-lhe um café."},
	{tipo = "pressa", de = "", para = "piscina", pede = "Para a piscina, se faz favor. Tenho hidroginástica e a professora fecha a porta a quem chega tarde.", fim = "Hoje não fico à porta. Obrigad{o}!"},
	{de = "escola_vm", para = "", pede = "Sou auxiliar na escola e o meu carro não pegou. Leva-me a casa?", fim = "É aqui mesmo. Amanhã venho de autocarro."},
	{de = "", para = "valadas", pede = "Estádio das Valadas! O meu rapaz joga hoje e disse-lhe que não faltava.", fim = "Ainda não começou. Hoje há golo, vai ver."},
	{tipo = "calma", de = "industrial", para = "", pede = "Saí agora do turno e estou de pé desde as seis. Para casa, e sem lombas, se puder ser.", fim = "Sofá, aí vou eu."},
	{de = "", para = "casal", pede = "Para o Restaurante Casal. Fazemos quarenta anos de casados e já tenho a mesa à espera.", fim = "Deseje-me sorte: esqueci-me da prenda."},
	{de = "", para = "igreja_l", pede = "Praça da igreja, em Lobão. Tenho ensaio do coro e levo as partituras de toda a gente.", fim = "Sem mim cantavam de cor, e isso ninguém merece."},
	{de = "", para = "centro", pede = "Vou ao centro social visitar a minha mãe. Ela conta os minutos, por isso não paremos.", fim = "Lá está ela à janela. Obrigad{o}."},
	{de = "bar", para = "", pede = "Fui só tomar um café e apanhei uma molha de conversa. Leva-me a casa antes que alguém me chame outra vez?", fim = "Escapei. Diga que não me viu."},
	{de = "", para = "estadio_l", pede = "Para o estádio de Lobão. Hoje a arbitragem é comigo, mas não diga isso a ninguém pelo caminho.", fim = "Deixe o motor a trabalhar, nunca se sabe."},
	{de = "luzia", para = "", pede = "Vim a pé pagar uma promessa à Santa Luzia. A promessa era só de ida.", fim = "As minhas pernas agradecem-lhe."},
	{de = "", para = "papillon", pede = "Café Papillon. Combinei uma sueca a quatro e os outros três não sabem contar trunfos.", fim = "Hoje ganho eu. Ou pago eu, já se vê."},
	{de = "", para = "campo", pede = "Para o campo de futebol. Treino os miúdos e tenho as bolas todas neste saco.", fim = "Já os ouço daqui. Até logo!"},
	{de = "igreja_vm", para = "", pede = "Acabou a missa e a boleia foi-se embora sem mim. Leva-me a casa, por amor de Deus?", fim = "Vou ter uma conversa com a boleia."}]
## de noite ha outros clientes: nem missas, nem escola, nem hidroginastica
const NOITE := [
	{de = "bar", para = "", pede = "Bebi dois finos e não pego no carro. Leva-me a casa?", fim = "Melhor dinheiro gasto da noite. Boa noite!"},
	{tipo = "calma", de = "industrial", para = "", pede = "Acabou agora o meu turno na fábrica. Para casa, devagarinho, que vou de olhos fechados.", fim = "Já? Nem dei pelas curvas. Até amanhã."},
	{tipo = "pressa", de = "", para = "industrial", pede = "Entro no turno da noite e o meu carro não pegou. Zona Industrial, se faz favor!", fim = "Ainda vou a tempo de picar o ponto. Obrigad{o}!"},
	{de = "casal", para = "", pede = "O jantar esticou-se e já não há autocarro. Leva-me a casa?", fim = "Não diga a que horas cheguei, está bem?"},
	{de = "", para = "gnr", pede = "Para o posto da GNR. O meu filho esqueceu-se de encher o depósito e ficou lá à espera.", fim = "Lá está ele, com cara de caso. Obrigad{o}."},
	{de = "papillon", para = "", pede = "O café fechou e a sueca ficou a meio. Para casa, antes que peçam a desforra.", fim = "Ganhei três euros e gastei-os no táxi. Valeu a pena."},
	{de = "", para = "centro", pede = "Faço a noite no centro social. Vá pela rua mais iluminada, por favor.", fim = "Agora começa o meu dia. Boa noite para si!"},
	{de = "estadio_l", para = "", pede = "O treino acabou tarde e a boleia já foi. Cheiro a balneário, peço desculpa.", fim = "Abra os vidros no caminho de volta. Obrigad{o}!"},
	{tipo = "pressa", de = "", para = "bar", pede = "Deixei as chaves de casa em cima da mesa do Jardim Bar. Depressa, antes que apaguem a luz!", fim = "Ainda há luz! Salvou-me a noite."},
	{de = "igreja_l", para = "", pede = "O ensaio do coro acabou agora. Se me ouvir cantar baixinho, não ligue.", fim = "Afinei a viagem toda. Boa noite!"},
	{de = "campo", para = "", pede = "O jogo dos casados contra os solteiros foi até às tantas. Perdi, e dói-me tudo.", fim = "Amanhã ninguém me levanta. Obrigad{o}."},
	{de = "", para = "casal", pede = "Lavo a loiça no Restaurante Casal e hoje há um casamento. Vou a pé e chego amanhã.", fim = "Ouve-se a música daqui. Vai ser uma noite comprida."}]
static func de_noite(h: float) -> bool: return h >= 20.5 or h < 6.5
## refeicoes: o prato vem de um restaurante a serio do mapa, por isso cada um tem os seus
const PRATOS := {re_rampinha = ["duas doses de cozido", "bacalhau para dois", "uma travessa de rojões", "sopa e um bife da casa"], re_mosteiro = ["polvo à lagareiro", "uma francesinha com ovo", "posta com batata a murro", "dois bacalhaus com natas"], re_casal = ["vitela assada", "arroz de cabidela", "duas francesinhas", "lulas grelhadas"], re_casavelha = ["picanha para três", "bacalhau à casa", "bife à portuguesa", "arroz de marisco"], re_terraco = ["duas pizas", "três hambúrgueres", "tostas mistas e uma salada", "uma tábua de petiscos"], re_refugio = ["francesinha especial", "dois pregos no pão", "um bitoque com ovo", "asinhas e batatas"], ch_mourinho = ["um frango com piripíri", "frango e batata frita", "meio frango e arroz", "dois frangos para a família"], ch_estrela = ["um frango sem picante", "costelinhas grelhadas", "frango e salada", "dois frangos e um saco de batatas"], ch_churrasco = ["um frango bem tostado", "entremeada e arroz", "frango com molho à parte", "dois frangos para um aniversário"]}
const COMER := ["Que cheirinho! Ainda vem quente.", "Mesmo a tempo: a mesa já está posta.", "Boa noite! Os miúdos já rondavam o frigorífico.", "Hoje ninguém cozinha nesta casa. Obrigad{o}!", "Chegou antes da novela. Impecável.", "Deixe cá ver... não falta nada. Bom trabalho!", "Estava quase a fazer uma sandes. Obrigad{o}!", "Entornou? Não? Então cinco estrelas."]
const LOJAS := {co_lili = {peso = 6, pega = "Lilistore", saco = "roupa", o = ["dois pijamas de criança", "um casaco de malha", "umas calças com a bainha feita", "uma camisa para uma entrevista", "um conjunto de bebé", "uma saia plissada", "um lenço para oferecer"], fala = "Aqui estão os sacos da roupa, cada um com o nome do cliente. Não os troque!"},
	co_super = {peso = 2, pega = "Intermarché", saco = "compras", o = ["as compras da semana", "leite, pão e ovos", "fraldas e papas", "um saco de batatas e cebolas", "ração para o gato", "água e fruta"], fala = "As compras estão separadas por cliente. Os ovos vão por cima, atenção às curvas."},
	co_asia = {peso = 2, pega = "Ásia Shopping", saco = "coisas para a casa", o = ["pilhas e uma lâmpada", "um estendal", "enfeites para uma festa", "capas para o telemóvel", "vasos para a varanda", "um guarda-chuva e umas pantufas"], fala = "Três sacos, está tudo pago. O estendal é que vai de lado."}}
const RECEBE := ["Era mesmo isto. Obrigad{o}!", "Já? Encomendei hoje de manhã!", "Pode deixar aí à porta, que eu já desço.", "Assino onde? Ah, já não é preciso assinar.", "Boa! Mesmo a tempo da festa.", "O cão ladra mas não morde. Obrigad{o}!", "Serve! Digo eu, que ainda não abri.", "Fale baixo, que é surpresa."]
const CARTA := [["a conta da luz", "Outra vez? Ainda agora paguei a do mês passado."], ["um postal de França", "É do meu irmão! Escreve sempre em agosto e chega sempre em dezembro."], ["uma carta registada", "Registada? Espero que sejam boas notícias."], ["o cartão do cidadão", "Finalmente. A fotografia é que não há volta a dar."], ["uma carta do banco", "Se for para me dar dinheiro, abra já."], ["um convite de casamento", "Mais um. Lá se vai o subsídio."], ["a revista das palavras cruzadas", "A minha companhia da semana!"], ["uma carta da escola", "Vou abri-la já, antes que o rapaz a veja."], ["um aviso da água", "Esta eu já esperava. Obrigad{o}."], ["uma carta escrita à mão", "Já ninguém escreve assim. Conheço esta letra."], ["o vale da reforma", "É a melhor visita do mês."], ["um catálogo de sementes", "Este ano é que as abóboras ganham o prémio."]]

var p; var tr: Trabalhos; var feitos := {}; var vistos := {}; var historias := {}; var _avisado := {}; var _t := 0.0; var _taxi: Node3D; var _moradas: Array = []

func preparar(principal, trab: Trabalhos) -> void: p = principal; tr = trab; _moradas = p.mundo.info.moradas.filter(func(m): return p.mundo.no_mapa(m[0], m[1], 60)); _montar_taxi()
static func aberto(t: String, h: float) -> bool: var q: Vector2 = HORAS[t]; return h >= q.x and h < q.y if q.x < q.y else h >= q.x or h < q.y      # as refeicoes passam da meia-noite
static func horario(t: String) -> String: var q: Vector2 = HORAS[t]; return "24 horas por dia" if q.y - q.x >= 24 else "%02d:00 às %02d:00" % [int(q.x), int(q.y)]

# ------------------------------------------------------------------ geracao: a mesma para o mesmo dia e para o mesmo numero de turnos ja feitos
func gerar(t: String) -> Dictionary:
	var n := int(feitos.get(t, 0))
	for k in 12:
		var r := RandomNumberGenerator.new(); r.seed = hash([t, tr.dia, n, k] + (["noite"] if t == "taxi" and de_noite(p.hora) else [])); var m: Dictionary = call("_gerar_" + t, r); if m.is_empty(): continue
		m.t = t; m.noite = de_noite(p.hora); m.id = "%s-%d-%d" % [t, tr.dia, n]; m.dist = 0.0; m.titulo = m.get("titulo", TITULO[t])
		for i in range(1, m.paragens.size()):
			var q: Dictionary = m.paragens[i]; var v := tr.rede.tracar(m.paragens[i - 1].p, q.p); var L := Rede.comprimento(v); if v.size() < 2 and m.paragens[i - 1].p.distance_to(q.p) > 40: m.dist = -1.0; break
			var fe: Dictionary = Carreira.tipo(q); q.tempo = L / maxf(fe.vel, 10.5 if t == "refeicao" else 0.0) + fe.folga; m.dist += L; q.troco = L
		if m.dist <= 0: continue
		_precos(t, m); m.tempo = m.paragens.slice(1).reduce(func(a, q): return a + q.tempo, 0.0); m.xp = int((25 + m.dist / 120) * m.mult); m.erase("base"); m.erase("km"); return m
	return {}
## o preco de cada entrega: a parte fixa e os quilometros dela, conforme o feitio do cliente, a hora e o nivel. A soma e o que se ve no telemovel
func _precos(t: String, m: Dictionary) -> void:
	var n: int = m.paragens.filter(func(q): return q.get("fecha", false)).size(); var g: float = (1.15 if t == "taxi" and m.noite else 1.0) * tr.carreira.aumento(t); var L := 0.0; var soma := 0.0; var liso := 0.0
	for q in m.paragens.slice(1):
		L += q.troco; q.erase("troco"); if not q.get("fecha", false): continue
		var b: float = m.base / n + m.km * L / 1000.0; q.vale = b * Carreira.tipo(q).paga * g; liso += b; soma += b * Carreira.tipo(q).paga; L = 0
	m.pag = int(round(soma * g / 5.0)) * 5; m.mult = soma / maxf(liso, 1); m.dif = Carreira.dificuldade(m.mult)
func _sitio(q: Array) -> Dictionary:
	var o := tr._na_rua(q[1], q[2]); if o.size(): o.nome = q[0]
	return o
func _loja(id: String) -> Dictionary:
	for l in tr.lojas: if l.id == id: return {p = l.paragens[0].p, nome = l.titulo}
	return {}
## casas diferentes, entre 'a' e 'b' metros do ponto de partida, separadas umas das outras; ja ordenadas para nao se andar para tras e para a frente
func _casas(r: RandomNumberGenerator, de: Vector3, n: int, a: float, b: float, junto := 70.0) -> Array:
	var l := []
	for _k in 900:
		if l.size() == n: break
		var m: Array = _moradas[r.randi() % _moradas.size()]; var d := Vector2(m[0] - de.x, m[1] - de.z).length(); if d < a or d > b: continue
		var o := tr._na_rua(m[0], m[1]); if o.is_empty() or l.any(func(x): return x.p.distance_to(o.p) < junto): continue
		var e := tr.rede.perto(o.p, 2); if p.mundo.estradas[e.i].c == "motorway": continue
		l.append(o)
	if l.size() < n: return []
	var s := []; var c := de
	while l.size(): l.sort_custom(func(x, y): return x.p.distance_squared_to(c) < y.p.distance_squared_to(c)); s.append(l.pop_front()); c = s[-1].p
	return s
static func _baralhar(l: Array, r: RandomNumberGenerator) -> Array:
	var v := l.duplicate()
	for i in range(v.size() - 1, 0, -1): var j := r.randi() % (i + 1); var x = v[i]; v[i] = v[j]; v[j] = x
	return v

## quem ainda nao apareceu nos ultimos turnos passa a frente
func _novos(l: Array, r: RandomNumberGenerator, t: String) -> Array: var v: Array = vistos.get(t, []); var b := _baralhar(l, r); return b.filter(func(x): return not _marca(x) in v) + b.filter(func(x): return _marca(x) in v)
static func _marca(x: Variant) -> int: return hash(x.pede if x is Dictionary else x[0]) % 1000000
static func sitio(id: String) -> Array: return SITIOS.get(id, Clientes.SITIOS.get(id, []))
## os clientes do taxi a esta hora e neste nivel. Os longos e os exigentes ficam para o fim do turno
func _clientes_taxi(r: RandomNumberGenerator, noite: bool, niv: int) -> Array:
	var todos: Array = (NOITE + Clientes.NOITE if noite else VIAGENS + Clientes.DIA); var l := _novos(todos.filter(func(v): return not v.get("tipo", "normal") in ["longe", "exigente"] and (niv >= 2 or v.get("tipo", "") != "desvio")), r, "taxi")
	if niv >= 2 and r.randf() < .6:      # um cliente habitual, com o episodio seguinte da historia dele
		var h := _baralhar(Clientes.HABITUAIS.filter(func(x): return x.noite == noite and int(historias.get(x.nome, 0)) < x.ep.size()), r)
		if h.size(): var e: Dictionary = h[0].ep[int(historias.get(h[0].nome, 0))].duplicate(); e.nome = h[0].nome; l.push_front(e)
	return l
func _gerar_taxi(r: RandomNumberGenerator) -> Dictionary:
	var o := _loja("tx_jorge"); if o.is_empty(): return {}
	var noite := de_noite(p.hora); var niv: int = tr.carreira.nivel("taxi"); var par: Array = [o]; var nomes := _baralhar(NOMES, r).filter(func(x): return not Clientes.HABITUAIS.any(func(h): return h.nome == x)); var c: Vector3 = o.p; var vs := _clientes_taxi(r, noite, niv); var conta := {}; var k := 0
	var fins: Array = _novos((Clientes.NOITE if noite else Clientes.DIA).filter(func(v): return v.tipo == "exigente" and niv >= 4 or v.tipo == "longe" and niv >= 3), r, "taxi") if niv >= 3 and r.randf() < .75 else []
	while k < CLIENTES:
		var feito := false
		for v in ((fins + vs) if k == CLIENTES - 1 else vs):
			var t: String = v.get("tipo", "normal"); if int(conta.get(t, 0)) >= 2 or v.get("usado", false): continue      # no maximo dois do mesmo feitio
			var l := _viagem(v, c, r); if l.is_empty(): continue
			k += 1; conta[t] = int(conta.get(t, 0)) + 1; var q: String = v.get("nome", nomes[k]); l[0].passo = "Cliente %d de %d: vai buscar %s" % [k, CLIENTES, q]; l[0].fala = fala(v.pede, q); l[-1].passo = "Cliente %d de %d: leva %s" % [k, CLIENTES, q]; l[-1].fala = fala(v.fim, q); l[-1].fecha = true; l[-1].marca = _marca(v); l[-1].pega = par.size()
			if v.has("nome"): l[-1].historia = q
			if l.size() > 2: l[1].passo = "%s: %s" % [q, v.pare]; l[1].fala = fala(v.volta, q); l[1].meio = true
			for x in l: x.quem = q; if x != l[0]: x.tipo = t
			par.append_array(l); c = l[-1].p; vs = vs.filter(func(x): return x != v); feito = true; break
		if not feito: return {}
	return {paragens = par, base = 50, km = 27.0}
## as paragens de um cliente a partir de onde se esta: onde entra, por onde passa e onde sai. Vazio se ficar fora de mao
func _viagem(v: Dictionary, c: Vector3, r: RandomNumberGenerator) -> Array:
	var longe: bool = v.get("tipo", "") == "longe"; var b := _sitio(sitio(v.para)) if v.para != "" else {}; var a := _sitio(sitio(v.de)) if v.de != "" else {}; var m := _sitio(sitio(v.meio)) if v.has("meio") else {}
	if v.de != "" and (a.is_empty() or a.p.distance_to(c) > 1900) or v.para != "" and b.is_empty() or v.has("meio") and m.is_empty(): return []
	if v.de == "":
		var l := _casas(r, c, 1, 150, 900); if l.is_empty(): return []
		a = l[0]
	if m.size() and (m.p.distance_to(a.p) > 2500 or m.p.distance_to(a.p) < 250): return []
	if v.para == "":
		var l := _casas(r, m.p if m.size() else a.p, 1, 500, 1700); if l.is_empty(): return []
		b = l[0]
	var d: float = (m.p if m.size() else a.p).distance_to(b.p); if d < 400 or d > (7500 if longe else 3200 if v.get("tipo", "") == "exigente" else 2500): return []
	return [a, m, b] if m.size() else [a, b]
## junta a seguir a 'i' uma segunda porta perto da primeira: so se descobre ao chegar
func _outra_porta(par: Array, i: int, l: Array, nome: String, r: RandomNumberGenerator) -> void:
	var q: Dictionary = par[i]; var ca := _casas(r, q.p, 1, 90, 450, 60); if ca.is_empty(): return
	var f: Array = _baralhar(l, r)[0]; var x: Dictionary = ca[0]; x.passo = q.passo; x.quem = nome; x.fala = fala(f[1], nome); x.fecha = true; x.surpresa = true; x.pega = q.get("pega", 0)
	for k in ["tipo", "leva", "marca"]: if q.has(k): x[k] = q[k]
	q.erase("fecha"); q.meio = true; q.fala = fala(f[0], q.quem); par.insert(i + 1, x)
## tres pedidos, cada um do seu restaurante quando ha outros perto: vai-se a um, entrega-se, e segue-se para o seguinte. O primeiro e simples; os outros trazem avisos da cozinha
func _gerar_refeicao(r: RandomNumberGenerator) -> Dictionary:
	var ks := _baralhar(PRATOS.keys(), r); var c := _loja(ks[0]).get("p", Vector3.INF) as Vector3; if c == Vector3.INF: return {}
	var niv: int = tr.carreira.nivel("refeicao"); var perto := ks.filter(func(k): return _loja(k).size() > 0 and _loja(k).p.distance_to(c) < 1900); var nomes := _baralhar(NOMES, r); var fs := _baralhar(COMER, r); var par: Array = []; var onde: Array = []; var usadas: Array = []; var es := _novos(Clientes.ESPECIAL.map(func(x): var y: Dictionary = x.duplicate(); y.pede = x.da; return y).filter(func(x): return x.tipo != "exigente"), r, "refeicao"); var ex := _novos(Clientes.ESPECIAL.filter(func(x): return x.tipo == "exigente").map(func(x): var y: Dictionary = x.duplicate(); y.pede = x.da; return y), r, "refeicao")
	for i in REFEICOES:
		var id: String = perto[i % perto.size()]; var o := _loja(id); var l := _casas(r, o.p, 1, 250, 1300).filter(func(q): return usadas.all(func(u): return u.distance_to(q.p) > 80)); if l.is_empty(): return {}
		var ps := _baralhar(PRATOS[id], r); var q: Dictionary = l[0]; usadas.append(q.p); if par.is_empty(): par.append({p = o.p, nome = o.nome})
		var e := {}; if i > 0: e = es[i - 1]
		if i == REFEICOES - 1 and niv >= 3 and r.randf() < .6: e = ex[0]
		var da: String = ["Pedido da Uber Eats? Está aqui, ainda a fumegar.", "Saiu agora da cozinha. Leve-o direito!", "É este saco. O molho vai à parte."][i]
		if e.is_empty() and Clientes.MOLHO.any(func(x): return x in ps[0]): q.tipo = "calma"; da = Clientes.ENTORNA
		elif e.size(): q.tipo = e.tipo; q.marca = _marca(e); da = e.da
		par.append({p = o.p, nome = o.nome, passo = "Pedido %d de %d: vai buscar %s" % [i + 1, REFEICOES, ps[0]], quem = o.nome, fala = da})
		q.rua = q.nome; q.nome = "%s, %s" % [nomes[i], q.nome]; q.passo = "Entrega %d de %d: %s" % [i + 1, REFEICOES, ps[0]]; q.leva = ps[0]; q.quem = nomes[i]; q.fala = fala(e.get("fim", fs[i]), nomes[i]); q.fecha = true; q.pega = par.size() - 1; par.append(q); onde.append("%s, para %s (%s)" % [o.nome, nomes[i], q.rua])
		if i == 1 and niv >= 2 and r.randf() < .5 and q.get("tipo", "") != "pressa": _outra_porta(par, par.size() - 1, Clientes.VIZINHO, nomes[i], r)
	return {paragens = par, base = 55, km = 36.0, remoto = true, txt = "Tens %d entregas. %s." % [REFEICOES, "; ".join(PackedStringArray(onde))]}
## tres encomendas da mesma loja: uma normal, uma com pressa e uma fragil, por ordem de caminho
func _gerar_encomenda(r: RandomNumberGenerator) -> Dictionary:
	var ks := LOJAS.keys(); var id: String = ks[r.rand_weighted(PackedFloat32Array(ks.map(func(k): return LOJAS[k].peso)))]; var q0: Dictionary = LOJAS[id]; var o := _loja(id); if o.is_empty(): return {}
	var l := _casas(r, o.p, ENCOMENDAS, 300, 2300); if l.is_empty(): return {}
	var niv: int = tr.carreira.nivel("encomenda"); var nomes := _baralhar(NOMES, r); var os := _baralhar(q0.o, r); var fs := _baralhar(RECEBE, r); var par: Array = [o, {p = o.p, nome = o.nome, passo = ("Faz as compras" if id != "co_lili" else "Vai buscar a roupa"), quem = q0.pega, fala = q0.fala}]
	var tp := _baralhar(["", "pressa" if r.randf() < .7 else "", "exigente" if niv >= 4 and r.randf() < .6 else "fragil"], r); var tem := []
	for i in l.size():
		var q: Dictionary = l[i]; var c: Array = [os[i], fs[i]]; if tp[i] != "": q.tipo = tp[i]; c = _novos({pressa = Clientes.PRESSA[id], fragil = Clientes.FRAGIL[id], exigente = Clientes.VALIOSA}[tp[i]], r, "encomenda")[0]; q.marca = _marca(c); tem.append("%s (%s)" % [c[0], Carreira.TIPOS[tp[i]].n])
		q.rua = q.nome; q.nome = "%s, %s" % [nomes[i], q.nome]; q.passo = "Entrega %d de %d: %s" % [i + 1, l.size(), c[0]]; q.leva = c[0]; q.quem = nomes[i]; q.fala = fala(c[1], nomes[i]); q.fecha = true; q.pega = 1; par.append(q)
	if niv >= 3 and r.randf() < .45:      # a ultima casa tem uma devolucao para a loja, paga a parte
		var f: Array = _baralhar(Clientes.TROCA, r)[0]; par[-1].fala += " " + f[0]; par.append({p = o.p, nome = o.nome, passo = "Devolução: leva de volta à loja", quem = q0.pega, fala = f[1], fecha = true, surpresa = true, pega = par.size() - 1, leva = "a devolução"})
	elif niv >= 2 and r.randf() < .55:
		var i: int = 2 + tp.find(""); _outra_porta(par, i, Clientes.AUSENTE, _baralhar(NOMES.filter(func(x): return not x in nomes.slice(0, 3)), r)[0], r)
	return {titulo = "Amazon Prime: " + q0.saco, paragens = par, base = 60, km = 37.0, remoto = true, txt = "Serviço novo: %s em %s, para %s.%s" % ["vai buscar encomendas de roupa" if id == "co_lili" else "faz as compras", o.nome, _lista(l.map(func(q): return "%s (%s)" % [q.get("quem", ""), q.get("rua", "")])), (" Atenção: %s." % _lista(tem)) if tem.size() else ""]}
func _gerar_ctt(r: RandomNumberGenerator) -> Dictionary:
	var o := _loja("ct_canedo"); if o.is_empty(): return {}
	var l := _casas(r, o.p, CARTAS, 120, 1500, 90); if l.is_empty(): return {}
	var niv: int = tr.carreira.nivel("ctt"); var nomes := _baralhar(NOMES, r); var cs := _novos(CARTA, r, "ctt"); var par: Array = [o]; var reg := 1 + r.randi() % 3; var re2 := 5 + r.randi() % 3; var pos := 4 if niv >= 3 and r.randf() < .7 else -1
	for i in l.size():
		var q: Dictionary = l[i]; var c: Array = cs[i]
		if i in [reg, re2]: q.tipo = "pressa"; c = _novos(Clientes.REGISTADA, r, "ctt")[0 if i == reg else 1]
		elif i == pos: q.tipo = "fragil"; c = _novos(Clientes.POSTAL, r, "ctt")[0]
		q.nome = "%s, %s" % [nomes[i], q.nome]; q.passo = "Carta %d de %d: %s" % [i + 1, CARTAS, c[0]]; q.leva = c[0]; q.quem = nomes[i]; q.fala = fala(c[1], nomes[i]); q.fecha = true; q.marca = _marca(c); q.pega = 0; par.append(q)
	if niv >= 2 and r.randf() < .6: var i: int = 1 + [0, 4 if pos < 0 else 0][r.randi() % 2]; if not par[i].has("tipo"): _outra_porta(par, i, Clientes.MUDOU, par[i].quem, r)
	return {paragens = par, base = 90, km = 34.0}
static func _lista(l: Array) -> String: return l[0] if l.size() == 1 else ", ".join(PackedStringArray(l.slice(0, -1))) + " e " + l[-1]

# ------------------------------------------------------------------ ciclo
## os trabalhos do dia: ha sempre um de cada tipo, e quando se acaba nasce outro
func novo_dia() -> void: feitos = {}; _avisado = {}; _refazer()
func _refazer() -> void: tr.lista = HORAS.keys().map(gerar).filter(func(m): return m.size() > 0)
func oferta(t: String) -> Dictionary: var l := tr.lista.filter(func(m): return m.t == t); return l[0] if l.size() else {}
## ao cair da noite e ao amanhecer mudam os clientes do taxi; o turno em curso nao se toca
func _troca_clientes() -> void:
	var m := oferta("taxi"); if m.is_empty() or m.noite == de_noite(p.hora) or tr.ativo.get("id", "") == m.id: return
	var k := gerar("taxi"); if k.is_empty(): m.noite = de_noite(p.hora)
	else: tr.lista[tr.lista.find(m)] = k
func acabou(t: String, a := {}) -> void:
	for q in a.get("paragens", []):      # lembra-se dos ultimos clientes, para nao voltarem logo, e avanca as historias dos habituais
		if q.get("fecha", false) and q.has("marca"): vistos[t] = (vistos.get(t, []) + [int(q.marca)]).slice(-LEMBRA)
		if q.has("historia"): historias[q.historia] = int(historias.get(q.historia, 0)) + 1
	feitos[t] = int(feitos.get(t, 0)) + 1; _avisado.erase(t); _t = -randf_range(60, 110); var m := gerar(t); tr.lista = tr.lista.filter(func(x): return x.t != t); if m.size(): tr.lista.append(m)
func impede(m: Dictionary) -> String: return "Acaba primeiro o que estás a fazer" if tr.ativo.size() or tr.fase != "" else "Com a GNR atrás não" if tr.missoes.perseguicao.ativa() else "Só das " + horario(m.t) if not aberto(m.t, p.hora) else ""
## aceitar pelo telemovel: as refeicoes e as encomendas chegam por mensagem, onde quer que se esteja
func aceitar(m: Dictionary) -> bool:
	if impede(m) != "": return false
	tr.iniciar_trabalho(m); return true
func passo(dt: float) -> void:
	_troca_clientes(); _t += dt; if _t < 6: return
	_t = 0; if tr.ativo.size() or tr.fase != "" or p.no_inicio or tr.missoes.perseguicao.ativa(): return
	for t in ["refeicao", "encomenda", "taxi", "ctt"]:
		if _avisado.has(t) or not aberto(t, p.hora): continue
		var m := oferta(t); if m.is_empty(): continue
		_avisado[t] = true; if feitos.get(t, 0) > 0 and not m.get("remoto", false): continue      # quem ja fez o turno sabe onde comeca o proximo
		tr.tele.avisar(REMETENTE[t], m.get("txt", {taxi = "Tenho clientes à espera de táxi. Passa por minha casa para começares o turno.", ctt = "Há oito cartas para distribuir. Começa no Ponto CTT de Canedo, até às 17:00."}.get(t, "")), {app = "servico", tipo = t}); _t = -40; return

# ------------------------------------------------------------------ o taxi parado dentro do portao da casa do Jorge
## um Mercedes dos do jogo, preto com o tejadilho verde. So se desenha ao perto
const MODELO_TAXI := "res://carros/w176"
func _montar_taxi() -> void:
	var o: Array = tr.lojas.filter(func(l): return l.id == "tx_jorge"); if o.is_empty() or not o[0].f.has("carro"): return
	var c: Array = Locais.lugar(p.mundo.info, {id = "tx_carro", p = o[0].f.carro}); var b := Basis(Vector3.UP, c[2]); var h := func(x: float, z: float) -> float: var q := b * Vector3(x, 0, z); return p.mundo.altura(c[0] + q.x, c[1] + q.z)
	var f: float = (h.call(-.77, -1.36) + h.call(.77, -1.36)) / 2; var t: float = (h.call(-.77, 1.36) + h.call(.77, 1.36)) / 2; var e: float = (h.call(-.77, -1.36) + h.call(-.77, 1.36)) / 2; var d: float = (h.call(.77, -1.36) + h.call(.77, 1.36)) / 2
	var z := (b * Vector3(0, 0, 2.72) + Vector3.UP * (t - f)).normalized(); var y := z.cross(b * Vector3(1.54, 0, 0) + Vector3.UP * (d - e)).normalized()      # assenta nas quatro rodas
	_taxi = StaticBody3D.new(); _taxi.collision_layer = 2; _taxi.collision_mask = 0; _taxi.transform = Transform3D(Basis(y.cross(z), y, z), Vector3(c[0], (f + t) / 2 + .07, c[1]))      # o patio de tijoleira fica 6 cm acima do terreno
	var cs := CollisionShape3D.new(); var fo := BoxShape3D.new(); fo.size = Vector3(1.8, 1.3, 4.25); cs.shape = fo; cs.position.y = .78; _taxi.add_child(cs); add_child(_taxi)
func vestir_taxi() -> void:
	if _taxi == null or _taxi.get_child_count() > 1: return
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(MODELO_TAXI + "/dados.json")); var cena: Node3D = load(MODELO_TAXI + "/" + j.modelo).instantiate(); var pinta := _pintura(); var r0: Node3D = cena.find_child("roda", true, false); _taxi.add_child(cena)
	for n in ["interior", "volante", "ponteiro_rpm", "ponteiro_vel"]: var it := cena.find_child(n, true, false); if it: it.visible = n != "interior" and it.visible
	for i in 4: var e := i % 2 == 0; var k := r0.duplicate(); _taxi.add_child(k); k.position = Vector3((-1 if e else 1) * j.via * .5, j.raio, (-1 if i < 2 else 1) * j.eixos * .5); k.rotation.y = PI if e else 0.0
	r0.visible = false
	for mi in _taxi.find_children("*", "MeshInstance3D", true, false):
		mi.visibility_range_end = 140; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		for s in mi.mesh.get_surface_count(): if mi.mesh.surface_get_material(s) and mi.mesh.surface_get_material(s).resource_name == "pintura": mi.set_surface_override_material(s, pinta)
	var y := 1.445; var w: Mundo = p.mundo; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)      # a lanterna do tejadilho, com a base preta
	w._prim(st, w._cx(Vector3(.50, .03, .17)), Transform3D(Basis(), Vector3(0, y, .05)), Color(.03, .03, .03)); w._prim(st, w._cx(Vector3(.44, .13, .11)), Transform3D(Basis(), Vector3(0, y + .075, .05)), Color(.96, .93, .78)); w._prim(st, w._cx(Vector3(.46, .02, .13)), Transform3D(Basis(), Vector3(0, y + .145, .05)), Color(.03, .03, .03))
	_lanterna = StandardMaterial3D.new(); _lanterna.vertex_color_use_as_albedo = true; _lanterna.vertex_color_is_srgb = true; _lanterna.roughness = .35; _lanterna.emission_enabled = true; _lanterna.emission = Color(1, .86, .50); _lanterna.emission_energy_multiplier = 0
	var l := MeshInstance3D.new(); l.mesh = st.commit(); l.material_override = _lanterna; l.visibility_range_end = 140; l.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; _taxi.add_child(l)
	for s in [-1.0, 1.0]: var x := Label3D.new(); x.text = "TÁXI"; x.font_size = 48; x.pixel_size = .0022; x.outline_size = 0; x.modulate = Color(.02, .02, .02); x.position = Vector3(0, y + .075, .05 + .058 * s); x.rotation.y = 0.0 if s > 0 else PI; x.visibility_range_end = 60; _taxi.add_child(x)
var _lanterna: StandardMaterial3D
## preto com o tejadilho verde-claro, as cores dos taxis portugueses
static func _pintura() -> ShaderMaterial: var m := ShaderMaterial.new(); m.shader = load("res://shaders/taxi.gdshader"); return m
func _process(_dt: float) -> void: if _lanterna: _lanterna.emission_energy_multiplier = .9 * p.mundo.noite

func guardar() -> Dictionary: return {feitos = feitos, avisado = _avisado.keys(), vistos = vistos, historias = historias}
func ler(j: Variant) -> void:
	vistos = {}; historias = {}
	if j is Dictionary:
		for t in HORAS: if j.get("vistos") is Dictionary and j.vistos.get(t) is Array: vistos[t] = j.vistos[t].map(func(x): return int(x))
		if j.get("historias") is Dictionary: for h in Clientes.HABITUAIS: if j.historias.has(h.nome): historias[h.nome] = clampi(int(j.historias[h.nome]), 0, h.ep.size())
		for t in HORAS: if j.get("feitos", {}).has(t): feitos[t] = int(j.feitos[t])
		for t in j.get("avisado", []): _avisado[t] = true
	_refazer()
