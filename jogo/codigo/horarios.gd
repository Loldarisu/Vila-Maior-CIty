class_name Horarios
## Horas de abertura de tudo o que tem porta aberta ao publico e movimento de pessoas ao longo do dia. E o unico sitio onde isto esta escrito: luzes, pessoas, cafes e trabalhos leem daqui.
## Um sitio diz-se pelo tipo ("cafe"), pelo nome no letreiro ("PADARIA", "Jardim Bar") ou pelo id de Locais ("re_casal"). Exemplos: Horarios.aberto("PADARIA", p.hora), Horarios.texto("cafe"), Horarios.luz(nome, p.hora).
## Hora de abrir e de fechar; quando a segunda e menor do que a primeira, passa da meia-noite.
const TIPOS := {
	cafe = Vector2(7, 23.5), bar = Vector2(14, 2), restaurante = Vector2(11, 2), padaria = Vector2(6.5, 20), mercado = Vector2(8, 21), talho = Vector2(8, 19.5), farmacia = Vector2(9, 20), cabeleireiro = Vector2(9, 19), moda = Vector2(9, 20), florista = Vector2(9, 19),
	servicos = Vector2(9, 18.5), oficina = Vector2(8, 19), pecas = Vector2(8, 19), stand = Vector2(9, 19.5), posto = Vector2(0, 24), ctt = Vector2(8, 17), saude = Vector2(8, 20), escola = Vector2(8, 18), desporto = Vector2(9, 22.5), social = Vector2(8, 20), gnr = Vector2(0, 24)}
## sitios que fogem ao seu tipo, pelo nome em maiusculas
const PROPRIAS := {"JARDIM BAR": Vector2(7, 2), "RITUAL": Vector2(8, 2), "RITUAL IMAGINÁRIO": Vector2(8, 2), "DOCINHO": Vector2(7, 23), "BAR DO CAMPO": Vector2(15, 23), "PINGO DOCE & GO": Vector2(7, 23)}
## palavra do letreiro -> tipo; vale a primeira que aparecer
const PALAVRAS := [["CHURRASQUEIRA", "restaurante"], ["CHURRASCO", "restaurante"], ["RAMPINHA", "restaurante"], ["MOSTEIRO DA VILLA", "restaurante"], ["CASA VELHA", "restaurante"], ["REFÚGIO", "restaurante"], ["TERRAÇO", "restaurante"], ["TAKE AWAY", "restaurante"], ["RESTAURANTE", "restaurante"],
	["PEÇAS", "pecas"], ["CENTRAUTO", "pecas"], ["QUEBRA SEGMENT", "pecas"], ["OFICINA", "oficina"], ["PNEUS", "oficina"], ["SOCIPAIS", "oficina"], ["VMAUTO", "oficina"], ["MUNITO", "oficina"], ["INSPEÇÕES", "oficina"], ["DS AUTO", "stand"],
	["DOCE ALVORADA", "padaria"], ["PADARIA", "padaria"], ["FLOR DE CANEDO", "padaria"], ["TALHO", "talho"], ["CAFÉ", "cafe"], ["PAPILLON", "cafe"], ["TAPAS", "bar"], ["BAR 75", "cafe"], ["COSTINHAS", "bar"], ["JARDIM BAR", "cafe"], ["RITUAL", "cafe"], ["DOCINHO", "cafe"],
	["INTERMARCHÉ", "mercado"], ["CONTINENTE", "mercado"], ["PINGO DOCE", "mercado"], ["MERCEARIA", "mercado"], ["MERCADO", "mercado"], ["FRUT", "mercado"], ["ÁSIA", "moda"], ["SIETA", "mercado"], ["MODA", "moda"], ["SAPATARIA", "moda"], ["HELAR", "servicos"], ["OURIVESARIA", "moda"],
	["FARMÁCIA", "farmacia"], ["CABELEIREIRO", "cabeleireiro"], ["FLORISTA", "florista"], ["ÓTICA", "servicos"], ["SEGUROS", "servicos"], ["GENERALI", "servicos"], ["TRANQUILIDADE", "servicos"], ["IMOBILIÁRIA", "servicos"], ["CMP", "servicos"], ["SANILUZ", "servicos"],
	["CTT", "ctt"], ["USF", "saude"], ["INFÂNCIA", "escola"], ["PISCINA", "desporto"], ["GIMNODESPORTIVO", "desporto"], ["EDIFÍCIO SOCIAL", "social"], ["GUARDA NACIONAL", "gnr"], ["BAR ", "bar"]]
const IDS := {of = "oficina", rep = "oficina", pj = "oficina", st = "stand", po = "posto", re = "restaurante", ch = "restaurante", ct = "ctt", tx = "posto", lo = "pecas", co = "moda"}

## tipo de um nome de letreiro, de um id de Locais ou de um tipo; "" se nao for um estabelecimento (numeros de porta, saudacoes)
static func tipo(q: String) -> String:
	if TIPOS.has(q): return q
	if q == "co_super": return "mercado"
	var s := q.get_slice("_", 0); if "_" in q and IDS.has(s): return IDS[s]
	var m := q.to_upper() + " "; for w in PALAVRAS: if w[0] in m: return w[1]
	return ""
## [abre, fecha]; (0, 24) se estiver sempre aberto ou nao se souber o que e
static func de(q: String) -> Vector2: return PROPRIAS.get(q.to_upper(), TIPOS.get(tipo(q), Vector2(0, 24)))
static func entre(h: float, a: float, b: float) -> bool: return h >= a and h < b if a < b else h >= a or h < b
static func aberto(q: String, h: float) -> bool: var v := de(q); return entre(fposmod(h, 24), v.x, v.y)
static func hhmm(h: float) -> String: h = fposmod(h, 24); return "%02d:%02d" % [int(h), int(fmod(h, 1) * 60 + .01)]
static func texto(q: String) -> String: var v := de(q); return "24 horas por dia" if v.y - v.x >= 24 else "%s às %s" % [hhmm(v.x), hhmm(v.y)]
## luz dentro da montra, de 0 a 1: acende um quarto de hora antes de abrir e apaga meia hora depois de fechar; fechado fica uma luz de presenca
static func luz(q: String, h: float) -> float: var v := de(q); return 1.0 if v.y - v.x >= 24 or entre(fposmod(h, 24), fposmod(v.x - .25, 24), fposmod(v.y + .5, 24)) else .12
## gente na rua, de 0 a 1: quase ninguem de madrugada, pontas as 8, as 13 e as 18, serao calmo
const MOVIMENTO := [[0.0, .10], [2.0, .04], [5.5, .03], [7.0, .45], [8.5, 1.0], [10.5, .75], [12.5, .95], [14.5, .65], [16.5, .85], [18.0, 1.0], [20.0, .60], [22.0, .30], [24.0, .10]]
static func movimento(h: float) -> float:
	h = fposmod(h, 24)
	for i in MOVIMENTO.size() - 1: if h < MOVIMENTO[i + 1][0]: return remap(h, MOVIMENTO[i][0], MOVIMENTO[i + 1][0], MOVIMENTO[i][1], MOVIMENTO[i + 1][1])
	return MOVIMENTO[0][1]
