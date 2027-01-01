class_name Painel extends Control
## Informacao de jogo: dinheiro, nivel, objetivo, tempo, posicao, drift, premios, avisos de inicio e resultados.
const METAL := [Color(.55, .6, .65), Color(.80, .50, .28), Color(.78, .82, .86), Color(1, .80, .25)]
const CAIXA := Color(.050, .034, .085, .76)
var pops: Array = []; var mostrado := 0.0; var xp_m := 0.0; var pass_t := 0.0; var pass_txt := ""
var p; var tr: Trabalhos; var multa := ["", ""]; var multa_t := 0.0; var clarao := 0.0
func preparar(principal) -> void: p = principal; tr = p.trab; p.portagens.cobrado.connect(func(a, b): multa = [a, b, true]; multa_t = 3.5); p.policia.multado.connect(func(a, b): multa = [a, b]; multa_t = 5.0; clarao = .35 if "Excesso" in a else 0.0); set_anchors_and_offsets_preset(PRESET_FULL_RECT); mouse_filter = MOUSE_FILTER_IGNORE; tr.premio.connect(func(e, x, _t): if e > 0: pops.append(["+" + Trabalhos.eur(e), 2.6, Color(.55, .95, .62)]); if x > 0: pops.append(["+%d reputação" % x, 2.6, Color(.55, .80, 1)]); p.som.toque("premio")); tr.passagem.connect(_passagem); tr.prova.deriva.connect(func(n): pops.append(["Drift %s" % Trabalhos.num(n), 1.8, Icones.COR.drift]))
func _passagem(n: int, t: float) -> void:
	var df := tr.prova.diferenca(n); pass_t = 1.8; pass_txt = "Passagem %d   %s" % [n, Trabalhos.tempo(t)]; pass_cor = Color.WHITE
	if not is_nan(df): pass_txt += "   %+.1f s" % df; pass_cor = Color(.55, .95, .62) if df <= 0 else Color(1, .6, .5)
var pass_cor := Color.WHITE
func _process(d: float) -> void:
	if not is_visible_in_tree(): return
	mostrado = lerpf(mostrado, tr.dinheiro, 1 - exp(-d * 5)); if absf(mostrado - tr.dinheiro) < 1: mostrado = tr.dinheiro
	xp_m = lerpf(xp_m, p.gar.progresso(), 1 - exp(-d * 4)); pass_t -= d; multa_t -= d; clarao -= d
	for q in pops: q[1] -= d
	pops = pops.filter(func(q): return q[1] > 0); queue_redraw()
func _tx(q: Vector2, t: String, s: int, c := Color.WHITE, neg := true, al := 0) -> void:
	var f := Tema.letra(2 if neg else 1); s = roundi(s * 1.1); var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x; q.x -= w * .5 * al; draw_string_outline(f, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, 5, Color(0, 0, 0, .55)); draw_string(f, q, t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, c)
