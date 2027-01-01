class_name Esplanada extends Node3D
## Pausa para cafe no Jardim Bar (Canedo), no Ritual (Lobao) e no Docinho (Vila Maior): sair do carro, andar a pe ate a esplanada, sentar, beber um expresso ou um fino e fumar um cigarro. Pedido do dono do projeto.
## So se anda a volta da esplanada. O sitio vem da placa do mapa; as medidas das mesas, das cadeiras e da guarda sao as de tools/canedo.py (_jardim), tools/lobao.py (_mesa) e tools/locais.py (esplanada do cafe).
## Um cafe novo e mais uma entrada em _sitios(): a placa, as mesas e, se houver, o piso levantado. Fica ativo o mais perto do carro (_escolher).
## Referencial da esplanada: u ao longo da parede, a contar da Rua Principal; o para fora da parede; h acima do piso.
const PERTO := 30.0; const LONGE := 35.0      # ate onde se sai do carro e ate onde se anda
const OLHOS := 1.66; const OLHOS_S := 1.17; const RAIO := .2; const DEGRAU := .42
const PASSAS := 12; const BEBIDAS := {cafe = {n = "expresso", preco = 1, goles = 6}, fino = {n = "fino", preco = 2, goles = Fino.GOLES}}
const T_GOLE := 2.7; const T_FINO := 3.7; const T_PASSA := 3.6; const T_ACENDE := 3.4
const PELE := Color(.78, .55, .42); const MANGA := Color(.10, .12, .16)

var p; var existe := false; var estado := ""      # "" no carro, "pe" ou "sentado"
var sitios: Array = []; var qual := -1; var nome := ""      # os cafes que o mapa tem e o que esta ativo; as variaveis da linha de baixo sao as desse
var o0 := Vector3.ZERO; var eu := Vector3.RIGHT; var en := Vector3.BACK; var chao := 0.0; var piso := Rect2(); var meio := Vector2.ZERO; var tampo := .74; var cadeiras: Array = []; var tapos: Array = []
var pos := Vector3.ZERO; var quer := Vector3.ZERO; var rumo := 0.0; var incl := 0.0      # quer: direcao pedida pelos testes
var lugar := -1; var tem := {cafe = 0, fino = 0}; var servida := {cafe = false, fino = false}; var fila: Array = []; var a_vir := ""; var pediu := false; var passas := 0; var acao := ""; var t := 0.0
var bebeu := 0; var _modo := 0; var _motor := true; var _desv := Vector3.ZERO; var _y := 0.0; var _passada := 0.0; var _bal := 0.0; var _t_aviso := 0.0; var _tocou := 0; var _mostra_f := 0.0
var _sons := {}; var _cor: StandardMaterial3D; var _louca: StandardMaterial3D; var _brasa_m: StandardMaterial3D; var _fumo_m: StandardMaterial3D
var senhora: Senhora; var gente: Array[Senhora] = []; var alto_placa := 0.0      # quem serve aqui; gente: um por cafe, pela ordem de 'sitios'
var servico: Node3D; var fino: Fino; var vazios := {}; var mao_g: Node3D; var mesa: Node3D; var chavena: Node3D; var cafe: MeshInstance3D; var mao_c: Node3D; var isqueiro: Node3D; var mao_f: Node3D; var papel: MeshInstance3D; var brasa: MeshInstance3D; var fio: GPUParticles3D; var sopro: GPUParticles3D; var vapor: GPUParticles3D; var luz: OmniLight3D

func preparar(principal) -> void:
	p = principal; visible = false; physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_sitios(); existe = sitios.size() > 0
	if not existe: return
	_usar(0); _fazer()

# ------------------------------------------------------------------ os cafes
## d: da mesa para quem se senta, em (u, o); m: centro da mesa; y: altura do chao ai, a contar de 'chao'
static func _cadeira(m: Vector2, d: Vector2, longe: float, y := 0.0) -> Dictionary: var c := m + d * longe; return {u = c.x, o = c.y, d = d, m = m, y = y}
## a placa no mapa: pelo nome ou, se ainda nao o tiver, pelo tipo e pelo sitio
func _placa(tx: String, tipo := "", perto := Vector2.ZERO) -> Dictionary:
	for a in p.mundo.info["adereços"]: if a.get("tx", "") == tx: return a
	if tipo != "": for a in p.mundo.info["adereços"]: if a.get("k", "") == tipo and Vector2(a.x, a.z).distance_to(perto) < 12: return a
	return {}
## referencial a partir da placa, que fica em (u, 'fora' da parede, h)
func _base(a: Dictionary, n: String, u: float, fora: float, h: float) -> Dictionary: var f := Vector3(sin(a.r), 0, cos(a.r)); var l := Vector3(-f.z, 0, f.x); return {n = n, placa = a.y, en = f, eu = l, chao = a.y - h, o0 = Vector3(a.x, a.y - h, a.z) - f * fora - l * u, piso = Rect2(), tampo = .74, cad = [], tapos = []}
func _sitios() -> void:
	var a := _placa("JARDIM BAR")
	if a.size():
		var s := _base(a, "Jardim Bar", 19.4, .06, 2.62); s.piso = Rect2(14.6, 0, 8.2, 6.2); s.meio = Vector2(18.7, 3.1)
		for u in [21.3, 18.9, 16.4]:
			for o in [2.0, 4.4]:
				s.tapos.append(Rect2(u - .35, o - .35, .7, .7))
				for k in [-1.0, 1.0]: s.cad.append(_cadeira(Vector2(u, o), Vector2(k, 0), .76)); s.tapos.append(Rect2(u + k * .76 - .22, o - .2, .44, .4))
		s.tapos.append(Rect2(14.6, 6.0, 8.2, .2)); s.tapos.append(Rect2(14.55, 0, .12, 6.2)); sitios.append(s)      # guarda
	a = _placa("RITUAL IMAGINÁRIO")
	if a.size():      # terraco em frente ao cafe, com quatro mesas redondas de quatro cadeiras. Em lobao.py o u cresce para o outro lado e a placa esta em (3,9, 0,1)
		var s := _base(a, "Ritual", 0, .1, 2.8); s.piso = Rect2(-11.5, -1.8, 15.7, 5.4); s.meio = Vector2(-1.0, 1.6); s.tampo = .75
		for q in [[1.4, 1.2, .3], [3.9, 2.4, .8], [5.6, 1.0, .1], [8.6, 1.6, .5]]:
			var m := Vector2(3.9 - q[0], q[1]); s.tapos.append(Rect2(m - Vector2(.27, .27), Vector2(.54, .54)))
			for k in 4: var w := Vector3(cos(q[2] + k * PI / 2), 0, sin(q[2] + k * PI / 2)); var c := _cadeira(m, Vector2(w.dot(s.eu), w.dot(s.en)), .75); s.cad.append(c); s.tapos.append(Rect2(c.u - .2, c.o - .2, .4, .4))
		sitios.append(s)
	a = _placa("DOCINHO", "cafe", Vector2(-1669.9, 61.3))
	if a.size():      # duas mesas com guarda-sol no separador da avenida, em frente a porta
		var s := _base(a, "Docinho", 0, 1.36, 3.42); var ms := [Vector3(-1670.3, 0, 52.43), Vector3(-1667.7, 0, 51.13)]; s.chao = p.mundo.altura(ms[0].x, ms[0].z); s.o0.y = s.chao; s.meio = Vector2.ZERO
		for w in ms:
			var d: Vector3 = w - s.o0; var m := Vector2(d.dot(s.eu), d.dot(s.en)); var y: float = p.mundo.altura(w.x, w.z) - s.chao; s.meio += m / 2; s.tapos.append(Rect2(m - Vector2(.38, .38), Vector2(.76, .76)))
			for k in [-1.0, 1.0]: var c := _cadeira(m, Vector2(k * s.eu.x, k * s.en.x), .95, y); s.cad.append(c); s.tapos.append(Rect2(c.u - .22, c.o - .22, .44, .44))
		sitios.append(s)
