class_name Senhora extends Node3D
## A senhora do Jardim Bar: sai pela cortina de fitas com a bandeja, leva o cafe ou o fino a mesa, recolhe os vazios e volta para dentro. Personagem inventada; modelo em tools/build_senhora.py.
## Anda por pontos (u, o) da esplanada, por onde ha espaco entre as cadeiras. Pecas rigidas: as pernas balancam e os bracos seguem as maos.
signal pousou; signal entrou
const PORTA := 19.4; const PASSO_L := 17.65; const VEL := .82; const T_SERVE := 3.0; const T_POUSA := 1.45
const CINTURA := .92; const OMBRO := Vector3(.212, .355, .012); const BRACO := .255; const ANTE := .285
const FALAS := {cafe = ["Ora aqui está o cafezinho!", "Cuidado, que está quente!", "Aqui tem. Mais alguma coisinha?", "Um expresso, bem tirado!"], fino = ["Ora cá está o fininho!", "Bem fresquinho, como se quer!", "Aqui tem. À sua saúde!", "Um fino à maneira!"]}
const PEGAS := {cafe = Vector3(.045, .022, .060), fino = Vector3(.052, .072, .046)}; const T_VAZIO := 1.5      # onde a mao pega; tempo a mais para recolher o vazio
var e: Esplanada; var estado := ""      # "", vem, serve, volta
var rota: Array[Vector2] = []; var ip := 0; var aqui := Vector2(PORTA, -.8); var ang := 0.0; var t := 0.0; var mesa_pos := Vector3.ZERO; var fala := ""; var tipo := "cafe"; var peca: Node3D; var vazio: Node3D; var _tem_v := false; var _de_v := Transform3D()
var _anda := 0.0; var _fase := 0.0; var _espera := 0.0; var _deu := false; var _n := {}; var bandeja: Node3D
## medidas e falas de quem serve; Empregado (empregado.gd) troca-as pelas da Graca e do Fernando
var modelo := "senhora"; var casa := Vector2(PORTA, -.8); var cint := CINTURA; var omb := OMBRO; var br1 := BRACO; var br2 := ANTE; var pesc_y := .48; var anca := Vector2(.098, .80); var vel := VEL; var curva := .74; var passada := 5.76; var falas: Dictionary = FALAS; var ang_s := 0.0; var prato := Color(.20, .11, .07)
var porta: Node3D; var fitas: MultiMesh; var _tf := 0.0

func preparar(esplanada) -> void:
	e = esplanada; visible = false; var cena: Node = load("res://pessoas/%s.glb" % modelo).instantiate()
	for k in _pecas():
		var mi := MeshInstance3D.new(); mi.mesh = cena.find_child(k, true, false).mesh; mi.material_override = e._cor; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(mi)
		_n[k + ("2" if _n.has(k) else "")] = mi
	cena.free(); bandeja = Node3D.new(); add_child(bandeja)
	e._malha(func(st): e._torno(st, [Vector2(0, .004), Vector2(.150, .004), Vector2(.163, .018), Vector2(.168, .018), Vector2(.155, 0), Vector2(0, 0)], prato), e._louca, bandeja)
	_porta()
func _pecas() -> Array: return ["saia", "tronco", "cabeca", "braco", "braco", "antebraco", "antebraco", "perna", "perna"]
func segura() -> void: pass      # um cliente vai a passar na porta (pessoas.gd)
## a porta: vao escuro com caixilho, degrau e fitas de plastico, encostada a parede por baixo do letreiro. Fica fora da esplanada para se ver sempre da rua
func _porta() -> void:
	porta = Node3D.new(); e.p.add_child(porta); porta.global_transform = Transform3D(Basis(e.eu, Vector3.UP, e.en), e.g(PORTA, .035, .02)); var w: Mundo = e.p.mundo
	var cx := func(st, tam: Vector3, o: Vector3, c: Color): w._prim(st, w._cx(tam), Transform3D(Basis(), o), c)
	var mi: MeshInstance3D = e._malha(func(st):
		cx.call(st, Vector3(.98, 2.10, .02), Vector3(0, 1.05, .012), Color(.045, .035, .03)); cx.call(st, Vector3(1.16, .09, .10), Vector3(0, 2.14, .05), Color(.30, .19, .12)); cx.call(st, Vector3(1.0, .035, .16), Vector3(0, .012, .08), Color(.46, .44, .40))
		for s in [-1.0, 1.0]: cx.call(st, Vector3(.09, 2.14, .10), Vector3(s * .535, 1.07, .05), Color(.30, .19, .12)), e._cor, porta)
	mi.visibility_range_end = 160; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); w._prim(st, w._cx(Vector3(.052, 1.96, .004)), Transform3D(Basis(), Vector3(0, -.98, 0)), Color.WHITE); var m := st.commit(); var mat: StandardMaterial3D = e._louca.duplicate(); mat.roughness = .45; m.surface_set_material(0, mat)
	fitas = MultiMesh.new(); fitas.transform_format = MultiMesh.TRANSFORM_3D; fitas.use_colors = true; fitas.mesh = m; fitas.instance_count = 17
	for i in 17: fitas.set_instance_color(i, [Color(.62, .10, .09), Color(.86, .82, .72), Color(.10, .32, .22)][i % 3])
	var mm := MultiMeshInstance3D.new(); mm.multimesh = fitas; mm.visibility_range_end = 90; mm.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; porta.add_child(mm); _fitas(0)
