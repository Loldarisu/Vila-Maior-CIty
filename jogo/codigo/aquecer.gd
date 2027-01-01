class_name Aquecer extends Node3D
## Mostra uma amostra minuscula de cada material do jogo atras do ecra de carregamento, para a placa grafica os preparar ai.
## Sem isto, eram preparados quando apareciam pela primeira vez, a meio da conducao, e a imagem parava.
static var feito := false

static func tudo(p) -> void:
	if feito or DisplayServer.get_name() == "headless": return
	feito = true; var a := Aquecer.new(); p.add_child(a); await a._mostrar(p)
func _amostra(m: Mesh, mat: Material = null, gi := GeometryInstance3D.GI_MODE_STATIC) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.gi_mode = gi; if mat: mi.material_override = mat
	return mi
func _por(n: Node3D, i: int) -> void:      # em grelha, pequenas, a frente da camara
	add_child(n); n.position = Vector3((i % 12 - 5.5) * .12, (i / 12 - 3) * .1, 0); n.scale = Vector3.ONE * .002
func _varias(m: Mesh, dados: bool) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = dados; mm.mesh = m; mm.instance_count = 1; mm.set_instance_transform(0, Transform3D())
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; return mi
func _mostrar(p) -> void:
	var w: Mundo = p.mundo; var i := 0
	global_transform = p.cam.global_transform.translated_local(Vector3(0, 0, -1.2))
	var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = PackedVector3Array([Vector3(-9, 0, 0), Vector3(9, 0, 0), Vector3(0, 9, 0)]); ar[Mesh.ARRAY_NORMAL] = PackedVector3Array([Vector3.BACK, Vector3.BACK, Vector3.BACK]); ar[Mesh.ARRAY_TEX_UV] = PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.DOWN]); ar[Mesh.ARRAY_TEX_UV2] = ar[Mesh.ARRAY_TEX_UV]; ar[Mesh.ARRAY_COLOR] = PackedColorArray([Color.WHITE, Color.WHITE, Color.WHITE]); ar[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 1])
	for k in w.mats: var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar, [], {}, w.formato(k)); m.surface_set_material(0, w.mats[k]); _por(_amostra(m), i); i += 1
	for m in [w.malha_cand, w.malha_cand_b, w.malha_poste, w.malha_torre] + w.arv_malhas: _por(_varias(m, false), i); i += 1
	_por(_varias(w.imp_malha, true), i); i += 1
	var luz := _varias(w.brilho.multimesh.mesh, false); luz.multimesh.instance_count = 0; luz.multimesh.use_colors = true; luz.multimesh.instance_count = 1; luz.multimesh.set_instance_transform(0, Transform3D()); luz.multimesh.set_instance_color(0, Color.WHITE); _por(luz, i); i += 1      # o ponto de luz dos candeeiros
	_por(_amostra(p.semaforos.malha), i); i += 1; _por(_amostra(p.policia.malha_radar), i); i += 1; _por(_amostra(p.locais.malha), i); i += 1; _por(_amostra(p.policia.malha_placa), i); i += 1; _por(_amostra(QuadMesh.new(), Mundo.material_placa()), i); i += 1
	for m in p.portagens.malhas.slice(0, 1) + p.portagens.vias.filter(func(v): return not v.verde).slice(0, 1).map(func(v): return v.luz.mesh) + [p.portagens._malha_braco()]: _por(_amostra(m), i); i += 1
	for m in p.esplanada.amostras(): _por(_amostra(m, null, GeometryInstance3D.GI_MODE_DISABLED), i); i += 1
	for n in p.pessoas.amostras(): _por(n, i); i += 1
	var vistos := {}
	for l in w.adereços_bloco.values():
		for a in l:
			if a.t in ["stop", "give_way", "paragem", "localidade", "candeeiro", "poste", "torre"] or vistos.has(a.t) or a.get("k", "") == "casas": continue
			vistos[a.t] = true; _por(w._no_adereço(a, Vector3(a.x, a.y, a.z)), i); i += 1
	Frota.preparar(); var carro := Frota.vestir(self, self, 0, Color.WHITE, 0, false).casca as MeshInstance3D; Frota.brilho(carro).visible = true; for l in carro.get_children(): l.visibility_range_begin = 0
	Frota.luzes(carro, Vector3(1, 1, 0)); remove_child(carro); _por(carro, i); i += 1
	for k in ["escuro", "azul", "luz"]: _por(_amostra(Perseguicao.malha_caixa(), Perseguicao.material(k)), i); i += 1
	_por(_amostra(p.efeitos.malha.mesh, Fantasma.material(), GeometryInstance3D.GI_MODE_DISABLED), i); i += 1
	_por(_amostra(p.efeitos.chapa_solta(), null, GeometryInstance3D.GI_MODE_DISABLED), i)      # a carrocaria amolgada tem outro formato
	for k in ["preto", "cor0", "cor1", "cor2"]: var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, Pecas.amostra()); i += 1; _por(_amostra(am, Pecas.material(k, p.carro), GeometryInstance3D.GI_MODE_DISABLED), i)      # pecas da garagem
	i += 1; _por(_amostra(w.malha_cand, Turnos._pintura(), GeometryInstance3D.GI_MODE_DISABLED), i); i += 1; _por(Condutor.amostra(), i)
	for f in p.efeitos.fumo: f.emitting = true; f.global_position = global_position
	var pr: GPUParticles3D = p.efeitos.preto; var bola := pr.draw_pass_1; pr.draw_pass_1 = p.efeitos.bola[1]; pr.emitting = true; pr.global_position = global_position      # a do Golf IV; a normal e igual a dos pneus
	for l in get_tree().get_nodes_in_group("luz_loja"): l.visible = true
	var t := Time.get_ticks_msec(); var antes := -1; var iguais := 0
	for k in 60:
		await get_tree().process_frame; var c := contas(); iguais = iguais + 1 if c == antes else 0; antes = c
		if k > 5 and iguais >= 4: break
	print("Materiais preparados no carregamento: %d em %.1f s" % [contas(), (Time.get_ticks_msec() - t) / 1000.0]); pr.draw_pass_1 = bola; queue_free()
static func contas() -> int:
	var s := 0
	for m in [Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]: s += int(Performance.get_monitor(m))
	return s
