class_name Agente extends Node3D
## O agente da operacao stop, em cuecas as bolinhas, e o distintivo de onde salta um palhaco gigante. Personagem inventada; modelo em tools/build_agente.py.
const CINTURA := 1.0; const ANCA := Vector3(.092, .92, 0); const COXA := .42; const OMBRO := Vector3(.212, 1.455, .008); const L1 := .285; const L2 := .285
var e: Esplanada; var _n := {}; var distintivo: Node3D; var palhaco: Node3D; var papel: MeshInstance3D
var ang := 0.0; var gesto := ""; var t := 0.0; var mao := Vector3.ZERO; var _fase := 0.0; var _anda := 0.0; var _k := {distintivo = 0.0, papel = 0.0, le = 0.0, pala = 0.0}

func preparar(esplanada: Esplanada) -> void:
	e = esplanada; visible = false; var cena: Node = load("res://pessoas/agente.glb").instantiate()
	for k in ["tronco", "cuecas", "cabeca", "braco", "braco", "antebraco", "antebraco", "coxa", "coxa", "canela", "canela"]:
		var mi := MeshInstance3D.new(); mi.mesh = cena.find_child(k, true, false).mesh; mi.material_override = e._cor; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; add_child(mi); _n[k + ("2" if _n.has(k) else "")] = mi
	cena.free(); _fazer_distintivo()
	papel = e._malha(func(st):
		e.p.mundo._prim(st, e.p.mundo._cx(Vector3(.105, .003, .074)), Transform3D(), Color(.90, .84, .78)); e.p.mundo._prim(st, e.p.mundo._cx(Vector3(.030, .004, .038)), Transform3D(Basis(), Vector3(-.030, .001, 0)), Color(.35, .45, .60)), e._cor, self); papel.visible = false
	var l := Label3D.new(); l.text = "GNR"; l.font_size = 64; l.pixel_size = .0016; l.modulate = Color(.95, .95, .92); l.outline_size = 0; l.position = Vector3(0, .36, .150); _n.tronco.add_child(l)
