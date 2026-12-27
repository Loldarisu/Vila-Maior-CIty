class_name Rival extends CarroIA
## Adversario das corridas: trava para as curvas, acelera conforme o carro que tem, ultrapassa e evita os outros.
var pericia := 1.0; var casa := 0.0; var nome := ""; var ativo := false; var acabou := -1.0; var forca := 1.0; var meia := 1.9; var nervo := 0.0
var fora := false; var reta := PackedFloat32Array(); var reacao := 0.0      # eliminado; aceleracao em cada m/s, nos arranques, e segundos que demora a sair

func preparar(mu: Mundo, cena: PackedScene, cor: Color, d: Dictionary, prc: PackedVector3Array, p: float, desvio: float, inicio: float, n: String) -> void:
	mundo = mu; nome = n; pericia = p * sqrt(d.get("rival", 1.0)); forca = d.get("rival", 1.0) ** 2; raio = d.raio; lado = desvio; casa = desvio * .5; corpo(d.massa, Vector3(1.78, 1.4, 4.25)); livre_min = 1.1; vlat = 3.2
	rodas = vestir(self, casca, cena, cor, d)
	var l := SpotLight3D.new(); l.position = Vector3(0, .7, -2.1); l.rotation.x = -.05; l.spot_range = 45; l.spot_angle = 36; l.light_energy = 8; add_child(l)
	seguir(medir(prc, 6.4, PackedFloat32Array([38.0]), 5.5)); s = inicio; colocar()
## poe a carrocaria pintada, as rodas e as luzes num corpo; devolve as rodas. Serve tambem para os carros parados do encontro.
static func vestir(raiz: Node3D, pai: Node3D, cena: PackedScene, cor: Color, d: Dictionary) -> Array[Node3D]:
	var r: Array[Node3D] = []
	var c: Node3D = cena.instantiate(); pai.add_child(c); var it := c.find_child("interior", true, false); if it: it.visible = false
	var r0: Node3D = c.find_child("roda", true, false); var t0: Node3D = c.find_child("travao", true, false)
	if r0:
		for i in 4: var e := i % 2 == 0; var no := Node3D.new(); raiz.add_child(no); no.position = Vector3((-1 if e else 1) * d.via * .5, d.raio, (-1 if i < 2 else 1) * d.eixos * .5); var k := r0.duplicate(); no.add_child(k); k.rotation.y = PI if e else 0.0; r.append(no)
		r0.queue_free()
	if t0: t0.queue_free()
	for mi in c.find_children("*", "MeshInstance3D", true, false):
		for j in mi.mesh.get_surface_count():
			var o: Material = mi.mesh.surface_get_material(j)
			if o and o.resource_name == "pintura": var m: StandardMaterial3D = o.duplicate(); m.albedo_color = cor; m.clearcoat_enabled = true; m.clearcoat = 1; m.metallic = .5; m.roughness = .3; mi.set_surface_override_material(j, m)
			elif o and o.resource_name in ["luz_presenca", "luz_travao", "luz_dia", "luz_medios"]: var m: StandardMaterial3D = o.duplicate(); m.emission_enabled = true; m.emission = Color(1, .03, .02) if o.resource_name in ["luz_presenca", "luz_travao"] else Color(.9, .95, 1); m.emission_energy_multiplier = 3; mi.set_surface_override_material(j, m)
	return r
func passo(dt: float, s_jogador: float, outros: Array = []) -> void:
	if not ativo: alvo_v = 0; v = 0; return
	if fora: alvo_v = 0; tr = 4.5; lado = meia; return      # eliminado: encosta e para
	if reta.size():      # arranque: sempre a fundo, a direito
		reacao -= dt; alvo_v = 0.0 if reacao > 0 or acabou >= 0 else 110.0; ac = reta[mini(int(v), reta.size() - 1)] * pericia; return
	var ritmo := pericia * (1 + clampf((s_jogador - s) / 1500.0, -.08, .08)) * (1 + .02 * sin(s * .013 + casa * 9)); alvo_v = limite() * ritmo if acabou < 0 else 0.0; ac = 3.3 * forca * clampf(1.25 - v / 48.0, .2, 1); tr = 7.0; var quer := casa
	for o in outros:
		if o == self: continue
		var e := eixo(o.global_position); var ox := lat + e.x; var ov: float = o.linear_velocity.dot(dir)
		if absf(e.y) < 4.6 and absf(e.x) < 2.15: quer = clampf(ox - signf(e.x if absf(e.x) > .05 else 1.0) * 2.3, -meia, meia)      # lado a lado: da espaco
		elif e.y > 0 and e.y < 7 + v * 1.1 and v > ov - 1 and absf(ox) < meia + 1.2:
			var a := ox - 2.3; var b := ox + 2.3; var pa := a >= -meia; var pb := b <= meia
			if absf(ox - lado) < 2.15: 
				if pa and (not pb or absf(a - lat) <= absf(b - lat)): quer = a
				elif pb: quer = b
			else: quer = lado
			if absf(e.x) < 1.95: alvo_v = minf(alvo_v, maxf(ov + (e.y - 5.4) * 1.1, 0))
	lado = clampf(quer, -meia, meia)
## o adversario volta sempre a corrida, mesmo depois de um piao
func retomar(t: Transform3D) -> bool: projetar(t.origin); return true
func _process(dt: float) -> void: animar(dt)