func _usar(i: int) -> void:
	if i == qual: return
	qual = i; var s: Dictionary = sitios[i]; nome = s.n; o0 = s.o0; eu = s.eu; en = s.en; chao = s.chao; piso = s.piso; meio = s.meio; tampo = s.tampo; cadeiras = s.cad; tapos = s.tapos; alto_placa = s.placa
	if i < gente.size(): senhora = gente[i]
	if luz: luz.position = g(meio.x, meio.y, 2.4)
## o cafe mais perto do carro; a pe nunca muda
func _escolher() -> void:
	if ativa() or not existe: return
	var m := 0; var melhor := INF; var c: Vector3 = p.carro.global_position
	for i in sitios.size(): var s: Dictionary = sitios[i]; var d: float = (s.o0 + s.eu * s.meio.x + s.en * s.meio.y).distance_squared_to(c); if d < melhor: melhor = d; m = i
	_usar(m)

## ponto da esplanada no mapa, e o contrario
func g(u: float, o: float, h: float) -> Vector3: return o0 + eu * u + en * o + Vector3.UP * h
func local(q: Vector3) -> Vector2: var d := q - o0; return Vector2(d.dot(eu), d.dot(en))
func ativa() -> bool: return estado != ""
func _centro() -> Vector3: return g(meio.x, meio.y, 0)

# ------------------------------------------------------------------ sair do carro e voltar
func pode_sair() -> bool:
	if not existe or ativa() or not p.jogando or p.trab.fase != "" or p.trab.ativo.size() or p.trab.resultado.size() or p.trab.missoes.perseguicao.ativa() or p.operacao.ativa(): return false
	if p.carro.linear_velocity.length() >= .6: return false
	_escolher(); return p.carro.global_position.distance_to(_centro()) < PERTO and p.trab.perto().is_empty()
func sai() -> void:
	var c: Carro = p.carro; var onde := Vector3.INF
	for k in [Vector3(-1.6, 0, .2), Vector3(1.6, 0, .2), Vector3(0, 0, 3.2), Vector3(0, 0, -3.2)]:
		var q: Vector3 = c.global_transform * k; q.y = c.global_position.y; q.y = solo(q)
		if livre(q): onde = q; break
	if onde == Vector3.INF: p.dizer("Não há espaço para abrir a porta"); return
	p.trab.tele.fechar_ja(); c.pede_fumo = false; c.esvaziar(true)      # o telemovel aberto prendia teclas que a pe tambem se usam
	estado = "pe"; pos = onde; _y = pos.y; quer = Vector3.ZERO; _limpa_mesa(); bebeu = 0; passas = 0; acao = ""; _desv = Vector3.ZERO; _mostra_f = 0
	_modo = p.cam.modo; _motor = c.motor_ligado; p._cam(0, true); p.cam.near = .04; c.motor_ligado = false; c.pede_nitro = false; visible = true; mesa.visible = false
	for x in p.hud.get_children(): if x is Velocimetro: x.visible = false
	olha(_centro() + Vector3.UP * 1.2); toca("senta"); p.dizer("Analógico esquerdo para andar  ·  Back volta ao carro" if p.comando else "W A S D para andar  ·  R volta ao carro")
## acaba a pausa e volta ao volante. Tambem e chamada quando o jogo muda de sitio (ver principal._estado)
func voltar() -> void:
	if not ativa(): return
	estado = ""; visible = false; acao = ""; _limpo(false); p.carro.esvaziar(false); _devolve(); _limpa_mesa(); mao_g.visible = false; senhora.some(); p.carro.motor_ligado = _motor; p.carro.mao = 0; p._cam(_modo, true)
## entra no carro. Se bebeu finos, a GNR aparece pelo caminho (operacao.gd)
func _entra() -> void: var b := bebeu; voltar(); toca("senta"); bebeu = 0; if b > 0: p.operacao.armar()
func perto_carro() -> bool:
	var q: Vector3 = p.carro.global_transform.affine_inverse() * pos; return absf(q.x) < 2.3 and absf(q.z) < 2.6

# ------------------------------------------------------------------ andar
## altura do chao: passeios e degraus vem das colisoes do mapa
func solo(q: Vector3) -> float:
	var l := local(q)
	if piso.has_area() and l.x > piso.position.x and l.x < piso.end.x and l.y > piso.position.y + .05 and l.y < piso.end.y and q.y > chao - DEGRAU: return chao + .02
	var y: float = p.mundo.altura(q.x, q.z); var h := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * .5, q + Vector3.DOWN * 3, 2)); return maxf(y, h.position.y) if h else y
