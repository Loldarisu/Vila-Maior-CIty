class_name Carro extends RigidBody3D
## Fisica do automovel: suspensao por raio, pneus com deflexao + formula magica combinada, motor/embraiagem/caixa, ajudas.
## Todos os numeros vem de dados.json, para permitir novos veiculos sem tocar no codigo.

class Roda:
	var ponto := Vector3.ZERO; var frente := false; var esq := false
	var vis_dir := 0.0; var vis := 0.0; var vis_ant := 0.0; var ang_ant := 0.0; var dir_ant := 0.0      # o que se ve: curso, rotacao e viragem no passo atual e no anterior
	var w := 0.0; var ang := 0.0; var puxa := false; var comp := 0.0; var comp_ant := 0.0; var fz := 0.0; var u := Vector2.ZERO; var dir := 0.0
	var lomba := 0.0; var toca := false; var sup := 1; var desliza := 0.0; var fx := 0.0; var fy := 0.0; var kappa := 0.0; var fw := Vector3.ZERO; var ld := Vector3.ZERO; var vx := 0.0; var vy := 0.0; var mufz := 0.0; var sy := 0.0; var res := 0.0; var somax := 0.0; var somay := 0.0; var motriz := false; var no: Node3D; var trav: Node3D; var contacto := Vector3.ZERO; var nrm := Vector3.UP

const G := 9.81
const SUP := {0: [0.52, .055, .012], 1: [1.0, .012, .0012], 2: [0.80, .017, .005], 3: [0.62, .030, .011], 4: [0.50, .065, .015], 5: [0.50, .070, .020], 6: [0.92, .012, .001]}  # aderencia, rolamento, rugosidade(m)
var d := {}
var mundo: Mundo
var rodas: Array[Roda] = []
var acel := 0.0; var trav := 0.0; var direc := 0.0; var mao := 0.0; var embr := 1.0
var alvo_acel := 0.0; var alvo_trav := 0.0; var alvo_dir := 0.0
var rpm := 800.0; var we := 84.0; var mudanca := 1; var t_muda := 0.0; var auto := true; var carga := 0.0
var abs_on := true; var tc_on := true; var esc_on := true
var folga_t := 0.0          # 0..1: quanto a traseira esta solta neste instante (acelerador, travao, levantar o pe, trocar de lado)
var _lev := 0.0; var _troca := 0.0; var _ac_l := 0.0; var _lado := 0.0
var solto := true           # conducao desportiva: as ajudas deixam escorregar e amparam o drift em vez de o cortar
var beta := 0.0             # angulo de deriva: entre o nariz e o sentido em que o carro anda (positivo = foge para a direita)
var pre := [0.0, 0.0]       # pre-carga das molas: mantem a altura do carro com molas mais macias
var turbo := 0.0; var dirc := 0.0; var calor := 0.0      # calor dos travoes, 0 a 1
var zonas := [0.0, 0.0, 0.0, 0.0]      # danos a frente, atras, a esquerda e a direita
signal embateu(ponto: Vector3, normal: Vector3, forca: float)
var abs_act := false; var tc_act := false; var esc_act := false
const GASTA := 3.4      # o deposito esvazia 3,4 vezes mais depressa do que no carro verdadeiro, para as bombas fazerem falta (cerca de 70 km); o consumo mostrado e o verdadeiro
var vel := 0.0; var comb := 0.0; var gasto := 0.0; var dist := 0.0; var dano := 0.0; var consumo_inst := 0.0
var luz := 0; var pisca := 0; var fase := 0.0; var buzina := false; var motor_ligado := true; var acel_g := Vector3.ZERO; var v_ant := Vector3.ZERO
var mats := {}; var interior: Node3D; var volante: Node3D; var farois: Array[SpotLight3D] = []
var ult_impacto := 0.0; var sonda: ReflectionProbe; var mota: Mota      # so existe na mota, que tem fisica e desenho proprios (mota.gd e mota_fisica.gd)
var _re := false

## carrocaria com os cantos redondos, como nos carros a serio: com uma caixa de arestas vivas bastava tocar 3 cm na esquina de um muro para o carro ficar preso.
## As pontas tambem sobem um pouco por baixo, para nao raspar em rampas nem em passeios
static func boleada(t: Vector3) -> ConvexPolygonShape3D:
	var q := PackedVector3Array(); var x := t.x * .5; var y := t.y * .5; var z := t.z * .5
	for sx in [-1.0, 1.0]: for sz in [-1.0, 1.0]: for k in [[x, z - .62, 0.0], [x - .07, z - .30, .01], [x - .22, z - .09, .03], [x - .48, z, .04]]:
		q.append(Vector3(k[0] * sx, -y + k[2], k[1] * sz)); q.append(Vector3(k[0] * sx, y, k[1] * sz))
	var f := ConvexPolygonShape3D.new(); f.points = q; return f

