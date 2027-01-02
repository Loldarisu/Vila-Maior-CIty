class_name Mundo extends Node3D
## Carrega um mapa produzido por tools/build_map.py e faz o streaming dos blocos de 256 m.

const SOLIDOS := ["tabuleiro", "betao", "fachada", "anexo", "nave", "igreja", "muro_pedra", "muro_reboco", "passeio", "lancil", "relva"]
const DETALHES := ["detalhe", "gradil", "chapa", "mobil", "placas", "lancil"]       # so se desenham de perto
const CHAO := ["asfalto", "terra", "paralelo", "passeio", "relva", "agua"]      # rente ao terreno: nao faz sombra que se veja e desenha-la nas quatro sombras do sol era trabalho perdido
const RENTE := ["marcas", "tampas"]       # pintado no chao: sem sombra e, alem de ALCANCE_RENTE, mais fino do que um ponto do ecra
const GRUPOS := ["solidos", "outros", "detalhes", "chao", "rente"]
const COLISAO := ["gradil", "chapa", "mobil", "rail"]       # alem dos solidos
const ALCANCE_DET := 300.0
const ALCANCE_RENTE := 450.0
const ALCANCE_ARV := 95.0
const DESCE_SOMBRA := .25      # a malha do terreno que faz sombra e mais grossa: fica um pouco abaixo, para nao manchar a que se ve

var pasta := ""
var info := {}
var estradas: Array = []
var tam := 4096
var n := 2049             # pontos por linha da grelha de alturas (2 m entre pontos)
var nz := 2049            # linhas da grelha
var org := Vector2i(-2048, -2048)      # canto noroeste das grelhas: igual ao do quadrado, a nao ser que haja faixas coladas (tools/faixas.py)
var med := Vector2i(4096, 4096)        # largura e altura das grelhas, em metros
var rio: Array = []      # retangulo onde ha o Douro e o nivel da agua: [x0, z0, x1, z1, y]
var rios: Array = []      # todos os retangulos com agua funda, o do Douro incluido: quem la cair volta a estrada
var zonas: Array[Rect2] = []           # o quadrado e as faixas, cada um a avancar por dentro dos vizinhos para a emenda nao contar como limite
var ha_bloco := {}                     # blocos de 256 m que existem
var alt: PackedFloat32Array
var sup: PackedByteArray
var mats := {}
var blocos := {}          # Vector2i -> Dictionary
var pedidos := {}
var prontos: Array = []; var fila: Array = []
var trinco := Mutex.new()
var mat_terreno: ShaderMaterial; var mat_hor: ShaderMaterial
var malhas_lod: Array[ArrayMesh] = []
var arv_malhas: Array[ArrayMesh] = []
var arv_sombra: Array[ArrayMesh] = []      # as mesmas arvores com um terco dos triangulos, so para as sombras
var arv_ext: Array = []
var imp_malha: ArrayMesh
var mat_arv: ShaderMaterial
var mat_imp: ShaderMaterial
var livres := PackedVector3Array()      # x, z e raio dos sitios sem arvores (locais.gd)
var erva: MultiMeshInstance3D
var raio := 1300.0:
	set(v):
		raio = v
		if mat_hor: mat_hor.set_shader_parameter("raio", v - 20)
var candeeiros: Array[Vector3] = []
var cand_bloco := {}       # candeeiros por quadrado de 256 m
var luzes: Array[SpotLight3D] = []      # so para o que se mexe: o chao e as casas tem a luz calculada (noite.gd)
var cand_branca := {}; var brilho: MultiMeshInstance3D
var adereços_bloco := {}
var malha_cand: ArrayMesh
var malha_cand_b: ArrayMesh       # candeeiro em poste de betao, das ruas de casas
var malha_madeira: ArrayMesh
var malha_poste: ArrayMesh
var malha_torre: ArrayMesh
var relogio := 0.0
var noite := 0.0
var grelha_estr := {}

func tex(nome: String) -> Texture2D: return load("res://texturas/%s.png" % nome)