func livre(q: Vector3) -> bool:
	if absf(q.y - chao) < 1.2:
		var l := local(q)
		for r in tapos: if l.distance_to(l.clamp(r.position, r.end)) < RAIO: return false
	var f := CapsuleShape3D.new(); f.radius = RAIO; f.height = 1.25; var x := PhysicsShapeQueryParameters3D.new(); x.shape = f; x.collision_mask = 6; x.transform.origin = q + Vector3.UP * (.45 + f.height / 2); return get_world_3d().direct_space_state.intersect_shape(x, 1).is_empty()
func _tenta(d: Vector3) -> bool:
	var q := pos + d; q.y = solo(q)
	if absf(q.y - pos.y) > DEGRAU or not livre(q) or q.distance_to(_centro()) > maxf(LONGE, pos.distance_to(_centro())): return false
	pos = q; return true
func _andar(dt: float) -> void:
	var v := quer
	if not (p.teste and p.teste.manda):
		var x := Input.get_action_strength("dir") - Input.get_action_strength("esq"); var z := Input.get_action_strength("trava") - Input.get_action_strength("acel"); var jy := Input.get_joy_axis(0, JOY_AXIS_LEFT_Y)
		if absf(jy) > .15: z = jy
		v = (Basis(Vector3.UP, rumo) * Vector3(x, 0, z)).limit_length(1)
	var vel := 3.1 if Input.is_physical_key_pressed(KEY_SHIFT) or Input.is_joy_button_pressed(0, JOY_BUTTON_RIGHT_SHOULDER) else 1.7; var d := v * vel * dt; var antes := pos
	if d.length() > .0001 and not _tenta(d):      # encostado a uma parede, mesa ou carro, desliza ao longo dele
		for k in [25, -25, 50, -50, 70, -70, 86, -86]: if _tenta(d.rotated(Vector3.UP, deg_to_rad(k)) * cos(deg_to_rad(k))): break
	var andou := Vector2(pos.x - antes.x, pos.z - antes.z).length(); _passada += andou; _bal = lerpf(_bal, minf(andou / maxf(dt, .001) / 1.7, 1.3), 1 - exp(-dt * 8))
	if _passada > .74: _passada = 0; toca("passo_%d" % (randi() % 4), -9)
	_y = lerpf(_y, pos.y, 1 - exp(-dt * 12))

# ------------------------------------------------------------------ sentar
const ALCANCE := 1.45
## a cadeira ao alcance; entre varias, conta mais aquela para onde se olha
func perto_cadeira() -> int:
	var m := -1; var melhor := INF; var l := local(pos); var olhar := -Basis(Vector3.UP, rumo).z; var ol := Vector2(olhar.dot(eu), olhar.dot(en))
	if absf(pos.y - chao) > .45: return -1
	for i in cadeiras.size():
		if p.pessoas and p.pessoas.ocupada(qual, i): continue
		var d := Vector2(cadeiras[i].u, cadeiras[i].o) - l; var n := d.length() - .6 * ol.dot(d.normalized())
		if d.length() < ALCANCE and n < melhor: melhor = n; m = i
	return m
## sitio livre ao lado da cadeira, para onde se levanta
func _lado(i: int) -> Vector3:
	var c: Dictionary = cadeiras[i]; var d: Vector2 = c.d; var l := Vector2(-d.y, d.x); var aqui := Vector2(c.u, c.o); if l.dot(meio - aqui) < 0: l = -l      # primeiro o lado do meio da esplanada
	for k in [l * .72, l * -.72, d * .6 + l * .6, d * .6 - l * .6, d * .72, d * .9 + l * .5, d * .9 - l * .5]: var q := g(aqui.x + k.x, aqui.y + k.y, c.y + .02); q.y = solo(q); if livre(q): return q
	return g(aqui.x + d.x * .9, aqui.y + d.y * .9, c.y + .02)
func senta(i: int) -> void:
	var antes := _olho(); lugar = i; _limpo(true); estado = "sentado"; _limpa_mesa(); passas = 0; acao = ""; _mostra_f = 0; var c: Dictionary = cadeiras[i]; var d: Vector2 = c.d; pos = g(c.u + d.x * .02, c.o + d.y * .02, c.y + .02); _desv = antes - _olho(); _t_aviso = 9; toca("senta")
	var z := eu * d.x + en * d.y; var longe: float = Vector2(c.u, c.o).distance_to(c.m); mesa.global_transform = Transform3D(Basis(Vector3.UP.cross(z), Vector3.UP, z), g(c.m.x, c.m.y, c.y + tampo) + z * (longe - .76)); mesa.visible = true; olha(g(c.m.x - d.x * .74, c.m.y - d.y * .74, c.y + .62))      # na mesa, x fica a direita de quem se senta e z aponta para quem se senta
func fechado() -> bool: return not Horarios.aberto(nome, p.hora)
func levanta() -> void: _limpo(false); _devolve(); _limpa_mesa(); mao_g.visible = false; var antes := _olho(); pos = _lado(lugar); _y = pos.y; estado = "pe"; lugar = -1; acao = ""; mesa.visible = false; mao_c.visible = false; mao_f.visible = false; fio.emitting = false; _desv = antes - _olho(); toca("senta")
## k: "cafe" ou "fino". Podem pedir-se os dois, e outro quando o anterior acaba
func pede(k: String) -> void:
	if estado != "sentado": return
	if fechado(): p.dizer("Já fechou. %s" % Horarios.texto(nome)); return
	var b: Dictionary = BEBIDAS[k]
	if k in fila or a_vir == k: p.dizer("O %s já vem a caminho" % b.n); return
	if tem[k] > 0: p.dizer("Ainda tens %s" % ("café" if k == "cafe" else "fino")); return
	if p.trab.dinheiro < b.preco: p.dizer("Não tens dinheiro para o %s" % b.n); return
	p.trab.dinheiro -= b.preco; pediu = true; fila.append(k); _t_aviso = 9; p.dizer("Um %s, %s" % [b.n, Trabalhos.eur(b.preco)])
	if senhora.estado == "": _chama()
