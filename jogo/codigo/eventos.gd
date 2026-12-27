class_name Eventos extends RefCounted
## O que junta as provas: tacas de tres provas com pontos contra os quatro do Hollywood, e a prova do dia com o premio a dobrar.
## As regras de cada prova estao em provas.gd; o menu e a parte lateral do mapa.
const PILOTOS := ["Tó Mané", "Sandra", "Zé Pedro", "Nelo"]; const EU := "Tu"
const PONTOS := [10, 7, 5, 3, 1]
const TACAS := [
	{id = "vila", n = "Taça de Vila Maior", provas = ["ci-larvao", "manha", "ci-giao"], premio = [2200, 1200, 700], txt = "Três provas de dia: dois circuitos e uma corrida."},
	{id = "terra", n = "Taça da Terra", provas = ["rali-1", "rali-4", "rali-6"], premio = [2600, 1400, 800], txt = "Três ralis contra o relógio. Um carro que agarre em terra ajuda muito."},
	{id = "noite", n = "Taça da Noite", provas = ["vm-fagilde", "el-lobao", "lua"], premio = [3200, 1800, 1000], txt = "Duas corridas e uma eliminação, entre as 21:00 e as 05:00."}]
var p; var tr: Trabalhos; var atual := {}      # {id, etapa, pontos = {nome: pontos}}
var ganhas := {}; var dobrou := 0      # melhor lugar em cada taca; ultimo dia em que se usou o premio a dobrar

func preparar(principal, trab: Trabalhos) -> void: p = principal; tr = trab
static func taca(id: String) -> Dictionary:
	for t in TACAS: if t.id == id: return t
	return {}
func prova(id: String) -> Dictionary:
	for m in tr.provas: if m.id == id: return m
	return {}

# ------------------------------------------------------------------ prova do dia
func hoje() -> Dictionary:
	var l := tr.provas.filter(func(m): return m.t != "estaciona"); return l[hash("dia %d" % tr.dia) % l.size()] if l.size() else {}
func dobra(m: Dictionary) -> bool: return dobrou != tr.dia and hoje().get("id") == m.get("id", "-")

# ------------------------------------------------------------------ tacas
func disponiveis() -> Array: return TACAS.filter(func(t): return t.provas.all(func(q): return prova(q).size() > 0))
## a taca como o mapa a mostra: a marca e a da proxima prova
func ficha(t: Dictionary) -> Dictionary:
	var e: int = atual.etapa if atual.get("id") == t.id else 0; var m := prova(t.provas[e]); return {id = "taca-" + t.id, t = "taca", taca = t, titulo = t.n, prova = m, paragens = m.paragens, percurso = m.percurso, dist = 0.0, pag = t.premio[0], rivais = 0}
func inscrever(id: String) -> void: atual = {id = id, etapa = 0, pontos = {}}
func sair() -> void: atual = {}
func e_da_taca(m: Dictionary) -> bool: return atual.size() > 0 and taca(atual.id).provas[atual.etapa] == m.get("id")
## na taca correm sempre os quatro
func entrar(m: Dictionary) -> Dictionary:
	if not e_da_taca(m): return m
	var q := m.duplicate(); q.taca = atual.id; if int(q.rivais) > 0: q.rivais = PILOTOS.size()
	return q
## [[nome, pontos]] do primeiro para o ultimo; com pontos iguais o jogador fica a frente
func tabela() -> Array:
	var l := []; for n in [EU] + PILOTOS: l.append([n, int(atual.get("pontos", {}).get(n, 0))])
	l.sort_custom(func(a, b): return a[1] > b[1] or a[1] == b[1] and (a[0] == EU or b[0] != EU and PILOTOS.find(a[0]) < PILOTOS.find(b[0]))); return l
## nos ralis nao ha adversarios na estrada: cada um tem um tempo, a volta das medalhas. O mesmo dia da sempre os mesmos tempos
func tempos(m: Dictionary, alvos: Array) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = hash("%s %d" % [m.id, tr.dia]); var b := {"Nelo": alvos[2] * .995, "Zé Pedro": alvos[1] * .97, "Sandra": alvos[1] * 1.05, "Tó Mané": alvos[0] * .96}
	for n in b: b[n] *= r.randf_range(.985, 1.015)
	return b
## fim de uma prova da taca. 'ordem' tem os nomes do primeiro ao ultimo, ou esta vazia se o jogador nao acabou (fica sem pontos). Devolve {linhas, premio}
func somar(m: Dictionary, ordem: Array) -> Dictionary:
	var t := taca(m.taca); var li := []
	if ordem.is_empty(): ordem = PILOTOS.duplicate(); ordem.reverse()
	else: li.append(["Nesta prova", "%d.º, +%d pontos" % [ordem.find(EU) + 1, PONTOS[ordem.find(EU)]]])
	for i in ordem.size(): atual.pontos[ordem[i]] = int(atual.pontos.get(ordem[i], 0)) + PONTOS[i]
	atual.etapa += 1; var tb := tabela(); var pos := tb.map(func(x): return x[0]).find(EU) + 1
	if atual.etapa < t.provas.size(): li.append([t.n, "%d de %d · estás em %d.º" % [atual.etapa, t.provas.size(), pos]]); li.append(["A seguir", prova(t.provas[atual.etapa]).titulo]); return {linhas = li, premio = 0}
	var pr: int = t.premio[pos - 1] if pos <= 3 else 0; var ant := int(ganhas.get(t.id, 99)); if ant <= pos: pr = int(pr * .35)      # repetir sem melhorar paga menos, como nas medalhas
	ganhas[t.id] = mini(ant, pos); atual = {}; li.append([t.n + ", final", "%d.º lugar" % pos])
	if pr > 0: li.append(["Prémio da taça", Trabalhos.eur(pr)])
	return {linhas = li, premio = pr}

# ------------------------------------------------------------------ gravacao
func guardar() -> Dictionary: return {atual = atual, ganhas = ganhas, dobrou = dobrou}
func ler(j: Dictionary) -> void:
	ganhas = j.get("ganhas", {}); dobrou = int(j.get("dobrou", 0)); atual = j.get("atual", {}); var t := taca(String(atual.get("id", "")))
	if t.is_empty() or int(atual.get("etapa", 0)) >= t.provas.size(): atual = {}
	else: atual.etapa = int(atual.etapa); atual.pontos = atual.get("pontos", {})