func v3(k: String, pad: Vector3) -> Vector3: return Vector3(d[k][0], d[k][1], d[k][2]) if d.has(k) else pad
func preparar(dados: Dictionary, m: Mundo) -> void:
	mundo = m; d = dados; mass = d.massa + 75.0; comb = d.deposito * .75
	# os 5,5 cm mantem o peso a altura do chao com que a conducao foi afinada, antes de os carros assentarem no sitio certo
	center_of_mass_mode = CENTER_OF_MASS_MODE_CUSTOM; var a: float = d.eixos * (1.0 - d.peso_frente); center_of_mass = Vector3(0, d.cg_altura + .055, -d.eixos * .5 + a)
	for i in 2: pre[i] = maxf(0, mass * G * (d.peso_frente if i == 0 else 1.0 - d.peso_frente) * .5 - d.mola[i] * (ASSENTA[i] + d.get("baixa", 0.0)))
	inertia = Vector3(d.inercia[0], d.inercia[1], d.inercia[2]); linear_damp_mode = DAMP_MODE_REPLACE; angular_damp_mode = DAMP_MODE_REPLACE; linear_damp = 0; angular_damp = 0.02; can_sleep = false; continuous_cd = true
	collision_layer = 4; collision_mask = 3; contact_monitor = true; max_contacts_reported = 6; var pm := PhysicsMaterial.new(); pm.friction = .35 if dados.get("mota", false) else .16; pm.bounce = .08; physics_material_override = pm
	for b in d.caixas:
		var cs := CollisionShape3D.new(); cs.position = Vector3(b[0], b[1], b[2]); add_child(cs); var tam := Vector3(b[3], b[4], b[5])
		if d.get("mota", false) or b != d.caixas[0]: var bs := BoxShape3D.new(); bs.size = tam; cs.shape = bs
		else: cs.shape = boleada(tam)
	var cena: Node3D = load(d.modelo).instantiate(); add_child(cena); malha = cena.find_child("exterior", true, false); malha_orig = malha.mesh; interior = cena.find_child("interior", true, false); volante = cena.find_child("volante", true, false)
	_materiais(cena); _matriculas(malha); _asa(); if mats.has("capota"): capota = Capota.new(); add_child(capota); capota.preparar(self)
	var r0: Node3D = cena.find_child("roda", true, false); var t0: Node3D = cena.find_child("travao", true, false)
	for i in 4:
		var r := Roda.new(); r.frente = i < 2; r.esq = i % 2 == 0; r.ponto = Vector3((-1 if r.esq else 1) * d.via * .5, .12 - ASSENTA[0 if r.frente else 1], (-1 if r.frente else 1) * d.eixos * .5); r.no = Node3D.new(); r.no.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; add_child(r.no)
		var g := Node3D.new(); r.no.add_child(g); var c := r0.duplicate(); g.add_child(c); r.trav = Node3D.new(); r.no.add_child(r.trav); r.trav.add_child(t0.duplicate())
		if r.esq: c.rotation.y = PI; r.trav.get_child(0).rotation.y = PI
		r.motriz = d.traccao == "integral" or r.frente == (d.traccao != "tras"); r.no.set_meta("gira", g); rodas.append(r)
	r0.queue_free(); t0.queue_free()
	var fa := v3("farol", Vector3(.62, .68, -2.12)); var ft := v3("farolim", Vector3(.6, .85, 2.15))
	for x in [-fa.x, fa.x]:
		var l := SpotLight3D.new(); l.position = Vector3(x, fa.y, fa.z); l.rotation = Vector3(-.045, -.02 * signf(x), 0); l.spot_range = 75; l.spot_angle = 34; l.spot_angle_attenuation = .55; l.spot_attenuation = .55; l.light_color = Color(.95, .96, 1); l.light_energy = 0; l.shadow_enabled = true; l.light_volumetric_fog_energy = .7; add_child(l); farois.append(l)
	for x in [-ft.x, ft.x]: var l := OmniLight3D.new(); l.position = Vector3(x, ft.y, ft.z); l.omni_range = 5; l.light_color = Color(1, .08, .04); l.light_energy = 0; add_child(l); l.name = "tr%d" % int(x > 0)
	if d.get("mota", false): mota = Mota.new(); add_child(mota); mota.preparar(self, cena)
	elif interior and volante: condutor = Condutor.new(); interior.add_child(condutor); condutor.preparar(self)
	# reflexos na pintura: a sonda capta o que rodeia o carro, uma face por fotograma, e so afeta a camada 2 (o proprio carro)
	for g in find_children("*", "GeometryInstance3D", true, false): g.layers = 2
	sonda = ReflectionProbe.new(); sonda.size = Vector3(6, 4, 7); sonda.position.y = 1.1; sonda.update_mode = ReflectionProbe.UPDATE_ONCE; sonda.max_distance = 90; sonda.cull_mask = 1 | Noite.FIXO; sonda.reflection_mask = 2; sonda.enable_shadows = false; sonda.box_projection = false; sonda.blend_distance = .2; add_child(sonda)
	body_entered.connect(func(_b): ult_impacto = 1.0)

func _materiais(cena: Node) -> void:
	for mi in cena.find_children("*", "MeshInstance3D", true, false):
		for i in mi.mesh.get_surface_count():
			var o: Material = mi.mesh.surface_get_material(i)
			if o == null: continue
			var nm := o.resource_name
			if not mats.has(nm):
				var m: StandardMaterial3D = o.duplicate(); mats[nm] = m; m.cull_mode = BaseMaterial3D.CULL_BACK; m.emission_enabled = nm.begins_with("luz_"); m.emission_energy_multiplier = 0
				if m.emission_enabled: m.emission = {luz_dia = Color(.85, .93, 1), luz_medios = Color(1, .97, .9), luz_travao = Color(1, .02, .01), luz_presenca = Color(1, .015, .01), luz_marcha_atras = Color.WHITE}.get(nm, Color(1, .4, .02))
				if nm.begins_with("pintura"): m.clearcoat_enabled = true; m.clearcoat = 1; m.clearcoat_roughness = .03; m.metallic = .6 if not d.get("pintura_lisa", false) else .04; m.roughness = .34      # as outras cores de uma pintura unica (pintura_laranja...) ficam como vem no modelo
				if nm == "pintura": m.albedo_color = Color(d.cor[0], d.cor[1], d.cor[2])
				if nm == "matricula": m.albedo_color = Color(.02, .02, .022); m.roughness = .5
				if nm in ["vidro", "farol", "preto_brilhante"]: m.roughness = .04; m.metallic_specular = .8
				if nm == "jante" and d.has("jante"): m.albedo_color = Color(d.jante[0], d.jante[1], d.jante[2])
			mi.set_surface_override_material(i, mats[nm])

## asa traseira das versoes desportivas: altura, recuo e largura vem dos dados
func _asa() -> void:
	if not d.has("asa"): return
	var y: float = d.asa[0]; var z: float = d.asa[1]; var l: float = d.asa[2]; var m: Material = mats.get("preto_brilhante")
	for q in [[Vector3(0, y, z), Vector3(l, .022, .24), -.12], [Vector3(-l * .5, y, z), Vector3(.012, .13, .28), 0.0], [Vector3(l * .5, y, z), Vector3(.012, .13, .28), 0.0], [Vector3(-l * .3, y - .1, z - .02), Vector3(.02, .2, .1), .2], [Vector3(l * .3, y - .1, z - .02), Vector3(.02, .2, .1), .2]]: var mi := MeshInstance3D.new(); var b := BoxMesh.new(); b.size = q[1]; mi.mesh = b; mi.material_override = m; mi.position = q[0]; mi.rotation.x = q[2]; add_child(mi); asas.append(mi)

## poe uma chapa portuguesa (chapa.gd) por cima das superficies com o material 'matricula', com a inclinacao que elas tem
func _matriculas(malha: MeshInstance3D) -> void:
	for i in malha.mesh.get_surface_count():
		var o := malha.mesh.surface_get_material(i)
		if o == null or o.resource_name != "matricula": continue
		var ar := malha.mesh.surface_get_arrays(i); var a := ar[Mesh.ARRAY_VERTEX] as PackedVector3Array; var ns := ar[Mesh.ARRAY_NORMAL] as PackedVector3Array
		for lado in [-1.0, 1.0]:
			var cx := AABB(); var n := 0; var fora := Vector3.ZERO
			for k in a.size():
				if signf(a[k].z) != lado: continue
				cx = AABB(a[k], Vector3.ZERO) if n == 0 else cx.expand(a[k]); n += 1
				if ns[k].z * lado > .6: fora += ns[k]
			if n == 0: continue
			fora.x = 0; fora = fora.normalized() if fora.length() > .1 else Vector3(0, 0, lado); var c := cx.get_center(); var alem := 0.0
			for q in a: if signf(q.z) == lado: alem = maxf(alem, (q - c).dot(fora))
			var ch := Chapa.nova(c + fora * alem, fora, cx.size.x); add_child(ch); chapas.append(ch)
	por_matricula(d.get("matricula", Garagem.MATRICULA))
var parque := false      # travao de estacionamento: prende as quatro rodas e desembraia ate se arrancar (principal._parque)
var pede_fumo := false      # tecla F carregada, nos carros com fumo_preto
var capota: Capota      # so no S2000
var vazio := false      # quem conduz saiu do carro (pausa no Jardim Bar)
func esvaziar(v: bool) -> void: vazio = v; if condutor: condutor.visible = not v
var condutor: Condutor      # em todos menos na mota, que tem piloto proprio
var chapas: Array[Chapa] = []
func por_matricula(t: String) -> void: for l in chapas: l.escrever(t)

