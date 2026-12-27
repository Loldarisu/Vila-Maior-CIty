#!/usr/bin/env python3
"""Modela de raiz um Opel Corsa A 1.2i de 3 portas, com a frente de 1990 a 1993 (carrocaria, rodas, luzes), e exporta-o no formato do jogo.
Uso: build_corsaa.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy e scikit-image)
Mesmo metodo do build_punto.py: um corpo implicito limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas, onde as janelas, luzes, portas e entradas de ar
sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y). Medidas da ficha publica (3,652 x 1,535 x 1,365 m; 2,343 m entre eixos) e proporcoes tiradas a olho de fotografias.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU = 1.1715, .322, .279
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-1.95, .62), (-1.80, .76), (-1.64, .888), (-1.35, 1.098), (-1.10, 1.279), (-1.06, 1.305), (-1.02, 1.322), (-.95, 1.334), (-.75, 1.352), (-.45, 1.365), (-.20, 1.362), (-.02, 1.350), (.10, 1.330), (.17, 1.306), (.23, 1.276), (.32, 1.220), (.52, 1.090), (.70, .970), (.755, .936), (.80, .927), (.98, .912), (1.20, .880), (1.44, .826), (1.59, .776), (1.70, .728), (1.78, .67), (1.95, .50)])
FRENTE = curva([(.05, 1.60), (.17, 1.705), (.215, 1.785), (.25, 1.810), (.30, 1.822), (.42, 1.829), (.485, 1.824), (.512, 1.792), (.53, 1.768), (.60, 1.754), (.68, 1.732), (.72, 1.70), (.78, 1.60), (.90, 1.32), (1.45, .4)])
TRAS = curva([(.05, 1.50), (.17, 1.64), (.22, 1.76), (.26, 1.798), (.32, 1.815), (.45, 1.824), (.52, 1.820), (.545, 1.778), (.57, 1.748), (.70, 1.728), (.80, 1.706), (.87, 1.676), (.95, 1.635), (1.10, 1.56), (1.45, 1.38)])
LARGO = curva([(.05, .66), (.17, .722), (.24, .738), (.34, .747), (.50, .752), (.64, .748), (.76, .738), (.84, .724), (.885, .705), (1.0, .666), (1.15, .612), (1.28, .562), (1.42, .505)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .77; q = np.abs(y)
    beira = .772 - .055 * np.clip((q - 1.0) / .6, 0, 1); bojo = .024 * np.exp(-(np.abs(q - EIXO - .10) / .47) ** 4) / (1 + np.exp(-np.clip((beira - z) / .008, -40, 40)))      # guarda-lamas salientes, com a beira marcada por cima
    aperto = .050 * np.clip((y - .85) / 1.0, 0, 1) ** 1.7 + (.022 + .030 * np.clip((z - .80) / .4, 0, 1)) * np.clip((-y - .6) / 1.1, 0, 1) ** 1.5
    lado = a - LARGO(z) - bojo + aperto
    frente = y - FRENTE(z) + .050 * u ** 2 + .11 * u ** 8
    tras = -y - TRAS(z) + .030 * u ** 2 + .07 * u ** 9
    vidro = np.clip((y - .05) / .55, 0, 1) * .10 * (a / .65) ** 2 - np.clip((-y - .95) / .3, 0, 1) * .035 * (a / .55) ** 2
    capo = np.clip((y - .82) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.016 + .020 * capo) * (a / .55) ** 2.6
    topo = topo - .009 * capo * np.exp(-((a - .47 - .05 * np.clip(1.7 - y, 0, 1)) / .030) ** 2)      # vincos do capo, dos farois ao para-brisas
    topo = topo * np.where((y > .17) & (y < .76), .86, 1.0)
    return smax([smax([lado, topo], .060), smax([frente, tras, .165 - z], .03)], .035)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.0235):
    X = np.arange(-d, .92, d); Y = np.arange(-1.95, 2.00, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
    for _ in range(3): g = grad(V); V -= g * (F(*V.T) / (g * g).sum(1))[:, None]
    return V, T[:, ::-1]
import time; T0 = time.time(); V, T = casca(); bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.context.scene.collection
b = bmesh.new(); vs = [b.verts.new(v) for v in V]
for t in T:
    try: b.faces.new([vs[i] for i in t])
    except ValueError: pass
bmesh.ops.remove_doubles(b, verts=b.verts, dist=.003); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
b.normal_update(); g_ = [f for f in b.faces]; C_ = np.array([tuple(f.calc_center_median()) for f in g_]); N_ = grad(C_)
if sum(Vector(n).dot(f.normal) for n, f in zip(N_[::50], g_[::50])) < 0: bmesh.ops.reverse_faces(b, faces=g_)
CAMADA = b.faces.layers.int.new('r'); NOMES = ['pintura']
VISTA = dict(lado=((1, 2), 0, 1), frente=((0, 2), 1, 1), tras=((0, 2), 1, -1), cima=((0, 1), 2, 1))
def dentro(p, P):
    r = False
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: r = not r
    return r
def suave(P, n=4, fechado=True):      # Catmull-Rom: arredonda um contorno dado por poucos pontos
    Q = [np.array(p, float) for p in P]; N = len(Q); out = []
    for i in range(N if fechado else N - 1):
        g = lambda j: Q[j % N] if fechado else Q[max(0, min(N - 1, j))]; a, c, d, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        out += [tuple(.5 * (2 * c + (d - a) * t + (2 * a - 5 * c + 4 * d - e) * t * t + (3 * c - a - 3 * d + e) * t ** 3)) for t in [k / n for k in range(n)]]
    return out if fechado else out + [tuple(Q[-1])]
def recorte(vista, P, nome, so=None, filtro=None, lim=.12):
    """Corta a superficie pelo contorno P e marca o que fica la dentro."""
    (i, j), e, s = VISTA[vista]; P = [tuple(map(float, p)) for p in P]
    if nome not in NOMES: NOMES.append(nome)
    x0, x1, y0, y1 = min(p[0] for p in P) - .03, max(p[0] for p in P) + .03, min(p[1] for p in P) - .03, max(p[1] for p in P) + .03
    zona = set()
    for f in b.faces:
        if f.normal[e] * s <= lim: continue
        c = f.calc_center_median()
        if x0 < c[i] < x1 and y0 < c[j] < y1 and (filtro is None or filtro(c)): zona.add(f)
    for p, q in zip(P, P[1:] + P[:1]):
        L = math.dist(p, q)
        if L < 1e-6: continue
        a0, a1, b0, b1 = min(p[0], q[0]) - 1e-4, max(p[0], q[0]) + 1e-4, min(p[1], q[1]) - 1e-4, max(p[1], q[1]) + 1e-4; g = []
        for f in zona:
            c = [v.co for v in f.verts]
            if max(v[i] for v in c) >= a0 and min(v[i] for v in c) <= a1 and max(v[j] for v in c) >= b0 and min(v[j] for v in c) <= b1: g.append(f)
        if not g: continue
        co = Vector((0, 0, 0)); co[i], co[j] = p; no = Vector((0, 0, 0)); no[i], no[j] = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        zona -= set(g); r = bmesh.ops.bisect_plane(b, geom=list({x for f in g for x in list(f.verts) + list(f.edges)}) + g, plane_co=co, plane_no=no, dist=1e-5); novas = [f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)]; [f.normal_update() for f in novas]; zona.update(novas)
    k = NOMES.index(nome); n = 0
    for f in zona:
        if f.is_valid:
            c = f.calc_center_median()
            if dentro((c[i], c[j]), P) and (so is None or NOMES[f[CAMADA]] in so): f[CAMADA] = k; n += 1
    if not n: print('AVISO: recorte vazio', nome, vista)
def linha(vista, P, larg=.005, nome='junta', so=('pintura',), filtro=None):
    """Frincha de largura constante ao longo de uma linha aberta (ou fechada, repetindo o primeiro ponto)."""
    Q = [np.array(p, float) for p in P]; fecha = np.allclose(Q[0], Q[-1]); A, B = [], []
    for i, p in enumerate(Q):
        t0 = Q[i] - Q[i - 1] if i else (Q[0] - Q[-2] if fecha else Q[1] - Q[0]); t1 = Q[i + 1] - Q[i] if i < len(Q) - 1 else (Q[1] - Q[0] if fecha else t0); t0 = t0 / np.linalg.norm(t0); t1 = t1 / np.linalg.norm(t1); m = t0 + t1; m = m / np.linalg.norm(m); n = np.array([-m[1], m[0]]) * larg / 2 / max(.5, m.dot(t0)); A.append(p + n); B.append(p - n)
    recorte(vista, A + B[::-1], nome, so, filtro)
L_ = lambda px, py: ((px - 707.5) / 328.2, (678 - (px - 323) * .0208 - py) / 328.2)      # pontos lidos numa fotografia de perfil
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
# ---- vista de lado
for e in (EIXO, -EIXO): recorte('lado', circulo(e, .279, RP), 'cava')
VID = lambda c: c.z > .80
recorte('lado', [L_(*p) for p in ((569, 257), (771, 257), (781, 263), (806, 285), (901, 379), (904, 388), (900, 396), (577, 396))], 'plastico', filtro=VID); recorte('lado', [L_(*p) for p in ((579, 267), (742, 267), (777, 388), (586, 388))], 'vidro', ('plastico',)); recorte('lado', [L_(*p) for p in ((750, 267), (766, 267), (776, 272), (799, 293), (884, 378), (884, 388), (786, 388))], 'vidro', ('plastico',))
recorte('lado', [(-.488, 1.268), (-.905, 1.252), (-.945, 1.236), (-1.325, .890), (-1.338, .862), (-1.322, .845), (-.488, .845)], 'plastico', filtro=VID); recorte('lado', [(-.515, 1.240), (-.900, 1.226), (-.925, 1.216), (-1.290, .884), (-1.292, .872), (-1.280, .868), (-.515, .869)], 'vidro', ('plastico',))
linha('lado', [L_(*p) for p in ((562, 246), (557, 330), (555, 405), (549, 480), (551, 545), (558, 566), (575, 573), (760, 577), (905, 577), (934, 572), (941, 560), (944, 500), (942, 440), (932, 410), (906, 380), (812, 283), (783, 256), (766, 247), (562, 246))], .0055)
linha('lado', [(.06, 1.300), (-.20, 1.306), (-.60, 1.298), (-1.00, 1.272)], .011, 'junta', ('pintura',), lambda c: c.z > 1.2 and c.x > .44)      # calha do tejadilho
recorte('lado', [(EIXO - RP - .006, .165), (EIXO - RP - .010, .232), (0, .222), (-EIXO + RP + .010, .220), (-EIXO + RP + .006, .165)], 'saia', ('pintura',)); recorte('lado', circulo(.825, .655, .018, 14, .013), 'luz_pisca_dir')
PC_F = [(1.40, .505), (2.1, .505), (2.1, .10), (1.40, .10)]; PC_T = [(-1.40, .540), (-2.1, .540), (-2.1, .10), (-1.40, .10)]
recorte('lado', PC_F, 'para_choques', ('pintura',), None, .02); recorte('lado', PC_T, 'para_choques', ('pintura',), None, .02)
# ---- frente
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
recorte('frente', [(-.01, .505), (.9, .505), (.9, .10), (-.01, .10)], 'para_choques', NOVA, FN)
recorte('lado', [(1.640, .518), (1.628, .60), (1.606, .690), (2.1, .690), (2.1, .518)], 'canto', ('pintura',), lambda c: c.x > .38, .02)
recorte('frente', [(.420, .537), (.60, .538), (.90, .541), (.90, .672), (.60, .674), (.422, .676)], 'farol_', ('canto',), None, .02); recorte('frente', [(.628, .50), (.9, .50), (.9, .70), (.622, .70)], 'pisca_', ('farol_',), None, .02)
recorte('frente', [(-.01, .651), (.325, .647), (.340, .643), (.348, .634), (.349, .622), (.343, .576), (.337, .563), (.324, .555), (-.01, .551)], 'grelha', ('pintura', 'canto'), FN)
linha('frente', [(-.01, .695), (.40, .694), (.58, .691), (.645, .690)], .0055, filtro=FN); linha('frente', [(.405, .518), (.405, .690)], .004, 'junta', ('pintura', 'canto'), FN)
recorte('frente', [(-.01, .272), (.29, .272), (.300, .265), (.280, .222), (.268, .216), (-.01, .216)], 'grelha_baixa', ('para_choques',), FN)
linha('frente', [(-.01, .462), (.45, .462), (.80, .462)], .007, 'junta', ('para_choques',), FN); linha('lado', [(1.45, .462), (1.90, .462)], .007, 'junta', ('para_choques',))
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .75
recorte('cima', [(-.01, .855), (.25, .842), (.48, .800), (.60, .752), (.672, .700), (.640, .640), (.55, .700), (.40, .745), (.20, .768), (-.01, .772)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .782), (.20, .777), (.40, .752), (.55, .706), (.640, .652), (.600, .47), (.555, .285), (.535, .200), (.42, .222), (.20, .240), (-.01, .244)], 'plastico_', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .756), (.20, .751), (.39, .727), (.53, .685), (.608, .638), (.574, .47), (.532, .300), (.514, .226), (.41, .246), (.20, .263), (-.01, .267)], 'vidro', ('plastico_',), CP)
linha('cima', suave([(.690, .74), (.700, .85), (.690, 1.10), (.672, 1.35), (.655, 1.60), (.640, 1.74)], 4, False), .0055, filtro=lambda c: c.z > .688)
# ---- traseira
TR = lambda c: c.y < -1.0
recorte('tras', [(-.01, 1.263), (.25, 1.261), (.445, 1.254), (.478, 1.232), (.505, 1.16), (.588, .915), (.590, .885), (.570, .868), (.25, .862), (-.01, .861)], 'plastico', ('pintura',), TR)
recorte('tras', [(-.01, 1.236), (.25, 1.234), (.435, 1.228), (.455, 1.214), (.480, 1.15), (.558, .915), (.558, .900), (.545, .892), (.25, .888), (-.01, .887)], 'vidro', ('plastico',), TR)
FT = [(-1.545, .558), (-1.555, .792), (-2.0, .792), (-2.0, .558)]; recorte('lado', FT, 'canto_t', ('pintura',), None, 0.0); recorte('tras', [(.578, .558), (.90, .558), (.90, .792), (.578, .792)], 'luz_travao', ('canto_t',), TR, .02)
linha('tras', [(.578, .795), (.90, .795)], .005, 'junta', ('pintura', 'canto_t', 'luz_travao'), TR); linha('lado', [(-1.545, .55), (-1.555, .795), (-1.80, .795)], .005, 'junta', ('pintura', 'canto_t', 'luz_travao'), lambda c: c.x > .578)
for z0, z1, n in ((.558, .624, 'luz_marcha_atras'), (.624, .700, 'luz_pisca_dir'), (.700, .742, 'luz_presenca')): recorte('tras', [(.57, z0), (.9, z0), (.9, z1), (.57, z1)], n, ('luz_travao',), TR, .02); recorte('lado', [(-1.50, z0), (-2.0, z0), (-2.0, z1), (-1.50, z1)], n, ('luz_travao',), TR, 0.0)
recorte('lado', FT, 'luz_travao', ('canto_t',), lambda c: c.x > .578, 0.0)
linha('tras', [(-.01, 1.300), (.44, 1.294), (.500, 1.268), (.530, 1.215), (.632, .905), (.640, .812), (.572, .800), (.570, .553), (-.01, .553)], .0055, 'junta', ('pintura', 'canto_t'), TR)
recorte('tras', [(-.01, .540), (.9, .540), (.9, .10), (-.01, .10)], 'para_choques', NOVA + ('canto_t',), TR)
linha('tras', [(-.01, .492), (.45, .492), (.85, .492)], .007, 'junta', ('para_choques',), TR); linha('lado', [(-1.45, .492), (-1.90, .492)], .007, 'junta', ('para_choques',))
for z0 in (.624, .700): linha('tras', [(.578, z0), (.90, z0)], .004, 'junta', ('luz_travao', 'luz_presenca', 'luz_marcha_atras', 'luz_pisca_dir'), TR)
linha('tras', [(.578, .556), (.578, .794)], .008, 'junta', ('pintura', 'canto_t', 'luz_travao', 'luz_presenca', 'luz_marcha_atras', 'luz_pisca_dir'), TR)
linha('frente', [(.420, .537), (.422, .676), (.60, .674), (.90, .672)], .007, 'junta', ('canto', 'farol_', 'pisca_'), FN); linha('frente', [(.420, .537), (.60, .538), (.90, .541)], .007, 'junta', ('canto', 'farol_', 'pisca_'), FN); linha('lado', [(1.640, .54), (1.628, .60), (1.608, .672)], .006, 'junta', ('canto', 'farol_', 'pisca_'), lambda c: c.x > .6)
linha('frente', [(-.01, .300), (.36, .300), (.50, .285), (.80, .285)], .005, 'junta', ('para_choques',), FN); linha('lado', [(1.45, .285), (1.90, .285)], .005, 'junta', ('para_choques',)); linha('tras', [(-.01, .310), (.85, .310)], .005, 'junta', ('para_choques',), TR); linha('lado', [(-1.45, .310), (-1.90, .310)], .005, 'junta', ('para_choques',))
for f in b.faces:      # fundo do carro
    if f.normal.z < -.9 and f.calc_center_median().z < .21: f[CAMADA] = NOMES.index('cava')      # trocado por uma chapa lisa
# ---- espelhar e separar por zona
bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
Z = {}
for f in b.faces: Z.setdefault(NOMES[f[CAMADA]], []).append([tuple(v.co) for v in f.verts])
print({k: len(v) for k, v in Z.items()}, 'recortes: %.0f s' % (time.time() - T0))
def zona(nome, desvio=0.0):
    """Vertices e faces de uma zona, nos dois lados, deslocados ao longo da normal da carrocaria."""
    v, f, ix = [], [], {}
    for s in (1, -1):
        for q in Z.get(nome, []):
            t = []
            for p in q:
                k = (round(p[0] * s, 5) + 0.0, round(p[1], 5), round(p[2], 5))
                if k not in ix: ix[k] = len(v); v.append((p[0] * s, p[1], p[2]))
                t.append(ix[k])
            t = t if s > 0 else t[::-1]
            if len(set(t)) > 2: f.append(t)
    P = np.array(v); A = P.copy(); A[:, 0] = np.abs(A[:, 0]); n = grad(A); n[:, 0] *= np.where(P[:, 0] < 0, -1, 1); n /= np.linalg.norm(n, axis=1)[:, None]; return P + n * desvio, f, n
def obj(nome, v, f, mat, n=None):
    us = sorted({i for q in f for i in q}); ix = {a: k for k, a in enumerate(us)}; v = [v[i] for i in us]; f = [[ix[i] for i in q] for q in f]; n = None if n is None else [n[i] for i in us]
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in v], [], f); me.validate(); me.update(); me.shade_smooth()
    if n is not None: me.normals_split_custom_set_from_vertices([tuple(p) for p in n])
    o = bpy.data.objects.new(nome, me); COL.objects.link(o); return K._reg(o, mat)
def bordo(f):
    c = {}
    for q in f:
        for a, d in zip(q, q[1:] + q[:1]): c[(a, d)] = 1
    return [(a, d) for a, d in c if (d, a) not in c]
def relevo(nome, h, mat, saia=None):      # zona saliente (h > 0) ou recuada (h < 0), com as paredes a volta
    v, f, n = zona(nome, h); v0, _, _ = zona(nome); obj(nome, v, f, mat, n); B = bordo(f); k = len(v)
    if B: obj(nome + '_b', np.concatenate([v, v0]), [(d, a, a + k, d + k) if h > 0 else (d, a, a + k, d + k) for a, d in B if not (abs(v[a][0]) < 1e-3 and abs(v[d][0]) < 1e-3)], saia or mat)
MAT = {}; ext0 = None; K.preparar(MAT, None)
K.COR.update(pintura=((.42, .012, .015), .1, .32), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.016, .016, .017), 0, .55), para_choques=((.050, .052, .055), 0, .62), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.42, .008, .008), 0, .1), luz_travao=((.42, .008, .008), 0, .1), luz_pisca_esq=((.75, .22, .01), 0, .15), luz_pisca_dir=((.75, .22, .01), 0, .15), luz_marcha_atras=((.75, .75, .75), 0, .12), jante=((.50, .51, .53), .5, .38), jante_escura=((.03, .03, .032), .3, .5), pneu=((.014, .014, .014), 0, .85), farol_fundo=((.50, .51, .53), .8, .22))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .20)
Z['pintura'] += Z.pop('canto', []) + Z.pop('canto_t', []); Z['plastico'] += Z.pop('plastico_', [])
for n in ('pintura', 'vidro', 'plastico'): v, f, nn = zona(n); obj(n, v, f, n, nn)
for n in ('luz_presenca', 'luz_travao'): v, f, nn = zona(n, .004); obj(n, v, f, n, nn)
v, f, nn = zona('luz_marcha_atras', .004)      # a direita a luz de marcha atras, a esquerda o nevoeiro vermelho
for s, m in ((1, 'luz_marcha_atras'), (-1, 'luz_presenca')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
relevo('junta', -.005, 'junta'); relevo('saia', .008, 'pintura'); relevo('para_choques', .010, 'para_choques'); relevo('grelha_baixa', -.035, 'junta', 'para_choques'); relevo('grelha', -.040, 'junta', 'plastico')
Z['farol_t'] = Z['farol_'] + Z['pisca_']; relevo('farol_t', -.045, 'farol_fundo', 'farol_fundo'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn); v, f, nn = zona('pisca_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
v, f, nn = zona('luz_pisca_dir', .004)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
K.COR['fundo_chapa'] = ((.10, .10, .105), 0, .95)
for n in ('pintura', 'plastico', 'junta'):      # avesso da chapa a volta do habitaculo, para as frinchas nao deixarem ver a rua por dentro
    v, f, nn = zona(n, -.013); f = [q[::-1] for q in f if min(v[i][2] for i in q) > .80 and v[q[0]][1] < .78]; obj('avesso', v, f, 'fundo_chapa', -nn)
def _acha(x, z, s):      # y da carrocaria em (x, z), do lado da frente (s = 1) ou de tras (-1)
    a, c = 0.0, 2.1 * s
    for _ in range(40):
        m = (a + c) / 2
        if F(np.array([abs(x)]), np.array([m]), np.array([z]))[0] < 0: a = m
        else: c = m
    return a
def _lado(y, z):
    a, c = 0.0, 1.0
    for _ in range(40):
        m = (a + c) / 2
        if F(np.array([m]), np.array([y]), np.array([z]))[0] < 0: a = m
        else: c = m
    return a
def _cima(x, y):
    a, c = .4, 1.6
    for _ in range(40):
        m = (a + c) / 2
        if F(np.array([abs(x)]), np.array([y]), np.array([m]))[0] < 0: a = m
        else: c = m
    return a
def para_fora(n=1):      # pecas da roda: normais viradas para +X
    for o in K.NOVOS[-n:]:
        if sum(p.normal.x * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
def _tras(x, z): return _acha(x, z, -1)
for s in (-1, 1):
    # farol retangular: reflector claro, caixa do medio ao centro e pisca cor de laranja ao lado
    c = Vector((s * .520, _acha(.52, .60, 1) - .012, .606)); aneis = [[(q * w, -d, k * h) for q, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, h, d in ((.090, .060, .0), (.084, .054, .004), (.062, .042, .018), (.036, .026, .027), (.016, .014, .030))]; v = [c + Vector((x * s, y, z)) for a in aneis for x, y, z in a]
    K.malha('reflector', v, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(4) for j in range(4)] + [(16, 17, 18, 19)], 'luz_medios'); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
    K.torno(c + Vector((0, -.018, 0)), [(-.012, .0005), (-.011, .008), (-.004, .013), (.010, .013)], 'cromado', K.rot(0, 0, 180), 20, frente=False); K.tubo([c + Vector((0, -.012, -.050)), c + Vector((0, -.014, 0))], .0016, 'cromado', 6)
    for i in range(17): x = .434 + i * .0112; K.tubo([(s * x, _acha(x, z, 1) + .0012, z) for z in (.546, .575, .605, .635, .667)], .0019, 'farol_vidro', 5)      # estrias do vidro
    for i in range(6): x = .640 + i * .0105; K.tubo([(s * x, _acha(x, z, 1) + .0012, z) for z in (.548, .605, .664)], .0019, 'farol_vidro', 5)
    y = _acha(.665, .60, 1) - .028; K.caixa((s * .660, y, .603), (.052, .012, .096), 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', .006, K.rot(-6, 0, -s * 30)); y = _acha(.626, .60, 1) - .018; K.caixa((s * .625, y, .603), (.005, .030, .134), 'plastico', .001, K.rot(-6))
    # grelha de quatro laminas
    for i in range(4): z = .568 + i * .0225; X = [.335 * q / 8 for q in range(9)]; K.loft([[(s * x, _acha(x, z, 1) - .028, z + .006), (s * x, _acha(x, z, 1) - .010, z + .002), (s * x, _acha(x, z, 1) - .010, z - .003), (s * x, _acha(x, z, 1) - .028, z - .007)] for x in X], 'plastico', 0); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
    # espelho preto no canto da janela
    zz = .905; y0 = .500; x0 = _lado(y0, .875); K.loft([[(s * x, y + r * math.cos(a), z + r * .8 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .02, y0, .880, .032), (x0 + .025, y0 - .006, .885, .030), (x0 + .060, y0 - .012, .895, .032))], 'plastico', 1, True)
    def aro(x, y, z, a, h, e): return [(s * x, y + q * a, z + w * h) for q, w in ((-1, -.85), (-.6, -1), (.5, -.92), (1, -.55), (1, .55), (.5, .92), (-.6, 1), (-1, .85))]
    K.loft([aro(x, y0 - .02 + d, zz, a, h, 0) for x, d, a, h in ((x0 + .045, .004, .030, .046), (x0 + .055, 0, .040, .058), (x0 + .13, -.006, .040, .062), (x0 + .195, -.014, .036, .058), (x0 + .208, -.018, .024, .046))], 'plastico', 1, True)
    K.caixa((s * (x0 + .125), y0 - .070, zz), (.125, .003, .094), 'espelho', .001, K.rot(0, 0, -s * 3))
    # puxador, fechadura e friso das portas
    y1, z1 = L_(594, 421); x1 = _lado(y1, z1); K.caixa((s * (x1 - .002), y1, z1), (.022, .128, .034), 'plastico', .006); K.caixa((s * (x1 + .008), y1 - .006, z1 + .002), (.010, .096, .018), 'cromado', .003); y2, z2 = L_(596, 444); K.torno((s * (_lado(y2, z2) + .002), y2, z2), [(-.004, .013), (.001, .012), (.001, .0005)], 'cromado', K.rot(0, 0, -s * 90), 16, frente=False)
    for ya, yb in ((-EIXO + RP + .010, L_(549, 1)[0] - .006), (L_(549, 1)[0] + .006, .708), (.722, EIXO - RP - .012)):
        Y = [ya + (yb - ya) * i / 6 for i in range(7)]; K.loft([[(s * (_lado(y, .432 + h) + d), y, .432 + h) for h, d in ((-.032, 0), (-.027, .010), (-.006, .012), (-.003, .009), (.003, .009), (.006, .012), (.027, .010), (.032, 0))] for y in Y], 'plastico', 0); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        for y, w in ((ya, -1), (yb, 1)): K.caixa((s * (_lado(y, .432) + .004), y - w * .002, .432), (.014, .004, .058), 'plastico', 0)
K.torno((_lado(-.806, .590) + .001, -.806, .590), [(-.006, .052), (.004, .050), (.006, .046), (.005, .020), (.012, .018), (.012, .0005)], 'plastico', K.rot(0, 0, -90), 32, frente=False)      # tampao do deposito, a direita
# escovas, antena e limpa-vidros de tras
for x0, y0, x1, y1 in ((-.42, .745, .06, .800), (.08, .775, .56, .665)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y - .012 * math.sin(math.pi * i / 8), _cima(x, y - .012 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = .84; x = -.60; K.tubo([(x, y, _cima(x, y)), (x, y - .05, _cima(x, y) + .20), (x, y - .18, _cima(x, y) + .62)], .0024, 'junta', 6); K.torno((x, y, _cima(x, y) + .006), [(-.012, .016), (.008, .011), (.018, .0005)], 'plastico', K.rot(90), 16)
pt = lambda x, z, d=.012: (x, _tras(x, z) - d, z); K.tubo([pt(0, .872), pt(.10, .890), pt(.25, .915), pt(.44, .940)], .0065, 'junta', 6); K.torno(pt(0, .866, .008), [(-.018, .0005), (-.016, .017), (.012, .022)], 'plastico', K.rot(-20), 20)
K.caixa((0, _tras(0, 1.284) - .003, 1.284), (.05, .02, .012), 'junta', .003, K.rot(-35))      # borracha do vidro
K.caixa((0, _tras(0, .775) - .008, .775), (.46, .030, .032), 'para_choques', .006); K.torno((0, _tras(0, .775) - .023, .775), [(-.002, .0005), (-.002, .012), (.003, .014)], 'cromado', None, 18)
def emblema(z, s, r=.030, y=None, T=None):      # anel com um raio, desenhado por nos
    y = _acha(0, z, s) + s * .003 if y is None else y; T = T or (K.rot(0, 0, 180) if s > 0 else Matrix()); K.torno((0, y, z), [(.003, r), (-.004, r), (-.005, r * .90), (-.003, r * .80), (.003, r * .80)], 'cromado', T, 32, frente=False)
    K.malha('raio', [Vector((0, y, z)) + T.to_3x3() @ Vector((a * r, -.003, b * r)) for a, b in ((-1.0, .10), (.12, .22), (.02, .02), (1.0, -.10), (-.12, -.22), (-.02, -.02))], [(0, 5, 2, 1), (5, 4, 3, 2)], 'cromado'); o = K.NOVOS[-1]; w = T.to_3x3() @ Vector((0, -1, 0)); sum(p.normal.dot(w) * p.area for p in o.data.polygons) < 0 and K.virar(o)
K.COR.update(pneu_sulco=((.004, .004, .004), 0, .9), emblema=((.05, .05, .055), .5, .3), risca=((.45, .012, .015), 0, .45), letras=((.035, .036, .038), .2, .35)); K.caixa((0, 0, .175), (1.24, 3.05, .012), 'junta', 0)
yc = 1.645; emblema(_cima(0, yc) + .005, 1, .034, yc, K.rot(0, 0, 180) @ K.rot(-62))
def letra(t, x, z, h, s=0, inc=-10):      # letras escuras com aro claro, como nas fotografias
    K.texto(t, (x, _tras(abs(x), z) - .0035, z), h, 'letras', K.rot(inc), .004); K.texto(t, (x, _tras(abs(x), z) - .0015, z), h * 1.10, 'cromado', K.rot(inc), .002)
letra('CORSA', -.440, .816, .030, inc=-14); letra('1.2 i', -.412, .772, .030, inc=-6); letra('OPEL', .455, .816, .028, inc=-14)
# riscas vermelhas dos para-choques, dentro do vinco
def fio(P, r, m): K.tubo(P, r, m, 6)
def volta(z, s, y1, d):      # contorno do para-choques a altura z, de uma cava da roda a outra, passando pelos cantos
    L = [(_lado(s * y, z) + d, s * y, z) for y in [y1 + i * (1.50 - y1) / 5 for i in range(6)]]
    for i in range(1, 15):
        t = math.radians(i * 90 / 14); a, c = 0.0, .8
        for _ in range(30):
            m = (a + c) / 2; p = (.45 + m * math.cos(t), s * (1.50 + m * math.sin(t)))
            if F(np.array([p[0]]), np.array([p[1]]), np.array([z]))[0] < 0: a = m
            else: c = m
        L.append((.45 + (a + d) * math.cos(t), s * (1.50 + (a + d) * math.sin(t)), z))
    L += [(x, _acha(x, z, s) + s * d, z) for x in (.36, .27, .18, .09, 0)]; return L + [(-x, y, w) for x, y, w in L[-2::-1]]
fio(volta(.462, 1, EIXO + RP + .010, .010), .0045, 'risca'); fio(volta(.492, -1, EIXO + RP + .010, .010), .0045, 'risca')
for s in (-1, 1):
    # risca fina nos frisos das portas e borracha com fio cromado por baixo das janelas
    for ya, yb in ((-EIXO + RP + .014, L_(549, 1)[0] - .010), (L_(549, 1)[0] + .010, .704), (.726, EIXO - RP - .016)): fio([(s * (_lado(y, .432) + .0095), y, .432) for y in [ya + (yb - ya) * i / 6 for i in range(7)]], .0026, 'risca')
    fio([(s * (_lado(y, .846) + .003), y, .846) for y in [-1.30 + i * .1 for i in range(9)]], .0045, 'junta'); fio([(s * (_lado(y, .846 + .006 * (y + .4)) + .003), y, .846 + .006 * (y + .4)) for y in [-.388 + i * .1 for i in range(11)]], .0045, 'junta')
    # palas atras das rodas, esguichos do capo e dobradicas das portas
    K.caixa((s * .655, -EIXO - RP - .012, .225), (.165, .010, .150), 'plastico', .003, K.rot(-6)); K.caixa((s * .655, EIXO - RP - .010, .215), (.160, .008, .110), 'plastico', .003, K.rot(6))
    K.caixa((s * .20, .905, _cima(.20, .905) + .004), (.022, .016, .010), 'plastico', .003); K.torno((s * .20, .900, _cima(.20, .905) + .008), [(-.004, .0005), (-.004, .003), (.004, .004)], 'cromado', None, 10)
    # braco das escovas, com a porca
    K.torno((s * .12 - .10, .800, _cima(abs(s * .12 - .10), .800) + .004), [(-.006, .015), (.010, .013), (.014, .0005)], 'plastico', K.rot(90), 14)
K.texto('swing', (_lado(.640, .555) + .002, .640, .555), .030, 'letras', K.rot(0, 0, 90), .003, .25); K.texto('swing', (-_lado(.640, .555) - .002, .640, .555), .030, 'letras', K.rot(0, 0, -90), .003, .25)
for i in range(11): x = -.40 + i * .08; K.caixa((x, .812, _cima(abs(x), .812) + .001), (.055, .010, .004), 'junta', .001)      # respiradouro na base do para-brisas
# gancho de reboque atras, tampa do nevoeiro a frente, luzes da matricula
K.caixa((.50, _tras(.50, .345) - .010, .345), (.085, .012, .042), 'junta', .006); K.torno((.50, _tras(.50, .345) - .018, .342), [(-.003, .014), (-.003, .009), (.004, .009), (.004, .014)], 'plastico', None, 18, frente=False)
K.caixa((-.43, _acha(.43, .355, 1) + .008, .355), (.095, .010, .052), 'junta', .006); K.caixa((-.43, _acha(.43, .355, 1) + .012, .355), (.078, .008, .038), 'para_choques', .005)
for x in (-.13, .13): K.caixa((x, _tras(abs(x), .760) - .014, .757), (.050, .020, .008), 'luz_presenca_mat' if 0 else 'cromado', .002)
# escape, panela e eixo de tras, para quem olha por baixo
K.torno((-.20, -1.42, .215), [(-.20, .0005), (-.19, .058), (.19, .058), (.20, .0005)], 'interior_aluminio', K.rot(0, 0, 90), 20, (1, .75), frente=False); K.tubo([(-.10, .75, .19), (-.10, -.9, .20), (-.12, -1.38, .215)], .020, 'interior_aluminio', 8); K.tubo([(-.60, -EIXO, .255), (.60, -EIXO, .255)], .030, 'plastico', 10)
K.ponteira(-.40, -1.80, .205, .021, .24, 'plastico')
b.free(); g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.405, 1, 0], [.665, -1, -4]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-28 + i * 236 / 24) for i in range(25)]; A = [(s * .76, e + (RP + .004) * math.cos(t), .279 + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .47, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.78, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .47, e, .29)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .69, e, .29))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
# ---- roda 165/70 R13 com tampao de plastico de doze furos; a face de fora fica em +X
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .170      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.066, J), (-.080, J + .030), (-.082, r * .86), (-.076, r * .96), (-.062, r), (.062, r), (.076, r * .96), (.082, r * .86), (.080, J + .030), (.066, J)], 'pneu', R, 64, frente=False)
for q in (-.044, -.015, .015, .044): K.torno((q, 0, 0), [(-.0035, r + .0006), (.0035, r + .0006)], 'pneu_sulco', R, 64, frente=False)
K.torno((0, 0, 0), [(.068, J + .002), (.062, J - .006), (.050, J - .012), (-.066, J - .016)], 'jante_escura', R, 56, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
# tampao com doze furos verdadeiros: a chapa e recortada em 2D e depois ganha a curva do perfil
from shapely.geometry import Point, MultiPoint; from shapely.ops import triangulate; from shapely import affinity
H = curva([(0, .0835), (.030, .0832), (.040, .0800), (.055, .0770), (.075, .0772), (.100, .0800), (.125, .0800), (.146, .0765), (.158, .0715), (J - .002, .0705)])
def alt(y, z): return float(H(math.hypot(y, z)))
FUROS = [affinity.rotate(affinity.scale(Point(.121, 0).buffer(1, 10), .0165, .0125), 0) for _ in range(1)]; FUROS = [affinity.rotate(FUROS[0], 30 * i, origin=(0, 0)) for i in range(12)]; S = Point(0, 0).buffer(J - .002, 24)
for q in FUROS: S = S.difference(q)
P = [q for r_ in [S.exterior, *S.interiors] for q in r_.segmentize(.008).coords[:-1]] + [(q * math.cos(a), q * math.sin(a)) for q, n in ((.0, 1), (.018, 10), (.030, 16), (.040, 20), (.055, 26), (.072, 32), (.090, 40), (.104, 48), (.140, 60), (.150, 60), (.158, 60)) for a in [2 * math.pi * k / n for k in range(n)] if S.buffer(-.002).contains(Point(q * math.cos(a), q * math.sin(a)))]
v, f = [], []; ix = {}
for T in triangulate(MultiPoint(P)):
    if not S.contains(T.representative_point()): continue
    t_ = []
    for a, c in list(T.exterior.coords)[:3]:
        k = (round(a, 6), round(c, 6))
        if k not in ix: ix[k] = len(v); v.append((alt(a, c), a, c))
        t_.append(ix[k])
    a, c, d = [Vector(v[i]) for i in t_]; f.append(t_ if (c - a).cross(d - a).x > 0 else t_[::-1])
K.malha('tampao', v, f, 'jante', True)
for q in FUROS:      # espessura da chapa em cada furo, virada para dentro do furo
    C = list(q.exterior.coords)[:-1]; n = len(C); m = q.centroid; v = [(alt(a, c), a, c) for a, c in C] + [(alt(a, c) - .014, m.x + (a - m.x) * .9, m.y + (c - m.y) * .9) for a, c in C]; K.malha('furo', v, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], 'jante', True); o = K.NOVOS[-1]
    if sum(p.normal.dot(Vector((0, m.x - p.center.y, m.y - p.center.z))) * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
K.torno((0, 0, 0), [(.040, .155), (.046, .130), (.050, .090), (.058, .070), (.058, .0005)], 'jante_escura', R, 40, frente=False); para_fora()      # jante de chapa, que se ve pelos furos
K.torno((0, 0, 0), [(.066, J + .006), (.075, J + .004), (.0765, J), (.0745, J - .006), (.0695, J - .008)], 'jante', R, 64, frente=False); para_fora()
for i in range(24): a = math.radians(15 * i + 7.5); K.caixa((.0735, (J - .0065) * math.cos(a), (J - .0065) * math.sin(a)), (.004, .005, .012), 'jante_escura', 0, Matrix.Rotation(a, 4, 'X'))      # entalhes na beira
K.torno((.0835, 0, 0), [(.0012, .026), (.0012, .0225), (-.001, .0225)], 'cromado', R, 32, frente=False); para_fora(); K.malha('raio', [(.0855, a, c) for a, c in ((-.026, .003), (.003, .006), (.0005, .0005), (.026, -.003), (-.003, -.006), (-.0005, -.0005))], [(0, 5, 2, 1), (5, 4, 3, 2)], 'cromado'); para_fora()
K.tubo([(.066, .1665 * math.cos(1), .1665 * math.sin(1)), (.080, .160 * math.cos(1), .160 * math.sin(1))], .0032, 'junta', 6)      # valvula
for q in (.205, .212, .246): K.torno((0, 0, 0), [(.0822 if q < .24 else .0812, q - .0012), (.0834 if q < .24 else .0826, q), (.0822 if q < .24 else .0812, q + .0012)], 'pneu', R, 64, frente=False); para_fora()      # frisos do flanco
for i in range(56):      # rasgos transversais do piso
    a = 2 * math.pi * i / 56
    for q, e in ((-.057, .7), (.057, -.7), (0, .3)): K.caixa((q, (r + .0002) * math.cos(a), (r + .0002) * math.sin(a)), (.024, .0016, .0032), 'pneu_sulco', 0, Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(e * .5, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .112, 'preto'); inn = vazio('interior'); interiores.fazer('corsaa', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
