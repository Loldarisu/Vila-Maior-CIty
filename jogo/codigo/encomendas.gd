class_name Encomendas extends RefCounted
## Missoes das oficinas: o mecanico pede uma encomenda, vai-se busca-la a loja de pecas mais proxima e traz-se de volta. Cada grupo de missoes abre funcoes dessa oficina; ate la so se repara.
## Pedidas pelo dono do projeto em 31/12/2026: 4 missoes no total no Simao e no Socipais (a 3.a abre as pinturas e a 4.a as pecas), 3 no Carlos, 5 no Tino e no Ze. As de uma oficina nao contam para outra, saem sempre pela mesma ordem e nao voltam a aparecer. Falas e carros inventados; dos mecanicos so o nome proprio.
## abre: funcoes de 'faz' em locais.gd. pede: ao aceitar. da: na loja. recebe: ao entregar. fragil: um embate estraga a peca e a missao repete-se.
const GRUPOS := {
	of_vm = {quem = "Simão", grupos = [
		{id = "tudo", n = "Pinturas e peças", abre = ["pintura", "pecas"], etapas = {pintura = 3, pecas = 4}, missoes = [
			{n = "A porta riscada", obj = ["inteira"], peca = "Primário", pede = "Um cliente riscou a porta num portão e eu fiquei sem primário. Vais buscar-me uma lata?", da = "Primário cinzento para o Simão. Leva-o direito, que a tampa não é grande coisa.", recebe = "É este mesmo. Ainda hoje dou a primeira de mão à porta."},
			{n = "A cor certa", obj = ["inteira", "suave"], desvio = {onde = "casa", passo = "Devolve a tampa do depósito ao cliente", quem = "Dono do carro", fala = "A minha tampa! Andei dois dias com um pano a tapar o depósito. Diga ao Simão que confio na cor."}, peca = "Tinta à medida", pede = "Tenho um para-choques lixado à espera e falta-me a tinta. Eles afinaram a cor pela tampa do depósito.", da = "Está aqui a tinta do Simão, afinada pela tampa. E devolve a tampa ao dono do carro, que mora perto da oficina.", recebe = "Deixa ver ao sol... Bate certo. Nem se nota onde acaba uma peça e começa a outra."},
			{n = "Entrega hoje", obj = ["tempo", "inteira"], peca = "Verniz", urgente = true, pede = "O carro está pintado e o dono vem buscá-lo hoje. Falta o verniz! Não te demores.", da = "Verniz e endurecedor. O Simão já ligou duas vezes a perguntar por ti.", recebe = "Mesmo a tempo. Já me safaste três vezes: a cabine é tua quando quiseres mudar de cor."},
			{n = "O primeiro aileron", obj = ["tempo", "suave", "multa"], peca = "Aileron", fragil = true, pede = "Um cliente quer aileron, para-choques e saias, tudo de uma vez. Falta-me o aileron, o primeiro que monto. Traz-mo inteiro.", da = "Um aileron para o Simão. Ele disse para que carro é? Estava com uma voz nervosa.", recebe = "Ficou direito à primeira! Para-choques, saias, ailerons: agora escolhe tu o que queres no teu."}]}]},
	of_lobao = {quem = "Socipais", grupos = [
		{id = "tudo", n = "Pinturas e peças", abre = ["pintura", "pecas"], etapas = {pintura = 3, pecas = 4}, missoes = [
			{n = "A mala amolgada", obj = ["inteira"], peca = "Lixas e massa", pede = "Chegou um carro com a mala amolgada por um pilar de garagem. Precisamos de lixas e massa para a endireitar.", da = "Lixa de três grãos e uma lata de massa. Isso é para a mala que caiu em cima do pilar?", recebe = "Ótimo. Amanhã ninguém diz que aquela mala conheceu um pilar."},
			{n = "A carrinha de trabalho", obj = ["inteira", "suave"], peca = "Quatro latas de tinta", pede = "Uma firma quer a carrinha toda pintada de branco, do tejadilho às portas. Uma lata não chega: traz as quatro.", da = "Quatro latas de branco. Ponham-nas bem encostadas na mala.", recebe = "Quatro latas, certinho. Segunda-feira a carrinha parece saída do stand."},
			{n = "A cabine parada", obj = ["tempo", "inteira"], desvio = {onde = "loja", passo = "Vai buscar os filtros do chão", fala = "Filtros de chão para o Socipais? Ligaram agora da outra loja. Tens sorte, são os últimos."}, peca = "Filtros da cabine", pede = "A cabine está parada: os filtros entupiram e o pó cola-se à tinta. Sem filtros novos ninguém pinta nada.", da = "Filtros de teto, só tenho destes. Os do chão estão na outra loja, já lhes liguei. Não os dobres.", recebe = "Já respira! Com a cabine a trabalhar, podes trazer o teu para pintar."},
			{n = "O aileron trocado", obj = ["tempo", "suave", "multa"], peca = "Aileron certo", fragil = true, pede = "Mandaram-nos um aileron de outro modelo. Leva este de volta e traz o certo, antes que o cliente dê pela troca.", da = "Pois, trocámos as caixas. Fico com esse e aqui tens o certo. Pede desculpa por nós.", recebe = "Agora encaixa. A partir de hoje também te montamos peças no teu."}]}]},
	of_fornos = {quem = "Carlos", grupos = [
		{id = "tudo", n = "Motor, travões e suspensão", abre = ["motor", "travoes", "suspensao"], missoes = [
			{n = "Sem travões na descida", obj = ["inteira"], peca = "Pastilhas e discos", pede = "Um cliente ficou sem travões na descida e só parou no monte de areia do vizinho. Pastilhas e discos da frente, por favor.", da = "Dois discos e um jogo de pastilhas. O da areia teve sorte.", recebe = "Isto já trava. Vou dizer ao homem para deixar a areia em paz."},
			{n = "Todas as lombas", obj = ["inteira", "suave"], desvio = {onde = "loja", passo = "Vai buscar os dois amortecedores de trás", fala = "Os de trás são estes. O Carlos que os monte com calma, que as lombas não fogem."}, peca = "Quatro amortecedores", pede = "Tenho cá um carro que bate no chão em todas as lombas. Os amortecedores já não amortecem nada. Traz os quatro.", da = "Dois da frente, são pesados. Os de trás esgotaram cá, mas a outra loja guardou-te um par.", recebe = "Quatro, a contar com o que chia. A próxima lomba já nem a sente."},
			{n = "O motor aberto", obj = ["tempo", "inteira", "multa"], peca = "Correia de distribuição", urgente = true, pede = "Tenho um motor aberto em cima da bancada, à espera da correia de distribuição. Enquanto não chega, não fecho a oficina.", da = "Correia, tensor e bomba de água. Quem troca uma troca as três.", recebe = "Marcas no sítio... e pega! Tens jeito para isto. Motor, travões e suspensão: diz-me o que queres no teu."}]}]},
	of_larvao = {quem = "Tino", grupos = [
		{id = "tudo", n = "Nitro, centralina, detetor e vidros", abre = ["centralina", "nitro", "detetor", "vidros"], missoes = [
			{n = "Um cliente discreto", obj = ["multa"], peca = "Película escura", pede = "Tenho um cliente que não gosta de ser visto ao volante. Traz-me película escura. E não perguntes o nome dele, que eu também não perguntei.", da = "Um rolo da mais escura. Para o Tino, não é? Já imaginava.", recebe = "Nem com uma lanterna se vê lá para dentro. Perfeito."},
			{n = "O cabo", obj = ["inteira"], peca = "Cabo de diagnóstico", pede = "Tenho o computador e tenho o carro. Falta-me o cabo que liga um ao outro. Está pedido em meu nome.", da = "Um cabo de diagnóstico. O último, o Tino queimou-o.", recebe = "Reconheceu à primeira. Este não o deixo cair no radiador."},
			{n = "O sensor", obj = ["tempo", "inteira"], desvio = {onde = "loja", passo = "Vai buscar a ficha do sensor", fala = "A ficha do sensor do Tino. Ele volta cá amanhã, ele volta sempre."}, peca = "Sensor de pressão", pede = "Mexi na centralina de um e agora acende uma luz no painel. Não fui eu! Bem... foi o sensor. Traz um novo.", da = "Sensor de pressão do coletor, o terceiro este mês. A ficha que o liga é que só há na outra loja.", recebe = "Luz apagada. Vês? Era do sensor. Sempre disse."},
			{n = "Guardado ao balcão", obj = ["multa", "inteira"], peca = "Detetor de radares", pede = "Há uma caixa ao balcão em nome do Tino. É um detetor de radares. Vem devagar, que este ainda não está a apitar.", da = "A caixinha do Tino. Não me digas o que é, que eu prefiro não saber.", recebe = "Apita que é uma maravilha. Já sei onde estão os cinco."},
			{n = "O primeiro kit", obj = ["tempo", "suave", "multa"], peca = "Válvula e tubos de nitro", fragil = true, pede = "Vou montar o meu primeiro kit de nitro e faltam a válvula e os tubos. Se amolgares a válvula, isto vai pelos ares.", da = "Válvula e tubo de alta pressão. Não batas com isso em lado nenhum, a sério.", recebe = "Não explodiu! Está oficialmente aberto: nitro, centralina, vidros, detetor. Escolhe o veneno."}]}]},
	of_fonte = {quem = "Zé", grupos = [
		{id = "tudo", n = "Mecânica, nitro e vidros", abre = ["motor", "travoes", "suspensao", "centralina", "nitro", "detetor", "vidros"], missoes = [
			{n = "A revisão da carrinha", obj = ["inteira"], peca = "Óleo e filtros", pede = "Tenho a carrinha do pão para a revisão e não há óleo que chegue. Cinco litros e os filtros todos.", da = "Óleo, filtro do óleo, do ar e do gasóleo. A carrinha do pão, não é? Sem ela não há pequeno-almoço.", recebe = "Já está a escorrer o velho. Amanhã há pão à porta de toda a gente."},
			{n = "Chegou de reboque", obj = ["inteira", "suave"], peca = "Embraiagem", pede = "Chegou um carro de reboque: o motor trabalha, mas ele não sai do sítio. É a embraiagem. Vai lá buscar uma.", da = "Kit completo: disco, prensa e rolamento. Pega nisso com as duas mãos.", recebe = "Primeira, segunda, terceira... já anda pelo próprio pé."},
			{n = "Inspeção amanhã", obj = ["tempo", "inteira"], peca = "Pastilhas e maxilas", urgente = true, pede = "A dona do carro lembrou-se hoje de que tem inspeção amanhã de manhã. E travões, nem vê-los. Depressa!", da = "Pastilhas à frente, maxilas atrás. Boa sorte na inspeção.", recebe = "Vai passar. E se não passar, não foi pelos travões."},
			{n = "Já está pago", obj = ["tempo", "inteira"], desvio = {onde = "casa", passo = "Passa por casa do miúdo e traz as chaves do carro", quem = "Miúdo das molas", fala = "São essas? Posso tocar-lhes? Tome as chaves! E diga ao Zé que eu ligo daqui a pouco."}, peca = "Molas mais baixas", pede = "Um miúdo pagou adiantado umas molas mais baixas e telefona-me de hora a hora. Vai buscá-las, e na volta traz-me as chaves do carro, a casa dele.", da = "Quatro molas, três centímetros abaixo. O miúdo também já nos ligou.", recebe = "Está no chão, como ele quer. Agora que não me apareça cá por causa das lombas."},
			{n = "A peça mais cara", obj = ["tempo", "suave", "multa"], peca = "Turbo recondicionado", fragil = true, pede = "Esta é a sério: um turbo recondicionado, a peça mais cara que lá têm. Se levar uma pancada, ficamos os dois a pagá-lo.", da = "Assina aqui. Vale mais do que muitos carros que passam nesta rua.", recebe = "Gira que nem um pião. Ganhaste a minha confiança: mexo-te no motor, nos travões, no que quiseres."}]}]}}