func sh(ficheiro: String, par := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/%s.gdshader" % ficheiro)
	for k in par: m.set_shader_parameter(k, par[k])
	return m

func abrir(p: String) -> void:
	pasta = p
	info = JSON.parse_string(FileAccess.get_file_as_string(p + "/mapa.json"))
	estradas = JSON.parse_string(FileAccess.get_file_as_string(p + "/estradas.json"))
	tam = int(info.tamanho); _zonas(); n = med.x / 2 + 1; nz = med.y / 2 + 1
	var b := FileAccess.get_file_as_bytes(p + "/alturas.f32"); alt = b.to_float32_array()
	sup = FileAccess.get_file_as_bytes(p + "/superficie.u8")
	var reb := FileAccess.get_file_as_bytes(p + "/rebaixo.u8"); livres = Locais.zonas_livres(info); Locais.preparar_chao(info, estradas, org, med, reb, sup)
	RenderingServer.global_shader_parameter_set("alturas", ImageTexture.create_from_image(Image.create_from_data(n, nz, false, Image.FORMAT_RF, b)))
	RenderingServer.global_shader_parameter_set("rebaixo", ImageTexture.create_from_image(Image.create_from_data(n, nz, false, Image.FORMAT_RG8, reb)))
	RenderingServer.global_shader_parameter_set("coberto", load(p + "/coberto.png"))
	Noite.abrir(self); _ler_quintais(); _materiais(); _malhas_terreno(); Lombas.desenhar(self); _horizonte(); _arvores(); _adereços(); _indice_estradas()

## o quadrado do mapa e as faixas coladas a ele. A mesma conta esta em tools/faixas.py (estica)
func _zonas() -> void:
	rio = info.get("rio", []); rios = info.get("rios", []).duplicate(); if rio.size() > 4: rios.append(rio)
	var m := tam * .5; var l: Array[Rect2] = [Rect2(-m, -m, tam, tam)]; for f in info.get("faixas", []): l.append(Rect2(f[0], f[1], f[2] - f[0], f[3] - f[1]))
	var o: Array = info.get("origem", [-tam / 2, -tam / 2]); var d: Array = info.get("medida", [tam, tam]); org = Vector2i(int(o[0]), int(o[1])); med = Vector2i(int(d[0]), int(d[1])); zonas = []; ha_bloco = {}
	var tem := func(p: Vector2) -> bool: return l.any(func(r): return r.has_point(p))
	for r in l:
		var e := [240.0, 240.0, 240.0, 240.0]
		for z in range(int(r.position.y) + 1, int(r.end.y), 16):
			if not tem.call(Vector2(r.position.x - 1, z)): e[0] = 0.0
			if not tem.call(Vector2(r.end.x + 1, z)): e[2] = 0.0
		for x in range(int(r.position.x) + 1, int(r.end.x), 16):
			if not tem.call(Vector2(x, r.position.y - 1)): e[1] = 0.0
			if not tem.call(Vector2(x, r.end.y + 1)): e[3] = 0.0
		zonas.append(r.grow_individual(e[0], e[1], e[2], e[3])); var a := bloco_em(r.position.x + 1, r.position.y + 1); var b := bloco_em(r.end.x - 1, r.end.y - 1)
		for x in range(a.x, b.x + 1): for z in range(a.y, b.y + 1): ha_bloco[Vector2i(x, z)] = true
func bloco_em(x: float, z: float) -> Vector2i: return Vector2i(floori((x + tam * .5) / 256), floori((z + tam * .5) / 256))
## o ponto do mapa mais perto de q, a 'folga' metros do limite
func para_dentro(q: Vector2, folga: float) -> Vector2:
	var m := q; var d := INF
	for r in zonas: var c := q.clamp(r.position + Vector2.ONE * folga, r.end - Vector2.ONE * folga); if c.distance_squared_to(q) < d: d = c.distance_squared_to(q); m = c
	return m

## patios e relvados medidos (1 m por ponto): os shaders do terreno e da erva procuram no indice o quadrado de 112 m e leem-no no mosaico
var quintais: Texture2D; var quintais_i: Texture2D; var quintal := Vector4.ZERO; var quintal_m := Vector4.ONE
func _ler_quintais() -> void:
	var img := Image.create_empty(4, 4, false, Image.FORMAT_RGBA8); var ind := Image.create_empty(1, 1, false, Image.FORMAT_RGB8); quintal = Vector4.ZERO; quintal_m = Vector4.ONE
	if FileAccess.file_exists(pasta + "/quintais_indice.u8"):
		var q: Array = JSON.parse_string(FileAccess.get_file_as_string(pasta + "/quintais.json")); var t := int(q[6] + 2 * q[7]); quintal = Vector4(q[0], q[1], q[2], q[3]); quintal_m = Vector4(1.0 / (q[4] * t), 1.0 / (q[5] * t), q[6], q[7])
		img = Image.create_from_data(int(q[4]) * t, int(q[5]) * t, false, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes(pasta + "/quintais.u8")); img.generate_mipmaps(); ind = Image.create_from_data(int(q[2]), int(q[3]), false, Image.FORMAT_RGB8, FileAccess.get_file_as_bytes(pasta + "/quintais_indice.u8"))
	quintais = ImageTexture.create_from_image(img); quintais_i = ImageTexture.create_from_image(ind)
func _materiais() -> void:
	var r := tex("ruido"); var aux := tex("asfalto_aux"); var ga := tex("granito_a"); var gn := tex("granito_n")
	mat_terreno = sh("terreno", {relva_a = tex("f_relva_a"), relva_n = tex("f_relva_n"), relva2_a = tex("f_relva2_a"), mata_a = tex("f_mata_a"), mata_n = tex("f_mata_n"), campo_a = tex("f_campo_a"), campo_n = tex("f_campo_n"), berma_a = tex("f_berma_a"), berma_n = tex("f_berma_n"), rocha_a = tex("f_rocha_a"), pav_a = tex("f_betao_a"), calcada_a = tex("f_paralelo_a"), blocos_a = tex("f_blocos_a"), lajetas_a = tex("f_lajetas_a"), quintais = quintais, quintais_i = quintais_i, quintal = quintal, quintal_m = quintal_m, ruido = r, origem = Vector2(org), medida = Vector2(med)})
	var estr := func(t, a, nn, e): return sh("estrada", {tipo = t, alb = tex(a), nrm = tex(nn), aux = aux, ruido = r, berma_a = tex("f_berma_a"), escala = e})
	mats.asfalto = estr.call(1, "f_asfalto_a", "f_asfalto_n", 3.0); mats.tabuleiro = mats.asfalto
	mats.paralelo = estr.call(2, "f_paralelo_a", "f_paralelo_n", 1.6); mats.terra = estr.call(3, "f_saibro_a", "f_saibro_n", 2.7)
	mats.passeio = estr.call(4, "f_paralelo_a", "f_paralelo_n", 0.95); mats.passeio.set_shader_parameter("alb2", tex("f_blocos_a")); mats.passeio.set_shader_parameter("nrm2", tex("f_blocos_n")); mats.passeio.set_shader_parameter("alb3", tex("f_lajetas_a")); mats.passeio.set_shader_parameter("nrm3", tex("f_lajetas_n")); mats.lancil = estr.call(5, "f_betao_a", "f_betao_n", 3.0); mats.betao = mats.lancil
	mats.marcas = sh("marcas", {ruido = r, aux = aux})
	var casa := {ruido = r, granito_a = ga, granito_n = gn, reboco_a = tex("f_reboco_a"), reboco_n = tex("f_reboco_n"), reboco2_a = tex("f_reboco2_a"), pedra_a = tex("f_pedra_a"), pedra_n = tex("f_pedra_n"), azulejo = tex("azulejo")}; mats.fachada = sh("casa", casa)
	mats.detalhe = sh("detalhe", {ruido = r}); mats.chapa = mats.detalhe; mats.mobil = mats.detalhe; mats.rail = sh("detalhe", {ruido = r}); mats.rail.shader = mats.rail.shader.duplicate(); mats.rail.shader.code = mats.rail.shader.code.replace("cull_back", "cull_disabled"); mats.placas = sh("placas", {atlas = load(pasta + "/placas.png")})
	for i in range(1, 6): mats[["", "anexo", "nave", "igreja", "muro_reboco", "beiral"][i]] = sh("edificio", {tipo = i, ruido = r, granito_a = ga, granito_n = gn, reboco_a = tex("f_reboco_a"), reboco_n = tex("f_reboco_n"), reboco2_a = tex("f_reboco2_a")})
	mats.telhado = sh("simples", {alb = tex("f_telha_a"), nrm = tex("f_telha_n"), ruido = r, escala = Vector2(3.4, 3.4), ganho = 0.55, relevo = 1.2, rug = 1.0, cor_real = 1.0})
	mats.relva = sh("simples", {alb = tex("f_relva_a"), nrm = tex("f_relva_n"), ruido = r, escala = Vector2(3.1, 3.1), musgo = .3, ganho = .9, rug = 1.0})
	mats.muro_pedra = sh("simples", {alb = tex("f_pedra_a"), nrm = tex("f_pedra_n"), ruido = r, escala = Vector2(2.2, 2.2), musgo = 0.8, ganho = 1.25, relevo = 1.2, rug = 1.0})
	mats.cobertura = sh("simples", {alb = tex("f_betao_a"), nrm = tex("f_betao_n"), ruido = r, escala = Vector2(3, 3), ganho = 1.6})
	mats.metal = sh("simples", {alb = tex("telha_a"), nrm = tex("telha_n"), ruido = r, escala = Vector2(3, 90), rug = 0.45, metal = 0.5, ganho = 0.8, musgo = 0.15, relevo = 0.4})
	var t := StandardMaterial3D.new(); t.albedo_color = Color(0.17, 0.165, 0.155); t.metallic = 0.25; t.roughness = 0.75; mats.tampas = t
	Recheio.materiais(self); mats.agua = sh("agua", {ruido = r}); mats.cabos = sh("cabos"); mats.grade = sh("grade"); mats.gradil = mats.grade
	mat_arv = sh("arvore", {folha = tex("folhagem"), casca0 = tex("casca0"), casca1 = tex("casca1"), casca2 = tex("casca2"), ruido = r, alcance = ALCANCE_ARV})
	mat_imp = sh("impostor", {tex = tex("impostores"), alcance = ALCANCE_ARV, fim = 1500.0})

func _malhas_terreno() -> void:
	for passo: int in [2, 4, 8, 16]:
		var q := 256 / passo; var v := PackedVector3Array(); var u2 := PackedVector2Array(); var ix := PackedInt32Array()
		for j in q + 1:
			for i in q + 1: v.append(Vector3(i * passo - 128, 0, j * passo - 128)); u2.append(Vector2.ZERO)
		for j in q:
			for i in q:
				var a := j * (q + 1) + i; ix.append_array([a, a + 1, a + q + 1, a + 1, a + q + 2, a + q + 1])
		for lado in 4:       # saias que tapam fendas entre niveis de detalhe
			var base := v.size()
			for i in q + 1:
				var p: Vector3 = [Vector3(i * passo - 128, 0, -128), Vector3(128, 0, i * passo - 128), Vector3(128 - i * passo, 0, 128), Vector3(-128, 0, 128 - i * passo)][lado]
				v.append(p); u2.append(Vector2.ZERO); v.append(p); u2.append(Vector2.ONE)
			for i in q: var a := base + i * 2; ix.append_array([a, a + 1, a + 2, a + 2, a + 1, a + 3])
		var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = v; ar[Mesh.ARRAY_TEX_UV2] = u2; ar[Mesh.ARRAY_INDEX] = ix
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); m.surface_set_material(0, mat_terreno); malhas_lod.append(m)