func _draw() -> void:
	if tr == null: return
	var W := size.x; draw_style_box(Tema.caixa(CAIXA, 14, 0), Rect2(W - 246, 28, 226, 100)); _tx(Vector2(W - 38, 66), Trabalhos.eur(mostrado), 34, Color(.62, .96, .68), true, 2); _tx(Vector2(W - 38, 91), "Dia %d  ·  %02d:%02d" % [tr.dia, int(p.hora), int(fmod(p.hora, 1) * 60)], 20, Color.WHITE, false, 2); _tx(Vector2(W - 178, 116), "Nível %d" % p.gar.nivel(), 16, Tema.SUAVE, false, 2)
	draw_line(Vector2(W - 168, 111), Vector2(W - 38, 111), Color(1, 1, 1, .18), 5); draw_line(Vector2(W - 168, 111), Vector2(W - 168 + 130 * xp_m, 111), Tema.REALCE, 5); var y := 162.0
	for q in pops: _tx(Vector2(W - 28, y), q[0], 20, Color(q[2], clampf(q[1] * 2, 0, 1)), true, 2); y += 26
	_drift(W)
	if pass_t > 0: _tx(Vector2(W / 2, 150), pass_txt, 24, Color(pass_cor, clampf(pass_t * 2, 0, 1)), true, 1)
	var o := Vector2(28, 64)
	if tr.ativo.size():
		var m := tr.ativo; draw_style_box(Tema.caixa(CAIXA, 14, 0), Rect2(o - Vector2(8, 36), Vector2(430, 154 if m.t in Provas.TIPOS and tr.prova.alvos.size() else 122))); Icones.desenhar(self, m.t, o + Vector2(394, -8), 15, false)
		if m.t in Provas.TIPOS: _prova(o, m)
		elif m.t == "fuga": _tx(o + Vector2(10, 0), m.titulo, 22); _tx(o + Vector2(10, 32), "Afasta-te mais de %d m e aguenta" % int(Perseguicao.LONGE), 18, Tema.SUAVE, false); _tx(o + Vector2(10, 68), Trabalhos.tempo(tr.missoes.perseguicao.tempo), 24)
		else:
			_tx(o + Vector2(10, 0), m.titulo, 22); _tx(o + Vector2(10, 32), Telemovel.corta(m.paragens[tr.etapa].passo, Tema.fonte(), 18, 350) if m.paragens[tr.etapa].has("passo") else "%s: %s" % [("Paragem %d de %d" if m.t in Missoes.TIPOS else "Entrega %d de %d") % [tr.etapa, m.paragens.size() - 1] if m.paragens.size() > 2 else "Destino", tr.destino_nome], 18, Tema.SUAVE, false); _tx(o + Vector2(10, 68), Guia.metros(tr.dist_rota()), 24); if m.paragens[tr.etapa].has("passo"): draw_style_box(Tema.caixa(CAIXA, 10, 0), Rect2(o + Vector2(-8, 92), Vector2(430, 34))); _tx(o + Vector2(10, 116), Telemovel.corta(tr.destino_nome, Tema.fonte(), 17, 400), 17, Tema.SUAVE, false)
			var s := int(absf(tr.resta)); _tx(o + Vector2(150, 68), ("%d:%02d" if tr.resta >= 0 else "Atrasado %d:%02d") % [s / 60, s % 60], 24, Color.WHITE if tr.resta > 30 else Color(1, .5, .35)); _extra(o, m); _pedidos(o)
	elif tr.destino != Vector3.INF: draw_style_box(Tema.caixa(CAIXA, 14, 0), Rect2(20, 28, 390, 76)); Icones.desenhar(self, "destino", Vector2(56, 66), 17, false); _tx(Vector2(88, 60), tr.destino_nome, 21); _tx(Vector2(88, 88), Guia.metros(tr.dist_rota()), 18, Tema.SUAVE, false)
	_copiloto(W); _semaforo(W); _gnr(W); _policia(W); _fala(W); _nitro(); _gps()
	var pausa: Dictionary = p.operacao.linha() if p.operacao.ativa() else p.esplanada.linha()
	if tr.resultado.size(): _res()
	elif pausa.size(): var B := Rect2(W / 2 - 330, size.y - 200, 660, 92); draw_style_box(Tema.caixa(Color(.04, .05, .065, .86), 12, 0), B); _tx(B.position + Vector2(30, 40), pausa.titulo, 24); _tx(B.position + Vector2(30, 70), pausa.txt, 18, Tema.SUAVE, false); _tx(B.end - Vector2(30, 36), p.dica(pausa.tecla), 20, Tema.REALCE, true, 2)
	elif tr.ativo.is_empty() or not tr.ativo.t in Provas.TIPOS:
		var m := tr.perto()
		if m.size(): var B := Rect2(W / 2 - 330, size.y - 200, 660, 92); draw_style_box(Tema.caixa(Color(.055, .038, .095, .86), 12, 0), B); Icones.desenhar(self, m.t, B.position + Vector2(50, 46), 24); _tx(B.position + Vector2(96, 40), m.titulo, 24); _tx(B.position + Vector2(96, 70), _linha_perto(m), 18, Tema.SUAVE, false); _tx(B.end - Vector2(30, 36), p.dica("F para entrar" if m.t in ["garagem", "stand"] or m.t == "oficina" and m.f.has("faz") else "F para falar" if m.has("loja") or m.t == "mario" else "F para começar" if not m.has("preco") else "F para chamar" if m.has("reboque") else "F para abastecer" if m.t == "posto" else "F para reparar"), 20, Tema.REALCE, true, 2)
	elif not tr.ativo.t in Provas.TIPOS and tr.ativo.t != "fuga" and tr.ativo.paragens[tr.etapa].p.distance_to(p.carro.global_position) < 9 and absf(p.carro.vel) >= 1: _tx(Vector2(W / 2, size.y - 150), "Para o veículo aqui", 26, Icones.COR.destino, true, 1)