func _fitas(dt: float) -> void:
	_tf += dt; var dentro := 1.0 - clampf(absf(aqui.y - .06) / .55, 0, 1) if visible else 0.0; var lado := signf(aqui.y - .06)
	for i in 17:
		var x := -.448 + i * .056; var perto := clampf(1.25 - absf(x) / .36, 0, 1); var a := .015 * sin(_tf * 1.3 + i * .9) + dentro * perto * .30 * (lado if lado != 0 else 1.0); var b := dentro * perto * signf(x + .001) * .16
		fitas.set_instance_transform(i, Transform3D(Basis(Vector3.BACK, b) * Basis(Vector3.RIGHT, -maxf(a, .004) if a >= -.02 else -.004), Vector3(x, 2.09, .065 + .012 * (i % 2))))

# ------------------------------------------------------------------ caminho
static func caminho(u: float, o: float) -> Array[Vector2]:
	var r: Array[Vector2] = [Vector2(PORTA, .85)]
	if o < 3: r.append_array([Vector2(u, .85), Vector2(u, o - .66)])
	else: r.append_array([Vector2(PASSO_L, .85), Vector2(PASSO_L, 3.2), Vector2(u, 3.2), Vector2(u, o - .66)])
	return r
## leva o cafe a mesa com o centro em (u, o); 'onde' e o sitio do pires no mapa
func traz(u: float, o: float, onde: Vector3, k: String, coisa: Node3D, velho: Node3D) -> bool:
	mesa_pos = onde; tipo = k; peca = coisa; vazio = velho; _tem_v = false
	if velho: _de_v = velho.global_transform
	rota = _caminho_ate(u, o, e.local(onde)); if rota.is_empty(): estado = ""; visible = false; return false
	ip = 0; aqui = casa; ang = 0; estado = "vem"; t = 0; _deu = false; fala = ""; _espera = 0; visible = true; _pose(0); return true
func _caminho_ate(u: float, o: float, _onde: Vector2) -> Array[Vector2]: return caminho(u, o)
func desiste() -> void: if estado == "vem" or estado == "serve" and not _deu: _volta()
## este vazio ja vai na bandeja?
func leva(v: Node3D) -> bool: return estado != "" and _tem_v and vazio == v
func some() -> void:
	if _tem_v: vazio.visible = false; _tem_v = false
	estado = ""; visible = false; aqui = casa; fala = ""; _fitas(0)
func _volta() -> void:
	var v: Array[Vector2] = []
	for i in range(mini(ip, rota.size()) - 1, -1, -1): v.append(rota[i])
	v.append(casa); rota = v; ip = 0; estado = "volta"; t = 0
func passo(dt: float) -> void:
	_fitas(dt)
	if estado == "": return
	t += dt; var quer := 0.0
	if estado == "serve":
		ang = lerp_angle(ang, ang_s, 1 - exp(-dt * 6)); var tt := t - _atraso()
		if tt > .5 and fala == "": fala = falas[tipo].pick_random(); e.p.dizer("“%s”" % fala)
		if vazio and t >= .80: _tem_v = true
		if tt >= T_POUSA and not _deu: _deu = true; pousou.emit()
		if tt >= T_SERVE: _volta()
	else:
		var d := rota[ip] - aqui; quer = float(_pode_andar(dt, d))
		if e.estado == "pe" and _espera < 4 and e.local(e.pos).distance_to(aqui + d.limit_length(.5)) < .62: quer = 0; _espera += dt      # espera que saiam da frente
		var alvo := atan2(d.x, d.y); ang = rotate_toward(ang, alvo, dt * 3.2); var vira := absf(angle_difference(ang, alvo)); var v := vel * quer * clampf(1.25 - vira, .0, 1)
		aqui += d.limit_length(v * dt); quer = v / vel
		if d.length() < .03:
			ip += 1
			if ip >= rota.size():
				if estado == "vem": estado = "serve"; t = 0
				else: some(); entrou.emit(); return
	_anda = lerpf(_anda, quer, 1 - exp(-dt * 7)); var f0 := int(_fase / PI); _fase += dt * vel * _anda * passada
	if int(_fase / PI) != f0 and _anda > .3: e.toca_longe(global_position)
	_pose(dt)

func _pode_andar(_dt: float, _d: Vector2) -> bool: return true
func _altura(_dt: float) -> float: return .02 if aqui.y > -2 else -e.chao
func _atraso() -> float: return T_VAZIO if vazio else 0.0