func _horizonte() -> void:
	var img := Image.create_from_data(193, 193, false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(pasta + "/horizonte.f32"))
	var pm := PlaneMesh.new(); pm.size = Vector2(24000, 24000); pm.subdivide_width = 191; pm.subdivide_depth = 191
	mat_hor = sh("horizonte", {zonas = _zonas_sh(), quantas = zonas.size(), raio = raio - 20, h_longe = ImageTexture.create_from_image(img), ruido = tex("ruido"), agua = float(rio[4]) if rio.size() > 4 else -1000.0}); pm.material = mat_hor
	var mi := MeshInstance3D.new(); mi.mesh = pm; mi.custom_aabb = AABB(Vector3(-12000, -100, -12000), Vector3(24000, 1500, 24000)); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mi)

func _zonas_sh() -> PackedVector4Array:
	var v := PackedVector4Array(); for i in 8: var r: Rect2 = zonas[mini(i, zonas.size() - 1)]; v.append(Vector4(r.position.x, r.position.y, r.end.x, r.end.y))
	return v

func _ler_bin(p: String) -> Dictionary:
	var f := FileAccess.get_file_as_bytes(p)
	if f.is_empty(): return {}
	var raw := f.slice(4).decompress(f.decode_s32(0), FileAccess.COMPRESSION_GZIP); var hl := raw.decode_s32(0)
	return {h = JSON.parse_string(raw.slice(4, 4 + hl).get_string_from_utf8()), b = raw, o = 4 + hl}

func _sup_arrays(raw: PackedByteArray, o: int, nv: int, ni: int) -> Array:
	var ar := []; ar.resize(Mesh.ARRAY_MAX)
	ar[Mesh.ARRAY_VERTEX] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
	ar[Mesh.ARRAY_NORMAL] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
	ar[Mesh.ARRAY_TEX_UV] = raw.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
	ar[Mesh.ARRAY_TEX_UV2] = raw.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8
	ar[Mesh.ARRAY_COLOR] = raw.slice(o, o + nv * 16).to_color_array(); o += nv * 16
	ar[Mesh.ARRAY_INDEX] = raw.slice(o, o + ni * 4).to_int32_array(); return ar

func _arvores() -> void:
	var d := _ler_bin("res://texturas/arvores.bin"); var o: int = d.o; arv_ext = d.h.ext
	for s in d.h.s:
		var ar := _sup_arrays(d.b, o, s[1], s[2]); var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); m.surface_set_material(0, mat_arv); arv_sombra.append(_arvore_sombra(ar))
		o += int(s[1]) * 56 + int(s[2]) * 4; arv_malhas.append(m)
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-1, 0, 0), Vector3(1, 0, 0), Vector3(1, 1, 0), Vector3(-1, 1, 0)]); ar[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP]); ar[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
	imp_malha = ArrayMesh.new(); imp_malha.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); imp_malha.surface_set_material(0, mat_imp)
	# tufos de erva em redor da camara
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 2:
		var dx := Vector3(0.5, 0, 0) if k == 0 else Vector3(0, 0, 0.5)
		for q in [[-1, 0], [1, 0], [1, 1], [-1, 0], [1, 1], [-1, 1]]: st.set_normal(Vector3.UP); st.set_uv(Vector2(q[0] * .5 + .5, 1 - q[1])); st.add_vertex(dx * q[0] * 0.8 + Vector3(0, q[1] * 0.9, 0))
	var em := st.commit(); em.surface_set_material(0, sh("erva", {origem = Vector2(org), medida = Vector2(med), quintais = quintais, quintais_i = quintais_i, quintal = quintal, quintal_m = quintal_m, folha = tex("erva"), ruido = tex("ruido")}))
	erva = MultiMeshInstance3D.new(); erva.layers = 4; erva.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; erva.custom_aabb = AABB(Vector3(-60, -300, -60), Vector3(120, 900, 120)); erva.multimesh = MultiMesh.new(); erva.multimesh.transform_format = MultiMesh.TRANSFORM_3D; erva.multimesh.mesh = em; add_child(erva); erva.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; densidade_erva(150)

## arvore para as sombras: o tronco, sem os ramos finos, e os cartoes de folhas direitos (2 triangulos em vez de 4), sem o segundo cartao em metade dos tufos.
## Conta com a ordem de tools/build_vegetation.py: primeiro o tronco; cada tufo sao dois cartoes de 6 pontos seguidos
func _arvore_sombra(ar: Array) -> ArrayMesh:
	var v: PackedVector3Array = ar[Mesh.ARRAY_VERTEX].duplicate(); var uv: PackedVector2Array = ar[Mesh.ARRAY_TEX_UV]; var ix: PackedInt32Array = ar[Mesh.ARRAY_INDEX]; var q := PackedInt32Array(); var topo := -1; var tronco := true; var cartao := 0
	for t in range(0, ix.size(), 3):
		var a := mini(ix[t], mini(ix[t + 1], ix[t + 2]))
		if uv[ix[t]].x < -.5:
			if topo >= 0 and a > topo: tronco = false
			topo = maxi(topo, maxi(ix[t], maxi(ix[t + 1], ix[t + 2]))); if tronco: q.append_array([ix[t], ix[t + 1], ix[t + 2]])
		elif ix[t] > topo:      # primeiro triangulo de um cartao
			topo = maxi(topo, ix[t] + 5); cartao += 1; if cartao % 4 == 0: continue
			var b := ix[t]; var meio := (v[b] + v[b + 2] + v[b + 3] + v[b + 5]) / 4; for k in [0, 2, 3, 5]: v[b + k] = meio + (v[b + k] - meio) * 1.12
			q.append_array([b, b + 2, b + 5, b, b + 5, b + 3])
	var novo := {}; var n := []; n.resize(Mesh.ARRAY_MAX); var li := PackedInt32Array(); for i in q: if not novo.has(i): novo[i] = li.size(); li.append(i)
	for k in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_COLOR]:
		var de = v if k == Mesh.ARRAY_VERTEX else ar[k]; var x = de.duplicate(); x.resize(li.size()); for i in li.size(): x[i] = de[li[i]]
		n[k] = x
	for i in q.size(): q[i] = novo[q[i]]
	n[Mesh.ARRAY_INDEX] = q; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, n); m.surface_set_material(0, mat_arv); return m

func densidade_erva(lado: int) -> void:
	erva.visible = lado > 0
	if lado == 0: return
	var passo := 88.0 / lado; var buf := PackedFloat32Array(); buf.resize(lado * lado * 12)
	for i in lado * lado:
		var o := i * 12; buf[o] = 1; buf[o + 5] = 1; buf[o + 10] = 1; buf[o + 3] = (i % lado - lado / 2) * passo; buf[o + 11] = (i / lado - lado / 2) * passo
	erva.multimesh.instance_count = 0; erva.multimesh.instance_count = lado * lado; erva.multimesh.buffer = buf; erva.set_meta("passo", passo)

# ------------------------------------------------------------------ consultas ao terreno
func altura(x: float, z: float) -> float:
	var u := clampf((x - org.x) * 0.5, 0, n - 1.001); var v := clampf((z - org.y) * 0.5, 0, nz - 1.001)
	var j := int(u); var i := int(v); var fu := u - j; var fv := v - i; var k := i * n + j
	var b := alt[k + 1]; var c := alt[k + n]
	if fu + fv <= 1.0: var a := alt[k]; return a + (b - a) * fu + (c - a) * fv
	var d := alt[k + n + 1]; return d + (c - d) * (1 - fu) + (b - d) * (1 - fv)

## o carro esta dentro do Douro ou do Inha? So conta onde o chao fica debaixo de agua
func no_rio(p: Vector3) -> bool:
	for r in rios: if p.y < float(r[4]) - .3 and p.x > r[0] and p.z > r[1] and p.x < r[2] and p.z < r[3]: return true
	return false
func normal(x: float, z: float) -> Vector3:
	var u := clampf((x - org.x) * 0.5, 0, n - 1.001); var v := clampf((z - org.y) * 0.5, 0, nz - 1.001); var j := int(u); var i := int(v); var fu := u - j; var fv := v - i; var k := i * n + j; var a := alt[k]; var b := alt[k + 1]; var c := alt[k + n]; var d := alt[k + n + 1]
	return Vector3(-lerpf(b - a, d - c, fv), 2.0, -lerpf(c - a, d - b, fu)).normalized()