## o que o cliente ou o mecanico pede: verde enquanto se cumpre, laranja quando ja falhou
func _pedidos(o: Vector2) -> void:
	var l: Array = tr.carreira.linhas(); if l.is_empty(): return
	draw_style_box(Tema.caixa(CAIXA, 10, 0), Rect2(o + Vector2(-8, 132), Vector2(430, 12 + l.size() * 26))); var y := o.y + 156
	for q in l: draw_circle(Vector2(o.x + 16, y - 6), 5, Color(.45, .95, .6) if q[1] > 0 else Color(1, .5, .35), true, -1, true); _tx(Vector2(o.x + 30, y), q[0], 16, Color.WHITE if q[1] > 0 else Color(1, .62, .5), false); y += 26
## linha propria de cada missao: velocidade do reboque, toques, conforto dos clientes
func _extra(o: Vector2, m: Dictionary) -> void:
	var ms: Missoes = tr.missoes; var a := Color(1, .5, .35)
	match m.t:
		"reboque": var v := absf(p.carro.vel) * 3.6; _tx(o + Vector2(300, 68), "corda a partir!" if ms.corda > .5 else "máx. %d km/h" % int(Missoes.VEL_CORDA), 16, a if v > Missoes.VEL_CORDA - 8 or ms.corda > .5 else Tema.SUAVE, false)
		"raro", "teste": _tx(o + Vector2(300, 68), "%d toques" % ms.toques if ms.toques != 1 else "1 toque", 18, a if ms.toques else Tema.SUAVE, false)
		"taxi", "refeicao", "encomenda", "ctt": var k: Dictionary = Carreira.tipo(tr.carreira.alvo()); if k.n != "": _tx(o + Vector2(300, 68), k.n, 16, Tema.REALCE, false)
		"mario": if m.has("conforto") and ms.brusco > 2: _tx(o + Vector2(300, 68), "Mais devagar!", 18, a, false)
## aviso da perseguicao, com a barra que enche enquanto a GNR esta longe
func _gnr(W: float) -> void:
	var g: Perseguicao = tr.missoes.perseguicao
	if not g.ativa(): return
	var az := Color(.45, .66, 1); draw_style_box(Tema.caixa(Color(.055, .038, .095, .78), 10, 0), Rect2(W / 2 - 170, 96, 340, 62)); _tx(Vector2(W / 2, 122), "Para o veículo e és apanhado!" if g.apanhar > .4 else "GNR a perder-te de vista" if g.fugir > 0 else "GNR a %.0f m" % g.dist, 20, Color(1, .5, .35) if g.apanhar > .4 else az, true, 1)
	draw_rect(Rect2(W / 2 - 150, 136, 300, 8), Color(1, 1, 1, .15)); draw_rect(Rect2(W / 2 - 150, 136, 300 * clampf(g.fugir / Perseguicao.T_ESCAPAR, 0, 1), 8), Color(.45, .95, .6)); if g.apanhar > .4: draw_rect(Rect2(W / 2 - 150, 136, 300 * clampf(g.apanhar / Perseguicao.T_APANHAR, 0, 1), 8), Color(1, .4, .3))
