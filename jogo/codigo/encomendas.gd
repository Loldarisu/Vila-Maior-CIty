class_name Encomendas extends RefCounted
## Missoes das oficinas: o mecanico pede uma encomenda, vai-se busca-la a loja de pecas mais proxima e traz-se de volta. Cada grupo de missoes abre funcoes dessa oficina; ate la so se repara.
## Pedidas pelo dono do projeto em 31/12/2026: 4 missoes no total no Simao e no Socipais (a 3.a abre as pinturas e a 4.a as pecas), 3 no Carlos, 5 no Tino e no Ze. As de uma oficina nao contam para outra, saem sempre pela mesma ordem e nao voltam a aparecer. Falas e carros inventados; dos mecanicos so o nome proprio.
## abre: funcoes de 'faz' em locais.gd. pede: ao aceitar. da: na loja. recebe: ao entregar. fragil: um embate estraga a peca e a missao repete-se.
const GRUPOS := {
	of_vm = {quem = "Simão", grupos = [
		{id = "tudo", n = "Pinturas e peças", abre = ["pintura", "pecas"], etapas = {pintura = 3, pecas = 4}, missoes = [
			{n = "A porta riscada", peca = "Primário", pede = "Um cliente riscou a porta num portão e eu fiquei sem primário. Vais buscar-me uma lata?", da = "Primário cinzento para o Simão. Leva-o direito, que a tampa não é grande coisa.", recebe = "É este mesmo. Ainda hoje dou a primeira de mão à porta."},
			{n = "A cor certa", peca = "Tinta à medida", pede = "Tenho um para-choques lixado à espera e falta-me a tinta. Eles afinaram a cor pela tampa do depósito.", da = "Está aqui a tinta do Simão, afinada pela tampa. Diz-lhe que é a segunda amostra.", recebe = "Deixa ver ao sol... Bate certo. Nem se nota onde acaba uma peça e começa a outra."},
			{n = "Entrega hoje", peca = "Verniz", urgente = true, pede = "O carro está pintado e o dono vem buscá-lo hoje. Falta o verniz! Não te demores.", da = "Verniz e endurecedor. O Simão já ligou duas vezes a perguntar por ti.", recebe = "Mesmo a tempo. Já me safaste três vezes: a cabine é tua quando quiseres mudar de cor."},
			{n = "O primeiro aileron", peca = "Aileron", fragil = true, pede = "Um cliente quer aileron, para-choques e saias, tudo de uma vez. Falta-me o aileron, o primeiro que monto. Traz-mo inteiro.", da = "Um aileron para o Simão. Ele disse para que carro é? Estava com uma voz nervosa.", recebe = "Ficou direito à primeira! Para-choques, saias, ailerons: agora escolhe tu o que queres no teu."}]}]},
	of_lobao = {quem = "Socipais", grupos = [
		{id = "tudo", n = "Pinturas e peças", abre = ["pintura", "pecas"], etapas = {pintura = 3, pecas = 4}, missoes = [
			{n = "A mala amolgada", peca = "Lixas e massa", pede = "Chegou um carro com a mala amolgada por um pilar de garagem. Precisamos de lixas e massa para a endireitar.", da = "Lixa de três grãos e uma lata de massa. Isso é para a mala que caiu em cima do pilar?", recebe = "Ótimo. Amanhã ninguém diz que aquela mala conheceu um pilar."},
			{n = "A carrinha de trabalho", peca = "Quatro latas de tinta", pede = "Uma firma quer a carrinha toda pintada de branco, do tejadilho às portas. Uma lata não chega: traz as quatro.", da = "Quatro latas de branco. Ponham-nas bem encostadas na mala.", recebe = "Quatro latas, certinho. Segunda-feira a carrinha parece saída do stand."},
			{n = "A cabine parada", peca = "Filtros da cabine", pede = "A cabine está parada: os filtros entupiram e o pó cola-se à tinta. Sem filtros novos ninguém pinta nada.", da = "Filtros de teto e de chão. Não os dobres, senão deixam passar o pó.", recebe = "Já respira! Com a cabine a trabalhar, podes trazer o teu para pintar."},
			{n = "O aileron trocado", peca = "Aileron certo", fragil = true, pede = "Mandaram-nos um aileron de outro modelo. Leva este de volta e traz o certo, antes que o cliente dê pela troca.", da = "Pois, trocámos as caixas. Fico com esse e aqui tens o certo. Pede desculpa por nós.", recebe = "Agora encaixa. A partir de hoje também te montamos peças no teu."}]}]},
	of_fornos = {quem = "Carlos", grupos = [
		{id = "tudo", n = "Motor, travões e suspensão", abre = ["motor", "travoes", "suspensao"], missoes = [
			{n = "Sem travões na descida", peca = "Pastilhas e discos", pede = "Um cliente ficou sem travões na descida e só parou no monte de areia do vizinho. Pastilhas e discos da frente, por favor.", da = "Dois discos e um jogo de pastilhas. O da areia teve sorte.", recebe = "Isto já trava. Vou dizer ao homem para deixar a areia em paz."},
			{n = "Todas as lombas", peca = "Quatro amortecedores", pede = "Tenho cá um carro que bate no chão em todas as lombas. Os amortecedores já não amortecem nada. Traz os quatro.", da = "Quatro amortecedores. Pesam, mas não se partem.", recebe = "Quatro, a contar com o que chia. A próxima lomba já nem a sente."},
			{n = "O motor aberto", peca = "Correia de distribuição", urgente = true, pede = "Tenho um motor aberto em cima da bancada, à espera da correia de distribuição. Enquanto não chega, não fecho a oficina.", da = "Correia, tensor e bomba de água. Quem troca uma troca as três.", recebe = "Marcas no sítio... e pega! Tens jeito para isto. Motor, travões e suspensão: diz-me o que queres no teu."}]}]},
	of_larvao = {quem = "Tino", grupos = [
		{id = "tudo", n = "Nitro, centralina, detetor e vidros", abre = ["centralina", "nitro", "detetor", "vidros"], missoes = [
			{n = "Um cliente discreto", peca = "Película escura", pede = "Tenho um cliente que não gosta de ser visto ao volante. Traz-me película escura. E não perguntes o nome dele, que eu também não perguntei.", da = "Um rolo da mais escura. Para o Tino, não é? Já imaginava.", recebe = "Nem com uma lanterna se vê lá para dentro. Perfeito."},
			{n = "O cabo", peca = "Cabo de diagnóstico", pede = "Tenho o computador e tenho o carro. Falta-me o cabo que liga um ao outro. Está pedido em meu nome.", da = "Um cabo de diagnóstico. O último, o Tino queimou-o.", recebe = "Reconheceu à primeira. Este não o deixo cair no radiador."},
			{n = "O sensor", peca = "Sensor de pressão", pede = "Mexi na centralina de um e agora acende uma luz no painel. Não fui eu! Bem... foi o sensor. Traz um novo.", da = "Sensor de pressão do coletor. É o terceiro este mês, diz-lhe.", recebe = "Luz apagada. Vês? Era do sensor. Sempre disse."},
			{n = "Guardado ao balcão", peca = "Detetor de radares", pede = "Há uma caixa ao balcão em nome do Tino. É um detetor de radares. Vem devagar, que este ainda não está a apitar.", da = "A caixinha do Tino. Não me digas o que é, que eu prefiro não saber.", recebe = "Apita que é uma maravilha. Já sei onde estão os cinco."},
			{n = "O primeiro kit", peca = "Válvula e tubos de nitro", fragil = true, pede = "Vou montar o meu primeiro kit de nitro e faltam a válvula e os tubos. Se amolgares a válvula, isto vai pelos ares.", da = "Válvula e tubo de alta pressão. Não batas com isso em lado nenhum, a sério.", recebe = "Não explodiu! Está oficialmente aberto: nitro, centralina, vidros, detetor. Escolhe o veneno."}]}]},
	of_fonte = {quem = "Zé", grupos = [
		{id = "tudo", n = "Mecânica, nitro e vidros", abre = ["motor", "travoes", "suspensao", "centralina", "nitro", "detetor", "vidros"], missoes = [
			{n = "A revisão da carrinha", peca = "Óleo e filtros", pede = "Tenho a carrinha do pão para a revisão e não há óleo que chegue. Cinco litros e os filtros todos.", da = "Óleo, filtro do óleo, do ar e do gasóleo. A carrinha do pão, não é? Sem ela não há pequeno-almoço.", recebe = "Já está a escorrer o velho. Amanhã há pão à porta de toda a gente."},
			{n = "Chegou de reboque", peca = "Embraiagem", pede = "Chegou um carro de reboque: o motor trabalha, mas ele não sai do sítio. É a embraiagem. Vai lá buscar uma.", da = "Kit completo: disco, prensa e rolamento. Pega nisso com as duas mãos.", recebe = "Primeira, segunda, terceira... já anda pelo próprio pé."},
			{n = "Inspeção amanhã", peca = "Pastilhas e maxilas", urgente = true, pede = "A dona do carro lembrou-se hoje de que tem inspeção amanhã de manhã. E travões, nem vê-los. Depressa!", da = "Pastilhas à frente, maxilas atrás. Boa sorte na inspeção.", recebe = "Vai passar. E se não passar, não foi pelos travões."},
			{n = "Já está pago", peca = "Molas mais baixas", pede = "Um miúdo pagou adiantado umas molas mais baixas e telefona-me de hora a hora. Vai lá buscá-las, a ver se tenho sossego.", da = "Quatro molas, três centímetros abaixo. O miúdo também já nos ligou.", recebe = "Está no chão, como ele quer. Agora que não me apareça cá por causa das lombas."},
			{n = "A peça mais cara", peca = "Turbo recondicionado", fragil = true, pede = "Esta é a sério: um turbo recondicionado, a peça mais cara que lá têm. Se levar uma pancada, ficamos os dois a pagá-lo.", da = "Assina aqui. Vale mais do que muitos carros que passam nesta rua.", recebe = "Gira que nem um pião. Ganhaste a minha confiança: mexo-te no motor, nos travões, no que quiseres."}]}]}}