## zona onde comecam trabalhos e provas: 4 x 4 km a volta da partida, mesmo num mapa maior
func na_zona(x: float, z: float, folga: float) -> bool:
	return no_mapa(x, z, folga) and absf(x - float(info.partida[0])) < 2200 - folga and absf(z - float(info.partida[2])) < 2200 - folga
func no_mapa(x: float, z: float, folga: float) -> bool:
	for r in zonas: if x > r.position.x + folga and x < r.end.x - folga and z > r.position.y + folga and z < r.end.y - folga: return true
	return false
func superficie(x: float, z: float) -> int:
	var i := int(z - org.y); var j := int(x - org.x)
	return sup[i * med.x + j] if i >= 0 and j >= 0 and i < med.y and j < med.x else 0

func _indice_estradas() -> void:
	for i in estradas.size():
		var p: Array = estradas[i].p
		for k in p.size() - 1:
			var c := Vector2i(floori((p[k][0] + p[k + 1][0]) * .5 / 64.0), floori((p[k][2] + p[k + 1][2]) * .5 / 64.0))
			if not grelha_estr.has(c): grelha_estr[c] = []
			grelha_estr[c].append([i, k])

## Devolve {i, k, d, p, dir} do troco de estrada mais proximo.
## a estrada onde se pode conduzir mais perto de um ponto do mapa, por longe que esteja e sem contar a altura
func estrada_para(q: Vector2) -> Dictionary:
	q = para_dentro(q, 60); var m := {d = 1e9}
	for i in estradas.size():
		var e: Dictionary = estradas[i]; if e.c in ["pedestrian", "footway", "steps", "path", "cycleway"]: continue
		var p: Array = e.p
		for k in p.size() - 1:
			var a := Vector2(p[k][0], p[k][2]); var b := Vector2(p[k + 1][0], p[k + 1][2]); var c := Geometry2D.get_closest_point_to_segment(q, a, b); var d := c.distance_squared_to(q)
			if d < m.d and no_mapa(c.x, c.y, 59.9) and a.distance_squared_to(b) > .01: m = {d = d, i = i, k = k, c = c}
	if not m.has("i"): return {}
	var A: Array = estradas[m.i].p[m.k]; var B: Array = estradas[m.i].p[m.k + 1]; var va := Vector3(A[0], A[1], A[2]); var vb := Vector3(B[0], B[1], B[2]); var f := Vector2(A[0], A[2]).distance_to(m.c) / maxf(Vector2(A[0], A[2]).distance_to(Vector2(B[0], B[2])), .01)
	return {i = m.i, k = m.k, d = sqrt(m.d), p = va.lerp(vb, f), dir = Vector3(vb.x - va.x, 0, vb.z - va.z).normalized()}
func estrada_proxima(pos: Vector3, max_d := 60.0) -> Dictionary:
	var c := Vector2i(floori(pos.x / 64.0), floori(pos.z / 64.0)); var melhor := {d = max_d}
	for dx in range(-1, 2):
		for dz in range(-1, 2):
			for e in grelha_estr.get(c + Vector2i(dx, dz), []):
				var p: Array = estradas[e[0]].p; var a := Vector3(p[e[1]][0], p[e[1]][1], p[e[1]][2]); var b := Vector3(p[e[1] + 1][0], p[e[1] + 1][1], p[e[1] + 1][2])
				var q := Geometry3D.get_closest_point_to_segment(pos, a, b); var d := Vector2(q.x - pos.x, q.z - pos.z).length() + absf(q.y - pos.y) * .5
				if d < melhor.d: melhor = {i = e[0], k = e[1], d = d, p = q, dir = (b - a).normalized()}
	return melhor if melhor.has("i") else {}

# ------------------------------------------------------------------ aderecos (postes, candeeiros, sinais)
func _prim(st: SurfaceTool, m: Mesh, t: Transform3D, cor: Color) -> void:
	var a := m.surface_get_arrays(0); var v: PackedVector3Array = a[0]; var nn: PackedVector3Array = a[1]
	for i in a[Mesh.ARRAY_INDEX]: st.set_color(cor); st.set_normal((t.basis * nn[i]).normalized()); st.add_vertex(t * v[i])
func _cil(r0: float, r1: float, h: float, seg := 10) -> CylinderMesh: var c := CylinderMesh.new(); c.bottom_radius = r0; c.top_radius = r1; c.height = h; c.radial_segments = seg; c.rings = 0; return c
func _cx(s: Vector3) -> BoxMesh: var b := BoxMesh.new(); b.size = s; return b

func _adereços() -> void:
	var mv := StandardMaterial3D.new(); mv.vertex_color_use_as_albedo = true; mv.roughness = 0.8
	var lamp := ShaderMaterial.new(); lamp.shader = Shader.new(); lamp.shader.code = "shader_type spatial; global uniform float noite; void fragment(){ ALBEDO=vec3(0.75); ROUGHNESS=0.3; EMISSION=COLOR.rgb*noite*14.0; }"
	var betao := Color(.56, .55, .52); var aço := Color(.42, .43, .44)
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_prim(st, _cil(.085, .05, 7.6), Transform3D(Basis(), Vector3(0, 3.8, 0)), aço); _prim(st, _cil(.03, .03, 1.7, 6), Transform3D(Basis(Vector3.RIGHT, PI / 2 - .12), Vector3(0, 7.62, -.8)), aço); _prim(st, _cx(Vector3(.24, .09, .62)), Transform3D(Basis(Vector3.RIGHT, .1), Vector3(0, 7.74, -1.7)), Color(.3, .31, .32)); malha_cand = st.commit(); malha_cand.surface_set_material(0, mv)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _prim(st, _cx(Vector3(.19, .07, .46)), Transform3D(Basis(Vector3.RIGHT, .1), Vector3(0, 7.67, -1.72)), Noite.BRANCA); st.commit(malha_cand); malha_cand.surface_set_material(1, lamp)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _prim(st, _cil(.17, .10, 9.2, 8), Transform3D(Basis(), Vector3(0, 4.6, 0)), betao); _prim(st, _cx(Vector3(1.15, .08, .08)), Transform3D(Basis(), Vector3(0, 8.5, 0)), aço)
	for x in [-.45, 0, .45]: _prim(st, _cil(.035, .035, .16, 6), Transform3D(Basis(), Vector3(x, 8.6, 0)), Color(.35, .2, .15))
	malha_poste = st.commit(); malha_poste.surface_set_material(0, mv)
	# poste de betao com furos e o braco da luz a altura do candeeiro de aco; o de madeira e o dos telefones
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _prim(st, _cil(.19, .115, 8.4, 4), Transform3D(Basis(Vector3.UP, PI / 4), Vector3(0, 4.2, 0)), Color(.33, .31, .27))
	for j in 9: var hy := 1.3 + j * .74; var la := lerpf(.27, .165, hy / 8.4); _prim(st, _cx(Vector3(la + .006, .30, la * .34)), Transform3D(Basis(), Vector3(0, hy, 0)), Color(.12, .11, .10))
	_prim(st, _cil(.028, .028, 1.62, 6), Transform3D(Basis(Vector3.RIGHT, PI / 2 - .12), Vector3(0, 7.62, -.84)), aço); _prim(st, _cx(Vector3(.22, .08, .55)), Transform3D(Basis(Vector3.RIGHT, .1), Vector3(0, 7.74, -1.7)), Color(.36, .37, .38)); _prim(st, _cx(Vector3(.36, .05, .05)), Transform3D(Basis(), Vector3(0, 8.02, 0)), aço); malha_cand_b = st.commit(); malha_cand_b.surface_set_material(0, mv)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _prim(st, _cx(Vector3(.17, .07, .42)), Transform3D(Basis(Vector3.RIGHT, .1), Vector3(0, 7.67, -1.72)), Noite.QUENTE); st.commit(malha_cand_b); malha_cand_b.surface_set_material(1, lamp)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _prim(st, _cil(.125, .085, 7.9, 8), Transform3D(Basis(), Vector3(0, 3.95, 0)), Color(.23, .18, .125)); _prim(st, _cx(Vector3(.16, .22, .10)), Transform3D(Basis(), Vector3(0, 6.9, -.13)), Color(.10, .10, .10)); malha_madeira = st.commit(); malha_madeira.surface_set_material(0, mv)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 4:
		var a := k * PI / 2 + PI / 4; var p0 := Vector3(cos(a), 0, sin(a)) * 2.6; var p1 := Vector3(cos(a) * .5, 27, sin(a) * .5); var d := (p1 - p0).normalized(); _prim(st, _cx(Vector3(.14, p0.distance_to(p1), .14)), Transform3D(Basis(Quaternion(Vector3.UP, d)), (p0 + p1) / 2), aço)
		for j in 7: var f0 := j / 7.0; var f1 := (j + 1) / 7.0; var a2 := a + PI / 2; var q0 := p0.lerp(p1, f0); var q1 := (Vector3(cos(a2), 0, sin(a2)) * 2.6).lerp(Vector3(cos(a2) * .5, 27, sin(a2) * .5), f1); _prim(st, _cx(Vector3(.06, q0.distance_to(q1), .06)), Transform3D(Basis(Quaternion(Vector3.UP, (q1 - q0).normalized())), (q0 + q1) / 2), aço)
	for h in [24.2, 21.0]: _prim(st, _cx(Vector3(7.4, .16, .3)), Transform3D(Basis(), Vector3(0, h, 0)), aço)
	malha_torre = st.commit(); malha_torre.surface_set_material(0, mv)
	for a in info["adereços"]:
		var c := bloco_em(a.x, a.z); if not ha_bloco.has(c): var q := para_dentro(Vector2(a.x, a.z), .5); c = bloco_em(q.x, q.y)
		if not adereços_bloco.has(c): adereços_bloco[c] = []
		adereços_bloco[c].append(a)
		if a.t == "candeeiro": var lz := Vector3(a.x, a.y + 7.6, a.z) - Vector3(sin(a.r), 0, cos(a.r)) * 1.7; candeeiros.append(lz); if not a.has("b"): cand_branca[lz] = true
		if a.t == "candeeiro": var lz := candeeiros[-1]; var cb := Vector2i(floori(lz.x / 256), floori(lz.z / 256)); cand_bloco.get_or_add(cb, []).append(lz)
	Noite.pontos(self)

