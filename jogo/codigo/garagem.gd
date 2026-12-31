class_name Garagem extends RefCounted
## Carros a venda, carros do jogador, melhorias, pintura e nivel de reputacao. Nao desenha nada: o menu e a fisica leem daqui.
const W176 := "res://carros/w176"; const SUPRA := "res://carros/supra"; const GOLF3 := "res://carros/golf3"; const LEON := "res://carros/leon"; const R34 := "res://carros/r34"; const M2 := "res://carros/m2"; const CLIO := "res://carros/clio"; const LANCIA := "res://carros/lancia"; const PUNTO := "res://carros/punto"; const GOLF := "res://carros/golf"; const S2000 := "res://carros/s2000"; const CORSAA := "res://carros/corsaa"; const SERIE1 := "res://carros/serie1"; const CANIDIO := "res://carros/canidio"; const MINI := "res://carros/mini"; const POLO := "res://carros/polo"; const KTM := "res://carros/ktm"; const XF17 := "res://carros/xf17"; const F20 := "res://carros/f20"
## 'fixa' e a cor de base de um carro com pintura unica, que nao se pode mudar. 'muda' substitui valores de dados.json; 'fator' multiplica-os. Assim cada carro novo sao so alguns numeros.
const CARROS := [
	{id = "vale", n = "Mercedes A180 1.5 dCi", pasta = W176, preco = 8000, nivel = 2, txt = "Tração dianteira, 122 cv a gasóleo. Dócil e económico: o carro de todos os dias."},
	{id = "clio", n = "Renault Clio 1.2 16V", pasta = CLIO, preco = 1500, nivel = 1, txt = "Clio 2 de três portas, 75 cv. Leve e barato, para aprender as ruas."},
	{id = "corsaa", n = "Opel Corsa 1.2i", pasta = CORSAA, preco = 900, nivel = 1, cor = 1, txt = "Corsa A de três portas, 45 cv e 775 kg. O mais barato de todos: anda devagar, mas vai a todo o lado."},
	{id = "punto", n = "Fiat Grande Punto 1.3 Multijet", pasta = PUNTO, preco = 3800, nivel = 1, cor = 1, txt = "Grande Punto de três portas, 90 cv a gasóleo. Poupado e fácil de levar, com força logo em baixo."},
	{id = "serie1", n = "BMW 118d", pasta = SERIE1, preco = 6000, nivel = 2, cor = 2, txt = "Série 1 de cinco portas, 143 cv a gasóleo e tração traseira. Gasta pouco, puxa bem em baixo e a traseira solta-se se abusares do acelerador."},
	{id = "golf", n = "Volkswagen Golf IV PD150", pasta = GOLF, preco = 6500, nivel = 2, cor = 5, txt = "Golf 4 TDI de três portas, 200 cv e tração dianteira. Muita força em baixo e fumo preto na linha vermelha."},
	{id = "leon", n = "Seat Leon FR 2.0 TDI", pasta = LEON, preco = 7500, nivel = 2, cor = 1, txt = "Tração dianteira, 184 cv a gasóleo. Muita força logo às 1750 rotações."},
	{id = "golf3", n = "Volkswagen Golf 3 GT TDI", pasta = GOLF3, preco = 4200, nivel = 2, cor = 0, txt = "Golf 3 de três portas, 130 cv a gasóleo e jantes de raios cruzados. Leve e despachado."},
	{id = "s2000", n = "Honda S2000", pasta = S2000, preco = 18500, nivel = 5, cor = 3, txt = "Descapotável de tração traseira, 240 cv sem turbo. A força está lá em cima: leva-o até às 9000 rotações."},
	{id = "a45", n = "Mercedes A45 AMG", pasta = W176, preco = 24000, nivel = 5, txt = "Tração integral, 381 cv. Um utilitário que acompanha desportivos.", muda = {som = "i4s", solta = [1.3, .75, .8, 1.6], traccao = "integral", massa = 1555, peso_frente = .59, cg_altura = .47, binario = [[0, 90], [1000, 180], [1800, 380], [2250, 475], [5000, 475], [6000, 446], [6500, 400], [7000, 0]], rpm_max = 6700, embraiagem = 760, caixa = [3.7, 2.4, 1.65, 1.2, .94, .77], final = 3.6, inercia_motor = .17, tempo_mudanca = .08, mola = [50000, 43000], amort_comp = [2900, 2600], amort_ext = [5200, 4700], barra = [27000, 25000], aderencia = 1.18, travao_max = 8200, travao_frente = .66, turbo = .36, rival = 1.14, vel_mostrador = 300, rpm_mostrador = 8000, jante = [.02, .02, .022]}},
	{id = "m2", n = "BMW M2", pasta = M2, preco = 27000, nivel = 6, cor = 9, txt = "Tração traseira, 370 cv, seis cilindros em linha e caixa manual. A traseira solta-se se abusares do acelerador."},
	{id = "r34", n = "Nissan Skyline GT-R R34", pasta = R34, preco = 29000, nivel = 6, cor = 9, txt = "Tração integral, 300 cv, volante à direita. O clássico japonês das corridas de rua."},
	{id = "supra", n = "Toyota Supra Mk4", pasta = SUPRA, preco = 34000, nivel = 7, cor = 4, txt = "Tração traseira, 330 cv, seis cilindros em linha e dois turbos. O japonês que toda a gente conhece."},
	{id = "lancia", n = "Lancia Delta Rali", pasta = LANCIA, preco = 38000, nivel = 7, cor = 1, txt = "Tração integral, cerca de 320 cv, suspensão alta e pneus de terra e diferenciais presos. O melhor de todos na terra e a subir caminhos de monte."},
	{id = "canidio", n = "Honda Civic Canidio", pasta = CANIDIO, preco = 0, nivel = 1, cor = -1, origem = Color(.80, .775, .69), txt = "Civic EG6 1.6 VTi de 160 cv. Vem de branco, laranja e verde, e podes pintá-lo de outra cor. É o teu primeiro carro: leve, e o VTEC só acorda acima das 5400 rotações."},
	{id = "mini", n = "Mini Cooper D", pasta = MINI, preco = 6200, nivel = 2, cor = 1, txt = "Mini de 2009, 110 cv a gasóleo, com riscas pretas no capô. Pequeno, baixo e agarrado: gasta pouco e curva como um kart."},
	{id = "polo", n = "Volkswagen Polo 1.4 TDI", pasta = POLO, preco = 3200, nivel = 1, cor = 0, txt = "Polo de 2006 com cinco portas, 80 cv a gasóleo e três cilindros. Calmo e poupado, com força logo em baixo."},
	{id = "ktm", n = "KTM 450 EXC", pasta = KTM, preco = 0, nivel = 1, mota = true, fixa = Color(.85, .2, .005), txt = "Moto de enduro, um cilindro a quatro tempos, com lugar só dela na garagem. Deita-se nas curvas e gosta de terra. X com gás: empina. Modelo de Motocross 3D (CC BY 4.0), alterado."},
	{id = "xf17", n = "Famel XF-17 Super", pasta = XF17, preco = 0, nivel = 1, mota = true, achado = true, fixa = Color(.72, .035, .04), txt = "Motorizada portuguesa com motor Zündapp de 50 cc a dois tempos, 6 cv e cinco mudanças. Leve e barulhenta, anda bem lá em cima nas rotações. Encontrada no cais da Ribeirinha, junto ao Inha."},
	{id = "f20", n = "BMW 118d F20", pasta = F20, preco = 9500, nivel = 3, cor = 13, txt = "Série 1 de 2012 com cinco portas, motor N47 a gasóleo de 143 cv e tração traseira. Rebaixado, com jantes BBS LM de 18 polegadas e pneus 225/40."}]