func _coisa(k: String) -> Node3D: return servico if k == "cafe" else fino
func _pouso(k: String) -> Transform3D: return Transform3D(Basis(), C_POUSO if k == "cafe" else F_POUSO)
## a senhora sai com o primeiro pedido da fila. Se houver um igual ja vazio na mesa, leva-o de volta
func _chama() -> void:
	var k: String = fila.pop_front(); a_vir = k; var o := _coisa(k); var v: Node3D = null; o.transform = _pouso(k); var onde := o.global_position
	if servida[k]: v = vazios[k]; v.global_transform = o.global_transform; v.visible = true; if k == "fino": v.passo(.001)
	servida[k] = false; o.visible = true
	if k == "cafe": chavena.transform = Transform3D(); _chicara(0); vapor.restart(); vapor.emitting = true
	else: fino.tirado()
	var c: Dictionary = cadeiras[lugar]
	if not senhora.traz(c.m.x, c.m.y, onde, k, o, v):      # sem caminho (um carro atravessado a porta): o pedido aparece na mesa
		if v: v.visible = false
		_servido(); _la_dentro()
func _servido() -> void: var k := a_vir; a_vir = ""; _coisa(k).transform = _pouso(k); servida[k] = true; tem[k] = BEBIDAS[k].goles; _t_aviso = 9; toca("pousa" if k == "cafe" else "copo")
func _la_dentro() -> void: if fila.size() and estado == "sentado": _chama()
## levantou-se antes de vir o que pediu: ela volta para tras e o dinheiro tambem
func _devolve() -> void:
	var l := fila + ([a_vir] if a_vir != "" else [])
	if l.is_empty(): return
	for k in l: p.trab.dinheiro += BEBIDAS[k].preco
	if a_vir != "": _coisa(a_vir).visible = false; senhora.desiste()
	fila = []; a_vir = ""; p.dizer("Pedido anulado")
func _limpa_mesa() -> void:
	for k in tem: tem[k] = 0; servida[k] = false; _coisa(k).visible = false; if not senhora.leva(vazios[k]): vazios[k].visible = false
	fila = []; a_vir = ""; pediu = false
## o que se bebe: havendo os dois, aquele para onde se olha
func bebida() -> String:
	var l := tem.keys().filter(func(k): return tem[k] > 0)
	if l.size() < 2: return "" if l.is_empty() else l[0]
	var f: Vector3 = -p.cam.global_transform.basis.z; var d := func(k: String) -> float: return f.angle_to(_coisa(k).global_position + Vector3.UP * .05 - p.cam.global_position)
	return "cafe" if d.call("cafe") < d.call("fino") else "fino"
func gole() -> void:
	if estado != "sentado" or acao != "": return
	var k := bebida(); if k != "": acao = "gole" if k == "cafe" else "fino"; t = 0; _tocou = 0
func passa() -> void:
	if estado != "sentado" or acao != "": return
	acao = "passa" if passas > 0 else "acende"; t = 0; _tocou = 0
	if passas == 0: _papel(1.0); brasa.visible = false

## sentado, o ecra fica so com a vista
func _limpo(sim: bool) -> void: p.hud.get_node("mini").visible = not sim; p.rua.visible = not sim

# ------------------------------------------------------------------ teclas e avisos
func tecla_f() -> void:
	match estado:
		"": if pode_sair(): sai()
		"pe":
			var i := perto_cadeira()
			if i >= 0 and fechado(): p.dizer("Fechado. %s" % Horarios.texto(nome))
			elif i >= 0: senta(i)
			elif perto_carro(): _entra()
		"sentado":
			pede("cafe")
func tecla(e: InputEvent) -> void:
	if e is InputEventMouseMotion: _roda(e.relative * .0022 * float(p.d.rato))
	elif e.is_action_pressed("aceitar"): tecla_f()
	elif e.is_action_pressed("repor"):
		if estado == "pe": _entra()
		elif acao == "": levanta()
	elif estado == "sentado":
		if e.is_action_pressed("sobe") and not (e is InputEventKey and e.physical_keycode == KEY_SHIFT): pede("fino")
		elif e.is_action_pressed("mao") or e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: gole()
		elif e.is_action_pressed("camara") or e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_RIGHT: passa()
func linha() -> Dictionary:
	match estado:
		"": return {titulo = nome, txt = "Entra na esplanada: café, fino e um cigarro", tecla = "F para sair do carro"} if pode_sair() else {}
		"pe":
			if perto_cadeira() >= 0: return {titulo = "Mesa livre", txt = nome, tecla = "F para sentar"}
			return {titulo = "A tua mota" if p.carro.mota else "O teu carro", txt = "Segue viagem", tecla = "F para entrar"} if perto_carro() else {}
	if pediu and _t_aviso <= 0 or acao in ["gole", "fino"]: return {}      # a beber, nada tapa o copo
	var k := bebida(); var vem: String = a_vir if a_vir != "" else fila[0] if fila.size() else ""; var ti := "Pedir alguma coisa"
	if k != "": ti = ("A: beber o " if p.comando else "Botão esquerdo: beber o ") + BEBIDAS[k].n
	elif vem != "": ti = "%s já traz o %s" % [senhora.g.n, BEBIDAS[vem].n] if senhora is Empregado else "O %s vem já" % BEBIDAS[vem].n
	return {titulo = ti, txt = "Y: fumar  ·  Back: levantar" if p.comando else "Botão direito: fumar  ·  R: levantar", tecla = ("X café %s  ·  RB fino %s" if p.comando else "F café %s  ·  E fino %s") % [Trabalhos.eur(BEBIDAS.cafe.preco), Trabalhos.eur(BEBIDAS.fino.preco)]}

# ------------------------------------------------------------------ olhar
func _roda(v: Vector2) -> void: rumo = wrapf(rumo - v.x, -PI, PI); incl = clampf(incl - v.y, -1.25, 1.1); _limita()
func _limita() -> void:      # sentado, a cabeca nao da a volta toda
	if estado == "sentado": var f := _frente(); rumo = f + clampf(wrapf(rumo - f, -PI, PI), -1.9, 1.9); incl = clampf(incl, -.95, .9)
func _frente() -> float: var c: Vector2 = cadeiras[lugar].d; var d: Vector3 = -(eu * c.x + en * c.y); return atan2(-d.x, -d.z)
func olha(q: Vector3) -> void: var d := q - _olho(); rumo = atan2(-d.x, -d.z); incl = atan2(d.y, Vector2(d.x, d.z).length()); _limita()
func _olho() -> Vector3: return pos + Vector3.UP * OLHOS_S if estado == "sentado" else Vector3(pos.x, _y + OLHOS, pos.z)