static func malha_dedo() -> Mesh: var c: Node = load("res://pessoas/agente.glb").instantiate(); var m: Mesh = c.find_child("dedo", true, false).mesh; c.free(); return m
func malha_braco() -> Mesh: return _n.braco.mesh
## carteira preta com a chapa dourada e, numa mola, a cabeca do palhaco
func _fazer_distintivo() -> void:
	distintivo = Node3D.new(); add_child(distintivo); distintivo.visible = false; var w: Mundo = e.p.mundo; var ouro := Color(.90, .66, .16)
	var bola := func(st: SurfaceTool, c: Vector3, r: Vector3, cor: Color): var m := SphereMesh.new(); m.radius = 1; m.height = 2; m.radial_segments = 28; m.rings = 16; w._prim(st, m, Transform3D(Basis.from_scale(r), c), cor)
	e._malha(func(st):
		w._prim(st, w._cx(Vector3(.24, .30, .022)), Transform3D(), Color(.03, .03, .035))
		for k in 3: w._prim(st, w._cx(Vector3(.125, .125, .012)), Transform3D(Basis(Vector3.BACK, k * PI / 6), Vector3(0, 0, -.015)), ouro)
		w._prim(st, w._cil(.042, .042, .010, 28), Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(0, 0, -.024)), Color(.10, .22, .45)), e._louca, distintivo)
	palhaco = Node3D.new(); distintivo.add_child(palhaco); palhaco.position = Vector3(0, .14, 0); var az := Color(.10, .35, .80); var vm := Color(.85, .05, .05); var lj := Color(.95, .38, .04)
	e._malha(func(st):
		for i in 44: var a := i * TAU / 11; var b := (i + 1) * TAU / 11; e._osso(st, Vector3(cos(a) * .045, i * .0060, sin(a) * .045), Vector3(cos(b) * .045, (i + 1) * .0060, sin(b) * .045), .0055, .0055, Color(.70, .70, .72))      # mola
		for i in 14: var a := i * TAU / 14; bola.call(st, Vector3(cos(a) * .115, .275, sin(a) * .115), Vector3(.045, .028, .045), [vm, Color(.95, .80, .10), az][i % 3])      # folho
		bola.call(st, Vector3(0, .465, 0), Vector3(.185, .205, .175), Color(.95, .92, .88)); bola.call(st, Vector3(0, .455, -.185), Vector3(.052, .052, .050), vm)
		for s in [-1.0, 1.0]:
			bola.call(st, Vector3(s * .070, .525, -.142), Vector3(.040, .058, .026), az); bola.call(st, Vector3(s * .068, .520, -.160), Vector3(.026, .036, .018), Color(.98, .98, .98)); bola.call(st, Vector3(s * .062, .512, -.175), Vector3(.012, .017, .008), Color(.02, .02, .02)); bola.call(st, Vector3(s * .112, .425, -.135), Vector3(.036, .034, .020), Color(.95, .45, .45))
			for q in [[.185, .50, .02, .080], [.215, .43, .03, .070], [.175, .58, .03, .072], [.17, .47, .10, .075]]: bola.call(st, Vector3(s * q[0], q[1], q[2]), Vector3.ONE * q[3], lj)
		for i in 10: var a := PI + .30 + i * .254; var b := a + .254; e._osso(st, Vector3(cos(a) * .098, .432 + sin(a) * .070, -.158 - .010 * absf(sin(a))), Vector3(cos(b) * .098, .432 + sin(b) * .070, -.158 - .010 * absf(sin(b))), .015, .015, vm)      # sorriso
		w._prim(st, w._cil(.085, .004, .19, 28), Transform3D(Basis(Vector3.BACK, .22), Vector3(-.045, .735, 0)), Color(.95, .80, .10)); bola.call(st, Vector3(-.068, .832, 0), Vector3.ONE * .034, vm), e._louca, distintivo).reparent(palhaco, false)
	var l := Label3D.new(); l.text = "GNR"; l.font_size = 48; l.pixel_size = .0011; l.modulate = Color.WHITE; l.outline_size = 0; l.position = Vector3(0, 0, -.031); l.rotation.y = PI; distintivo.add_child(l)

## anda em direcao a um ponto; devolve verdadeiro quando chega
func anda(alvo: Vector3, dt: float, vel := 1.35) -> bool:
	var d := alvo - global_position; d.y = 0
	if d.length() < .06: _anda = lerpf(_anda, 0, 1 - exp(-dt * 8)); return true
	ang = lerp_angle(ang, atan2(-d.x, -d.z), 1 - exp(-dt * 7)); var q := global_position + d.limit_length(vel * dt); q.y = global_position.y; q.y = e.solo(q); global_position = q; _anda = lerpf(_anda, 1, 1 - exp(-dt * 6)); var f0 := int(_fase / PI); _fase += dt * vel * 4.4
	if int(_fase / PI) != f0: e.toca_longe(q)
	return false