## garagens: cada uma da lugar a mais carros. A primeira e de todos e ja conta em LUGARES; a segunda ganha-se nos servicos do Mario das Casas; as outras compram-se la.
## p = centro do lugar em frente ao portao e rotacao do carro ali parado (ver locais.gd)
const LUGARES := 3
const GARAGENS := [
	{id = "casa", n = "A tua garagem", lugares = 0, preco = 0, p = [-1730.5, 132.0, 2.017]},
	{id = "vm", n = "Garagem em Vila Maior", lugares = 2, preco = 0, p = [-1993.5, -43.5, .577]},
	{id = "fagilde", n = "Garagem em Fagilde", lugares = 2, preco = 9000, p = [-866.5, 575.0, -2.795]},
	{id = "giao", n = "Armazém em Gião", lugares = 13, preco = 28000, p = [-490.5, 1486.5, 1.930]}]
const MELHORIAS := [["motor", "Motor", "Mais binário em toda a rotação"], ["travoes", "Travões", "Travam mais curto e aquecem menos"], ["suspensao", "Suspensão", "Menos rolamento, carro mais baixo"], ["pneus", "Pneus", "Mais aderência em curva e a travar"],
	["centralina", "Centralina pirata", "Mais força em qualquer motor, mas gasta mais"], ["nitro", "Nitro", "Força extra na tecla N; a garrafa volta a encher"], ["detetor", "Detetor de radares", "Apita 600 m antes de cada radar"]]