var _mat_v: StandardMaterial3D
var _mat_l: ShaderMaterial      # um so para todas as lojas: um por loja obrigava a compilar a meio da conducao
func material_luz() -> ShaderMaterial:
	if _mat_l == null: _mat_l = ShaderMaterial.new(); _mat_l.shader = Shader.new(); _mat_l.shader.code = "shader_type spatial; global uniform float noite; instance uniform float aceso = 1.0; void fragment(){ ALBEDO=COLOR.rgb; ROUGHNESS=0.4; EMISSION=COLOR.rgb*noite*aceso*2.5; }"
	return _mat_l
## material da placa do 651: um so, partilhado; e uma das amostras a preparar no arranque
static var _mat_placa: ShaderMaterial
static func material_placa() -> ShaderMaterial:
	if _mat_placa == null:
		_mat_placa = ShaderMaterial.new(); _mat_placa.shader = Shader.new(); _mat_placa.shader.code = "shader_type spatial; global uniform float noite; uniform sampler2D t : source_color, filter_linear_mipmap_anisotropic; void fragment(){ ALBEDO=texture(t,UV).rgb; ROUGHNESS=0.5; EMISSION=ALBEDO*noite*.5; }"
		_mat_placa.set_shader_parameter("t", load("res://texturas/placa_casas.png"))
	return _mat_placa
## chapa das placas de autoestrada: um so material, um pouco acesa a noite como se apanhasse os farois
var _mat_p: ShaderMaterial
## placa de autoestrada a portuguesa (tools/guardas.py): fundo, moldura, linhas de texto, quadrado com o numero da saida e seta. a.alto e a altura da base; com seta de portico nao leva postes
const COR_PAINEL := {azul = [Color(.01, .10, .55), Color(.95, .96, .97)], branca = [Color(.90, .91, .90), Color(.03, .03, .04)], obras = [Color(.93, .62, .02), Color(.03, .03, .03)]}
func _painel(a: Dictionary, no: Node3D, st: SurfaceTool, mi: MeshInstance3D) -> void:
	var f: Color = COR_PAINEL[a.cor][0]; var t: Color = COR_PAINEL[a.cor][1]; var w: float = a.w; var h: float = a.h; var y0: float = a.alto; var lt: float = a.letra; mi.visibility_range_end = 900; mi.material_override = _mat_p
	_prim(st, _cx(Vector3(w, h, .06)), Transform3D(Basis(), Vector3(0, y0 + h / 2, 0)), Color(.42, .43, .44)); _prim(st, _cx(Vector3(w - .03, h - .03, .01)), Transform3D(Basis(), Vector3(0, y0 + h / 2, .032)), t); _prim(st, _cx(Vector3(w - .13, h - .13, .012)), Transform3D(Basis(), Vector3(0, y0 + h / 2, .036)), f)
	if y0 < 4:      # na berma, com postes
		for x in [-w * .32, w * .32]: _prim(st, _cx(Vector3(.12, y0 + h + .4, .08)), Transform3D(Basis(), Vector3(x, (y0 + h) / 2 - .35, -.08)), Color(.42, .43, .44))
	var tem: bool = a.n != ""; var pe := .5 if a.seta == "frente" or a.seta == "saida" else 0.0; var passo: float = (h - .35 - pe * .55) / a.l.size(); var topo := y0 + h - .2
	for i in a.l.size():
		var l := Label3D.new(); var tx: String = a.l[i]; l.text = tx; l.font_size = 72; l.outline_size = 0; l.modulate = t; l.shaded = false; l.double_sided = false; l.pixel_size = lt * 1.38 / 72.0; l.visibility_range_end = 420
		var cabe := w - .35 - (1.0 if tem and i == 0 else 0.0) - (.9 if a.seta == "direita" else 0.0); var larg := ThemeDB.fallback_font.get_string_size(tx, HORIZONTAL_ALIGNMENT_LEFT, -1, 72).x
		l.pixel_size = minf(l.pixel_size, cabe / maxf(larg, 1.0)); l.position = Vector3((-.5 if tem and i == 0 else 0.0) - (.45 if a.seta == "direita" else 0.0), topo - passo * (i + .5), .05); no.add_child(l)
	if tem:
		var q := Vector3(w / 2 - .5, y0 + h - .48, .044); _prim(st, _cx(Vector3(.66, .62, .012)), Transform3D(Basis(), q), Color(.95, .50, .03)); var n := Label3D.new(); n.text = a.n; n.font_size = 72; n.outline_size = 0; n.modulate = Color(.03, .03, .03); n.double_sided = false; n.pixel_size = (.52 if a.n.length() < 2 else .44) * 1.3 / 72.0; n.position = q + Vector3(0, 0, .012); n.visibility_range_end = 420; no.add_child(n)
	var setas := []      # posicao e rotacao; a seta de base aponta para a direita
	if a.seta == "frente": for x in ([-w * .3, w * .3] if w < 6 else [-w * .36, 0.0, w * .36]): setas.append([Vector3(x, y0 + .30, .046), -PI / 2])
	if a.seta == "saida": setas.append([Vector3(w / 2 - .42, y0 + .36, .046), -PI / 4])
	if a.seta == "direita": setas.append([Vector3(w / 2 - .55, y0 + h * .36, .046), 0.0])
	for s in setas:
		var b := Basis(Vector3(0, 0, 1), s[1]); _prim(st, _cx(Vector3(.36, .10, .01)), Transform3D(b, s[0] + b * Vector3(-.06, 0, 0)), t); st.set_color(t); st.set_normal(Vector3(0, 0, 1))
		for v in [Vector3(.26, 0, .005), Vector3(.02, -.19, .005), Vector3(.02, .19, .005)]: st.add_vertex(s[0] + b * v)