func vira(alvo: Vector3, dt: float) -> void: var d := alvo - global_position; ang = lerp_angle(ang, atan2(-d.x, -d.z), 1 - exp(-dt * 6)); _anda = lerpf(_anda, 0, 1 - exp(-dt * 8))
func faz(g: String) -> void: gesto = g; t = 0
## 'mao': onde entrega e recebe os documentos, no mundo
func passo(dt: float) -> void:
	t += dt; var alvo := {distintivo = float(gesto == "distintivo"), papel = float(gesto in ["recebe", "devolve"]), le = float(gesto == "le"), pala = float(gesto == "pala")}
	for k in _k: _k[k] = move_toward(_k[k], alvo[k], dt * 2.6)
	var s := sin(_fase); basis = Basis(Vector3.UP, ang); var y := .012 * absf(cos(_fase)) * _anda; var tr := Transform3D(Basis(Vector3.RIGHT, -.02) * Basis(Vector3.UP, s * .06 * _anda), Vector3(0, CINTURA + y, 0)); _n.tronco.transform = tr; _n.cuecas.transform = Transform3D(Basis(Vector3.UP, -s * .07 * _anda), Vector3(0, CINTURA + y, 0))
	_n.cabeca.transform = Transform3D(tr.basis * Basis(Vector3.RIGHT, -.42 * smoothstep(0, 1, _k.le) - .10 * smoothstep(0, 1, _k.papel)), tr * Vector3(0, .55, -.004))
	for i in 2:
		var sg: float = [1.0, -1.0][i]; var a := s * sg * .46 * _anda; var dobra := maxf(0, -cos(_fase) * sg) * .75 * _anda + .04; var o := Vector3(ANCA.x * sg, ANCA.y + y, 0); var b1 := Basis(Vector3.RIGHT, a); _n[["coxa", "coxa2"][i]].transform = Transform3D(b1, o); _n[["canela", "canela2"][i]].transform = Transform3D(Basis(Vector3.RIGHT, a - dobra), o + b1 * Vector3(0, -COXA, 0))
	var inv := global_transform.affine_inverse(); var d := tr * Vector3(.255, -.03, -.02 - s * .20 * _anda); var g := tr * Vector3(-.255, -.03, -.02 + s * .20 * _anda); var kd := smoothstep(0, 1, _k.distintivo)
	var peito := tr * Vector3(0, .24, -.40); distintivo.visible = _k.distintivo > .05; distintivo.position = tr * Vector3(.10, .02, -.12).lerp(Vector3(0, .24, -.40), kd); distintivo.scale = Vector3.ONE * maxf(.05, kd)
	var m := clampf(t - .9, 0, 9) if gesto == "distintivo" else 9.0; var salta := 0.0 if m <= 0 else 1 - exp(-m * 3.2) * cos(m * 17); palhaco.visible = salta > .02; palhaco.scale = Vector3(minf(1, .55 + salta * .45), maxf(.02, salta), minf(1, .55 + salta * .45)); palhaco.rotation.z = sin(m * 9) * .30 * exp(-m * .9)
	d = d.lerp(peito + Vector3(.135, -.05, .03), kd); g = g.lerp(peito + Vector3(-.135, -.05, .03), kd); d = d.lerp(inv * mao, smoothstep(0, 1, _k.papel)); var ler := tr * Vector3(.07, .34, -.27); d = d.lerp(ler + Vector3(.03, -.03, .02), smoothstep(0, 1, _k.le)); d = d.lerp(tr * Vector3(.10, .70, -.08), smoothstep(0, 1, _k.pala))
	_membro(_n.braco, _n.antebraco, tr * (OMBRO - Vector3(0, CINTURA, 0)), d, Vector3(.7, -.6, .4)); _membro(_n.braco2, _n.antebraco2, tr * (OMBRO * Vector3(-1, 1, 1) - Vector3(0, CINTURA, 0)), g, Vector3(-.7, -.6, .4))
	papel.position = d + Vector3(-.02, .02, -.05); papel.rotation = Vector3(lerpf(-.2, 1.0, _k.le), 0, 0)
func _membro(b: Node3D, a: Node3D, o: Vector3, m: Vector3, para: Vector3) -> void:
	var d := m - o; var L := clampf(d.length(), .08, L1 + L2 - .004); d = d.normalized(); var x := L / 2; var lado := (para - d * para.dot(d)).normalized(); var c := o + d * x + lado * sqrt(maxf(L1 * L1 - x * x, 0)); b.transform = Transform3D(Senhora._ao_longo(c - o, para), o); a.transform = Transform3D(Senhora._ao_longo(o + d * L - c, Vector3.UP), c)
