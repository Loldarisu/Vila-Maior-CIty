"""Habitaculos feitos a medida de cada carro. import_car.py chama fazer(nome, pecas, exterior, interior_existente).
Eixos: frente = +Y, direita = +X, chao em z = 0, metros. lado = -1 com volante a esquerda, 1 com volante a direita."""
import bpy, math
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
K = None
def fazer(nome, pecas, ext, inn):
    global K; K = pecas; inn = inn or _vazio('interior'); velhas = [o for o in inn.children if o.type == 'MESH']; globals()[nome](ext, inn, velhas); abrir_vidros(ext) if nome != 'clio' else None      # os vidros do Clio ja tem uma so face
    o = K.grupo('interior_malha', inn)
    if velhas:
        bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in velhas + [o]]; bpy.context.view_layer.objects.active = velhas[0]; bpy.ops.object.join(); velhas[0].name = 'interior_malha'
def _vazio(n, pai=None): e = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(e); e.parent = pai; return e
def _bvh(objs, fora=()):
    V, F = [], []
    for o in objs:
        N = [m.name for m in o.data.materials]; k = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[i + k for i in p.vertices] for p in o.data.polygons if N[p.material_index] not in fora]
    return BVHTree.FromPolygons(V, F)
def _bvh_de(o, mat): N = [m.name for m in o.data.materials]; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons if N[p.material_index] == mat])
# ------------------------------------------------------------------ forro: o tejadilho e os pilares copiam a carrocaria por dentro, por isso as janelas ficam com a forma certa
def forro(ext, y0, y1, z0, recuo=.022, centros=(-1.1, -.5, .1), mat='interior_teto', beira=.009, saltar_espelho=False, pretos=('preto', 'preto_brilhante', 'pintura'), furos=0):
    M = ext.matrix_world; N = [m.name for m in ext.data.materials]; V = [M @ v.co for v in ext.data.vertices]; P = ext.data.polygons; B = BVHTree.FromPolygons(V, [p.vertices[:] for p in P]); C = [Vector((x, y, 1.02)) for y in centros for x in (-.3, .3)]; v, f, ix = [], [], {}
    for p in P:
        c = M @ p.center
        if N[p.material_index] not in pretos or not y0 < c.y < y1 or c.z < z0 or (saltar_espelho and abs(c.x) < .17 and c.y > .1 and c.z < 1.34 and N[p.material_index] != 'pintura'): continue
        q = None
        for o in C:
            d = c - o; h = B.ray_cast(o, d.normalized(), d.length + .01)
            if h[0] and (h[0] - c).length < .035 + math.sqrt(p.area): q = o; break
        if q is None: continue
        t = []
        for i in p.vertices:
            if i not in ix: ix[i] = len(v); w = V[i]; e = Vector((0, max(-1.2, min(.2, w.y)), 1.0)) - w; v.append(w + e.normalized() * recuo)
            t.append(ix[i])
        a, b, e = [v[i] for i in t[:3]]; f.append(t if (b - a).cross(e - a).dot(q - a) > 0 else t[::-1])
    import bmesh; me = bpy.data.meshes.new('forro'); me.from_pydata(v, [], f); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0008)
    if furos: bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=furos)      # fecha buracos pequenos no meio do forro
    W = _bvh_de(ext, 'vidro')
    for e in [e for e in b.edges if e.is_boundary and W.find_nearest((e.verts[0].co + e.verts[1].co) / 2, .05)[0] is None]:      # alarga as beiras para tapar as frestas entre pecas; junto aos vidros nao, para a janela ficar limpa
        q = e.link_faces[0]; m = (e.verts[0].co + e.verts[1].co) / 2; d = (e.verts[1].co - e.verts[0].co).normalized().cross(q.normal)
        if d.dot(m - q.calc_center_median()) < 0: d = -d
        a = next(l for l in q.loops if l.edge == e); n = [b.verts.new(w.co + d * beira) for w in (a.vert, a.link_loop_next.vert)]; b.faces.new((a.link_loop_next.vert, a.vert, n[0], n[1]))
    b.to_mesh(me); b.free()
    if furos: V = [tuple(q.co) for q in me.vertices]; F = [tuple(q.vertices) for q in me.polygons]; n = len(V); me = bpy.data.meshes.new('forro'); me.from_pydata(V + [tuple(Vector(q) + (Vector(q) - Vector((0, max(-1.2, min(.2, q[1])), 1.0))).normalized() * .0006) for q in V], [], F + [tuple(i + n for i in q[::-1]) for q in F])      # duas faces: o jogo esconde as costas e ha triangulos virados
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(45)); o = bpy.data.objects.new('forro', me); bpy.context.scene.collection.objects.link(o); K._reg(o, mat); return o
def abrir_vidros(ext):
    """Tira as faces de dentro dos vidros com espessura: no jogo os vidros sao escuros e so se devem ver de fora."""
    import bmesh; N = [m.name for m in ext.data.materials]; b = bmesh.new(); b.from_mesh(ext.data); b.normal_update(); g = [q for q in b.faces if N[q.material_index] == 'vidro' and q.normal.dot(q.calc_center_median() - Vector((0, max(-1.3, min(.4, q.calc_center_median().y)), .85))) < 0]; n = len(g); [b.faces.remove(q) for q in g]; b.to_mesh(ext.data) if n else None; b.free(); print('faces interiores de vidro apagadas:', n)
def limpar_dentro(ext, x, y0, y1, z0, z1, mats):
    """Apaga restos do interior original que ficariam a frente do novo."""
    import bmesh; N = [m.name for m in ext.data.materials]; b = bmesh.new(); b.from_mesh(ext.data); g = [q for q in b.faces if N[q.material_index] in mats and all(abs(v.co.x) < x and y0 < v.co.y < y1 and z0 < v.co.z < z1 for v in q.verts)]; bmesh.ops.delete(b, geom=g, context='FACES'); b.to_mesh(ext.data); b.free(); print('restos do interior apagados:', len(g))
# ------------------------------------------------------------------ componentes
def costura(pts, m='costura', passo=.011, r=.0011):
    P = [Vector(p) for p in pts]; s = 0.0; out = []
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        while s < L: out.append((a + (b - a) * (s / L), (b - a).normalized())); s += passo
        s -= L
    v, f = [], []
    for c, d in out:
        n = d.cross(Vector((0, -.5, .85))).normalized() * r; u = d.cross(n).normalized() * r; k = len(v); e = d * passo * .31; v += [c - e + n, c - e - n, c + e - n, c + e + n, c - e * .7 + u * 1.6, c + e * .7 + u * 1.6]; f += [(k, k + 1, k + 4), (k + 1, k + 2, k + 5, k + 4), (k + 2, k + 3, k + 5), (k + 3, k, k + 4, k + 5)]
    if v: K.malha('costura', v, f, m)
def saida_redonda(c, r=.040, aro='interior_aluminio', R=None):
    K.torno(c, [(.004, r), (-.008, r), (-.012, r * .94), (-.006, r * .84), (.018, r * .78)], aro, R, 36, frente=True); K.torno(c, [(.014, .0005), (.014, r * .8)], 'escape_dentro', R, 24, frente=True); T = Matrix.Translation(c) @ (R or Matrix())
    for a in (0, 90): K.caixa(T @ Vector((0, -.002, 0)), (r * 1.6, .008, .0055), 'interior_escuro', .001, (R or Matrix()) @ K.rot(0, a, 0))
    K.torno(c, [(.004, r * .20), (-.007, r * .19), (-.008, .0005)], aro, R, 20, frente=True)
def saida_ret(c, l, a, n=4, R=None, aro='interior_escuro'):
    R = R or Matrix(); T = Matrix.Translation(c) @ R; K.caixa(T @ Vector((0, .012, 0)), (l, .004, a), 'escape_dentro', 0, R)
    for d, t in (((0, 0, a / 2), (l + .010, .020, .006)), ((0, 0, -a / 2), (l + .010, .020, .006)), ((l / 2, 0, 0), (.006, .020, a)), ((-l / 2, 0, 0), (.006, .020, a))): K.caixa(T @ Vector(d), t, aro, .002, R)
    for i in range(n): K.caixa(T @ Vector((0, .002, (i + .5) / n * a - a / 2)), (l, .013, .0028), 'interior_escuro', .0008, R @ K.rot(-18))
    K.caixa(T @ Vector((0, -.006, 0)), (.014, .006, .010), 'interior_macio', .002, R)
def ecra(c, l, a, R=None, titulo='', linhas=(), esp=.016, mapa=False):
    R = R or Matrix(); T = Matrix.Translation(c) @ R; K.caixa(c, (l + .018, esp, a + .018), 'interior_brilho', .005, R); y = -esp / 2 - .0008; K.caixa(T @ Vector((0, y, 0)), (l, .001, a), 'ecra', 0, R); K.caixa(T @ Vector((0, y - .0006, a * .40)), (l * .98, .0005, a * .15), 'ecra_azul', 0, R)
    if titulo: K.texto(titulo, T @ Vector((0, y - .0010, a * .40)), a * .075, 'ecra_texto', R, .0004)
    for i, t in enumerate(linhas): K.texto(t, T @ Vector((0, y - .0010, a * (.17 - .20 * i))), a * .10, 'ecra_texto', R, .0004)
def botoes(c, n, l, a, passo, R=None, m='interior_macio', marca=True):
    R = R or Matrix(); T = Matrix.Translation(c) @ R
    for i in range(n):
        q = T @ Vector(((i - (n - 1) / 2) * passo, 0, 0)); K.caixa(q, (l, .010, a), m, .002, R)
        if marca: K.caixa(q + R @ Vector((0, -.0054, 0)), (l * .34, .0006, a * .12), 'marcador', 0, R)
def rodizio(c, r=.020, m='interior_aluminio', R=None):
    K.torno(c, [(.004, r), (-.014, r * .94), (-.018, r * .84), (-.017, .0005)], m, R, 28); T = Matrix.Translation(c) @ (R or Matrix()); K.caixa(T @ Vector((0, -.0185, r * .55)), (.0025, .0012, r * .45), 'marcador', 0, R)
def banco(x, y, z, larg=.50, m='interior_tecido', lat='pele', ponto='costura', integral=True, alto=0.0, incl=17):
    """Banco desportivo: assento, encosto e apoios laterais, com costuras."""
    def almofada(sec, mat): return K.loft(sec, mat, 2, True)
    w = larg / 2; T = Matrix.Translation((x, y, z)); E = T @ Matrix.Translation((0, -.235, .06)) @ K.rot(incl)
    def anel(cx, cy, cz, dx, dz, M, eixo='y'):      # seccao arredondada
        return [M @ Vector((cx + dx * a, cy, cz + dz * b) if eixo == 'y' else (cx + dx * a, cy + dz * b, cz)) for a, b in ((-1, -.55), (-.7, -1), (.7, -1), (1, -.55), (1, .55), (.7, 1), (-.7, 1), (-1, .55))]
    almofada([anel(0, d, h, w * .60 * k, .055 * k, T) for d, h, k in ((-.27, -.012, .85), (-.24, -.010, 1), (.0, .0, 1), (.22, .024, 1), (.27, .020, .85))], m)
    for s in (-1, 1): almofada([anel(s * w * .80, d, h, w * .24, a, T) for d, h, a in ((-.27, .0, .05), (-.24, .012, .075), (0, .024, .085), (.19, .034, .072), (.26, .022, .045))], lat)
    H = .60 + alto; almofada([anel(0, d, h, w * .56 * k, .05 * k, E, 'z') for h, d, k in ((.0, .0, .9), (.05, .004, 1), (H * .5, -.012, 1), (H * .92, .0, .94), (H, .0, .8))], m)
    for s in (-1, 1): almofada([anel(s * w * b, d, h, w * .22 * k, .075 * k, E, 'z') for h, d, b, k in ((.0, .01, .74, .7), (.06, .022, .80, 1), (H * .45, .030, .82, 1.05), (H * .80, .014, .70, .95), (H, .0, .56, .7))], lat)
    if integral: almofada([anel(0, d, h, w * k, .045, E, 'z') for h, d, k in ((H - .06, .0, .70), (H + .02, .004, .60), (H + .13, .012, .50), (H + .19, .010, .40))], lat)
    else:
        almofada([anel(0, d, h, w * k, .046, E, 'z') for h, d, k in ((H + .055, .006, .46), (H + .08, .010, .52), (H + .19, .014, .50), (H + .22, .010, .40))], m); [K.tubo([E @ Vector((s * .055, 0, H - .02)), E @ Vector((s * .055, .004, H + .09))], .006, 'cromado', 8) for s in (-1, 1)]
    if ponto:
        for s in (-1, 1): costura([E @ Vector((s * w * .58, .056, h)) for h in (.08, H * .5, H * .86)], ponto); costura([T @ Vector((s * w * .585, d, h)) for d, h in ((-.2, .052), (0, .062), (.2, .084))], ponto)
def banco_tras(y, z, l, m='interior_tecido', lat='pele', incl=20):
    K.caixa((0, y, z), (l, .48, .16), m, .05); E = Matrix.Translation((0, y - .27, z + .06)) @ K.rot(incl); K.caixa(E @ Vector((0, 0, .27)), (l, .13, .56), m, .05, E.to_3x3().to_4x4())
    for x in (-l * .30, l * .30): K.caixa(E @ Vector((x, 0, .60)), (.24, .09, .13), lat, .03, E.to_3x3().to_4x4())
def volante(inn, c, incl=-22, r=.182, base_plana=True, raios=((0, 1), (180, 1), (270, 1)), aro='pele', ponto='costura', metal='interior_aluminio', sigla='', cubo=.062, grosso=.0165):
    """Volante com aro, raios, almofada do airbag, comandos e patilhas; roda em torno do proprio eixo Y."""
    v = _vazio('volante', inn); v.location = c; v.rotation_euler.x = math.radians(incl); guarda = list(K.NOVOS); K.NOVOS.clear(); corte = -r * .80
    def pt(a, q=r): x, z = q * math.cos(a), q * math.sin(a); return (x, 0, max(z, corte + (z - corte) * .15) if base_plana else z)
    K.tubo([pt(i * 2 * math.pi / 72) for i in range(72)], grosso, aro, 12, True)
    if ponto: costura([Vector(pt(i * 2 * math.pi / 72, r - grosso * .98)) + Vector((0, -.004, 0)) for i in range(73)], ponto)
    for g, _ in raios:
        a = math.radians(g); d = Vector((math.cos(a), 0, math.sin(a))); fim = (abs(corte) if base_plana and g == 270 else r) - .006; lg = .034 if g != 270 else .026; n = Vector((-d.z, 0, d.x)); sec = []
        for t, w, y, e in ((cubo * .6, lg * 1.25, -.012, .016), (cubo * 1.2, lg, -.006, .014), (fim * .8, lg * .72, .002, .010), (fim, lg * .8, .002, .009)): p = d * t + Vector((0, y, 0)); sec.append([p + n * w * i + Vector((0, e * j, 0)) for i, j in ((-1, -.4), (-.8, -1), (.8, -1), (1, -.4), (1, .6), (.7, 1), (-.7, 1), (-1, .6))])
        K.loft(sec, 'interior_escuro', 1, True)
        if metal and g != 270: K.caixa(d * (cubo * 1.55) + Vector((0, -.0195, -.004)), (.040, .006, .030), metal, .004); [K.caixa(d * (cubo * 1.55) + Vector((q, -.0235, -.004)), (.012, .004, .012), 'interior_brilho', .002) for q in (-.010, .010)]
        if metal and g == 270: K.caixa(d * (fim * .72) + Vector((0, -.012, 0)), (.030, .006, .050), metal, .004)
    K.torno((0, -.020, 0), [(.045, cubo * .9), (.012, cubo * 1.02), (-.004, cubo * .96), (-.012, cubo * .80), (-.016, cubo * .4), (-.017, .0005)], 'interior_macio', None, 40, (1.12, .92)); K.torno((0, .012, 0), [(.0, .05), (.09, .045)], 'interior_escuro', None, 24)
    if sigla: K.torno((0, -.037, 0), [(.003, cubo * .30), (-.001, cubo * .28), (-.001, .0005)], 'cromado', None, 28); K.texto(sigla, (0, -.0388, 0), cubo * (.24 if len(sigla) < 3 else .13), 'interior_brilho', None, .001)
    K.grupo('volante_malha', v); K.NOVOS.extend(guarda); return v
def hastes(c, incl=-22):      # comandos dos piscas e das escovas: nao rodam com o volante
    T = Matrix.Translation(c) @ K.rot(incl)
    for s in (-1, 1): K.tubo([T @ Vector((s * .03, .055, .01)), T @ Vector((s * .10, .050, .014)), T @ Vector((s * .185, .040, .020))], .0068, 'interior_escuro', 8); K.caixa(T @ Vector((s * .165, .042, .019)), (.045, .012, .018), 'interior_escuro', .005, K.rot(incl))
    K.caixa(T @ Vector((0, .10, -.01)), (.10, .16, .10), 'interior_escuro', .02, K.rot(incl))
def pedais(x, y, z):
    for dx, l, a in ((-.09, .055, .06), (.0, .06, .06), (.095, .045, .13)): K.caixa((x + dx, y, z), (l, .012, a), 'interior_aluminio', .004, K.rot(-35)); [K.caixa((x + dx, y - .009, z + q * a * .28), (l * .8, .004, .006), 'interior_escuro', .001, K.rot(-35)) for q in (-1, 0, 1)]; K.tubo([(x + dx, y + .01, z), (x + dx, y + .10, z + .16)], .007, 'interior_escuro', 6)
