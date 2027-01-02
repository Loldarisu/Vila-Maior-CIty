class_name Locais extends Node3D
## Sitios onde se para com o carro, todos fora da estrada: garagens, oficinas com especialidade, stands e bombas.
## x, z = centro do lugar e r = rotacao do carro ali parado. Se o mapa trouxer 'locais_jogo' com o mesmo id, vale a posicao do mapa.
## As especialidades, os nomes e a divisao dos carros pelos stands sao inventados; os sitios das cinco oficinas e dos dois stands foram escolhidos pelo dono do projeto.
const OFICINAS := [
	{id = "of_vm", n = "Oficina de Vila Maior (Simão)", faz = ["pintura", "pecas"], txt = "Pintura, ailerons, para-choques e saias", p = [-2025.0, -262.0, -2.783]},
	{id = "of_larvao", n = "Oficina do Larvão (Tino)", faz = ["centralina", "nitro", "detetor", "vidros"], txt = "Nitro, centralina, detetor de radares e vidros escuros", p = [-1042.5, 281.0, 2.750]},
	{id = "of_fonte", n = "Oficina de Canedo (Zé MecânicoMunito)", faz = ["motor", "travoes", "suspensao", "centralina", "nitro", "detetor", "vidros"], txt = "Mecânica, nitro, centralina, detetor e vidros escuros", p = [1145.6, -199.2, 2.836]},
	{id = "of_fornos", n = "Oficina de Fornos (Carlos)", faz = ["motor", "travoes", "suspensao"], txt = "Motor, travões e suspensão", p = [-1387.0, 3447.0, 0.0]},
	{id = "of_lobao", n = "Oficina de Lobão (Socipais)", faz = ["pintura", "pecas"], txt = "Pintura, ailerons, para-choques e saias", p = [-2120.4, 1789.0, -.555]},
	{id = "of_giao", n = "Pneus e Jantes Cardoso", faz = ["pneus", "jantes"], txt = "Pneus e jantes", p = [-1229.0, 1277.0, 2.398]},
	{id = "pj_jaimito", n = "Pneus e Jantes Jaimito", faz = ["pneus", "jantes"], txt = "Pneus e jantes", p = [-836.0, -118.0, 0.0]},
	{id = "rep_lobao", n = "Oficina", p = [-2720.0, 3096.0, 2.4]}, {id = "rep_antonio", n = "Oficina", p = [-1777.0, 3445.0, .104]}, {id = "rep_fornos", n = "Oficina", p = [-1403.5, 3310.0, -1.875]}, {id = "rep_tiago", n = "Oficina", p = [-2520.0, 2922.5, .530]},
	{id = "rep_uima", n = "Oficina", p = [-3215.0, 2462.0, 1.707]}, {id = "rep_giao", n = "Oficina", p = [-1241.0, 1224.0, 2.633]}, {id = "rep_industrial", n = "Oficina da Zona Industrial", p = [-822.5, -133.0, 2.827]}, {id = "rep_facho", n = "Oficina", p = [576.5, -2772.0, -1.449]}, {id = "rep_fontanheira", n = "Oficina", p = [1629.5, -3535.5, 1.772]}]
const STANDS := [
	{id = "st_canedo", n = "Stand de Canedo EssencialCar", txt = "Carros do dia a dia", carros = ["clio", "corsaa", "punto", "serie1", "golf", "leon", "vale", "golf3", "mini", "polo", "f20"], p = [62.0, 282.5, 1.551]},
	{id = "st_giao", n = "Stand de Gião DS auto", txt = "Desportivos", carros = ["r34", "s2000", "a45", "m2", "supra", "lancia"], p = [-880.5, 562.0, 1.381]}]
## desenho: 1 = uma bomba simples ao lado do carro, 2 = ilha com cobertura; as outras ja estao desenhadas no mapa
const BOMBAS := [
	{id = "po_giao", n = "Bombas da BP em Gião", p = [-1245.2, 1245.5, .783]}, {id = "po_canedo", n = "Bombas da Prio em Canedo", p = [188.0, -153.5, 3.029]},
	{id = "po_super", n = "Bombas do Intermarché em Canedo", p = [-90.5, 401.5, -1.232]}, {id = "po_eleito", n = "Bombas de Canídio", p = [-79.5, 162.2, -1.326]}, {id = "po_fornos", n = "Bombas da BP em Guisande", p = [-1375.6, 3417.2, 1.249]}, {id = "po_vicente", n = "Bombas da Cepsa em São Vicente", p = [580.8, 3200.4, -1.983]}]