const PAGA := 60; const KM := 35.0; const ESTRAGA := .035; const SOBE := 15      # euros por missao e por km; dano a mais que parte uma peca fragil; cada missao paga mais do que a anterior
## objetivos de cada missao, a mais do que buscar e trazer: vao aumentando de missao para missao. Falhar um so tira o bonus dele; so a peca partida obriga a repetir
const OBJ := {inteira = ["Não batas com a peça no carro", 20], tempo = ["Chega sempre a tempo", 25], suave = ["Sem travagens nem curvas bruscas", 25], multa = ["Não apanhes multas", 30]}      # texto e euros
var p; var tr: Trabalhos; var feitas := {}      # feitas["of_vm/pintura"] = quantas
var _perto := {}

func preparar(principal, trab: Trabalhos) -> void: p = principal; tr = trab
static func chave(of: String, g: Dictionary) -> String: return of + "/" + g.id
static func quem(of: String) -> String: return GRUPOS[of].quem if GRUPOS.has(of) else ""
func faltam(of: String, g: Dictionary) -> int: return maxi(0, g.missoes.size() - int(feitas.get(chave(of, g), 0)))
## grupos de uma oficina ainda por acabar
func fechados(of: String) -> Array: return GRUPOS[of].grupos.filter(func(g): return faltam(of, g) > 0) if GRUPOS.has(of) else []
func total(of: String) -> int: return fechados(of).reduce(func(a, g): return a + faltam(of, g), 0)
## missoes que ainda faltam para abrir uma funcao: com 'etapas' cada funcao abre a sua altura, sem elas abre tudo no fim
func faltam_para(of: String, g: Dictionary, k: String) -> int: return maxi(0, int(g.get("etapas", {}).get(k, g.missoes.size())) - int(feitas.get(chave(of, g), 0)))
## das funcoes que a oficina tem, as que ja se podem usar
func abertas(of: String, faz: Array) -> Array:
	var nao := []
	for g in fechados(of): nao.append_array(g.abre.filter(func(k): return faltam_para(of, g, k) > 0))
	return faz.filter(func(k): return not k in nao)