const PAGA := 60; const KM := 35.0; const ESTRAGA := .035      # euros por missao e por km; dano a mais que parte uma peca fragil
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
func paga(of: String) -> int: return int(round((PAGA + KM * loja(of).d * 2 / 1000.0) / 5.0)) * 5
func aceitar(of: String, g: Dictionary) -> bool:
	var q := proxima(of, g); if q.is_empty() or tr.ativo.size() or tr.fase != "" or tr.missoes.perseguicao.ativa(): return false
	var o := _oficina(of); var l := loja(of); var n: String = quem(of); var passa: float = l.d / (11.0 if q.get("urgente", false) else 8.0) + 45
	var i := int(feitas.get(chave(of, g), 0)); var m := {id = "%s/%d" % [chave(of, g), i], t = "peca", titulo = q.n, oficina = of, grupo = g.id, peca = q.peca, dist = l.d * 2, pag = paga(of), fragil = q.get("fragil", false), xp = 25, paragens = [
		{p = o.paragens[0].p, nome = o.titulo},
		{p = l.l.paragens[0].p, nome = l.l.titulo, passo = "Vai buscar: " + q.peca, quem = l.l.titulo, fala = q.da, tempo = passa},
		{p = o.paragens[0].p, nome = o.titulo, passo = ("Leva sem bater: " if q.get("fragil", false) else "Leva: ") + q.peca, quem = n, fala = q.recebe, tempo = passa}]}
	tr.iniciar_trabalho(m); tr.missoes.dizer(n, q.pede); tr.tele.avisar(n, "%s: vai buscar %s a %s e traz-me à oficina." % [q.n, q.peca.to_lower(), l.l.titulo], {app = "trabalhos"}); return true
## uma peca fragil parte-se com um embate a serio: a missao acaba e repete-se
func partiu(m: Dictionary) -> bool: return m.get("fragil", false) and tr.etapa == 2 and p.carro.dano - tr.dano0 > ESTRAGA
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