## lojas, restaurantes e sitios onde comecam os trabalhos, pedidos pelo dono do projeto em 31/12/2026. tipo: pecas (missoes das oficinas), comer, compras, taxi e ctt. p: onde se para o carro
const LOJAS := [
	{id = "lo_centrauto", n = "Centrauto", tipo = "pecas", txt = "Peças para automóveis", p = [-846.0, -72.0, 0.0]},
	{id = "lo_oma", n = "OMA Peças Auto", tipo = "pecas", txt = "Peças para automóveis", p = [396.0, -204.0, 0.0]},
	{id = "lo_quebra", n = "Quebra Segment", tipo = "pecas", txt = "Peças para automóveis", p = [-1184.0, 2174.0, 0.0]},
	{id = "re_rampinha", n = "O Quim da Rampinha", tipo = "comer", txt = "Restaurante", p = [-214.0, 347.0, 0.0]},
	{id = "re_mosteiro", n = "Restaurante Mosteiro da Villa", tipo = "comer", txt = "Restaurante", p = [246.0, -262.0, 0.0]},
	{id = "re_casal", n = "Restaurante Casal", tipo = "comer", txt = "Restaurante", p = [-1191.0, 1104.0, 0.0]},
	{id = "re_casavelha", n = "Casa Velha", tipo = "comer", txt = "Restaurante", p = [-1656.0, 1989.0, 0.0]},
	{id = "re_terraco", n = "Terraço Esplanada", tipo = "comer", txt = "Café e restaurante", p = [-1612.0, 1971.0, 0.0]},
	{id = "re_refugio", n = "Refúgio", tipo = "comer", txt = "Restaurante e esplanada", p = [647.0, 3176.0, 0.0]},
	{id = "ch_mourinho", n = "Churrasqueira Casa Mourinho", tipo = "comer", txt = "Frango no churrasco", p = [-840.0, 575.0, 0.0]},
	{id = "ch_estrela", n = "Churrasqueira Estrela", tipo = "comer", txt = "Frango no churrasco", p = [-867.0, 560.0, 0.0]},
	{id = "ch_churrasco", n = "O Churrasco", tipo = "comer", txt = "Frango no churrasco, ao lado do Jardim Bar", p = [205.0, 84.0, 0.0]},
	{id = "co_lili", n = "Lilistore", tipo = "compras", txt = "Loja de roupa", p = [-1560.0, 30.0, 0.0]},
	{id = "co_super", n = "Intermarché de Canedo", tipo = "compras", txt = "Supermercado", p = [-80.0, 350.0, 0.0]},
	{id = "co_asia", n = "Ásia Shopping", tipo = "compras", txt = "Um pouco de tudo", p = [-892.0, 690.0, 0.0]},
	{id = "tx_jorge", n = "Casa do Jorge Taxista", tipo = "taxi", txt = "Aqui começa o turno de táxi", p = [-1817.9, -1221.0, 2.752], carro = [-1828.5, -1221.9, -0.849]},
	{id = "ct_canedo", n = "Ponto CTT de Canedo", tipo = "ctt", txt = "Aqui começa a volta das cartas", p = [74.0, 130.0, 0.0]}]
const RAIO := 6.0      # a que distancia do centro do lugar ja se e atendido
const CASA := 6.0; const FUNDO := 5.6      # a garagem fica a esta distancia a frente do carro
var p; var malha: ArrayMesh; var malhas_b: Array[ArrayMesh] = []; var casas: Array[Node3D] = []

## posicao final de um sitio: a do mapa, se la vier, senao a da tabela
static func lugar(info: Dictionary, f: Dictionary) -> Array:
	for q in info.get("locais_jogo", []): if q.id == f.id: return [float(q.x), float(q.z), float(q.r)]
	return f.p