func abrir_todas() -> void: for of in GRUPOS: for g in GRUPOS[of].grupos: feitas[chave(of, g)] = g.missoes.size()
func proxima(of: String, g: Dictionary) -> Dictionary: return g.missoes[int(feitas.get(chave(of, g), 0))] if faltam(of, g) > 0 else {}
static func faltam_txt(n: int) -> String: return "falta 1 missão" if n == 1 else "faltam %d missões" % n

## a loja de pecas mais perto por estrada
func loja(of: String) -> Dictionary:
	if _perto.has(of): return _perto[of]
	var o: Dictionary = _oficina(of); var m := {}; var d := 1e9
	for l in tr.lojas:
		if l.f.tipo != "pecas": continue
		var v := tr.rede.tracar(o.paragens[0].p, l.paragens[0].p); var k := Rede.comprimento(v) if v.size() > 1 else 1e8
		if k < d: d = k; m = l
	_perto[of] = {l = m, d = d}; return _perto[of]
func _oficina(of: String) -> Dictionary: return tr.servicos.filter(func(s): return s.id == of)[0]
func paga(of: String) -> int:
	var i := 0; for g in GRUPOS[of].grupos: i += int(feitas.get(chave(of, g), 0))
	return int(round((PAGA + SOBE * i + KM * loja(of).d * 2 / 1000.0) / 5.0)) * 5