## irregularidades do piso, em metros: no alcatrao, ondas largas e remendos que mal se sentem; em terra, calcada e erva, buracos curtos. O pneu tem largura e nao chega ao fundo
## dos buracos mais curtos, tanto menos quanto mais depressa se vai: por isso a roda trabalha e a carrocaria abana menos do que o chao
func _piso(s: int, x: float, z: float, v: float) -> float:
	var g: float = SUP[s][2]; var salta := 1.0 / (1.0 + v * v / 900.0)
	if s in [1, 6]: return .0045 * sin(x * .71 + z * .33) * sin(z * .83 - x * .27) + .0016 * salta * sin(x * 2.9 + z * 1.7) * sin(z * 3.3 - x * 1.3)
	return g * lerpf(1.0, .75, smoothstep(6, 25, v)) * (sin(x * 2.3 + z * 1.1) * sin(z * 2.9 - x * .6) * .8 + (.9 * sin(x * 5.1 + z * 2.3) * sin(z * 6.7 - x * 1.1) + .35 * sin(x * 13.0) * sin(z * 11.0)) * salta)
## quanto as molas cedem com o carro parado, a frente e atras; a suspensao fica presa essa diferenca acima, para a roda assentar no sitio do modelo
const ASSENTA := [.068, .056]
## aderencia do piso. Fora do asfalto e da calcada, a borracha macia de um carro desportivo pouco ajuda: os pneus de estrada ficam quase todos iguais.
## 'terra' (0 a 1, nos dados do carro) diz quanto os pneus de rali recuperam; tambem se enterram menos e rolam com menos esforco
func agarra(s: int) -> float: return lerpf(SUP[s][0] * pow(d.aderencia, -.7), 1.0, float(d.get("terra", 0.0))) if s in [0, 3, 4, 5] else float(SUP[s][0])
func _rola(s: int) -> float: return SUP[s][1] * (1 - .5 * float(d.get("terra", 0.0)) * float(s in [0, 3, 4, 5]))
## origem: com a pintura especial do modelo (as faixas do Civic); noutra cor o carro fica todo dessa cor
var _faixas := {}
func pintar(c: Color, origem := false) -> void:
	for k in mats:
		if not String(k).begins_with("pintura_"): continue
		if not _faixas.has(k): _faixas[k] = mats[k].albedo_color
		mats[k].albedo_color = _faixas[k] if origem else c
	if mats.has("pintura"): mats.pintura.albedo_color = c      # a mota traz as cores do modelo
	if mats.has("peca_cor"): mats.peca_cor.albedo_color = c
func por_jantes(m: int, c: int) -> void: if mota == null and jantes != Vector2i(m, c): jantes = Vector2i(m, c); Jantes.montar(self, m, c)
var jantes := Vector2i.ZERO      # modelo e cor montados
## pecas da garagem (ver pecas.gd): devolve se mudou alguma coisa
func por_pecas(v: Array) -> bool:
	if v == pecas or mota: return false
	pecas = v.duplicate(); Pecas.montar(self, pecas); return true
func vestir_exterior() -> void:      # depois de trocar a malha, os materiais do carro voltam a cada superficie
	for i in malha.mesh.get_surface_count(): var o := malha.mesh.surface_get_material(i); if o: malha.set_surface_override_material(i, mats[o.resource_name])
var pecas: Array = []; var malha: MeshInstance3D; var malha_orig: Mesh; var asas: Array[Node3D] = []; var sem_asa := false

## nitro: 'garrafa' vai de 0 a 1 e enche-se sozinha; 'empurra' e a forca extra deste instante, que entra e sai sem esticao
var pede_nitro := false; var garrafa := 1.0; var empurra := 0.0
func _nitro(dt: float) -> void:
	var f: float = d.get("nitro", 0.0); var sai := f > 0 and pede_nitro and garrafa > 0 and motor_ligado and comb > 0 and mudanca > 0 and acel > .5 and vel > 4
	garrafa = clampf(garrafa - dt / float(d.nitro_t) if sai else garrafa + dt / 45.0, 0, 1)
	if garrafa == 0: pede_nitro = false      # vazia: so volta a dar quando se largar e carregar outra vez
	empurra = move_toward(empurra, f if sai else 0.0, dt * 1.6)
func binario(r: float) -> float:
	var c: Array = d.binario
	for i in c.size() - 1:
		if r <= c[i + 1][0]: return remap(r, c[i][0], c[i + 1][0], c[i][1], c[i + 1][1]) * (1 + empurra)
	return 0.0
## durante a troca a relacao desliza da antiga para a nova, como numa caixa de dupla embraiagem: a forca nunca vai a zero
var rel_de := 0.0; var t_total := 1.0; var ped := 0.0; var t_na := 9.0; var tc_k := 1.0; var ag_f := 0.0; var esc_k := 1.0; var er_f := 0.0; var falta := 0.0
var guia_r := 0.0; var guiado := false; var livre := false; var queima := false; var t_arr := 0.0; var solta_emb := false      # queimar pneu parado (acelerador e travao juntos) e o arranque que se segue ao largar o travao
func _relacao_viva() -> float:
	var r := relacao()
	return lerpf(rel_de, r, smoothstep(0.0, 1.0, 1 - t_muda / t_total)) if t_muda > 0 and rel_de * r > 0 else r
func relacao() -> float: return (-d.marcha_atras if mudanca == -1 else 0.0 if mudanca == 0 else float(d.caixa[mudanca - 1])) * d.final

func mudar(m: int) -> void:
	m = clampi(m, -1, d.caixa.size())
	if m != mudanca and t_muda <= 0: rel_de = relacao(); mudanca = m; t_total = d.tempo_mudanca + .10; t_muda = t_total; t_na = 0

func repor(p: Vector3, ry: float) -> void:
	PhysicsServer3D.body_set_state(get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, Transform3D(Basis(Vector3.UP, ry), p)); global_transform = Transform3D(Basis(Vector3.UP, ry), p); linear_velocity = Vector3.ZERO; angular_velocity = Vector3.ZERO; mudanca = 1; we = 84
	turbo = 0; dirc = 0; parque = false; guiado = false; guia_r = 0; beta = 0; calor = 0; ped = 0; tc_k = 1; esc_k = 1; er_f = 0; t_muda = 0; falta = 0; queima = false; t_arr = 0
	for r in rodas: r.w = 0; r.u = Vector2.ZERO; r.comp_ant = 0
	emb_p = Vector3.ZERO; emb_n = Vector3.ZERO; emb_w = 0; emb_t = 0; emb_f = 0; v_ant = Vector3.ZERO; mudou = 3      # um toque do sitio de onde se saiu nao pode contar como dano no novo
	if mota: mota.repor()
	reset_physics_interpolation()

var _us := 0; var _np := 0
func _t_med() -> void: print("  fisica do carro: %.2f ms por passo" % (_us / 1000.0 / maxi(_np, 1)))
func _integrate_forces(s: PhysicsDirectBodyState3D) -> void:
	if mundo == null: return
	var t0 := Time.get_ticks_usec(); _fisica(s); _us += Time.get_ticks_usec() - t0; _np += 1

