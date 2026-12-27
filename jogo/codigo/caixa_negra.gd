class_name CaixaNegra extends Node
## Grava no registo do jogo (user://logs) onde esta o carro e o que o jogo esta a fazer, para se perceber a causa se fechar ou bloquear.
## Um fio a parte vigia o jogo: ao fim de 4 s sem um fotograma escreve a fase em que ficou; ao fim de 12 s a conduzir,
## guarda o jogo e abre outra vez no mesmo sitio, para nao ser preciso fecha-lo a mao.
const LIMITE := 4000; const REABRE := 12000; const RETOMA := "user://retoma.json"
static var fase := "a abrir"
var p; var fio := Thread.new(); var parar := false; var batida := 0; var resumo := ""; var t := 0.0; var avisado := false; var seguro := false; var onde := {}; var espaco := 1; var desenhos := 0

func preparar(principal) -> void:
	p = principal; process_mode = Node.PROCESS_MODE_ALWAYS; batida = Time.get_ticks_msec(); print("Jogo %s, %s, %d fios, %s %s" % [ProjectSettings.get_setting("application/config/version"), OS.get_processor_name(), OS.get_processor_count(), RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_api_version()]); fio.start(_vigiar)
	RenderingServer.frame_pre_draw.connect(func(): fase = "desenhar a imagem"); RenderingServer.frame_post_draw.connect(func(): fase = "entre imagens"; desenhos += 1)
	get_tree().physics_frame.connect(func(): fase = "fisica")
func _process(_dt: float) -> void:
	var agora := Time.get_ticks_msec(); t -= (agora - batida) / 1000.0; batida = agora; seguro = p != null and p.jogando and not p.carrega.visible and p.teste == null
	if t > 0 or p == null or p.carro == null: return
	t = 2.0; if seguro: onde = p.estado(); espaco = p.espaco
	var c: Carro = p.carro; var o := c.global_position
	resumo = "%s em (%.0f, %.0f, %.0f) a %.0f km/h, dano %.2f, hora %.1f, camara %d, %d FPS, memoria %d MB, video %d MB, zonas %d + %d a preparar, prova %s, materiais %d" % [p.gar.atual, o.x, o.y, o.z, c.vel * 3.6, c.dano, p.hora, p.cam.modo, Engine.get_frames_per_second(), OS.get_static_memory_usage() / 1048576, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576, p.mundo.blocos.size(), p.mundo.pedidos.size(), p.trab.fase, Aquecer.contas()]
	print("%.0f s: %s" % [Time.get_ticks_msec() / 1000.0, resumo])
func _vigiar() -> void:
	var ult := -1; var voltas := 0      # conta voltas, e nao o relogio: assim o PC a acordar da suspensao nao parece uma paragem
	while not parar:
		OS.delay_msec(250); voltas = voltas + 1 if batida == ult else 0; ult = batida; var d := voltas * 250
		if d >= REABRE and seguro and onde.size(): _reabrir()
		if d > LIMITE and not avisado: avisado = true; printerr("BLOQUEIO: sem fotogramas ha %d ms, fase '%s'. Ultimo estado: %s" % [d, fase, resumo]); _sondar()
		elif d < 1000 and avisado: avisado = false; printerr("O jogo voltou a andar, fase '%s'" % fase)
## o que ainda responde quando a imagem para: serve para separar a placa grafica, o som e as tarefas em paralelo
func _sondar() -> void:
	var a := desenhos; var id := WorkerThreadPool.add_task(func(): pass, true); OS.delay_msec(1000)
	printerr("Sondagem: tarefas em paralelo %s, som ha %.2f s, imagens desenhadas %d (+%d), fase '%s'" % ["respondem" if WorkerThreadPool.is_task_completed(id) else "PARADAS", AudioServer.get_time_since_last_mix(), desenhos, desenhos - a, fase])
func _reabrir() -> void:
	seguro = false; var f := FileAccess.open(p.JOGO % espaco, FileAccess.WRITE); f.store_string(JSON.stringify(onde)); f.close()
	var antes := 0; if FileAccess.file_exists(RETOMA): var j = JSON.parse_string(FileAccess.get_file_as_string(RETOMA)); if j is Dictionary: antes = int(j.get("vezes", 0)) if Time.get_unix_time_from_system() - float(j.get("quando", 0)) < 180 else 0
	if antes >= 2: printerr("Ja reabriu %d vezes seguidas: nao volta a tentar" % antes); return
	f = FileAccess.open(RETOMA, FileAccess.WRITE); f.store_string(JSON.stringify({espaco = espaco, vezes = antes + 1, quando = Time.get_unix_time_from_system()})); f.close()
	var troca := OS.has_feature("windows") and RenderingServer.get_current_rendering_driver_name() == "vulkan" and usar_dx12(true)
	printerr("O jogo nao voltou: guardado e aberto de novo%s" % (", em DirectX 12" if troca else "")); OS.create_instance(PackedStringArray((["--rendering-driver", "d3d12"] if troca else []) + ["--", "--retoma"])); OS.delay_msec(300)
	if OS.has_feature("windows"): var x := Thread.new(); x.start(func(): OS.crash("Paragem do jogo: relatorio para ver onde ficou preso")); OS.delay_msec(10000)      # o Windows guarda onde estava cada fio em CrashDumps; se demorar, fecha-se na mesma
	OS.kill(OS.get_process_id())
## A paragem foi sempre com o Vulkan numa placa NVIDIA, a espera da placa; com o DirectX 12 o caminho e outro. O motor le este ficheiro ao lado do .exe antes de abrir a janela
static func ficheiro_dx12() -> String: return OS.get_executable_path().get_base_dir().path_join("override.cfg")
static func tem_dx12(f := ficheiro_dx12()) -> bool: return FileAccess.file_exists(f)
static func usar_dx12(sim: bool, f := ficheiro_dx12()) -> bool:
	if not sim: return not FileAccess.file_exists(f) or DirAccess.remove_absolute(f) == OK
	var a := FileAccess.open(f, FileAccess.WRITE); if a == null: return false
	a.store_string("[rendering]\nrendering_device/driver.windows=\"d3d12\"\n"); a.close(); return true
static func retomar() -> int:
	if not FileAccess.file_exists(RETOMA): return 0
	var j = JSON.parse_string(FileAccess.get_file_as_string(RETOMA)); return int(j.get("espaco", 0)) if j is Dictionary else 0
func _notification(q: int) -> void:
	if q == NOTIFICATION_WM_CLOSE_REQUEST: print("Pedido para fechar a janela")
func _exit_tree() -> void:
	print("Jogo fechado normalmente"); parar = true
	if fio.is_started(): fio.wait_to_finish()
