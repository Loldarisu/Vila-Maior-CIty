class_name Carreira extends RefCounted
## Como correu cada trabalho e o que isso vale: dificuldade, estrelas de cada cliente, bonus, descontos, estatisticas e niveis de cada oficio. Pedido pelo dono do projeto em 01/01/2027.
## O dinheiro, o GPS e a paragem em curso continuam no Trabalhos; quem sao os clientes esta em turnos.gd; as missoes das oficinas em encomendas.gd.
## Cada paragem que conta (fecha) pode trazer: tipo (de TIPOS), vale (euros), partiu (a mercadoria partiu-se), pega (paragem onde se recolheu). Sem eles, num jogo antigo, vale tudo como cliente normal.
## vel e folga fazem o tempo para a gorjeta; paga multiplica o preco; suave: nao gosta de solavancos; parte: um embate estraga.
const TIPOS := {
	normal = {n = "", paga = 1.0, vel = 9.0, folga = 35.0, dica = ""},
	desvio = {n = "com paragem", paga = 1.1, vel = 9.0, folga = 40.0, dica = ""},
	pressa = {n = "com pressa", paga = 1.25, vel = 11.0, folga = 30.0, dica = "Está com pressa"},
	calma = {n = "com calma", paga = 1.2, vel = 8.0, folga = 45.0, suave = true, dica = "Sem travagens nem curvas bruscas"},
	fragil = {n = "frágil", paga = 1.25, vel = 9.0, folga = 40.0, parte = true, dica = "Frágil: não batas"},
	longe = {n = "viagem longa", paga = 1.15, vel = 10.0, folga = 45.0, dica = ""},
	exigente = {n = "exigente", paga = 1.6, vel = 10.5, folga = 35.0, suave = true, parte = true, dica = "Exigente: depressa, suave e sem bater"}}
## g na horizontal a partir dos quais conta como brusco: quem pede calma nota mais cedo. ABALO: parte do tempo da viagem que se pode passar assim antes de perder uma estrela (4 segundos em cada 100) e duas
## Medido com o piloto do teste "turnos conduzir": a 48 km/h passa com um cliente normal, e com um que pede calma so se travar com antecedencia
const BRUSCO := .85; const BRUSCO_SUAVE := .65; const ABALO := [.04, .09]; const TOQUE := [.02, .12]; const ESTRAGA := .035
const OFICIOS := ["taxi", "refeicao", "encomenda", "ctt"]; const MAX_NIVEL := 5; const PONTOS := [0, 2, 6, 12, 20]; const AUMENTO := .04      # cada nivel paga mais 4 %
const NOME := {taxi = "Taxista", refeicao = "Uber Eats", encomenda = "Amazon Prime", ctt = "CTT", peca = "Missões das oficinas"}
const POSTO := {taxi = ["À experiência", "Motorista", "De confiança", "Número um da praça", "Lenda do táxi"], refeicao = ["Saco emprestado", "Estafeta", "Chega sempre quente", "Favorito da cozinha", "Cinco estrelas"], encomenda = ["Ajudante", "Distribuidor", "Mãos seguras", "Entregas difíceis", "Nada se perde"], ctt = ["Substituto", "Carteiro", "Sabe as ruas de cor", "Carteiro da terra", "Chefe da volta"]}
## o que muda ao chegar a cada nivel, alem do pagamento
const NOVO := {taxi = {2: "Há clientes habituais e quem peça uma paragem pelo caminho.", 3: "O último cliente pode querer uma viagem longa.", 4: "Aparecem clientes exigentes, que pagam muito melhor."}, refeicao = {2: "Há clientes que mudam de casa à última hora.", 3: "Aparecem jantares exigentes, que pagam muito melhor."}, encomenda = {2: "Nem sempre o cliente está em casa.", 3: "Há devoluções para levar de volta à loja.", 4: "Aparecem encomendas valiosas, que pagam muito melhor."}, ctt = {2: "Há cartas para quem já mudou de morada.", 3: "Há encomendas postais frágeis."}}
const SERIE := .03; const SERIE_MAX := 5; const BOM := 4.5      # bons servicos seguidos: mais 3 % cada um, ate 15 %
## o que dizem os clientes quando corre mal: no taxi e nas entregas
const QUEIXA := {
	atraso = [["Cheguei tarde. Da próxima saio de casa ontem.", "Já lá estão todos. Enfim, cá estamos.", "O relógio andou mais depressa do que nós.", "Podia ter vindo a pé, sabe?"], ["Pensei que já não vinha.", "Estava a ver que tinha de ir eu buscar.", "Mais vale tarde, dizem. Não sei quem.", "Já tinha desistido de espreitar à janela."]],
	abalo = [["Deixe-me só respirar um bocadinho. Que viagem!", "O meu estômago ficou na última curva.", "Isto é um táxi ou um rali?", "Vou a pé para casa da próxima vez."], ["Isto vem tudo às voltas lá dentro.", "Andou aos saltos com isto?", "Abro já, a ver como ficou. Hum...", "Parece que isto veio a rebolar."]],
	dano = [["Aquilo foi um muro? Eu vi um muro.", "Não digo nada a ninguém, mas bateu.", "Trago o coração nas mãos."], ["Ouvi o barulho daqui. Está bem?", "O seu carro está pior do que a caixa.", "Bateu por minha causa? Ora essa."]],
	multa = [["A multa não fui eu, pois não?", "Fiquei na fotografia do radar?"], ["Vi o clarão daqui. Foi multa?", "Tanta pressa para apanhar uma multa."]],
	partiu = [["Partiu-se tudo! Não lhe pago isto."], ["Isto vem partido. Assim não fico com ele.", "Ouve-se chocalhar. Leve de volta, por favor.", "Estava inteiro quando o comprei. Não pago."]]}