func aceitar(of: String, g: Dictionary) -> bool:
	var q := proxima(of, g); if q.is_empty() or tr.ativo.size() or tr.fase != "" or tr.missoes.perseguicao.ativa(): return false
	var o := _oficina(of); var l := loja(of); var n: String = quem(of); var passa: float = l.d / (11.0 if q.get("urgente", false) else 8.0) + 45
	var i := int(feitas.get(chave(of, g), 0)); var m := {id = "%s/%d" % [chave(of, g), i], t = "peca", titulo = q.n, oficina = of, grupo = g.id, peca = q.peca, dist = l.d * 2, pag = paga(of), fragil = q.get("fragil", false), xp = 25 + 5 * i, obj = q.get("obj", []).map(func(k): return {k = k}), paragens = [
		{p = o.paragens[0].p, nome = o.titulo},
		{p = l.l.paragens[0].p, nome = l.l.titulo, passo = "Vai buscar: " + q.peca, quem = l.l.titulo, fala = q.da, tempo = passa},
		{p = o.paragens[0].p, nome = o.titulo, passo = ("Leva sem bater: " if q.get("fragil", false) else "Leva: ") + q.peca, quem = n, fala = q.recebe, tempo = passa}]}
	if q.has("desvio"): _pelo_caminho(m, q, of, i)
	tr.iniciar_trabalho(m); tr.missoes.dizer(n, q.pede); tr.tele.avisar(n, "%s: vai buscar %s a %s e traz-me à oficina." % [q.n, q.peca.to_lower(), l.l.titulo], {app = "trabalhos"}); return true