const SO_LA := {centralina = [[700, 1800, 3900], [1, 3, 5]], nitro = [[1200, 2800, 5200], [2, 4, 6]], detetor = [[650], [1]]}      # preco e nivel do que so se faz no Larvao; o resto usa PRECOS e NIVEIS
const PRECOS := [900, 2200, 4800]; const NIVEIS := [1, 3, 5]
const CORES := [["Preto cosmos", Color(.012, .012, .014), 0], ["Branco cirrus", Color(.78, .78, .77), 0], ["Cinzento montanha", Color(.13, .14, .15), 0], ["Prata polar", Color(.50, .51, .52), 0], ["Vermelho júpiter", Color(.42, .01, .012), 0], ["Azul universo", Color(.012, .035, .13), 0], ["Verde pinhal", Color(.01, .10, .045), 250], ["Laranja fogo", Color(.72, .13, .01), 250], ["Amarelo mimosa", Color(.78, .48, .01), 250], ["Azul Atlântico", Color(.01, .20, .52), 250], ["Violeta noite", Color(.11, .015, .22), 400], ["Bronze", Color(.27, .13, .05), 400], ["Amarelo giesta", Color(.80, .70, .02), 250], ["Cinzento mineral", Color(.36, .37, .39), 0]]
const MOTA := "ktm"      # e de todos, em qualquer jogo novo ou ja gravado
const INICIAL := "canidio"      # o carro com que se comeca um jogo novo
var meus := {}; var atual := INICIAL; var xp := 0; var garagens: Array = []; var base := LUGARES; var emprestado := {}; var proprio := ""; var fora: Array = []      # emprestado: carro de uma missao, que nao fica na garagem. fora: dos que sao de todos (INICIAL e MOTA), os que este jogo ja nao tem; ficam de graca no stand de Canedo

func _init() -> void: ler({})
## carros que sairam na 0.37. Quem os tinha num jogo gravado fica com o que esta em 'por', com as melhorias e a pintura, e recebe a diferenca de preco; sem 'por', recebe tudo o que gastou
const SAIDOS := {turbo = {n = "Vale Turbo 4", preco = 9500, por = "golf3"}, estrela = {n = "Estrela GT", preco = 34000, por = "supra"}, deriva = {n = "Vale Deriva", preco = 13500}, corsa = {n = "Estrela Corsa", preco = 62000}}
var devolver_dinheiro := 0; var saidos: Array = []      # preenchidos por ler(); o principal entrega o dinheiro e avisa
static func gasto(f: Dictionary, m: Dictionary) -> int:
	var t := int(f.preco)
	for k in ["motor", "travoes", "suspensao", "pneus", "centralina", "nitro", "detetor"]:
		for i in clampi(int(m.get(k, 0)), 0, maximo(k)): t += SO_LA[k][0][i] if SO_LA.has(k) else int(round(PRECOS[i] * (1 + f.preco / 30000.0) / 50.0)) * 50
	var cs: Variant = m.get("cores"); if cs is Array: for c in cs: if int(c) >= 0 and int(c) < CORES.size(): t += CORES[int(c)][2]
	var js: Variant = m.get("jantes"); if js is Dictionary: for j in js: if int(j) > 0 and int(j) < Jantes.MODELOS.size(): t += int(Jantes.MODELOS[int(j)].preco)
	var ps: Variant = m.get("pecas")
	if ps is Dictionary:
		for q in Pecas.TIPOS:
			var x: Variant = ps.get(q.id); if not x is Dictionary or not x.get("t") is Dictionary: continue
			for i in x.t: if int(i) > 0 and int(i) < q.itens.size(): t += int(q.itens[int(i)].preco)
	return t