func _fisica(s: PhysicsDirectBodyState3D) -> void:
	if mota: var va := s.linear_velocity; mota.passo(s); _contas(s, s.step, va); return
	var dt := s.step; var b := s.transform.basis; var pos := s.transform.origin; var cg := pos + b * center_of_mass; var v := s.linear_velocity; var av := s.angular_velocity; _nitro(dt)
	vel = v.dot(-b.z); var kmh := absf(vel) * 3.6
	# comandos com inercia humana
	acel = move_toward(acel, alvo_acel, dt * (d.get("pedal", 4.5) * (1.4 if acel < .5 else .7) if alvo_acel > acel else 9.0)); trav = move_toward(trav, alvo_trav, dt * ((7.5 if trav < .5 else 2.8) if alvo_trav > trav else 10.0)); direc = clampf(alvo_dir + (zonas[2] - zonas[3]) * .02, -1, 1)
	beta = atan2(v.dot(b.x), maxf(vel, .1)) if vel > 3 else 0.0; var escorrega := smoothstep(.10, .28, absf(beta))
	_soltar(dt); ladeira = lerpf(ladeira, smoothstep(.06, .2, -b.z.y * (1 if mudanca > 0 else -1)), 1 - exp(-dt * 8)) if absf(vel) < 12 else 0.0
	turbo = lerpf(turbo, acel * smoothstep(1100, 2600, rpm), 1 - exp(-dt / (.28 if acel > .1 else .12)))
	_caixa(dt)
	var esp := get_world_3d().direct_space_state; var forca := Vector3.ZERO; var bin := Vector3.ZERO; var k_anti := [d.barra[0], d.barra[1]]
	var pf := Vector3(-b.z.x, 0, -b.z.z).normalized()      # o terreno sao triangulos de 2 m: o pneu le uma media ao longo da marcha e nao sente as arestas
	for r in rodas:
		var top := pos + b * (r.ponto + Vector3(0, d.raio + .28, 0)); var alc: float = d.raio + .28 + .12; var h := 1e9; r.toca = false; var y := (mundo.altura(top.x - pf.x * 1.1, top.z - pf.z * 1.1) + mundo.altura(top.x + pf.x * 1.1, top.z + pf.z * 1.1) + 2 * (mundo.altura(top.x - pf.x * .55, top.z - pf.z * .55) + mundo.altura(top.x + pf.x * .55, top.z + pf.z * .55) + mundo.altura(top.x, top.z))) * .125; r.lomba = Lombas.em(top.x, top.z); y += r.lomba; r.nrm = (mundo.normal(top.x - pf.x, top.z - pf.z) + mundo.normal(top.x, top.z) + mundo.normal(top.x + pf.x, top.z + pf.z)).normalized(); r.sup = mundo.superficie(top.x, top.z)
		if mundo.no_mapa(top.x, top.z, 1): h = (top.y - y) / maxf(b.y.y, .3)
		if h < 0.0: h = 0.0
		if h > alc or h > .3:       # viadutos, passeios
			var q := PhysicsRayQueryParameters3D.create(top, top - b.y * alc, 2); var hit := esp.intersect_ray(q)
			if hit and hit.normal.y > .5:
				var hh := top.distance_to(hit.position)
				if hh < h: h = hh; r.nrm = hit.normal; r.sup = 1 if hh < h - .4 or hit.position.y - y > .5 else 6
		h -= _piso(r.sup, top.x, top.z, absf(vel))
		r.comp = minf(clampf(alc - h, 0, .24) if h < alc else 0.0, r.comp + 4.5 * dt); r.toca = r.comp > 0; r.contacto = top - b.y * h
	for r in rodas:
		var i := 0 if r.frente else 1; var par: Roda = rodas[(0 if r.frente else 2) + (1 if r.esq else 0)]
		if not r.toca: r.fz = 0; r.comp_ant = 0; r.fx = 0; r.fy = 0; continue
		var vc := clampf((r.comp - r.comp_ant) / dt, -3, 3) if r.comp_ant > 0 else 0.0; r.comp_ant = r.comp; var am: float = d.amort_comp[i] if vc > 0 else d.amort_ext[i]; var vk := .45 if vc > 0 else .9; vc = signf(vc) * (minf(absf(vc), vk) + maxf(absf(vc) - vk, 0) * .4)      # pancadas rapidas passam mais macias
		var fs: float = pre[i] * minf(r.comp / .02, 1) + d.mola[i] * r.comp + am * vc + k_anti[i] * (r.comp - par.comp)
		if r.comp > .17: fs += (r.comp - .17) * (150000.0 if vc > 0 else 45000.0)      # o batente absorve a pancada em vez de a devolver
		r.fz = clampf(fs, 0, 26000); forca += r.nrm * r.fz; bin += (r.contacto - cg).cross(r.nrm * r.fz)
	# lombas: quando o carro fica leve, trava a subida em relacao ao chao e a rotacao, para o carro acompanhar a estrada em vez de voar
	var carga_t := 0.0; for r in rodas: carga_t += r.fz
	falta = lerpf(falta, clampf(1 - carga_t / (mass * G), 0, 1), 1 - exp(-dt / .04))
	if falta > .05 and absf(vel) > 3 and b.y.y > .7:
		var nc := (rodas[0].nrm + rodas[1].nrm + rodas[2].nrm + rodas[3].nrm).normalized(); forca -= Vector3.UP * mass * G * .55 * falta + nc * mass * maxf(v.dot(nc) - .15, 0) * 5.0 * falta
		var rot := av - b.y * av.dot(b.y); bin -= rot * Vector3(d.inercia[0], d.inercia[0], d.inercia[0]) * 2.5 * falta
	# amortecimento da carrocaria em relacao a estrada: depois de um salto o carro assenta de uma vez, em vez de ficar a baloicar. A subir trava a fundo; a descer
	# tem limite, para a pancada continuar macia. Atua so com rodas no chao e nao conta a inclinacao da propria estrada
	var pousa := clampf(carga_t / (mass * G), 0, 1.5) * float(b.y.y > .7)
	if pousa > .05:
		var ne := Vector3.ZERO; for r in rodas: ne += r.nrm * (1.0 if r.toca else 0.0)
		ne = ne.normalized(); var vn := v.dot(ne); forca -= ne * mass * clampf(vn, -.7, 2.0) * SOBE_DESCE * pousa; bin -= b.x * clampf(av.dot(b.x), -1.2, 1.2) * float(d.inercia[0]) * INCLINA * pousa + b.z * clampf(av.dot(b.z), -1.0, 1.0) * float(d.inercia[2]) * 3.0 * pousa
	# ESC: compara guinada pedida com a real
	esc_act = false; var esc := [0.0, 0.0, 0.0, 0.0]; var gu := av.dot(b.y); var ang: float = -direc * d.viragem_max
	if solto: bin += b.y * _amparar(gu, escorrega)
	if guiado and vel > 6 and absf(dirc) > .3: bin += b.y * clampf(-guia_r - gu, -.5, .5) * float(d.inercia[1]) * 3.0 * float((-guia_r - gu) * -guia_r > 0) * (1 - smoothstep(.08, .25, absf(beta)))      # so ajuda a entrar na curva; ja atravessado nao empurra mais
	# ao largar a direcao o carro para logo de rodar, em vez de ficar a abanar. Em derrapagem isto nao atua
	if guiado and vel > 6 and mao < .1: bin -= b.y * gu * 4.0 * (1 - smoothstep(.0, .35, absf(dirc))) * float(d.inercia[1]) * (1 - smoothstep(.06, .16, absf(beta))) * (.5 if livre else 1.0)
	if esc_on and vel > 7 and not (solto and (mao > .1 or folga_t > .08 or absf(beta) > (.1 if acel > .6 else .25))):
		var pedida: float = -guia_r if guiado else clampf(vel * tan(ang) / (d.eixos * (1 + vel * vel / 900.0)), -8.4 / vel, 8.4 / vel); var er := gu - pedida; er_f = lerpf(er_f, er, 1 - exp(-dt / .035)); er = er_f
		if absf(er) > .15: esc_act = true; var fb := clampf((absf(er) - .15) * 3800, 0, 1900); var sobre := signf(er) == signf(gu) and absf(gu) > absf(pedida); esc[(1 if er > 0 else 0) if sobre else (2 if er < 0 else 3)] = fb
	else: er_f = 0
	var esc_a := 1 - clampf((absf(er_f) - .15) * 2.6, 0, .65) if esc_act else 1.0; esc_k = move_toward(esc_k, esc_a, dt * (6.0 if esc_a < esc_k else 2.0))
	var sub := 4; var h2 := dt / sub; var rr := _relacao_viva(); tc_act = false; abs_act = false
	var raio: float = d.raio; var eixos: float = d.eixos; var via: float = d.via; var ader: float = d.aderencia
	var motr: Array[Roda] = []
	# queimar pneu: o eixo sem motor segura o carro e o outro patina (na tracao integral fica so o eixo de tras ligado)
	var antes := queima; queima = motor_ligado and mudanca > 0 and acel > .5 and (alvo_trav > .3 or mao > .1) and absf(vel) < (4.0 if queima else 1.5)
	if queima and not antes: solta_emb = false
	if queima: t_arr = 0.0; tc_k = 1; ag_f = 0
	elif antes and alvo_acel > .5: t_arr = 2.6
	elif livre and absf(vel) < .8 and alvo_acel > .9 and acel < .75 and t_arr <= 0 and mudanca == 1 and motor_ligado and trav < .1: t_arr = 2.0; solta_emb = false      # sem controlo de tracao basta calcar a fundo
	var hz := smoothstep(0.0, 2.6, t_arr); if queima or t_arr > 0: solta_emb = solta_emb or rpm > d.rpm_max * .62
	t_arr = maxf(0, t_arr - dt) if alvo_acel > .4 and trav < .3 and mao < .1 else 0.0
	for r in rodas: r.puxa = r.motriz and not (queima and r.frente and d.traccao == "integral"); if r.puxa: motr.append(r)
	var rep := .35 if livre and d.traccao == "integral" and not queima else 1.0      # integral com o controlo desligado: mais forca atras
	if queima: var vh := v - Vector3.UP * v.y; forca -= (vh * mass * 40.0).limit_length(mass * G * 1.2)
	var gas := acel * (1.0 if t_arr > 0 and solto else esc_k)
	if queima: gas = clampf((d.rpm_max * .86 - rpm) / 900 + .35, .1, 1)
	# controlo de tracao: calcula o que os pneus aguentam e da so isso, em vez de cortar e voltar a dar
	if tc_on and mao < .1 and rr != 0 and not queima and t_arr <= 0:
		var tras: bool = d.traccao == "tras"; var mx := 0.0; var pior := 1e9; var soma := 0.0; var solta_chao := true
		for r in motr: mx = maxf(mx, r.kappa if mudanca > 0 else -r.kappa); var lat: float = r.fy / _curva() * (lerpf(.45, 1.0, smoothstep(17, 30, absf(vel))) if tras and solto and acel > .8 else 1.0); var g := sqrt(maxf(r.mufz * r.mufz - lat * lat, r.mufz * r.mufz * .2)); pior = minf(pior, g); soma += g; solta_chao = solta_chao and SUP[r.sup][0] < .7
		var quer := lerpf(.25, 1.0, absf(dirc)) * (1 - .8 * smoothstep(17, 30, absf(vel))) if guiado else 1.0      # larga a tecla ou vai depressa: menos potencia a patinar
		var folga := (1.0 if tras else 1.0 - .4 * smoothstep(.4, 1.0, absf(dirc))) * (1.10 if not solto else 1.24 + (2.4 if tras else .5) * escorrega * quer)
		var lento := 1 - smoothstep(3, 9, absf(vel)); var lim_tc := .28 + .3 * absf(dirc) + 1.4 * lento if solta_chao else (      # na terra os pneus puxam mais com alguma patinagem
			.13 if not solto else .20 + (1.1 if tras else .4) * escorrega * quer)
		tc_k = clampf(tc_k + clampf((lim_tc - mx) * 14, -9, 3) * dt, .35, 1)
		var aguenta := (pior * .55 * motr.size() + soma * .45) * raio / (absf(rr) * .93) * folga * tc_k; ag_f = lerpf(ag_f, aguenta, 1 - exp(-dt / (.14 if aguenta > ag_f and escorrega < .3 else .07))) if ag_f > 0 else aguenta; aguenta = ag_f
		if solta_chao: tc_k = maxf(tc_k, .8 * lento); aguenta *= 1.1 + 1.3 * lento      # ao arrancar na terra deixa patinar: cortar ali so faz o carro parar a meio da subida
		if soma > 0: var pede: float = binario(rpm) * (1 - d.get("turbo", .25) * (1 - turbo)); if gas * pede > aguenta: gas = maxf(aguenta / maxf(pede, 1), .12); tc_act = acel > .2
	else: tc_k = 1; ag_f = 0
	# grandezas geometricas por roda: calculadas uma vez por passo (os subpassos so tratam de escalares)
	var kl := _curva(); var tras_ag := float(d.get("ader_tras", 1.0)) * (1.0 - folga_t * .22) * (1.0 + (.08 if d.traccao == "tras" else .02) * float(guiado) * smoothstep(17, 28, vel) * (1 - mao))      # em curvas rapidas a traseira segura
	for i in 4:
		var r := rodas[i]; var st := ang if r.frente else 0.0
		if r.frente and absf(ang) > .001:
			var rt: float = eixos / tan(absf(ang)); var dentro := (ang > 0) == r.esq; st = signf(ang) * atan(eixos / (rt + (-.5 if dentro else .5) * via))
		r.dir = st; r.res = _rola(r.sup) * r.fz * raio; r.somax = 0.0; r.somay = 0.0
		if not r.toca: r.kappa = 0; r.desliza = 0; r.u = Vector2.ZERO; continue
		var nx := r.nrm; var fw := -b.z if st == 0.0 else (-b.z).rotated(b.y, st); r.fw = (fw - nx * fw.dot(nx)).normalized(); r.ld = r.fw.cross(nx).normalized()
		var vp := v + av.cross(r.contacto - cg); r.vx = vp.dot(r.fw); r.vy = vp.dot(r.ld); r.mufz = ader * (1 + (d.get("travao_ader", 1.0) - 1) * trav) * (1.0 if r.frente else tras_ag) * agarra(r.sup) * (1.0 - .10 * (r.fz / 4000.0 - 1)) * r.fz; 
		if r.puxa and absf(r.kappa) > .2 and (queima or hz > 0): r.mufz *= .42 if queima else lerpf(1.0, .58, hz)      # borracha a derreter agarra menos
		r.sy = 1.0 / (.135 if r.sup == 1 or r.sup == 2 or r.sup == 6 else .2)
	var nm := motr.size(); var lim: float = d.rpm_max; var ralenti: float = d.rpm_ralenti; var im: float = d.inercia_motor; var iw: float = d.inercia_roda; var cap_max: float = d.embraiagem * (1 + empurra)
	var t_atraso: float = d.get("turbo", .25)
	calor = clampf(calor + (trav * d.travao_max * absf(vel) / raio * d.get("travao_calor", 1.0) / 2.4e6 * float(absf(vel) > 2) - calor * (.02 + absf(vel) * .0011)) * dt, 0, 1); var tmx: float = d.travao_max * (1 - .35 * smoothstep(.55, 1.0, calor))
	var fb_f: float = trav * tmx * d.travao_frente * .5; var fb_t: float = trav * tmx * (1 - d.travao_frente) * .5 + mao * d.travao_mao; const SG := .32
	if parque: fb_f = maxf(fb_f, tmx * .3); fb_t = maxf(fb_t, tmx * .3)
	# fora do asfalto, uma roda que perde o chao nao pode ficar com a forca toda: o carro de rali tem os diferenciais presos, nos outros e o controlo de tracao que trava essa roda, so devagar
	var prende := 0.0
	var no_ar := absf(vel) < 4 and motr.any(func(q): return q.fz < 300) and motr.any(func(q): return q.fz > 900)      # uma roda no ar em cima de um lancil ou de um muro baixo: a outra continua a puxar
	if not queima and rr != 0 and mao < .1 and (no_ar or motr.any(func(q): return SUP[q.sup][0] < .7)): prende = maxf(1500.0 * float(d.get("terra", 0.0)), 550.0 * float(tc_on) * (1 - smoothstep(6, 12, absf(vel))))
	if queima: fb_f = 0.0 if d.traccao == "frente" else tmx * .3; fb_t = tmx * .3 if d.traccao == "frente" else 0.0
	for _s in sub:
		var wm := 0.0
		for r in motr: wm += r.w / nm
		rpm = we * 60 / TAU; var tq := 0.0
		if motor_ligado and comb > 0:
			var g := gas * (1.0 if t_muda <= 0 else .85) * clampf((lim + 40 - rpm) / 140, 0, 1); var ral := clampf((ralenti - rpm) * .006 + .06, 0, .8) if rpm < ralenti + 150 else 0.0
			if rpm > lim: ral = 0
			carga = maxf(g, ral); tq = binario(rpm) * carga * (1 - t_atraso * (1 - turbo)) * (1 - .15 * smoothstep(.4, 1.0, zonas[0])) - (1 - carga) * (10 + rpm * .0065)
			if rpm < 300: tq = maxf(tq, 60)
		else: carga = 0; tq = -clampf(we * .6, 0, 30)
		var td := 0.0
		if rr != 0 and (mao < .5 and not parque or queima):       # o travao de mao desembraia
			var cap := cap_max * ((1.0 if solta_emb else 0.0) if (queima or t_arr > 1.2) and wm * rr * 60 / TAU < 2500 else _embraiagem(rpm, wm * rr)); td = clampf((we - wm * rr) / (h2 * (1.0 / im + rr * rr / (iw * nm))) * .6, -cap, cap)
		we = maxf(we + (tq - td) / im * h2, 0); var tr_m := td * rr * .93 / nm
		for i in 4:
			var r := rodas[i]; var bf: float = (fb_f if r.frente else fb_t) + esc[i] * raio; var fr := 0.0
			if abs_on and trav > .05 and absf(vel) > 2.5 and (r.frente or mao < .1) and r.kappa < -.13: bf *= clampf(1 - (-r.kappa - .13) * 11, .08, 1); abs_act = true
			if r.toca:
				var vsx := r.w * raio - r.vx; var vsy := -r.vy; var ax := absf(r.vx); var q := (ax + .02) / SG; var den := 1.0 / (1 + q * h2)
				var sx := (r.u.x + vsx * h2) * den / SG; var sy := (r.u.y + vsy * h2) * den / SG; var sl := sqrt(sx * sx + sy * sy)
				if sl > 1.3: sx *= 1.3 / sl; sy *= 1.3 / sl
				r.u = Vector2(sx * SG, sy * SG); r.kappa = vsx / maxf(ax, 2.5)
				var nX := sx / .095; var nY := sy * r.sy; var m := sqrt(nX * nX + nY * nY); var fx := 0.0; var fy := 0.0
				if m > 1e-5: var bm := 1.55 * m; var f := r.mufz * sin(1.45 * atan(bm - .15 * (bm - atan(bm)))) / m; fx = nX * f; fy = nY * f
				if ax < 4: var am := (1 - ax / 4) * .5 * minf(1.0, r.fz / 3000.0); fx += vsx * 250 * am; fy += vsy * 900 * am
				if ax < .5: var pa := (1 - ax / .5) * minf(1.0, r.fz / 3000.0); fx += vsx * 3500 * pa * float(r.w == 0); fy += vsy * 3500 * pa      # parado: amortece o balanco sobre os pneus
				var fl := sqrt(fx * fx + fy * fy); var mx2 := r.mufz * 1.05
				if fl > mx2: fx *= mx2 / fl; fy *= mx2 / fl
				fy *= kl; fr = fx; r.fx = fx; r.fy = fy; r.somax += fx; r.somay += fy; r.desliza = maxf(0, m - 1.1) * minf(sqrt(vsx * vsx + vsy * vsy) / 4, 1)
			r.w += ((tr_m * (rep if r.frente else 2.0 - rep) if r.puxa else 0.0) - fr * raio) / iw * h2; var tb := (bf + r.res) / iw * h2; r.w = 0.0 if absf(r.w) <= tb else r.w - signf(r.w) * tb
		if prende > 0:
			for e in 2:
				var ra := rodas[e * 2]; var rb := rodas[e * 2 + 1]
				if ra.puxa: var tz := clampf((ra.w - rb.w) * .5 * iw / h2 * .5, -prende, prende) / iw * h2; ra.w -= tz; rb.w += tz
			if nm == 4: var tz := clampf((rodas[0].w + rodas[1].w - rodas[2].w - rodas[3].w) * .25 * iw / h2 * .5, -prende, prende) / iw * h2; rodas[0].w -= tz; rodas[1].w -= tz; rodas[2].w += tz; rodas[3].w += tz
	for r in rodas:
		if r.toca: var ft := (r.fw * r.somax + r.ld * r.somay) / sub; forca += ft; bin += (r.contacto + r.nrm * (.04 + .35 * (kl - 1)) - cg).cross(ft)      # a aderencia extra nao inclina mais o carro
	for r in rodas: r.ang_ant = r.ang; r.ang = wrapf(r.ang + r.w * dt, -PI, PI); r.dir_ant = r.vis_dir; r.vis_dir = r.dir; r.vis_ant = r.vis; r.vis = r.comp if r.toca else lerpf(r.vis, 0.0, 1 - exp(-dt * 12))
	if b.y.y < .8: _raspar(s.transform, v, av, cg)
	forca += f_chao; bin += b_chao; f_chao = Vector3.ZERO; b_chao = Vector3.ZERO
	var sp := v.length(); forca += -v * sp * .5 * 1.2 * d.cx * d.area; forca += -b.y * sp * sp * d.sustent; s.apply_central_force(forca); s.apply_torque(bin); _contas(s, dt, v)

