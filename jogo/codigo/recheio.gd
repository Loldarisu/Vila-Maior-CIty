class_name Recheio
## Pecas pequenas das ruas e das casas (vasos, caixotes, contentores, entradas, setas, estendais...), feitas por tools/povoar.py em recheio/X_Z.bin.
## Cada bloco vem em quadrados de 64 m, uma malha por material: desenham-se so de perto e pesam uma chamada cada.
const ALCANCE := {peq = 115.0, med = 200.0, sinal = 290.0, luz = 260.0, acesso = 190.0}      # ate ao meio do quadrado
const MATERIAL := {peq = "detalhe", med = "detalhe", sinal = "sinais", luz = "luzinha", acesso = "paralelo"}
static func materiais(m: Mundo) -> void:
	m.mats.luzinha = m.material_luz(); m.mats.sinais = m.sh("placas", {atlas = load(m.pasta + "/sinais_rua.png") if ResourceLoader.exists(m.pasta + "/sinais_rua.png") else null})
## corre noutra thread: so le e faz contas
static func ler(m: Mundo, c: Vector2i, r: Dictionary, faces: PackedVector3Array) -> void:
	r.recheio = []; var d := m._ler_bin("%s/recheio/%d_%d.bin" % [m.pasta, c.x, c.y]); if d.is_empty(): return
	var o: int = d.o
	for s in d.h.s: r.recheio.append({t = "recheio", lay = s[0], ar = m._sup_arrays(d.b, o, s[3], s[4])}); o += int(s[3]) * 56 + int(s[4]) * 4
	faces.append_array(d.b.slice(o, o + int(d.h.col) * 12).to_vector3_array())
static func no(m: Mundo, a: Dictionary) -> MeshInstance3D:
	var k: String = MATERIAL[a.lay]; var q := ArrayMesh.new(); q.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a.ar, [], {}, m.formato(k)); q.surface_set_material(0, m.mats[k])
	var mi := MeshInstance3D.new(); mi.mesh = q; mi.layers = Noite.FIXO; mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; mi.visibility_range_end = ALCANCE[a.lay]; if a.lay != "med": mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi
