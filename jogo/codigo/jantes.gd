class_name Jantes
## Jantes da garagem: modelos, cores e montagem nas rodas. So muda o aspeto; o pneu, o travao e a fisica ficam os do carro.
## Os modelos vem de tools/build_jantes.py, com raio 1, e aqui ajustam-se ao aro e a folga do travao de cada carro.
const CENA := "res://carros/jantes/jantes.glb"
## 'cor' e a cor de fabrica (indice em CORES); 'aba' deixa a borda polida seja qual for a cor. As gravacoes guardam o indice: acrescentar so no fim.
const MODELOS := [
	{n = "De origem", no = "", preco = 0, nivel = 1, cor = 0},
	{n = "Cinco raios", no = "cinco", preco = 450, nivel = 1, cor = 1},
	{n = "Dez raios", no = "dez", preco = 600, nivel = 1, cor = 2},
	{n = "Rali", no = "rali", preco = 650, nivel = 2, cor = 5},
	{n = "Turbina", no = "turbina", preco = 800, nivel = 2, cor = 1},
	{n = "Duplo cinco", no = "duplo", preco = 950, nivel = 3, cor = 9},
	{n = "Seis raios", no = "seis", preco = 1100, nivel = 3, cor = 6},
	{n = "Ípsilon", no = "ipsilon", preco = 1400, nivel = 4, cor = 9},
	{n = "Malha", no = "malha", preco = 1900, nivel = 5, cor = 7, aba = true},
	{n = "Prato fundo", no = "fundo", preco = 2200, nivel = 5, cor = 3, aba = true}]
## nome, lados, frente, metal, rugosidade, preco. O indice 0 e a cor de fabrica do modelo escolhido.
const CORES := [
	["Cor de fábrica", Color.WHITE, Color.WHITE, .8, .3, 0],
	["Prata", Color(.50, .51, .53), Color(.56, .57, .59), .8, .30, 120],
	["Grafite", Color(.14, .145, .15), Color(.17, .175, .18), .75, .34, 120],
	["Preto brilhante", Color(.008, .008, .009), Color(.008, .008, .009), .2, .10, 120],
	["Preto mate", Color(.014, .014, .015), Color(.014, .014, .015), .1, .72, 120],
	["Branco", Color(.72, .72, .71), Color(.75, .75, .74), 0.0, .35, 120],
	["Bronze", Color(.38, .21, .085), Color(.44, .25, .105), .75, .36, 180],
	["Dourado", Color(.58, .37, .08), Color(.64, .42, .10), .8, .30, 180],
	["Vermelho", Color(.36, .008, .010), Color(.40, .01, .012), .3, .25, 180],
	["Corte de diamante", Color(.010, .010, .012), Color(.62, .63, .65), .85, .22, 300]]
static var _mats := {}; static var _malhas := {}; static var _medidas := {}

static func cor_de(m: int, c: int) -> int: return c if c > 0 else int(MODELOS[m].cor)

## monta o modelo m na cor c nas quatro rodas; m = 0 repoe as de origem, pintadas se c > 0
static func montar(carro: Carro, m: int, c: int) -> void:
	for r in carro.rodas:
		var roda: Node3D = r.no.get_meta("gira").get_child(0); var orig := _orig(roda); var velha := roda.get_node_or_null("jante_nova")
		if velha: roda.remove_child(velha); velha.queue_free()
		orig.visible = m == 0
		if m == 0: _pintar_origem(orig, carro, c); continue
		var k: Dictionary = medir(orig, carro); var nova := Node3D.new(); nova.name = "jante_nova"; roda.add_child(nova)
		if r.esq: nova.scale.z = -1      # as turbinas rodam para o mesmo lado dos dois lados do carro
		var pn := _peca(nova, k.pneu); pn.transform = k.t
		if r.esq: pn.transform = Transform3D(Basis.from_scale(Vector3(1, 1, -1)), Vector3.ZERO) * k.t      # o pneu nao se espelha
		for i in k.mats.size(): pn.set_surface_override_material(i, k.mats[i])
		var bar := _peca(nova, _malha("barril")); bar.position.x = k.face; bar.scale = Vector3(k.larg, k.raio, k.raio); var f := _peca(nova, _malha(MODELOS[m].no)); f.position.x = k.face; f.scale = Vector3(k.fundo, k.raio, k.raio)
		for mi in [bar, f]:
			for i in mi.mesh.get_surface_count(): mi.set_surface_override_material(i, _mat(mi.mesh.surface_get_material(i).resource_name, cor_de(m, c), MODELOS[m].get("aba", false)))