## chamado em cada imagem, em vez da camara do carro
func passo(dt: float) -> void:
	dt = minf(dt, .05); var c: Carro = p.carro; c.alvo_acel = 0; c.alvo_trav = 1; c.mao = 1; c.buzina = false
	if p.jogando and dt > 0:
		var js := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y)); if js.length() > .15: _roda(js * dt * 2.4)
		if estado == "pe": _andar(dt)
		_desv *= exp(-dt * 5); _t_aviso -= dt; senhora.passo(dt)
	var b := Basis(Vector3.UP, rumo) * Basis(Vector3.RIGHT, incl); var bal: float = _bal * float(p.d.abano) * float(estado == "pe"); var an := _passada / .74 * PI
	p.cam.global_transform = Transform3D(b, _olho() + _desv + Vector3.UP * sin(an) * .022 * bal); p.cam.fov = p.d.fov
	luz.light_energy = 1.5 * p.mundo.noite; luz.visible = p.mundo.noite > .02; var claro := lerpf(.86, .30, p.mundo.noite); _fumo_m.albedo_color = Color(claro, claro, claro * 1.02)
	if estado == "sentado": _maos(dt)

# ------------------------------------------------------------------ maos, chavena e cigarro
const C_POUSO := Vector3(.10, 0, .13); const F_POUSO := Vector3(.215, 0, -.005)      # chavena e fino na mesa
const P_BAIXO := Vector3(.26, -.42, -.22)
static func _suave(a: float, b: float, x: float) -> float: return smoothstep(a, b, x)
func _pose(q: Vector3, r: Vector3) -> Transform3D: return p.cam.global_transform * Transform3D(Basis.from_euler(r), q)
func _maos(dt: float) -> void:
	t += dt; var na_mesa := servico.global_transform; mao_c.visible = acao in ["gole", "acende"]; mao_g.visible = acao == "fino"; isqueiro.visible = acao == "acende"
	if acao == "gole":
		var k := _suave(.5, 1.15, t) - _suave(1.75, 2.3, t); var vira := _suave(1.1, 1.35, t) - _suave(1.6, 1.8, t); var boca := _pose(Vector3(0, -.088 + .012 * vira, -.150), Vector3(.10 + .62 * vira, 0, 0)); var q := na_mesa.interpolate_with(boca, k); q.origin += Vector3.UP * .05 * sin(PI * k) * (1 - k); chavena.global_transform = q
		var m := chavena.global_transform; var fora := 1 - (_suave(0, .45, t) - _suave(2.3, 2.7, t)); m.origin += p.cam.global_transform.basis * (Vector3(.16, -.30, .12) * fora); mao_c.global_transform = m * Transform3D(Basis(), Vector3(.047, .030, 0))
		_marca(.42, "pega"); _marca(1.15, "gole"); _marca(2.25, "pousa")
		if t >= T_GOLE: tem.cafe -= 1; _chicara(1.0 - float(tem.cafe) / BEBIDAS.cafe.goles); acao = ""; mao_c.visible = false; if tem.cafe == 0: _t_aviso = 9
		elif t > 1.6: _chicara(1.0 - float(tem.cafe - 1) / BEBIDAS.cafe.goles)
	elif chavena.global_transform != na_mesa: chavena.global_transform = na_mesa
	if acao == "fino": _bebe_fino()
	if fino.visible: fino.passo(dt)
	# mao do cigarro: descansa a esquerda e sobe a boca
	var ini := .0 if acao == "passa" else 0.0; var ate := 2.05 if acao == "acende" else 1.45; var boca_f := _suave(ini, ini + .6, t) - _suave(ate, ate + .6, t) if acao in ["passa", "acende"] else 0.0
	_mostra_f = move_toward(_mostra_f, float(passas > 0 or acao == "acende"), dt * 2.2); mao_f.visible = _mostra_f > .01; var respira := sin(Time.get_ticks_msec() / 1300.0) * .003
	var descanso := _pose(Vector3(-.17, -.135 + respira - .3 * (1 - _suave(0, 1, _mostra_f)), -.34), Vector3(-.35, -.35, -.30)); var na_boca := _pose(Vector3(-.004, -.066, -.105), Vector3(.05, .06, -.62))
	mao_f.global_transform = descanso.interpolate_with(na_boca, boca_f)
	var puxa := 0.0
	if acao == "acende":
		var sobe := _suave(.35, .85, t) - _suave(1.9, 2.4, t); var tip := mao_f.global_transform * Vector3(0, 0, -.078); var alto := Transform3D(p.cam.global_transform.basis, tip) * Transform3D(Basis(), Vector3(.004, -.034, 0)); mao_c.global_transform = _pose(P_BAIXO, Vector3.ZERO).interpolate_with(alto, sobe); isqueiro.get_node("chama").visible = t > .95 and t < 1.85; isqueiro.get_node("chama").scale = Vector3.ONE * (1 + .12 * sin(t * 47)); puxa = _suave(1.2, 1.5, t) - _suave(1.9, 2.1, t); brasa.visible = t > 1.35; _marca(.75, "isqueiro"); _marca(2.5, "sopra")
		if t >= T_ACENDE: acao = ""; passas = PASSAS - 1; _papel(float(passas) / PASSAS)
	elif acao == "passa":
		puxa = _suave(.6, .85, t) - _suave(1.3, 1.5, t); _marca(.6, "puxa"); _marca(1.95, "sopra"); if t > .6: _papel((passas - clampf((t - .6) / .8, 0, 1)) / PASSAS)
		if t >= T_PASSA: acao = ""; passas -= 1; if passas == 0: p.dizer("Cigarro apagado")
	var deita := acao == "acende" and t > 2.5 and t < 3.2 or acao == "passa" and t > 1.95 and t < 2.75; sopro.emitting = deita; if deita: sopro.global_transform = _pose(Vector3(0, -.075, -.13), Vector3(.10, 0, 0))
	_brasa_m.emission_energy_multiplier = 1.1 + 5.0 * puxa; fio.emitting = mao_f.visible and brasa.visible; if fio.emitting: fio.global_position = brasa.global_position