def alavanca(x, y, z, bola='pele', aro='interior_aluminio', h=.13, ponto='costura'):
    K.loft([[(x + r * math.cos(a), y + r * 1.15 * math.sin(a), z + q) for a in [i * math.pi / 6 for i in range(12)]] for q, r in ((0, .055), (.012, .050), (.035, .034), (.05, .030), (.075, .014))], 'pele', 1, True); K.tubo([(x + .056 * math.cos(a), y + .066 * math.sin(a), z + .002) for a in [i * math.pi / 12 for i in range(24)]], .004, aro, 6, True)
    K.tubo([(x, y, z + .05), (x, y - .012, z + h)], .006, 'cromado', 8); K.torno((x, y - .014, z + h + .018), [(-.026, .006), (-.022, .016), (0, .0225), (.018, .020), (.026, .010), (.027, .0005)], bola, K.rot(90), 24, frente=False)
    if ponto: costura([(x + r, y - .02, z + q) for q, r in ((.014, .046), (.035, .031), (.05, .027))], ponto)
def travao_mao(x, y, z): K.tubo([(x, y + .02, z), (x, y - .07, z + .035), (x, y - .20, z + .075)], .013, 'pele', 10); K.torno((x, y - .206, z + .078), [(-.008, .009), (-.010, .0005)], 'cromado', K.rot(-15), 12)
def porta(s, w, cintura, xc, y0, y1, ponto='costura', painel='interior_tecido', puxador='interior_aluminio', risca=None, topo='interior_macio'):
    """Painel de porta: w = meia largura a z .5-.75, xc = meia largura na linha de cintura; y0 atras, y1 a frente."""
    ys = [y0 + (y1 - y0) * i / 5 for i in range(6)]; S = lambda p: [[(s * x, y, z) for x, z in p] for y in ys]
    K.loft(S([(xc - .005, cintura), (xc - .045, cintura + .002), (w - .095, cintura - .05), (w - .10, cintura - .11)]), topo, 1); K.loft(S([(w - .10, cintura - .11), (w - .080, cintura - .13), (w - .078, .68), (w - .085, .66)]), painel, 1); K.loft(S([(w - .085, .66), (w - .125, .645), (w - .130, .62), (w - .10, .60), (w - .075, .55), (w - .075, .34)]), 'interior_escuro', 1)
    K.caixa((s * (w - .062), (y0 + y1) / 2, (.25 + cintura - .06) / 2), (.012, y1 - y0 + .03, cintura - .06 - .25), 'interior_escuro', 0)
    yc = y1 - (y1 - y0) * .36; K.caixa((s * (w - .135), yc - .10, .652), (.075, .44, .035), 'pele', .012); K.caixa((s * (w - .092), yc + .22, cintura - .125), (.018, .10, .024), puxador, .006); K.caixa((s * (w - .098), yc + .22, cintura - .125), (.006, .13, .040), 'interior_brilho', .010); [K.caixa((s * (w - .14), yc + .04 + i * .034, .673), (.018, .024, .008), 'interior_brilho', .002) for i in range(3)]
    K.torno((s * (w - .072), y1 - .17, .47), [(.002, .082), (-.006, .080), (-.007, .072), (-.002, .068), (.004, .0005)], 'interior_macio', K.rot(0, 0, 90 * s), 28)
    if risca: K.caixa((s * (w - .099), (y0 + y1) / 2, cintura - .095), (.006, (y1 - y0) * .92, .018), risca, .003)
    if ponto: costura([(s * (w - .0985), y, cintura - .062) for y in (y0 + .04, y1 - .04)], ponto)
def retrovisor(c):
    K.caixa(c + Vector((0, .014, 0)), (.25, .026, .068), 'interior_escuro', .013); K.tubo([c + Vector((0, .02, .02)), c + Vector((0, .07, .075))], .008, 'interior_escuro', 8); K.caixa(c, (.226, .002, .056), 'espelho', 0)
def cintos(w, z, y=-.28):
    for s in (-1, 1): K.caixa((s * w, y, z), (.012, .05, .34), 'interior_escuro', .002, K.rot(4, -s * 18)); K.caixa((s * (w - .055), y, z + .16), (.03, .035, .05), 'interior_escuro', .008)
def tablier(sec, m='interior_macio', baixo='interior_escuro', corte=5):
    """sec = [(x, [(y, z) de cima para baixo])]; os primeiros 'corte' pontos sao a parte macia."""
    K.loft([[(x, y, z) for y, z in p[:corte + 1]] for x, p in sec], m, 2); K.loft([[(x, y, z) for y, z in p[corte:]] for x, p in sec], baixo, 2)
# ------------------------------------------------------------------ Mercedes A 180 / A 45 (W176): cinco saidas redondas, ecra solto, dois mostradores em tubo
def w176(ext, inn, _v):
    x = -.36; forro(ext, -1.75, .98, .93, beira=.016)
    p = lambda dy, dz: [(1.10, .915), (.82, .935 + dz), (.64 + dy, .938 + dz), (.565 + dy, .915 + dz), (.548 + dy, .895 + dz), (.552 + dy, .835), (.575 + dy, .815), (.62, .72), (.66, .60), (.72, .45)]
    tablier([(q, p(a, b)) for q, a, b in ((-.80, .06, -.015), (-.68, .015, 0), (-.40, 0, 0), (-.05, 0, 0), (.10, .015, -.004), (.45, .03, -.004), (.70, .045, -.012), (.80, .07, -.02))], corte=5)
    K.loft([[(q, .538 + d, .888), (q, .530 + d, .880), (q, .530 + d, .842), (q, .540 + d, .832)] for q, d in ((-.10, .004), (.0, .006), (.10, .016), (.45, .031), (.70, .046), (.78, .062))], 'interior_aluminio', 1)
    for q, d in ((-.72, .02), (-.082, .0), (.02, .004), (.122, .012), (.72, .045)): saida_redonda((q, .524 + d, .862), .042)
    # mostradores: capota sobre dois tubos
    K.loft([[(x - .185, .70, .925), (x - .16, .69, .985), (x, .685, 1.004), (x + .16, .69, .985), (x + .185, .70, .925)], [(x - .185, .545, .90), (x - .165, .505, .985), (x, .500, 1.006), (x + .165, .505, .985), (x + .185, .545, .90)], [(x - .176, .545, .90), (x - .156, .507, .976), (x, .502, .996), (x + .156, .507, .976), (x + .176, .545, .90)], [(x - .176, .60, .87), (x - .156, .60, .968), (x, .60, .985), (x + .156, .60, .968), (x + .176, .60, .87)]], 'interior_macio', 2)
    K.caixa((x, .530, .915), (.345, .010, .135), 'interior_brilho', .004, K.rot(-14)); [K.torno((x + s * .101, .505, .921), [(.018, .058), (-.010, .058), (-.013, .055), (.012, .052)], 'cromado', K.rot(-14), 40, frente=False) for s in (-1, 1)]
    ecra((.02, .600, 1.010), .165, .098, K.rot(-6), 'RÁDIO', ('VILA MAIOR FM', '98.4'), .014); K.caixa((.02, .625, .945), (.06, .03, .06), 'interior_escuro', .008)
    # consola central
    K.loft([[(-.115, .55, .815), (-.10, .535, .815), (.14, .535, .815), (.155, .55, .815)], [(-.115, .57, .72), (-.10, .555, .72), (.14, .555, .72), (.155, .57, .72)], [(-.115, .56, .64), (-.10, .54, .64), (.14, .54, .64), (.155, .56, .64)], [(-.115, .46, .615), (-.10, .44, .605), (.14, .44, .605), (.155, .46, .615)]], 'interior_brilho', 1)
    R = K.rot(10); botoes((.02, .533, .792), 6, .030, .015, .037, R); [botoes((.055, .541, .768 - i * .020), 4, .022, .014, .027, R) for i in range(3)]; rodizio((-.055, .545, .748), .018, R=R); [rodizio((q, .553, .688), .020, R=R) for q in (-.065, .105)]; botoes((.02, .551, .688), 3, .028, .016, .034, R); K.caixa((.02, .546, .714), (.10, .004, .014), 'ecra', 0, R)
    K.loft([[(-.125, y, .40), (-.120, y, z - .02), (-.10, y, z), (.14, y, z), (.16, y, z - .02), (.165, y, .40)] for y, z in ((.50, .615), (.35, .63), (.12, .635), (.05, .66), (-.10, .68), (-.38, .68), (-.42, .60))], 'interior_escuro', 1); K.caixa((.02, .26, .637), (.17, .30, .006), 'interior_brilho', .003); alavanca(.0, .26, .640); rodizio((.075, .165, .642), .023, R=K.rot(90 + 180)); travao_mao(.085, .02, .665); [K.torno((.075, .385, .637), [(-.002, .038), (.003, .036), (.003, .033), (-.03, .031), (-.03, .0005)], 'interior_aluminio', K.rot(90), 28, frente=False)]
    K.caixa((.02, -.25, .705), (.20, .30, .05), 'pele', .020); costura([(-.072, -.39, .732), (-.072, -.11, .732)]); costura([(.112, -.39, .732), (.112, -.11, .732)])
    costura([(q, .553 + d, .916 + e) for q, d, e in ((-.17, 0, .006), (-.05, 0, .006), (.10, .015, .002), (.45, .03, .002), (.70, .045, -.006))])
    K.caixa((.46, .60, .74), (.42, .006, .13), 'interior_macio', .004, K.rot(18)); K.caixa((.46, .597, .795), (.07, .010, .014), 'interior_aluminio', .004, K.rot(18))
    for s in (-1, 1): porta(s, .87, .945, .80, -.52, .82, risca='interior_aluminio'); porta(s, .87, .965, .80, -1.35, -.56, risca='interior_aluminio')
    for q in (x, .38): banco(q, -.26, .52, .52, 'interior_tecido', 'pele', 'costura', True)
    banco_tras(-1.05, .52, 1.22); K.caixa((0, 1.19, .905), (1.40, .34, .01), 'interior_escuro', 0); K.caixa((0, -.1, .32), (1.64, 2.4, .02), 'interior_tecido', .004); K.caixa((0, -1.42, .84), (1.30, .40, .03), 'interior_tecido', .01); pedais(x, .74, .43); cintos(.74, 1.08)
    volante(inn, (x, .40, .885)); hastes((x, .40, .885)); retrovisor(Vector((0, .236, 1.275)))
# ------------------------------------------------------------------ Nissan Skyline GT-R (R34): volante a direita, ecra de dados no topo, consola virada para quem conduz
def r34(ext, inn, _v):
    x = .36; limpar_dentro(ext, .80, -1.62, .95, .30, 1.20, ('preto',)); forro(ext, -1.5, .74, .895, centros=(-.8, -.4, .0))
    p = lambda dy, dz: [(.84, .900), (.70, .905 + dz), (.56 + dy, .905 + dz), (.485 + dy, .885 + dz), (.465 + dy, .855 + dz), (.475 + dy, .80), (.50 + dy, .775), (.54, .69), (.56, .58), (.62, .42)]
    tablier([(q, p(a, b)) for q, a, b in ((.755, .05, -.03), (.64, .01, -.006), (.40, 0, 0), (.16, .0, 0), (.02, .015, -.002), (-.12, .045, -.008), (-.40, .055, -.010), (-.64, .06, -.016), (-.755, .08, -.035))], 'interior_macio', 'interior_escuro', 5)
    # capota larga: comeca nos mostradores e acaba no ecra central
    K.loft([[(x + .20, .64, .885), (x + .17, .62, .940), (x, .61, .962), (x - .20, .61, .955), (x - .32, .62, .950), (x - .46, .64, .945), (x - .49, .66, .885)], [(x + .20, .475, .86), (x + .175, .435, .935), (x, .425, .965), (x - .20, .428, .958), (x - .32, .440, .955), (x - .455, .475, .950), (x - .49, .51, .86)], [(x + .19, .475, .86), (x + .166, .437, .927), (x, .427, .956), (x - .20, .430, .949), (x - .32, .442, .946), (x - .446, .477, .941), (x - .48, .51, .86)], [(x + .19, .53, .83), (x + .166, .53, .918), (x, .53, .945), (x - .20, .53, .938), (x - .32, .53, .936), (x - .446, .55, .930), (x - .48, .56, .83)]], 'interior_macio', 2)
    K.caixa((x, .452, .874), (.355, .010, .140), 'interior_brilho', .004, K.rot(-14)); K.torno((x - .101, .431, .880), [(.016, .058), (-.006, .058), (-.008, .055), (.010, .053)], 'titanio', K.rot(-14), 40, frente=False); K.torno((x + .101, .431, .880), [(.016, .058), (-.006, .058), (-.008, .055), (.010, .053)], 'titanio', K.rot(-14), 40, frente=False)
    R = K.rot(-8, 0, 12); ecra((-.025, .495, .893), .125, .078, R, 'MULTI', ('BOOST  0.8', 'ÓLEO  92', 'ÁGUA  84'), .012); botoes((.062, .478, .893), 1, .012, .05, .02, R)
    # consola: saidas de ar, radio, climatizacao
    K.loft([[(-.13, .53, .845), (-.115, .50, .845), (.125, .455, .845), (.14, .47, .845)], [(-.13, .55, .74), (-.115, .525, .74), (.125, .485, .74), (.14, .50, .74)], [(-.13, .56, .63), (-.115, .535, .63), (.125, .50, .63), (.14, .52, .63)], [(-.13, .48, .60), (-.115, .455, .59), (.125, .43, .59), (.14, .45, .60)]], 'titanio', 1)
    R = K.rot(12, 0, 10); saida_ret((-.055, .489, .812), .100, .046, 4, R); saida_ret((.060, .469, .812), .100, .046, 4, R)
    K.caixa((.002, .497, .745), (.205, .020, .052), 'interior_brilho', .004, R); K.caixa((.012, .486, .755), (.10, .002, .018), 'ecra_azul', 0, R); K.texto('98.4', (.012, .4845, .755), .011, 'ecra_texto', R, .0004); rodizio((-.080, .500, .744), .012, R=R); botoes((.012, .488, .733), 6, .016, .009, .021, R)
    K.caixa((.002, .508, .680), (.205, .020, .052), 'interior_brilho', .004, R); K.caixa((.002, .497, .690), (.07, .002, .020), 'ecra', 0, R); [rodizio((q, .503 - q * .17, .680), .016, R=R) for q in (-.072, .076)]; botoes((.002, .497, .666), 4, .016, .009, .020, R)
    saida_ret((.665, .464, .83), .105, .048, 4, K.rot(8, 0, -6)); saida_ret((-.655, .515, .815), .105, .048, 4, K.rot(8, 0, 4)); K.caixa((-.40, .528, .73), (.44, .006, .12), 'interior_macio', .004, K.rot(16)); K.caixa((-.40, .525, .775), (.07, .010, .014), 'interior_escuro', .004, K.rot(16)); K.texto('GT-R', (-.40, .508, .838), .022, 'cromado', K.rot(10, 0, -2), .002, .2)
    K.loft([[(-.125, y, .38), (-.115, y, z - .02), (-.095, y, z), (.095, y, z), (.115, y, z - .02), (.125, y, .38)] for y, z in ((.46, .595), (.30, .60), (.05, .60), (-.05, .635), (-.36, .635), (-.40, .55))], 'interior_escuro', 1); K.caixa((0, .20, .602), (.14, .20, .005), 'titanio', .003); alavanca(.0, .20, .604, 'titanio', 'titanio', .125); travao_mao(-.045, .03, .625); K.caixa((.01, -.22, .655), (.17, .27, .05), 'pele', .018); costura([(-.068, -.34, .682), (-.068, -.10, .682)]); costura([(.088, -.34, .682), (.088, -.10, .682)])
    costura([(q, .477 + a, .876 + b) for q, a, b in ((-.14, .047, -.008), (-.40, .056, -.010), (-.64, .062, -.016))])
    for s in (-1, 1): porta(s, .83, .900, .745, -.62, .66, painel='interior_tecido', puxador='titanio'); K.caixa((s * .745, -1.05, .68), (.05, .80, .44), 'interior_escuro', .03)
    for q in (x, -.36): banco(q, -.30, .43, .52, 'interior_claro', 'pele', 'costura', False, .02, 19)
    banco_tras(-1.02, .46, 1.10, 'interior_claro', 'pele', 26); K.caixa((0, .97, .885), (1.36, .34, .01), 'interior_escuro', 0); K.caixa((0, -.1, .27), (1.56, 2.2, .02), 'interior_tecido', .004); K.caixa((0, -1.42, .905), (1.24, .34, .02), 'interior_tecido', .008); pedais(x, .66, .36); cintos(.71, .99)
    volante(inn, (x, .335, .825), -22, .180, False, ((0, 1), (180, 1), (270, 1)), 'pele', 'costura', 'titanio', 'GT-R', .066); hastes((x, .335, .825)); retrovisor(Vector((0, .205, 1.195)))
