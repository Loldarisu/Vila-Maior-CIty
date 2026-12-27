"""Primitivas e pecas de carrocaria que import_car.py acrescenta a um modelo: matriculas, escapes, emblemas, saias.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros. Cada funcao cria objetos soltos; juntar_ao() une-os a malha principal."""
import bpy, bmesh, math
from mathutils import Matrix, Vector
COR = dict(preto=((.012, .012, .013), 0, .6), preto_brilhante=((.02, .02, .022), .3, .2), cromado=((.8, .8, .82), 1, .08), escape_dentro=((.004, .004, .004), 0, .9), vermelho=((.5, .01, .012), .1, .3), matricula=((.6, .6, .58), 0, .5), matricula_azul=((.01, .04, .32), 0, .4),
    interior_escuro=((.022, .022, .024), 0, .62), interior_macio=((.032, .032, .035), 0, .8), interior_tecido=((.035, .035, .038), 0, .9), interior_claro=((.20, .20, .205), 0, .9), interior_teto=((.10, .10, .105), 0, .95), interior_aluminio=((.45, .46, .48), 1, .35), interior_carbono=((.020, .020, .022), .35, .28), costura_azul=((.02, .16, .55), 0, .7), interior_brilho=((.008, .008, .009), 0, .10), ecra=((.01, .012, .016), 0, .12), ecra_azul=((.02, .10, .22), 0, .25), ecra_texto=((.55, .62, .68), 0, .5), costura=((.42, .015, .018), 0, .8), costura_clara=((.4, .4, .41), 0, .8), pele=((.016, .016, .017), 0, .42), espelho=((.8, .8, .82), 1, .05), titanio=((.16, .165, .17), .8, .4), marcador=((.6, .6, .6), 0, .5), ponteiro=((.8, .12, .02), 0, .4), amostrador=((.80, .55, .04), 0, .5), papel=((.62, .60, .52), 0, .9))
MAT = {}; NOVOS = []; COL = None
def preparar(m, ext):
    global MAT, COL; MAT = m; COL = bpy.context.scene.collection; NOVOS.clear()
def mat(n):
    if n not in MAT:
        c, me, r = COR[n]; m = bpy.data.materials.new(n); m.name = n; m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = r; m.use_backface_culling = True; MAT[n] = m
    return MAT[n]
def _reg(o, m): o.data.materials.clear(); o.data.materials.append(mat(m)); NOVOS.append(o); return o
def rot(x=0, y=0, z=0): return Matrix.Rotation(math.radians(z), 4, 'Z') @ Matrix.Rotation(math.radians(y), 4, 'Y') @ Matrix.Rotation(math.radians(x), 4, 'X')
def malha(n, v, f, m, suave=False, T=None):
    import bmesh; me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v], [], f); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    if T: me.transform(T)
    if suave: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38))
    o = bpy.data.objects.new(n, me); COL.objects.link(o); return _reg(o, m)
def caixa(c, d, m, r=.006, R=None, seg=2):
    """Caixa arredondada: centro, dimensoes, material, raio da aresta."""
    x, y, z = [q / 2 for q in d]; v = [(a * x, b * y, e * z) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]; o = malha('caixa', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if r: b = o.modifiers.new('b', 'BEVEL'); b.width = min(r, min(d) * .49); b.segments = seg; b.limit_method = 'NONE'; aplicar(o); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(50))
    o.data.transform(Matrix.Translation(c) @ (R or Matrix())); return o