func _no_adereço(a: Dictionary, orig: Vector3) -> Node3D:
	if a.t == "recheio": return Recheio.no(self, a)
	material_luz()
	if _mat_p == null: _mat_p = ShaderMaterial.new(); _mat_p.shader = Shader.new(); _mat_p.shader.code = "shader_type spatial; global uniform float noite; void fragment(){ ALBEDO=COLOR.rgb; ROUGHNESS=0.5; EMISSION=COLOR.rgb*noite*.35; }"
	if _mat_v == null: _mat_v = StandardMaterial3D.new(); _mat_v.vertex_color_use_as_albedo = true; _mat_v.roughness = .6
	var no := Node3D.new(); no.position = Vector3(a.x, a.y, a.z) - orig; no.rotation.y = a.r
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var mi := MeshInstance3D.new(); mi.visibility_range_end = 260
	match a.t:
		"loja" when a.k == "casas" and ResourceLoader.exists("res://texturas/placa_casas.png"):      # placa do 651; sem a imagem fica a placa so com letras
			var suspensa: bool = a.get("h", .8) < .7; var w := 1.24 if suspensa else .9; var h := w * 1024.0 / 704.0; var y := .31 - h / 2 if suspensa else 0.0
			_prim(st, _cx(Vector3(w, h, .05)), Transform3D(Basis(), Vector3(0, y, 0)), Color(.55, .57, .58))
			var q := QuadMesh.new(); q.size = Vector2(w, h); var f := MeshInstance3D.new(); f.mesh = q; f.position = Vector3(0, y, .03); f.visibility_range_end = 260; no.add_child(f)
			f.material_override = material_placa()
		"loja":
			var cor: Color = {farmacia = Color(.05, .45, .2), cafe = Color(.35, .12, .07), restaurante = Color(.45, .08, .08), padaria = Color(.55, .32, .08), mercado = Color(.08, .28, .5), oficina = Color(.12, .14, .2)}.get(a.k, Color(a.cor[0], a.cor[1], a.cor[2]) if a.has("cor") else Color(.2, .2, .25))
			var tx: String = {farmacia = "FARMÁCIA", cafe = "CAFÉ", restaurante = "RESTAURANTE", padaria = "PADARIA", mercado = "MINIMERCADO", oficina = "OFICINA", cabeleireiro = "CABELEIREIRO", banco = "BANCO"}.get(a.k, "") if not a.has("tx") else a.tx
			_prim(st, _cx(Vector3(a.w, a.get("h", .62), .16)), Transform3D(), cor); mi.material_override = _mat_l
			var l := Label3D.new(); l.text = tx; l.font_size = 96; l.pixel_size = minf(.0045 * a.get("h", .62) / .62, a.w / (tx.length() * 78.0)); l.outline_size = 0; l.position.z = .09; l.modulate = Color(a.ct[0], a.ct[1], a.ct[2]) if a.has("ct") else Color(.95, .94, .9); l.visibility_range_end = 220; no.add_child(l)
			var o := OmniLight3D.new(); o.position = Vector3(0, -.5, 1.2); o.omni_range = 7; o.light_color = Color(1, .85, .65); o.light_energy = 0; o.add_to_group("luz_loja"); o.distance_fade_enabled = true; o.distance_fade_begin = 90; no.add_child(o); o.set_meta("loja", a.k if a.k != "loja" and Horarios.TIPOS.has(a.k) and not a.has("tx") else tx); o.set_meta("letreiro", mi); Noite.acende(o, float(get_parent().get("hora")) if get_parent() and "hora" in get_parent() else 12.0, noite)
		"carro":      # carro parado num sitio fixo do mapa (tools/lobao.py), com a carrocaria dos carros do transito
			var tr = get_parent().get("transito") if get_parent() else null
			if tr:
				var b := StaticBody3D.new(); b.collision_layer = 2; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(1.76, 1.4, 4.25); cs.shape = bx; cs.position.y = .75; b.add_child(cs); no.add_child(b); tr.vestir(b, int(a.mod), "leon" if a.has("gnr") else ""); if a.has("gnr"): for l in Perseguicao.pintar_gnr(b): l.material_override = Perseguicao.material("escuro")
				if a.get("h", "") != "" and "hora" in get_parent(): no.set_meta("quando", a.h); no.add_to_group("carro_hora"); no.visible = Noite.ca_esta(a.h, get_parent().hora); cs.disabled = not no.visible
		"portico":      # portico por cima da autoestrada (tools/guardas.py): dois postes e duas travessas
			var c := Color(.40, .42, .43); var h: float = a.alto; var b := StaticBody3D.new(); no.add_child(b); mi.visibility_range_end = 900
			for x in [-a.w / 2, a.w / 2]:
				_prim(st, _cx(Vector3(.30, h + 1.0, .30)), Transform3D(Basis(), Vector3(x, h / 2 - .5, 0)), c); _prim(st, _cx(Vector3(.75, .5, .75)), Transform3D(Basis(), Vector3(x, .05, 0)), Color(.55, .54, .51))
				var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(.4, h, .4); cs.shape = bx; cs.position = Vector3(x, h / 2, 0); b.add_child(cs)
			for y in [h, h - 1.0]: _prim(st, _cx(Vector3(a.w, .18, .18)), Transform3D(Basis(), Vector3(0, y, 0)), c)
			for k in int(a.w / 1.5): _prim(st, _cx(Vector3(.07, .9, .07)), Transform3D(Basis(), Vector3(-a.w / 2 + 1.5 * k + .9, h - .5, 0)), c)
		"painel": _painel(a, no, st, mi)
		"posto":
			_prim(st, _cx(Vector3(9, .55, 12)), Transform3D(Basis(), Vector3(0, 5.1, 0)), Color(.86, .87, .88)); _prim(st, _cx(Vector3(9.05, .18, 12.05)), Transform3D(Basis(), Vector3(0, 5.0, 0)), Color(.1, .35, .55))
			for z in [-3.8, 3.8]: _prim(st, _cx(Vector3(.4, 4.9, .4)), Transform3D(Basis(), Vector3(0, 2.4, z)), Color(.75, .76, .78)); _prim(st, _cx(Vector3(1.3, .2, 3.0)), Transform3D(Basis(), Vector3(0, .08, z * .45)), Color(.6, .6, .58)); _prim(st, _cx(Vector3(.6, 1.6, .9)), Transform3D(Basis(), Vector3(0, .95, z * .45)), Color(.12, .3, .45))
			var o := OmniLight3D.new(); o.position.y = 4.4; o.omni_range = 14; o.light_energy = 0; o.add_to_group("luz_loja"); no.add_child(o); mi.visibility_range_end = 700
	mi.mesh = st.commit()
	if mi.mesh.get_surface_count() and mi.material_override == null: mi.material_override = _mat_v
	no.add_child(mi); return no

# ------------------------------------------------------------------ blocos
func formato(k: String) -> int: return 0 if k in ["fachada", "anexo", "nave", "igreja", "asfalto", "terra", "paralelo", "tabuleiro", "marcas", "cabos"] else Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
## malhas grandes vao em partes, para nenhuma demorar muito a passar para a placa grafica; os vertices de cada parte sao seguidos
const PARTE := 12000
static func _partir(sup: Array, m: String, k: String, ar: Array) -> void:
	var ix: PackedInt32Array = ar[Mesh.ARRAY_INDEX]
	if ix.size() <= PARTE * 3 / 2: sup.append([m, k, ar]); return
	for i in range(0, ix.size(), PARTE):
		var ii := ix.slice(i, i + PARTE); var a := ii[0]; var b := a
		for j in ii: a = mini(a, j); b = maxi(b, j)
		for j in ii.size(): ii[j] -= a
		var q := []; q.resize(Mesh.ARRAY_MAX); q[Mesh.ARRAY_INDEX] = ii
		for t in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2, Mesh.ARRAY_COLOR]: q[t] = ar[t].slice(a, b + 1)
		sup.append([m, k, q])