# ------------------------------------------------------------------ Seat Leon FR: aproveita o interior do modelo e acrescenta o que lhe faltava
def leon(ext, inn, velhas):
    forro(ext, -1.85, 1.0, .93, saltar_espelho=True); B = _bvh(velhas)
    def y_de(x, z, y=.05): h = B.ray_cast(Vector((x, y, z)), Vector((0, 1, 0)))[0]; return h.y if h else None
    def lado_de(s, y, z): h = B.ray_cast(Vector((0, y, z)), Vector((s, 0, 0)))[0]; return abs(h.x) if h else .75
    def chao_de(x, y, z=.9): h = B.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))[0]; return h.z if h else .5
    x = -.391; y = lambda q, z, d=0: (y_de(q, z) or .7) - d
    K.caixa((x, .706, .883), (.33, .008, .125), 'interior_brilho', .004, K.rot(-14)); [K.torno((x + s * .098, .688, .888), [(.014, .056), (-.006, .056), (-.008, .053), (.010, .051)], 'interior_aluminio', K.rot(-14), 40, frente=False) for s in (-1, 1)]
    ecra((-.066, .690, .888), .142, .074, K.rot(-10), 'MEDIA', ('VILA MAIOR FM', '98.4'), .012); [rodizio((-.066 + s * .092, y(-.066 + s * .092, .872, .004), .872), .010, 'interior_escuro', K.rot(-8)) for s in (-1, 1)]
    for q in (-.075, .085): saida_ret((q, y(q, .80, .008), .803), .125, .042, 4, K.rot(6), 'interior_aluminio')
    for q in (-.705, .700): saida_ret((q, y(q, .825, .010), .825), .085, .052, 4, K.rot(6), 'interior_aluminio')
    R = K.rot(8); K.caixa((.005, y(.005, .738, .006), .738), (.24, .016, .050), 'interior_brilho', .005, R); [K.torno((q, y(.005, .738, .016), .738), [(.004, .021), (-.012, .020), (-.015, .017), (-.014, .0005)], 'interior_aluminio', R, 28, frente=True) for q in (-.082, .092)]; botoes((.005, y(.005, .738, .018), .748), 4, .024, .013, .029, R); botoes((.005, y(.005, .738, .016), .728), 4, .024, .011, .029, R)
    botoes((.005, y(.005, .69, .006), .690), 5, .032, .016, .038, R)
    # friso de aluminio ao longo do tablier e pesponto vermelho por cima
    qs = [.17 + .045 * i for i in range(12)]; K.loft([[(q, y(q, z, .005 if e else -.004), z) for z, e in ((.856, 0), (.853, 1), (.838, 1), (.835, 0))] for q in qs], 'interior_aluminio', 1); costura([(q, y(q, .874, .003), .874) for q in qs]); K.texto('FR', (.62, y(.62, .815, .003), .815), .016, 'interior_aluminio', None, .002, .25)
    K.caixa((.44, y(.44, .775, .004), .775), (.09, .010, .014), 'interior_aluminio', .004)
    z = chao_de(.005, .30); K.caixa((.005, .30, z + .002), (.13, .20, .006), 'interior_brilho', .003); alavanca(.005, .31, z + .004, h=.135); z = chao_de(.07, -.02); travao_mao(.055, .04, z)
    for s in (-1, 1):
        for yc in (.36, -.62):
            w = lado_de(s, yc, .79); K.caixa((s * (w - .010), yc, .79), (.018, .11, .024), 'interior_aluminio', .006); K.caixa((s * (w - .003), yc, .79), (.006, .14, .040), 'interior_brilho', .010)
        costura([(s * (lado_de(s, q, .865) - .003), q, .865) for q in [.62 - .1 * i for i in range(12)]]); w = lado_de(s, .16, .665); [K.caixa((s * (w - .010), .08 + i * .036, .672), (.022, .026, .008), 'interior_brilho', .002) for i in range(4)]
    pedais(x, .80, .43); cintos(.74, 1.08); K.caixa((0, .0, .30), (1.5, 2.2, .02), 'interior_tecido', .004)
    volante(inn, (x, .50, .868), -22, .180, True, sigla='FR', metal='interior_aluminio'); hastes((x, .50, .868))
# ------------------------------------------------------------------ Lancia Delta de rali: bancos, gaiola e portas do modelo; tablier, mostradores, volante e material de prova novos
def lancia(ext, inn, velhas):
    x = -.345; p = lambda dy: [(.93, .925), (.76, .945), (.62 + dy, .945), (.590 + dy, .930), (.585 + dy, .895), (.592 + dy, .80), (.605 + dy, .76), (.65, .70), (.70, .60), (.78, .46)]
    tablier([(q, p(a)) for q, a in ((-.735, .03), (-.55, 0), (-.05, 0), (.10, .012), (.40, .02), (.735, .04))], corte=4)
    # capota reta dos anos 90 e oito mostradores redondos de letras amarelas
    K.caixa((x, .66, .998), (.56, .20, .014), 'interior_macio', .006); [K.caixa((x + e * .274, .66, .955), (.012, .19, .09), 'interior_macio', .005) for e in (-1, 1)]; K.caixa((x, .600, .915), (.53, .012, .135), 'interior_brilho', .004, K.rot(-12))
    for q, z, r in ((-.185, .925, .024), (-.185, .868, .024), (-.125, .925, .024), (-.125, .868, .024), (-.565, .925, .024), (-.565, .868, .024)):
        K.torno((q, .586, z), [(.012, r), (-.004, r), (-.006, r * .92), (.006, r * .90)], 'cromado', K.rot(-12), 28, frente=False); K.torno((q, .586, z), [(.0, r * .86), (.0, .0005)], 'escape_dentro', K.rot(-12), 24, frente=True)
        for i in range(7): a = math.radians(225 - i * 45); K.caixa((q + math.cos(a) * r * .68, .584, z + math.sin(a) * r * .68), (.0016, .001, .006), 'amostrador', 0, K.rot(-12, 90 - math.degrees(a), 0))
        K.caixa((q - .003, .583, z + .004), (.0018, .001, r * .9), 'vermelho', 0, K.rot(-12, -35, 0))
    # painel de prova ao centro e do lado do navegador: contador de troços, interruptores, corta-corrente
    R = K.rot(8); K.caixa((.02, .585, .745), (.27, .012, .20), 'interior_aluminio', .004, R); ecra((-.02, .580, .800), .10, .030, R, '', (), .012); K.texto('004.72', (-.02, .5718, .800), .020, 'ecra_texto', R, .0004)
    for i in range(6): K.caixa((-.075 + i * .036, .585, .745), (.020, .012, .026), 'interior_brilho', .002, R); K.tubo([(-.075 + i * .036, .580, .745), (-.075 + i * .036, .556, .752)], .003, 'cromado', 8)
    for i in range(3): K.torno((-.06 + i * .05, .590, .690), [(.004, .013), (-.012, .013), (-.013, .0005)], ('vermelho', 'interior_brilho', 'interior_brilho')[i], R, 20, frente=True)
    K.torno((.115, .582, .795), [(.004, .020), (-.004, .020), (-.005, .0005)], 'amostrador', R, 24, frente=True); K.caixa((.115, .570, .795), (.008, .020, .034), 'vermelho', .002, R)
    ecra((.37, .606, .845), .13, .040, K.rot(6), '', (), .014); K.texto('12.48', (.37, .5985, .845), .024, 'ecra_texto', K.rot(6), .0004); K.texto('VILA MAIOR RALI', (.42, .604, .795), .014, 'interior_aluminio', K.rot(6), .001, .2)
    # tunel, alavanca alta e travao de mao hidraulico
    K.loft([[(-.095, y, .33), (-.085, y, z), (.085, y, z), (.095, y, .33)] for y, z in ((.72, .60), (.45, .53), (.10, .48), (-.30, .46))], 'interior_escuro', 1); alavanca(-.02, .36, .515, 'pele', 'interior_aluminio', .22, None)
    K.tubo([(.05, .16, .49), (.05, .19, .60), (.05, .165, .79)], .010, 'interior_aluminio', 10); K.tubo([(.05, .177, .70), (.05, .163, .80)], .017, 'vermelho', 12)
    # cintos de quatro apoios, extintor, apoio de pes do navegador e notas
    for q in (x, .345):
        for s in (-1, 1): K.loft([[(q + s * .075 - .024, y, z), (q + s * .075 + .024, y, z)] for y, z in ((-.300, 1.10), (-.215, 1.075), (-.150, .95), (-.105, .80), (-.07, .66), (-.02, .60))], 'vermelho', 1); K.caixa((q + s * .075, -.148, .90), (.055, .012, .040), 'cromado', .003, K.rot(-20))
        K.torno((q, -.035, .625), [(.010, .030), (-.010, .030), (-.012, .0005)], 'cromado', K.rot(-60), 24)
    K.torno((.10, -.42, .47), [(-.17, .0005), (-.17, .050), (-.15, .058), (.13, .058), (.17, .030), (.20, .016), (.20, .0005)], 'vermelho', None, 24); K.caixa((.345, .70, .43), (.40, .02, .24), 'interior_aluminio', .004, K.rot(-35))
    K.caixa((.36, .02, .60), (.16, .22, .012), 'papel', .002, K.rot(8)); [K.caixa((.36, .08 - i * .028, .6085 + (.08 - i * .028 - .02) * .14), (.11, .003, .001), 'interior_escuro', 0, K.rot(8)) for i in range(6)]
    pedais(x, .70, .42); K.caixa((0, .0, .335), (1.40, 1.7, .02), 'interior_aluminio', .004); volante(inn, (x, .47, .835), -20, .175, False, ((0, 1), (180, 1), (270, 1)), 'pele', 'costura', None, 'HF', .055, .017); hastes((x, .47, .835), -20); retrovisor(Vector((0, .27, 1.185)))
# ------------------------------------------------------------------ Renault Clio II fase 2: tablier arredondado, consola alta com autorradio, plasticos cinzentos
def clio(ext, inn, _v):
    x = -.345; forro(ext, -1.62, .86, .90, centros=(-.9, -.4, .0), beira=.012)
    p = lambda a, dz=0: [(.93, .925), (.76, .955 + dz), (.60 + a, .955 + dz), (.515 + a, .935 + dz), (.480 + a, .895), (.478 + a, .83), (.500 + a, .78), (.545, .70), (.60, .58), (.68, .42)]
    tablier([(q, p(a, z)) for q, a, z in ((-.755, .09, -.03), (-.64, .03, -.01), (-.36, .02, 0), (-.13, .0, 0), (.10, .0, 0), (.30, .03, 0), (.60, .06, -.01), (.755, .12, -.03))], 'interior_macio', 'interior_claro', 5)
    K.loft([[(x + q * k, y, z0 + (h - z0) * math.sin(math.pi * (q + .21) / .42) ** .55) for q in [-.21 + i * .42 / 12 for i in range(13)]] for y, k, h, z0 in ((.74, 1, 1.0, .92), (.60, 1.0, 1.036, .93), (.475, .98, 1.040, .90), (.470, .95, 1.030, .895), (.56, .93, 1.020, .88))], 'interior_macio', 1)
    K.caixa((x, .520, .940), (.345, .010, .130), 'interior_brilho', .004, K.rot(-14))
    for s in (-1, 1): K.torno((x + s * .090, .502, .944), [(.014, .058), (-.004, .058), (-.006, .055), (.008, .053)], 'interior_aluminio', K.rot(-14), 40, frente=False)
    # consola central: visor, saidas de ar, radio, comandos
    K.loft([[(-.105, y + .02, z), (-.085, y, z), (.125, y, z), (.145, y + .02, z)] for y, z in ((.50, .955), (.462, .935), (.455, .86), (.462, .76), (.475, .67), (.50, .60), (.44, .56))], 'interior_escuro', 1); R = K.rot(6)
    ecra((.02, .452, .915), .150, .034, R, '', (), .010); K.texto('98.4   21:38', (.02, .4455, .915), .014, 'ecra_texto', R, .0004)
    for q in (-.040, .080): saida_ret((q, .445, .855), .100, .055, 5, R)
    K.caixa((.02, .452, .775), (.185, .020, .054), 'interior_brilho', .004, R); K.caixa((.045, .440, .785), (.085, .002, .018), 'ecra_azul', 0, R); rodizio((-.050, .444, .775), .014, 'interior_escuro', R); botoes((.045, .441, .763), 5, .014, .008, .018, R)
    for q in (-.045, .02, .085): rodizio((q, .458, .705), .021, 'interior_escuro', R)
    botoes((.02, .468, .655), 4, .026, .016, .034, R); [saida_ret((s * .655, .555 if s < 0 else .585, .870), .110, .062, 5, K.rot(6, 0, -s * 8)) for s in (-1, 1)]
    K.caixa((.42, .575, .73), (.40, .010, .14), 'interior_claro', .012, K.rot(20)); K.caixa((.42, .562, .785), (.09, .012, .024), 'interior_macio', .006, K.rot(20)); K.caixa((.44, .500, .905), (.36, .003, .004), 'interior_escuro', 0, K.rot(20)); K.texto('AIRBAG', (.60, .520, .885), .010, 'interior_escuro', K.rot(20), .0006)
    K.loft([[(-.105, y, .36), (-.095, y, z - .02), (-.075, y, z), (.095, y, z), (.115, y, z - .02), (.125, y, .36)] for y, z in ((.52, .56), (.34, .545), (.10, .50), (-.20, .49), (-.36, .48), (-.40, .42))], 'interior_escuro', 1)
    alavanca(.01, .25, .530, 'interior_macio', 'interior_escuro', .15, None); travao_mao(.01, .0, .520); K.torno((.01, .40, .55), [(-.002, .036), (.002, .034), (.002, .031), (-.02, .030), (-.02, .0005)], 'interior_escuro', K.rot(90), 24, frente=False)
    for s in (-1, 1):
        porta(s, .795, .895, .735, -.40, .70, None, 'interior_claro', 'interior_macio', None, 'interior_macio'); K.caixa((s * .735, -1.0, .66), (.05, 1.10, .46), 'interior_claro', .03)
    for q in (x, .345): banco(q, -.24, .50, .50, 'interior_tecido', 'interior_claro', None, False, .0, 18)
    banco_tras(-.98, .50, 1.14, 'interior_tecido', 'interior_tecido', 24); K.caixa((0, .98, .915), (1.30, .22, .01), 'interior_escuro', 0); K.caixa((0, -.1, .28), (1.50, 2.2, .02), 'interior_tecido', .004); K.caixa((0, -1.42, .89), (1.20, .40, .02), 'interior_escuro', .008); pedais(x, .68, .38); cintos(.70, 1.06)
    volante(inn, (x, .335, .855), -24, .185, False, ((8, 1), (172, 1), (235, 1), (305, 1)), 'interior_macio', None, None, '', .068, .0165); v = bpy.data.objects['volante']; hastes((x, .335, .855), -24)
    K.caixa((x, .302, .872), (.018, .003, .026), 'cromado', .001, K.rot(-24)); retrovisor(Vector((0, .30, 1.245))); K.caixa((0, .325, 1.318), (.44, .09, .012), 'interior_teto', .005, K.rot(-26)); [K.caixa((s * .36, .235, 1.336), (.34, .13, .014), 'interior_teto', .007, K.rot(-16)) for s in (-1, 1)]