def aplicar(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
def torno(c, perfil, m, R=None, seg=32, esc=(1, 1), frente=None):
    """Superficie de revolucao em torno de Y: perfil = [(y, raio)]. frente=True vira as normais para -Y (quem conduz); por omissao, para fora."""
    k = len(perfil); v = [(r * math.cos(a) * esc[0], y, r * math.sin(a) * esc[1]) for a in [i * 2 * math.pi / seg for i in range(seg)] for y, r in perfil]; f = [(i * k + j, i * k + j + 1, ((i + 1) % seg) * k + j + 1, ((i + 1) % seg) * k + j) for i in range(seg) for j in range(k - 1)]
    me = bpy.data.meshes.new('torno'); me.from_pydata(v, [], f); fora = sum(p.area * p.normal.dot(Vector((p.center.x, 0, p.center.z)).normalized()) for p in me.polygons); tras = sum(p.area * -p.normal.y for p in me.polygons)
    if frente is None: frente = abs(tras) > abs(fora)
    if (tras if frente else fora) < 0: me.flip_normals()
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(38)); o = bpy.data.objects.new('torno', me); COL.objects.link(o); me.transform(Matrix.Translation(c) @ (R or Matrix())); return _reg(o, m)
def virar(o): o.data.flip_normals(); return o
def tubo(pts, r, m, seg=8, fechado=False, tampas=True):
    """Tubo de raio constante ao longo de pontos."""
    P = [Vector(p) for p in pts]; v, f = [], []; n = len(P); up = None
    for i, p in enumerate(P):
        d = ((P[(i + 1) % n] if fechado or i < n - 1 else p) - (P[i - 1] if fechado or i else p)).normalized(); up = (up or (Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0)))); s = d.cross(up).normalized(); up = s.cross(d).normalized(); v += [p + s * r * math.cos(a) + up * r * math.sin(a) for a in [j * 2 * math.pi / seg for j in range(seg)]]
    for i in range(n if fechado else n - 1): f += [(i * seg + j, i * seg + (j + 1) % seg, ((i + 1) % n) * seg + (j + 1) % seg, ((i + 1) % n) * seg + j) for j in range(seg)]
    if tampas and not fechado: f += [tuple(range(seg)), tuple(range((n - 1) * seg, n * seg))]
    return malha('tubo', v, f, m, True)