## garrafa de nitro, so nos carros que a tem
func _nitro() -> void:
	var c: Carro = p.carro
	if c.d.get("nitro", 0.0) <= 0 or p.cam.modo != 2: return      # fora do carro esta ao lado do velocimetro
	var B := Rect2(size.x - 228, size.y - 262, 200, 8); _tx(B.position + Vector2(0, -8), "Nitro (N)", 16, Color.WHITE if c.garrafa > .15 else Tema.SUAVE, false); draw_rect(B, Color(1, 1, 1, .16)); draw_rect(Rect2(B.position, Vector2(200 * c.garrafa, 8)), Color(.45, .85, 1) if c.empurra < .01 else Color(.75, .95, 1))
## multa acabada de levar, e aviso de radar em frente ao lado do minimapa
func _policia(W: float) -> void:
	if clarao > 0: draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, clarao))
	if multa_t > 0:
		var a := clampf(multa_t * 2, 0, 1); var ft := Tema.letra(2); var w := maxf(ft.get_string_size(multa[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x, Tema.letra(1).get_string_size(multa[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x) + 56
		draw_style_box(Tema.caixa(Color(.055, .038, .095, .84 * a), 10, 0), Rect2(W / 2 - w / 2, 104, w, 72)); draw_rect(Rect2(W / 2 - w / 2, 114, 4, 52), Color(.16, .75, .34, a) if multa.size() > 2 else Color(.9, .16, .18, a)); _tx(Vector2(W / 2, 134), multa[0], 22, Color(.62, 1, .72, a) if multa.size() > 2 else Color(1, .62, .55, a), true, 1); _tx(Vector2(W / 2, 162), multa[1], 18, Color(Tema.SUAVE, a), false, 1)
	elif p.portagens.info != "":
		var w := Tema.letra(2).get_string_size(p.portagens.info, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x + 56; draw_style_box(Tema.caixa(Color(.055, .038, .095, .84), 10, 0), Rect2(W / 2 - w / 2, 104, w, 46)); _tx(Vector2(W / 2, 134), p.portagens.info, 22, Color.WHITE, true, 1)
	var q: Dictionary = p.policia.perto
	if q.size():
		var c := Vector2(366, size.y - 118); var r: bool = absf(p.carro.vel) * 3.6 > q.lim + Policia.TOLERA; draw_circle(c, 30, Color(.80, .08, .11), true, -1, true); draw_circle(c, 23, Color(.95, .95, .93), true, -1, true); var t := "%d" % int(q.lim); var f := Tema.letra(2); draw_string(f, c + Vector2(-f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24).x / 2, 9), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color(.05, .05, .06))
		_tx(c + Vector2(42, -2), "Radar a %d m" % (int(q.d / 10) * 10), 20, Color(1, .5, .35) if r else Color.WHITE); if r: _tx(c + Vector2(42, 22), "Abranda", 17, Color(1, .5, .35), false)
## o que alguem diz durante uma missao
func _fala(W: float) -> void:
	var f: Dictionary = tr.missoes.fala
	if f.is_empty() or tr.resultado.size(): return
	var ft := Tema.letra(1); var w := maxf(ft.get_string_size(f.t, HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x, 200) + 48; var a := clampf(f.resta * 2, 0, 1); var B := Rect2(W / 2 - w / 2, size.y - 290, w, 74); draw_style_box(Tema.caixa(Color(.055, .038, .095, .84 * a), 12, 0), B); _tx(B.position + Vector2(24, 28), f.n, 17, Color(Tema.REALCE, a)); _tx(B.position + Vector2(24, 56), f.t, 20, Color(1, 1, 1, a), false)
func _linha_perto(m: Dictionary) -> String: return "Reparar os danos · " + Trabalhos.eur(m.preco) if m.t == "oficina" and not m.f.has("faz") else m.txt if m.has("local") and m.t != "posto" else "Reboque até: %s · %s" % [m.bomba.titulo, Trabalhos.eur(m.preco)] if m.has("reboque") else "Encher o depósito · " + Trabalhos.eur(m.preco) if m.t == "posto" else tr.missoes.texto(m) if m.t in Missoes.TIPOS else Trabalhos.eur(m.preco) if m.has("preco") else "%sPrémio até %s · melhor marca: %s" % ["Taça · " if tr.eventos.e_da_taca(m) else "", Trabalhos.eur(m.pag * (2 if tr.eventos.dobra(m) else 1)), Trabalhos.marca_txt(m.t, tr.recordes.get(m.id, -1.0))] if m.t in Provas.TIPOS else "%s · %s%s" % [Telemovel._quilometros(m.dist), Trabalhos.eur(m.pag), " · Dificuldade: %s" % m.dif.to_lower() if m.has("dif") else ""]
func _prova(o: Vector2, m: Dictionary) -> void:
	var v: Provas = tr.prova; var cor: Color = Icones.COR[m.t].lightened(.3); _tx(o + Vector2(10, 0), m.titulo, 22); var baixo := ""
	match v.tipo():
		"contra", "rali": _tx(o + Vector2(10, 40), Trabalhos.tempo(v.t_cor), 32, cor); baixo = "Passagem %d de %d" % [mini(v.prox, v.pc_s.size() - 1), v.pc_s.size() - 1]
		"velocidade": _tx(o + Vector2(10, 40), "%.0f km/h" % (absf(p.carro.vel) * 3.6), 32, cor); baixo = "Radar a %.0f m" % maxf(v.prog[-1] - v.progresso_jogador(), 0)
		"drift": _tx(o + Vector2(10, 40), Trabalhos.num(v.der_soma + v.der_p), 32, cor); _tx(o + Vector2(200, 40), Trabalhos.tempo(maxf(m.dist / 8 + 35 - v.t_cor, 0)), 24); baixo = "pontos"
		"estaciona": _tx(o + Vector2(10, 40), Trabalhos.tempo(v.t_cor), 32, cor); _tx(o + Vector2(200, 40), "%d toques" % v.toques, 22, Color.WHITE if v.toques == 0 else Color(1, .5, .35)); baixo = "Dentro do lugar: para o carro" if v.dentro() else "Encosta o carro ao passeio, entre os dois"
		"arranque": _tx(o + Vector2(10, 40), Trabalhos.tempo(v.t_cor), 32, cor); _tx(o + Vector2(200, 40), "%.0f km/h" % (absf(p.carro.vel) * 3.6), 24); baixo = "Espera pelo verde" if v.fase != "prova" else "Vais à frente" if v._pos == 1 else "Vais atrás"
		"elimina": _tx(o + Vector2(10, 40), "%d.º de %d" % [v._pos, v.rivais.filter(func(r): return not r.fora).size() + 1], 32, cor if v._pos <= v.rivais.filter(func(r): return not r.fora).size() else Color(1, .4, .3)); _tx(o + Vector2(200, 40), "%d s" % ceili(maxf(v.t_elim, 0)), 28, Color.WHITE if v.t_elim > 6 else Color(1, .5, .35)); baixo = "O último sai quando o tempo acabar"
		"circuito": _tx(o + Vector2(10, 40), "%d.º de %d" % [v._pos, v.rivais.size() + 1], 32, cor); _tx(o + Vector2(200, 40), Trabalhos.tempo(v.t_cor), 28); baixo = "Volta %d de %d" % [v.volta(), int(m.voltas)]
		_: _tx(o + Vector2(10, 40), "%d.º de %d" % [v._pos, v.rivais.size() + 1], 32, cor); _tx(o + Vector2(200, 40), Trabalhos.tempo(v.t_cor), 28); baixo = "Passagem %d de %d" % [mini(v.prox, v.pc_s.size() - 1), v.pc_s.size() - 1]
	_tx(o + Vector2(10, 70), baixo, 16, Tema.SUAVE, false)
	if v.alvos.size():      # objetivos de bronze, prata e ouro
		if v.alvos.size() == 1: _tx(o + Vector2(10, 108), "%s: %s pontos" % [m.dono.n, Trabalhos.num(v.alvos[0])], 17, Color.WHITE, false); return
		for i in 3: var t: String = Trabalhos.marca_txt(m.t, v.alvos[i]).replace(" pontos", "") if m.t != "estaciona" else "%d s" % int(v.alvos[i]); draw_circle(o + Vector2(18 + i * 134, 102), 7, METAL[i + 1], true, -1, true); _tx(o + Vector2(32 + i * 134, 108), t, 17, Color.WHITE, false)
## nota do copiloto: a seta e o numero da proxima curva, os metros que faltam e a que vem depois
func _copiloto(W: float) -> void:
	var v: Provas = tr.prova; if v.fase != "prova" or v.notas.is_empty(): return
	var l := Copiloto.proximas(v.notas, v.s_nota); if l.is_empty() or l[0].s - v.s_nota > 220: return
	var q: Dictionary = l[0]; var cor := Color(.95, .30, .25) if q.n in [0, 1] else Color(1, .62, .25) if q.n in [2, 3] else Color(.62, .90, .55) if q.n > 3 else Color(.85, .70, .45); var B := Rect2(W / 2 - 170, 186, 340, 74); draw_style_box(Tema.caixa(Color(.055, .038, .095, .78), 10, 0), B); _curva(B.position + Vector2(44, 38), q, cor, 24)
	_tx(B.position + Vector2(86, 34), Copiloto.texto(q).left(1).to_upper() + Copiloto.texto(q).substr(1), 22); var d := int(maxf(q.s - v.s_nota, 0) / 10) * 10; _tx(B.position + Vector2(86, 60), ("a %d m" % d if d > 0 else "agora") + (", depois " + Copiloto.texto(l[1]).to_lower() if l.size() > 1 and l[1].s - q.fim < 60 else ""), 16, Tema.SUAVE, false)
func _curva(c: Vector2, q: Dictionary, cor: Color, r: float) -> void:
	if q.lado == 0: draw_circle(c, r * .45, cor, true, -1, true); return
	var a := deg_to_rad([165, 105, 85, 65, 48, 32, 18][q.n + 0] if q.n >= 0 else 0); var pts := PackedVector2Array([Vector2(0, r)]); var o := Vector2.ZERO; var d := Vector2(0, -1); pts.append(o)      # sobe a direito e depois vira
	for i in 8: d = d.rotated(a / 8 * q.lado); o += d * r * .17; pts.append(o)
	var m := Vector2(-q.lado * r * .35, 0); for i in pts.size(): pts[i] += c + m
	draw_polyline(pts, cor, 6, true); var f := pts[-1]; draw_colored_polygon(PackedVector2Array([f + d * r * .5, f + d.orthogonal() * r * .38, f - d.orthogonal() * r * .38]), cor)
## luzes da partida dos arranques
func _semaforo(W: float) -> void:
	var v: Provas = tr.prova; if v.tipo() != "arranque" or not (v.fase == "luzes" or v.fase == "prova" and v.t_cor < 1.2): return
	draw_style_box(Tema.caixa(Color(.045, .030, .080, .88), 14, 0), Rect2(W / 2 - 124, 176, 248, 84)); var cs := [Color(.95, .16, .12), Color(1, .72, .15), Color(.25, .95, .35)]
	for i in 3: draw_circle(Vector2(W / 2 + (i - 1) * 76, 218), 28, cs[i] if i == v.luz else Color(.12, .13, .15), true, -1, true)
## contador de drift: so aparece enquanto o carro desliza
func _drift(W: float) -> void:
	var v: Provas = tr.prova
	if v.der_p < 40: return
	var a := clampf(v.der_fim / .9, .35, 1); _tx(Vector2(W / 2, size.y * .22), Trabalhos.num(v.der_p), 40, Color(Icones.COR.drift.lightened(.25), a), true, 1); _tx(Vector2(W / 2, size.y * .22 + 26), "x%.1f   %.0f°" % [v.multiplicador(), rad_to_deg(v.der_ang)], 18, Color(1, 1, 1, a), false, 1)
func _res() -> void:
	var r := tr.resultado; var B := Rect2(size.x / 2 - 260, size.y * .25, 520, 190 + r.linhas.size() * 36); draw_style_box(Tema.caixa(Color(.055, .038, .095, .92), 14, 0), B); _tx(Vector2(size.x / 2, B.position.y + 58), r.titulo, 34, Color.WHITE, true, 1); var y := B.position.y + 104
	if r.has("medalha") and r.medalha > 0: draw_circle(Vector2(B.position.x + 50, B.position.y + 48), 17, METAL[r.medalha], true, -1, true); draw_arc(Vector2(B.position.x + 50, B.position.y + 48), 11, 0, TAU, 24, Color(0, 0, 0, .35), 2, true)
	for l in r.linhas: _tx(Vector2(B.position.x + 44, y), l[0], 20, Tema.SUAVE, false); _tx(Vector2(B.end.x - 44, y), Telemovel.corta(l[1], Tema.letra(2), 22, 416 - Tema.letra(1).get_string_size(l[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 22).x), 20, Color.WHITE, true, 2); y += 36
	_tx(Vector2(size.x / 2, y + 16), ("+" if r.total >= 0 else "") + Trabalhos.eur(r.total), 32, Color(.55, .95, .62) if r.total >= 0 else Color(1, .5, .4), true, 1); _tx(Vector2(size.x / 2, y + 48), p.dica("F para continuar"), 17, Tema.REALCE, false, 1)
## proxima manobra do GPS, por cima do minimapa
func _gps() -> void:
	var g: Guia = p.hud.get_node("mini").guia; if tr.fase != "" or tr.rota.size() < 2 or g.m.is_empty(): return
	var B := Rect2(28, size.y - 28 - 290 - 14 - 78, 290, 78); var perto: bool = g.falta < 60 and g.m.tipo != "fim"; draw_style_box(Tema.caixa(Tema.REALCE if perto else CAIXA, 14, 0), B); _seta_gps(B.position + Vector2(42, 40), g.m)
	var n: String = g.m.get("nome", ""); var tx := g.texto(); var d := Guia.metros(g.falta) if g.falta >= 10 else "agora"; if g.m.tipo == "volta": d = tx; tx = ""
	draw_string(Tema.letra(2), B.position + Vector2(82, 36), d, HORIZONTAL_ALIGNMENT_LEFT, 200, 32); var b := n if n != "" and g.m.tipo != "rotunda" else tr.destino_nome if g.m.tipo in ["fim", "volta"] else tx; draw_string(Tema.letra(1), B.position + Vector2(82, 63), b, HORIZONTAL_ALIGNMENT_LEFT, 200, 20, Color(1, 1, 1, .95 if perto else .74), TextServer.JUSTIFICATION_NONE)
func _seta_gps(c: Vector2, m: Dictionary) -> void:
	var W := Color.WHITE
	if m.tipo == "fim": Icones.desenhar(self, "destino", c, 19, false); return
	if m.tipo == "volta": draw_arc(c + Vector2(0, -4), 11, PI, TAU, 20, W, 6, true); draw_line(c + Vector2(11, -4), c + Vector2(11, 18), W, 6, true); draw_line(c + Vector2(-11, -4), c + Vector2(-11, 6), W, 6, true); draw_colored_polygon(PackedVector2Array([c + Vector2(-11, 18), c + Vector2(-22, 4), c + Vector2(0, 4)]), W); return
	if m.tipo == "rotunda":
		draw_arc(c, 13, 0, TAU, 32, Color(1, 1, 1, .35), 6, true); draw_line(c + Vector2(0, 13), c + Vector2(0, 29), W, 5, true); var f: float = -PI / 2 + m.ang; draw_arc(c, 13, PI / 2, f - (TAU if f > PI / 2 else 0.0), 28, W, 6, true); var u := Vector2.from_angle(f); draw_line(c + u * 13, c + u * 20, W, 6, true); draw_colored_polygon(PackedVector2Array([c + u * 32, c + u * 19 + u.orthogonal() * 11, c + u * 19 - u.orthogonal() * 11]), W); return
	var d := Vector2.from_angle(-PI / 2 + clampf(m.ang, -2.3, 2.3)); var o := c + Vector2(-m.lado * 7, -3); draw_polyline(PackedVector2Array([c + Vector2(-m.lado * 7, 22), o + Vector2(0, 5), o + Vector2(0, 5).lerp(d * 9, .5) * .6, o + d * 11]), W, 6, true); draw_colored_polygon(PackedVector2Array([o + d * 25, o + d * 10 + d.orthogonal() * 11, o + d * 10 - d.orthogonal() * 11]), W)