const MOTIVO := {atraso = "atraso", abalo = "condução brusca", dano = "embate", multa = "multa", partiu = "mercadoria partida"}
var p; var tr: Trabalhos; var por := {}      # por["taxi"] = {n, km, ganho, estrelas, avaliados, serie, melhor, pts, largados}

func preparar(principal, trab: Trabalhos) -> void: p = principal; tr = trab; p.policia.multado.connect(_multa)
static func tipo(q: Dictionary) -> Dictionary: return TIPOS.get(q.get("tipo", "normal"), TIPOS.normal)
static func _vazio() -> Dictionary: return {n = 0, km = 0.0, ganho = 0, estrelas = 0.0, avaliados = 0, serie = 0, melhor = 0, pts = 0, largados = 0}
func de(t: String) -> Dictionary:
	if not por.has(t): por[t] = _vazio()
	return por[t]
static func nivel_de(pts: int) -> int: return PONTOS.filter(func(x): return pts >= x).size()
func nivel(t: String) -> int: return nivel_de(de(t).pts) if t in OFICIOS else 1
func posto(t: String) -> String: return POSTO[t][nivel(t) - 1]
func aumento(t: String) -> float: return 1.0 + AUMENTO * (nivel(t) - 1)
static func dificuldade(x: float) -> String: return "Fácil" if x < 1.08 else "Média" if x < 1.2 else "Difícil"
static func estrelas(x: float) -> String: return ("%.1f" % x).replace(".", ",")
func media(t: String) -> String: var d := de(t); return estrelas(d.estrelas / d.avaliados) if d.avaliados > 0 else "-"

# ------------------------------------------------------------------ durante o trabalho
## ao comecar, e de cada vez que alguem entra ou sai do carro: a partir daqui conta para o seguinte
func comecar_troco() -> void: var m := tr.ativo; m.dano_q = p.carro.dano; m.multas_q = 0; tr.brusco = 0
func _multa(_a: String, _b: String) -> void:
	if tr.em_trabalho(): tr.ativo.multas_q = int(tr.ativo.get("multas_q", 0)) + 1; tr.ativo.multas = int(tr.ativo.get("multas", 0)) + 1
## a paragem que fecha a entrega em curso (a seguinte pode ser so uma paragem pelo caminho)
func alvo() -> Dictionary:
	var l: Array = tr.ativo.paragens
	for i in range(tr.etapa, l.size()): if l[i].get("fecha", false): return l[i]
	return l[-1]