## uma paragem entre a loja e a oficina: outra loja de pecas ou a casa de um cliente, sempre a mesma em cada missao
func _pelo_caminho(m: Dictionary, q: Dictionary, of: String, i: int) -> void:
	var e: Dictionary = q.desvio; var x := {}; var la: Vector3 = m.paragens[1].p; var ca: Vector3 = m.paragens[0].p
	if e.onde == "loja":
		var d := 1e9
		for l in tr.lojas: if l.f.tipo == "pecas" and l.id != loja(of).l.id and l.paragens[0].p.distance_to(ca) < d: d = l.paragens[0].p.distance_to(ca); x = {p = l.paragens[0].p, nome = l.titulo, quem = l.titulo}
	else:
		var r := RandomNumberGenerator.new(); r.seed = hash([of, i]); var c := tr.turnos._casas(r, ca, 1, 200, 900); if c.size(): x = {p = c[0].p, nome = c[0].nome, quem = e.quem}
	if x.is_empty(): return
	x.passo = e.passo; x.fala = e.fala; var a := Rede.comprimento(tr.rede.tracar(la, x.p)); var b := Rede.comprimento(tr.rede.tracar(x.p, ca)); x.tempo = a / 8.0 + 45; m.paragens.insert(2, x); m.paragens[3].tempo = b / 8.0 + 45
	var mais := maxf(0, a + b - m.dist / 2); m.dist += mais; m.pag = int(round((m.pag + KM * mais / 1000.0 + 15) / 5.0)) * 5
static func objetivos(q: Dictionary) -> String: var l: Array = q.get("obj", []).map(func(k): return "%s (+%s)" % [OBJ[k][0].to_lower(), Trabalhos.eur(OBJ[k][1])]); return ("Obrigatório: a peça não pode levar um embate. " if q.get("fragil", false) else "") + ("Bónus: %s." % "; ".join(PackedStringArray(l)) if l.size() else "")
## a cada instante: marca os objetivos que ja falharam
func vigiar(m: Dictionary) -> void:
	for o in m.get("obj", []):
		if o.get("falhou", false): continue
		var c := tr.etapa >= 2; var mau: bool = {inteira = c and tr.carreira.toque() > Carreira.TOQUE[0], tempo = tr.resta < 0, suave = c and tr.carreira.abalo() > Carreira.ABALO[0], multa = int(m.get("multas", 0)) > 0}[o.k]
		if mau: o.falhou = true; tr.aviso.emit("Perdeste o bónus: " + OBJ[o.k][0].to_lower())
## bonus dos objetivos cumpridos, no mesmo formato das contas dos turnos
func contas(m: Dictionary) -> Dictionary:
	var li := []; var x := 0; var n := 0
	for o in m.get("obj", []):
		var ok: bool = not o.get("falhou", false); li.append([OBJ[o.k][0], "+" + Trabalhos.eur(OBJ[o.k][1]) if ok else "falhado"]); if ok: x += OBJ[o.k][1]; n += 1
	return {linhas = li, extra = x, media = 5.0, xp = int(m.xp) + 5 * n}
## uma peca fragil parte-se com um embate a serio: a missao acaba e repete-se
func partiu(m: Dictionary) -> bool: return m.get("fragil", false) and tr.etapa >= 2 and tr.carreira.toque() > ESTRAGA
func estragou(m: Dictionary) -> void:
	tr.missoes.dizer(quem(m.oficina), "Isso vem partido... Assim não me serve. Passa por cá e tentamos outra vez."); tr.resultado = {titulo = "A peça partiu-se", linhas = [[m.peca, "partiu-se"], ["A missão não conta", ""]], total = 0}
## chamado quando a encomenda chega a oficina: devolve as linhas para o resultado
func entregou(m: Dictionary) -> Array:
	var k: String = m.oficina + "/" + m.grupo; var g: Dictionary = GRUPOS[m.oficina].grupos.filter(func(x): return x.id == m.grupo)[0]; feitas[k] = mini(int(feitas.get(k, 0)) + 1, g.missoes.size()); var f := faltam(m.oficina, g)
	var nomes := {pintura = "Pinturas", pecas = "Para-choques, ailerons e saias"}
	if g.has("etapas"): return g.abre.map(func(x): return [nomes.get(x, x), "aberto" if faltam_para(m.oficina, g, x) == 0 else faltam_txt(faltam_para(m.oficina, g, x))])
	return [[g.n, "aberto" if f == 0 else faltam_txt(f)]]
func guardar() -> Dictionary: return feitas.duplicate()
func ler(j: Variant) -> void:
	feitas = {}; if not j is Dictionary: return
	for of in GRUPOS: for g in GRUPOS[of].grupos: var k := chave(of, g); if j.has(k): feitas[k] = clampi(int(j[k]), 0, g.missoes.size())