## Corre numa thread. So le e faz contas: tudo o que mexe na placa grafica ou na fisica e feito por _malhas e _montar, no fio principal.
## Ate a 0.10.1 as malhas eram criadas aqui, ao mesmo tempo que o motor desenhava, e o jogo parou assim no PC do dono do projeto.
func _construir(c: Vector2i) -> void:
	var d := _ler_bin("%s/blocos/%d_%d.bin" % [pasta, c.x, c.y]); var r := {c = c}
	if d.is_empty(): d = {h = {s = [], arv = 0}, b = PackedByteArray(), o = 0}
	var o: int = d.o; var sup := []; var faces := PackedVector3Array()
	for s in d.h.s:
		var m := "chao" if s[0] in CHAO else "rente" if s[0] in RENTE else "detalhes" if s[0] in DETALHES else "solidos" if s[0] in SOLIDOS else "outros"
		var ar := _sup_arrays(d.b, o, s[1], s[2])
		if s[0] in SOLIDOS or s[0] in COLISAO: var vt: PackedVector3Array = ar[Mesh.ARRAY_VERTEX]; for ii in ar[Mesh.ARRAY_INDEX]: faces.append(vt[ii])
		_partir(sup, m, s[0], ar); o += int(s[1]) * 56 + int(s[2]) * 4
	Recheio.ler(self, c, r, faces); r.sup = sup; var a: PackedFloat32Array = d.b.slice(o, o + int(d.h.arv) * 24).to_float32_array(); a = Locais.sem_arvores(livres, a, Vector2(c.x * 256 - tam * .5 + 128, c.y * 256 - tam * .5 + 128)); r.arv = a
	var buf := PackedFloat32Array(); buf.resize(a.size() / 6 * 16)
	for i in a.size() / 6:
		var p := i * 6; var q := i * 16; var sc := a[p + 4]; var e := int(a[p + 5]) % 10; buf[q + 15] = 1.0 if a[p + 5] >= 10 else 0.0; buf[q] = sc; buf[q + 5] = sc; buf[q + 10] = sc; buf[q + 3] = a[p]; buf[q + 7] = a[p + 1]; buf[q + 11] = a[p + 2]; buf[q + 12] = e; buf[q + 13] = arv_ext[e][0]; buf[q + 14] = arv_ext[e][1]
	# colisoes e arvores proximas ficam preparadas aqui, para a rua seguinte entrar sem parar o jogo
	r.faces = []; _repartir(faces, r.faces)
	var cel := {}
	for i in a.size() / 6:
		var p := i * 6; var k := Vector3i(floori(a[p] / 64), floori(a[p + 2] / 64), int(a[p + 5]))
		if not cel.has(k): cel[k] = PackedFloat32Array()
		var t := Basis(Vector3.UP, a[p + 3]).scaled(Vector3.ONE * a[p + 4]); cel[k].append_array([t.x.x, t.y.x, t.z.x, a[p], t.x.y, t.y.y, t.z.y, a[p + 1], t.x.z, t.y.z, t.z.z, a[p + 2]])
	r.cel = cel
	r.imp = buf; trinco.lock(); prontos.append(r); trinco.unlock()

## reparte os triangulos das colisoes por sitios. O motor so prepara uma colisao quando ela entra no mundo, e um bloco inteiro de uma vez parava o jogo 10 a 20 ms
const PARTE_COL := 1500
static func _repartir(f: PackedVector3Array, saida: Array) -> void:
	if f.size() <= PARTE_COL * 3:
		if f.size(): saida.append(f)
		return
	var cx := AABB(f[0], Vector3.ZERO); for v in f: cx = cx.expand(v)
	var e := 0 if cx.size.x > cx.size.z else 2; var m := PackedFloat32Array(); m.resize(f.size() / 3); for i in m.size(): m[i] = minf(f[i * 3][e], minf(f[i * 3 + 1][e], f[i * 3 + 2][e]))
	var o := m.duplicate(); o.sort(); var meio := o[o.size() / 2]; var a := PackedVector3Array(); var b := PackedVector3Array()
	for i in m.size():
		if m[i] < meio: a.append(f[i * 3]); a.append(f[i * 3 + 1]); a.append(f[i * 3 + 2])
		else: b.append(f[i * 3]); b.append(f[i * 3 + 1]); b.append(f[i * 3 + 2])
	if a.is_empty() or b.is_empty(): saida.append(f); return
	_repartir(a, saida); _repartir(b, saida)

## poe na placa grafica as malhas de um bloco, uma parte por fotograma; devolve true quando acabou
func _malhas(r: Dictionary, tudo := true) -> bool:
	var t0 := Time.get_ticks_usec()
	if not r.has("solidos"):
		for k in GRUPOS: r[k] = ArrayMesh.new()
	while r.sup.size():
		if not tudo and Time.get_ticks_usec() - t0 > 1500: return false
		var q: Array = r.sup.pop_back(); var m: ArrayMesh = r[q[0]]; m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, q[2], [], {}, formato(q[1])); m.surface_set_material(m.get_surface_count() - 1, mats[q[1]])
	if not r.has("formas"): r.formas = []
	while r.faces.size():
		if not tudo and Time.get_ticks_usec() - t0 > 1500: return false
		CaixaNegra.fase = "mapa: colisoes"; var fo := ConcavePolygonShape3D.new(); fo.backface_collision = true; fo.set_faces(r.faces.pop_back()); r.formas.append(fo)
	return true
var a_por: Array = []      # placas, lojas e outros aderecos com malha propria que ainda faltam: [no do bloco, adereco]
func _montar(r: Dictionary, tudo := true) -> void:
	_malhas(r); CaixaNegra.fase = "mapa: montar zona"
	var c: Vector2i = r.c; if pedidos.has(c): WorkerThreadPool.wait_for_task_completion(pedidos[c])
	pedidos.erase(c); var no := Node3D.new(); no.position = Vector3(c.x * 256 - tam * .5 + 128, 0, c.y * 256 - tam * .5 + 128); add_child(no); var b := {no = no, c = c, r = r, perto = false, passo = 0, parte = 0}; r.cel_k = r.cel.keys()
	b.ter = MeshInstance3D.new(); b.ter.layers = Noite.FIXO; b.ter.mesh = malhas_lod[3]; b.lod = 3; b.ter.custom_aabb = AABB(Vector3(-128, -10, -128), Vector3(256, 420, 256)); b.ter.set_instance_shader_parameter("lod", 3.0); b.ter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; no.add_child(b.ter)
	b.som = MeshInstance3D.new(); b.som.mesh = malhas_lod[3]; b.som.custom_aabb = b.ter.custom_aabb; b.som.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; b.som.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; b.som.set_instance_shader_parameter("lod", 3.0); b.som.set_instance_shader_parameter("desce", DESCE_SOMBRA); no.add_child(b.som)
	for k in ["solidos", "outros", "chao"]:
		if r[k].get_surface_count() == 0: continue
		var mi := MeshInstance3D.new(); mi.layers = Noite.FIXO; mi.mesh = r[k]; mi.gi_mode = GeometryInstance3D.GI_MODE_STATIC; no.add_child(mi)
		if k == "chao": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if r.detalhes.get_surface_count(): var mi := MeshInstance3D.new(); mi.layers = Noite.FIXO; mi.mesh = r.detalhes; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.visibility_range_end = ALCANCE_DET; mi.visibility_range_end_margin = 20; no.add_child(mi)
	if r.rente.get_surface_count(): var mi := MeshInstance3D.new(); mi.layers = Noite.FIXO; mi.mesh = r.rente; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = ALCANCE_RENTE; mi.visibility_range_end_margin = 20; no.add_child(mi)
	if r.imp.size():
		CaixaNegra.fase = "mapa: arvores ao longe"
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = imp_malha; mm.instance_count = r.imp.size() / 16; mm.buffer = r.imp
		var mi := MultiMeshInstance3D.new(); mi.layers = Noite.FIXO; mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.custom_aabb = AABB(Vector3(-134, -5, -134), Vector3(268, 440, 268)); mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; no.add_child(mi)
	CaixaNegra.fase = "mapa: postes"; var g := {candeeiro = [], betao = [], madeira = [], poste = [], torre = []}
	for a in adereços_bloco.get(c, []):
		if a.t in ["stop", "give_way", "paragem", "localidade", "semaforo"]: continue      # ja vem no bloco, desenhados por tools/ruas.py
		if g.has(a.t): g["betao" if a.has("b") else a.t].append(Transform3D(Basis(Vector3.UP, a.r), Vector3(a.x, a.y, a.z) - no.position))
		elif tudo: no.add_child(_no_adereço(a, no.position))
		else: a_por.append([no, a])
	for a in r.recheio:
		if tudo: no.add_child(Recheio.no(self, a))
		else: a_por.append([no, a])
	r.erase("recheio")
	for k in g:
		if g[k].is_empty(): continue
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = {candeeiro = malha_cand, betao = malha_cand_b, madeira = malha_madeira, poste = malha_poste, torre = malha_torre}[k]; mm.instance_count = g[k].size()
		for i in g[k].size(): mm.set_instance_transform(i, g[k][i])
		var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.visibility_range_end = 900 if k != "torre" else 0; no.add_child(mi)
	r.erase("imp"); blocos[c] = b

