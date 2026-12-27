#!/usr/bin/env python3
"""Modela de raiz um Volkswagen Golf IV de 5 portas, GTI 1.8 Turbo ou R32 (carrocaria, jantes, luzes) e exporta-o no formato do jogo.
Uso: build_golf.py saida.glb [saida.blend] [r32]        (sem 'r32' faz o GTI; precisa de bpy, numpy, scipy e scikit-image)
Mesmo metodo do build_clio.py: um corpo implicito limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas, onde as janelas, luzes, portas e entradas de ar
sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y). Medidas da ficha publica (4,149 x 1,735 x 1,444 m; 2,518 m entre eixos) e proporcoes tiradas a olho de fotografias.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
R32 = 'r32' in sys.argv[2:]; EIXO, RP, PNEU, ZR = (1.259, .348, .3186, .308) if R32 else (1.2555, .346, .3172, .307)
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-2.20, 1.27), (-1.80, 1.345), (-1.55, 1.380), (-1.224, 1.408), (-.863, 1.424), (-.539, 1.430), (-.286, 1.426), (-.033, 1.411), (.147, 1.383), (.273, 1.348), (.40, 1.287), (.58, 1.193), (.76, 1.083), (.923, .972), (1.013, .938), (1.229, .911), (1.482, .868), (1.62, .838), (1.734, .806), (1.82, .775), (1.886, .744), (1.95, .705), (2.05, .635), (2.15, .56)])
FRENTE = curva([(.05, 1.92), (.17, 2.020), (.20, 2.046), (.26, 2.066), (.34, 2.080), (.42, 2.088), (.478, 2.086), (.515, 2.066), (.545, 2.036), (.60, 2.002), (.66, 1.965), (.72, 1.915), (.80, 1.82), (.90, 1.62), (1.5, .90)])
TRAS = curva([(.05, 1.82), (.17, 1.93), (.21, 1.975), (.27, 2.008), (.35, 2.038), (.43, 2.056), (.52, 2.061), (.59, 2.050), (.632, 2.018), (.66, 1.978), (.70, 1.955), (.83, 1.946), (.92, 1.930), (.97, 1.898), (1.02, 1.858), (1.107, 1.785), (1.23, 1.688), (1.345, 1.592), (1.50, 1.45)])
LARGO = curva([(.05, .78), (.17, .838), (.24, .853), (.36, .864), (.50, .868), (.64, .867), (.76, .860), (.86, .846), (.94, .823), (1.05, .780), (1.20, .716), (1.32, .655), (1.42, .595), (1.55, .52)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .867
    cava = sum(.017 * np.exp(-((np.hypot(y - s * EIXO, z - ZR) - RP - .025) / .055) ** 2) for s in (-1, 1)) * (z < .95)
    aperto = .055 * np.clip((y - .85) / 1.2, 0, 1) ** 1.8 + (.022 + .030 * np.clip((z - .75) / .5, 0, 1)) * np.clip((-y - .9) / 1.1, 0, 1) ** 1.5
    lado = a - LARGO(z) - cava + aperto
    frente = y - FRENTE(z) + .055 * u ** 2 + .30 * u ** 6
    tras = -y - TRAS(z) + .035 * u ** 2 + .20 * u ** 7
    vidro = np.clip((y - .10) / .6, 0, 1) * .13 * (a / .7) ** 2
    capo = np.clip((y - .92) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.022 + .022 * capo) * (a / .65) ** 2.4
    topo = topo - .007 * capo * np.exp(-((a - .40 - .05 * np.clip(1.95 - y, 0, 1)) / .035) ** 2)      # vincos do capo
    topo = topo * np.where((y > .10) & (y < 1.0), .86, 1.0)
    return smax([smax([lado, topo], .075), smax([frente, tras, .165 - z], .03)], .045)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.026):
    X = np.arange(-d, .96, d); Y = np.arange(-2.17, 2.20, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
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
S = lambda px, py: ((610.5 - px) / 280, .9 + (361 - py) / 280)      # pontos lidos na vista de perfil (vidros)
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
def redondo(c, d, r=.35, n=8): return [(c[0] + d[0] * math.copysign(abs(math.cos(a)) ** r, math.cos(a)), c[1] + d[1] * math.copysign(abs(math.sin(a)) ** r, math.sin(a))) for a in [i * math.pi / 2 / n for i in range(4 * n)]]
# ---- vista de lado: quatro portas
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
JF = [S(*p) for p in ((409, 366), (402, 351), (428, 326), (480, 291), (540, 259), (588, 244), (640, 239), (651, 290), (667, 358), (560, 363))]; JT = [S(*p) for p in ((652, 239), (740, 238), (835, 241), (856, 247), (868, 258), (902, 322), (906, 338), (898, 347), (790, 353), (683, 358), (667, 290))]
VF = [S(*p) for p in ((421, 359), (436, 332), (484, 299), (543, 267), (590, 251), (633, 246), (643, 290), (658, 351), (560, 356))]; V1 = [S(*p) for p in ((660, 246), (740, 245), (792, 246), (838, 344), (790, 346), (691, 351), (675, 290))]; V2 = [S(*p) for p in ((800, 246), (832, 248), (850, 253), (862, 264), (895, 325), (897, 335), (891, 340), (847, 344))]
recorte('lado', JF, 'preto_brilhante'); recorte('lado', JT, 'preto_brilhante')
for q in (VF, V1, V2): recorte('lado', q, 'vidro', ('preto_brilhante',))
linha('lado', suave([(-.125, 1.372), (-.165, 1.20), (-.215, .97), (-.225, .80), (-.225, .56), (-.222, .40), (-.215, .295)], 3, False), .0055)
linha('lado', suave([(.850, .925), (.862, .80), (.865, .60), (.858, .44), (.845, .335), (.80, .300), (.60, .295), (.20, .295), (-.215, .295), (-.60, .295), (-.80, .300), (-.90, .335)], 3, False), .0055)
linha('lado', suave([(-.79, 1.366), (-.90, 1.31), (-1.02, 1.14), (-1.115, .985), (-1.145, .90), (-1.130, .80), (-1.07, .69), (-1.00, .575)], 3, False), .0055)
recorte('lado', [(EIXO - RP - .006, .165), (EIXO - RP - .012, .275), (.45, .262), (-.45, .262), (-EIXO + RP + .012, .275), (-EIXO + RP + .006, .165)], 'saia', ('pintura',)); recorte('lado', circulo(.945, .770, .026, 16, .017), 'luz_pisca_dir')
linha('lado', [(EIXO + RP - .01, .555), (1.72, .560), (1.84, .556)], .005); linha('lado', [(-EIXO - RP + .02, .600), (-1.62, .640), (-1.80, .660), (-1.97, .664)], .005)
# ---- frente
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
FAROL = suave([(.413, .600), (.418, .566), (.445, .556), (.58, .550), (.72, .552), (.95, .558), (.95, .738), (.72, .728), (.60, .726), (.47, .718), (.424, .706), (.413, .680)], 2); recorte('lado', suave([(1.860, .545), (1.838, .60), (1.832, .655), (1.822, .71), (1.835, .745), (2.3, .745), (2.3, .545)], 1), 'canto', ('pintura',), lambda c: c.x > .36, .02); recorte('frente', FAROL, 'farol_', ('canto',), None, .02)
recorte('frente', [(-.01, .578), (.396, .578), (.398, .640), (.396, .702), (.20, .710), (-.01, .712)], 'grelha', NOVA, FN)
linha('frente', suave([(-.01, .722), (.20, .720), (.42, .716), (.50, .728), (.60, .735), (.72, .738)], 3, False), .005, filtro=FN); linha('frente', [(-.01, .566), (.39, .566), (.42, .546), (.47, .540), (.60, .536), (.78, .540)], .004, filtro=FN)
if R32: recorte('frente', [(-.01, .222), (.335, .222), (.355, .238), (.345, .345), (.325, .362), (-.01, .362)], 'grelha_baixa', NOVA, FN); recorte('frente', [(.430, .236), (.630, .246), (.660, .262), (.672, .345), (.655, .360), (.432, .360), (.418, .345), (.415, .250)], 'grelha_baixa', NOVA, FN)
else:      # GTI: entrada de ar baixa e larga em tres partes, com farois de nevoeiro
    recorte('frente', [(-.01, .232), (.385, .232), (.400, .245), (.392, .335), (-.01, .335)], 'grelha_baixa', NOVA, FN); recorte('frente', [(.420, .245), (.640, .252), (.672, .266), (.668, .325), (.640, .338), (.412, .335)], 'grelha_baixa', NOVA, FN); linha('frente', [(-.01, .428), (.30, .428), (.60, .430), (.80, .434)], .005, filtro=FN)
recorte('frente', [(-.01, .10), (.95, .10), (.95, .182), (-.01, .182)], 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .75
recorte('cima', [(-.01, 1.045), (.25, 1.030), (.48, .985), (.64, .915), (.735, .815), (.690, .765), (.595, .845), (.45, .905), (.25, .945), (-.01, .960)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .970), (.25, .955), (.45, .912), (.600, .850), (.700, .765), (.668, .58), (.625, .37), (.590, .210), (.42, .240), (.20, .266), (-.01, .274)], 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .935), (.25, .920), (.44, .878), (.580, .818), (.668, .745), (.640, .58), (.598, .38), (.567, .242), (.42, .268), (.20, .293), (-.01, .300)], 'vidro', ('preto_brilhante',), CP)
linha('cima', suave([(.742, .86), (.768, 1.05), (.772, 1.25), (.762, 1.45), (.742, 1.65), (.725, 1.80), (.715, 1.89)], 4, False), .0055, filtro=CP)
# ---- traseira
TR = lambda c: c.y < -1.35
MALA = [(-.01, .652), (.470, .652), (.525, .676), (.548, .715), (.550, .892), (.716, .898), (.690, 1.00), (.645, 1.15), (.590, 1.335), (.560, 1.362), (-.01, 1.374)]
recorte('tras', MALA, 'mala', ('pintura',), TR); recorte('tras', [(-.01, .958), (.40, .960), (.610, .968), (.638, .985), (.636, 1.02), (.590, 1.16), (.545, 1.305), (.525, 1.335), (.48, 1.345), (-.01, 1.350)], 'preto_brilhante', ('mala',), TR)
recorte('tras', [(-.01, .992), (.40, .994), (.580, 1.000), (.600, 1.015), (.592, 1.05), (.555, 1.16), (.515, 1.285), (.495, 1.302), (.46, 1.310), (-.01, 1.314)], 'vidro', ('preto_brilhante',), TR)
recorte('lado', [(-1.600, .712), (-1.625, .745), (-1.672, .84), (-1.695, .872), (-1.720, .888), (-2.4, .888), (-2.4, .712)], 'luz_presenca', ('pintura',), TR, 0.0); recorte('tras', [(.5, .834), (.95, .834), (.95, .92), (.5, .92)], 'luz_travao', ('luz_presenca',), TR); recorte('tras', [(.5, .776), (.66, .776), (.66, .834), (.5, .834)], 'luz_marcha_atras', ('luz_presenca',), TR); recorte('tras', [(.66, .776), (.95, .776), (.95, .834), (.66, .834)], 'luz_pisca_dir', ('luz_presenca',), TR); recorte('lado', [(-1.600, .776), (-2.4, .776), (-2.4, .834), (-1.600, .834)], 'luz_pisca_dir', ('luz_presenca',), TR)
linha('tras', MALA[1:-1], .006, 'junta', ('pintura', 'mala', 'luz_travao', 'luz_presenca', 'luz_marcha_atras'), TR); linha('tras', [(-.01, .648), (.47, .648)], .008, 'junta', ('pintura', 'mala'), TR); linha('tras', [(.525, .682), (.64, .672)], .005, filtro=TR)
if R32: recorte('tras', [(-.01, .224), (.125, .224), (.125, .255), (-.01, .255)], 'grelha_baixa', NOVA, TR); recorte('tras', [(.150, .224), (.39, .226), (.38, .257), (.150, .255)], 'grelha_baixa', NOVA, TR); recorte('tras', [(.505 + .066 * math.cos(a), .236 + .062 * math.sin(a)) for a in [i * math.pi / 14 for i in range(28)]], 'grelha_baixa', ('pintura', 'junta', 'plastico'), TR); recorte('tras', [(.625, .240), (.76, .250), (.745, .285), (.630, .270)], 'grelha_baixa', NOVA, TR)
if not R32: linha('tras', [(-.01, .428), (.40, .428), (.80, .432)], .005, filtro=TR)
recorte('tras', [(-.01, .10), (.95, .10), (.95, .180), (-.01, .180)], 'plastico', ('pintura',), TR)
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
K.COR.update(pintura=((.012, .06, .32), .5, .30) if R32 else ((.42, .008, .010), .2, .28), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.018, .018, .019), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.36, .006, .007), 0, .1), luz_travao=((.36, .006, .007), 0, .1), luz_pisca_esq=((.15, .040, .018), 0, .12), luz_pisca_dir=((.15, .040, .018), 0, .12), luz_marcha_atras=((.13, .075, .072), 0, .12), jante=((.58, .59, .61), .7, .28), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.30, .31, .32), .6, .3), azul=((.01, .06, .35), .2, .3))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .14)
Z['pintura'] += Z.pop('mala') + Z.pop('canto', [])
for n in ('pintura', 'vidro', 'preto_brilhante', 'plastico', 'luz_presenca', 'luz_travao', 'luz_marcha_atras'): v, f, nn = zona(n); obj(n, v, f, n, nn)
relevo('junta', -.005, 'junta'); relevo('saia', .017, 'pintura'); relevo('grelha', -.035, 'junta', 'plastico'); relevo('grelha_baixa', -.05, 'junta', 'plastico')
relevo('farol_', -.045, 'farol_fundo', 'junta'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
v, f, nn = zona('luz_pisca_dir', .001)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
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
def barra(xs, z, h, d, m, saliente):      # friso horizontal que acompanha a frente
    K.loft([[(x, _acha(x, z + a, 1) + saliente + b, z + a) for a, b in ((-h, -d), (-h, 0), (-h * .4, .004), (h * .4, .004), (h, 0), (h, -d))] for x in xs], m, 0)
    if sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0: K.virar(K.NOVOS[-1])
for z, x1 in ((.612, .392), (.645, .394), (.678, .392)): barra([-x1 + 2 * x1 * i / 24 for i in range(25)], z, .0105, .03, 'pintura', -.004)
for s in (-1, 1):
    for x, z, r in ((.500, .628, .049), (.690, .640, .052)):      # maximos e xenon, com lente e aro
        y = _acha(x, z, 1) - .014; R = K.rot(-8, 0, -s * (6 + 70 * max(0, x - .52))); K.torno((s * x, y, z), [(-.040, .010), (-.036, r * .5), (-.022, r * .82), (0, r)], 'luz_medios', R, 32, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(0, r), (.004, r * 1.05), (0, r * 1.12)], 'cromado', R, 32, frente=False); K.torno((s * x, y - .024, z), [(.022, .0005), (.018, .014), (.008, .024), (0, .027)], 'espelho', R, 20, frente=False)
    for z in (.605, .665): y = _acha(.596, z, 1) - .020; K.torno((s * .596, y, z), [(-.018, .010), (0, .024), (.006, .018), (.008, .0005)], 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', K.rot(-8, 0, -s * 10), 24, frente=False)
    y = _acha(.590, .512, 1); K.caixa((s * .590, y - .004, .512), (.075, .020, .024), 'pintura', .006, K.rot(-20, 0, -s * 10))      # lava-farois
    for i in range(5 if R32 else 4):      # rede das entradas de ar
        z = (.240 if R32 else .248) + i * .025; K.tubo([(s * x, _acha(x, z, 1) - .022, z) for x in [q * (.335 if R32 else .385) / 8 for q in range(9)]], .003, 'plastico', 5); K.tubo([(s * x, _acha(x, z + .006, 1) - .022, z + .006) for x in [.425 + q * .23 / 6 for q in range(7)]], .003, 'plastico', 5)
    if not R32: y = _acha(.545, .292, 1) - .012; [K.torno((s * .545, y, .292), P, m, K.rot(0, 0, -s * 14), 28, frente=f) for P, m, f in (([(-.030, .012), (-.026, .026), (0, .036)], 'luz_medios', None), ([(0, .036), (.004, .040), (-.004, .045)], 'plastico', False), ([(-.001, .036), (.003, .0005)], 'farol_vidro', False))]      # nevoeiro
    # espelho na cor do carro
    zz = .955; x0 = _lado(.66, zz); K.loft([[(s * x, y + r * math.cos(a), z + r * .7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .02, .680, .940, .050), (x0 + .025, .668, .946, .042), (x0 + .060, .655, .958, .040))], 'plastico', 1, True)
    K.loft([[(s * x, max(.575, y + r * math.cos(a)), z + h * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in [i * math.pi / 6 for i in range(12)]] for x, y, z, r, h in ((x0 + .040, .642, .966, .045, .038), (x0 + .055, .638, .972, .070, .058), (x0 + .11, .632, .976, .085, .067), (x0 + .175, .624, .976, .078, .062), (x0 + .208, .614, .974, .050, .046), (x0 + .216, .610, .974, .030, .026))], 'pintura', 2, True)
    K.torno((s * (x0 + .125), .573, .974), [(0, .049), (.002, .0005)], 'espelho', Matrix.Diagonal((1.5, 1, 1.02, 1)), 28, frente=True)
    for y0 in (-.085, -.955):      # puxadores das duas portas
        z0 = .802; x0 = _lado(y0, z0); K.loft([[(s * (_lado(y0 + .052 * math.cos(a) * k, z0 + .036 * math.sin(a) * k) + d), y0 + .052 * math.cos(a) * k, z0 + .036 * math.sin(a) * k) for a in [i * math.pi / 10 for i in range(20)]] for k, d in ((1, .0015), (.85, .001), (.4, .0008), (.01, .0008))], 'junta', 0, False); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        K.loft([[(s * (x0 + d + e), y, z0 + .002 + h) for d, h in ((0, -.013), (.018, -.015), (.027, 0), (.018, .014), (0, .012))] for y, e in ((y0 - .088, -.012), (y0 - .070, .006), (y0, .010), (y0 + .060, .006), (y0 + .078, -.012))], 'pintura', 1, True)
    for ya, yb in ((-.205, .835), (-.905, -.240)):      # friso das portas, na cor do carro
        Y = [ya + (yb - ya) * i / 10 for i in range(11)]; K.loft([[(s * (_lado(y, .545 + h) + d * (0 if y in (Y[0], Y[-1]) else 1)), y, .545 + h) for h, d in ((-.024, 0), (-.018, .010), (.016, .010), (.021, 0))] for y in Y], 'pintura', 0); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
    K.torno((s * .22, 1.17, _cima(.22, 1.17)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False); K.ponteira(s * .505, -2.035, .236, .044, .16) if R32 else K.ponteira(-.505 + s * .040, -2.010, .158, .032, .30)
for x0, y0, x1, y1 in ((-.56, .885, .05, .955), (.03, .950, .58, .800)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y + .03 * math.sin(math.pi * i / 8), _cima(x, y + .03 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = -1.42; K.tubo([(0, y, _cima(0, y)), (0, y - .02, _cima(0, y) + .035), (0, y - .11, _cima(0, y) + .17)], .004, 'junta', 6); K.torno((0, y, _cima(0, y) + .006), [(-.016, .022), (.010, .016), (.022, .0005)], 'plastico', K.rot(90), 16)
K.tubo([(.03, _acha(0, .985, -1) - .014, .985), (.20, _acha(.20, 1.012, -1) - .014, 1.012), (.44, _acha(.44, 1.022, -1) - .012, 1.022)], .007, 'junta', 6); K.torno((.03, _acha(0, .975, -1) - .010, .978), [(-.022, .0005), (-.020, .022), (.012, .028)], 'plastico', None, 20)
# aba do R32 no fim do tejadilho, com a terceira luz de travao por baixo
sec = []
for i in range(13):
    x = -.570 + i * 1.14 / 12; k = 1 - .30 * abs(x / .57) ** 4; h = _cima(x, -1.42); zt = _cima(x, -1.52); y = -1.645 - .050 * k; sec.append([(x, -1.44, h - .004), (x, -1.48, h + .003), (x, -1.57, zt + .002), (x, y, zt - .014), (x, y + .004, zt - .032), (x, -1.57, zt - .042), (x, -1.50, zt - .03)])
K.loft(sec, 'pintura', 1, True); K.caixa((0, -1.640, _cima(0, -1.52) - .042), (.26, .022, .016), 'luz_travao', .003, K.rot(-10))
q = redondo((0, .792), (.085, .026), .5); K.loft([[(x * k, _acha(x * k, .792 + (z - .792) * k, -1) - d, .792 + (z - .792) * k) for x, z in q] for k, d in ((1, .001), (.94, .004), (.88, .001))], 'junta', 0, False); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) > 0 and K.virar(K.NOVOS[-1]); K.caixa((0, _acha(0, .800, -1) - .002, .798), (.115, .012, .018), 'pintura', .005)      # pega da mala
K.tubo([(_lado(y, z) - .0005, y, z) for y, z in circulo(-1.425, .825, .076, 32)], .0022, 'junta', 6, True)      # tampa do deposito, so do lado direito
def emblema(z, s, r):      # disco com aro e as duas letras
    y = _acha(0, z, s) + s * .004; T = K.rot(32) @ K.rot(0, 0, 180) if s > 0 else K.rot(-4)
    K.torno((0, y, z), [(.010, r), (-.004, r), (-.007, r * .95), (-.004, r * .87)], 'cromado', T, 40, frente=True); K.torno((0, y, z), [(-.0035, r * .88), (-.0042, .0005)], 'emblema', T, 32, frente=True)
    for P in ([(-.36, .74), (0, .10), (.36, .74)], [(-.76, .30), (-.38, -.70), (0, .0), (.38, -.70), (.76, .30)]): K.tubo([Vector((0, y, z)) + T.to_3x3() @ Vector((a * r, -.005, b * r)) for a, b in P], r * .075, 'cromado', 6)
NOME = 'R32' if R32 else 'GTI'; K.COR.update(emblema=((.012, .012, .014), .3, .25)); K.caixa((0, .02, .172), (1.36, 3.60, .012), 'junta', 0); emblema(.655, 1, .064); emblema(.885, -1, .052)
K.texto(NOME, (-.27, _acha(.27, .645, 1) + .009, .645), .028, 'cromado', K.rot(0, 0, 180), .006, .25); K.texto(NOME, (.40, _acha(.40, .845, -1) - .003, .845), .034, 'cromado', None, .005, .25)
b.free(); K.NOME = NOME; g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.445, 1, 0], [.500, -1, 0]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-21 + i * 222 / 24) for i in range(25)]; A = [(s * .82, e + (RP + .004) * math.cos(t), ZR + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .52, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.89, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .52, e, .32)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .75, e, .32))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
# ---- roda: 225/40 R18 com quinze raios no R32, 225/45 R17 com cinco raios duplos no GTI; a face de fora fica em +X
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .234 if R32 else .2185      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.104, J), (-.110, J + .030), (-.106, r * .955), (-.088, r), (.088, r), (.106, r * .955), (.110, J + .030), (.104, J)], 'pneu', R, 72, frente=False)
for q in (-.060, -.020, .020, .060): K.torno((q, 0, 0), [(-.004, r + .0006), (.004, r + .0006)], 'pneu_sulco', R, 72, frente=False)
K.torno((0, 0, 0), [(.106, J + .002), (.098, J - .006), (.080, J - .012), (-.095, J - .016)], 'jante_escura', R, 60, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
K.torno((0, 0, 0), [(.105, J + .003), (.111, J - .003), (.106, J - .013), (.090, J - .017)], 'jante', R, 60, frente=False); K.torno((0, 0, 0), [(.050, .078), (.078, .076), (.084, .068), (.080, .050), (.086, .038), (.090, .032), (.090, .0005)], 'jante', R, 40, frente=False); para_fora(2)
raios = [(i * 2 * math.pi / 15, .0105, .0082, .0085, .0125) for i in range(15)] if R32 else [(i * 2 * math.pi / 5 + q, .0150, .0125, .0125, .0165) for i in range(5) for q in (-.17, .17)]
for a, l0, l1, l2, l3 in raios:
    a += math.pi / 2; d = Vector((0, math.cos(a), math.sin(a))); n = Vector((0, -d.z, d.y)); K.loft([[d * t + n * l * u + Vector((h + e, 0, 0)) for u, e in ((-1, -.032), (-1, -.006), (-.5, 0), (.5, 0), (1, -.006), (1, -.032))] for t, l, h in ((.062, l0, .082), (.10, l1, .088), (.165, l2, .094), (J - .011, l3, .099))], 'jante', 1); para_fora()
for i in range(5): a = i * 2 * math.pi / 5 + math.pi / 2; K.torno((.078, .056 * math.cos(a), .056 * math.sin(a)), [(.0, .009), (.010, .008), (.010, .0005)], 'jante_escura', R, 6, frente=False)
K.torno((.0905, 0, 0), [(0, .027), (.001, .0005)], 'emblema', R, 24, frente=False); para_fora(); K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .165, 'azul') if R32 else K.travao(t, .152); inn = vazio('interior'); interiores.fazer('golf', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