# ------------------------------------------------------------------ BMW M2: painel virado para quem conduz, ecra solto, friso de carbono e pespontos azuis
def m2(ext, inn, _v):
    x = -.365; A = 'costura_azul'; forro(ext, -1.62, .90, .925, centros=(-.9, -.4, .0), beira=.014)
    p = lambda dy, dz: [(.93, .895), (.78, .922 + dz), (.64 + dy, .930 + dz), (.555 + dy, .912 + dz), (.530 + dy, .888 + dz), (.536 + dy, .835), (.565 + dy, .812), (.61, .72), (.65, .60), (.71, .43)]
    tablier([(q, p(a, b)) for q, a, b in ((-.775, .07, -.02), (-.67, .02, -.004), (-.40, 0, 0), (-.12, 0, 0), (.08, .025, -.004), (.42, .055, -.006), (.66, .070, -.014), (.775, .095, -.024))])
    # friso de carbono com linha azul, da consola ate a porta do passageiro
    K.loft([[(q, .520 + d, .880), (q, .510 + d, .872), (q, .512 + d, .836), (q, .524 + d, .828)] for q, d in ((.115, .030), (.25, .040), (.42, .055), (.66, .072), (.755, .092))], 'interior_carbono', 1)
    K.loft([[(q, .514 + d, .8285), (q, .508 + d, .8275), (q, .508 + d, .8245), (q, .514 + d, .8235)] for q, d in ((.115, .030), (.25, .040), (.42, .055), (.66, .072), (.755, .092))], 'interior_aluminio', 1); K.texto('M2', (.60, .5765, .853), .018, 'interior_aluminio', K.rot(8, 0, 5), .002, .2)
    # capota baixa e larga sobre os dois mostradores
    K.loft([[(x + q * k, y, z0 + (h - z0) * math.sin(math.pi * (q + .20) / .40) ** .38) for q in [-.20 + i * .40 / 14 for i in range(15)]] for y, k, h, z0 in ((.74, 1, .955, .895), (.62, 1.0, .992, .905), (.495, .98, 1.000, .880), (.490, .95, .991, .876), (.58, .93, .980, .860))], 'interior_macio', 1)
    K.caixa((x, .535, .906), (.345, .010, .130), 'interior_brilho', .004, K.rot(-14)); [K.torno((x + s * .097, .513, .912), [(.016, .058), (-.006, .058), (-.008, .055), (.010, .053)], 'interior_aluminio', K.rot(-14), 40, frente=False) for s in (-1, 1)]
    ecra((.025, .575, .985), .205, .084, K.rot(-6, 0, 4), 'NAVEGAÇÃO', ('VILA MAIOR FM', '98.4', '21:38'), .012); K.caixa((.025, .60, .930), (.09, .03, .05), 'interior_escuro', .008)
    # consola central, rodada alguns graus para quem conduz
    G = K.rot(0, 0, 6); R = G @ K.rot(9); c = lambda q, z, f=0: Vector((.02 + q, .505 + q * .105 + (.79 - z) * .16 - f, z))
    K.loft([[c(-.145, z) + Vector((0, .05 + d, 0)), c(-.130, z) + Vector((0, d, 0)), c(.130, z) + Vector((0, d, 0)), c(.145, z) + Vector((0, .05 + d, 0))] for z, d in ((.865, .0), (.83, .0), (.72, .0), (.63, .0), (.60, -.03))], 'interior_brilho', 1)
    for q in (-.062, .062): saida_ret(c(q, .835, .010), .108, .052, 4, R, 'interior_aluminio')
    K.caixa(c(0, .772, .004), (.238, .012, .040), 'interior_escuro', .003, R); botoes(c(0, .781, .012), 8, .022, .012, .0275, R); rodizio(c(0, .762, .012), .012, R=R)
    K.caixa(c(0, .716, .004), (.238, .012, .056), 'interior_escuro', .003, R); [rodizio(c(q, .718, .012), .021, R=R) for q in (-.090, .090)]; K.caixa(c(0, .730, .0115), (.105, .002, .018), 'ecra', 0, R); K.texto('21.5     21.5', c(0, .730, .0135), .010, 'ecra_texto', R, .0004); botoes(c(0, .705, .012), 5, .020, .012, .025, R)
    botoes(c(0, .664, .010), 4, .030, .014, .040, R)
    K.loft([[(-.125, y, .38), (-.118, y, z - .02), (-.098, y, z), (.130, y, z), (.150, y, z - .02), (.157, y, .38)] for y, z in ((.52, .585), (.36, .600), (.14, .615), (.05, .635), (-.10, .660), (-.40, .660), (-.44, .58))], 'interior_escuro', 1)
    K.caixa((.016, .255, .612), (.18, .32, .006), 'interior_carbono', .003, K.rot(-4)); alavanca(-.02, .270, .612, 'pele', 'interior_aluminio', .115, A); K.texto('M', (-.02, .236, .752), .010, 'interior_aluminio', None, .001, .2); rodizio((.080, .160, .624), .024, R=K.rot(270)); botoes((.080, .235, .618), 2, .022, .008, .028, K.rot(-90)); travao_mao(-.055, .050, .640)
    K.caixa((.016, -.27, .685), (.20, .30, .05), 'pele', .020); [costura([(q, -.41, .712), (q, -.13, .712)], A) for q in (-.076, .108)]
    for s in (-1, 1): saida_ret((s * .700, .545 if s < 0 else .590, .858), .088, .056, 4, K.rot(6, 0, -s * 8), 'interior_aluminio')
    costura([(q, .537 + d, .906 + e) for q, d, e in ((-.12, 0, .004), (.08, .025, 0), (.42, .055, -.002), (.66, .070, -.010))], A)
    K.caixa((.43, .610, .735), (.40, .006, .13), 'interior_macio', .004, K.rot(18)); K.caixa((.43, .605, .79), (.07, .010, .014), 'interior_aluminio', .004, K.rot(18))
    for s in (-1, 1): porta(s, .855, .928, .785, -.52, .76, A, 'interior_tecido', 'interior_aluminio', 'interior_carbono'); K.caixa((s * .755, -1.0, .67), (.05, .96, .48), 'interior_macio', .03)
    for q in (x, .375): banco(q, -.29, .48, .53, 'pele', 'pele', A, True, .0, 19); [K.caixa((q + s * .040, -.520, 1.055), (.020, .010, .012), 'interior_aluminio', .002) for s in (-1, 1)]
    banco_tras(-1.02, .50, 1.10, 'pele', 'pele', 24); K.caixa((0, 1.0, .885), (1.36, .30, .01), 'interior_escuro', 0); K.caixa((0, -.1, .27), (1.58, 2.2, .02), 'interior_tecido', .004); K.caixa((0, -1.40, .92), (1.22, .36, .02), 'interior_tecido', .008); pedais(x, .72, .39); cintos(.72, 1.03)
    volante(inn, (x, .375, .870), -22, .183, False, ((4, 1), (176, 1), (270, 1)), 'pele', A, 'interior_aluminio', 'M', .062, .0175); hastes((x, .375, .870)); retrovisor(Vector((0, .215, 1.245)))
# ------------------------------------------------------------------ Fiat Punto II HGT: consola prateada ao centro, saidas de ar redondas com aro e volante de tres raios
def punto(ext, inn, _v):
    x = -.35; K.COR.update(interior_escuro=((.030, .031, .033), 0, .72), interior_macio=((.075, .077, .080), 0, .70), interior_prata=((.42, .43, .44), .15, .38)); forro(ext, -1.66, .98, .84, centros=(-.95, -.4, .05), beira=.022)
    p = lambda a, dz=0: [(1.02, .940), (.84, .958 + dz), (.66 + a, .962 + dz), (.565 + a, .948 + dz), (.522 + a, .905), (.512 + a, .83), (.530 + a, .77), (.570, .69), (.62, .57), (.70, .42)]
    tablier([(q, p(a, z)) for q, a, z in ((-.775, .10, -.03), (-.66, .035, -.01), (-.37, .015, 0), (-.13, .0, 0), (.10, .0, 0), (.30, .025, 0), (.62, .06, -.01), (.775, .13, -.03))], 'interior_macio', 'interior_escuro', 5)
    K.loft([[(x + q * k, y, z0 + (h - z0) * math.sin(math.pi * (q + .205) / .41) ** .45) for q in [-.205 + i * .41 / 12 for i in range(13)]] for y, k, h, z0 in ((.80, 1, 1.0, .93), (.64, 1.0, 1.042, .93), (.505, .98, 1.046, .90), (.500, .95, 1.036, .895), (.60, .93, 1.026, .88))], 'interior_escuro', 1)
    K.caixa((x, .552, .945), (.345, .010, .135), 'interior_brilho', .004, K.rot(-14))
    for q, r in ((-.090, .058), (.090, .058)): K.torno((x + q, .535, .940), [(.014, r + .002), (-.003, r + .002), (-.005, r - .001), (.008, r - .002)], 'interior_aluminio', K.rot(-14), 36, frente=False)
    # torre central: radio em cima, saidas de ar por baixo e consola prateada ate a alavanca
    R = K.rot(4); K.loft([[(-.150, y + .05, z), (-.128, y + .004, z), (-.10, y, z), (.14, y, z), (.168, y + .004, z), (.190, y + .05, z)] for y, z in ((.72, 1.000), (.56, 1.004), (.510, .990), (.488, .955), (.482, .86), (.500, .765), (.56, .75))], 'interior_macio', 1)
    ecra((.02, .484, .950), .100, .030, R, '', (), .010); K.texto('98.4   21:38', (.02, .4775, .950), .011, 'ecra_texto', R, .0004)
    for q in (-.075, .115): rodizio((q, .486, .950), .017, 'interior_escuro', R)
    botoes((.02, .487, .922), 6, .018, .008, .024, R)
    for q in (-.052, .092): saida_ret((q, .474, .850), .128, .092, 7, R)
    K.loft([[(-.125, y + .03, z), (-.118, y, z), (-.10, y - .006, z), (.14, y - .006, z), (.158, y, z), (.165, y + .03, z)] for y, z in ((.53, .758), (.490, .750), (.482, .735), (.486, .66), (.50, .60), (.505, .590))], 'interior_prata', 1)
    for i in range(6): K.torno((.02 + (i - 2.5) * .036, .478, .728), [(.004, .0125), (-.004, .0118), (-.005, .0005)], 'interior_escuro', R, 20)
    K.caixa((.02, .474, .703), (.050, .010, .013), 'vermelho', .004, R)
    for q in (-.055, .02, .095): rodizio((q, .478, .660), .024, 'interior_escuro', R); K.torno((q, .479, .660), [(.0, .031), (-.003, .030), (-.003, .0245)], 'interior_macio', R, 28, frente=True)
    K.caixa((.02, .488, .612), (.18, .014, .028), 'interior_escuro', .004, R)
    for s in (-1, 1): K.loft([[(.02 + s * a, y, z) for a in (.145, .143, .118, .114)] if s > 0 else [(.02 - a, y, z) for a in (.145, .143, .118, .114)] for y, z in ((.505, .596), (.49, .54), (.45, .50), (.36, .475), (.22, .465))], 'interior_prata', 1)
    K.caixa((.02, .56, .53), (.23, .01, .14), 'escape_dentro', 0)
    K.loft([[(-.105, y, .34), (-.098, y, z - .02), (-.078, y, z), (.118, y, z), (.138, y, z - .02), (.145, y, .34)] for y, z in ((.54, .49), (.36, .468), (.10, .470), (-.20, .47), (-.36, .46), (-.40, .40))], 'interior_escuro', 1)
    alavanca(.02, .23, .488, 'interior_macio', 'interior_aluminio', .17, None); K.torno((.02, .216, .488 + .17 + .042), [(-.001, .013), (.003, .010), (.003, .0005)], 'interior_aluminio', K.rot(90), 20, frente=False); travao_mao(.02, .0, .500)
    for s in (-1, 1): saida_redonda(Vector((s * .675, .535 if s < 0 else .562, .868)), .046, 'interior_aluminio', K.rot(4, 0, -s * 12))
    # lado do passageiro: prateleira, risca do airbag e porta-luvas com fecho redondo
    K.caixa((.42, .568, .725), (.44, .010, .135), 'interior_macio', .014, K.rot(20)); K.torno((.27, .545, .755), [(.006, .024), (-.004, .022), (-.005, .0005)], 'interior_escuro', K.rot(20), 24); K.caixa((.42, .540, .822), (.46, .003, .004), 'escape_dentro', 0, K.rot(6)); K.texto('AIRBAG', (.60, .558, .880), .009, 'interior_macio', K.rot(20), .0006)
    K.loft([[(q, y, z) for y, z in ((.90, .966), (.86, .972), (.70, .974), (.665, .972), (.655, .962))] for q in (.24, .34, .46, .58, .64)], 'interior_macio', 1)
    for s in (-1, 1): porta(s, .812, .905, .750, -.42, .74, None, 'interior_macio', 'interior_escuro', None, 'interior_escuro'); K.caixa((s * .748, -1.02, .66), (.05, 1.12, .48), 'interior_macio', .03)
    for q in (x, .35): banco(q, -.24, .52, .52, 'interior_tecido', 'interior_escuro', None, False, .02, 18)
    banco_tras(-1.00, .52, 1.16, 'interior_tecido', 'interior_escuro', 22); K.caixa((0, 1.02, .930), (1.34, .22, .01), 'interior_escuro', 0); K.caixa((0, -.1, .28), (1.52, 2.2, .02), 'interior_escuro', .004); K.caixa((0, -1.46, .95), (1.16, .36, .02), 'interior_escuro', .008); pedais(x, .72, .39); cintos(.71, 1.08)
    volante(inn, (x, .365, .848), -23, .184, False, ((20, 1), (160, 1), (270, 1)), 'pele', None, None, '', .066, .0170); hastes((x, .365, .848), -23); T = Matrix.Translation((x, .365, .848)) @ K.rot(-23); v = bpy.data.objects['volante']
    guarda = list(K.NOVOS); K.NOVOS.clear(); K.torno((0, -.037, 0), [(.002, .036), (-.002, .035), (-.002, .024), (.0, .023)], 'interior_aluminio', None, 36); K.torno((0, -.037, 0), [(-.001, .0235), (-.0015, .0005)], 'emblema', None, 28); K.texto('FIAT', (0, -.0390, 0), .012, 'cromado', None, .001); m = K.grupo('volante_emblema', v); K.NOVOS.extend(guarda)      # o emblema roda com o volante
    retrovisor(Vector((0, .36, 1.285))); K.caixa((0, .26, 1.395), (.30, .10, .014), 'interior_teto', .005, K.rot(-20)); [K.caixa((s * .36, .215, 1.402), (.36, .14, .014), 'interior_teto', .007, K.rot(-20)) for s in (-1, 1)]