## ja se leva alguem ou alguma coisa no carro
func carregado(q: Dictionary) -> bool: return tr.etapa > int(q.get("pega", 0))
## segundos de brusquidao que o cliente ja leva, a dividir pelo tempo previsto da viagem dele
func abalo() -> float:
	var l: Array = tr.ativo.paragens; var i := l.find(alvo()); var t: float = l[i].get("tempo", 60.0)
	while i > 1 and l[i - 1].get("meio", false): i -= 1; t += l[i].tempo
	return tr.brusco / maxf(t, 30)
var aperta := 0.0      # o que falta para deixar de mostrar que se foi brusco agora mesmo
func toque() -> float: return p.carro.dano - minf(float(tr.ativo.get("dano_q", tr.dano0)), p.carro.dano)
func sentir(dt: float) -> void:
	var m := tr.ativo; var q := alvo(); var k := tipo(q); if p.carro.dano < float(m.get("dano_q", 0.0)): m.dano_q = p.carro.dano      # reparou pelo caminho
	if not carregado(q) and m.t != "peca": return
	var su: bool = k.get("suave", false) or m.t == "peca"; aperta = maxf(0, aperta - dt)
	if (m.t == "taxi" or su) and Vector2(p.carro.acel_g.x, p.carro.acel_g.z).length() > (BRUSCO_SUAVE if su else BRUSCO): tr.brusco += dt; aperta = 1.5
	if toque() > ESTRAGA and m.t != "taxi":      # parte tudo o que for fragil e ja va no carro
		for i in range(tr.etapa, m.paragens.size()):
			var x: Dictionary = m.paragens[i]; if x.get("partiu", false) or not x.get("fecha", false) or not tipo(x).get("parte", false) or not carregado(x): continue
			x.partiu = true; tr.aviso.emit("Partiu-se: %s" % x.get("leva", "a encomenda"))
## fecha uma entrega: estrelas, gorjeta e cortes. Devolve o que o cliente diz
func fechar(q: Dictionary, parte: float) -> String:
	var m := tr.ativo; var k := tipo(q); var nota := 5; var mal := ""; var f := clampf(-tr.resta / q.tempo, 0, 1) if tr.resta < 0 else 0.0; var ab := abalo(); var tq := toque()
	if int(m.get("multas_q", 0)) > 0: nota -= 1; mal = "multa"
	if ab > ABALO[0]: nota -= 2 if ab > ABALO[1] else 1; mal = "abalo"
	if tq > TOQUE[0]: nota -= 2 if tq > TOQUE[1] else 1; mal = "dano"
	if f > 0: nota -= 2 if f > .25 else 1; mal = "atraso"; m.corte += parte * minf(.4, f * .5); m.tarde = int(m.get("tarde", 0)) + 1
	if q.get("partiu", false): nota = 1; mal = "partiu"; m.corte += parte - (parte * minf(.4, f * .5)); m.estragos = int(m.get("estragos", 0)) + 1
	nota = maxi(nota, 1); m.notas = m.get("notas", []) + [nota]
	if mal != "": var ms: Dictionary = m.get("motivos", {}); ms[mal] = int(ms.get(mal, 0)) + 1; m.motivos = ms
	if nota >= 4 and f <= 0: m.gorj += parte * .3 * clampf(tr.resta / q.tempo * 2, 0, 1) * (1.0 if nota == 5 else .5)
	if mal == "": return q.get("fala", "")
	var l: Array = QUEIXA[mal][0 if m.t == "taxi" else 1]; return l[absi(hash([m.id, tr.etapa])) % l.size()]