## consumo, distancia e embates: iguais para o carro e para a mota
func _contas(s: PhysicsDirectBodyState3D, dt: float, v: Vector3) -> void:
	var b := s.transform.basis; var sp := v.length()
	# consumo (consumo especifico ~ 260 g/kWh) e contas
	var kw := maxf(0, carga * binario(rpm) * we / 1000.0); var ls := (kw * 260 / 3600.0 + .13 * float(motor_ligado)) / 745.0; comb = maxf(0, comb - ls * GASTA * float(d.get("gasta", 1.0)) * dt); gasto += ls * dt; dist += sp * dt; consumo_inst = lerpf(consumo_inst, ls / maxf(sp, 1) * 1e5, dt * 2)
	var ai := (v - v_ant) / dt; v_ant = v; acel_g = acel_g.lerp(b.inverse() * ai / G, .12); var imp := 0.0
	# embate: soma a mudanca brusca de velocidade enquanto ha contacto (os impulsos que o motor de fisica indica falham em pancadas repartidas por varios passos)
	var nc := s.get_contact_count(); var salto := ai.length() * dt
	if mudou > 0: mudou -= 1; nc = 0; salto = 0
	for i in nc: var f := s.get_contact_impulse(i).length() + 1.0; imp += f; emb_p += s.get_contact_collider_position(i) * f; emb_n += s.get_contact_local_normal(i) * f; emb_w += f
	if emb_w > 0:
		emb_t += dt
		if salto > .25: emb_f += salto
		if emb_t > .06 or nc == 0:
			if emb_f > 1.2: bater(s.transform.affine_inverse() * (emb_p / emb_w), b.inverse() * emb_n.normalized(), emb_f)
			emb_p = Vector3.ZERO; emb_n = Vector3.ZERO; emb_w = 0; emb_t = 0; emb_f = 0