OLHO = Vector((0, -.2, .98))      # de onde se ve o habitaculo: as superficies abertas ficam viradas para aqui
def loft(sec, m, sub=1, fechar=False):
    """Superficie entre seccoes com o mesmo numero de pontos [[(x, y, z), ...], ...]."""
    k = len(sec[0]); v = [p for s in sec for p in s]; f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(sec) - 1) for j in range(k if fechar else k - 1)]
    if fechar: f += [tuple(range(k)), tuple(range((len(sec) - 1) * k, len(sec) * k))]
    o = malha('loft', v, f, m)
    if not fechar and sum(q.area * q.normal.dot((OLHO - q.center).normalized()) for q in o.data.polygons) < 0: o.data.flip_normals()
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = sub; aplicar(o)
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(50)); return o
def texto(t, c, alt, m, R=None, fundo=.002, italico=0, negrito=True, esp=1.0):
    """Letras em relevo, de frente para -Y; centradas em c."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = 1; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.shear = italico; cu.extrude = .5; cu.space_character = esp; cu.resolution_u = 2; cu.offset = .012 if negrito else 0
    o = bpy.data.objects.new('t', cu); COL.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); h = max(v.co.y for v in me.vertices) - min(v.co.y for v in me.vertices); k = alt / h
    me.transform(Matrix.Translation(c) @ (R or Matrix()) @ rot(90) @ Matrix.Diagonal((k, k, fundo, 1))); o = bpy.data.objects.new('texto', me); COL.objects.link(o); return _reg(o, m)
def grupo(nome, pai=None, base=None):
    """Une as pecas pendentes numa malha nova, filha de 'pai'."""
    g = list(NOVOS); NOVOS.clear(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active = g[0]
    if len(g) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome
    if base: o.data.transform(base)
    o.parent = pai; return o
def juntar_ao(ext):
    if not NOVOS: return
    g = list(NOVOS); NOVOS.clear(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; ext.select_set(True); bpy.context.view_layer.objects.active = ext; bpy.ops.object.join()
# ------------------------------------------------------------------ pecas
def superficie(ext):
    """Devolve f(x, z, s): y da carrocaria visto da frente (s=1) ou de tras (s=-1)."""
    from mathutils.bvhtree import BVHTree
    B = BVHTree.FromPolygons([ext.matrix_world @ v.co for v in ext.data.vertices], [p.vertices[:] for p in ext.data.polygons])
    def f(x, z, s): h = B.ray_cast(Vector((x, 4 * s, z)), Vector((0, -s, 0)))[0]; return h.y if h else 2 * s
    return f
def matriculas(L, ext):
    """L = [[z, lado (1 frente, -1 tras), inclinacao]]: a chapa portuguesa de 52 x 11 cm fica encostada a carrocaria."""
    f = superficie(ext)
    for z, s, inc in L: y = s * max(s * f(x, z + d, s) for x in (-.24, -.12, 0, .12, .24) for d in (-.05, 0, .05)) + s * .006; R = rot(inc * s); caixa((0, y, z), (.54, .010, .13), 'preto', .003, R); caixa((0, y + s * .006, z), (.52, .006, .11), 'matricula', 0, R)
# ------------------------------------------------------------------ autocolante: a traseira de um Clio 2, desenhada por nos em recorte de vinil (x para a direita, y para cima, largura 1)
CLIO_TRAS = dict(
    corpo=[(-.50, .30), (-.505, .42), (-.485, .52), (-.43, .60), (-.385, .74), (-.335, .84), (-.25, .885), (0, .90)],
    vidro=[(0, .605), (-.20, .608), (-.32, .612), (-.350, .635), (-.32, .72), (-.285, .795), (-.22, .825), (0, .835)],
    farolim=[(-.475, .50), (-.42, .585), (-.385, .575), (-.350, .47), (-.325, .405), (-.40, .395), (-.475, .405)],
    para_choques=[(-.50, .275), (-.49, .13), (-.44, .09), (0, .085)],
    matricula=[(-.18, .375), (.18, .375), (.18, .455), (-.18, .455)], losango=[(0, .475), (.032, .515), (0, .555), (-.032, .515)],
    roda=[(-.455, .075), (-.45, .0), (-.335, .0), (-.33, .075)])
def autocolante(x, z, larg, ext, m='autocolante', desvio=.0012):
    """Vinil liso colado na traseira do carro, centrado em (x, z); segue a superficie da carrocaria."""
    from shapely.geometry import Polygon, MultiPoint; from shapely.ops import triangulate, unary_union
    f = superficie(ext); D = CLIO_TRAS
    def forma(P, n=2):      # contorno com cantos arredondados (Chaikin); os que passam pelo meio (x = 0) sao espelhados num so
        if any(abs(a) < 1e-6 for a, _ in P) and all(a <= 1e-6 for a, _ in P): P = P + [(-a, b) for a, b in P[::-1] if abs(a) > 1e-6]
        for _ in range(n): P = [(a[0] * (1 - k) + b[0] * k, a[1] * (1 - k) + b[1] * k) for a, b in zip(P, P[1:] + P[:1]) for k in (.2, .8)]
        return Polygon(P).buffer(0)
    par = lambda P, n=2: unary_union([forma(P, n), forma([(-a, b) for a, b in P], n)])
    S = forma(D['corpo']).difference(unary_union([forma(D['vidro']), par(D['farolim']), forma(D['matricula'], 0), forma(D['losango'], 0)])); S = unary_union([S, forma(D['para_choques']), par(D['roda'], 0)]); v, F = [], []
    for G in getattr(S, 'geoms', [S]):
        B = [q for r in [G.exterior, *G.interiors] for q in r.segmentize(.012).coords[:-1]]; x0, y0, x1, y1 = G.bounds; from shapely.geometry import Point
        B += [(a, b) for a in [x0 + .04 * i for i in range(int((x1 - x0) / .04) + 1)] for b in [y0 + .04 * i for i in range(int((y1 - y0) / .04) + 1)] if G.buffer(-.012).contains(Point(a, b))]
        for T in triangulate(MultiPoint(B)):
            if not G.contains(T.representative_point()) or T.area < 1e-8: continue
            q = list(T.exterior.coords)[:3]; k = len(v)
            for a, b in q: X, Z = x + a * larg, z + (b - .45) * larg; v.append((X, f(X, Z, -1) - desvio, Z))
            A = [Vector(e) for e in v[k:]]; F.append([k, k + 1, k + 2] if (A[1] - A[0]).cross(A[2] - A[0]).y < 0 else [k, k + 2, k + 1])
    return malha('autocolante', v, F, m)
def ponteira(x, y, z, r=.036, comp=.13, m='cromado', esc=(1, 1)):
    """Ponta de escape virada para tras (-Y)."""
    torno((x, y, z), [(comp, r * .92), (.008, r), (0, r), (-.003, r * .95), (.004, r * .88), (comp, r * .84)], m, None, 28, esc, False); torno((x, y + comp * .7, z), [(0, .0005), (0, r * .86)], 'escape_dentro', None, 20, esc, True)
def travao(pai, r, cor='vermelho'):
    """Disco e pinca para modelos que nao os trazem; a face de fora da roda fica em +X."""
    R = rot(0, 0, 90); torno((.02, 0, 0), [(-.012, r * .42), (-.012, r), (.012, r), (.012, r * .42)], 'interior_aluminio', R, 40); torno((.03, 0, 0), [(-.03, r * .44), (.02, r * .42), (.02, .0005)], 'preto', R, 24); caixa((.02, -r * .80, 0), (.075, r * .42, r * .95), cor, .012); grupo('travao_malha', pai)
RALI = dict(ppm=495, lado=(2.06, 1.46), topo=.90)      # atlas de 2048 x 3072: lado direito, lado esquerdo, topo (frente do carro para a direita), frente e traseira
def pintura_rali(ext, img):
    """Projeta a decoracao na pintura: cada face usa o lado, o topo, a frente ou a traseira, conforme para onde esta virada."""
    N = [m.name for m in ext.data.materials]; k = N.index('pintura'); uv = ext.data.uv_layers.active.data; q = RALI['ppm']; W, H = 2048, 3072
    for p in ext.data.polygons:
        if p.material_index != k: continue
        n = p.normal; a = (abs(n.x), abs(n.y) * .8, abs(n.z)); e = a.index(max(a))
        for i in p.loop_indices:
            c = ext.data.vertices[ext.data.loops[i].vertex_index].co
            if e == 0: u, v = (1024 + c.y * q, 722 - c.z * q) if n.x > 0 else (1024 - c.y * q, 1445 - c.z * q)
            elif e == 2: u, v = 1024 + c.y * q, 1445 + 450 + c.x * q
            else: u, v = (470 - c.x * q, 3060 - c.z * q) if n.y > 0 else (1410 + c.x * q, 3060 - c.z * q)
            uv[i].uv = (u / W, 1 - v / H)
    m = ext.data.materials[k]; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); t.image.pack(); nt.links.new(t.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
def r34(ext):
    caixa((0, 2.03, .36), (1.36, .01, .34), 'preto', 0); caixa((0, 2.05, .62), (.70, .01, .15), 'preto', 0); caixa((0, -2.02, .27), (1.36, .01, .14), 'preto', 0)
def leon_fr(ext):
    """O que distingue um FR de um Leon normal: dupla ponta de escape a esquerda, difusor com aletas, saias, labio dianteiro e emblemas."""
    f = superficie(ext); caixa((0, 2.02, .29), (1.12, .01, .20), 'preto', 0); caixa((0, 2.0, .59), (.80, .01, .17), 'preto', 0)
    for x in (-.50, -.415): ponteira(x, f(x, .30, -1) - .035, .262, .039, .20)
    ys = lambda x, z: f(x, z, -1)
    for x in (-.24, -.08, .08, .24): caixa((x, ys(x, .33) + .012, .318), (.010, .05, .085), 'preto_brilhante', .003, rot(-12))
    xs = [-.66 + i * .06 for i in range(23)]; loft([[(x, ys(x, .375) + a, z) for a, z in ((.01, .392), (-.010, .388), (-.010, .372), (.01, .368))] for x in xs], 'preto_brilhante', 1)
    xs = [-.78 + i * .06 for i in range(27)]; loft([[(x, f(x, .20, 1) + a, z) for a, z in ((-.03, .180), (.016, .176), (.018, .166), (-.05, .160))] for x in xs], 'preto_brilhante', 1)
    for s in (-1, 1): caixa((s * .868, 0, .205), (.05, 1.86, .06), 'pintura', .018, rot(0, s * 14)); caixa((s * .872, 0, .176), (.05, 1.80, .012), 'preto_brilhante', .004)
    for t, dx, m in (('F', -.021, 'cromado'), ('R', .021, 'vermelho')):
        y = f(-.215, .575, 1); texto(t, (-.215 - dx, y + .003, .575), .034, m, rot(0, 0, 180), .006, .25); y = ys(.335 + dx, .795); texto(t, (.335 + dx, y - .002, .795), .038, m, rot(-20, 0, 9), .006, .25)
def lancia(ext):
    """Preparacao de rali: chapa de protecao por baixo, ganchos de reboque e presencas separadas dos travoes."""
    N = [m.name for m in ext.data.materials]; k = N.index('luz_travao'); e = ext.data.materials[k].copy(); e.name = 'luz_presenca'; MAT['luz_presenca'] = e; ext.data.materials.append(e); L = [p for p in ext.data.polygons if p.material_index == k]; meio = (min(p.center.z for p in L) + max(p.center.z for p in L)) / 2
    for p in L:
        if p.center.z < meio: p.material_index = len(N)
    f = superficie(ext); caixa((0, 1.72, .235), (.92, .46, .014), 'interior_aluminio', .004, rot(10))
    for x, s in ((.42, 1), (-.42, -1)): y = f(x, .33, s); torno((x, y + s * .02, .33), [(-.008, .030), (.008, .030), (.008, .020), (-.008, .020), (-.008, .030)], 'vermelho', rot(0, 0, 90), 20)
def m2(ext):
    """Fecha por dentro as frestas das portas e dos vidros laterais, por onde se via a rua, e tapa o fundo atras das rodas."""
    import bmesh; k = [m.name for m in ext.data.materials].index('preto'); b = bmesh.new(); b.from_mesh(ext.data); g = [q for q in b.faces if q.material_index == k and all(abs(v.co.x) < .80 and -.96 < v.co.y < .96 and v.co.z < 1.08 for v in q.verts) and max(v.co.z for v in q.verts) > .45]; print('chapa do habitaculo apagada:', len(g)); bmesh.ops.delete(b, geom=g, context='FACES'); b.to_mesh(ext.data); b.free()
    for s in (-1, 1): caixa((s * .735, .02, .55), (.02, 1.96, .60), 'preto', 0); caixa((s * .60, 0, .30), (.40, 1.96, .02), 'preto', 0); tubo([(s * (x - .025), y, z) for x, y, z in ((.745, -.515, .90), (.705, -.555, 1.06), (.655, -.600, 1.20), (.590, -.645, 1.32))], .034, 'preto', 8)
def s2000(ext):
    """S2000: vidros das portas (o modelo vinha com eles abertos) e piscas dentro dos farois."""
    from mathutils.bvhtree import BVHTree
    L = ((.885, .03, -.74, .715, .745), (.97, .0, -.73, .672, .658), (1.03, -.01, -.75, .645, .622), (1.09, -.05, -.75, .612, .588), (1.15, -.10, -.73, .575, .550), (1.178, -.14, -.69, .552, .540))
    for s in (-1, 1):
        loft([[(s * (a + (b - a) * t + .008 * math.sin(math.pi * t)), y0 + (y1 - y0) * t, z) for t in [i / 6 for i in range(7)]] for z, y0, y1, a, b in L], 'vidro', 0)
        if sum(q.normal.x * s * q.area for q in NOVOS[-1].data.polygons) < 0: virar(NOVOS[-1])
    M = ext.matrix_world; N = [m.name for m in ext.data.materials]; B = BVHTree.FromPolygons([M @ v.co for v in ext.data.vertices], [q.vertices[:] for q in ext.data.polygons if N[q.material_index] not in ('farol_vidro', 'farolim_vidro')])
    for s in (-1, 1):
        n = 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq'; COR.setdefault(n, ((.75, .22, .01), 0, .15))
        for x, z, d, r in ((.665, .640, 1, .024), (.452, .728, -1, .021)):
            h = B.ray_cast(Vector((s * x, 3 * d, z)), Vector((0, -d, 0)))[0]
            if h: torno((s * x, h.y + .004 * d, z), [(-.01, r), (.004, r * .9), (.008, .0005)], n, rot(0, 0, 0 if d > 0 else 180), 24, frente=False); print('pisca', [round(k, 3) for k in h])