# ------------------------------------------------------------------ no fim
## faz as contas de um turno: {linhas, pag, extra, xp, media}. 'pag' ja vem com os cortes
func contas(m: Dictionary, pag: int) -> Dictionary:
	var t: String = m.t; var ns: Array = m.get("notas", []); var md: float = ns.reduce(func(a, b): return a + float(b), 0.0) / ns.size() if ns.size() else 5.0; var d := de(t); var li := []; var extra := 0
	var bon := []
	if p.carro.dano - tr.dano0 < .005 and int(m.get("estragos", 0)) == 0: bon.append(["Bónus: nem um risco", .05])
	if int(m.get("tarde", 0)) == 0: bon.append(["Bónus: sempre a horas", .05])
	if md >= 5: bon.append(["Bónus: todos contentes", .10])
	if d.serie > 0 and md >= BOM: bon.append(["Série de %d bons serviços" % (d.serie + 1), SERIE * mini(d.serie, SERIE_MAX)])
	for b in bon: var x := int(round(pag * b[1])); if x > 0: extra += x; li.append([b[0], "+" + Trabalhos.eur(x)])
	var ms: Dictionary = m.get("motivos", {}); var porque := ms.keys(); porque.sort_custom(func(a, b): return ms[a] > ms[b])
	li.append(["Avaliação" + (" (%s)" % MOTIVO[porque[0]] if porque.size() else ""), estrelas(md) + " de 5"]); return {linhas = li, extra = extra, media = md, xp = int(round(int(m.xp) * (.5 + .1 * md)))}
## guarda o trabalho nas estatisticas e devolve a linha da promocao, se houver
func somar(m: Dictionary, total: int, md: float) -> Array:
	var t: String = m.t; var d := de(t); var n0 := nivel(t); d.n += 1; d.km += float(m.dist) / 1000.0; d.ganho += total
	if t == "peca": return []
	d.estrelas += md; d.avaliados += 1; d.serie = d.serie + 1 if md >= BOM else 0; d.melhor = maxi(d.melhor, d.serie); d.pts += 2 if md >= BOM else 1 if md >= 3 else 0
	var n1 := nivel(t); if n1 == n0: return []
	tr.tele.avisar(Turnos.REMETENTE[t], "Subiste a \"%s\". %s Passas a receber mais %d %%." % [posto(t), NOVO[t].get(n1, "Estou contente contigo." if t == "taxi" else "Bom trabalho."), roundi((aumento(t) - 1) * 100)], {app = "carreira"}); return [["Promoção", posto(t)]]
## largar a meio, ja com gente ou mercadoria no carro, acaba a serie e custa um ponto (sem descer de nivel)
func largou(m: Dictionary) -> String:
	if not m.t in OFICIOS or tr.etapa < 2: return "Desististe"
	var d := de(m.t); d.largados += 1; d.serie = 0; d.pts = maxi(PONTOS[nivel(m.t) - 1], d.pts - 1); return "Desististe. Quem estava à espera não gostou"
func total() -> Dictionary:
	var r := {n = 0, km = 0.0, ganho = 0}
	for t in por: for k in r: r[k] += por[t][k]
	return r

# ------------------------------------------------------------------ o que se ve a conduzir: [texto, estado] com 1 cumprido ate aqui e -1 falhado
func linhas() -> Array:
	var m := tr.ativo; if not tr.em_trabalho(): return []
	if m.t == "peca": return m.get("obj", []).map(func(o): return [Encomendas.OBJ[o.k][0], -1 if o.get("falhou", false) else 1])
	var q := alvo(); var k := tipo(q); if not carregado(q): return []
	if k.dica == "": return [["Mais devagar!", -1]] if m.t == "taxi" and aperta > 0 and abalo() > ABALO[0] * .4 else []
	if k.get("suave", false) and aperta > 0: return [["Mais devagar!", -1]]
	var mau: bool = q.get("partiu", false) or k.get("suave", false) and abalo() > ABALO[0] or k.get("parte", false) and toque() > TOQUE[0] or tr.resta < 0; return [[k.dica if not q.get("partiu", false) else "Partiu-se. Entrega na mesma", -1 if mau else 1]]

func guardar() -> Dictionary: return por.duplicate(true)
func ler(j: Variant) -> void:
	por = {}; if not j is Dictionary: return
	for t in OFICIOS + ["peca"]:
		if not j.get(t) is Dictionary: continue
		var d := _vazio(); for k in d: if j[t].get(k) is float or j[t].get(k) is int: d[k] = maxf(0, j[t][k]) if d[k] is float else maxi(0, int(j[t][k]))
		por[t] = d