## arvores que estavam em cima de uma rua ou na curva de um caminho estreito, onde o carro lhes batia (testes percorre, arvores e troncos)
const NO_CAMINHO: Array[Vector2] = [Vector2(-2936.5, 416.0), Vector2(-2018.3, 213.1), Vector2(-2002.8, 158.9), Vector2(-1911.0, -1589.0), Vector2(-255.5, -1700.5), Vector2(-128.0, 1583.0), Vector2(-94.5, 143.8), Vector2(334.0, -3339.0), Vector2(374.5, -1430.0), Vector2(813.5, 2580.0), Vector2(1398.4, -4571.0), Vector2(1404.6, -4571.9), Vector2(1540.8, -4561.8), Vector2(1576.9, -4596.3), Vector2(1592.1, -4234.7), Vector2(1641.1, -4586.3), Vector2(1649.0, 2181.5), Vector2(1663.0, -2742.3), Vector2(1750.1, 2148.0), Vector2(2450.5, 964.5), Vector2(2853.5, 2389.0), Vector2(3106.0, 2695.5), Vector2(3110.0, -335.5), Vector2(3123.5, 2651.5), Vector2(3182.2, 183.8), Vector2(3201.5, -382.5), Vector2(3204.5, -398.0), Vector2(3268.5, -539.5)]
## circulos (x, z, raio) onde nao pode haver arvores nem arbustos: o lugar do carro, a garagem e a entrada
static func zonas_livres(info: Dictionary) -> PackedVector3Array:
	var r := PackedVector3Array()
	for f in Garagem.GARAGENS + OFICINAS + STANDS + BOMBAS + LOJAS:
		var o := lugar(info, f); r.append(Vector3(o[0], o[1], 4.5))
		if f in Garagem.GARAGENS: for d in [-7.0, 5.0]: r.append(Vector3(o[0] + sin(o[2]) * d, o[1] + cos(o[2]) * d, 4.5))
	for f in Achados.LISTA: var o := lugar(info, f); r.append(Vector3(o[0], o[1], 4.0))
	for q in Entregas.PONTOS: r.append(Vector3(q.p.x, q.p.y, 11))      # a carrinha do dealer
	for q in NO_CAMINHO: r.append(Vector3(q.x, q.y, .6))
	return r
## 'a' tem seis valores por arvore, com a posicao relativa ao centro 'o' do bloco. Corre numa thread: so faz contas
static func sem_arvores(zonas: PackedVector3Array, a: PackedFloat32Array, o: Vector2) -> PackedFloat32Array:
	var ca := []
	for z in zonas: if absf(z.x - o.x) < 134 and absf(z.y - o.y) < 134: ca.append(Vector3(z.x - o.x, z.y - o.y, z.z))
	if ca.is_empty(): return a
	var r := PackedFloat32Array()
	for i in range(0, a.size(), 6): if not ca.any(func(z): return Vector2(a[i] - z.x, a[i + 2] - z.y).length() < z.z): r.append_array(a.slice(i, i + 6))
	return r
## o chao a frente de cada garagem e a volta das bombas desenhadas aqui fica em saibro ate a rua: sem erva e com aderencia de terra batida. Corre antes de as texturas do terreno serem criadas
static func preparar_chao(info: Dictionary, estradas: Array, org: Vector2i, med: Vector2i, reb: PackedByteArray, sup: PackedByteArray) -> void:
	for g in Garagem.GARAGENS + BOMBAS.filter(func(b): return b.has("desenho")):
		var bomba: bool = g.has("desenho"); var o := lugar(info, g); var c := Vector2(o[0], o[1]); var tr := Vector2(sin(o[2]), cos(o[2])); var d := 99.0; var rua := c + tr * 8
		for e in estradas:
			if e.c in ["footway", "steps", "path"]: continue
			for i in e.p.size() - 1:
				var q := Geometry2D.get_closest_point_to_segment(c, Vector2(e.p[i][0], e.p[i][2]), Vector2(e.p[i + 1][0], e.p[i + 1][2])); var k := q.distance_to(c)
				if k < d and (bomba or (q - c).dot(tr) > 0): d = k; rua = q
		for t in [[c - tr * (5.0 if bomba else 3.2), c + tr * (5.0 if bomba else 2.0)], [c, rua]]:
			var larg := 4.5 if bomba else 2.6; var r := Rect2(t[0], Vector2.ZERO).expand(t[1]).grow(5)
			for x in range(int(r.position.x), int(r.end.x) + 1): for z in range(int(r.position.y), int(r.end.y) + 1):
				var v := Vector2(x, z); var a := Geometry2D.get_closest_point_to_segment(v, t[0], t[1]).distance_to(v); var i := (z - org.y) * med.x + x - org.x
				if a > larg or i < 0 or i >= sup.size(): continue
				if sup[i] in [0, 4, 5]: sup[i] = 3
				var j := (roundi((z - org.y) * .5) * (med.x / 2 + 1) + roundi((x - org.x) * .5)) * 2 + 1; reb[j] = maxi(reb[j], 250)

