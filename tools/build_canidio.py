#!/usr/bin/env python3
"""Modela de raiz o Honda Civic Canidio: um Civic de 3 portas de 1996 a 1998 (carrocaria, rodas, luzes) com uma pintura fixa branca, laranja e verde, e exporta-o no formato do jogo.
Uso: build_canidio.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy, scikit-image e shapely)
Mesmo metodo do build_corsaa.py: um corpo implicito limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas, onde as janelas, luzes, portas e entradas de ar
sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y). Medidas da ficha publica (4,190 x 1,695 x 1,375 m; 2,620 m entre eixos) e proporcoes tiradas a olho de fotografias.
As cores da pintura sao materiais separados (pintura, pintura_laranja, pintura_verde, pintura_verde2), recortados na chapa: as faixas ficam nitidas e nao gastam textura.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU = 1.310, .338, .289
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-2.20, .72), (-2.06, .86), (-1.98, .925), (-1.90, .974), (-1.70, 1.098), (-1.52, 1.213), (-1.44, 1.262), (-1.37, 1.292), (-1.25, 1.317), (-1.0, 1.347), (-.60, 1.371), (-.35, 1.375), (-.12, 1.366), (.02, 1.348), (.10, 1.326), (.18, 1.292), (.30, 1.232), (.50, 1.129), (.70, 1.026), (.86, .948), (.91, .932), (.97, .926), (1.15, .908), (1.40, .872), (1.62, .826), (1.80, .776), (1.92, .730), (2.02, .670), (2.12, .55)])
FRENTE = curva([(.05, 1.80), (.15, 1.93), (.20, 2.03), (.26, 2.068), (.36, 2.084), (.50, 2.092), (.56, 2.084), (.605, 2.062), (.65, 2.038), (.70, 1.99), (.76, 1.88), (.84, 1.65), (.95, 1.2), (1.45, .3)])
TRAS = curva([(.05, 1.70), (.16, 1.90), (.22, 2.02), (.27, 2.062), (.36, 2.088), (.50, 2.094), (.575, 2.082), (.615, 2.052), (.65, 2.030), (.80, 2.022), (.90, 1.998), (.96, 1.96), (1.10, 1.86), (1.45, 1.70)])
LARGO = curva([(.05, .72), (.16, .790), (.22, .812), (.34, .828), (.50, .838), (.64, .840), (.76, .830), (.86, .812), (.93, .790), (1.02, .752), (1.15, .700), (1.28, .645), (1.42, .580)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .84; q = np.abs(y)
    bojo = .012 * np.exp(-(np.abs(q - EIXO) / .46) ** 4) / (1 + np.exp(-np.clip((.70 - z) / .03, -40, 40)))      # guarda-lamas ligeiramente salientes
    aperto = .105 * np.clip((y - 1.0) / 1.1, 0, 1) ** 1.8 + (.045 + .085 * np.clip((z - .80) / .45, 0, 1)) * np.clip((-y - .55) / 1.45, 0, 1) ** 1.7
    lado = a - LARGO(z) - bojo + aperto
    frente = y - FRENTE(z) + .075 * u ** 2 + .13 * u ** 7
    tras = -y - TRAS(z) + .050 * u ** 2 + .10 * u ** 8
    vidro = np.clip((y - .0) / .55, 0, 1) * .13 * (a / .68) ** 2 - np.clip((-y - 1.2) / .3, 0, 1) * .05 * (a / .6) ** 2
    capo = np.clip((y - .88) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .4)) + (.022 + .022 * capo) * (a / .62) ** 2.6
    topo = topo - .007 * capo * np.exp(-((a - .50 - .06 * np.clip(1.9 - y, 0, 1)) / .040) ** 2)      # vincos do capo
    topo = topo * np.where((y > .12) & (y < .84), .87, 1.0)
    return smax([smax([lado, topo], .085), smax([frente, tras, .160 - z], .04)], .055)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.0235):
    X = np.arange(-d, .96, d); Y = np.arange(-2.25, 2.25, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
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
def linha(vista, P, larg=.005, nome='junta', so=('pintura',), filtro=None, lim=.12):
    """Frincha de largura constante ao longo de uma linha aberta (ou fechada, repetindo o primeiro ponto)."""
    Q = [np.array(p, float) for p in P]; fecha = np.allclose(Q[0], Q[-1]); A, B = [], []
    for i, p in enumerate(Q):
        t0 = Q[i] - Q[i - 1] if i else (Q[0] - Q[-2] if fecha else Q[1] - Q[0]); t1 = Q[i + 1] - Q[i] if i < len(Q) - 1 else (Q[1] - Q[0] if fecha else t0); t0 = t0 / np.linalg.norm(t0); t1 = t1 / np.linalg.norm(t1); m = t0 + t1; m = m / np.linalg.norm(m); n = np.array([-m[1], m[0]]) * larg / 2 / max(.5, m.dot(t0)); A.append(p + n); B.append(p - n)
    recorte(vista, A + B[::-1], nome, so, filtro, lim)
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
LAR, VRD = 'pintura_laranja', 'pintura_verde'; TINTA = ('pintura', LAR, VRD, VRD + '2')
# ---- vista de lado
for e in (EIXO, -EIXO): recorte('lado', circulo(e, PNEU, RP), 'cava')
VID = lambda c: c.z > .82
VP = [(-.458, .926), (-.515, 1.05), (-.625, 1.268), (-.40, 1.281), (-.18, 1.268), (.02, 1.215), (.22, 1.112), (.42, 1.000), (.540, .928), (.548, .908), (.52, .899), (.10, .908)]
VT = [(-.515, .930), (-.58, 1.06), (-.690, 1.262), (-.95, 1.250), (-1.10, 1.222), (-1.20, 1.165), (-1.275, 1.085), (-1.300, 1.015), (-1.275, .974), (-1.20, .957), (-.9, .941)]
def menor(P, d):      # contorno mais pequeno, para dentro d metros
    from shapely.geometry import Polygon as PG
    return list(PG(P).buffer(-d, join_style=1, quad_segs=4).exterior.coords)[:-1]
def arred(P, r):
    from shapely.geometry import Polygon as PG
    return list(PG(P).buffer(-r, join_style=1).buffer(r, quad_segs=5).exterior.coords)[:-1]
VP, VT = arred(suave(VP[3:10], 3, False) + VP[10:] + VP[:3], .016), arred(suave(VT[2:10], 3, False) + VT[10:] + VT[:2], .02)
for P in (VP, VT): recorte('lado', P, 'plastico', filtro=VID); recorte('lado', menor(P, .017), 'vidro', ('plastico',))
PORTA = [(-.480, .935), (-.482, .70), (-.478, .42), (-.470, .300), (-.455, .276), (-.42, .268), (.30, .262), (.72, .262), (.775, .275), (.800, .32), (.832, .52), (.846, .72), (.835, .84), (.790, .895), (.70, .925), (.585, .932), (.44, 1.022), (.23, 1.138), (.03, 1.240), (-.17, 1.296), (-.40, 1.309), (-.640, 1.296), (-.480, .935)]
linha('lado', PORTA, .006)
recorte('lado', [(EIXO - RP - .004, .150), (EIXO - RP - .012, .228), (0, .222), (-EIXO + RP + .012, .222), (-EIXO + RP + .004, .150)], 'saia', ('pintura',)); recorte('lado', arred([(.965, .632), (1.040, .632), (1.040, .666), (.965, .666)], .008), 'luz_pisca_dir')
linha('lado', [(1.80, .606), (1.418, .606)], .006); linha('lado', [(-1.84, .643), (-1.60, .636), (-1.375, .620)], .006)
# ---- frente
FN = lambda c: c.y > 1.35
recorte('lado', [(1.77, .604), (1.725, .66), (1.655, .775), (2.2, .775), (2.2, .604)], 'canto', ('pintura',), lambda c: c.x > .33, .0)
recorte('frente', arred([(.375, .640), (.47, .612), (.62, .606), (1.0, .606), (1.0, .772), (.74, .772), (.60, .752), (.47, .722), (.385, .690)], .012), 'farol_', ('canto',), None, -1.0)
recorte('frente', [(.655, .55), (1.0, .55), (1.0, .80), (.685, .80)], 'pisca_', ('farol_',), None, -1.0)
recorte('frente', arred([(-.32, .632), (.300, .632), (.325, .650), (.318, .680), (.290, .690), (-.32, .690)], .010), 'grelha', ('pintura', 'canto'), FN)
linha('frente', [(-.01, .706), (.29, .706), (.345, .702), (.392, .696)], .006, filtro=FN, lim=.0); linha('frente', [(-.01, .612), (.30, .612), (.400, .626)], .006, filtro=FN, lim=.0)
recorte('frente', arred([(-.50, .272), (.455, .272), (.500, .300), (.505, .345), (.485, .362), (-.50, .362)], .02), 'grelha_baixa', ('pintura',), FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .80
recorte('cima', [(-.01, .985), (.25, .968), (.48, .918), (.62, .860), (.728, .780), (.700, .705), (.58, .790), (.42, .850), (.20, .890), (-.01, .900)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .912), (.20, .902), (.42, .862), (.58, .800), (.690, .722), (.655, .52), (.607, .30), (.570, .130), (.555, .070), (.44, .100), (.20, .122), (-.01, .127)], 'plastico_', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .884), (.20, .874), (.41, .835), (.56, .776), (.655, .706), (.627, .52), (.582, .32), (.546, .155), (.530, .104), (.42, .128), (.20, .148), (-.01, .152)], 'vidro', ('plastico_',), CP)
linha('cima', suave([(.752, .82), (.758, .95), (.752, 1.20), (.735, 1.45), (.700, 1.66), (.655, 1.78)], 4, False), .006, filtro=lambda c: c.z > .70)
# ---- traseira
TR = lambda c: c.y < -1.25
OC = arred([(-.60, .962), (.30, .964), (.53, .990), (.632, 1.030), (.628, 1.075), (.560, 1.225), (.535, 1.262), (.48, 1.276), (-.60, 1.282)], .02)
recorte('tras', OC, 'plastico', ('pintura',), TR, .02); recorte('tras', menor(OC, .034), 'vidro', ('plastico',), TR, .02)
FT = arred([(-1.775, .650), (-1.752, .72), (-1.752, .80), (-1.778, .90), (-1.822, .985), (-2.2, .985), (-2.2, .650)], .012); recorte('lado', FT, 'canto_t', ('pintura',), lambda c: c.x > .45, -1.0)
recorte('tras', arred([(.592, .650), (1.0, .650), (1.0, .990), (.650, .990), (.615, .945), (.597, .84)], .014), 'luz_travao', ('canto_t',), None, -1.0)
for z0, z1, n in ((.738, .818, 'luz_pisca_dir'),): recorte('tras', [(.50, z0), (1.0, z0), (1.0, z1), (.50, z1)], n, ('luz_travao',), None, -1.0)
recorte('tras', [(.50, .745), (.665, .745), (.665, .811), (.50, .811)], 'luz_marcha_atras', ('luz_pisca_dir',), None, -1.0); recorte('tras', [(.50, .818), (1.0, .818), (1.0, .864), (.50, .864)], 'luz_presenca', ('luz_travao',), None, -1.0)
linha('tras', [(-.01, 1.298), (.49, 1.292), (.556, 1.274), (.585, 1.235), (.655, 1.070), (.650, 1.000), (.600, .955), (.582, .84), (.577, .648)], .006, 'junta', ('pintura', 'canto_t'), TR); linha('tras', [(-.01, .640), (.45, .640), (.86, .640)], .008, 'junta', ('pintura', 'canto_t'), TR)
CH = arred([(-.30, .712), (.292, .712), (.312, .735), (.300, .858), (.275, .876), (-.30, .876)], .016); recorte('tras', CH, 'chapa_', ('pintura',), TR)
# ---- a pintura do Canidio: base branca, guarda-lamas e traseira cor de laranja, faixas verdes nas portas e no tejadilho
P1 = ('pintura', 'canto', 'canto_t')
B0, B1 = [(-.52, .15), (-1.19, .90), (-1.345, 1.115), (-1.40, 1.190)], [(.02, .15), (-.70, .93)]      # beira de tras e da frente da faixa larga
recorte('lado', B0 + [(-1.52, 1.225), (-2.3, 1.10), (-2.3, .10)], LAR, P1, None, -1.0)
recorte('lado', B0 + [(-1.30, 1.235), (-1.10, 1.245)] + B1[::-1], VRD, P1, lambda c: c.x > .5, .0); recorte('lado', [(.40, .15), (.235, .15), (-.52, .955), (-.36, .955)], VRD, P1, lambda c: c.x > .5, .0)
recorte('tras', [(-.01, .10), (.62, .10), (.46, .30), (.36, .640), (.452, .640), (.452, 1.30), (-.01, 1.30)], 'branco_', (LAR,), lambda c: c.y < -1.6, .0)
recorte('lado', suave([(.715, .935), (.755, .860), (.84, .785), (.95, .700), (1.05, .600), (1.16, .52)], 4, False) + [(1.45, .52), (1.45, .05), (2.3, .05), (2.3, 1.05), (.715, 1.05)], LAR, P1, lambda c: c.y > .56 and c.x > .36, -1.0)
recorte('cima', [(-.01, 2.3), (.40, 2.3), (.42, 1.95), (.50, 1.50), (.62, .98), (.72, .74), (.70, .50), (-.01, .50)], 'branco_', (LAR,), None, .02)
recorte('frente', [(-.01, .0), (.37, .0), (.40, .40), (.41, .80), (-.01, .80)], 'branco_', (LAR,), FN, -.2)
for x0, x1, m in ((-.01, .165, VRD + '2'), (.205, .60, VRD)): recorte('cima', [(x0, -1.00), (x1, -1.00), (x1, -.66), (x0, -.66)], m, P1, lambda c: c.z > 1.27)
for f in b.faces:      # fundo do carro
    if f.normal.z < -.9 and f.calc_center_median().z < .20: f[CAMADA] = NOMES.index('cava')      # trocado por uma chapa lisa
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
K.COR.update(pintura=((.80, .775, .69), .1, .32), pintura_laranja=((.62, .135, .018), .1, .32), pintura_verde=((.115, .36, .045), .1, .32), pintura_verde2=((.028, .135, .045), .1, .32), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.016, .016, .017), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.42, .008, .008), 0, .1), luz_travao=((.42, .008, .008), 0, .1), luz_pisca_esq=((.75, .22, .01), 0, .15), luz_pisca_dir=((.75, .22, .01), 0, .15), luz_marcha_atras=((.75, .75, .75), 0, .12), jante=((.46, .47, .49), .5, .36), jante_escura=((.03, .03, .032), .3, .5), pneu=((.014, .014, .014), 0, .85), farol_fundo=((.50, .51, .53), .8, .22))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .20)
Z['pintura'] += Z.pop('canto', []) + Z.pop('canto_t', []) + Z.pop('branco_', []); Z['plastico'] += Z.pop('plastico_', [])
for n in TINTA + ('vidro', 'plastico'): v, f, nn = zona(n); obj(n, v, f, n, nn)
for n in ('luz_presenca', 'luz_travao'): v, f, nn = zona(n, .004); obj(n, v, f, n, nn)
v, f, nn = zona('luz_marcha_atras', .004); obj('luz_marcha_atras', v, f, 'luz_marcha_atras', nn)
relevo('junta', -.005, 'junta'); relevo('saia', .010, 'plastico'); relevo('grelha_baixa', -.035, 'junta', 'plastico'); relevo('grelha', -.040, 'junta', 'plastico'); relevo('chapa_', -.022, 'plastico')
Z['farol_t'] = Z['farol_'] + Z['pisca_']; relevo('farol_t', -.045, 'farol_fundo', 'farol_fundo')
for n in ('farol_', 'pisca_'): v, f, nn = zona(n, .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
v, f, nn = zona('luz_pisca_dir', .004)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
K.COR['fundo_chapa'] = ((.10, .10, .105), 0, .95)
for n in TINTA + ('plastico', 'junta'):      # avesso da chapa a volta do habitaculo, para as frinchas nao deixarem ver a rua por dentro
    v, f, nn = zona(n, -.013); f = [q[::-1] for q in f if min(v[i][2] for i in q) > .84 and v[q[0]][1] < .86]; obj('avesso', v, f, 'fundo_chapa', -nn)
def _acha(x, z, s):      # y da carrocaria em (x, z), do lado da frente (s = 1) ou de tras (-1)
    a, c = 0.0, 2.25 * s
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
    # farol: reflector do medio ao meio, maximo para dentro e pisca cor de laranja no canto
    def refl(x, z, w, h, fundo=.040):
        c = Vector((s * x, _acha(x, z, 1) - .010, z)); n = 20; A = [[(q * w * math.cos(t), -d, q * h * math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]] for q, d in ((1, 0), (.92, .008), (.72, .022), (.42, .034), (.18, fundo))]; v = [c + Vector(p) for a in A for p in a]
        K.malha('reflector', v, [(n * i + j, n * i + (j + 1) % n, n * i + n + (j + 1) % n, n * i + n + j) for i in range(4) for j in range(n)] + [tuple(range(4 * n, 5 * n))], 'luz_medios', True); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        K.torno(c + Vector((0, -.016, 0)), [(-.012, .0005), (-.011, .008), (-.004, .013), (.010, .013)], 'cromado', K.rot(0, 0, 180), 16, frente=False)
    refl(.575, .672, .068, .058); refl(.462, .664, .040, .040, .034)
    c = Vector((s * .708, _acha(.708, .690, 1) - .030, .690)); m = 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq'; K.torno(c, [(.012, .036), (.006, .042), (-.002, .044)], 'cromado', K.rot(0, 0, 180 - s * 42), 20); K.torno(c, [(-.012, .0005), (-.011, .013), (-.004, .020), (.004, .022)], m, K.rot(0, 0, 180 - s * 42), 20, frente=False)
    for i in range(7): z = .628 + i * .021; K.tubo([(s * q, _acha(q, z, 1) + .0008, z) for q in (.668, .69, .71, .73)], .0016, 'farol_vidro', 5)      # estrias do pisca
    # espelho preto, na ponta da janela
    y0 = .520; x0 = _lado(y0, .915); zz = .955; K.loft([[(s * x, y + r * math.cos(a), z + r * .7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .03, y0, .925, .040), (x0 + .025, y0 - .008, .930, .036), (x0 + .060, y0 - .016, .938, .034))], 'plastico', 1, True)
    def aro(x, y, z, a, h): return [(s * x, y + q * a, z + w * h) for q, w in ((-1, -.85), (-.7, -1), (.4, -.92), (.9, -.6), (1, 0), (.9, .55), (.4, .90), (-.7, 1), (-1, .85))]
    K.loft([aro(x, y0 - .03 + d, zz, a, h) for x, d, a, h in ((x0 + .040, .006, .032, .046), (x0 + .052, 0, .046, .060), (x0 + .13, -.008, .048, .065), (x0 + .195, -.020, .042, .060), (x0 + .214, -.028, .028, .046))], 'plastico', 1, True)
    K.caixa((s * (x0 + .125), y0 - .087, zz), (.135, .003, .100), 'espelho', .001, K.rot(0, 0, -s * 3))
    # puxador, fechadura e friso das portas
    y1, z1 = -.325, .790; x1 = _lado(y1, z1); K.caixa((s * (x1 - .001), y1, z1), (.018, .158, .062), 'plastico', .018); K.caixa((s * (x1 + .010), y1 - .010, z1 + .006), (.012, .108, .026), 'junta', .006); K.caixa((s * (x1 + .014), y1 - .010, z1 + .010), (.010, .104, .018), 'plastico', .005); K.torno((s * (x1 + .009), y1 + .062, z1 - .004), [(-.004, .011), (.001, .010), (.001, .0005)], 'cromado', K.rot(0, 0, -s * 90), 16, frente=False)
    for ya, yb in ((-EIXO + RP + .040, -.486), (-.474, .824), (.840, EIXO - RP - .012)):
        if yb - ya < .03: continue
        Y = [ya + (yb - ya) * i / 6 for i in range(7)]; K.loft([[(s * (_lado(y, .510 + h) + d), y, .510 + h) for h, d in ((-.026, 0), (-.022, .009), (-.008, .011), (.008, .011), (.022, .009), (.026, 0))] for y in Y], 'plastico', 0); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        for y, w in ((ya, -1), (yb, 1)): K.caixa((s * (_lado(y, .510) + .004), y - w * .002, .510), (.014, .004, .046), 'plastico', 0)
# frisos pretos dos para-choques, a volta dos cantos
def volta(z, s, y1, d, x0=0.0, r=1.50):      # contorno a altura z, da cava da roda ate x0, passando pelo canto
    L = [(_lado(s * y, z) + d, s * y, z) for y in [y1 + i * (r - y1) / 5 for i in range(6)]] if y1 < r else []
    for i in range(1 if L else 0, 20):
        t = math.radians(i * 90 / 19); a, c = 0.0, 1.0
        for _ in range(30):
            m = (a + c) / 2; p = (.45 + m * math.cos(t), s * (r + m * math.sin(t)))
            if F(np.array([p[0]]), np.array([p[1]]), np.array([z]))[0] < 0: a = m
            else: c = m
        L.append((.45 + (a + d) * math.cos(t), s * (r + (a + d) * math.sin(t)), z))
    return [p for p in L if p[0] >= x0]
for e in (1, -1):
    z = .512 if e > 0 else .520
    for s in (-1, 1):
        H_ = ((-.022, .001), (-.018, .011), (-.006, .014), (.006, .014), (.018, .011), (.022, .001)); C_ = [volta(z + h, e, 5, d, .50, 1.66) for h, d in H_]; n = min(len(c) for c in C_); K.loft([[(s * c[i][0], c[i][1], c[i][2]) for c in C_] for i in range(n)], 'plastico', 0); sum((p.normal.x * s + p.normal.y * e) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        for i, w in ((0, 0), (n - 1, 1)): q = C_[2][i]; K.caixa((s * (q[0] - (.004 if not i else 0)), q[1] - e * (.004 if i else 0), z), (.012, .012, .036), 'plastico', .002)
# grelha: aro cromado fino, tres laminas e o emblema
G_ = arred([(-.318, .634), (.318, .634), (.323, .650), (.314, .680), (.290, .688), (-.290, .688), (-.314, .680), (-.323, .650)], .010); K.tubo([(x, _acha(abs(x), z, 1) + .001, z) for x, z in G_ + G_[:1]], .0042, 'cromado', 6)
for i in range(3): z = .646 + i * .0155; X = [-.312 + .624 * q / 12 for q in range(13)]; K.loft([[(x, _acha(abs(x), z, 1) - .034, z + .004), (x, _acha(abs(x), z, 1) - .012, z + .002), (x, _acha(abs(x), z, 1) - .012, z - .002), (x, _acha(abs(x), z, 1) - .034, z - .004)] for x in X], 'plastico', 0); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
for z in (.302, .332): K.tubo([(x, _acha(abs(x), z, 1) - .012, z) for x in [-.49 + .98 * q / 12 for q in range(13)]], .006, 'plastico', 6)
def emblema(c, T, e=1.0):      # simbolo do Canidio, desenhado por nos: um anel com um C aberto
    K.torno(c, [(.003, .030 * e), (-.004, .030 * e), (-.005, .027 * e), (-.003, .0245 * e), (.003, .0245 * e)], 'cromado', T, 32, frente=False)
    K.tubo([Vector(c) + T.to_3x3() @ Vector((.0135 * e * math.cos(a), -.003, .0135 * e * math.sin(a))) for a in [math.radians(50 + 260 * i / 14) for i in range(15)]], .0030 * e, 'cromado', 6)
emblema((0, _acha(0, .661, 1) + .002, .661), K.rot(0, 0, 180)); emblema((0, _tras(0, .915) - .003, .915), K.rot(-12), .9)
K.caixa((0, 0, .172), (1.36, 3.55, .012), 'junta', 0)
K.COR.update(pneu_sulco=((.004, .004, .004), 0, .9), emblema=((.05, .05, .055), .5, .3), letras=((.035, .036, .038), .2, .35), letra_cinza=((.30, .30, .30), 0, .5))
K.texto('CIVIC', (-.355, _tras(.355, .908) - .002, .908), .024, 'letras', K.rot(-12), .003); K.texto('1.4i', (.375, _tras(.375, .908) - .002, .908), .022, 'letras', K.rot(-12), .003)
for s in (-1, 1):      # letras da porta, inventadas por nos
    G = lambda y, z, d=.002: (s * (_lado(y, z) + d), y, z)
    K.texto('CANIDIO', G(.545, .672), .058, 'letras', K.rot(0, 0, 90 * s), .0015, .1); K.texto('VILA MAIOR', G(.560, .612), .030, 'letra_cinza', K.rot(0, 0, 90 * s), .0015, .1); K.caixa(G(.560, .585, .0005), (.0016, .26, .006), 'pintura_laranja', 0)
# aileron de origem no topo do vidro, no tejadilho
S_ = []
for i in range(17):
    x = -.545 + 1.09 * i / 16; u = abs(x) / .545; y0 = -1.385 - .02 * u ** 2; zt = _cima(abs(x), y0); y2 = -1.600 + .075 * u ** 3; z2 = _cima(abs(x), y0) - .012 - .010 * u ** 2; S_.append([(x, y0, zt + .002), (x, (y0 + y2) / 2, zt + .010 - .004 * u), (x, y2 + .012, z2 + .014), (x, y2, z2 + .004), (x, y2 + .010, z2 - .008), (x, (y0 + y2) / 2, zt - .030), (x, y0, zt - .030)])
K.loft(S_, 'pintura', 1, True); K.caixa((0, -1.592, S_[8][4][2] - .004), (.17, .016, .012), 'luz_travao', .003, K.rot(-10))
# escovas, antena e limpa-vidros de tras
for x0, y0, x1, y1 in ((-.52, .800, .04, .900), (.08, .885, .62, .735)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y - .012 * math.sin(math.pi * i / 8), _cima(x, y - .012 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = .16; x = -.580; K.tubo([(x, y, _cima(x, y)), (x, y - .20, _cima(x, y) + .14), (x, y - .62, _cima(x, y) + .38)], .0024, 'junta', 6); K.torno((x, y, _cima(x, y) + .004), [(-.002, .014), (.008, .010), (.016, .0005)], 'plastico', K.rot(90), 16)
pt = lambda x, z, d=.014: (x, _tras(x, z) - d, z); K.tubo([pt(.06, .985), pt(-.10, 1.000), pt(-.25, 1.020), pt(-.40, 1.045)], .0065, 'junta', 6); K.torno(pt(.06, .975, .010), [(-.018, .0005), (-.016, .017), (.012, .022)], 'plastico', K.rot(-35), 20)
K.caixa((0, _tras(0, .888) - .004, .884), (.42, .026, .020), 'plastico', .006)
for x in (-.12, .12): K.caixa((x, _tras(abs(x), .868) - .006, .868), (.050, .020, .008), 'cromado', .002)
for s in (-1, 1):
    fio = lambda P, r, m: K.tubo(P, r, m, 6)
    K.caixa((s * .22, 1.02, _cima(.22, 1.02) + .004), (.022, .016, .010), 'plastico', .003); K.torno((s * .22, 1.015, _cima(.22, 1.02) + .008), [(-.004, .0005), (-.004, .003), (.004, .004)], 'cromado', None, 10)
    K.torno((s * .12 - .10, .915, _cima(abs(s * .12 - .10), .915) + .004), [(-.006, .015), (.010, .013), (.014, .0005)], 'plastico', K.rot(90), 14)
    fio([(s * (_cima and .575 + .02 * math.sin(math.pi * i / 10)), .02 - i * .14, _cima(.575 + .02 * math.sin(math.pi * i / 10), .02 - i * .14) + .0015) for i in range(10)], .004, 'junta')      # calha do tejadilho
    K.caixa((s * .70, -EIXO - RP - .012, .225), (.165, .010, .130), 'plastico', .003, K.rot(-6))
for i in range(11): x = -.45 + i * .09; K.caixa((x, .945, _cima(abs(x), .945) + .001), (.062, .010, .004), 'junta', .001)      # respiradouro na base do para-brisas
TD = arred([(-1.620, .700), (-1.455, .700), (-1.455, .880), (-1.620, .880)], .03); K.tubo([(-_lado(y, z) - .0008, y, z) for y, z in TD + TD[:1]], .0022, 'junta', 6)      # tampa do deposito, do lado esquerdo
K.torno((-.20, -1.62, .235), [(-.24, .0005), (-.23, .065), (.23, .065), (.24, .0005)], 'interior_aluminio', K.rot(0, 0, 90), 20, (1, .75), frente=False); K.tubo([(-.10, .80, .19), (-.10, -.9, .20), (-.12, -1.55, .235)], .022, 'interior_aluminio', 8); K.tubo([(-.66, -EIXO, .265), (.66, -EIXO, .265)], .028, 'plastico', 10)
K.ponteira(.52, -2.06, .215, .024, .26, 'plastico')
b.free(); g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.470, 1, 0], [.792, -1, -4]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-28 + i * 236 / 24) for i in range(25)]; A = [(s * .83, e + (RP + .004) * math.cos(t), PNEU + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .54, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.86, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .54, e, .30)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .76, e, .30))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .184      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.074, J), (-.088, J + .026), (-.091, r * .87), (-.085, r * .965), (-.070, r), (.070, r), (.085, r * .965), (.091, r * .87), (.088, J + .026), (.074, J)], 'pneu', R, 64, frente=False)
for q in (-.050, -.017, .017, .050): K.torno((q, 0, 0), [(-.0035, r + .0006), (.0035, r + .0006)], 'pneu_sulco', R, 64, frente=False)
K.torno((0, 0, 0), [(.076, J + .002), (.070, J - .006), (.056, J - .012), (-.074, J - .016)], 'jante_escura', R, 56, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
# tampao de oito raios largos: a chapa e recortada em 2D e depois ganha a curva do perfil
from shapely.geometry import Point, MultiPoint, Polygon as PG; from shapely.ops import triangulate; from shapely import affinity
H = curva([(0, .0880), (.026, .0875), (.034, .0840), (.052, .0800), (.075, .0835), (.105, .0895), (.135, .0895), (.158, .0850), (.172, .0795), (J - .002, .0775)])
def alt(y, z): return float(H(math.hypot(y, z)))
F0 = PG([(.092, -.0135), (.150, -.0305), (.160, -.022), (.163, 0), (.160, .022), (.150, .0305), (.092, .0135), (.086, 0)]).buffer(-.007).buffer(.007, 6); FUROS = [affinity.rotate(F0, 45 * i + 22.5, origin=(0, 0)) for i in range(8)]; S = Point(0, 0).buffer(J - .002, 24)
for q in FUROS: S = S.difference(q)
P = [q for r_ in [S.exterior, *S.interiors] for q in r_.segmentize(.008).coords[:-1]] + [(q * math.cos(a), q * math.sin(a)) for q, n in ((.0, 1), (.016, 10), (.026, 16), (.034, 20), (.044, 24), (.055, 28), (.072, 32), (.088, 40), (.105, 48), (.120, 56), (.135, 60), (.150, 60), (.167, 64), (.174, 64)) for a in [2 * math.pi * k / n for k in range(n)] if S.buffer(-.002).contains(Point(q * math.cos(a), q * math.sin(a)))]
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
K.torno((0, 0, 0), [(.048, .170), (.052, .140), (.056, .095), (.064, .070), (.064, .0005)], 'jante_escura', R, 40, frente=False); para_fora()      # jante de chapa, que se ve pelos furos
K.torno((0, 0, 0), [(.074, J + .006), (.082, J + .004), (.0835, J), (.0815, J - .006), (.0765, J - .008)], 'jante', R, 64, frente=False); para_fora()
for i in range(24): a = math.radians(15 * i + 7.5); K.caixa((.0805, (J - .0065) * math.cos(a), (J - .0065) * math.sin(a)), (.004, .005, .012), 'jante_escura', 0, Matrix.Rotation(a, 4, 'X'))      # entalhes na beira
K.torno((.0885, 0, 0), [(.0012, .022), (.0012, .0185), (-.001, .0185)], 'cromado', R, 32, frente=False); para_fora(); K.tubo([(.0905, .010 * math.cos(q), .010 * math.sin(q)) for q in [math.radians(50 + 260 * i / 14) for i in range(15)]], .0022, 'cromado', 6)
for i in range(4): q = math.radians(90 * i + 45); K.torno((.0815, .050 * math.cos(q), .050 * math.sin(q)), [(.004, .009), (-.004, .008), (-.005, .0005)], 'jante_escura', R, 6, frente=False); para_fora()      # porcas
K.tubo([(.074, .180 * math.cos(1), .180 * math.sin(1)), (.088, .174 * math.cos(1), .174 * math.sin(1))], .0032, 'junta', 6)      # valvula
for q in (.216, .222, .252): K.torno((0, 0, 0), [(.0892 if q < .24 else .0902, q - .0012), (.0908 if q < .24 else .0920, q), (.0892 if q < .24 else .0902, q + .0012)], 'pneu', R, 64, frente=False); para_fora()      # frisos do flanco
for i in range(56):      # rasgos transversais do piso
    a = 2 * math.pi * i / 56
    for q, e in ((-.064, .7), (.064, -.7), (0, .3)): K.caixa((q, (r + .0002) * math.cos(a), (r + .0002) * math.sin(a)), (.024, .0016, .0032), 'pneu_sulco', 0, Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(e * .5, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .131, 'preto'); inn = vazio('interior'); interiores.fazer('canidio', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
