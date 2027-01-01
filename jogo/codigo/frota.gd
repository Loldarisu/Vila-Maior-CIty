class_name Frota extends RefCounted
## Os carros do transito e dos estacionados: modelos reais em versao leve (tools/build_frota.py), cores, condutor e luzes.
## Um so material e duas imagens para todos. Ate aos 65 m cada carro tem a malha completa; dai para a frente, uma simples ja com as rodas.
const PASTA := "res://carros/transito/"
const PERTO := 65.0      # metros
## cor e quanto e metalizada, com o peso de cada uma: as que mais se veem em Portugal sao branco, cinzentos e preto
const CORES := [[Color(.74, .74, .73, 0), 24], [Color(.47, .48, .49, .9), 20], [Color(.15, .155, .165, .9), 16], [Color(.018, .018, .02, .5), 17], [Color(.025, .06, .17, .7), 7], [Color(.05, .16, .36, .7), 4], [Color(.36, .018, .02, .1), 6], [Color(.14, .012, .02, .6), 2], [Color(.36, .33, .27, .8), 3], [Color(.03, .09, .06, .6), 2], [Color(.20, .27, .30, .8), 2], [Color(.62, .17, .03, .5), 1]]
const COR_TRABALHO := [[Color(.76, .76, .75, 0), 78], [Color(.47, .48, .49, .7), 12], [Color(.03, .10, .30, .1), 4], [Color(.15, .155, .165, .8), 4], [Color(.40, .02, .02, 0), 2]]
static var lista: Array = []; static var malhas := {}; static var mat: ShaderMaterial; static var mat_brilho: ShaderMaterial; static var _brilhos := {}

static func preparar() -> void:
	if lista.size(): return
	lista = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "frota.json")); var cena: Node3D = load(PASTA + "frota.glb").instantiate()
	for m in cena.find_children("*", "MeshInstance3D", true, false): malhas[String(m.name)] = m.mesh
	cena.free(); mat = ShaderMaterial.new(); mat.shader = load("res://shaders/frota.gdshader"); mat.set_shader_parameter("imagem", load(PASTA + "frota_cor.png")); mat.set_shader_parameter("forma", load(PASTA + "frota_forma.png"))
	mat_brilho = ShaderMaterial.new(); mat_brilho.shader = load("res://shaders/frota_brilho.gdshader")
static func indice(id: String) -> int:
	for i in lista.size(): if lista[i].id == id: return i
	return 0
static func carrinha(i: int) -> bool: return lista[i].tipo == "carrinha"
static func _sorte(r: RandomNumberGenerator, pesos: Array) -> int: return r.rand_weighted(PackedFloat32Array(pesos))
## um modelo ao acaso, mais vezes os que mais se veem. 'van': so carrinhas (1), so ligeiros (0) ou todos (-1)
static func sortear(r: RandomNumberGenerator, van := -1) -> int:
	preparar(); var pesos := lista.map(func(f): return 0.0 if van >= 0 and (f.tipo == "carrinha") != (van == 1) else float(f.peso)); return maxi(_sorte(r, pesos), 0)
static func cor(r: RandomNumberGenerator, i: int) -> Color:
	var l: Array = COR_TRABALHO if lista[i].cores == "trabalho" else CORES; return l[_sorte(r, l.map(func(x): return x[1]))][0]
static func medidas(i: int) -> Vector3: var f: Dictionary = lista[i]; return Vector3(f.largo, f.alto, f.cauda - f.nariz)
static func _malha(m: Mesh, pai: Node3D) -> MeshInstance3D:
	var n := MeshInstance3D.new(); n.mesh = m; n.material_override = mat; n.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; pai.add_child(n); return n
## veste um corpo. Parado: uma malha com as rodas, mais a de longe. A andar: carrocaria, quatro rodas soltas e a de longe. Devolve {casca, rodas}
static func vestir(pai: Node3D, rodas_em: Node3D, i: int, c: Color, chapa: int, anda: bool) -> Dictionary:
	preparar(); var f: Dictionary = lista[i]; var id: String = f.id; var b := _malha(malhas[id if anda else id + "_parado"], pai); var rs: Array[Node3D] = []
	if anda:
		for k in 4: var r := _malha(malhas[id + ("_rd" if k % 2 else "_re")], rodas_em); r.position = Vector3(f.via * (.5 if k % 2 else -.5), f.raio, f.frente if k < 2 else f.tras); r.visibility_range_end = PERTO; r.visibility_range_end_margin = 3; rs.append(r)
	b.visibility_range_end = PERTO; b.visibility_range_end_margin = 3
	var l := _malha(malhas[id + "_longe"], b); l.visibility_range_begin = PERTO; l.visibility_range_begin_margin = 3; l.visibility_range_end = 0.0 if anda else 300.0
	b.set_meta("frota", i); parametro(b, "cor", c); parametro(b, "quem", Vector2(chapa % 16, 1 if anda else 0)); return {casca = b, rodas = rs}
static func parametro(b: MeshInstance3D, nome: String, v: Variant) -> void:
	b.set_instance_shader_parameter(nome, v)
	for l in b.get_children(): if l is MeshInstance3D: l.set_instance_shader_parameter(nome, v)
## a carrocaria de um corpo ja vestido
static func casca(no: Node) -> MeshInstance3D:
	for f in no.get_children():
		if f.has_meta("frota"): return f
		var g := casca(f) if f.get_child_count() else null
		if g: return g
	return null
static func pintar(no: Node, c: Color) -> void: var b := casca(no); if b: parametro(b, "cor", c)
## clarao dos farois e dos farolins, visto de longe; so se acende de noite. 'b' e a carrocaria
static func brilho(b: MeshInstance3D) -> MeshInstance3D:
	var i: int = b.get_meta("frota"); var f: Dictionary = lista[i]
	if not _brilhos.has(i):
		var v := PackedVector3Array(); var u := PackedVector2Array(); var n := PackedVector3Array(); var ix := PackedInt32Array()
		for t in 2: for s in [-1.0, 1.0]:
			var q: Array = f.farolim if t else f.farol; var p := Vector3(s * q[0], q[1], f.cauda - .02 if t else f.nariz + .06); var k := v.size()
			for e in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]: v.append(p); u.append(e); n.append(Vector3(0, 0, 1 if t else -1))
			ix.append_array([k, k + 1, k + 2, k, k + 2, k + 3])
		var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = u; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_INDEX] = ix; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); _brilhos[i] = m
	var g := MeshInstance3D.new(); g.name = "brilho"; g.mesh = _brilhos[i]; g.material_override = mat_brilho; g.extra_cull_margin = 1; g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; g.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; g.visible = false; b.add_child(g); return g
## x medios, y travao, z pisca (negativo = esquerda)
static func luzes(b: MeshInstance3D, v: Vector3) -> void: parametro(b, "luz", v); var g := b.get_node_or_null("brilho"); if g: g.visible = v.x > .05