func preparar(principal) -> void:
	p = principal; _malha()
	for g in Garagem.GARAGENS:
		var o := lugar(p.mundo.info, g); var b := Basis(Vector3.UP, o[2]); var q: Vector3 = Vector3(o[0], 0, o[1]) + b * Vector3(0, 0, -CASA); q.y = -INF
		for k in [Vector3(-2, 0, 2.8), Vector3(2, 0, 2.8), Vector3(0, 0, 2.8)]: var w: Vector3 = q + b * k; q.y = maxf(q.y, p.mundo.altura(w.x, w.z))
		var no := StaticBody3D.new(); no.collision_layer = 2; no.collision_mask = 0; no.position = q; no.rotation.y = o[2]; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(4.2, 3.4, FUNDO); cs.shape = bx; cs.position.y = 1.2; no.add_child(cs)
		var mi := MeshInstance3D.new(); mi.mesh = malha; mi.visibility_range_end = 420; no.add_child(mi); add_child(no); casas.append(no)
	for f in BOMBAS:
		if not f.has("desenho"): continue
		var o := lugar(p.mundo.info, f); var b := Basis(Vector3.UP, o[2]); var q: Vector3 = Vector3(o[0], 0, o[1]) + b * Vector3(2.35, 0, 0); q.y = p.mundo.altura(q.x, q.z)
		var no := StaticBody3D.new(); no.collision_layer = 2; no.collision_mask = 0; no.position = q; no.rotation.y = o[2]; var cs := CollisionShape3D.new(); var bx := BoxShape3D.new(); bx.size = Vector3(1.0, 1.9, 1.6 if f.desenho == 1 else 4.2); cs.shape = bx; cs.position.y = .95; no.add_child(cs)
		var mi := MeshInstance3D.new(); mi.mesh = malhas_b[f.desenho - 1]; mi.visibility_range_end = 420; no.add_child(mi); add_child(no)
## garagem simples de um carro, com portao de correr; a base desce para o terreno inclinado nao a deixar no ar
func _malha() -> void:
	var w: Mundo = p.mundo; var cor := StandardMaterial3D.new(); cor.vertex_color_use_as_albedo = true; cor.roughness = .85; var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var z := FUNDO / 2
	var cx := func(t: Vector3, o: Vector3, c: Color): w._prim(st, w._cx(t), Transform3D(Basis(), o), c)
	var cal := Color(.74, .72, .66); var barra := Color(.40, .39, .37); var portao := Color(.20, .27, .24)
	cx.call(Vector3(4.2, 2.9, FUNDO), Vector3(0, 1.45, 0), cal); cx.call(Vector3(4.24, 1.9, FUNDO + .04), Vector3(0, -.65, 0), barra); cx.call(Vector3(4.6, .16, FUNDO + .5), Vector3(0, 2.96, .05), barra); cx.call(Vector3(4.5, .10, FUNDO + .4), Vector3(0, 3.08, .05), Color(.52, .24, .16))
	cx.call(Vector3(3.1, 2.42, .06), Vector3(0, 1.23, z), Color(.52, .50, .46)); cx.call(Vector3(2.8, 2.25, .08), Vector3(0, 1.15, z), portao.darkened(.35))
	for i in 9: cx.call(Vector3(2.8, .20, .05), Vector3(0, .15 + i * .25, z + .05), portao)
	cx.call(Vector3(.30, .05, .05), Vector3(0, .95, z + .10), Color(.6, .6, .6)); cx.call(Vector3(.16, .22, .14), Vector3(1.75, 2.35, z + .07), Color(.9, .88, .8)); malha = st.commit(); malha.surface_set_material(0, cor)
	for t in 2:      # bombas de gasolina, sem marca nenhuma
		st.clear(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var L: float = [1.6, 4.2][t]; var claro := Color(.80, .80, .78); var azul := Color(.05, .20, .34); var preto := Color(.03, .03, .035)
		cx.call(Vector3(1.0, .7, L), Vector3(0, -.19, 0), Color(.55, .54, .51))
		for k in ([0.0] if t == 0 else [-1.15, 1.15]):
			cx.call(Vector3(.52, 1.45, .86), Vector3(0, .88, k), claro); cx.call(Vector3(.56, .34, .90), Vector3(0, 1.72, k), azul); cx.call(Vector3(.56, .10, .90), Vector3(0, .22, k), azul)
			for s in [-1.0, 1.0]: cx.call(Vector3(.03, .30, .52), Vector3(.265 * s, 1.30, k), preto); cx.call(Vector3(.10, .26, .10), Vector3(.30 * s, .86, k + .28), preto); cx.call(Vector3(.05, .62, .05), Vector3(.30 * s, .50, k + .34), preto)
		if t == 1: cx.call(Vector3(.26, 4.5, .26), Vector3(0, 2.25, 0), claro); cx.call(Vector3(6.0, .48, 6.6), Vector3(-1.0, 4.62, 0), claro); cx.call(Vector3(6.04, .16, 6.64), Vector3(-1.0, 4.40, 0), azul)
		var mb := st.commit(); mb.surface_set_material(0, cor); malhas_b.append(mb)