# ------------------------------------------------------------------ corpo
## mundo: u para +x local e o para a frente dela (-z) quando ang = 0
func _pose(dt: float) -> void:
	var ff: Vector3 = (e.en * cos(ang) + e.eu * sin(ang)).normalized(); var h := _altura(dt); var s := sin(_fase); global_transform = Transform3D(Basis(Vector3.UP.cross(-ff), Vector3.UP, -ff), e.g(aqui.x, aqui.y, h + .010 * absf(cos(_fase)) * _anda) + ff.cross(Vector3.UP) * s * .022 * _anda)
	var at := _atraso(); var tt := t - at; var baixa := smoothstep(.35, 1.2 if at == 0 else .85, t) - smoothstep(1.6, 2.5, tt) if estado == "serve" else 0.0; var roda := Basis(Vector3.BACK, s * .055 * _anda)
	_n.saia.basis = Basis(Vector3.BACK, -s * .030 * _anda) * Basis(Vector3.UP, s * .06 * _anda); _n.saia.position.z = .05 * baixa
	var tr := Transform3D(roda * Basis(Vector3.RIGHT, -curva * baixa - .03), Vector3(0, cint, .05 * baixa)); _n.tronco.transform = tr
	var olhar := Basis(Vector3.RIGHT, .50 * baixa - .10 * (1 - baixa)); var pesc := tr * Vector3(0, pesc_y, -.010); var eu_v: Vector3 = global_transform.affine_inverse() * e.p.cam.global_position - pesc; var gira := 0.0
	if estado == "serve": gira = clampf(atan2(-eu_v.x, -eu_v.z), -.9, .9) * (smoothstep(.2, .7, tt) * .35 + smoothstep(1.5, 2.0, tt) * .65)
	_n.cabeca.transform = Transform3D(tr.basis * Basis(Vector3.UP, gira) * olhar, pesc)
	_pernas(s, baixa)
	# bandeja: a frente com as duas maos; ao servir passa para a esquerda
	var bf := tr * Vector3(0, .085, -.385); var bl := tr * Vector3(-.36, .20, -.16); bandeja.position = bf.lerp(bl, smoothstep(.0, .5, t) - smoothstep(2.4, 3.0, tt) if estado == "serve" else 0.0); var mao_e := bandeja.position + Vector3(-.135, -.012, .055); var mao_d := bandeja.position + Vector3(.135, -.012, .055)
	if estado in ["vem", "serve"] and not _deu:
		var no_t := bandeja.global_transform * Vector3(-.055 if vazio else 0.0, .006, 0); var k := smoothstep(.45, T_POUSA, tt) if estado == "serve" else 0.0; peca.global_transform = Transform3D(e.mesa.global_basis, no_t.lerp(mesa_pos, k) + Vector3.UP * .10 * sin(PI * k))
		if peca is Fino: peca.passo(dt)
	if _tem_v: var k := smoothstep(.80, 1.42, t) if estado == "serve" else 1.0; vazio.global_transform = Transform3D(_de_v.basis, _de_v.origin.lerp(bandeja.global_transform * Vector3(.085, .006, .02), k) + Vector3.UP * .11 * sin(PI * k)); if vazio is Fino: vazio.passo(dt)
	if estado == "serve":
		var inv := global_transform.affine_inverse(); var pg: Vector3 = PEGAS[tipo]
		if vazio: mao_d = mao_d.lerp(inv * vazio.global_position + pg, smoothstep(.30, .72, t) * (1.0 - smoothstep(1.42, 1.62, t)))
		mao_d = mao_d.lerp(inv * peca.global_position + pg, smoothstep(.10, .45, tt) * (1.0 - smoothstep(T_POUSA + .05, 2.3, tt)))
		if tt > .5 and tt < 2.4: mao_d = mao_d.lerp(tr * Vector3(.27, -.05, -.20), smoothstep(T_POUSA + .05, 2.0, tt) * (1 - smoothstep(2.1, 2.4, tt)))
	_membro(_n.braco, _n.antebraco, tr * omb, mao_d, Vector3(.75, -.55, .45)); _membro(_n.braco2, _n.antebraco2, tr * (omb * Vector3(-1, 1, 1)), mao_e, Vector3(-.75, -.55, .45))
func _pernas(s: float, _baixa: float) -> void:
	for k in 2: var sg: float = [1.0, -1.0][k]; var pe: MeshInstance3D = _n[["perna", "perna2"][k]]; pe.position = Vector3(anca.x * sg, anca.y + .02 * maxf(0, cos(_fase) * sg) * _anda, 0); pe.basis = Basis(Vector3.RIGHT, s * sg * .30 * _anda)
## poe o cotovelo onde calha, para a mao chegar ao sitio
func _membro(b: Node3D, a: Node3D, o: Vector3, m: Vector3, para: Vector3) -> void:
	var d := m - o; var L := clampf(d.length(), .08, br1 + br2 - .004); d = d.normalized(); var x := (br1 * br1 - br2 * br2 + L * L) / (2 * L); var lado := (para - d * para.dot(d)).normalized(); var c := o + d * x + lado * sqrt(maxf(br1 * br1 - x * x, 0)); b.transform = Transform3D(_ao_longo(c - o, para), o); a.transform = Transform3D(_ao_longo(o + d * L - c, Vector3.UP), c)
static func _ao_longo(d: Vector3, cima: Vector3) -> Basis: var y := -d.normalized(); var z := (cima - y * cima.dot(y)).normalized(); return Basis(y.cross(z), y, z)
