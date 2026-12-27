#!/usr/bin/env python3
"""Modela de raiz um BMW 118d E87 de 5 portas, com a frente e os farolins de 2007 a 2011 (carrocaria, jantes, luzes), e exporta-o no formato do jogo.
Uso: build_serie1.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy e scikit-image)
Mesmo metodo do build_golf.py: um corpo implicito limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas, onde as janelas, luzes, portas e entradas de ar
sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y). Medidas da ficha publica (4,239 x 1,748 x 1,421 m; 2,660 m entre eixos) e proporcoes tiradas a olho de fotografias.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU, ZR = 1.330, .352, .3160, .312
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-2.30, 1.18), (-1.95, 1.285), (-1.758, 1.330), (-1.544, 1.367), (-1.341, 1.391), (-1.10, 1.410), (-.73, 1.426), (-.437, 1.428), (-.142, 1.416), (.079, 1.378), (.19, 1.330), (.3745, 1.225), (.559, 1.112), (.7435, 1.005), (.80, .982), (.89, .970), (1.11, .957), (1.297, .936), (1.48, .906), (1.666, .868), (1.85, .815), (1.96, .768), (2.03, .725), (2.10, .66), (2.25, .52)])
FRENTE = curva([(.05, 1.94), (.17, 2.045), (.205, 2.078), (.25, 2.098), (.34, 2.108), (.42, 2.114), (.49, 2.117), (.530, 2.110), (.552, 2.086), (.580, 2.062), (.62, 2.048), (.68, 2.034), (.73, 2.010), (.78, 1.955), (.84, 1.84), (.92, 1.62), (1.5, .9)])
TRAS = curva([(.05, 1.92), (.17, 2.030), (.22, 2.075), (.267, 2.100), (.34, 2.120), (.42, 2.131), (.524, 2.140), (.60, 2.135), (.645, 2.118), (.68, 2.088), (.72, 2.074), (.80, 2.066), (.90, 2.052), (.96, 2.036), (1.0, 2.012), (1.034, 1.985), (1.10, 1.932), (1.207, 1.845), (1.281, 1.775), (1.35, 1.69), (1.55, 1.42)])
LARGO = curva([(.05, .79), (.17, .843), (.24, .857), (.34, .861), (.42, .853), (.52, .855), (.62, .864), (.74, .872), (.84, .874), (.90, .868), (.945, .852), (1.00, .824), (1.10, .778), (1.20, .732), (1.32, .670), (1.41, .612), (1.55, .52)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .874
    cava = sum(.018 * np.exp(-((np.hypot(y - s * EIXO, z - ZR) - RP - .025) / .060) ** 2) for s in (-1, 1)) * (z < .95)
    porta = .012 * np.exp(-((z - .43) / .075) ** 2) * np.exp(-(y / .80) ** 6)      # reentrancia no fundo das portas
    aperto = .070 * np.clip((y - .95) / 1.15, 0, 1) ** 1.9 + (.026 + .036 * np.clip((z - .75) / .5, 0, 1)) * np.clip((-y - .9) / 1.2, 0, 1) ** 1.5
    lado = a - LARGO(z) - cava + porta + aperto
    frente = y - FRENTE(z) + .065 * u ** 2 + .34 * u ** 6
    tras = -y - TRAS(z) + .040 * u ** 2 + .24 * u ** 7
    vidro = np.clip((y - .08) / .6, 0, 1) * .14 * (a / .7) ** 2
    capo = np.clip((y - .84) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.022 + .026 * capo) * (a / .65) ** 2.4
    topo = topo - .010 * capo * np.exp(-((a - .30 - .25 * np.clip((2.0 - y) / 1.1, 0, 1)) / .035) ** 2)      # vincos do capo, dos rins aos pilares
    topo = topo * np.where((y > .08) & (y < .82), .86, 1.0)
    return smax([smax([lado, topo], .070), smax([frente, tras, .165 - z], .03)], .042)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.0245):
    X = np.arange(-d, .97, d); Y = np.arange(-2.24, 2.24, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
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
S = lambda px, py: ((px - 598.5) / 288, .310 + (437 - py) / 290.6)      # pontos lidos numa fotografia de perfil
L_ = lambda P: [S(*p) for p in P]
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
def redondo(c, d, r=.35, n=8): return [(c[0] + d[0] * math.copysign(abs(math.cos(a)) ** r, math.cos(a)), c[1] + d[1] * math.copysign(abs(math.sin(a)) ** r, math.sin(a))) for a in [i * math.pi / 2 / n for i in range(4 * n)]]
# ---- vista de lado: quatro portas
VID = lambda c: c.z > .92
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
recorte('lado', L_([(197, 192), (203, 173), (217, 160), (243, 149), (290, 140), (380, 132), (462, 129), (560, 132), (600, 139), (632, 151), (700, 205), (752, 249), (640, 247), (492, 243), (300, 239), (224, 234), (205, 212)]), 'preto_brilhante', filtro=VID)
for q in ([(484, 138), (558, 140), (598, 147), (624, 158), (690, 211), (728, 241), (640, 240), (500, 236)], [(296, 147), (445, 138), (457, 234), (304, 231)], [(286, 149), (243, 158), (222, 168), (211, 179), (207, 194), (213, 209), (229, 227), (294, 231)]): recorte('lado', L_(q), 'vidro', ('preto_brilhante',))
linha('lado', L_([(752, 247), (790, 256), (800, 264), (805, 300), (807, 340), (804, 400), (799, 420), (788, 428), (650, 431), (507, 431), (360, 429), (344, 422), (318, 382), (288, 336), (255, 290), (232, 260), (221, 234)]), .0055)
linha('lado', L_([(470, 128), (480, 180), (489, 240), (499, 300), (505, 370), (507, 431)]), .0055)
recorte('lado', [(EIXO - RP - .006, .165), (EIXO - RP - .012, .300), (.45, .290), (-.45, .290), (-EIXO + RP + .012, .300), (-EIXO + RP + .006, .165)], 'saia', ('pintura',)); recorte('lado', redondo((.822, .818), (.052, .0125), .55, 5), 'repetidor')
linha('lado', [(EIXO + RP - .012, .560), (1.76, .560), (1.90, .558)], .0055); linha('lado', [(-EIXO - RP + .015, .652), (-1.80, .656), (-2.00, .657)], .0055)
# ---- frente
FN = lambda c: c.y > 1.2; NOVA = ('pintura', 'junta')
recorte('lado', suave([(1.655, .716), (1.725, .765), (1.80, .797), (1.95, .82), (2.3, .82), (2.3, .60), (1.90, .615), (1.80, .642), (1.715, .672)], 2), 'canto', ('pintura',), lambda c: c.x > .33, .02)
recorte('frente', suave([(.360, .660), (.375, .628), (.42, .618), (.52, .616), (.60, .622), (.74, .640), (.95, .660), (.95, .80), (.74, .789), (.58, .772), (.44, .755), (.375, .742), (.357, .705)], 2), 'farol_', ('canto',), None, .02)
RIM = suave([(.022, .700), (.030, .624), (.060, .600), (.130, .588), (.200, .594), (.256, .622), (.284, .668), (.286, .712), (.262, .741), (.200, .751), (.110, .752), (.044, .744)], 3); recorte('frente', RIM, 'grelha', NOVA, FN)
linha('frente', suave([(-.01, .764), (.10, .764), (.25, .762), (.34, .752), (.44, .758), (.60, .774), (.74, .794), (.86, .81)], 3, False), .0055, 'junta', ('pintura', 'canto'), filtro=FN)
recorte('frente', suave([(-.01, .312), (.30, .314), (.50, .322), (.62, .334), (.672, .352), (.655, .378), (.60, .398), (.45, .402), (-.01, .402)], 1), 'grelha_baixa', NOVA, FN)
linha('frente', [(-.01, .560), (.55, .560), (.95, .560)], .0055, filtro=FN); linha('frente', [(-.01, .490), (.38, .490), (.55, .492), (.735, .498), (.745, .560)], .0045, filtro=FN); recorte('frente', [(-.01, .10), (.95, .10), (.95, .180), (-.01, .180)], 'plastico', NOVA, FN)
linha('frente', [(.335, .450), (.405, .450), (.405, .505), (.335, .505), (.335, .450)], .0025, filtro=FN)
linha('frente', suave([(.672, .352), (.72, .330), (.78, .300), (.84, .285)], 3, False), .004, filtro=FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .84
recorte('cima', [(-.01, .860), (.25, .846), (.48, .800), (.64, .730), (.745, .630), (.700, .590), (.60, .670), (.45, .738), (.25, .784), (-.01, .800)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .812), (.25, .796), (.45, .752), (.605, .684), (.712, .592), (.680, .42), (.638, .22), (.600, .052), (.42, .084), (.20, .108), (-.01, .116)], 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .770), (.25, .754), (.44, .712), (.585, .648), (.680, .566), (.652, .42), (.612, .23), (.578, .086), (.42, .114), (.20, .138), (-.01, .146)], 'vidro', ('preto_brilhante',), CP)
linha('cima', suave([(.752, .70), (.764, .86), (.768, 1.05), (.768, 1.25), (.760, 1.45), (.745, 1.62), (.72, 1.74)], 4, False), .0055, filtro=CP)
# ---- traseira
TR = lambda c: c.y < -1.35
recorte('lado', suave([(-1.780, 1.058), (-1.752, .985), (-1.745, .925), (-1.775, .860), (-1.835, .808), (-1.93, .776), (-2.4, .772), (-2.4, 1.09), (-1.90, 1.085)], 2), 'canto_t', ('pintura',), TR, 0.0)
recorte('tras', suave([(.497, .776), (.503, .90), (.514, .985), (.549, 1.052), (.575, 1.075), (.80, 1.09), (.95, 1.09), (.95, .76), (.70, .764)], 2), 'luz_travao', ('canto_t',), TR, 0.0)
MALA = [(-.01, .690), (.430, .690), (.468, .704), (.488, .740), (.500, .90), (.512, .985), (.548, 1.052), (.622, 1.062), (.600, 1.14), (.545, 1.292), (.515, 1.322), (.45, 1.332), (-.01, 1.340)]
recorte('tras', MALA, 'mala', ('pintura', 'canto_t'), TR); recorte('tras', [(-.01, 1.026), (.40, 1.030), (.585, 1.040), (.615, 1.062), (.592, 1.14), (.538, 1.284), (.508, 1.312), (.45, 1.320), (-.01, 1.326)], 'preto_brilhante', ('mala', 'pintura'), TR)
recorte('tras', [(-.01, 1.052), (.40, 1.056), (.560, 1.064), (.582, 1.080), (.562, 1.14), (.512, 1.268), (.486, 1.290), (.44, 1.298), (-.01, 1.304)], 'vidro', ('preto_brilhante',), TR)
recorte('tras', [(.40, .872), (.690, .884), (.690, .940), (.40, .932)], 'luz_marcha_atras', ('luz_travao',), TR, 0.0); recorte('tras', [(.40, .932), (.690, .940), (.690, .884), (.95, .884), (.95, 1.0), (.40, 1.0)], 'luz_pisca_dir', ('luz_travao',), TR, 0.0); recorte('lado', [(-1.5, .884), (-1.96, .884), (-1.96, 1.0), (-1.5, 1.0)], 'luz_pisca_dir', ('luz_travao',), TR, 0.0); recorte('tras', [(.40, .76), (.95, .76), (.95, .818), (.40, .818)], 'luz_presenca', ('luz_travao',), TR, 0.0)
LT = ('luz_travao', 'luz_presenca', 'luz_marcha_atras', 'luz_pisca_dir')
linha('tras', MALA[1:7], .006, 'junta', ('pintura', 'mala') + LT, TR); linha('tras', [(-.01, .688), (.43, .688)], .008, 'junta', NOVA + ('mala',), TR); linha('tras', [(-.01, .657), (.55, .657), (.90, .657)], .0055, filtro=TR)
recorte('tras', [(-.01, .458), (.285, .458), (.300, .468), (.310, .592), (.300, .606), (-.01, .606)], 'placa', ('pintura',), TR); linha('tras', [(.42, .455), (.488, .455), (.488, .520), (.42, .520), (.42, .455)], .0025, filtro=TR)
recorte('tras', [(-.01, .10), (.95, .10), (.95, .195), (-.01, .195)], 'plastico', ('pintura',), TR); linha('tras', [(-.01, .290), (.60, .290), (.90, .300)], .005, filtro=TR)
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
K.COR.update(pintura=((.36, .37, .385), .75, .30), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.018, .018, .019), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.26, .004, .006), 0, .08), luz_travao=((.33, .005, .007), 0, .08), luz_pisca_esq=((.30, .012, .008), 0, .1), luz_pisca_dir=((.30, .012, .008), 0, .1), luz_marcha_atras=((.42, .34, .34), 0, .1), jante=((.60, .61, .63), .7, .28), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.20, .205, .21), .6, .3), azul_e=((.010, .13, .48), .1, .3), branco_e=((.80, .81, .82), .1, .3), emblema=((.010, .010, .012), .2, .25), fundo_chapa=((.10, .10, .105), 0, .95))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .14)
Z['pintura'] += Z.pop('mala') + Z.pop('canto', []) + Z.pop('canto_t', [])
v, f, nn = zona('repetidor', .002); obj('repetidor', v, f, 'cromado', nn)
for n in ('pintura', 'vidro', 'preto_brilhante', 'plastico'): v, f, nn = zona(n); obj(n, v, f, n, nn)
for n in ('luz_presenca', 'luz_travao', 'luz_marcha_atras'): v, f, nn = zona(n, .003); obj(n, v, f, n, nn)
relevo('junta', -.005, 'junta'); relevo('saia', .012, 'pintura'); relevo('grelha', -.045, 'junta', 'junta'); relevo('grelha_baixa', -.055, 'junta', 'plastico'); relevo('placa', -.014, 'pintura')
relevo('farol_', -.050, 'farol_fundo', 'farol_fundo'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
v, f, nn = zona('luz_pisca_dir', .003)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
for n in ('pintura', 'plastico', 'junta', 'preto_brilhante'):      # avesso da chapa a volta do habitaculo, para as frinchas nao deixarem ver a rua por dentro
    v, f, nn = zona(n, -.013); f = [q[::-1] for q in f if min(v[i][2] for i in q) > .92 and v[q[0]][1] < .74]; obj('avesso', v, f, 'fundo_chapa', -nn)
def _acha(x, z, s):      # y da carrocaria em (x, z), do lado da frente (s = 1) ou de tras (-1)
    a, c = 0.0, 2.3 * s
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
def cont(P, s, d, r, m, fecha=True): K.tubo([(x, _acha(x, z, s) + s * d, z) for x, z in P], r, m, 6, fecha)
def virar_para(s, eixo='y'):
    o = K.NOVOS[-1]
    if sum(getattr(p.normal, eixo) * p.area for p in o.data.polygons) * s < 0: K.virar(o)
for s in (-1, 1):
    cont([(s * x, z) for x, z in RIM], 1, .001, .0062, 'cromado')      # aro cromado dos rins e laminas ao alto
    for i in range(11):
        x = .046 + i * .0222; zz = [z for z in np.linspace(.585, .755, 60) if dentro((x, z), RIM)]; Zs = np.linspace(zz[0], zz[-1], 6); K.loft([[(s * x + q, _acha(x, z, 1) + e, z) for q, e in ((-.0055, -.034), (-.0035, -.010), (.0035, -.010), (.0055, -.034))] for z in Zs], 'plastico', 0); virar_para(1)
    # farol: dois redondos com aro, cromado no canto e pisca por fora
    for x, z, r in ((.440, .682, .048), (.572, .694, .054)):
        y = _acha(x, z, 1) - .020; R = K.rot(-6, 0, -s * (8 + 60 * max(0, x - .45))); K.torno((s * x, y, z), [(-.034, .010), (-.030, r * .5), (-.018, r * .82), (.002, r)], 'luz_medios', R, 36, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(0, r * .98), (.007, r * 1.02), (.005, r * 1.10), (-.010, r * 1.14)], 'cromado', R, 36, frente=False); K.torno((s * x, y - .020, z), [(.024, .0005), (.021, .013), (.010, .023), (0, .026)], 'espelho', R, 24, frente=False)
        K.torno((s * x, y, z), [(-.008, r * .80), (-.004, r * .84), (-.008, r * .88)], 'farol_vidro', R, 36, frente=False)
    for i in range(7): x = .655 + i * .013; y0 = _acha(x, .70, 1); K.caixa((s * x, y0 - .024, .708), (.004, .012, .080), 'cromado', .001, K.rot(-6, 0, -s * 40))
    y = _acha(.690, .71, 1) - .036; K.caixa((s * .690, y, .706), (.080, .010, .070), 'farol_fundo', .004, K.rot(-6, 0, -s * 42)); y = _acha(.505, .60, 1); K.caixa((s * .500, _acha(.500, .588, 1) + .000, .590), (.050, .020, .020), 'pintura', .006, K.rot(-20, 0, -s * 10)); K.torno((s * .675, _acha(.675, .70, 1) - .026, .706), [(-.002, .0005), (0, .016), (.010, .022)], 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', K.rot(180, 0, s * 40) @ K.rot(180), 20, frente=False)
    # entrada de ar: lamina prateada, rede e nevoeiro
    X = [q * .60 / 14 for q in range(15)]; K.loft([[(s * x, _acha(x, .366, 1) + e, .366 + h) for e, h in ((-.040, .010), (-.006, .007), (-.004, 0), (-.006, -.006), (-.040, -.008))] for x in X if x < .44], 'pintura', 1); virar_para(1)
    for i in range(4): K.tubo([(s * x, _acha(x, .325 + i * .012 + (.030 if i > 1 else 0), 1) - .030, .325 + i * .012 + (.030 if i > 1 else 0)) for x in [q * .44 / 8 for q in range(9)]], .0025, 'plastico', 5)
    x, z = .545, .362; y = _acha(x, z, 1) - .014; R = K.rot(0, 0, -s * 24); K.caixa((s * x, y - .012, z), (.190, .012, .066), 'plastico', .004, R); K.torno((s * x, y, z), [(-.018, .010), (-.014, .020), (.002, .028)], 'luz_medios', R, 28, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(.002, .028), (.006, .031), (0, .034)], 'cromado', R, 28, frente=False); K.torno((s * x, y, z), [(.003, .028), (.006, .0005)], 'farol_vidro', R, 28, frente=False)
    # espelho na cor do carro com base preta
    y0 = .430; zz = 1.030; x0 = _lado(y0, .985); K.loft([[(s * x, y + r * math.cos(a), z + r * .62 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .03, y0 + .030, .985, .055), (x0 + .020, y0 + .018, .992, .042), (x0 + .070, y0, 1.008, .038))], 'plastico', 1, True)
    K.loft([[(s * x, max(y0 - .055, y0 + y + r * math.cos(a)), zz + dz + h * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in [i * math.pi / 8 for i in range(16)]] for x, y, dz, r, h in ((x0 + .035, -.010, -.004, .045, .036), (x0 + .050, -.012, 0, .074, .058), (x0 + .11, -.016, .003, .092, .069), (x0 + .165, -.022, .003, .086, .064), (x0 + .200, -.030, .001, .060, .050), (x0 + .212, -.034, 0, .032, .028))], 'pintura', 2, True)
    K.torno((s * (x0 + .122), y0 - .057, zz + .002), [(0, .050), (.002, .0005)], 'espelho', Matrix.Diagonal((1.48, 1, 1.02, 1)), 28, frente=True); K.caixa((s * (x0 + .12), y0 - .010, zz - .066), (.13, .10, .010), 'plastico', .004)
    for yh, zh in (S(545, 288), S(296, 281)):      # puxadores das duas portas
        x1 = _lado(yh, zh); K.loft([[(s * (_lado(yh + .056 * math.cos(a) * k, zh + .034 * math.sin(a) * k) + d), yh + .056 * math.cos(a) * k, zh + .034 * math.sin(a) * k) for a in [i * math.pi / 12 for i in range(24)]] for k, d in ((1, .0015), (.85, .001), (.4, .0008), (.01, .0008))], 'junta', 0, False); virar_para(s, 'x')
        K.loft([[(s * (x1 + d + e), y, zh + .002 + h) for d, h in ((0, -.012), (.016, -.015), (.026, -.003), (.019, .012), (0, .013))] for y, e in ((yh - .100, -.014), (yh - .082, .004), (yh - .03, .009), (yh + .04, .008), (yh + .080, .003), (yh + .095, -.014))], 'pintura', 1, True)
    K.torno((s * .24, .905, _cima(.24, .905)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False)
    K.ponteira(-.545 + s * .032, -2.045, .205, .026, .28)
for x0, y0, x1, y1 in ((-.60, .735, .04, .800), (.02, .790, .60, .640)):      # escovas
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y + .02 * math.sin(math.pi * i / 8), _cima(x, y + .02 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = -1.36; K.tubo([(0, y, _cima(0, y)), (0, y - .02, _cima(0, y) + .035), (0, y - .15, _cima(0, y) + .30)], .003, 'junta', 6); K.torno((0, y, _cima(0, y) + .006), [(-.016, .024), (.010, .018), (.024, .0005)], 'plastico', K.rot(90), 16)
pt = lambda x, z, d=.014: (x, _acha(x, z, -1) - d, z); K.tubo([pt(0, 1.045), pt(.12, 1.066), pt(.28, 1.080), pt(.43, 1.084)], .007, 'junta', 6); K.torno(pt(0, 1.036, .010), [(-.024, .0005), (-.022, .022), (.012, .028)], 'plastico', K.rot(-25), 20)
sec = []      # aba no fim do tejadilho, com a terceira luz de travao por baixo
for i in range(15):
    x = -.560 + i * 1.12 / 14; k = 1 - .30 * abs(x / .56) ** 4; h = _cima(x, -1.52); zt = _cima(x, -1.62); y = -1.755 - .050 * k; sec.append([(x, -1.54, h - .004), (x, -1.58, h + .001), (x, -1.67, zt - .002), (x, y, zt - .024), (x, y + .004, zt - .040), (x, -1.68, zt - .046), (x, -1.60, zt - .03)])
K.loft(sec, 'pintura', 1, True); K.caixa((0, -1.755, _cima(0, -1.62) - .046), (.28, .022, .014), 'luz_travao', .003, K.rot(-10))
K.caixa((0, _acha(0, .735, -1) - .004, .722), (.30, .020, .014), 'pintura', .005)      # pega da mala, por cima da aresta
q = redondo((-1.455, .900), (.088, .082), .62, 10); K.tubo([(_lado(y, z) - .0005, y, z) for y, z in q], .0022, 'junta', 6, True)      # tampa do deposito, so do lado direito
def emblema(c, T, r, d=.0):      # aro, anel preto e quatro quartos azuis e brancos
    c = Vector(c); K.torno(c, [(.010, r), (-.003, r), (-.006, r * .95), (-.004, r * .90)], 'cromado', T, 40, frente=True); K.torno(c, [(-.0035, r * .91), (-.0042, r * .60)], 'emblema', T, 40, frente=True); K.torno(c, [(-.0040, r * .62), (-.0062, r * .60), (-.0040, r * .57)], 'cromado', T, 40, frente=True)
    for k in range(4):
        a = [math.pi / 2 * (k + i / 6) for i in range(7)]; w = T.to_3x3() @ Vector((0, -1, 0)); K.malha('quarto', [c + T.to_3x3() @ Vector((0, -.0052, 0))] + [c + T.to_3x3() @ Vector((r * .58 * math.cos(t), -.0046, r * .58 * math.sin(t))) for t in a], [(0, i + 1, i + 2) for i in range(6)], 'azul_e' if k % 2 else 'branco_e'); o = K.NOVOS[-1]
        if sum(p.normal.dot(w) * p.area for p in o.data.polygons) < 0: K.virar(o)
yc = 1.945; emblema((0, yc, _cima(0, yc) + .003), K.rot(0, 0, 180) @ K.rot(-58), .041); emblema((0, _acha(0, .880, -1) - .003, .880), K.rot(-8), .041)
K.texto('118d', (.385, _acha(.385, .945, -1) - .010, .945), .036, 'cromado', K.rot(-14), .006, .25)
K.caixa((0, .02, .172), (1.36, 3.80, .012), 'junta', 0); K.torno((-.20, -1.72, .235), [(-.24, .0005), (-.23, .070), (.23, .070), (.24, .0005)], 'interior_aluminio', K.rot(0, 0, 90), 20, (1, .75), frente=False)
for x in (-.14, .14): K.caixa((x, _acha(abs(x), .600, -1) + .004, .600), (.050, .020, .008), 'cromado', .002)
for s in (-1, 1):
    for x in (.23, .58): K.torno((s * x, _acha(x, .628, -1) - .001, .628), [(-.002, .0005), (-.002, .009), (.002, .010)], 'pintura', None, 16)      # sensores de estacionamento
    for z in (.835, .852, .960, .980): cont([(s * x, z) for x in np.linspace(.512, .70, 7)], -1, .0035, .0014, 'luz_presenca', False)      # estrias dos farolins
b.free(); g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.478, 1, 0], [.532, -1, 0]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-21 + i * 222 / 24) for i in range(25)]; A = [(s * .82, e + (RP + .004) * math.cos(t), ZR + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .52, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.89, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .52, e, .32)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .75, e, .32))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
# ---- roda: 205/55 R16 com dez raios aos pares; a face de fora fica em +X
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .2085      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.090, J), (-.100, J + .030), (-.101, r * .87), (-.095, r * .965), (-.078, r), (.078, r), (.095, r * .965), (.101, r * .87), (.100, J + .030), (.090, J)], 'pneu', R, 72, frente=False)
for q in (-.054, -.018, .018, .054): K.torno((q, 0, 0), [(-.004, r + .0006), (.004, r + .0006)], 'pneu_sulco', R, 72, frente=False)
for q in (.232, .240, .286): K.torno((0, 0, 0), [(.0995, q - .0012), (.1015, q), (.0995, q + .0012)], 'pneu', R, 72, frente=False); para_fora()
K.torno((0, 0, 0), [(.092, J + .002), (.084, J - .006), (.066, J - .012), (-.085, J - .016)], 'jante_escura', R, 60, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
K.torno((0, 0, 0), [(.091, J + .004), (.098, J - .001), (.094, J - .011), (.078, J - .016)], 'jante', R, 72, frente=False); K.torno((0, 0, 0), [(.040, .070), (.066, .069), (.072, .062), (.070, .046), (.076, .036), (.080, .032), (.080, .0005)], 'jante', R, 40, frente=False); para_fora(2)
for i in range(10):
    a = i * 2 * math.pi / 10 + (.055 if i % 2 else -.055) + math.pi / 2; d = Vector((0, math.cos(a), math.sin(a))); n = Vector((0, -d.z, d.y)); K.loft([[d * t + n * l * u + Vector((h + e, 0, 0)) for u, e in ((-1, -.030), (-1, -.005), (-.55, 0), (0, -.0035), (.55, 0), (1, -.005), (1, -.030))] for t, l, h in ((.058, .0125, .070), (.09, .0140, .076), (.150, .0195, .083), (J - .012, .0270, .088))], 'jante', 1); para_fora()
for i in range(5): a = i * 2 * math.pi / 5 + math.pi / 2; K.torno((.062, .052 * math.cos(a), .052 * math.sin(a)), [(.0, .009), (.012, .008), (.012, .0005)], 'jante_escura', R, 6, frente=False)
g_ = list(K.NOVOS); emblema((.0790, 0, 0), K.rot(0, 0, 90), .030); K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .146, 'preto'); inn = vazio('interior'); interiores.fazer('serie1', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
