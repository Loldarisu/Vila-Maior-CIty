class_name Noite
## Noite: luz dos candeeiros em todo o mapa, janelas e montras conforme a hora, e carros parados que so estao de dia ou de noite.
## A luz no chao e nas paredes vem calculada do gerador (tools/povoar.py, luz_rua.bin) e e somada pelos shaders (luz_rua.gdshaderinc). As luzes verdadeiras ficam so para o que se mexe: carros e pessoas perto do jogador.
const FIXO := 8            # camada de desenho de tudo o que recebe a luz calculada; as luzes verdadeiras dos candeeiros nao a iluminam
const LUZES := 10
const QUENTE := Color(1, .66, .34); const BRANCA := Color(1, .88, .70)
const JANELAS := [[0.0, .16], [1.0, .08], [2.5, .03], [5.5, .05], [6.5, .24], [7.5, .34], [9.0, .12], [16.5, .14], [18.5, .40], [20.0, .58], [21.5, .60], [23.0, .34], [24.0, .16]]
const MONTRAS := [[0.0, .15], [2.0, .05], [6.5, .10], [8.0, .9], [19.0, 1.0], [20.5, .55], [23.0, .32], [24.0, .15]]
static func _tabela(t: Array, h: float) -> float:
	h = fposmod(h, 24)
	for i in t.size() - 1: if h < t[i + 1][0]: return remap(h, t[i][0], t[i + 1][0], t[i][1], t[i + 1][1])
	return t[0][1]
static func janelas(h: float) -> float: return _tabela(JANELAS, h)
static func montras(h: float) -> float: return _tabela(MONTRAS, h)

## chamada uma vez, ao abrir o mapa. Sem os ficheiros de povoar.py o jogo abre na mesma, sem a luz calculada nem o recheio
static func abrir(m: Mundo) -> void:
	var f := FileAccess.get_file_as_bytes(m.pasta + "/luz_rua.bin"); var img: Image
	if f.size():
		var b := f.slice(4).decompress(f.decode_s32(0), FileAccess.COMPRESSION_GZIP); img = Image.create_from_data(b.decode_s32(0), b.decode_s32(4), false, Image.FORMAT_RGBA8, b.slice(8))
	else: img = Image.create_empty(4, 4, false, Image.FORMAT_RGBA8)
	RenderingServer.global_shader_parameter_set("luz_rua", ImageTexture.create_from_image(img)); RenderingServer.global_shader_parameter_set("luz_rua_caixa", Vector4(m.org.x, m.org.y, 1.0 / m.med.x, 1.0 / m.med.y))
	var j = JSON.parse_string(FileAccess.get_file_as_string(m.pasta + "/rua.json")) if FileAccess.file_exists(m.pasta + "/rua.json") else {}
	for c in j.get("carros", []): c.t = "carro"; m.info["adereços"].append(c)
## um ponto de luz por candeeiro, para se verem as terras ao longe: uma so chamada de desenho
static func pontos(m: Mundo) -> void:
	var q := QuadMesh.new(); q.material = m.sh("brilho"); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = q; var l: Array = m.info["adereços"].filter(func(a): return a.t == "candeeiro"); mm.instance_count = l.size()
	for i in l.size(): mm.set_instance_transform(i, Transform3D(Basis(), m.candeeiros[i])); mm.set_instance_color(i, QUENTE if l[i].has("b") else BRANCA)
	m.brilho = MultiMeshInstance3D.new(); m.brilho.multimesh = mm; m.brilho.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; m.brilho.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.brilho.custom_aabb = AABB(Vector3(m.org.x, -100, m.org.y), Vector3(m.med.x, 900, m.med.y)); m.brilho.visible = false; m.add_child(m.brilho)
	for i in LUZES:
		var z := SpotLight3D.new(); z.rotation.x = -PI / 2; z.spot_range = 17; z.spot_angle = 70; z.spot_attenuation = .7; z.light_energy = 0; z.visible = false; z.light_volumetric_fog_energy = 1.5; z.light_cull_mask = 0xFFFFF & ~(FIXO | 4); z.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; m.add_child(z); m.luzes.append(z)

static var _hora := -1.0
static func passo(m: Mundo, pos: Vector3, nt: float) -> void:
	var p := m.get_parent(); var h: float = p.hora if p and "hora" in p else 22.0
	if absf(h - _hora) > .01 or absf(nt - m.noite) > .01 or m.noite < 0:
		_hora = h; RenderingServer.global_shader_parameter_set("serao", janelas(h)); RenderingServer.global_shader_parameter_set("montras", montras(h)); lojas(m, h, nt)
		for c: Node3D in m.get_tree().get_nodes_in_group("carro_hora"): _carro(c, h, pos)
	m.noite = nt; RenderingServer.global_shader_parameter_set("noite", nt); m.brilho.visible = nt > .02
	if nt < .02:
		for l in m.luzes: l.visible = false
		return
	var q := []
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for c: Vector3 in m.cand_bloco.get(Vector2i(floori(pos.x / 256) + dx, floori(pos.z / 256) + dz), []):
				var d := c.distance_squared_to(pos); if d < 14400: q.append([d, c])
	q.sort_custom(func(a, b): return a[0] < b[0])
	for i in m.luzes.size():
		var l := m.luzes[i]; l.visible = i < q.size()
		if l.visible: l.global_position = q[i][1]; l.light_color = BRANCA if m.cand_branca.has(q[i][1]) else QUENTE; l.light_energy = nt * 6.0 * clampf(1.6 - sqrt(q[i][0]) / 75.0, 0, 1)
## letreiros e luz a porta das lojas: acesos no horario de cada uma, com uma luz de presenca depois de fechar
static func lojas(m: Mundo, h: float, nt: float) -> void:
	for o in m.get_tree().get_nodes_in_group("luz_loja"): acende(o, h, nt)
static func acende(o: OmniLight3D, h: float, nt: float) -> void:
	var k: float = Horarios.luz(o.get_meta("loja"), h) if o.has_meta("loja") else 1.0; o.light_energy = nt * 1.6 * k; o.visible = nt > .02 and k > .2
	if o.has_meta("letreiro"): (o.get_meta("letreiro") as GeometryInstance3D).set_instance_shader_parameter("aceso", k)
## os carros das casas saem durante o dia e os das compras a noite. So mudam longe do jogador, para ninguem os ver aparecer
static func ca_esta(quando: String, h: float) -> bool: return quando == "" or (quando == "noite") == (h < 8.2 or h >= 18.6)
static func _carro(c: Node3D, h: float, pos: Vector3) -> void:
	var v := ca_esta(c.get_meta("quando"), h)
	if v == c.visible or c.global_position.distance_squared_to(pos) < 14400: return
	c.visible = v; for b in c.find_children("*", "CollisionShape3D", true, false): b.disabled = not v
