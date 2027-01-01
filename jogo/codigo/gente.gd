class_name Gente
## Malhas e material das pessoas da vila: quatro corpos, cada um em tres niveis de pormenor (tools/build_gente.py), com o mesmo shader e as medidas de cada um.
const CORPOS := ["homem", "mulher", "idoso", "idosa"]
enum {DE_PE, CONVERSA, TELEMOVEL, BEBE, SENTADO, SENTADO_BEBE, SENTADO_CONVERSA, LE, VARRE, BRACOS, BOLSOS, CAVA, ACENA, BENGALA, LIMPA, FUMA}      # poses de shaders/gente.gdshader
const P_BONE := 2; const P_AVENTAL := 4; const P_CHAVENA := 8; const P_TELEMOVEL := 16; const P_SACO := 32; const P_VASSOURA := 64; const P_ENXADA := 128; const P_JORNAL := 256; const P_CRIANCA := 512; const P_BENGALA := 2048
static var _m: Array = []
## [corpo][0 perto, 1 a meia distancia, 2 longe e sombras]
static func malhas() -> Array:
	if _m.size(): return _m
	var f := FileAccess.get_file_as_bytes("res://pessoas/gente.bin"); var raw := f.slice(4).decompress(f.decode_s32(0), FileAccess.COMPRESSION_GZIP); var hl := raw.decode_s32(0); var h: Dictionary = JSON.parse_string(raw.slice(4, 4 + hl).get_string_from_utf8()); var o := 4 + hl; var sh: Shader = load("res://shaders/gente.gdshader")
	for g in 4:
		var mt := ShaderMaterial.new(); mt.shader = sh; var d: Dictionary = h.med[CORPOS[g]]
		for k in d: mt.set_shader_parameter(k, Vector3(d[k][0], d[k][1], d[k][2]) if d[k] is Array else d[k])
		mt.set_shader_parameter("curva", [0.0, 0.0, .13, .16][g]); var par := []
		for p in 3:
			var s: Array = h.s[g * 3 + p]; var nv := int(s[1]); var ar := []; ar.resize(Mesh.ARRAY_MAX); ar[Mesh.ARRAY_VERTEX] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12; ar[Mesh.ARRAY_NORMAL] = raw.slice(o, o + nv * 12).to_vector3_array(); o += nv * 12
			ar[Mesh.ARRAY_TEX_UV] = raw.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8; ar[Mesh.ARRAY_TEX_UV2] = raw.slice(o, o + nv * 8).to_vector2_array(); o += nv * 8 + nv * 16
			ar[Mesh.ARRAY_INDEX] = raw.slice(o, o + int(s[2]) * 4).to_int32_array(); o += int(s[2]) * 4; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, ar); m.surface_set_material(0, mt); par.append(m)
		_m.append(par)
	return _m
