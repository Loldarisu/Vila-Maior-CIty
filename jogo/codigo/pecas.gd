class_name Pecas
## Pecas da garagem: ailerons, para-choques, saias e peliculas dos vidros. So muda o aspeto, a fisica e as caixas de colisao ficam as do carro.
## As malhas vem de tools/build_pecas.py, feitas a medida de cada carrocaria (<carro>/pecas.glb), e juntam-se numa so para custarem poucas chamadas de desenho.
## As gravacoes guardam o indice do modelo e do acabamento: acrescentar so no fim. 'no' vazio = de origem; "-" = tira a asa de origem e nao poe outra.
const TIPOS := [
	{id = "aileron", n = "Aileron", itens = [
		{n = "De origem", no = "", preco = 0, nivel = 1}, {n = "Sem aileron", no = "-", preco = 0, nivel = 1}, {n = "Discreto", no = "aileron_1", preco = 300, nivel = 1, ac = 0},
		{n = "Rua", no = "aileron_2", preco = 650, nivel = 2, ac = 0}, {n = "Competição", no = "aileron_3", preco = 1600, nivel = 4, ac = 2}, {n = "Duplo", no = "aileron_4", preco = 1250, nivel = 3, ac = 0}]},
	{id = "frente", n = "Frente", itens = [
		{n = "De origem", no = "", preco = 0, nivel = 1}, {n = "Lábio", no = "frente_1", preco = 350, nivel = 1, ac = 1}, {n = "Rua", no = "frente_2", preco = 1100, nivel = 2, ac = 0}, {n = "Competição", no = "frente_3", preco = 2100, nivel = 4, ac = 0}]},
	{id = "saias", n = "Saias", itens = [
		{n = "De origem", no = "", preco = 0, nivel = 1}, {n = "Lâmina", no = "saias_1", preco = 300, nivel = 1, ac = 1}, {n = "Rua", no = "saias_2", preco = 750, nivel = 2, ac = 0}, {n = "Competição", no = "saias_3", preco = 1400, nivel = 4, ac = 0}]},
	{id = "tras", n = "Traseira", itens = [
		{n = "De origem", no = "", preco = 0, nivel = 1}, {n = "Difusor", no = "tras_1", preco = 400, nivel = 1, ac = 1}, {n = "Rua", no = "tras_2", preco = 1000, nivel = 2, ac = 0}, {n = "Competição", no = "tras_3", preco = 1900, nivel = 4, ac = 0}]},
	{id = "vidros", n = "Vidros", itens = [      # cor, metal, rugosidade
		{n = "De origem", preco = 0, nivel = 1, v = [Color(.050, .062, .060), 0.0, .03]}, {n = "Fumado leve", preco = 120, nivel = 1, v = [Color(.017, .019, .021), 0.0, .04]}, {n = "Fumado escuro", preco = 200, nivel = 1, v = [Color(.0025, .0025, .003), 0.0, .09]},
		{n = "Azul", preco = 260, nivel = 2, v = [Color(.03, .12, .36), .75, .07]}, {n = "Bronze", preco = 260, nivel = 2, v = [Color(.34, .17, .06), .75, .07]}, {n = "Espelhado", preco = 420, nivel = 3, v = [Color(.60, .63, .66), .95, .05]}]}]
## acabamentos das pecas de carrocaria: nome e preco de mudar depois (na compra vem incluido)
const ACAB := [["Cor do carro", 0], ["Preto brilhante", 100], ["Carbono", 250]]
const PASTA := "res://carros/pecas/"
static var _malhas := {}; static var _tirar := {}; static var _mats := {}

static func vazio() -> Array: return [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]      # modelo e acabamento de cada tipo, pela ordem de TIPOS
static func pasta(carro: Carro) -> String: return String(carro.d.modelo).get_base_dir()
## carros que ja saem da fabrica com asa: so nesses faz sentido "Sem aileron"
static func tem_asa(carro: Carro) -> bool: return carro.asas.size() > 0 or pasta(carro).get_file() in ["w176", "r34", "lancia"]

## monta o conjunto v no carro
static func montar(carro: Carro, v: Array) -> void:
	var ext: MeshInstance3D = carro.malha; var pst := pasta(carro); var velho := ext.get_node_or_null("pecas"); var grupos := {}
	if velho: ext.remove_child(velho); velho.queue_free()
	for t in 4:
		var no: String = TIPOS[t].itens[v[t * 2]].no
		if no in ["", "-"]: continue
		var m: Mesh = _malha(pst, no)
		for s in m.get_surface_count(): _juntar(grupos, "preto" if m.surface_get_material(s).resource_name == "preto" else "cor%d" % v[t * 2 + 1], m.surface_get_arrays(s))
	if grupos.size():
		var ks := grupos.keys(); var mi := MeshInstance3D.new(); mi.name = "pecas"; mi.mesh = _com_niveis(ks.map(func(k): return grupos[k]), ks.map(func(k): return material(k, carro))); mi.layers = 2; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; ext.add_child(mi)
	var sai: bool = v[0] > 0
	for a in carro.asas: a.visible = not sai
	if sai != carro.sem_asa: carro.sem_asa = sai; ext.mesh = _sem_asa(carro.malha_orig, pst.get_file()) if sai else carro.malha_orig; carro.vestir_exterior()
	_vidro(carro, v[8])

static func _vidro(carro: Carro, i: int) -> void:
	if not carro.mats.has("vidro"): return
	var q: Array = TIPOS[4].itens[i].v; var m: StandardMaterial3D = carro.mats.vidro; m.albedo_color = q[0]; m.metallic = q[1]; m.roughness = q[2]
static func _malha(pst: String, no: String) -> Mesh:
	if not _malhas.has(pst):
		var cena: Node = load(pst + "/pecas.glb").instantiate(); _malhas[pst] = {}
		for mi in cena.find_children("*", "MeshInstance3D", true, false): _malhas[pst][String(mi.name)] = mi.mesh
		cena.free()
	return _malhas[pst][no]
static func _juntar(g: Dictionary, k: String, a: Array) -> void:
	if not g.has(k): var n := []; n.resize(Mesh.ARRAY_MAX); n[Mesh.ARRAY_VERTEX] = PackedVector3Array(); n[Mesh.ARRAY_NORMAL] = PackedVector3Array(); n[Mesh.ARRAY_TEX_UV] = PackedVector2Array(); n[Mesh.ARRAY_INDEX] = PackedInt32Array(); g[k] = n
	var d: Array = g[k]; var o: int = d[Mesh.ARRAY_VERTEX].size(); var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX].duplicate()
	for i in ix.size(): ix[i] += o
	for q in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV]: d[q].append_array(a[q])
	d[Mesh.ARRAY_INDEX].append_array(ix)

## posicoes em milimetros; com .2 mm de folga, porque a importacao comprime os vertices
static func _vertices(corpo: String, mat: String) -> Dictionary:
	var r := {}
	for q in _tirar[corpo][mat]:
		for i in 8: r[Vector3i((Vector3(q[0], q[1], q[2]) + Vector3(.2 if i & 1 else -.2, .2 if i & 2 else -.2, .2 if i & 4 else -.2)).round())] = 1
	return r
## a carrocaria sem a asa (e a antena) de origem: saem os triangulos feitos so com vertices de tirar.json. Os vertices ficam, para as amolgadelas se poderem transpor
static func _sem_asa(orig: Mesh, corpo: String) -> Mesh:
	if _tirar.is_empty(): _tirar = JSON.parse_string(FileAccess.get_file_as_string(PASTA + "tirar.json"))
	var cx: Dictionary = _tirar.get(corpo, {})
	if cx.is_empty(): return orig
	var ar := []; var ms := []
	for s in orig.get_surface_count():
		var a := orig.surface_get_arrays(s); var mt := orig.surface_get_material(s)
		if mt and cx.has(mt.resource_name):
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]; var fica := PackedInt32Array(); var em := PackedByteArray(); em.resize(v.size())
			var sai := _vertices(corpo, mt.resource_name)
			for i in v.size(): em[i] = int(sai.has(Vector3i((v[i] * 1000).round())))
			for i in range(0, ix.size(), 3):
				if em[ix[i]] + em[ix[i + 1]] + em[ix[i + 2]] < 3: fica.append(ix[i]); fica.append(ix[i + 1]); fica.append(ix[i + 2])
			a[Mesh.ARRAY_INDEX] = fica if fica.size() else PackedInt32Array([0, 0, 0])
		ar.append(a); ms.append(mt)
	return _com_niveis(ar, ms)
## malha com niveis de pormenor, como as importadas: sem eles as sombras desenhavam a carrocaria inteira varias vezes
static func _com_niveis(ar: Array, ms: Array) -> ArrayMesh:
	var m := ImporterMesh.new()
	for i in ar.size(): m.add_surface(Mesh.PRIMITIVE_TRIANGLES, ar[i], [], {}, ms[i])
	m.generate_lods(60, 25, []); return m.get_mesh()

static func material(k: String, carro: Carro = null) -> StandardMaterial3D:
	if k == "cor0" and carro:      # segue a pintura do carro; sem a decoracao, que no Lancia e uma textura
		if not carro.mats.has("peca_cor"): var c: StandardMaterial3D = carro.mats.pintura.duplicate(); c.albedo_texture = null; carro.mats.peca_cor = c
		return carro.mats.peca_cor
	if _mats.has(k): return _mats[k]
	var m := StandardMaterial3D.new(); _mats[k] = m
	match k:
		"preto": m.albedo_color = Color(.012, .012, .013); m.roughness = .55
		"cor2": m.albedo_texture = load(PASTA + "carbono.png"); m.uv1_scale = Vector3(22, 22, 1); m.roughness = .32; m.clearcoat_enabled = true; m.clearcoat = 1; m.clearcoat_roughness = .04
		_: m.albedo_color = Color(.008, .008, .009); m.roughness = .16; m.metallic = .2; m.clearcoat_enabled = true; m.clearcoat = 1; m.clearcoat_roughness = .03
	return m
## triangulo com o mesmo formato das pecas, para o ecra de carregamento (ver aquecer.gd)
static func amostra() -> Array:
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-9, 0, 0), Vector3(9, 0, 0), Vector3(0, 9, 0)]); a[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK]); a[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN]); a[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 1]); return a
