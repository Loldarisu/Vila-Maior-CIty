class_name Turnos extends Node3D
## Os quatro trabalhos do dia a dia, pedidos pelo dono do projeto em 31/12/2026: taxista, refeicoes, encomendas e cartas. Escolhem-se os clientes e as moradas; o dinheiro, o GPS e o trabalho em curso (tr.ativo) ficam no Trabalhos.
## Clientes inventados, so com o nome proprio. As moradas sao as do mapa. Cada paragem traz o que se faz la: passo (o objetivo no ecra), quem e fala (o que dizem quando se chega) e tempo (segundos para la chegar com gorjeta).
const HORAS := {taxi = Vector2(0, 24), refeicao = Vector2(19, 2), encomenda = Vector2(7, 20), ctt = Vector2(8, 17)}
const TITULO := {taxi = "Turno de táxi", refeicao = "Uber Eats: 3 entregas", encomenda = "Amazon Prime", ctt = "Volta dos CTT"}
const REMETENTE := {taxi = "Jorge Taxista", refeicao = "Uber Eats", encomenda = "Amazon Prime", ctt = "Ponto CTT Canedo"}
const REGRA := {taxi = "Começa em casa do Jorge, em Vila Maior, a qualquer hora. Vai buscar cada cliente e leva-o ao destino, com calma. O turno acaba ao fim de 4.", refeicao = "São três pedidos. Vai buscar cada um ao restaurante e entrega-o antes que arrefeça.", encomenda = "Vai buscar as encomendas à loja e entrega-as em três casas.", ctt = "Começa no Ponto CTT de Canedo. São 8 cartas para 8 casas."}
const CLIENTES := 4; const CARTAS := 8; const REFEICOES := 3; const ENCOMENDAS := 3; const PERTO := 9.0
const NOMES := ["Amélia", "Rosa", "Joaquim", "Fernanda", "Beatriz", "Alberto", "Lurdes", "Rui", "Sónia", "Manuel", "Teresa", "Diogo", "Conceição", "Hélder", "Inês", "Abílio", "Graça", "Tomás", "Celeste", "Vítor", "Márcia", "Armindo", "Patrícia", "Nuno", "Olinda", "Filipe", "Daniela", "Américo"]
const HOMENS := ["Joaquim", "Alberto", "Rui", "Manuel", "Diogo", "Hélder", "Abílio", "Tomás", "Vítor", "Armindo", "Nuno", "Filipe", "Américo"]      # nas falas, {o} passa a "o" ou "a" conforme quem fala
static func fala(t: String, nome: String) -> String: return t.replace("{o}", "o" if nome in HOMENS else "a")
## taxi. de e para: um sitio de SITIOS ou "" para uma casa do mapa. pede: ao entrar; fim: ao sair
const SITIOS := {igreja_vm = ["Parque da igreja, Vila Maior", -1720, 30], escola_vm = ["Escola de Vila Maior", -1589, 256], centro = ["Centro social de Vila Maior", -1503, -3], campo = ["Campo de futebol de Vila Maior", -1435, -135], igreja_c = ["Igreja de Canedo", 38, -12], piscina = ["Piscina de Canedo", 15, -385], gnr = ["Posto da GNR de Canedo", 452, -236], valadas = ["Estádio das Valadas, Canedo", 1784, -99], igreja_l = ["Praça da igreja de Lobão", -1946, 2632], estadio_l = ["Estádio de Lobão", -1590, 1477], casal = ["Restaurante Casal, Gião", -1191, 1104], industrial = ["Rua da Zona Industrial", -825, -155], luzia = ["Capela de Santa Luzia", -502, -1305], bar = ["Jardim Bar, Canedo", 221, 88], papillon = ["Café Papillon, Vila Maior", -1608, -107]}
const VIAGENS := [
	{de = "", para = "igreja_c", pede = "Leve-me à igreja de Canedo, que a minha neta casa hoje e as alianças vão no meu bolso!", fim = "Cheguei antes da noiva. Fique com o troco."},
	{de = "", para = "gnr", pede = "Para o posto da GNR. Calma, só vou levantar uma carteira que perdi na feira.", fim = "Se lá dentro estiver o dinheiro também, pago-lhe um café."},
	{de = "", para = "piscina", pede = "Para a piscina, se faz favor. Tenho hidroginástica e a professora fecha a porta a quem chega tarde.", fim = "Hoje não fico à porta. Obrigad{o}!"},
	{de = "escola_vm", para = "", pede = "Sou auxiliar na escola e o meu carro não pegou. Leva-me a casa?", fim = "É aqui mesmo. Amanhã venho de autocarro."},
	{de = "", para = "valadas", pede = "Estádio das Valadas! O meu rapaz joga hoje e disse-lhe que não faltava.", fim = "Ainda não começou. Hoje há golo, vai ver."},
	{de = "industrial", para = "", pede = "Saí agora do turno e estou de pé desde as seis. Para casa, e sem lombas, se puder ser.", fim = "Sofá, aí vou eu."},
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
	{de = "industrial", para = "", pede = "Acabou agora o meu turno na fábrica. Para casa, devagarinho, que vou de olhos fechados.", fim = "Já? Nem dei pelas curvas. Até amanhã."},
	{de = "", para = "industrial", pede = "Entro no turno da noite e o meu carro não pegou. Zona Industrial, se faz favor!", fim = "Ainda vou a tempo de picar o ponto. Obrigad{o}!"},
	{de = "casal", para = "", pede = "O jantar esticou-se e já não há autocarro. Leva-me a casa?", fim = "Não diga a que horas cheguei, está bem?"},
	{de = "", para = "gnr", pede = "Para o posto da GNR. O meu filho esqueceu-se de encher o depósito e ficou lá à espera.", fim = "Lá está ele, com cara de caso. Obrigad{o}."},
	{de = "papillon", para = "", pede = "O café fechou e a sueca ficou a meio. Para casa, antes que peçam a desforra.", fim = "Ganhei três euros e gastei-os no táxi. Valeu a pena."},
	{de = "", para = "centro", pede = "Faço a noite no centro social. Vá pela rua mais iluminada, por favor.", fim = "Agora começa o meu dia. Boa noite para si!"},
	{de = "estadio_l", para = "", pede = "O treino acabou tarde e a boleia já foi. Cheiro a balneário, peço desculpa.", fim = "Abra os vidros no caminho de volta. Obrigad{o}!"},
	{de = "", para = "bar", pede = "Deixei as chaves de casa em cima da mesa do Jardim Bar. Depressa, antes que apaguem a luz!", fim = "Ainda há luz! Salvou-me a noite."},
	{de = "igreja_l", para = "", pede = "O ensaio do coro acabou agora. Se me ouvir cantar baixinho, não ligue.", fim = "Afinei a viagem toda. Boa noite!"},
	{de = "campo", para = "", pede = "O jogo dos casados contra os solteiros foi até às tantas. Perdi, e dói-me tudo.", fim = "Amanhã ninguém me levanta. Obrigad{o}."},
	{de = "", para = "casal", pede = "Lavo a loiça no Restaurante Casal e hoje há um casamento. Vou a pé e chego amanhã.", fim = "Ouve-se a música daqui. Vai ser uma noite comprida."}]
