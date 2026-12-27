#!/usr/bin/env python3
"""Modela de raiz um Renault Clio II fase 2 de 3 portas (carrocaria, jantes, luzes) e exporta-o no formato do jogo.
Uso: build_clio.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy e scikit-image)
A carrocaria e uma superficie implicita: um corpo limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas. As janelas, luzes, portas e frisos sao recortes
dessa superficie, desenhados em vista de lado (y, z), de frente ou de tras (x, z). Medidas tiradas da ficha publica (3,773 x 1,639 x 1,417 m; 2,472 m entre eixos) e de fotografias de referencia.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU = 1.236, .327, .2915
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-1.95, 1.02), (-1.60, 1.20), (-1.46, 1.275), (-1.385, 1.305), (-1.23, 1.338), (-1.03, 1.369), (-.758, 1.399), (-.366, 1.415), (-.09, 1.412), (.105, 1.394), (.262, 1.360), (.418, 1.296), (.614, 1.178), (.81, 1.055), (.945, .972), (1.006, .950), (1.20, .925), (1.398, .892), (1.594, .842), (1.73, .790), (1.83, .735), (1.95, .64)])
FRENTE = curva([(.05, 1.80), (.15, 1.875), (.22, 1.895), (.33, 1.900), (.44, 1.922), (.535, 1.925), (.565, 1.898), (.62, 1.880), (.70, 1.845), (.76, 1.80), (.85, 1.72), (1.0, 1.55), (1.45, 1.1)])
TRAS = curva([(.05, 1.60), (.20, 1.74), (.26, 1.800), (.42, 1.842), (.56, 1.846), (.592, 1.800), (.68, 1.782), (.78, 1.745), (.884, 1.675), (.98, 1.625), (1.12, 1.545), (1.225, 1.468), (1.30, 1.40), (1.45, 1.25)])
LARGO = curva([(.05, .72), (.17, .770), (.24, .795), (.36, .806), (.50, .810), (.64, .806), (.76, .794), (.86, .770), (.92, .748), (1.05, .694), (1.20, .628), (1.32, .567), (1.45, .49)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .82
    cava = sum(.016 * np.exp(-((np.hypot(y - s * EIXO, z - .29) - RP - .02) / .075) ** 2) for s in (-1, 1)) * (z < .95)
    aperto = .055 * np.clip((y - .75) / 1.1, 0, 1) ** 1.6 + .035 * np.clip((-y - .9) / .9, 0, 1) ** 1.6
    lado = a - LARGO(z) - cava + aperto
    frente = y - FRENTE(z) + .055 * u ** 2 + .50 * u ** 6
    tras = -y - TRAS(z) + .045 * u ** 2 + .30 * u ** 7
    vidro = np.clip((y - .15) / .5, 0, 1) * .15 * (a / .7) ** 2
    capo = np.clip((y - .85) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.030 + .035 * capo) * (a / .6) ** 2.4
    topo = topo - .010 * capo * np.exp(-((a - .16 - .10 * np.clip((1.9 - y), 0, 1)) / .06) ** 2)      # vincos do capo que nascem na grelha
    topo = topo * np.where((y > .15) & (y < 1.0), .86, 1.0)
    return smax([smax([lado, topo], .075), smax([frente, tras, .165 - z], .03)], .05)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.026):
    X = np.arange(-d, .90, d); Y = np.arange(-1.93, 2.0, d); Z = np.arange(.12, 1.48, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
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
def recorte(vista, P, nome, so=None, filtro=None):
    """Corta a superficie pelo contorno P e marca o que fica la dentro."""
    (i, j), e, s = VISTA[vista]; P = [tuple(map(float, p)) for p in P]
    if nome not in NOMES: NOMES.append(nome)
    lim = .12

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
S = lambda px, py: (.046 + (px - 505) / 274, .70 + (202 - py) / 274); L_ = lambda px, py: ((px - 492) / 280, (398 - py) / 280)      # fotografia de perfil para metros (vidros e chapa)
# ---- vista de lado
frente_ = lambda c: c.y > 1.0
recorte('lado', [(y * 1.0, z) for y, z in [(EIXO + RP * math.cos(a), .285 + RP * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]]], 'cava'); recorte('lado', [(-EIXO + RP * math.cos(a), .285 + RP * math.sin(a)) for a in [i * math.pi / 20 for i in range(40)]], 'cava')
JP = [S(*p) for p in ((399, 60), (401, 45), (412, 38), (440, 36), (480, 36), (520, 40), (552, 49), (585, 65), (620, 88), (650, 111), (675, 136), (694, 158), (650, 158), (560, 155), (480, 151), (420, 148), (407, 143), (402, 130), (399, 100))]
VP = [S(*p) for p in ((407, 60), (409, 51), (418, 45), (440, 43), (480, 43), (518, 47), (549, 56), (581, 72), (615, 94), (640, 114), (648, 151), (560, 148), (480, 144), (424, 141), (413, 137), (409, 128), (407, 100))]
JT = [S(*p) for p in ((364, 40), (300, 43), (240, 49), (185, 58), (163, 64), (155, 74), (151, 95), (150, 115), (154, 130), (165, 139), (200, 145), (260, 148), (330, 150), (367, 151))]
recorte('lado', JP, 'preto_brilhante'); recorte('lado', VP, 'vidro', ('preto_brilhante',)); recorte('lado', JT, 'vidro'); linha('lado', JT + JT[:1], .008, 'preto_brilhante', ('pintura', 'vidro'))
porta = [L_(*p) for p in ((365, 22), (363, 90), (368, 160), (376, 225), (388, 280), (400, 306), (415, 316), (440, 318), (560, 318), (694, 317), (715, 309), (728, 290), (735, 250), (738, 200), (734, 165), (722, 142))]; linha('lado', porta, .0055)
friso = lambda a, c, z0, z1: [(a, z0 + .012), (a + .012, z0), (c - .03, z0), (c, z0 + .02), (c, z1 - .02), (c - .03, z1), (a + .012, z1), (a, z1 - .012)]
recorte('lado', friso(-.845, -.402, .455, .522), 'friso'); recorte('lado', friso(-.386, .782, .455, .522), 'friso')
recorte('lado', [(.948 + .034 * math.cos(a), .688 + .015 * math.sin(a)) for a in [i * math.pi / 8 for i in range(16)]], 'luz_pisca_dir')
tamp = [(-1.385 + .078 * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)), .775 + .070 * math.copysign(abs(math.sin(a)) ** .55, math.sin(a))) for a in [i * math.pi / 12 for i in range(25)]]; linha('lado', tamp, .004)
linha('lado', [(1.236 + RP - .02, .545), (1.60, .560), (1.72, .566)], .005); linha('lado', [(-1.236 - RP + .02, .555), (-1.62, .580), (-1.80, .586)], .005)
# ---- frente
FN = lambda c: c.y > 1.15
FAROL = suave([(.305, .590), (.42, .586), (.55, .592), (.66, .606), (.725, .640), (.735, .70), (.715, .765), (.675, .800), (.60, .790), (.50, .745), (.40, .680), (.325, .625)], 3)
recorte('frente', FAROL, 'farol_', filtro=lambda c: c.y > 1.47); GR = [(.075, .690), (.10, .592), (.295, .590), (.315, .625), (.36, .664), (.36, .690), (.28, .700), (.17, .704)]; recorte('frente', GR, 'grelha', ('pintura',), FN)
recorte('frente', [(-.01, .448), (.60, .448), (.86, .462), (.86, .545), (.60, .545), (-.01, .540)], 'para_choques', ('pintura', 'junta'), lambda c: c.y > 1.50)
recorte('frente', [(-.01, .315), (.42, .315), (.47, .335), (.46, .378), (-.01, .378)], 'grelha_baixa', filtro=FN); recorte('frente', [(-.01, .225), (.40, .225), (.45, .245), (.45, .282), (-.01, .282)], 'grelha_baixa', filtro=FN)
recorte('frente', [(.605 + .050 * math.cos(a), .325 + .047 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]], 'nevoeiro', filtro=FN); recorte('frente', [(-.01, .10), (.9, .10), (.9, .195), (-.01, .195)], 'plastico', ('pintura',), FN)
linha('frente', [(.075, .585), (.60, .572), (.80, .568)], .005, filtro=FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .6
PB = [(-.01, .905), (.20, .895), (.40, .862), (.56, .806), (.640, .755), (.615, .60), (.565, .36), (.535, .245), (.40, .285), (.20, .315), (-.01, .325)]; VB = [(-.01, .872), (.20, .862), (.40, .828), (.55, .772), (.612, .728), (.588, .60), (.540, .375), (.512, .275), (.40, .312), (.20, .342), (-.01, .352)]
recorte('cima', [(-.01, 1.015), (.22, 1.005), (.44, .965), (.60, .895), (.70, .80), (.64, .745), (.56, .796), (.40, .852), (.20, .885), (-.01, .895)], 'plastico', ('pintura',), CP)
recorte('cima', PB, 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', VB, 'vidro', ('preto_brilhante',), CP); linha('cima', [(.700, .84), (.715, 1.05), (.708, 1.25), (.690, 1.45), (.665, 1.60)], .0055, filtro=CP)
# ---- traseira
TR = lambda c: c.y < -1.0; OC = suave([(-.45, 1.255), (0, 1.268), (.45, 1.255), (.535, 1.225), (.575, 1.12), (.625, .97), (.640, .905), (.60, .885), (.40, .866), (0, .858), (-.40, .866)], 3); OC = [(x, z) for x, z in OC if x > -.02]; OC = sorted([p for p in OC if p[1] > 1.06 and p[0] < .54], key=lambda p: p[0]) + [p for p in OC if not (p[1] > 1.06 and p[0] < .54)]
OC = [(-.01, 1.268), (.25, 1.265), (.45, 1.252), (.520, 1.230), (.548, 1.19), (.575, 1.11), (.610, 1.0), (.632, .925), (.628, .895), (.60, .882), (.42, .866), (.20, .859), (-.01, .857)]; ov = [(-.01, 1.240), (.25, 1.237), (.44, 1.226), (.495, 1.205), (.520, 1.17), (.548, 1.09), (.582, .985), (.600, .925), (.590, .908), (.42, .892), (.20, .886), (-.01, .884)]
recorte('tras', OC, 'preto_brilhante', filtro=TR); recorte('tras', ov, 'vidro', ('preto_brilhante',), TR)
FT = [(.520, .590), (.60, .592), (.76, .600), (.80, .64), (.80, .74), (.77, .83), (.735, .885), (.700, .893), (.668, .845), (.625, .765), (.575, .680), (.535, .615)]; recorte('tras', FT, 'luz_presenca', filtro=lambda c: c.y < -1.45)
recorte('tras', [(.665 + .062 * math.cos(a), .700 + .058 * math.sin(a)) for a in [i * math.pi / 14 for i in range(28)]], 'luz_marcha_atras', ('luz_presenca',), TR); recorte('tras', [(.50, .775), (.85, .79), (.85, .91), (.50, .91)], 'luz_travao', ('luz_presenca',), TR); recorte('tras', [(.55, .60), (.78, .60), (.78, .690), (.55, .690)], 'luz_pisca_dir', ('luz_marcha_atras',), TR)
linha('tras', [(.655, .89), (.612, .79), (.56, .695), (.515, .610), (.49, .592), (.25, .586), (-.01, .585)], .006, filtro=TR)
recorte('tras', [(-.01, .425), (.60, .425), (.90, .440), (.90, .565), (.60, .565), (-.01, .560)], 'para_choques', ('pintura', 'junta'), lambda c: c.y < -1.52); recorte('tras', [(-.01, .10), (.9, .10), (.9, .205), (-.01, .205)], 'plastico', ('pintura',), TR)
recorte('cima', [(-.01, -1.335), (.35, -1.325), (.52, -1.295), (.53, -1.50), (-.01, -1.52)], 'plastico', ('pintura',), lambda c: c.z > 1.24)
for f in b.faces:      # fundo do carro
    if f.normal.z < -.9 and f.calc_center_median().z < .2: f[CAMADA] = NOMES.index('cava')      # trocado por uma chapa lisa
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
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in v], [], f); me.update(); me.shade_smooth()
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
K.COR.update(pintura=((.012, .012, .014), .6, .34), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.018, .018, .019), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.42, .008, .008), 0, .1), luz_travao=((.42, .008, .008), 0, .1), luz_pisca_esq=((.75, .22, .01), 0, .15), luz_pisca_dir=((.75, .22, .01), 0, .15), luz_marcha_atras=((.75, .75, .75), 0, .12), jante=((.52, .53, .55), .7, .32), pneu=((.014, .014, .014), 0, .85), farol_fundo=((.05, .05, .053), .4, .3))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .14)
for n in ('pintura', 'vidro', 'preto_brilhante', 'plastico', 'luz_presenca', 'luz_travao', 'luz_marcha_atras'): v, f, nn = zona(n); obj(n, v, f, n, nn)
relevo('junta', -.005, 'junta'); relevo('friso', .011, 'plastico'); relevo('para_choques', .006, 'plastico'); relevo('grelha_baixa', -.05, 'junta', 'plastico'); relevo('grelha', -.035, 'junta', 'plastico')
relevo('farol_', -.045, 'farol_fundo', 'farol_fundo'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn); relevo('nevoeiro', -.03, 'junta', 'plastico')
v, f, nn = zona('luz_pisca_dir', .002)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
sup = lambda x, z, s=1: max((y for y in [_acha(x, z, s)]), default=0)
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
R180 = K.rot(0, 0, 180)
for s in (-1, 1):      # interior dos farois: minimos, maximos e pisca em cima; grelha em rede; farol de nevoeiro
    for x, z, r, m in ((.450, .645, .050, 'luz_medios'), (.592, .675, .064, 'luz_medios')):
        y = _acha(x, z, 1) - .012; R = K.rot(-6, 0, -s * (10 + 45 * max(0, x - .45))); K.torno((s * x, y, z), [(-.050, .012), (-.045, r * .5), (-.028, r * .82), (0, r)], m, R @ Matrix.Diagonal((1, 1, 1, 1)), 32, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(0, r), (.004, r * 1.04), (0, r * 1.09)], 'cromado', R, 32, frente=False); K.torno((s * x, y - .03, z), [(.018, .0005), (.016, .011), (0, .014)], 'cromado', R, 16, frente=False)
    y = _acha(.668, .752, 1) - .020; K.caixa((s * .655, y - .006, .752), (.085, .012, .030), 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', .010, K.rot(-20, -s * 22, -s * 32))
    for i in range(6): x = .125 + i * .038; y = _acha(x, .645, 1) - .022; z1 = .70 if x < .28 else .67; K.caixa((s * x, y, (.59 + z1) / 2), (.006, .018, z1 - .59), 'plastico', .002)
    for i in range(3):
        z = .615 + i * .027; X = [.09 + j * .035 for j in range(8)]; K.tubo([(s * x, _acha(x, z, 1) - .020, z) for x in X if x < (.30 if z < .63 else .345)], .0042, 'plastico', 6)
    y = _acha(.605, .325, 1) - .018; K.torno((s * .605, y, .325), [(-.004, .0005), (-.004, .034), (.004, .037), (.004, .042)], 'luz_dia_' if 0 else 'cromado', K.rot(0, 0, -s * 22), 28, frente=False)
    # espelho, puxador, escova e antena
    yy, zz = .565, .905; x0 = _lado(yy, zz); K.loft([[(s * (x + r * dx), max(.508, y + r * dy), z + r * dz * .85) for dx, dy, dz in [(0, math.cos(a), math.sin(a)) for a in [i * math.pi / 6 for i in range(12)]]] for x, y, z, r in ((x0 - .01, .60, .868, .030), (x0 + .035, .592, .878, .028), (x0 + .050, .580, .905, .066), (x0 + .09, .575, .920, .088), (x0 + .160, .565, .920, .082), (x0 + .196, .555, .915, .045))], 'plastico', 2, True)
    K.torno((s * (x0 + .118), .504, .920), [(0, .045), (.002, .0005)], 'espelho', Matrix.Diagonal((1.2, 1, .92, 1)), 28, frente=True)
    x0 = _lado(-.24, .725); K.caixa((s * (x0 + .001), -.24, .725), (.012, .165, .060), 'junta', .005); K.loft([[(s * (x0 + .006 + d * .7), y, .737 + h) for d, h in ((0, -.010), (.016, -.012), (.022, 0), (.014, .012), (0, .010))] for y, d in ((-.325, 0), (-.300, .0), (-.24, .0), (-.18, .0), (-.155, 0))], 'plastico', 1, True)
    x = _lado(-1.0, .6)
for x0, y0, x1, y1 in ((-.50, .87, .02, .855), (.05, .885, .54, .80)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y + .02 * math.sin(math.pi * i / 8), _cima(x, y + .02 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = -1.20; K.tubo([(0, y, _cima(0, y)), (0, y - .02, _cima(0, y) + .035), (0, y - .25, _cima(0, y) + .30)], .0028, 'junta', 6); K.torno((0, y, _cima(0, y) + .008), [(-.016, .022), (.010, .016), (.022, .0005)], 'plastico', K.rot(90), 16)
ya = _acha(0, .93, -1); K.tubo([(0, _acha(0, .885, -1) - .014, .885), (.16, _acha(.16, .895, -1) - .014, .897), (.34, _acha(.34, .905, -1) - .012, .910)], .007, 'junta', 6); K.torno((0, _acha(0, .88, -1) - .010, .878), [(-.022, .0005), (-.020, .020), (.012, .026)], 'plastico', None, 20)
K.caixa((0, _acha(0, 1.262, -1) - .004, 1.282), (.24, .02, .020), 'luz_travao', .004, K.rot(-30))
def losango(z, s, h=.075):      # emblema em losango sobre base pintada
    y = _acha(0, z, s) + s * .010; f = lambda k: [(x * k, zz * k) for x, zz in ((0, h * .72), (h * .52, 0), (0, -h * .72), (-h * .52, 0))]; A, B = f(1), f(.55); v = [(x, y, z + q) for x, q in A] + [(x, y + s * .010, z + q) for x, q in f(.78)] + [(x, y, z + q) for x, q in B]; K.malha('losango', v, [(i + 4 * r, (i + 1) % 4 + 4 * r, (i + 1) % 4 + 4 * r + 4, i + 4 * r + 4) for r in range(2) for i in range(4)], 'cromado', T=None)
    if sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) * s < 0: K.NOVOS[-1].data.flip_normals()
K.caixa((0, .04, .172), (1.30, 3.30, .012), 'junta', 0); losango(.668, 1); losango(.812, -1); K.texto('Clio', (.42, _acha(.42, .655, -1) - .003, .655), .040, 'cromado', K.rot(-12, 0, 6), .005, .25)
K.ponteira(.42, -1.70, .215, .024, .16)
b.free(); g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.COR['autocolante'] = ((.86, .86, .85), 0, .45); K.autocolante(-.400, .702, .160, ext); K.matriculas([[.655 - .15, 1, 0], [.715, -1, -10]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-28 + i * 236 / 24) for i in range(25)]; A = [(s * .815, e + (RP + .004) * math.cos(t), .285 + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .52, y, z) for _, y, z in A]; f = [(i, i + 1, i + 26, i + 25) for i in range(24)]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.81, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .52, e, .30)], [], f + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .75, e, .30))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
# ---- roda 175/65 R14 com tampao de seis braços; a face de fora fica em +X
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.086, .182), (-.088, r * .80), (-.082, r * .95), (-.066, r), (.066, r), (.082, r * .95), (.088, r * .80), (.086, .182)], 'pneu', R, 56, frente=False)
for q in (-.045, -.015, .015, .045): K.torno((q, 0, 0), [(-.0035, r + .0006), (.0035, r + .0006)], 'junta', R, 56, frente=False)
K.torno((0, 0, 0), [(.086, .184), (.080, .172), (.055, .168), (.030, .160)], 'jante', R, 48, frente=False); K.NOVOS[-1].data.flip_normals() if 0 else None; K.torno((.064, 0, 0), [(0, .168), (.001, .0005)], 'junta', R, 36, frente=False)
if sum(p.normal.x * p.area for p in K.NOVOS[-1].data.polygons) < 0: K.NOVOS[-1].data.flip_normals()
K.torno((0, 0, 0), [(.088, .186), (.092, .176), (.082, .158), (.076, .150)], 'jante', R, 48, frente=False); K.torno((0, 0, 0), [(.074, .060), (.080, .046), (.084, .034), (.086, .0005)], 'jante', R, 32, frente=False)
for o in K.NOVOS[-2:]:
    if sum(p.normal.x * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
for i in range(6):
    a = i * math.pi / 3 + .3; d = Vector((0, math.cos(a), math.sin(a))); n = Vector((0, -d.z, d.y)); K.loft([[d * t + n * l * u + Vector((h + e, 0, 0)) for u, e in ((-1, -.020), (-.86, -.002), (-.2, .004), (.2, .004), (.86, -.002), (1, -.020))] for t, l, h in ((.040, .020, .082), (.080, .034, .084), (.125, .052, .083), (.160, .064, .080))], 'jante', 1)
    if K.NOVOS[-1].data.polygons and sum(p.normal.x * p.area for p in K.NOVOS[-1].data.polygons) < 0: K.NOVOS[-1].data.flip_normals()
K.caixa((.088, 0, 0), (.004, .020, .028), 'cromado', .002, K.rot(45) if 0 else None); K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .119); inn = vazio('interior'); interiores.fazer('clio', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