## pega no copo, leva-o a boca pela beira, inclina so o preciso para a cerveja la chegar e volta a pousa-lo na base
func _bebe_fino() -> void:
	var g := Fino.GOLES; var bebe := _suave(1.55, 2.25, t); fino.encher((tem.fino - bebe) / g); var na_base := fino.global_transform * Transform3D(Basis(), Vector3(0, Fino.NA_BASE, 0))
	var k := _suave(.55, 1.25, t) - _suave(2.45, 3.10, t); var an := lerpf(.10, fino.inclina(), _suave(1.15, 1.60, t) - _suave(2.20, 2.55, t)); var b := Basis(Vector3.RIGHT, an); var beira := Vector3(0, -.080, -.098)
	var boca: Transform3D = p.cam.global_transform * Transform3D(b, beira - b * Vector3(0, Fino.ALTO, Fino.BOCA)); var q := na_base.interpolate_with(boca, k); q.origin += Vector3.UP * .035 * sin(PI * k); fino.copo.global_transform = q
	var fora := 1 - (_suave(0, .50, t) - _suave(3.20, T_FINO, t)); var m := q; m.origin += p.cam.global_transform.basis * (Vector3(.20, -.34, .14) * fora); mao_g.global_transform = m * Transform3D(Basis(), Vector3(0, Fino.PEGA, 0))
	_marca(1.60, "golada"); _marca(3.05, "copo")
	if t >= T_FINO: tem.fino -= 1; bebeu += 1; fino.encher(float(tem.fino) / g); fino.copo.transform = Transform3D(Basis(), Vector3(0, Fino.NA_BASE, 0)); acao = ""; mao_g.visible = false; if tem.fino == 0: _t_aviso = 9
## um som num certo momento do gesto, uma vez so
func _marca(quando: float, som: String) -> void:
	if t >= quando and t - quando < .5 and _tocou < int(quando * 100): _tocou = int(quando * 100); toca(som)
## nivel do cafe: 0 cheia, 1 vazia
func _chicara(gasto: float) -> void: cafe.visible = gasto < .98; cafe.position.y = lerpf(.041, .012, gasto); var r := lerpf(.0275, .0205, gasto); cafe.scale = Vector3(r, 1, r); if gasto > .6: vapor.emitting = false
func _papel(resta: float) -> void: var l := .012 + .046 * clampf(resta, 0, 1); papel.scale.y = l; papel.position.z = -.020 - l / 2; brasa.position.z = -.020 - l - .002
## chinelos da senhora: mais baixo quanto mais longe
func toca_longe(q: Vector3) -> void: _sons.chinelo.pitch_scale = randf_range(.72, .84); toca("chinelo", -13 - 2.2 * q.distance_to(p.cam.global_position))
func toca(n: String, db := -4.0) -> void:
	if not _sons.has(n): return
	var a = _sons[n]; var t: bool = a.playing; if t: AudioServer.lock()
	a.volume_db = db; if t: AudioServer.unlock()
	a.play()

# ------------------------------------------------------------------ modelos: poucos triangulos, feitos aqui
## osso arredondado entre dois pontos, com grossuras diferentes nas pontas
func _osso(st: SurfaceTool, a: Vector3, b: Vector3, ra: float, rb: float, cor: Color) -> void:
	var d := b - a; var y := d.normalized(); var x := y.cross(Vector3.FORWARD if absf(y.z) < .9 else Vector3.RIGHT).normalized(); var e := SphereMesh.new(); e.radius = 1; e.height = 2; e.radial_segments = 14; e.rings = 6
	p.mundo._prim(st, p.mundo._cil(ra, rb, d.length(), 14), Transform3D(Basis(x, y, x.cross(y)), (a + b) / 2), cor); p.mundo._prim(st, e, Transform3D(Basis().scaled(Vector3.ONE * ra), a), cor); p.mundo._prim(st, e, Transform3D(Basis().scaled(Vector3.ONE * rb), b), cor)
func _malha(faz: Callable, m: Material, pai: Node3D) -> MeshInstance3D:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); faz.call(st); var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.mesh.surface_set_material(0, m); mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; pai.add_child(mi); return mi
func _no(pai: Node3D) -> Node3D: var n := Node3D.new(); pai.add_child(n); return n
## louca de revolucao: perfil de pontos (raio, altura)
func _torno(st: SurfaceTool, f: Array, cor: Color) -> void:
	const N := 28
	for i in f.size() - 1:
		var a: Vector2 = f[i]; var b: Vector2 = f[i + 1]; var nr := Vector2(a.y - b.y, b.x - a.x).normalized()
		for k in N:
			var q := []
			for z in [[k, a], [k + 1, a], [k + 1, b], [k, b]]: var w: float = z[0] * TAU / N; q.append([Vector3(cos(w) * z[1].x, z[1].y, sin(w) * z[1].x), Vector3(cos(w) * nr.x, nr.y, sin(w) * nr.x)])
			var fora: bool = (q[1][0] - q[0][0]).cross(q[2][0] - q[0][0]).dot(q[0][1]) + (q[2][0] - q[0][0]).cross(q[3][0] - q[0][0]).dot(q[0][1]) > 0      # no Godot a frente roda no sentido dos ponteiros
			for j in ([0, 2, 1, 0, 3, 2] if fora else [0, 1, 2, 0, 2, 3]): st.set_color(cor); st.set_normal(q[j][1]); st.add_vertex(q[j][0])
func _fumo(n: int, vida: float, tam: float, vel: Vector2, abre: float, forca: float) -> GPUParticles3D:
	var f := GPUParticles3D.new(); f.amount = n; f.lifetime = vida; f.emitting = false; f.local_coords = false; f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.visibility_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 4, 4)); var m := ParticleProcessMaterial.new(); m.direction = Vector3.UP; m.spread = abre; m.initial_velocity_min = vel.x; m.initial_velocity_max = vel.y; m.gravity = Vector3(.03, .05, .02); m.damping_min = .1; m.damping_max = .3; m.angle_min = 0; m.angle_max = 360; m.turbulence_enabled = true; m.turbulence_noise_strength = .12; m.turbulence_noise_scale = 3.0; m.turbulence_influence_min = .03; m.turbulence_influence_max = .08
	var cs := Curve.new(); cs.add_point(Vector2(0, .12)); cs.add_point(Vector2(1, 1)); var ct := CurveTexture.new(); ct.curve = cs; m.scale_curve = ct; var gr := Gradient.new(); gr.offsets = [0.0, .12, 1.0]; gr.colors = [Color(1, 1, 1, 0), Color(1, 1, 1, forca), Color(1, 1, 1, 0)]; var gt := GradientTexture1D.new(); gt.gradient = gr; m.color_ramp = gt; f.process_material = m; var q := QuadMesh.new(); q.size = Vector2.ONE * tam; q.material = _fumo_m; f.draw_pass_1 = q; add_child(f); return f