static func ficha(id: String) -> Dictionary:
	for c in CARROS: if c.id == id: return c
	return CARROS[0]
static func e_mota(id: String) -> bool: return ficha(id).get("mota", false)
static func xp_do_nivel(n: int) -> int: return 50 * n * (n - 1)
func nivel() -> int: return int((1 + sqrt(1 + xp / 12.5)) / 2)
func progresso() -> float: var n := nivel(); return clampf(float(xp - xp_do_nivel(n)) / (xp_do_nivel(n + 1) - xp_do_nivel(n)), 0, 1)
func meu() -> Dictionary: return meus[atual] if emprestado.is_empty() else emprestado
func emprestar(id: String) -> void: devolver(); proprio = atual; atual = id; emprestado = _novo(); emprestado.cor = ficha(id).get("cor", 4)
func devolver() -> void: if emprestado.size(): atual = proprio; emprestado = {}
func tem_garagem(id: String) -> bool: return id == "casa" or id in garagens
func lugares() -> int:
	var n := base + meus.keys().filter(e_mota).size()      # cada mota traz o seu lugar
	for g in GARAGENS: if g.id in garagens: n += g.lugares
	return n
func comprar_garagem(id: String, dinheiro: int) -> int:
	for g in GARAGENS: if g.id == id and not id in garagens and _pode(g.preco, 1, dinheiro): garagens.append(id); return g.preco
	return -1
func pintura_fixa() -> bool: return ficha(atual).has("fixa")
func cor() -> Color: return ficha(atual).fixa if pintura_fixa() else ficha(atual).origem if de_origem() else CORES[clampi(int(meu().cor), 0, CORES.size() - 1)][1]
## com a pintura especial com que o carro veio (o Civic branco, laranja e verde). 'origem', na ficha, e uma pintura que se pode trocar e a que se volta de graca (cor -1)
func de_origem() -> bool: return ficha(atual).has("origem") and int(meu().cor) < 0
## numeros finais do carro: base + variante + melhorias
static func dados(id: String, m := {}) -> Dictionary:
	var f := ficha(id); var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f.pasta + "/dados.json")); d.modelo = f.pasta + "/" + d.modelo; d.merge(f.get("muda", {}).duplicate(true), true); d.nome = f.n
	var mo := int(m.get("motor", 0)); var tr := int(m.get("travoes", 0)); var su := int(m.get("suspensao", 0)); var pn := int(m.get("pneus", 0)); var ce := int(m.get("centralina", 0)); var ni := int(m.get("nitro", 0)); var fm: float = [1.0, 1.09, 1.18, 1.29][mo] * (1 + .05 * ce); var b := []
	for q in d.binario: b.append([q[0], q[1] * fm])
	d.binario = b; d.embraiagem *= fm; d.travao_max *= 1 + .07 * tr; d.travao_ader = 1 + .025 * tr; d.travao_calor = 1.0 / (1 + .7 * tr); d.aderencia += .035 * pn + .008 * su; d.cg_altura -= .012 * su; d.baixa = .009 * su; d.gasta = 1 + .12 * ce; d.nitro_t = [1.0, 4.0, 5.0, 6.5][ni]; d.detetor = int(m.get("detetor", 0))
	for k in [["mola", .10], ["amort_comp", .09], ["amort_ext", .09], ["barra", .14]]: d[k[0]] = [d[k[0]][0] * (1 + k[1] * su), d[k[0]][1] * (1 + k[1] * su)]
	d.nitro = [0.0, .24, .35, .46][ni] + [0.0, 14.0, 22.0, 32.0][ni] / float(resumo(d).cv)      # uma parte igual para todos e outra em cavalos: conta mais nos carros fracos
	d.rival = float(d.get("rival", 1.0)) * (1 + .018 * mo + .012 * pn + .006 * (tr + su) + .01 * (ce + ni)); return d
func dados_atuais() -> Dictionary: var d := dados(atual, meu()); d.matricula = matricula(); return d
## matricula de cada carro, escolhida no telemovel: 1 a 8 letras ou numeros; com 6 pode levar tracos (AB-12-CD)
const MATRICULA := "VM-26-VM"; const TAM_MATRICULA := 8
static func matricula_boa(t: String) -> bool:
	var s := t.replace("-", "") if t.length() == 8 and t[2] == "-" and t[5] == "-" else t
	if s.is_empty() or s.length() > TAM_MATRICULA or s.length() != 6 and s != t: return false
	for i in s.length(): if not (s[i] >= "A" and s[i] <= "Z" or s[i] >= "0" and s[i] <= "9"): return false
	return true