static func _peca(pai: Node3D, malha: Mesh) -> MeshInstance3D: var mi := MeshInstance3D.new(); mi.mesh = malha; mi.layers = 2; pai.add_child(mi); return mi
static func _orig(roda: Node3D) -> MeshInstance3D: return roda if roda is MeshInstance3D else roda.find_children("*", "MeshInstance3D", true, false)[0]
static func _malha(n: String) -> Mesh:
	if _malhas.is_empty():
		var cena: Node = load(CENA).instantiate()
		for mi in cena.find_children("*", "MeshInstance3D", true, false): _malhas[String(mi.name)] = mi.mesh
		cena.free()
	return _malhas[n]

## medidas da roda de origem, uma vez por carro: raio do aro, posicao da borda, largura e espaco livre ate a pinca; e uma malha so com o pneu.
## Um carro novo so precisa de ter o pneu com um material cujo nome comece por "pneu" e a jante com um que comece por "jante".
static func medir(orig: MeshInstance3D, carro: Carro) -> Dictionary:
	var id := orig.mesh.get_rid()
	if _medidas.has(id): return _medidas[id]
	var t := Transform3D.IDENTITY; var pai: Node = orig; var topo: Node = carro.rodas[0].no.get_meta("gira").get_child(0)
	while pai != topo and pai is Node3D and pai.name != "roda": t = pai.transform * t; pai = pai.get_parent()
	var raio := 0.0; var face := 0.0; var pontos := PackedVector3Array(); var pneu := ArrayMesh.new(); var ms := []
	for i in orig.mesh.get_surface_count():
		var nm: String = orig.mesh.surface_get_material(i).resource_name; var a := orig.mesh.surface_get_arrays(i)
		if nm.begins_with("pneu"): pneu.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); ms.append(orig.get_active_material(i))
		elif nm.begins_with("jante"): pontos.append_array(t * (a[Mesh.ARRAY_VERTEX] as PackedVector3Array))
	for q in pontos: if q.x > .02: raio = maxf(raio, Vector2(q.y, q.z).length())
	for q in pontos: if Vector2(q.y, q.z).length() > raio * .9: face = maxf(face, q.x)
	# a pinca nao roda com a jante: os raios tem de passar por fora dela
	var tr: Node3D = carro.rodas[0].trav.get_child(0); var pin := 0.0
	for mi in ([tr] if tr is MeshInstance3D else tr.find_children("*", "MeshInstance3D", true, false)):
		for i in mi.mesh.get_surface_count():
			for q in (mi.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX] as PackedVector3Array):
				var d := Vector2(q.y, q.z).length()
				if d > raio * .36 and d < raio * .86: pin = maxf(pin, q.x)
	face += .002; var fundo := clampf((face - pin - .003) / .205, raio * .45, raio * 1.15)
	_medidas[id] = {raio = raio * 1.004, face = face, larg = minf(face * 2, .30), fundo = fundo, folga = face - pin, pneu = pneu, mats = ms, t = t}; return _medidas[id]

static func _mat(nome: String, c: int, polida: bool) -> StandardMaterial3D:
	var k := "%s %d %s" % [nome, c, polida]
	if _mats.has(k): return _mats[k]
	var q: Array = CORES[c]; var m := StandardMaterial3D.new(); m.resource_name = nome; m.metallic = q[3]; m.roughness = q[4]
	match nome:
		"aro_face": m.albedo_color = q[2]
		"aro_tampa": m.albedo_color = Color(.012, .012, .014); m.metallic = 0; m.roughness = .3
		"aro_porca": m.albedo_color = Color(.32, .33, .35); m.metallic = .85; m.roughness = .35
		"aro_aba":
			m.albedo_color = q[2]
			if polida: m.albedo_color = Color(.68, .69, .70); m.metallic = .95; m.roughness = .16
		_: m.albedo_color = q[1]
	if nome in ["aro", "aro_face"] and q[4] < .5: m.clearcoat_enabled = true; m.clearcoat = .7; m.clearcoat_roughness = .08
	_mats[k] = m; return m

static func _pintar_origem(orig: MeshInstance3D, carro: Carro, c: int) -> void:
	for i in orig.mesh.get_surface_count():
		var nm: String = orig.mesh.surface_get_material(i).resource_name
		if nm.begins_with("jante"): orig.set_surface_override_material(i, carro.mats[nm] if c == 0 else _mat("aro_face" if nm == "jante" else "aro", c, false))