static func de_noite(h: float) -> bool: return h >= 20.5 or h < 6.5
## refeicoes: o prato vem de um restaurante a serio do mapa, por isso cada um tem os seus
const PRATOS := {re_rampinha = ["duas doses de cozido", "bacalhau para dois", "uma travessa de rojões", "sopa e um bife da casa"], re_mosteiro = ["polvo à lagareiro", "uma francesinha com ovo", "posta com batata a murro", "dois bacalhaus com natas"], re_casal = ["vitela assada", "arroz de cabidela", "duas francesinhas", "lulas grelhadas"], re_casavelha = ["picanha para três", "bacalhau à casa", "bife à portuguesa", "arroz de marisco"], re_terraco = ["duas pizas", "três hambúrgueres", "tostas mistas e uma salada", "uma tábua de petiscos"], re_refugio = ["francesinha especial", "dois pregos no pão", "um bitoque com ovo", "asinhas e batatas"], ch_mourinho = ["um frango com piripíri", "frango e batata frita", "meio frango e arroz", "dois frangos para a família"], ch_estrela = ["um frango sem picante", "costelinhas grelhadas", "frango e salada", "dois frangos e um saco de batatas"], ch_churrasco = ["um frango bem tostado", "entremeada e arroz", "frango com molho à parte", "dois frangos para um aniversário"]}
const COMER := ["Que cheirinho! Ainda vem quente.", "Mesmo a tempo: a mesa já está posta.", "Boa noite! Os miúdos já rondavam o frigorífico.", "Hoje ninguém cozinha nesta casa. Obrigad{o}!", "Chegou antes da novela. Impecável.", "Deixe cá ver... não falta nada. Bom trabalho!", "Estava quase a fazer uma sandes. Obrigad{o}!", "Entornou? Não? Então cinco estrelas."]
const LOJAS := {co_lili = {peso = 6, pega = "Lilistore", saco = "roupa", o = ["um vestido para um batizado", "dois pijamas de criança", "um casaco de malha", "umas calças com a bainha feita", "uma camisa para uma entrevista", "um conjunto de bebé", "uma saia plissada", "um lenço para oferecer"], fala = "Aqui estão os sacos da roupa, cada um com o nome do cliente. Não os troque!"},
	co_super = {peso = 2, pega = "Intermarché", saco = "compras", o = ["as compras da semana", "leite, pão e ovos", "fraldas e papas", "um saco de batatas e cebolas", "ração para o gato", "água e fruta"], fala = "As compras estão separadas por cliente. Os ovos vão por cima, atenção às curvas."},
	co_asia = {peso = 2, pega = "Ásia Shopping", saco = "coisas para a casa", o = ["pilhas e uma lâmpada", "um estendal", "enfeites para uma festa", "capas para o telemóvel", "vasos para a varanda", "um guarda-chuva e umas pantufas"], fala = "Três sacos, está tudo pago. O estendal é que vai de lado."}}