## carro inclinado ou capotado: os cantos da carrocaria apoiam-se no terreno, que nao tem corpo de colisao proprio
var mudou := 0; var emb_p := Vector3.ZERO; var emb_n := Vector3.ZERO; var emb_w := 0.0; var emb_t := 0.0; var emb_f := 0.0; var f_chao := Vector3.ZERO; var b_chao := Vector3.ZERO
func _raspar(t: Transform3D, v: Vector3, av: Vector3, cg: Vector3) -> void:
	for q in d.caixas:
		for i in 8:
			var c := t * (Vector3(q[0], q[1], q[2]) + Vector3(q[3] * (.5 if i & 1 else -.5), q[4] * (.5 if i & 2 else -.5), q[5] * (.5 if i & 4 else -.5))); var fundo := mundo.altura(c.x, c.z) - c.y
			if fundo <= 0 or fundo > 1.5: continue
			var n := mundo.normal(c.x, c.z); var vc := v + av.cross(c - cg); var fn := clampf(fundo * 90000 - vc.dot(n) * 5000, 0, 45000); var vt := vc - n * vc.dot(n)
			var f := n * fn - vt.limit_length(1) * fn * .55; f_chao += f; b_chao += (c - cg).cross(f)
			if vc.dot(n) < -3: bater(t.affine_inverse() * c, t.basis.inverse() * n, -vc.dot(n))