func matricula() -> String: return meu().get("matricula", MATRICULA)
func por_matricula(t: String) -> bool:
	if emprestado.size() or not matricula_boa(t): return false
	meus[atual].matricula = t; return true
static func _forca(c: Array, r: float) -> float:
	for i in c.size() - 1: if r <= c[i + 1][0]: return remap(r, c[i][0], c[i + 1][0], c[i][1], c[i + 1][1])
	return 0.0
## velocidade maxima em plano (km/h): a mais alta em que a forca nas rodas ainda vence o ar e o rolamento, em qualquer mudanca
static func topo(d: Dictionary) -> float:
	for k in range(420, 60, -1):
		var v := k / 3.6; var res: float = .5 * 1.2 * d.cx * d.area * v * v + .012 * d.massa * 9.81
		for g in d.caixa:
			var i: float = g * d.final; var r: float = v / d.raio * 60 / TAU * i
			if r < d.rpm_max and _forca(d.binario, r) * i * .93 / d.raio >= res: return k
	return 60.0
static var _res := {}
## resumo de um carro com certas melhorias, guardado para nao voltar a ler o ficheiro
static func resumo_de(id: String, m: Dictionary) -> Dictionary:
	var k := id
	for x in MELHORIAS: k += str(int(m.get(x[0], 0)))
	if not _res.has(k): var d := dados(id, m); _res[k] = resumo(d); _res[k].massa = d.massa; _res[k].vel = topo(d)
	return _res[k]
## potencia (cv), binario (Nm) e indice de cada qualidade de 0 a 1, para as barras do menu
static func resumo(d: Dictionary) -> Dictionary:
	var cv := 0.0; var nm := 0.0
	for r in range(1000, int(d.rpm_max), 100):
		var c: Array = d.binario; var t := 0.0
		for i in c.size() - 1: if r <= c[i + 1][0]: t = remap(r, c[i][0], c[i + 1][0], c[i][1], c[i + 1][1]); break
		cv = maxf(cv, t * r * TAU / 60 / 735.5); nm = maxf(nm, t)
	return {cv = cv, nm = nm, acel = clampf(cv / d.massa / .46, 0, 1), curva = clampf((d.aderencia - .9) / .58, 0, 1), trav = clampf((d.aderencia * d.get("travao_ader", 1.0) - .9) / .62, 0, 1), tracao = {frente = "dianteira", tras = "traseira", integral = "integral"}[d.traccao]}

# ------------------------------------------------------------------ compras: devolvem o preco pago ou -1, e o motivo fica em 'razao'
var razao := ""
func _pode(preco: int, niv: int, dinheiro: int) -> bool:
	razao = "Precisas do nível %d" % niv if nivel() < niv else "Falta dinheiro" if dinheiro < preco else ""; return razao == ""
func pode_carro(f: Dictionary, dinheiro: int) -> bool:
	if f.get("achado", false): razao = "Não se compra: anda por aí à tua espera"; return false
	if not _pode(f.preco, f.nivel, dinheiro): return false
	if not e_mota(f.id) and meus.size() >= lugares(): razao = "Não tens lugar para mais carros. Fala com o Mário das Casas"; return false
	return true
func comprar_carro(id: String, dinheiro: int) -> int:
	var f := ficha(id)
	if meus.has(id) or not pode_carro(f, dinheiro): return -1
	meus[id] = _novo(); meus[id].cor = f.get("cor", 0); fora.erase(id); return f.preco
static func maximo(k: String) -> int: return SO_LA[k][0].size() if SO_LA.has(k) else 3
static func nivel_melhoria(k: String, n: int) -> int: var v: Array = SO_LA[k][1] if SO_LA.has(k) else NIVEIS; return v[mini(n, v.size() - 1)]
func preco_melhoria(k: String) -> int:
	var n := int(meu()[k]); return -1 if n >= maximo(k) else SO_LA[k][0][n] if SO_LA.has(k) else int(round(PRECOS[n] * (1 + ficha(atual).preco / 30000.0) / 50.0)) * 50