func _fazer() -> void:
	_cor = StandardMaterial3D.new(); _cor.vertex_color_use_as_albedo = true; _cor.vertex_color_is_srgb = true; _cor.roughness = .62; _louca = _cor.duplicate(); _louca.roughness = .18; _louca.cull_mode = BaseMaterial3D.CULL_DISABLED
	_brasa_m = StandardMaterial3D.new(); _brasa_m.albedo_color = Color(.25, .06, .02); _brasa_m.emission_enabled = true; _brasa_m.emission = Color(1, .30, .06)
	_fumo_m = StandardMaterial3D.new(); _fumo_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; _fumo_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; _fumo_m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; _fumo_m.billboard_keep_scale = true; _fumo_m.vertex_color_use_as_albedo = true; _fumo_m.disable_receive_shadows = true
	var gr := Gradient.new(); gr.offsets = [0.0, .45, 1.0]; gr.colors = [Color(1, 1, 1, .75), Color(1, 1, 1, .28), Color(1, 1, 1, 0)]; var gt := GradientTexture2D.new(); gt.gradient = gr; gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(.5, .5); gt.fill_to = Vector2(1, .5); gt.width = 64; gt.height = 64; _fumo_m.albedo_texture = gt
	var w: Mundo = p.mundo; var branco := Color(.93, .92, .89); var F := Vector3.BACK
	mesa = _no(self); servico = _no(mesa); servico.position = C_POUSO; _malha(func(st): _torno(st, [Vector2(0, .004), Vector2(.034, .004), Vector2(.062, .012), Vector2(.064, .010), Vector2(.036, 0), Vector2(0, 0)], branco), _louca, servico)
	_malha(func(st): w._prim(st, w._cx(Vector3(.012, .003, .095)), Transform3D(Basis(Vector3.UP, .5), Vector3(.046, .014, .012)), Color(.62, .62, .64)), _louca, servico)      # colher
	_malha(func(st): _torno(st, [Vector2(0, .005), Vector2(.036, .005), Vector2(.043, .024), Vector2(.047, .024), Vector2(.047, 0), Vector2(0, 0)], Color(.16, .13, .11)), _louca, mesa).position = Vector3(-.15, 0, .02)      # cinzeiro
	chavena = _no(servico)
	_malha(func(st):
		_torno(st, [Vector2(0, .009), Vector2(.019, .010), Vector2(.0285, .030), Vector2(.0305, .055), Vector2(.0325, .055), Vector2(.0305, .028), Vector2(.021, .006), Vector2(0, .006)], branco)
		for k in 7: var a := -1.25 + k * .357; var b := a + .357; _osso(st, Vector3(.029 + cos(a) * .015, .032 + sin(a) * .013, 0), Vector3(.029 + cos(b) * .015, .032 + sin(b) * .013, 0), .0028, .0028, branco), _louca, chavena)
	cafe = _malha(func(st): w._prim(st, w._cil(1, 1, .0008, 28), Transform3D(), Color(.30, .15, .06)), _cor, chavena)
	# mao direita: indicador e polegar na asa; a origem e a asa
	mao_c = _no(self); _malha(func(st):
		_osso(st, Vector3(.052, .012, .022), Vector3(.024, .017, .006), .0088, .0078, PELE); _osso(st, Vector3(.024, .017, .006), Vector3(.004, .004, -.003), .0078, .0068, PELE)
		_osso(st, Vector3(.050, .004, .054), Vector3(.024, .018, .030), .0105, .0092, PELE); _osso(st, Vector3(.024, .018, .030), Vector3(.004, .014, .010), .0092, .0074, PELE)
		for k in 3: var y := -.006 - k * .017; _osso(st, Vector3(.056, y, .024), Vector3(.026, y - .004, .006), .0090 - k * .0005, .0082 - k * .0005, PELE); _osso(st, Vector3(.026, y - .004, .006), Vector3(.026, y - .007, .030), .0082 - k * .0005, .0072 - k * .0005, PELE)
		for k in 4: var y := .010 - k * .017; _osso(st, Vector3(.056, y, .024), Vector3(.072, -.020 + (y + .015) * .5, .088), .0125, .0165, PELE)
		_osso(st, Vector3(.072, -.020, .090), Vector3(.098, -.060, .150), .0235, .0250, PELE); _osso(st, Vector3(.094, -.054, .140), Vector3(.170, -.190, .330), .0330, .0430, MANGA), _cor, self).reparent(mao_c, false)
	# mao direita a volta do copo: dedos por tras, polegar do lado de quem bebe; a origem e o eixo do copo
	mao_g = _no(self); mao_g.visible = false; _malha(func(st):
		for k in 4:
			var y := .029 - k * .0190; var f := .0004 * k; var z := [Vector3(.052, y - .002, .010), Vector3(.036, y, -.025), Vector3(.004, y + .001, -.0355), Vector3(-.022, y + .001, -.0265)]
			_osso(st, z[0], z[1], .0098 - f, .0092 - f, PELE); _osso(st, z[1], z[2], .0092 - f, .0085 - f, PELE); _osso(st, z[2], z[3], .0085 - f, .0072 - f, PELE); _osso(st, z[0], Vector3(.082, -.020 + (y + .001) * .55, .070), .0125, .0170, PELE)
		_osso(st, Vector3(.070, -.006, .062), Vector3(.040, .012, .044), .0150, .0110, PELE); _osso(st, Vector3(.040, .012, .044), Vector3(.012, .022, .0365), .0108, .0095, PELE); _osso(st, Vector3(.012, .022, .0365), Vector3(-.012, .027, .0320), .0095, .0078, PELE)
		_osso(st, Vector3(.082, -.020, .072), Vector3(.108, -.058, .136), .0240, .0250, PELE); _osso(st, Vector3(.104, -.052, .126), Vector3(.180, -.185, .320), .0330, .0430, MANGA), _cor, self).reparent(mao_g, false)
	isqueiro = _no(mao_c); _malha(func(st): w._prim(st, w._cil(.0075, .0075, .062, 14), Transform3D(Basis(), Vector3(0, -.026, .002)), Color(.62, .10, .08)); w._prim(st, w._cil(.0068, .0068, .012, 14), Transform3D(Basis(), Vector3(0, .011, .002)), Color(.70, .70, .72)), _louca, isqueiro)
	var ch := _malha(func(st): _osso(st, Vector3(0, .004, 0), Vector3(0, .019, 0), .0036, .0009, Color.WHITE), StandardMaterial3D.new(), isqueiro); ch.name = "chama"; ch.position = Vector3(0, .016, .002); var cm: StandardMaterial3D = ch.mesh.surface_get_material(0); cm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; cm.albedo_color = Color(2.4, 1.35, .45)
	# mao esquerda, com a palma para a cara: cigarro entre o indicador e o medio; a origem e o filtro e o cigarro aponta para a frente
	mao_f = _no(self); _malha(func(st):
		for k in 2: var s: float = [-1.0, 1.0][k]; var top: float = [.016, .022][k]; _osso(st, Vector3(s * .013, -.062, 0), Vector3(s * .0125, -.022, -.008), .0095, .0085, PELE); _osso(st, Vector3(s * .0125, -.022, -.008), Vector3(s * .0110, top, -.002), .0085, .0068, PELE)
		for k in 2: var x: float = .033 + k * .018; _osso(st, Vector3(x, -.066 - k * .006, 0), Vector3(x, -.036 - k * .008, .010), .0092 - k * .001, .0085 - k * .001, PELE); _osso(st, Vector3(x, -.036 - k * .008, .010), Vector3(x - .003, -.060 - k * .006, .030), .0085 - k * .001, .0072 - k * .001, PELE)
		for k in 4: var x: float = -.013 + k * .0205; _osso(st, Vector3(x, -.064 - .002 * k * k * .4, 0), Vector3(.004 + k * .010, -.140, .004), .0125, .0165, PELE)
		_osso(st, Vector3(-.010, -.122, .008), Vector3(-.034, -.088, .020), .0140, .0110, PELE); _osso(st, Vector3(-.034, -.088, .020), Vector3(-.026, -.056, .022), .0105, .0080, PELE)
		_osso(st, Vector3(.018, -.142, .004), Vector3(.016, -.215, .010), .0245, .0260, PELE); _osso(st, Vector3(.016, -.200, .010), Vector3(.004, -.460, .040), .0350, .0460, MANGA), _cor, self).reparent(mao_f, false)
	var deitado := Basis(Vector3.RIGHT, PI / 2); _malha(func(st): w._prim(st, w._cil(.0040, .0040, .026, 14), Transform3D(deitado, Vector3(0, 0, -.007)), Color(.80, .52, .26)), _cor, mao_f)
	papel = _malha(func(st): w._prim(st, w._cil(.0039, .0039, 1, 14), Transform3D(), Color(.94, .93, .90)), _cor, mao_f); papel.basis = deitado; brasa = _malha(func(st): w._prim(st, w._cil(.0038, .0032, .005, 14), Transform3D(deitado, Vector3.ZERO), Color.WHITE), _brasa_m, mao_f); _papel(1)
	_chicara(0); vazios.cafe = servico.duplicate(); add_child(vazios.cafe); vazios.cafe.get_child(2).get_child(1).visible = false; vazios.cafe.visible = false      # a chavena sem cafe
	fino = Fino.new(); mesa.add_child(fino); fino.fazer(self); vazios.fino = Fino.new(); add_child(vazios.fino); vazios.fino.fazer(self); vazios.fino.encher(0); vazios.fino.visible = false
	fio = _fumo(80, 2.4, .060, Vector2(.13, .16), 3, .055); sopro = _fumo(64, 2.4, .34, Vector2(.5, .8), 9, .22); sopro.process_material.direction = Vector3.FORWARD; sopro.process_material.damping_min = .35; sopro.process_material.damping_max = .55; vapor = _fumo(20, 1.6, .06, Vector2(.03, .05), 8, .05); vapor.reparent(chavena, false); vapor.position = Vector3(0, .05, 0)
	luz = OmniLight3D.new(); luz.light_color = Color(1, .80, .56); luz.omni_range = 7; luz.light_specular = .3; luz.position = g(meio.x, meio.y, 2.4); luz.visible = false; add_child(luz); mao_c.visible = false; mao_f.visible = false
	for n in ["passo_0", "passo_1", "passo_2", "passo_3", "pousa", "pega", "gole", "isqueiro", "puxa", "sopra", "senta", "copo", "golada"]: var a := AudioStreamPlayer.new(); a.stream = load("res://sons/cafe_%s.wav" % n); a.bus = "Rua"; add_child(a); _sons[n] = a
	var ch_s: AudioStreamPlayer = _sons.passo_1.duplicate(); add_child(ch_s); _sons.chinelo = ch_s; _contrata()
## um empregado por cafe, cada um preparado com o referencial do seu
func _contrata() -> void:
	var era := qual
	for i in sitios.size():
		_usar(i); var s: Senhora = Senhora.new() if nome == "Jardim Bar" else Empregado.new().veste(nome); add_child(s); s.preparar(self); s.pousou.connect(_servido); s.entrou.connect(_la_dentro); gente.append(s)
	qual = -1; _usar(era)
## um exemplar de cada material, para aquecer.gd
func amostras() -> Array:
	if not existe: return []
	var q := QuadMesh.new(); q.material = _fumo_m; var jb: Array = gente.filter(func(s): return s.fitas != null); var pn := ArrayMesh.new(); pn.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, gente[0]._n.tronco.mesh.surface_get_arrays(0)); pn.surface_set_material(0, _cor); return [pn] + jb.map(func(s): return s.fitas.mesh) + [fino.cerveja.mesh, fino.copo.get_child(1).mesh, papel.mesh, brasa.mesh, isqueiro.get_node("chama").mesh, isqueiro.get_child(0).mesh, q]
