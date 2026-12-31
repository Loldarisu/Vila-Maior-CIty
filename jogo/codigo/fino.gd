class_name Fino extends Node3D
## Um fino: copo esguio de 20 cl em cima de uma base de cartao, com cerveja, espuma e vidro embaciado. A base fica na mesa; 'copo' e o que se leva a boca.
## Medidas em metros, com a origem do copo no fundo. O nivel e o cimo da espuma, no eixo do copo.
const GOLES := 8; const ALTO := .150; const BOCA := .0272; const CHEIO := .146; const VAZIO := .0150; const PEGA := .078; const ESPUMA := .025; const NA_BASE := .0026
var copo: Node3D; var cerveja: MeshInstance3D; var m_cer: ShaderMaterial; var m_vid: ShaderMaterial
var nivel := CHEIO; var espuma := ESPUMA; var idade := 0.0; var _ant := Vector3.INF; var _vel := Vector3.ZERO; var _bal := Vector2.ZERO; var _vb := Vector2.ZERO

func fazer(e: Esplanada) -> void:
	m_cer = ShaderMaterial.new(); m_cer.shader = load("res://shaders/cerveja.gdshader"); m_vid = ShaderMaterial.new(); m_vid.shader = load("res://shaders/copo.gdshader"); m_vid.set_shader_parameter("cheio", CHEIO); m_vid.set_shader_parameter("passo", (CHEIO - VAZIO) / GOLES); m_vid.render_priority = 1
	var cr := Color(.80, .74, .62); var ve := Color(.42, .09, .08)
	e._malha(func(st): e._torno(st, [Vector2(0, .0024), Vector2(.034, .0024)], cr); e._torno(st, [Vector2(.034, .0024), Vector2(.0375, .0024)], ve); e._torno(st, [Vector2(.0375, .0024), Vector2(.0465, .0024), Vector2(.0472, .0014), Vector2(.0465, 0), Vector2(0, 0)], cr), e._cor, self)
	copo = Node3D.new(); add_child(copo); copo.position.y = NA_BASE
	cerveja = e._malha(func(st): e._torno(st, [Vector2(0, .1495), Vector2(.0260, .1495), Vector2(.0225, .080), Vector2(.0186, .0165), Vector2(.0165, .0136), Vector2(0, .0132)], Color.WHITE), m_cer, copo)
	e._malha(func(st): e._torno(st, [Vector2(0, .0130), Vector2(.0168, .0133), Vector2(.0189, .0165), Vector2(.0228, .080), Vector2(.0263, .1495), Vector2(.0270, .1508), Vector2(.0279, .1495), Vector2(.0245, .080), Vector2(.0208, .012), Vector2(.0212, .0015), Vector2(.0200, 0), Vector2(0, 0)], Color.WHITE), m_vid, copo)
	encher(1.0)
## resta: 1 cheio, 0 vazio
func encher(resta: float) -> void: nivel = lerpf(VAZIO, CHEIO, clampf(resta, 0, 1)); _mostra()
func tirado() -> void: idade = 0; _ant = Vector3.INF; _bal = Vector2.ZERO; _vb = Vector2.ZERO; copo.transform = Transform3D(Basis(), Vector3(0, NA_BASE, 0)); encher(1.0)
## quanto se inclina o copo para a cerveja chegar a beira
func inclina() -> float: return clampf(atan2(ALTO - nivel, BOCA) + .06, .30, 1.30)
## a espuma vai baixando, o vidro vai embaciando e a cerveja baloica um pouco quando o copo se mexe
func passo(dt: float) -> void:
	if dt <= 0: return
	idade += dt; var q := copo.global_position
	if _ant == Vector3.INF: _ant = q; _vel = Vector3.ZERO
	var v := (q - _ant) / dt; var ac := (v - _vel).limit_length(.8) / dt; _ant = q; _vel = v; _vb += (-_bal * 210.0 - _vb * 7.0 + Vector2(ac.x, ac.z).limit_length(6) * 2.2) * dt; _bal = (_bal + _vb * dt).limit_length(.16); _mostra()
func _mostra() -> void:
	var resta := (nivel - VAZIO) / (CHEIO - VAZIO); espuma = maxf(.0032, ESPUMA * exp(-idade / 110.0) * (.45 + .55 * resta)) if resta > .01 else .0012
	m_vid.set_shader_parameter("nivel", nivel); m_vid.set_shader_parameter("suor", .35 + .65 * clampf(idade / 40.0, 0, 1)); m_cer.set_shader_parameter("espuma", espuma)
	if copo.is_inside_tree(): m_cer.set_shader_parameter("centro", copo.global_transform * Vector3(0, nivel, 0)); m_cer.set_shader_parameter("cima", Vector3(-_bal.x, 1, -_bal.y).normalized())