func melhorar(k: String, dinheiro: int) -> int:
	var n := int(meu()[k])
	if n >= maximo(k): razao = "No máximo"; return -1
	var pr := preco_melhoria(k)
	if not _pode(pr, nivel_melhoria(k, n), dinheiro): return -1
	meu()[k] = n + 1; return pr
## 'cores' guarda as pinturas ja pagas neste carro: voltar a uma delas nao custa nada
func tem_cor(i: int) -> bool: return i < 0 or CORES[i][2] == 0 or int(meu().cor) == i or i in meu().cores
func preco_cor(i: int) -> int: return 0 if tem_cor(i) else CORES[i][2]
func pintar(i: int, dinheiro: int) -> int:
	if pintura_fixa(): razao = "Este carro tem uma pintura única"; return -1
	var pr := preco_cor(i)
	if not _pode(pr, 1, dinheiro): return -1
	for k in [int(meu().cor), i]: if k >= 0 and CORES[k][2] > 0 and not k in meu().cores: meu().cores.append(k)      # a cor com que o carro veio tambem fica
	meu().cor = i; return pr

## jantes: 'jante' e a montada e 'jantes' guarda, por modelo comprado para este carro, a cor em que ficou
func jante() -> int: return int(meu().jante)
func jante_cor() -> int: return int(meu().jantes[str(jante())])
func tem_jante(m: int) -> bool: return meu().jantes.has(str(m))
## a cor vem incluida na compra; depois, voltar a cor de fabrica nao custa nada
func preco_jante(m: int, c: int) -> int:
	if not tem_jante(m): return Jantes.MODELOS[m].preco
	return 0 if c == 0 or int(meu().jantes[str(m)]) == c else int(Jantes.CORES[c][5])
func por_jante(m: int, c: int, dinheiro: int) -> int:
	if e_mota(atual): razao = "A moto não leva jantes de carro"; return -1
	var pr := preco_jante(m, c)
	if not _pode(pr, 1 if tem_jante(m) else int(Jantes.MODELOS[m].nivel), dinheiro): return -1
	meu().jante = m; meu().jantes[str(m)] = c; return pr

## pecas: por tipo (ver pecas.gd), 'm' e o modelo montado e 't' guarda, por modelo comprado para este carro, o acabamento em que ficou
func pecas() -> Array:
	var v := []
	for t in Pecas.TIPOS: var q: Dictionary = meu().pecas[t.id]; v.append(int(q.m)); v.append(int(q.t[str(int(q.m))]))
	return v
func tem_peca(t: int, m: int) -> bool: return meu().pecas[Pecas.TIPOS[t].id].t.has(str(m)) or Pecas.TIPOS[t].itens[m].preco == 0
## o acabamento vem incluido na compra; depois, voltar a cor do carro nao custa nada
func preco_peca(t: int, m: int, a: int) -> int:
	var f: Dictionary = Pecas.TIPOS[t].itens[m]
	if not tem_peca(t, m): return f.preco
	return 0 if not f.has("ac") or int(meu().pecas[Pecas.TIPOS[t].id].t.get(str(m), 0)) == a else int(Pecas.ACAB[a][1])
func por_peca(t: int, m: int, a: int, dinheiro: int) -> int:
	if e_mota(atual): razao = "A moto não leva peças de carro"; return -1
	var pr := preco_peca(t, m, a)
	if not _pode(pr, 1 if tem_peca(t, m) else int(Pecas.TIPOS[t].itens[m].nivel), dinheiro): return -1
	var q: Dictionary = meu().pecas[Pecas.TIPOS[t].id]; q.m = m; q.t[str(m)] = a; return pr

func _novo(id := "") -> Dictionary:
	var ps := {}
	for t in Pecas.TIPOS: ps[t.id] = {m = 0, t = {"0": 0}}
	return {motor = 0, travoes = 0, suspensao = 0, pneus = 0, centralina = 0, nitro = 0, detetor = 0, cor = -1 if id != "" and ficha(id).has("origem") else 0, cores = [], jante = 0, jantes = {"0": 0}, pecas = ps, uso = [1.0, 0.0, 0.0, 0.0, 0.0, 0.0]}      # uso: como ficou guardado (deposito de 0 a 1, dano e as quatro zonas)
func guardar() -> Dictionary: return {meus = meus, atual = atual if emprestado.is_empty() else proprio, xp = xp, garagens = garagens, base = base, fora = fora, pinta = 1}
func ler(j: Dictionary) -> void:
	var fo: Variant = j.get("fora"); fora = [INICIAL, MOTA].filter(func(q): return fo is Array and q in fo and not j.get("meus", {}).has(q)); meus = {} if INICIAL in fora else {INICIAL: _novo(INICIAL)}; xp = int(j.get("xp", 0)); var g: Dictionary = j.get("meus", {}).duplicate(); var usado: String = j.get("atual", "vale"); devolver_dinheiro = 0; saidos = []; var lugar := int(g.size() > 0 and not g.has(INICIAL) and not INICIAL in fora); var eram := g.size()
	for id in SAIDOS:
		if not g.has(id): continue
		var s: Dictionary = SAIDOS[id]; var e: Dictionary = g[id]; g.erase(id)
		if s.has("por") and not g.has(s.por): g[s.por] = e; devolver_dinheiro += maxi(0, s.preco - int(ficha(s.por).preco)); saidos.append([s.n, ficha(s.por).n])
		else: devolver_dinheiro += gasto(s, e); saidos.append([s.n, ""])
		if usado == id: usado = s.get("por", "vale")
	for id in g:
		if not CARROS.any(func(c): return c.id == id): continue
		meus[id] = _novo(id)
		for k in ["motor", "travoes", "suspensao", "pneus", "centralina", "nitro", "detetor", "cor"]: meus[id][k] = clampi(int(g[id].get(k, 0)), 0, maximo(k) if k != "cor" else CORES.size() - 1)
		if ficha(id).has("origem") and (not j.has("pinta") or int(g[id].get("cor", -1)) < 0): meus[id].cor = -1      # ate a 0.41 o Civic tinha uma pintura so
		var cs: Variant = g[id].get("cores"); if cs is Array: for x in cs: if int(x) >= 0 and int(x) < CORES.size() and not int(x) in meus[id].cores: meus[id].cores.append(int(x))
		var mt: Variant = g[id].get("matricula"); if mt is String and matricula_boa(mt): meus[id].matricula = mt      # ate a 0.34 nao havia: fica a de origem
		if g[id].get("aberta", false) == true: meus[id].aberta = true      # capota do S2000
		var us: Variant = g[id].get("uso"); if us is Array and us.size() == 6: meus[id].uso = us.map(func(x): return clampf(float(x), 0, 1))
		var js: Variant = g[id].get("jantes", {})      # as gravacoes ate a 0.8 nao tem jantes: ficam as de origem
		if js is Dictionary: for m in js: if int(m) >= 0 and int(m) < Jantes.MODELOS.size(): meus[id].jantes[str(int(m))] = clampi(int(js[m]), 0, Jantes.CORES.size() - 1)
		var jm := int(g[id].get("jante", 0)); meus[id].jante = jm if meus[id].jantes.has(str(jm)) else 0
		var ps: Variant = g[id].get("pecas", {})      # ate a 0.12 nao havia pecas: fica tudo de origem
		for t in Pecas.TIPOS:
			var q: Variant = ps.get(t.id) if ps is Dictionary else null
			if not q is Dictionary or not q.get("t") is Dictionary: continue
			var n: Dictionary = meus[id].pecas[t.id]
			for m in q.t: if int(m) >= 0 and int(m) < t.itens.size(): n.t[str(int(m))] = clampi(int(q.t[m]), 0, Pecas.ACAB.size() - 1) if t.itens[int(m)].has("ac") else 0
			var pm := int(q.get("m", 0)); n.m = pm if n.t.has(str(pm)) else 0
	if meus.is_empty(): meus[INICIAL] = _novo(INICIAL); fora.erase(INICIAL)      # ha sempre um carro
	if not meus.has(MOTA) and not MOTA in fora: meus[MOTA] = _novo()
	atual = usado; if not meus.has(atual): atual = "vale" if meus.has("vale") else INICIAL if meus.has(INICIAL) else meus.keys()[0]
	emprestado = {}; garagens = GARAGENS.map(func(q): return q.id).filter(func(q): return q != "casa" and q in j.get("garagens", []))
	base = int(j.base) + lugar if j.has("base") else maxi(LUGARES, maxi(meus.size(), eram))      # quem ja tinha muitos carros antes de haver garagens fica com eles e com um lugar livre