## colisoes e arvores completas, em tres fases: muros e casas, troncos, copas. Sem 'tudo' faz so um pedaco por chamada; quem chama e adiantar()
var a_juntar: Array[Vector2i] = []
func _perto(b: Dictionary, sim: bool, tudo := true) -> void:
	if not sim:
		if b.perto: b.det.queue_free()
		b.perto = false; b.passo = 0; b.parte = 0; a_juntar.erase(b.c); return
	if b.perto and b.passo >= 3: return
	if not b.perto: b.det = Node3D.new(); b.no.add_child(b.det); b.perto = true; b.passo = 0
	while b.passo < 3:
		var a: PackedFloat32Array = b.r.arv; CaixaNegra.fase = ["mapa: muros", "mapa: troncos", "mapa: arvores"][b.passo]
		if b.passo == 0:
			if b.parte < b.r.formas.size():
				var corpo := StaticBody3D.new(); corpo.collision_layer = 2; corpo.collision_mask = 0; var cs := CollisionShape3D.new(); cs.shape = b.r.formas[b.parte]; corpo.add_child(cs); b.det.add_child(corpo)
			b.parte += 1; if b.parte >= b.r.formas.size(): b.passo = 1; b.parte = 0
		elif b.passo == 1:
			b.passo = 2; if a.size():
				var tr := StaticBody3D.new(); tr.collision_layer = 2; tr.collision_mask = 0; var tronco := CylinderShape3D.new(); tronco.radius = .2; tronco.height = 5; tr.set_meta("forma", tronco)
				for i in a.size() / 6: if int(a[i * 6 + 5]) % 10 < 3: PhysicsServer3D.body_add_shape(tr.get_rid(), tronco.get_rid(), Transform3D(Basis(), Vector3(a[i * 6], a[i * 6 + 1] + 2, a[i * 6 + 2])))
				b.det.add_child(tr)      # so entra no mundo depois de completo: cada tronco juntado a um corpo ativo refaz o corpo todo
		else:
			if b.parte < b.r.cel_k.size():
				var k: Vector3i = b.r.cel_k[b.parte]
				var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = arv_malhas[k.z % 10]; mm.instance_count = b.r.cel[k].size() / 12; mm.buffer = b.r.cel[k]
				var mi := MultiMeshInstance3D.new(); mi.layers = Noite.FIXO; mi.multimesh = mm; mi.set_instance_shader_parameter("roxa", 1.0 if k.z >= 10 else 0.0); mi.visibility_range_end = ALCANCE_ARV + 50; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; b.det.add_child(mi)
				CaixaNegra.fase = "mapa: sombras das arvores"; var ms := MultiMesh.new(); ms.transform_format = MultiMesh.TRANSFORM_3D; ms.mesh = arv_sombra[k.z % 10]; ms.instance_count = mm.instance_count; ms.buffer = b.r.cel[k]
				var so := MultiMeshInstance3D.new(); so.multimesh = ms; so.visibility_range_end = ALCANCE_ARV + 50; so.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; so.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; b.det.add_child(so)
			b.parte += 1; if b.parte >= b.r.cel_k.size(): b.passo = 3
		if not tudo: return

## chamado em cada fotograma: junta ao mapa o que as threads ja prepararam, aos bocados
func adiantar(tudo := false) -> void:
	trinco.lock(); fila.append_array(prontos); prontos.clear(); trinco.unlock()
	while fila.size():
		if not tudo and not _malhas(fila[0], false): return
		_montar(fila.pop_front(), tudo)
		if not tudo: return
	var t0 := Time.get_ticks_usec()
	while a_por.size() and (tudo or Time.get_ticks_usec() - t0 < 700):
		CaixaNegra.fase = "mapa: aderecos"; var q: Array = a_por.pop_back(); if is_instance_valid(q[0]) and not q[0].is_queued_for_deletion(): q[0].add_child(_no_adereço(q[1], q[0].position))
	while a_juntar.size() and Time.get_ticks_usec() - t0 < 700:
		var b: Dictionary = blocos.get(a_juntar[0], {}); if b.is_empty() or b.passo >= 3: a_juntar.pop_front()
		else: _perto(b, true, false)

func ocupado() -> int: return pedidos.size()

func actualizar(pos: Vector3, tudo := false) -> void:
	erva.global_position = Vector3(snappedf(pos.x, erva.get_meta("passo")), 0, snappedf(pos.z, erva.get_meta("passo")))
	adiantar(tudo)
	for c0 in blocos.keys():       # o que ficou longe sai; depois so se percorre a zona a volta
		if Vector2((c0.x + .5) * 256 - tam * .5 - pos.x, (c0.y + .5) * 256 - tam * .5 - pos.z).length() > raio + 800: blocos[c0].no.queue_free(); blocos.erase(c0)
	var al := int((raio + 260) / 256) + 1; var oc := bloco_em(pos.x, pos.z)
	for cx in range(oc.x - al, oc.x + al + 1):
		for cz in range(oc.y - al, oc.y + al + 1):
			var c := Vector2i(cx, cz); if not ha_bloco.has(c): continue
			var o := Vector2(cx * 256 - tam * .5, cz * 256 - tam * .5); var d := Vector2(maxf(0, maxf(o.x - pos.x, pos.x - o.x - 256)), maxf(0, maxf(o.y - pos.z, pos.z - o.y - 256))).length()
			if blocos.has(c):
				var b: Dictionary = blocos[c]
				if d > raio + 250: b.no.queue_free(); blocos.erase(c); continue
				var l := 0 if d < 230 else 1 if d < 520 else 2 if d < 1000 else 3
				if l != b.lod: b.lod = l; b.ter.mesh = malhas_lod[l]; b.ter.set_instance_shader_parameter("lod", float(l)); b.som.mesh = malhas_lod[maxi(l, 1)]; b.som.set_instance_shader_parameter("lod", float(maxi(l, 1)))
				if b.passo < 3 and d < 170:
					if tudo or d < 15: _perto(b, true)
					elif c not in a_juntar: a_juntar.append(c)
				elif b.perto and d > 240: _perto(b, false)
			elif d < raio and not pedidos.has(c): pedidos[c] = WorkerThreadPool.add_task(_construir.bind(c), true)

func luzes_publicas(pos: Vector3, nt: float) -> void:
	var s := get_parent().get("sol") as DirectionalLight3D if get_parent() else null
	if s: mats.fachada.set_shader_parameter("sol", s.global_transform.basis.z)      # sombra dentro das janelas
	Noite.passo(self, pos, nt)

## ao sair ou mudar de zona espera pelas ruas que ainda estao a ser preparadas noutra thread: sem isto o jogo podia fechar com erro
func _exit_tree() -> void:
	for c in pedidos: WorkerThreadPool.wait_for_task_completion(pedidos[c])
	pedidos.clear()