## equilibrio do drift: trava a rotacao que levaria ao piao e, sem gas, traz o nariz de volta
const SOBE_DESCE := 9.5; const INCLINA := 9.0
## em curva os pneus agarram mais de lado do que na realidade (nas ruas estreitas, 1 g obriga a alargar demais); a travar e a acelerar a direito tudo fica igual.
const CURVA := .34
func _curva() -> float: return 1.0 + CURVA * float(guiado) * smoothstep(.1, .6, absf(dirc)) * (1 - .3 * smoothstep(42, 65, absf(vel)))
## a traseira solta-se por quatro razoes, como num carro de rua conduzido no limite: potencia, travao em apoio, levantar o pe em apoio e trocar de lado depressa.
## So conta com a direcao bem virada e com andamento: a direito e em toques curtos o carro continua firme. Largar a tecla devolve a aderencia.
const SOLTA := {"frente": [.35, .75, .95, 1.6], "tras": [1.0, .75, .75, 1.4], "integral": [1.0, .75, .85, 1.5]}
func _soltar(dt: float) -> void:
	_lev = maxf(_lev - dt / 1.0, clampf((_ac_l - acel) * 1.6, 0, 1)); _ac_l = lerpf(_ac_l, acel, 1 - exp(-dt / .35))
	if absf(dirc) > .5:
		if _lado * dirc < 0 and absf(vel) > 11: _troca = 1.0
		_lado = signf(dirc)
	else: _lado = move_toward(_lado, 0, dt / .5)
	_troca = maxf(0, _troca - dt / 1.8); var alvo := 0.0
	if solto and guiado and vel > 7:
		var k: Array = d.get("solta", SOLTA[d.traccao]); var apoio := smoothstep(.45, .95, absf(dirc)) * smoothstep(8, 14, vel)
		alvo = apoio * maxf(maxf(k[0] * smoothstep(.6, .95, acel) * (1 - (smoothstep(15, 27, vel) if d.traccao == "tras" else smoothstep(15, 28, vel))), k[1] * smoothstep(.15, .6, trav)), maxf(k[2] * _lev, k[3] * _troca)) * (1.15 if livre else 1.0)
		var lb: float = {frente = .22, integral = .28, tras = .38}[d.traccao]; alvo *= 1 - .9 * smoothstep(lb, lb + .2, absf(beta))      # ja muito atravessado: volta a agarrar, para nao acabar em piao
	folga_t = move_toward(folga_t, alvo, dt * (3.5 if alvo > folga_t else 2.2 + 5.0 * maxf(0, folga_t - .7)))

func _amparar(gu: float, escorrega: float) -> float:
	if escorrega <= 0 or vel < 5: return 0.0
	var iy: float = d.inercia[1]; var m := 0.0
	if gu * beta > 0: m -= gu * iy * lerpf(.4, 5.0, smoothstep(.32, .75, absf(beta)))
	if acel < .15 and mao < .1: m -= beta * iy * 1.6
	return m * escorrega * (.4 if livre else 1.0)      # sem controlo de tracao o carro fica quase entregue a quem conduz