const RECEBE := ["Era mesmo isto. Obrigad{o}!", "Já? Encomendei hoje de manhã!", "Pode deixar aí à porta, que eu já desço.", "Assino onde? Ah, já não é preciso assinar.", "Boa! Mesmo a tempo da festa.", "O cão ladra mas não morde. Obrigad{o}!", "Serve! Digo eu, que ainda não abri.", "Fale baixo, que é surpresa."]
const CARTA := [["a conta da luz", "Outra vez? Ainda agora paguei a do mês passado."], ["um postal de França", "É do meu irmão! Escreve sempre em agosto e chega sempre em dezembro."], ["uma carta registada", "Registada? Espero que sejam boas notícias."], ["o cartão do cidadão", "Finalmente. A fotografia é que não há volta a dar."], ["uma carta do banco", "Se for para me dar dinheiro, abra já."], ["um convite de casamento", "Mais um. Lá se vai o subsídio."], ["a revista das palavras cruzadas", "A minha companhia da semana!"], ["uma carta da escola", "Vou abri-la já, antes que o rapaz a veja."], ["um aviso da água", "Esta eu já esperava. Obrigad{o}."], ["uma carta escrita à mão", "Já ninguém escreve assim. Conheço esta letra."], ["o vale da reforma", "É a melhor visita do mês."], ["um catálogo de sementes", "Este ano é que as abóboras ganham o prémio."]]

var p; var tr: Trabalhos; var feitos := {}; var _avisado := {}; var _t := 0.0; var _taxi: Node3D; var _moradas: Array = []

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
			q.tempo = L / (10.5 if t == "refeicao" else 9.0) + 35; m.dist += L
		if m.dist <= 0: continue
		m.pag = int(round((m.base + m.km * m.dist / 1000.0) / 5.0)) * 5; m.tempo = m.paragens.slice(1).reduce(func(a, q): return a + q.tempo, 0.0); m.xp = 25 + int(m.dist / 120); m.erase("base"); m.erase("km"); return m
	return {}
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

func _gerar_taxi(r: RandomNumberGenerator) -> Dictionary:
	var o := _loja("tx_jorge"); if o.is_empty(): return {}
	var par: Array = [o]; var nomes := _baralhar(NOMES, r); var c: Vector3 = o.p; var vs := _baralhar(NOITE if de_noite(p.hora) else VIAGENS, r)
	for v in vs:
		if par.size() == 1 + CLIENTES * 2: break
		var a := _sitio(SITIOS[v.de]) if v.de != "" else {}; var b := _sitio(SITIOS[v.para]) if v.para != "" else {}
		if v.de == "":
			var l := _casas(r, c, 1, 150, 900); if l.is_empty(): continue
			a = l[0]
		if a.is_empty(): continue
		if v.para == "":
			var l := _casas(r, a.p, 1, 500, 1700); if l.is_empty(): continue
			b = l[0]
		if b.is_empty() or a.p.distance_to(b.p) < 500 or a.p.distance_to(b.p) > 2500 or a.p.distance_to(c) > 1900: continue
		var k := (par.size() + 1) / 2; var q: String = nomes[k]
		a.passo = "Cliente %d de %d: vai buscar %s" % [k, CLIENTES, q]; a.quem = q; a.fala = fala(v.pede, q); b.passo = "Cliente %d de %d: leva %s" % [k, CLIENTES, q]; b.quem = q; b.fala = fala(v.fim, q); b.fecha = true; par.append(a); par.append(b); c = b.p
	return {paragens = par, base = 60, km = 32.0} if par.size() == 1 + CLIENTES * 2 else {}