# ------------------------------------------------------------------ VW Golf IV R32: painel alto, consola de aluminio com radio e climatizador, bancos desportivos em pele
def golf(ext, inn, _v, espelho=(0, .275, 1.240)):
    K.COR.update(interior_escuro=((.026, .027, .029), 0, .68), interior_macio=((.045, .046, .049), 0, .75), interior_prata=((.42, .43, .44), .15, .38))
    x = -.37; C = 'costura'; forro(ext, -1.95, .96, .86, centros=(-1.5, -1.0, -.55, -.1, .15), beira=.028, furos=14, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
    p = lambda a, dz=0: [(.86 - a, .930 + dz), (.80 - a * .5, .950 + dz), (.66 + a, .966 + dz), (.560 + a, .954 + dz), (.520 + a, .915), (.512 + a, .84), (.526 + a, .77), (.560, .69), (.62, .57), (.70, .42)]
    tablier([(q, p(a, z)) for q, a, z in ((-.800, .08, -.03), (-.68, .03, -.01), (-.40, .01, 0), (-.14, .0, 0), (.12, .0, 0), (.32, .015, 0), (.66, .035, -.01), (.800, .09, -.03))], 'interior_macio', 'interior_escuro', 5)
    K.loft([[(x + q * k, y, z0 + (h - z0) * math.sin(math.pi * (q + .215) / .43) ** .40) for q in [-.215 + i * .43 / 14 for i in range(15)]] for y, k, h, z0 in ((.80, 1, 1.0, .93), (.64, 1.0, 1.052, .93), (.495, .98, 1.056, .885), (.488, .95, 1.045, .88), (.60, .93, 1.034, .865))], 'interior_macio', 1)
    K.caixa((x, .545, .948), (.365, .010, .150), 'interior_brilho', .004, K.rot(-14))
    # consola: saidas de ar, fila de botoes, moldura de aluminio com radio, caixa de CD e climatizador
    R = K.rot(4); K.loft([[(-.150, y + .05, z), (-.132, y + .004, z), (-.11, y, z), (.15, y, z), (.172, y + .004, z), (.190, y + .05, z)] for y, z in ((.70, .972), (.56, .974), (.512, .962), (.492, .935), (.488, .84), (.492, .795), (.54, .785))], 'interior_macio', 1)
    for q in (-.058, .098): saida_ret((q, .482, .895), .128, .066, 6, R)
    K.caixa((.02, .482, .895), (.012, .012, .066), 'interior_escuro', .003, R); botoes((.02, .483, .830), 5, .036, .024, .046, R, 'interior_escuro'); K.caixa((.02, .4775, .830), (.026, .004, .016), 'vermelho', .002, R)
    K.loft([[(-.118, y + .03, z), (-.112, y, z), (-.100, y - .006, z), (.140, y - .006, z), (.152, y, z), (.158, y + .03, z)] for y, z in ((.53, .798), (.492, .794), (.484, .784), (.488, .68), (.502, .575), (.510, .562))], 'interior_prata', 1)
    K.caixa((.02, .476, .736), (.186, .012, .054), 'interior_escuro', .003, R); K.caixa((.02, .4695, .742), (.095, .002, .018), 'ecra_azul', 0, R); K.texto('98.4   21:38', (.02, .468, .742), .010, 'ecra_texto', R, .0004); botoes((.02, .470, .720), 6, .016, .007, .021, R)
    for q in (-.058, .098): rodizio((q, .472, .736), .012, 'interior_macio', R)
    K.caixa((.02, .480, .676), (.186, .012, .050), 'interior_escuro', .003, R); K.caixa((.02, .4735, .684), (.150, .002, .005), 'escape_dentro', 0, R); botoes((.02, .474, .664), 6, .016, .007, .024, R)
    K.caixa((.02, .487, .616), (.186, .012, .050), 'interior_escuro', .003, R); K.caixa((.02, .4805, .622), (.070, .002, .020), 'ecra', 0, R); K.texto('21.5', (.02, .479, .622), .011, 'ecra_texto', R, .0004); botoes((-.050, .481, .616), 2, .018, .012, .024, R); botoes((.090, .481, .616), 2, .018, .012, .024, R)
    K.loft([[(-.110, y, .34), (-.103, y, z - .02), (-.083, y, z), (.123, y, z), (.143, y, z - .02), (.150, y, .34)] for y, z in ((.54, .53), (.36, .488), (.10, .482), (-.12, .485), (-.20, .55), (-.40, .55), (-.44, .42))], 'interior_escuro', 1)
    alavanca(.02, .25, .498, 'interior_aluminio', 'interior_aluminio', .16, C); travao_mao(.02, .04, .515)
    for s in (-1, 1): saida_ret((s * .690, .540 if s < 0 else .555, .888), .110, .070, 6, K.rot(4, 0, -s * 8))
    rodizio((-.690, .540, .805), .024, 'interior_escuro', R); K.torno((-.690, .541, .805), [(.0, .031), (-.003, .030), (-.003, .0245)], 'interior_aluminio', R, 28, frente=True)
    K.caixa((.43, .565, .715), (.46, .010, .150), 'interior_macio', .014, K.rot(20)); K.caixa((.43, .548, .770), (.10, .014, .022), 'interior_escuro', .006, K.rot(20)); K.caixa((.43, .522, .835), (.48, .003, .004), 'escape_dentro', 0, K.rot(6)); K.texto('AIRBAG', (.62, .534, .880), .009, 'interior_escuro', K.rot(14), .0006)
    for s in (-1, 1):
        porta(s, .842, .925, .790, -.46, .72, C, 'interior_escuro', 'interior_aluminio', None, 'interior_macio'); K.caixa((s * .800, -.80, .66), (.05, .60, .52), 'interior_macio', .03); K.caixa((s * .770, -.495, .62), (.05, .07, .56), 'interior_macio', .02);      # tres portas: painel fixo atras
        K.caixa((s * .752, -1.36, .66), (.05, .66, .46), 'interior_macio', .03)
    for q in (x, .37): banco(q, -.22, .51, .54, 'interior_tecido', 'pele', C, True, .02, 17); K.texto(K.NOME, (q, -.505, 1.02), .026, 'interior_aluminio', K.rot(-17), .003, .25)
    banco_tras(-1.10, .52, 1.24, 'interior_tecido', 'pele', 22); K.caixa((0, .86, .915), (1.10, .12, .01), 'interior_escuro', 0); K.caixa((0, -.1, .28), (1.58, 2.3, .02), 'interior_escuro', .004); K.caixa((0, -1.60, .93), (1.18, .36, .02), 'interior_escuro', .008); pedais(x, .72, .39); cintos(.695, 1.06, -.46)
    volante(inn, (x, .355, .850), -23, .186, False, ((12, 1), (168, 1), (270, 1)), 'pele', C, None, '', .070, .0175); hastes((x, .355, .850), -23); v = bpy.data.objects['volante']
    guarda = list(K.NOVOS); K.NOVOS.clear(); K.torno((0, -.037, 0), [(.002, .033), (-.002, .033), (-.004, .031), (-.002, .028)], 'cromado', None, 36); K.torno((0, -.037, 0), [(-.001, .029), (-.0015, .0005)], 'emblema', None, 28)
    for P in ([(-.36, .74), (0, .10), (.36, .74)], [(-.76, .30), (-.38, -.70), (0, .0), (.38, -.70), (.76, .30)]): K.tubo([(a * .033, -.0385, b * .033) for a, b in P], .0024, 'cromado', 6)
    K.caixa((0, -.016, -.128), (.040, .008, .020), 'interior_aluminio', .003); K.texto(K.NOME, (0, -.0205, -.128), .010, 'interior_escuro', None, .0008, .25); K.grupo('volante_emblema', v); K.NOVOS.extend(guarda)
    retrovisor(Vector(espelho)); K.caixa((0, .13, 1.355), (.24, .10, .014), 'interior_teto', .005, K.rot(-10)); [K.caixa((s * .36, .10, 1.352), (.36, .13, .012), 'interior_teto', .006, K.rot(-8)) for s in (-1, 1)]
# ------------------------------------------------------------------ Golf 3 e Grande Punto: usam o habitaculo do Golf IV e do Punto, encaixado na carrocaria deles
def _encaixar(faz, ext, inn, dx=(0, 0, 0), ex=1.0, tras=1.0, espelho=None, cinto=None, **kf):
    """Faz o forro a medida desta carrocaria e muda de sitio o resto do habitaculo: dx desloca, ex estreita, tras encurta o que fica atras dos bancos da frente."""
    global forro, retrovisor, cintos; velho = forro; vr, vc = retrovisor, cintos; velho(ext, **kf); fica = set(K.NOVOS); forro = lambda *a, **k: None
    if espelho: retrovisor = lambda c: vr(Vector(espelho))
    if cinto: cintos = lambda w, z, y=0: vc(*cinto)
    try: faz(ext, inn, [])
    finally: forro, retrovisor, cintos = velho, vr, vc
    M = Matrix.Translation(dx) @ Matrix.Diagonal((ex, 1, 1, 1))
    for o in K.NOVOS:
        if o in fica: continue
        for q in o.data.vertices:
            if tras != 1 and q.co.y < -.6 and o.type == 'MESH': q.co.y = -.6 + (q.co.y + .6) * tras
        o.data.transform(M)
    v = bpy.data.objects['volante']; v.location = M @ v.location
def golf3(ext, inn, _v): _encaixar(golf, ext, inn, (0, -.055, -.012), .95, .88, (0, .235, 1.222), y0=-1.86, y1=.94, z0=.86, centros=(-1.45, -1.0, -.55, -.1, .15), beira=.028, furos=14, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
def gpunto(ext, inn, _v): _encaixar(punto, ext, inn, (0, -.055, .040), .97, 1.0, (0, .33, 1.245), (.650, 1.08, -.38), y0=-1.74, y1=1.02, z0=.93, centros=(-1.05, -.45, .05), beira=.022, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
def supra(ext, inn, _v):      # painel virado para o condutor, como o do R34, passado para volante a esquerda; os textos voltam a ler-se direitos
    tx = K.texto; T = []
    def texto(t, *a, **k): r = tx({'GT-R': 'SUPRA'}.get(t, t), *a, **k); T.append(K.NOVOS[-1]); return r
    global volante; vo = volante; volante = lambda *a: vo(*a[:9], '', *a[10:])
    K.texto = texto; limpar_dentro(ext, .84, -1.75, .95, .25, .87, ('preto_brilhante',)); limpar_dentro(ext, .84, .10, .95, .25, 1.03, ('preto_brilhante',)); limpar_dentro(ext, .60, -1.30, .10, .25, 1.13, ('preto_brilhante',))
    try: _encaixar(r34, ext, inn, (0, -.02, -.045), .93, .72, (0, .04, 1.148), (.68, .94, -.38), y0=-1.70, y1=.76, z0=.86, centros=(-.9, -.4, .0))
    finally: K.texto = tx; volante = vo
    v = bpy.data.objects['volante']; E = Matrix.Diagonal((-1, 1, 1, 1)); v.location.x *= -1
    for o in K.NOVOS + [q for q in v.children_recursive if q.type == 'MESH' and q not in K.NOVOS]:
        if o.type != 'MESH' or not o.data.vertices: continue
        o.data.transform(E); o.data.flip_normals()
        if o in T: c = sum((q.co for q in o.data.vertices), Vector()) / len(o.data.vertices); o.data.transform(Matrix.Translation((2 * c.x, 0, 0)) @ E); o.data.flip_normals()
    for o in K.NOVOS:      # o retrovisor avanca com o para-brisas, que no Supra comeca mais a frente: sem isto o condutor nao o via
        P = [q.co for q in o.data.vertices] if o.type == 'MESH' else []
        if P and all(abs(q.x) < .15 and -.03 < q.y < .13 and 1.05 < q.z < 1.20 for q in P): o.data.transform(Matrix.Translation((0, .150, -.045))); print('retrovisor avanca', len(P))
# ------------------------------------------------------------------ Volkswagen Polo 9N3: quatro saidas de ar redondas, radio e climatizacao simples, interior de tecido
def polo(ext, inn, _v):
    K.COR.update(interior_escuro=((.026, .027, .029), 0, .68), interior_macio=((.045, .046, .049), 0, .75), interior_prata=((.42, .43, .44), .15, .38))
    x = -.35; C = 'costura_clara'; forro(ext, -1.80, 1.02, .90, centros=(-1.4, -1.0, -.55, -.1, .15), beira=.028, furos=14, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
    p = lambda a, dz=0: [(.90 - a, .960 + dz), (.82 - a * .5, .975 + dz), (.66 + a, .985 + dz), (.560 + a, .970 + dz), (.520 + a, .930), (.512 + a, .85), (.526 + a, .78), (.560, .70), (.62, .58), (.70, .42)]
    tablier([(q, p(a, z)) for q, a, z in ((-.755, .08, -.03), (-.64, .03, -.01), (-.38, .01, 0), (-.13, .0, 0), (.12, .0, 0), (.32, .015, 0), (.62, .035, -.01), (.755, .09, -.03))], 'interior_macio', 'interior_escuro', 5)
    K.loft([[(x + q * k, y, z0 + (h - z0) * math.sin(math.pi * (q + .200) / .40) ** .40) for q in [-.200 + i * .40 / 14 for i in range(15)]] for y, k, h, z0 in ((.80, 1, 1.015, .945), (.64, 1.0, 1.062, .945), (.495, .98, 1.066, .895), (.488, .95, 1.055, .89), (.60, .93, 1.044, .875))], 'interior_macio', 1)
    K.caixa((x, .545, .960), (.345, .010, .150), 'interior_brilho', .004, K.rot(-14))
    R = K.rot(4); K.loft([[(-.135, y + .05, z), (-.118, y + .004, z), (-.10, y, z), (.13, y, z), (.148, y + .004, z), (.165, y + .05, z)] for y, z in ((.70, .985), (.56, .988), (.512, .976), (.492, .948), (.488, .85), (.492, .80), (.54, .79))], 'interior_macio', 1)
    for q in (-.045, .075): saida_redonda((q, .484, .905), .046, 'interior_prata', R)
    botoes((.015, .484, .832), 5, .032, .022, .041, R, 'interior_escuro'); K.caixa((.015, .4785, .832), (.024, .004, .015), 'vermelho', .002, R)
    K.loft([[(-.105, y + .03, z), (-.100, y, z), (-.088, y - .006, z), (.118, y - .006, z), (.130, y, z), (.135, y + .03, z)] for y, z in ((.53, .805), (.492, .801), (.484, .790), (.488, .69), (.502, .585), (.510, .572))], 'interior_escuro', 1)
    K.caixa((.015, .476, .742), (.182, .012, .054), 'interior_brilho', .003, R); K.caixa((.015, .4695, .748), (.090, .002, .018), 'ecra_azul', 0, R); K.texto('98.4   21:38', (.015, .468, .748), .010, 'ecra_texto', R, .0004); botoes((.015, .470, .726), 6, .015, .007, .020, R)
    for q in (-.060, .090): rodizio((q, .472, .742), .011, 'interior_macio', R)
    for q in (-.052, .015, .082): rodizio((q, .486, .650), .023, 'interior_macio', R); K.torno((q, .487, .650), [(.0, .030), (-.003, .029), (-.003, .0235)], 'interior_prata', R, 28, frente=True)
    K.loft([[(-.105, y, .34), (-.098, y, z - .02), (-.080, y, z), (.110, y, z), (.128, y, z - .02), (.135, y, .34)] for y, z in ((.54, .55), (.36, .500), (.10, .485), (-.12, .485), (-.20, .52), (-.38, .52), (-.42, .42))], 'interior_escuro', 1)
    alavanca(.015, .27, .505, 'pele', 'interior_prata', .16, C); travao_mao(.015, .04, .520)
    for s in (-1, 1): saida_redonda((s * .650, .528 if s < 0 else .545, .895), .043, 'interior_prata', K.rot(4, 0, -s * 8))
    rodizio((-.650, .540, .810), .022, 'interior_escuro', R)
    K.caixa((.41, .565, .725), (.44, .010, .150), 'interior_macio', .014, K.rot(20)); K.caixa((.41, .548, .780), (.10, .014, .022), 'interior_escuro', .006, K.rot(20)); K.caixa((.41, .522, .845), (.46, .003, .004), 'escape_dentro', 0, K.rot(6)); K.texto('AIRBAG', (.58, .534, .890), .009, 'interior_escuro', K.rot(14), .0006)
    for s in (-1, 1):
        porta(s, .800, .945, .752, -.23, .74, C, 'interior_tecido', 'interior_prata', None, 'interior_macio'); porta(s, .796, .955, .744, -1.06, -.29, C, 'interior_tecido', 'interior_prata', None, 'interior_macio'); K.caixa((s * .732, -.26, .63), (.05, .10, .58), 'interior_macio', .02); K.caixa((s * .700, -1.32, .68), (.05, .46, .50), 'interior_macio', .03)
    for q in (x, .35): banco(q, -.24, .54, .50, 'interior_tecido', 'interior_tecido', C, False, .0, 16)
    banco_tras(-.98, .50, 1.16, 'interior_tecido', 'interior_tecido', 22); K.caixa((0, .90, .945), (1.08, .12, .01), 'interior_escuro', 0); K.caixa((0, -.1, .28), (1.50, 2.3, .02), 'interior_escuro', .004); K.caixa((0, -1.56, .95), (1.14, .36, .02), 'interior_escuro', .008); pedais(x, .74, .40); cintos(.665, 1.06)
    volante(inn, (x, .355, .865), -23, .184, False, ((12, 1), (168, 1), (270, 1)), 'pele', None, None, '', .070, .0165); hastes((x, .355, .865), -23); v = bpy.data.objects['volante']
    guarda = list(K.NOVOS); K.NOVOS.clear(); K.torno((0, -.037, 0), [(.002, .031), (-.002, .031), (-.004, .029), (-.002, .026)], 'cromado', None, 36); K.torno((0, -.037, 0), [(-.001, .027), (-.0015, .0005)], 'emblema', None, 28)
    for P in ([(-.36, .74), (0, .10), (.36, .74)], [(-.76, .30), (-.38, -.70), (0, .0), (.38, -.70), (.76, .30)]): K.tubo([(a * .031, -.0385, b * .031) for a, b in P], .0022, 'cromado', 6)
    K.grupo('volante_emblema', v); K.NOVOS.extend(guarda)
    retrovisor(Vector((0, .27, 1.285))); K.caixa((0, .17, 1.392), (.22, .10, .014), 'interior_teto', .005, K.rot(-10)); [K.caixa((s * .34, .14, 1.380), (.34, .13, .012), 'interior_teto', .006, K.rot(-8)) for s in (-1, 1)]
# ------------------------------------------------------------------ Mini Cooper D (R56): mostrador redondo grande ao centro, interruptores de alavanca, consola estreita com dois tubos
def mini(ext, inn, _v):
    K.COR.update(interior_prata=((.40, .41, .42), .35, .36)); x = -.35; C = 'costura_clara'
    forro(ext, -1.55, .90, .93, centros=(-1.1, -.55, -.1, .15), beira=.026, furos=14, pretos=('preto', 'pintura'))
    p = lambda a, dz=0: [(.84 - a, .925 + dz), (.76 - a * .5, .940 + dz), (.64 + a, .948 + dz), (.545 + a, .935 + dz), (.505 + a, .900), (.497 + a, .83), (.512 + a, .765), (.545, .69), (.60, .57), (.68, .42)]
    tablier([(q, p(a, z)) for q, a, z in ((-.725, .09, -.03), (-.62, .035, -.01), (-.38, .01, 0), (-.13, .0, 0), (.12, .0, 0), (.32, .012, 0), (.60, .040, -.01), (.725, .10, -.03))], 'interior_macio', 'interior_escuro', 5)
    # mostradores redondos em frente ao volante
    K.loft([[(x + q * k, y, z0 + (h - z0) * max(0, math.sin(math.pi * (q + .180) / .36)) ** .55) for q in [-.180 + i * .36 / 14 for i in range(15)]] for y, k, h, z0 in ((.74, 1, .985, .91), (.60, 1.0, 1.030, .91), (.480, .98, 1.034, .865), (.473, .95, 1.023, .86), (.57, .93, 1.012, .845))], 'interior_macio', 1)
    K.caixa((x, .528, .928), (.315, .010, .140), 'interior_brilho', .004, K.rot(-14)); [K.torno((x + s * .080, .505, .934), [(.016, .060), (-.004, .060), (-.007, .057), (.010, .054)], 'cromado', K.rot(-14), 40, frente=False) for s in (-1, 1)]
    # mostrador central: aro cromado grande com o ecra do radio la dentro
    R = K.rot(-6); c = Vector((.0, .488, .868)); K.torno(c, [(.05, .118), (-.004, .118), (-.012, .112), (-.012, .104), (.004, .100)], 'interior_prata', R, 56, frente=True); K.torno(c, [(.0, .101), (.0, .0005)], 'interior_brilho', R, 48, frente=True); ecra(c + Vector((0, -.004, .006)), .128, .070, R, 'RÁDIO', ('VILA MAIOR FM', '98.4'), .008)
    for i in range(24): a = math.radians(-40 + i * 260 / 23); K.caixa(c + R @ Vector((.092 * math.cos(a), -.003, .092 * math.sin(a))), (.0035 if i % 2 else .0055, .0012, .010), 'marcador', 0, R @ K.rot(0, 90 - math.degrees(a), 0))
    R = K.rot(6); K.loft([[(-.092, y + .04, z), (-.086, y, z), (-.074, y - .006, z), (.074, y - .006, z), (.086, y, z), (.092, y + .04, z)] for y, z in ((.52, .752), (.490, .748), (.480, .738), (.486, .65), (.500, .560), (.512, .545))], 'interior_escuro', 1)
    rodizio((0, .474, .708), .022, 'interior_prata', R); botoes((-.050, .478, .708), 1, .028, .034, .03, R); botoes((.050, .478, .708), 1, .028, .034, .03, R)
    K.torno((0, .482, .645), [(.002, .034), (-.004, .034), (-.006, .031), (-.002, .028)], 'interior_prata', R, 36, frente=True); [rodizio((q, .482, .645), .017, 'interior_macio', R) for q in (-.054, 0, .054)]
    for i in range(5):      # interruptores de alavanca, com arcos entre eles
        q = -.056 + i * .028; K.caixa((q, .474, .588), (.009, .022, .026), 'interior_prata', .003, K.rot(24)); K.tubo([(q - .014, .490, .575), (q - .014, .466, .580), (q - .014, .466, .600), (q - .014, .488, .604)], .0022, 'cromado', 6)
    for s in (-1, 1): K.tubo([(s * .098, .505, .775), (s * .100, .478, .70), (s * .104, .470, .58), (s * .108, .44, .48), (s * .110, .36, .42)], .013, 'interior_prata', 12)      # os dois tubos da consola
    for q, y in ((-.625, .518), (.625, .523), (-.165, .492), (.165, .492)): saida_redonda((q, y, .862 if abs(q) > .3 else .845), .040, 'cromado', K.rot(2, 0, -8 if q > .3 else 8 if q < -.3 else 0))
    K.loft([[(q, .490 + d, .812), (q, .482 + d, .806), (q, .484 + d, .772), (q, .494 + d, .766)] for q, d in ((.215, .008), (.32, .014), (.46, .026), (.60, .042), (.70, .070))], 'interior_prata', 1); K.caixa((.41, .545, .690), (.40, .010, .120), 'interior_macio', .014, K.rot(20)); K.caixa((.41, .528, .735), (.09, .014, .020), 'interior_escuro', .006, K.rot(20)); K.texto('AIRBAG', (.52, .512, .865), .009, 'interior_escuro', K.rot(14), .0006)
    K.loft([[(-.095, y, .30), (-.088, y, z - .02), (-.070, y, z), (.070, y, z), (.088, y, z - .02), (.095, y, .30)] for y, z in ((.50, .47), (.34, .440), (.10, .430), (-.12, .430), (-.20, .47), (-.36, .47), (-.40, .38))], 'interior_escuro', 1); [K.torno((q, .335, .442), [(-.002, .036), (.003, .034), (.003, .031), (-.03, .029), (-.03, .0005)], 'interior_prata', K.rot(90), 28, frente=False) for q in (-.036, .040)]
    alavanca(0, .20, .440, 'pele', 'cromado', .15, C); travao_mao(.0, -.01, .455)
    for s in (-1, 1):
        porta(s, .785, .925, .715, -.50, .62, C, 'interior_tecido', 'cromado', None, 'interior_macio'); K.torno((s * .688, .10, .665), [(.0, .115), (-.010, .113), (-.012, .100), (-.002, .096)], 'interior_prata', K.rot(0, 0, 90 * s) @ Matrix.Diagonal((1.9, 1, .75, 1)), 48); K.caixa((s * .690, -.92, .66), (.05, .82, .52), 'interior_macio', .03); K.caixa((s * .655, -.92, .84), (.05, .70, .05), 'interior_tecido', .015)
    for q in (x, .35): banco(q, -.26, .46, .50, 'interior_tecido', 'pele', C, False, .02, 17)
    banco_tras(-.86, .46, 1.02, 'interior_tecido', 'pele', 20); K.loft([[(q, .885 - .52 * q * q, .930), (q, .74, .944), (q, .60, .946)] for q in [-.62 + i * .124 for i in range(11)]], 'interior_escuro', 1); K.caixa((0, -.1, .25), (1.44, 2.0, .02), 'interior_escuro', .004); K.caixa((0, -1.32, .88), (1.04, .30, .02), 'interior_escuro', .008); pedais(x, .70, .36); cintos(.600, .98)
    volante(inn, (x, .325, .820), -23, .180, False, ((8, 1), (172, 1), (270, 1)), 'pele', C, 'interior_prata', 'MINI', .064, .0170); hastes((x, .325, .820), -23)
    retrovisor(Vector((0, .33, 1.235))); [K.caixa((s * .32, .18, 1.318), (.32, .13, .012), 'interior_teto', .006, K.rot(-6)) for s in (-1, 1)]
# ------------------------------------------------------------------ Honda S2000: aproveita o interior do modelo e junta o que lhe faltava
def s2000(ext, inn, velhas):
    x = -.356; B = _bvh(velhas); y_ = lambda q, z: (B.ray_cast(Vector((q, -.25, z)), Vector((0, 1, 0)))[0] or Vector((0, .13, 0))).y
    K.caixa((x, .205, .822), (.34, .008, .15), 'interior_brilho', 0, K.rot(-14)); K.caixa((-.575, .190, .845), (.17, .006, .060), 'escape_dentro', 0); K.caixa((-.115, .190, .848), (.13, .006, .060), 'escape_dentro', 0); K.caixa((-.35, .40, .74), (.80, .01, .22), 'interior_escuro', 0)
    for i in range(4): K.caixa((-.575, .172, .838 + i * .013), (.15, .014, .0028), 'interior_escuro', .0008, K.rot(-18)); K.caixa((-.115, .172, .842 + i * .013), (.11, .014, .0028), 'interior_escuro', .0008, K.rot(-18))
    # tampa do radio em aluminio, climatizador, botao de arranque vermelho e o resto do painel
    y = y_(.02, .755); K.caixa((.02, y - .002, .755), (.190, .010, .054), 'interior_aluminio', .004); K.texto('S2000', (.02, y - .0078, .755), .016, 'interior_escuro', None, .0006, .25)
    y = y_(.02, .695); K.caixa((.02, y - .001, .695), (.190, .008, .044), 'interior_escuro', .003); [rodizio((q, y - .004, .695), .015, 'interior_macio') for q in (-.045, .02, .085)]
    y = y_(-.62, .775); K.torno((-.62, y - .001, .775), [(.006, .021), (-.003, .021), (-.005, .017)], 'interior_aluminio', None, 28, frente=True); K.torno((-.62, y - .001, .775), [(.004, .017), (-.006, .016), (-.007, .0005)], 'vermelho', None, 28, frente=True); K.texto('ENGINE', (-.62, y - .009, .779), .0052, 'marcador', None, .0004); K.texto('START', (-.62, y - .009, .771), .0052, 'marcador', None, .0004)
    y = y_(.38, .79); K.texto('AIRBAG', (.52, y_(.52, .80) - .002, .80), .010, 'interior_escuro', None, .0006)
    pedais(x, .42, .37); hastes((x, -.066, .775)); cintos(.62, .92); retrovisor(Vector((0, -.03, 1.095)))
# ------------------------------------------------------------------ Opel Corsa A: painel baixo e direito, tudo em plastico cinzento, volante de dois raios e bancos em tecido
def corsaa(ext, inn, _v):
    x = -.33; K.COR.update(interior_escuro=((.028, .029, .031), 0, .72), interior_macio=((.052, .053, .056), 0, .74), interior_tecido=((.085, .090, .100), 0, .95), interior_claro=((.150, .155, .165), 0, .95)); forro(ext, -1.52, .74, .80, centros=(-1.05, -.75, -.4, -.05, .12), beira=.026, furos=14, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
    p = lambda a, dz=0: [(.775, .872), (.62, .885 + dz), (.46 + a, .888 + dz), (.375 + a, .874 + dz), (.350 + a, .845), (.345 + a, .790), (.365 + a, .735), (.40, .67), (.46, .56), (.54, .40)]
    tablier([(q, p(a, z)) for q, a, z in ((-.690, .05, -.025), (-.60, .015, -.008), (-.35, .0, 0), (-.13, .0, 0), (.10, .0, 0), (.30, .0, 0), (.58, .015, -.008), (.690, .05, -.025))], 'interior_macio', 'interior_escuro', 5)
    # caixa do quadrante, direita e com pala
    K.loft([[(x + q, y, z) for q, z in ((-.200, z0), (-.200, h - .030), (-.182, h - .008), (-.10, h), (.10, h), (.182, h - .008), (.200, h - .030), (.200, z0))] for y, h, z0 in ((.66, .905, .870), (.52, .955, .870), (.352, .972, .850), (.346, .964, .846), (.43, .950, .836))], 'interior_escuro', 1)
    K.caixa((x, .398, .895), (.350, .010, .120), 'interior_brilho', .003, K.rot(-12))
    for q, r in ((-.092, .052), (.092, .052)): K.torno((x + q, .384, .893), [(.012, r + .002), (-.001, r + .002), (-.002, r - .001), (.008, r - .001)], 'interior_macio', K.rot(-12), 36, frente=False)
    for s in (-1, 1): [K.caixa((x + s * .176, .345, .880 - i * .030), (.030, .010, .022), 'interior_macio', .003) for i in range(3)]      # teclas das luzes, ao lado do quadrante
    # consola central: saidas de ar, comandos do aquecimento, radio, isqueiro
    R = K.rot(3); K.loft([[(-.120, y + .05, z), (-.112, y + .004, z), (-.10, y, z), (.12, y, z), (.132, y + .004, z), (.140, y + .05, z)] for y, z in ((.40, .884), (.335, .880), (.326, .86), (.330, .76), (.340, .64), (.37, .56), (.42, .54))], 'interior_escuro', 1)
    for q in (-.048, .068): saida_ret((q, .322, .842), .104, .048, 5, R)
    K.caixa((.01, .324, .772), (.215, .010, .062), 'interior_macio', .004, R)
    for i, q in enumerate((-.045, .02, -.01)): K.caixa((.01, .318, .790 - i * .018), (.150, .004, .004), 'escape_dentro', 0, R); K.caixa((.01 + q, .314, .790 - i * .018), (.016, .012, .011), 'interior_claro', .002, R)
    K.torno((.098, .318, .772), [(.0, .013), (-.010, .012), (-.011, .0005)], 'interior_escuro', R, 20)
    K.caixa((.01, .326, .700), (.190, .012, .056), 'interior_brilho', .003, R); ecra((.01, .3195, .708), .078, .018, R, '', (), .004); K.texto('98.4', (.01, .3168, .708), .011, 'ecra_texto', R, .0004)
    for q in (-.070, .090): rodizio((q, .318, .700), .013, 'interior_escuro', R)
    botoes((.01, .318, .684), 5, .015, .007, .021, R); K.caixa((.01, .330, .635), (.190, .010, .040), 'escape_dentro', .003, R); K.torno((.085, .328, .600), [(.0, .013), (-.006, .012), (-.007, .0005)], 'interior_macio', R, 18)
    for s in (-1, 1): saida_ret((s * .600, .352, .842), .098, .050, 5, K.rot(3, 0, -s * 6))
    # lado do passageiro: prateleira aberta e porta-luvas por baixo
    K.caixa((.35, .352, .820), (.36, .010, .050), 'escape_dentro', .004, R); K.caixa((.35, .338, .794), (.38, .036, .010), 'interior_macio', .003, R); K.caixa((.35, .380, .712), (.38, .012, .105), 'interior_escuro', .008, K.rot(18)); K.caixa((.35, .368, .742), (.060, .010, .014), 'interior_macio', .003, K.rot(18))
    K.loft([[(-.085, y, .32), (-.080, y, z - .02), (-.062, y, z), (.082, y, z), (.100, y, z - .02), (.105, y, .32)] for y, z in ((.44, .43), (.28, .415), (.05, .41), (-.22, .40), (-.40, .34))], 'interior_escuro', 1)
    alavanca(.01, .12, .420, 'interior_escuro', 'interior_escuro', .19, None); travao_mao(.01, -.12, .420)
    for s in (-1, 1): porta(s, .735, .848, .690, -.42, .60, None, 'interior_tecido', 'interior_escuro', None, 'interior_escuro'); K.caixa((s * .672, -.90, .62), (.05, .98, .44), 'interior_macio', .03)
    for q in (x, .33): banco(q, -.30, .47, .48, 'interior_tecido', 'interior_claro', None, False, -.02, 18)
    banco_tras(-.92, .48, 1.08, 'interior_tecido', 'interior_claro', 20); K.caixa((0, .76, .872), (1.20, .10, .01), 'interior_escuro', 0); K.caixa((0, -.1, .27), (1.36, 1.95, .02), 'interior_escuro', .004); K.caixa((0, -1.32, .845), (1.10, .26, .02), 'interior_escuro', .008); pedais(x, .56, .38); cintos(.640, 1.00); K.caixa((0, .800, .565), (1.34, .012, .610), 'interior_escuro', 0)      # antepara do motor
    K.COR.update(tecido_risca=((.30, .022, .028), 0, .95), tecido_azul=((.040, .085, .200), 0, .95), tecido_claro=((.200, .205, .215), 0, .95), alcatifa=((.040, .041, .044), 0, 1.0))
    for q in (x, .33):      # tecido as riscas nos bancos, costuras, comandos e tapete
        T = Matrix.Translation((q, -.30, .47)); E = T @ Matrix.Translation((0, -.235, .06)) @ K.rot(18)
        for i, (dx, m, l) in enumerate(((-.110, 'tecido_azul', .008), (-.088, 'tecido_risca', .005), (-.045, 'tecido_claro', .003), (0, 'tecido_claro', .003), (.045, 'tecido_claro', .003), (.088, 'tecido_risca', .005), (.110, 'tecido_azul', .008))):
            H = .58; K.loft([[E @ Vector((dx + s * l / 2, d + e, h)) for s, e in ((-1, .046), (-1, .0525), (1, .0525), (1, .046))] for h, d in ((.03, .002), (.10, -.001), (H * .5, -.012), (H * .8, -.005), (H * .93, .0))], m, 1); K.loft([[T @ Vector((dx + s * l / 2, d, h + e)) for s, e in ((-1, .048), (-1, .0575), (1, .0575), (1, .048))] for d, h in ((-.23, -.010), (-.12, -.005), (0, 0), (.12, .013), (.225, .023))], m, 1)
        for s in (-1, 1): costura([E @ Vector((s * .137, .052, h)) for h in (.06, .29, .50)], 'tecido_claro'); costura([T @ Vector((s * .142, d, h)) for d, h in ((-.2, .055), (0, .064), (.2, .086))], 'tecido_claro')
        K.torno((q + (-.255 if q < 0 else .255), -.50, .52), [(-.012, .034), (.010, .032), (.014, .026), (.014, .0005)], 'interior_escuro', K.rot(0, 0, 90 if q < 0 else -90), 20); K.caixa((q, .02, .372), (.20, .018, .016), 'interior_escuro', .006)
        for d in (-.17, .17): K.caixa((q + d, -.30, .335), (.030, .52, .030), 'interior_aluminio', .004)
        K.caixa((q, .22, .286), (.40, .50, .012), 'alcatifa', .005); [K.caixa((q, .06 + i * .08, .2935), (.34, .008, .004), 'interior_escuro', .001) for i in range(5)]
    E = Matrix.Translation((0, -1.19, .54)) @ K.rot(20)      # banco de tras: as mesmas riscas e a divisao ao meio
    for c in (-.29, .29):
        for dx, m, l in ((-.11, 'tecido_azul', .008), (-.088, 'tecido_risca', .005), (.088, 'tecido_risca', .005), (.11, 'tecido_azul', .008)): K.caixa(E @ Vector((c + dx, .066, .27)), (l, .004, .47), m, .001, E.to_3x3().to_4x4()); K.caixa((c + dx, -.92, .5605), (l, .40, .004), m, .001)
    K.caixa(E @ Vector((0, .066, .27)), (.006, .004, .54), 'interior_escuro', 0, E.to_3x3().to_4x4())
    for s in (-1, 1):      # portas: tecido, manivela do vidro, puxador, trinco e bolsa; laterais de tras com cinzeiro e coluna
        w = .735; K.caixa((s * (w - .0785), .06, .705), (.006, .78, .060), 'tecido_claro', .002); K.caixa((s * (w - .0800), .06, .742), (.006, .78, .006), 'tecido_risca', .001)
        K.torno((s * (w - .083), .30, .580), [(.010, .026), (-.010, .023), (-.012, .0005)], 'interior_escuro', K.rot(0, 0, 90 * s), 20); K.caixa((s * (w - .102), .265, .605), (.012, .095, .018), 'interior_escuro', .005, K.rot(-36)); K.torno((s * (w - .120), .230, .632), [(.014, .011), (-.014, .010), (-.016, .0005)], 'interior_escuro', K.rot(0, 0, 90 * s), 16)
        K.caixa((s * (w - .083), .05, .370), (.050, .62, .110), 'interior_escuro', .014); K.caixa((s * (w - .100), .05, .4255), (.022, .57, .006), 'escape_dentro', 0); K.caixa((s * .663, -.36, .868), (.012, .012, .035), 'interior_escuro', .003)
        for i in range(5): K.caixa((s * (w - .0815), .43, .440 + i * .014), (.006, .120, .005), 'interior_escuro', .001)
        K.caixa((s * .645, -.86, .690), (.008, .74, .150), 'interior_tecido', .003); K.caixa((s * .643, -.86, .770), (.008, .74, .006), 'tecido_risca', .001); K.caixa((s * .640, -.62, .800), (.016, .080, .032), 'interior_brilho', .004); K.caixa((s * .632, -.86, .590), (.040, .50, .035), 'interior_macio', .012)
        K.tubo([(s * .520, .02, 1.215), (s * .492, -.005, 1.190), (s * .492, -.115, 1.190), (s * .520, -.14, 1.215)], .008, 'interior_escuro', 8) if s > 0 else None
        K.caixa((s * .585, -.445, 1.150), (.014, .040, .060), 'interior_escuro', .006); K.torno((s * .572, -.445, 1.150), [(.004, .013), (-.004, .012), (-.005, .0005)], 'cromado', K.rot(0, 0, 90 * s), 14)
    # painel: pala do quadrante com aro, relogio, quatro piscas, manipulos, chave na ignicao, grelha do desembaciador e altifalantes
    K.tubo([(x - .176, .388, .838), (x - .180, .378, .948), (x - .168, .374, .957), (x + .168, .374, .957), (x + .180, .378, .948), (x + .176, .388, .838)], .0028, 'interior_macio', 6)
    for i in range(24): K.caixa((-.55 + i * .048, .665, .8865), (.032, .010, .003), 'escape_dentro', 0)
    for s in (-1, 1): [K.caixa((s * .52 + (i - 3) * .014, .52, .8915), (.005, .070, .003), 'escape_dentro', 0) for i in range(7)]
    K.caixa((.01, .338, .8765), (.115, .020, .026), 'interior_escuro', .004, K.rot(-10)); K.caixa((.01, .3265, .8765), (.070, .003, .017), 'interior_brilho', .001, K.rot(-10)); K.texto('21:38', (.01, .3242, .8765), .0095, 'ecra_texto', K.rot(-10), .0004)
    K.caixa((.105, .318, .740), (.018, .010, .013), 'vermelho', .002, K.rot(3)); K.caixa((-.082, .318, .740), (.018, .010, .013), 'interior_brilho', .002, K.rot(3))
    K.texto('CORSA', (.46, .348, .846), .013, 'tecido_claro', K.rot(3), .0008, .2); K.tubo([(x + .055, .260, .742), (x + .078, .250, .738)], .012, 'interior_escuro', 12); K.caixa((x + .092, .246, .736), (.030, .003, .017), 'interior_aluminio', .001, K.rot(20)); K.tubo([(x + .100, .244, .730), (x + .103, .242, .690)], .0012, 'cromado', 5); K.caixa((x + .103, .241, .675), (.017, .004, .028), 'tecido_risca', .002)
    K.texto('1  3  5', (.010, .1045 - .02, .420 + .19 + .040), .007, 'tecido_claro', K.rot(-62), .0005)
    for q, m in ((-.115, 'tecido_azul'), (-.105, 'interior_claro'), (.0, 'interior_claro'), (.105, 'interior_claro'), (.115, 'tecido_risca')): K.caixa((.01 + q * .78, .3195, .7985), (.004, .003, .004), m, 0, K.rot(3))
    # consola: fole da alavanca, cinzeiro e porta-moedas; teto: luz de cortesia e espelho na pala
    for i in range(4): K.torno((.01, .12, .424 + i * .011), [(-.005, .056 - i * .010), (0, .060 - i * .010), (.005, .054 - i * .010)], 'interior_macio', K.rot(90), 24, frente=False)
    K.caixa((.01, .315, .421), (.110, .070, .010), 'escape_dentro', .004); K.caixa((.01, .315, .426), (.120, .010, .010), 'interior_macio', .002); K.caixa((.01, .020, .413), (.090, .060, .010), 'escape_dentro', .004)
    K.caixa((0, -.33, 1.3225), (.095, .050, .016), 'interior_claro', .005); K.caixa((.38, .110, 1.2905), (.110, .060, .004), 'espelho', .001, K.rot(-22))
    c = Vector((x, .225, .800)); volante(inn, c, -24, .185, False, ((8, 1), (172, 1)), 'interior_escuro', None, None, '', .070, .0135); hastes(c, -24); v = bpy.data.objects['volante']
    guarda = list(K.NOVOS); K.NOVOS.clear(); K.caixa((0, -.0365, 0), (.090, .004, .040), 'interior_escuro', .006); K.torno((0, -.0390, 0), [(.001, .017), (-.001, .016), (-.001, .013), (.001, .013)], 'interior_aluminio', None, 28); K.caixa((0, -.0392, 0), (.030, .002, .0035), 'interior_aluminio', 0, K.rot(0, 12, 0)); K.grupo('volante_emblema', v); K.NOVOS.extend(guarda)
    retrovisor(Vector((0, .215, 1.225))); [K.caixa((s * .32, .120, 1.300), (.34, .14, .014), 'interior_teto', .007, K.rot(-22)) for s in (-1, 1)]
# ------------------------------------------------------------------ BMW 118d (E87): tablier inclinado sobre as saidas de ar, friso de aluminio, dois comandos redondos no climatizador
def serie1(ext, inn, _v):
    K.COR.update(interior_escuro=((.026, .027, .029), 0, .68), interior_macio=((.045, .046, .049), 0, .75), tecido_banco=((.085, .088, .095), 0, .95), alcatifa=((.030, .031, .033), 0, 1.0), azul_i=((.010, .13, .48), .1, .3), branco_i=((.80, .81, .82), .1, .3))
    x = -.37; forro(ext, -1.98, .82, .93, centros=(-1.5, -1.0, -.55, -.1, .12), beira=.028, furos=14, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
    p = lambda a, dz=0: [(.80 - a, .955 + dz), (.74 - a * .5, .985 + dz), (.62 + a, 1.002 + dz), (.545 + a, .992 + dz), (.500 + a, .952), (.490 + a, .885), (.505 + a, .800), (.545, .71), (.62, .58), (.70, .42)]
    tablier([(q, p(a, z)) for q, a, z in ((-.810, .08, -.03), (-.68, .03, -.01), (-.40, .01, 0), (-.14, .0, 0), (.12, .0, 0), (.32, .015, 0), (.66, .040, -.01), (.810, .09, -.03))], 'interior_macio', 'interior_escuro', 5)
    K.loft([[(x + q * k, y, z0 + (h - z0) * math.sin(math.pi * (q + .205) / .41) ** .38) for q in [-.205 + i * .41 / 14 for i in range(15)]] for y, k, h, z0 in ((.76, 1, 1.02, .96), (.62, 1.0, 1.066, .965), (.480, .98, 1.072, .925), (.474, .95, 1.062, .92), (.57, .93, 1.050, .905))], 'interior_macio', 1); sum(q.normal.z * q.area for q in K.NOVOS[-1].data.polygons if q.center.z > 1.0 and q.center.y > .49) < 0 and K.virar(K.NOVOS[-1])
    A = [(x + q * .97, .545, .915 + 1.0 * (1.056 - .915) * math.sin(math.pi * (q + .205) / .41) ** .38) for q in [-.205 + i * .41 / 20 for i in range(21)]]; K.malha('fundo', [(x, .530, .905)] + A, [(0, i + 1, i + 2) for i in range(20)], 'interior_escuro'); sum(q.normal.y * q.area for q in K.NOVOS[-1].data.polygons) > 0 and K.virar(K.NOVOS[-1])
    K.caixa((x, .522, .962), (.312, .010, .124), 'interior_brilho', .004, K.rot(-14)); [K.torno((x + s * .086, .499, .970), [(.016, .055), (-.004, .055), (-.006, .052), (.010, .050)], 'interior_aluminio', K.rot(-14), 40, frente=False) for s in (-1, 1)]
    # centro: duas saidas de ar com os quatro piscas ao meio, por baixo da onda do tablier
    R = K.rot(5); m = .02; K.loft([[(m - .172, y + .05, z), (m - .160, y + .006, z), (m - .14, y, z), (m + .14, y, z), (m + .160, y + .006, z), (m + .172, y + .05, z)] for y, z in ((.66, 1.012), (.54, 1.014), (.492, 1.000), (.476, .975), (.472, .880), (.478, .866), (.53, .858))], 'interior_macio', 1)
    for q in (-.080, .080): saida_ret((m + q, .463, .926), .122, .072, 6, R, 'interior_brilho')
    K.caixa((m, .463, .926), (.026, .012, .076), 'interior_escuro', .003, R); K.caixa((m, .456, .936), (.018, .004, .018), 'vermelho', .002, R); botoes((m, .458, .908), 1, .018, .014, .02, R)
    # friso de aluminio, do centro a porta do passageiro e um troco curto do lado do volante
    def friso(L): K.loft([[(q, y - .004, z + .017), (q, y - .010, z + .010), (q, y - .010, z - .010), (q, y - .004, z - .017)] for q, y, z in L], 'interior_aluminio', 1)
    friso([(m - .165, .478, .848), (m + .165, .478, .848), (.32, .502, .852), (.50, .514, .858), (.68, .532, .866), (.775, .560, .872)]); friso([(-.785, .562, .872), (-.70, .538, .866), (-.60, .522, .858)])
    # climatizador e radio, numa consola que afunila para baixo
    K.loft([[(m - w, y + .05, z), (m - w + .012, y, z), (m + w - .012, y, z), (m + w, y + .05, z)] for w, y, z in ((.150, .486, .828), (.148, .478, .822), (.140, .484, .74), (.130, .500, .63), (.126, .515, .56))], 'interior_escuro', 1)
    K.caixa((m, .474, .790), (.232, .012, .054), 'interior_brilho', .004, R)
    for q in (-.078, .078): rodizio((m + q, .466, .790), .0225, 'interior_escuro', R); K.torno((m + q, .466, .790), [(.002, .0265), (-.004, .0255), (-.003, .0235)], 'interior_aluminio', R, 30, frente=True)
    K.caixa((m, .4672, .806), (.090, .002, .013), 'ecra', 0, R); K.texto('21.5    21.5', (m, .4658, .806), .008, 'ecra_texto', R, .0004); botoes((m, .4675, .787), 5, .015, .011, .0185, R); botoes((m, .4680, .772), 3, .024, .009, .031, R)
    for s in (-1, 1): botoes((m + s * .118, .470, .803), 1, .014, .012, .02, R, marca=False); botoes((m + s * .118, .472, .780), 1, .014, .012, .02, R, marca=False)
    K.caixa((m, .484, .706), (.232, .012, .072), 'interior_brilho', .004, R); K.caixa((m, .4770, .727), (.140, .002, .018), 'ecra', 0, R); K.texto('98.4 FM   21:38', (m, .4755, .727), .010, 'ecra_texto', R, .0004); K.caixa((m, .4785, .709), (.130, .002, .004), 'escape_dentro', 0, R); botoes((m, .480, .692), 8, .016, .011, .019, R); rodizio((m - .098, .478, .720), .011, 'interior_macio', R); rodizio((m + .098, .478, .720), .011, 'interior_macio', R)
    K.caixa((m, .497, .635), (.205, .010, .050), 'interior_macio', .006, K.rot(9)); K.texto('SPORT   DTC', (m, .4915, .650), .008, 'marcador', K.rot(9), .0004)
    # consola do meio, com friso de aluminio, alavanca de seis velocidades, travao de mao e apoio de braco
    K.loft([[(m - .118, y, .34), (m - .110, y, z - .02), (m - .090, y, z), (m + .090, y, z), (m + .110, y, z - .02), (m + .118, y, .34)] for y, z in ((.54, .575), (.40, .545), (.10, .535), (-.10, .540), (-.18, .600), (-.42, .600), (-.46, .47))], 'interior_escuro', 1)
    K.caixa((m, .255, .5445), (.158, .300, .006), 'interior_aluminio', .004, K.rot(-3)); K.caixa((m, .255, .5475), (.142, .284, .004), 'interior_escuro', .003, K.rot(-3)); K.caixa((m, .375, .550), (.120, .050, .006), 'escape_dentro', .003, K.rot(-3))
    alavanca(m, .215, .548, 'pele', 'interior_aluminio', .150, 'costura'); K.texto('1 3 5', (m, .186, .7295), .0065, 'marcador', K.rot(-62), .0005); travao_mao(m - .035, .055, .568); K.caixa((m, -.31, .620), (.170, .24, .045), 'pele', .018); K.caixa((m + .050, .030, .540), (.060, .090, .006), 'escape_dentro', .003)
    for s in (-1, 1): saida_ret((s * .705, .530 if s < 0 else .545, .925), .100, .066, 5, K.rot(5, 0, -s * 8), 'interior_brilho')
    rodizio((-.690, .520, .822), .022, 'interior_escuro', R); K.torno((-.690, .521, .822), [(.0, .028), (-.003, .027), (-.003, .0225)], 'interior_aluminio', R, 28, frente=True)
    K.caixa((.43, .545, .745), (.44, .010, .140), 'interior_macio', .014, K.rot(20)); K.caixa((.43, .524, .795), (.11, .012, .020), 'interior_escuro', .006, K.rot(20)); K.texto('AIRBAG', (.64, .522, .955), .009, 'interior_escuro', K.rot(18), .0006); K.caixa((-.175, .478, .895), (.030, .010, .030), 'interior_aluminio', .006, R); K.texto('START', (-.175, .4722, .895), .006, 'interior_escuro', R, .0004)
    for s in (-1, 1):
        for y0, y1 in ((-.36, .66), (-1.12, -.42)): porta(s, .845, 1.000, .775, y0, y1, 'costura', 'interior_tecido', 'interior_aluminio', 'interior_aluminio', 'interior_macio')
        K.caixa((s * .765, -.39, .64), (.05, .09, .62), 'interior_macio', .02); K.caixa((s * .750, -1.50, .74), (.05, .78, .52), 'interior_macio', .03)
        for y in (.30, -.80): K.tubo([(s * .565, y + .07, 1.268), (s * .540, y + .05, 1.245), (s * .540, y - .05, 1.245), (s * .565, y - .07, 1.268)], .008, 'interior_teto', 8) if (s > 0 or y < 0) else None
    for q in (x, .37): banco(q, -.27, .50, .54, 'tecido_banco', 'interior_tecido', 'costura', False, .0, 18); K.caixa((q, .20, .292), (.42, .50, .012), 'alcatifa', .005); [K.caixa((q, .05 + i * .07, .2995), (.34, .008, .004), 'interior_escuro', .001) for i in range(5)]; K.torno((q + (-.268 if q < 0 else .268), -.47, .54), [(-.012, .034), (.010, .032), (.014, .026), (.014, .0005)], 'interior_escuro', K.rot(0, 0, 90 if q < 0 else -90), 20)
    banco_tras(-1.13, .52, 1.24, 'tecido_banco', 'interior_tecido', 22); K.caixa((0, .80, .945), (1.20, .12, .01), 'interior_escuro', 0); K.caixa((0, -.1, .28), (1.58, 2.4, .02), 'alcatifa', .004); K.caixa((0, -1.72, .98), (1.18, .44, .02), 'interior_escuro', .008); pedais(x, .70, .39); cintos(.735, 1.09)
    volante(inn, (x, .345, .880), -22, .186, False, ((8, 1), (172, 1), (270, 1)), 'pele', 'costura', 'interior_aluminio', '', .066, .0172); hastes((x, .345, .880)); v = bpy.data.objects['volante']
    guarda = list(K.NOVOS); K.NOVOS.clear(); K.torno((0, -.037, 0), [(.002, .024), (-.002, .024), (-.004, .0225), (-.002, .0215)], 'cromado', None, 36); K.torno((0, -.037, 0), [(-.001, .0215), (-.0015, .0005)], 'interior_brilho', None, 28)
    for k in range(4): K.malha('quarto', [(0, -.0393, 0)] + [(.0135 * math.cos(t), -.0391, .0135 * math.sin(t)) for t in [math.pi / 2 * (k + i / 5) for i in range(6)]], [(0, i + 1, i + 2) for i in range(5)], 'azul_i' if k % 2 else 'branco_i'); sum(q.normal.y * q.area for q in K.NOVOS[-1].data.polygons) > 0 and K.virar(K.NOVOS[-1])
    K.grupo('volante_emblema', v); K.NOVOS.extend(guarda)
    retrovisor(Vector((0, .20, 1.262))); K.caixa((0, .00, 1.350), (.24, .10, .014), 'interior_teto', .005, K.rot(-8)); K.caixa((0, -.02, 1.341), (.09, .04, .008), 'interior_claro', .003, K.rot(-8)); [K.caixa((s * .36, -.03, 1.338), (.36, .13, .012), 'interior_teto', .006, K.rot(-8)) for s in (-1, 1)]
# ------------------------------------------------------------------ Honda Civic Canidio: tablier liso e redondo, consola num painel oval virado para quem conduz, bancos cinzentos com fio laranja e verde
def canidio(ext, inn, _v):
    x = -.36; K.COR.update(interior_escuro=((.030, .031, .033), 0, .72), interior_macio=((.058, .059, .062), 0, .76), interior_tecido=((.100, .102, .108), 0, .95), interior_claro=((.170, .172, .176), 0, .95), interior_painel=((.092, .094, .099), 0, .80), risca_tecido=((.150, .155, .170), 0, .95), hora=((.10, .75, .55), 0, .5), alcatifa=((.040, .041, .044), 0, 1.0))
    forro(ext, -1.72, .84, .84, .030, centros=(-1.2, -.85, -.45, -.1, .05), beira=.026, furos=14, pretos=('preto', 'preto_brilhante', 'pintura', 'pintura_laranja', 'pintura_verde', 'pintura_verde2', 'junta', 'junta_b', 'plastico'))
    [K.caixa((s * .690, -1.60, .660), (.04, .44, .56), 'interior_macio', .01) for s in (-1, 1)]; K.caixa((0, -1.795, .660), (1.40, .03, .50), 'interior_escuro', .008)      # laterais e fundo da mala
    for s in (-1, 1):      # capa lisa dos pilares da frente, por cima das emendas do forro
        L_ = []
        for A, B in (((.668, .640, .950), (.770, .478, .870)), ((.650, .500, 1.022), (.742, .455, 1.000)), ((.606, .260, 1.150), (.700, .314, 1.096)), ((.574, .110, 1.236), (.667, .121, 1.186)), ((.556, .030, 1.270), (.640, -.041, 1.244))):
            A, B = Vector(A), Vector(B); C_ = (A + B) / 2 + Vector((.010, .012, .008)); L_.append([q + (Vector((.10, -.30, 1.02)) - q).normalized() * .046 for q in (A.lerp(B, -.02), A.lerp(B, .2) + (C_ - (A + B) / 2) * .7, C_, A.lerp(B, .8) + (C_ - (A + B) / 2) * .7, A.lerp(B, 1.0))])
        K.loft([[(s * q.x, q.y, q.z) for q in l] for l in L_], 'interior_teto', 1); o = K.NOVOS[-1]; sum(q.normal.dot(Vector((0, -.3, 1.0)) - q.center) for q in o.data.polygons) < 0 and K.virar(o)
    # tablier do EG: aba larga que nasce do quadrante e desce ate ao passageiro, faixa funda por baixo dela e painel claro ate aos joelhos
    zt = lambda q: .922 + .066 * math.exp(-(abs(q - x) / .235) ** 2.6) + .012 * math.exp(-((q - .02) / .20) ** 2) - .008 * max(0, abs(q) - .62) / .13
    fu = lambda q: 1.0 if -.735 < q < .238 else 0.0      # 1 onde ha faixa funda
    def perfil(q):
        z, r = zt(q), fu(q); b = .010 * max(0, abs(q) - .60) / .15; y = .425 + b - .012 * math.exp(-((q - .02) / .17) ** 4)
        return [(.900, .868), (.76, z - .046), (.62, z - .012), (.53, z), (.468, z - .006), (.446, z - .017), (.440, z - .030), (.446 + .012 * r, z - .040)], [(.446 + .012 * r, z - .040), (.434 + .070 * r, .895 + (z - .040 - .895) * .6 * r), (.426 + .074 * r, .850), (y + .012 * r, .838), (y, .826)], [(y, .826), (y + .004, .775), (y + .012, .725), (y + .030, .690), (.50, .640), (.56, .52), (.62, .38)]
    X = [-.760, -.7351, -.734, -.66, -.58, -.52, -.46, -.41, -.36, -.31, -.26, -.20, -.13, -.06, .0, .06, .12, .18, .237, .2381, .30, .40, .52, .63, .70, .760]
    for k, m, oy, oz in ((0, 'interior_macio', -.3, 1.6), (1, 'interior_escuro', -.3, .88), (2, 'interior_painel', -.6, .75)):
        K.loft([[(q, y, z) for y, z in perfil(q)[k]] for q in X], m, 1); o = K.NOVOS[-1]
        for f in o.data.polygons: f.normal.dot(Vector((f.center.x, oy, oz)) - f.center) < 0 and f.flip()      # faces todas viradas para quem vai no carro
        o.data.update()
    zq = zt(x) - .040; F_ = [(-.150, .850), (.150, .850), (.158, .885), (.140, zq - .010), (.09, zq), (-.09, zq), (-.140, zq - .010), (-.158, .885)]; K.malha('fundo_quadrante', [(x + a, .492, z) for a, z in F_], [tuple(range(8))], 'interior_brilho'); K.NOVOS[-1].data.polygons[0].normal.y > 0 and K.virar(K.NOVOS[-1])
    # relogio, duas saidas de ar ao centro, uma de cada lado, todas dentro da faixa
    K.caixa((-.118, .462, .882), (.066, .030, .052), 'interior_escuro', .004); K.caixa((-.118, .4465, .893), (.050, .002, .018), 'interior_brilho', .001); K.texto('21:38', (-.118, .4450, .893), .012, 'hora', None, .0004); K.caixa((-.118, .4465, .868), (.050, .002, .015), 'interior_brilho', .001); K.caixa((-.118, .4450, .868), (.016, .002, .009), 'vermelho', .001)
    for q in (-.018, .118): saida_ret((q, .456, .882), .124, .058, 5)
    saida_ret((-.650, .462, .878), .118, .050, 5, K.rot(0, 0, 6)); saida_ret((.655, .4335, .872), .112, .046, 5, K.rot(0, 0, -5), 'interior_macio')
    # consola do meio: aquecimento de manipulos e radio, sobre uma placa um pouco saliente
    R = K.rot(5); pl = lambda q, z, d=0: (.030 + q, .409 + (.826 - z) * .087 - d, z); K.caixa(pl(0, .752, -.006), (.300, .030, .150), 'interior_painel', .010, R)
    K.caixa(pl(0, .790, .008), (.262, .008, .062), 'interior_escuro', .004, R)
    for i in range(7): K.caixa(pl(-.108 + i * .036, .812, .014), (.032, .008, .013), 'interior_macio', .002, R); K.caixa(pl(-.108 + i * .036, .812, .0185), (.012, .001, .0025), 'marcador', 0, R)
    for z, q in ((.794, -.040), (.777, .052)): K.caixa(pl(0, z, .0125), (.205, .002, .0045), 'escape_dentro', 0, R); K.caixa(pl(q, z, .018), (.012, .012, .014), 'interior_claro', .002, R); [K.caixa(pl(s * .118, z, .0125), (.010, .001, .006), m, 0, R) for s, m in ((-1, 'ecra_azul'), (1, 'vermelho'))]
    K.caixa(pl(0, .718, .008), (.190, .010, .056), 'interior_brilho', .003, R); K.caixa(pl(.012, .729, .0135), (.092, .002, .017), 'ecra', 0, R); K.texto('98.4', pl(.022, .729, .0150), .011, 'hora', R, .0004); [rodizio(pl(q, .727, .012), .0115, 'interior_escuro', R) for q in (-.074, .080)]; botoes(pl(.004, .704, .0135), 6, .016, .008, .021, R)
    # comandos a esquerda do volante e a direita da coluna
    for i, z in enumerate((.798, .768)):
        for q in (-.655, -.612): K.caixa((q, .428, z), (.038, .012, .024), 'interior_escuro', .003); K.caixa((q, .4215, z + .003), (.012, .001, .005), 'marcador', 0)
    rodizio((-.565, .424, .783), .012, 'interior_escuro'); K.caixa((-.172, .426, .795), (.036, .012, .034), 'interior_escuro', .003); K.caixa((-.172, .4195, .798), (.012, .001, .006), 'marcador', 0)
    # porta-luvas, com o vinco a toda a volta
    K.caixa((.455, .432, .745), (.440, .012, .120), 'interior_escuro', .010, K.rot(7)); K.caixa((.455, .428, .745), (.430, .014, .110), 'interior_macio', .012, K.rot(7)); K.caixa((.455, .418, .786), (.090, .010, .018), 'interior_escuro', .004, K.rot(7))
    # torre da consola: dois arrumos abertos, cinzeiro e isqueiro
    TW = lambda z: .118 + .040 * max(0, min(1, (z - .47) / .20)); L = [(.690, .428), (.640, .432), (.560, .440), (.490, .425), (.455, .390), (.445, .30)]
    K.loft([[(.030 - TW(z) - .0, .56, z), (.030 - TW(z), y + .010, z), (.030 - TW(z) + .010, y, z), (.030 + TW(z) - .010, y, z), (.030 + TW(z), y + .010, z), (.030 + TW(z), .56, z)] for z, y in L], 'interior_painel', 1)
    for z, a in ((.655, .046), (.600, .046)): K.caixa((.030, .428, z), (.236, .012, a), 'escape_dentro', .006); K.caixa((.030, .420, z - a / 2), (.236, .016, .006), 'interior_escuro', .002)
    K.caixa((.005, .4285, .528), (.130, .012, .052), 'interior_escuro', .006, K.rot(-8)); K.caixa((.005, .421, .540), (.060, .006, .008), 'interior_macio', .002, K.rot(-8)); K.torno((.112, .426, .528), [(.004, .017), (-.004, .016), (-.007, .011), (-.007, .0005)], 'interior_escuro', K.rot(-8), 20)
    # consola central, alavanca com fole e travao de mao
    K.loft([[(-.080, y, .30), (-.075, y, z - .02), (-.055, y, z), (.085, y, z), (.105, y, z - .02), (.110, y, .30)] for y, z in ((.50, .44), (.36, .430), (.25, .405), (.08, .400), (-.02, .395), (-.10, .385), (-.40, .380), (-.50, .33))], 'interior_painel', 1)
    for i in range(4): K.torno((.015, .14, .406 + i * .011), [(-.005, .056 - i * .010), (0, .060 - i * .010), (.005, .054 - i * .010)], 'interior_macio', K.rot(90), 24, frente=False)
    alavanca(.015, .14, .406, 'interior_escuro', 'interior_escuro', .19, None); K.texto('1  3  5', (.015, .115, .406 + .19 + .040), .007, 'interior_claro', K.rot(-62), .0005); travao_mao(.015, -.12, .410); K.caixa((.015, -.38, .381), (.120, .130, .010), 'escape_dentro', .004)
    for s in (-1, 1): porta(s, .800, .880, .755, -.44, .66, None, 'interior_tecido', 'interior_escuro', None, 'interior_escuro'); K.caixa((s * .735, -.95, .64), (.05, 1.00, .46), 'interior_macio', .03)
    for q in (x, .36): banco(q, -.28, .44, .50, 'interior_tecido', 'interior_claro', None, True, .02, 18)
    banco_tras(-1.02, .46, 1.14, 'interior_tecido', 'interior_claro', 22); K.caixa((0, .90, .868), (1.32, .10, .01), 'interior_escuro', 0); K.caixa((0, -.1, .235), (1.60, 2.10, .02), 'interior_escuro', .004); [K.caixa((s * .765, .79, .56), (.03, .30, .66), 'interior_escuro', .004) for s in (-1, 1)]; K.caixa((0, -1.50, .885), (1.14, .32, .02), 'interior_escuro', .008); pedais(x, .62, .36); cintos(.690, 1.02); K.caixa((0, .900, .560), (1.44, .012, .610), 'interior_escuro', 0)      # antepara do motor
    for q in (x, .36):      # riscas do tecido, costuras, comandos, calhas e tapete
        T = Matrix.Translation((q, -.28, .44)); E = T @ Matrix.Translation((0, -.235, .06)) @ K.rot(18); H = .56
        for i in range(9):
            dx = -.112 + i * .028; l = .0045; K.loft([[E @ Vector((dx + s * l / 2, d + e, h)) for s, e in ((-1, .046), (-1, .0525), (1, .0525), (1, .046))] for h, d in ((.03, .002), (.10, -.001), (H * .5, -.012), (H * .8, -.005), (H * .93, .0))], 'risca_tecido', 0); K.loft([[T @ Vector((dx + s * l / 2, d, h + e)) for s, e in ((-1, .048), (-1, .0575), (1, .0575), (1, .048))] for d, h in ((-.23, -.010), (-.12, -.005), (0, 0), (.12, .013), (.225, .023))], 'risca_tecido', 0)
        for s in (-1, 1): costura([E @ Vector((s * .137, .052, h)) for h in (.06, .29, .50)], 'interior_claro'); costura([T @ Vector((s * .142, d, h)) for d, h in ((-.2, .055), (0, .064), (.2, .086))], 'interior_claro')
        K.torno((q + (-.265 if q < 0 else .265), -.48, .49), [(-.012, .034), (.010, .032), (.014, .026), (.014, .0005)], 'interior_escuro', K.rot(0, 0, 90 if q < 0 else -90), 20); K.caixa((q, .04, .342), (.20, .018, .016), 'interior_escuro', .006)
        for d in (-.17, .17): K.caixa((q + d, -.28, .300), (.030, .54, .030), 'interior_aluminio', .004)
        K.caixa((q, .28, .251), (.42, .54, .012), 'alcatifa', .005); [K.caixa((q, .10 + i * .08, .2585), (.36, .008, .004), 'interior_escuro', .001) for i in range(5)]
    for s in (-1, 1):      # portas: tecido, manivela do vidro, puxador, trinco, bolsa e coluna; laterais de tras; pega e cinto
        w = .800; K.caixa((s * (w - .0785), .08, .725), (.006, .82, .070), 'interior_claro', .002); [K.caixa((s * (w - .0815), -.32 + i * .032, .725), (.004, .004, .066), 'risca_tecido', 0) for i in range(26)]
        K.torno((s * (w - .083), .34, .600), [(.010, .026), (-.010, .023), (-.012, .0005)], 'interior_escuro', K.rot(0, 0, 90 * s), 20); K.caixa((s * (w - .102), .305, .625), (.012, .095, .018), 'interior_escuro', .005, K.rot(-36)); K.torno((s * (w - .120), .270, .652), [(.014, .011), (-.014, .010), (-.016, .0005)], 'interior_escuro', K.rot(0, 0, 90 * s), 16)
        K.caixa((s * (w - .083), .08, .370), (.050, .66, .110), 'interior_escuro', .014); K.caixa((s * (w - .100), .08, .4255), (.022, .60, .006), 'escape_dentro', 0); K.torno((s * (w - .082), .47, .455), [(.006, .066), (-.004, .064), (-.006, .058), (.000, .0005)], 'interior_escuro', K.rot(0, 0, 90 * s), 28)
        K.caixa((s * .708, -.93, .715), (.008, .78, .150), 'interior_tecido', .003); K.caixa((s * .695, -.93, .600), (.040, .52, .035), 'interior_macio', .012)
        K.caixa((s * .640, -.475, 1.150), (.014, .040, .060), 'interior_escuro', .006); K.torno((s * .627, -.475, 1.150), [(.004, .013), (-.004, .012), (-.005, .0005)], 'cromado', K.rot(0, 0, 90 * s), 14)
    K.tubo([(.560, .00, 1.225), (.532, -.025, 1.200), (.532, -.135, 1.200), (.560, -.16, 1.225)], .008, 'interior_escuro', 8)
    K.caixa((-.02, .640, .9425), (.200, .050, .006), 'escape_dentro', .002, K.rot(4)); [K.caixa((-.02, .622 + i * .009, .9465 - i * .0006), (.196, .0035, .005), 'interior_escuro', 0, K.rot(4)) for i in range(5)]      # saida do desembaciador
    K.tubo([(x + .055, .330, .752), (x + .078, .320, .748)], .012, 'interior_escuro', 12); K.caixa((x + .092, .316, .746), (.030, .003, .017), 'interior_aluminio', .001, K.rot(20)); K.tubo([(x + .100, .314, .740), (x + .103, .312, .700)], .0012, 'cromado', 5); K.caixa((x + .103, .311, .685), (.017, .004, .028), 'interior_macio', .002)
    K.caixa((0, -.33, 1.312), (.095, .050, .016), 'interior_claro', .005)
    c = Vector((x, .295, .768)); volante(inn, c, -24, .186, False, ((6, 1), (174, 1), (270, 1)), 'pele', None, None, '', .070, .0150); hastes(c, -24); v = bpy.data.objects['volante']
    guarda = list(K.NOVOS); K.NOVOS.clear(); g = lambda P, r: K.tubo([(a * .62, -.0385, b * .62) for a, b in P], r, 'interior_aluminio', 6); g([(-.028, .024), (.028, .024), (.023, -.024), (-.023, -.024), (-.028, .024)], .0010); [g([(s * .0185, .0185), (s * .0145, .003), (s * .0145, -.004), (s * .0155, -.0185)], .0017) for s in (-1, 1)]; g([(-.0145, 0), (.0145, 0)], .0016)
    for s in (-1, 1): K.loft([[(s * a, y, z) for a, y, z in ((.030, -.030, h * .046), (.062, -.026, h * .040), (.098, -.012, h * .030))] for h in (1, .4, -.4, -1)], 'interior_macio', 0); o = K.NOVOS[-1]; sum(q.normal.y * q.area for q in o.data.polygons) > 0 and K.virar(o)
    K.grupo('volante_emblema', v); K.NOVOS.extend(guarda)
    retrovisor(Vector((0, .165, 1.240))); [K.caixa((s * .34, .060, 1.270), (.36, .14, .014), 'interior_teto', .007, K.rot(-20)) for s in (-1, 1)]
# ------------------------------------------------------------------ BMW 118d F20: o habitaculo do Serie 1 anterior, mudado para esta carrocaria, com o ecra solto em cima do tablier e costuras escuras
def _f20(ext, inn, _v):
    K.COR.update(costura=((.05, .05, .055), 0, .8)); serie1(ext, inn, _v); m = .02
    for o in [o for o in K.NOVOS if o.name.startswith('tubo') and o.data.materials[0].name == 'interior_teto' and min(q.co.y for q in o.data.vertices) > .15]: K.NOVOS.remove(o); bpy.data.objects.remove(o)      # a pega da frente ficava solta, a frente do tejadilho
    K.caixa((0, .86, .58), (1.60, .02, .66), 'interior_escuro', 0); K.caixa((0, .62, .285), (1.62, .56, .012), 'alcatifa', 0); [K.caixa((s * .790, .66, .60), (.015, .46, .66), 'interior_escuro', 0) for s in (-1, 1)]      # fundo e lados do sitio dos pes
    R = K.rot(-12, 0, 3)
    K.caixa((m, .560, 1.004), (.150, .050, .030), 'interior_escuro', .008, R); K.caixa((m, .548, 1.056), (.214, .018, .104), 'interior_escuro', .010, R); K.caixa((m, .5372, 1.0580), (.196, .004, .088), 'interior_brilho', .002, R); T = Matrix.Translation((m, .5345, 1.0586)) @ R
    K.caixa(T @ Vector((0, 0, 0)), (.180, .001, .074), 'ecra', 0, R); K.caixa(T @ Vector((0, -.0008, .0305)), (.178, .0005, .012), 'ecra_azul', 0, R); K.texto('MENU', T @ Vector((-.066, -.0014, .0305)), .0058, 'ecra_texto', R, .0004); K.texto('21.5 C', T @ Vector((.064, -.0014, .0305)), .0056, 'ecra_texto', R, .0004)
    for i, t in enumerate(('Radio', 'Telefone', 'Navegacao', 'Veiculo')): K.texto(t, T @ Vector((-.040, -.0014, .0140 - i * .0135)), .0072, 'ecra_texto', R, .0004)
    K.caixa(T @ Vector((-.040, -.0006, .0140)), (.086, .0004, .0125), 'ecra_azul', 0, R); K.torno(T @ Vector((.048, -.0008, -.006)), [(0, .0215), (-.0008, .0205), (0, .0190)], 'ecra_texto', R, 28, frente=True)
def f20(ext, inn, _v): _encaixar(_f20, ext, inn, (0, -.020, -.030), .985, .95, (0, .150, 1.225), (.700, 1.05, -.30), y0=-1.95, y1=.84, z0=.90, centros=(-1.5, -1.0, -.55, -.1, .12), beira=.028, furos=14, pretos=('preto', 'preto_brilhante', 'borracha', 'borracha_b', 'pintura', 'junta', 'junta_b', 'plastico'))