## regista um embate: danos por zona, som e amolgadela. A forca vem em m/s de variacao de velocidade.
func bater(ponto: Vector3, normal: Vector3, forca: float) -> void:
	var q := (forca - 1.2) * .024 * float(d.get("fragil", 1.0)); dano = minf(1, dano + q); ult_impacto = maxf(ult_impacto, minf(1, forca / 6))
	var z := (0 if ponto.z < 0 else 1) if absf(ponto.z) / d.eixos > absf(ponto.x) / d.via else (2 if ponto.x < 0 else 3)
	zonas[z] = minf(1, zonas[z] + q * 2.2); embateu.emit.call_deferred(ponto, normal, forca)
func reparar() -> void: dano = 0; zonas = [0.0, 0.0, 0.0, 0.0]; embateu.emit(Vector3.ZERO, Vector3.ZERO, -1.0)

## direcao: a tecla pede uma forca lateral e o carro procura a rotacao que lhe corresponde, como faz um condutor. As rodas nunca passam do angulo
## em que os pneus agarram mais, e em derrapagem apontam para onde o carro vai (com tração traseira e acelerador, menos, para aguentar o drift). Assim a curva fica firme enquanto a tecla esta carregada.
func guiar(s: float, dt: float, analogico: bool) -> void:
	if mota: mota.fis.guiar(s, dt, analogico); return
	var v := maxf(absf(vel), 1.0); var depressa := smoothstep(4.5, 9.0, v) if vel > 0 else 0.0
	if analogico: s = signf(s) * pow(absf(s), 1.4)
	var volta := absf(s) < absf(dirc) or signf(s) != signf(dirc)      # largar ou trocar de lado e mais rapido do que virar
	dirc = move_toward(dirc, s, dt * (12.0 if analogico else 7.5 if volta else lerpf(6.4, 4.4, smoothstep(12, 38, v)))); var q := dirc
	var gu := -angular_velocity.dot(global_basis.y); var ader := float(d.aderencia) * agarra(rodas[0].sup) * G
	guiado = true; guia_r = q * ader * .93 * _curva() / v                                        # rotacao que da essa forca lateral a esta velocidade
	var frente: float = d.eixos * (1 - float(d.peso_frente)); var foge := atan2(sin(beta) * v + frente * gu, v) if vel > 3 else 0.0      # sentido em que o eixo da frente anda
	var alvo: float = d.eixos * guia_r / v + q * .018 + clampf(guia_r - gu, -.6, .6) * .35
	var forca := acel * float(solto and d.traccao == "tras") * smoothstep(.1, .5, absf(q)); var sigma := smoothstep(.07, .24, absf(beta)) * (lerpf(.95, .5, forca) if solto else .8)
	alvo = lerpf(alvo * (1 - forca * smoothstep(.07, .24, absf(beta))), foge + q * .15, sigma); alvo = clampf(alvo, foge - .155, foge + .155)
	var baixo: float = q * d.viragem_max; alvo = lerpf(baixo, alvo, depressa); alvo_dir = lerpf(alvo_dir, clampf(alvo / d.viragem_max, -1, 1), 1 - exp(-dt / .03))

## a subir, a embraiagem automatica so prende com o motor mais acima, onde ja tem forca, como faz quem arranca numa ladeira
var ladeira := 0.0
func _embraiagem(r: float, wr: float) -> float:
	var pega := 1700.0 * ladeira * acel
	if auto: return clampf((r - 950 - pega) / 1100.0, 0, 1) if wr * 60 / TAU < 1300 + pega and (acel > .02 or r > 1000) else (1.0 if wr * 60 / TAU > 800 else 0.0)
	return embr * (1.0 if wr * 60 / TAU > 850 else clampf((r - 900) / 1100.0, 0, 1))

func _caixa(dt: float) -> void:
	t_muda = maxf(0, t_muda - dt); fase += dt; t_na += dt; ped = lerpf(ped, acel, 1 - exp(-dt / (.12 if acel > ped else 1.1)))      # o pe que alivia por instantes nao faz trocar de mudanca
	if not auto or mudanca < 1 or t_muda > 0: return
	var rr: float = absf(vel) / d.raio * 60 / TAU * d.final; var g: float = d.caixa[mudanca - 1]; var topo: float = d.rpm_max - 190; var r := maxf(rr * g, minf(rpm, rr * g * 1.12))
	var sobe: float = lerpf(2300, topo, pow(ped, 1.3)); var desce: float = lerpf(1150, minf(3000, topo * .48), ped * ped); var curva := absf(acel_g.x) > .55
	if mudanca < d.caixa.size() and rpm > 1500:
		var a_seguir: float = rr * d.caixa[mudanca]
		if a_seguir > maxf(1100, desce * 1.08) and (r > topo or (r > sobe and t_na > .7 and not curva and trav < .1)): mudar(mudanca + 1); return
	if mudanca > 1:
		var antes: float = rr * d.caixa[mudanca - 2]
		if antes < d.rpm_max - 700 and ((r < desce and antes < sobe * .93 and t_na > .9) or (r < 1000 and t_na > .15) or (r < desce * 1.25 and (trav > .3 or acel > .95) and antes < topo * .8 and t_na > .45)): mudar(mudanca - 1)

## tudo o que se ve no carro: rodas, volante e luzes
func _process(_dt: float) -> void:
	if d.is_empty(): return
	# as rodas e o volante sao interpolados aqui entre os dois ultimos passos da fisica, ao mesmo ritmo da carrocaria
	var f := 1.0 if freeze else Engine.get_physics_interpolation_fraction()
	for r in rodas:
		r.no.position = r.ponto + Vector3(0, d.raio - .12 + lerpf(r.vis_ant, r.vis, f), 0); r.no.rotation.y = lerpf(r.dir_ant, r.vis_dir, f) if r.frente else 0.0; r.no.get_meta("gira").rotation.x = -lerp_angle(r.ang_ant, r.ang, f)
	if volante: volante.basis = Basis(Vector3.RIGHT, -.384) * Basis(Vector3.BACK, -direc * 4.2)
	var on := fmod(fase, .7) < .35; var E := func(n: String, e: float): if mats.has(n): mats[n].emission_energy_multiplier = e
	E.call("luz_dia", 5.0); E.call("luz_medios", 14.0 if luz > 0 else 0.0); E.call("luz_travao", 9.0 if trav > .03 else (1.2 if luz else 0.0)); E.call("luz_presenca", 9.0 if trav > .03 and not mats.has("luz_travao") else (1.6 if luz else 0.0)); E.call("luz_pisca", 8.0 if on and pisca != 0 else 0.0); E.call("luz_marcha_atras", 5.0 if mudanca == -1 else 0.0); E.call("luz_pisca_esq", 8.0 if on and pisca in [-1, 2] else 0.0); E.call("luz_pisca_dir", 8.0 if on and pisca in [1, 2] else 0.0)
	for l in farois: l.light_energy = [0, 9, 20][luz]; l.visible = luz > 0; l.spot_range = 75 if luz < 2 else 140; l.rotation.x = -.045 if luz < 2 else -.008
	for i in 2: var l: OmniLight3D = get_node("tr%d" % i); l.light_energy = (.32 if trav > .03 else .05 if luz else 0.0) * (1.0 if luz else .12); l.visible = l.light_energy > 0