## tres pedidos, cada um do seu restaurante quando ha outros perto: vai-se a um, entrega-se, e segue-se para o seguinte
func _gerar_refeicao(r: RandomNumberGenerator) -> Dictionary:
	var ks := _baralhar(PRATOS.keys(), r); var c := _loja(ks[0]).get("p", Vector3.INF) as Vector3; if c == Vector3.INF: return {}
	var perto := ks.filter(func(k): return _loja(k).size() > 0 and _loja(k).p.distance_to(c) < 1900); var nomes := _baralhar(NOMES, r); var fs := _baralhar(COMER, r); var par: Array = []; var onde: Array = []; var usadas: Array = []
	for i in REFEICOES:
		var id: String = perto[i % perto.size()]; var o := _loja(id); var l := _casas(r, o.p, 1, 250, 1300).filter(func(q): return usadas.all(func(u): return u.distance_to(q.p) > 80)); if l.is_empty(): return {}
		var ps := _baralhar(PRATOS[id], r); var q: Dictionary = l[0]; usadas.append(q.p); if par.is_empty(): par.append({p = o.p, nome = o.nome})
		par.append({p = o.p, nome = o.nome, passo = "Pedido %d de %d: vai buscar %s" % [i + 1, REFEICOES, ps[0]], quem = o.nome, fala = ["Pedido da Uber Eats? Está aqui, ainda a fumegar.", "Saiu agora da cozinha. Leve-o direito!", "É este saco. O molho vai à parte."][i]})
		q.rua = q.nome; q.nome = "%s, %s" % [nomes[i], q.nome]; q.passo = "Entrega %d de %d: %s" % [i + 1, REFEICOES, ps[0]]; q.quem = nomes[i]; q.fala = fala(fs[i], nomes[i]); q.fecha = true; par.append(q); onde.append("%s, para %s (%s)" % [o.nome, nomes[i], q.rua])
	return {paragens = par, base = 55, km = 40.0, remoto = true, txt = "Tens %d entregas. %s." % [REFEICOES, "; ".join(PackedStringArray(onde))]}
func _gerar_encomenda(r: RandomNumberGenerator) -> Dictionary:
	var ks := LOJAS.keys(); var id: String = ks[r.rand_weighted(PackedFloat32Array(ks.map(func(k): return LOJAS[k].peso)))]; var q0: Dictionary = LOJAS[id]; var o := _loja(id); if o.is_empty(): return {}
	var l := _casas(r, o.p, ENCOMENDAS, 300, 2300); if l.is_empty(): return {}
	var nomes := _baralhar(NOMES, r); var os := _baralhar(q0.o, r); var fs := _baralhar(RECEBE, r); var par: Array = [o, {p = o.p, nome = o.nome, passo = ("Faz as compras" if id != "co_lili" else "Vai buscar a roupa"), quem = q0.pega, fala = q0.fala}]
	for i in l.size(): var q: Dictionary = l[i]; q.rua = q.nome; q.nome = "%s, %s" % [nomes[i], q.nome]; q.passo = "Entrega %d de %d: %s" % [i + 1, l.size(), os[i]]; q.quem = nomes[i]; q.fala = fala(fs[i], nomes[i]); q.fecha = true; par.append(q)
	return {titulo = "Amazon Prime: " + q0.saco, paragens = par, base = 60, km = 40.0, remoto = true, txt = "Serviço novo: %s em %s, para %s." % ["vai buscar encomendas de roupa" if id == "co_lili" else "faz as compras", o.nome, _lista(l.map(func(q): return "%s (%s)" % [q.quem, q.rua]))]}
func _gerar_ctt(r: RandomNumberGenerator) -> Dictionary:
	var o := _loja("ct_canedo"); if o.is_empty(): return {}
	var l := _casas(r, o.p, CARTAS, 120, 1500, 90); if l.is_empty(): return {}
	var nomes := _baralhar(NOMES, r); var cs := _baralhar(CARTA, r); var par: Array = [o]
	for i in l.size(): var q: Dictionary = l[i]; q.nome = "%s, %s" % [nomes[i], q.nome]; q.passo = "Carta %d de %d: %s" % [i + 1, CARTAS, cs[i][0]]; q.quem = nomes[i]; q.fala = fala(cs[i][1], nomes[i]); q.fecha = true; par.append(q)
	return {paragens = par, base = 90, km = 36.0}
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
func acabou(t: String) -> void:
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

func guardar() -> Dictionary: return {feitos = feitos, avisado = _avisado.keys()}
func ler(j: Variant) -> void:
	if j is Dictionary:
		for t in HORAS: if j.get("feitos", {}).has(t): feitos[t] = int(j.feitos[t])
		for t in j.get("avisado", []): _avisado[t] = true
	_refazer()
