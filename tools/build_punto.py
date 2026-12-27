#!/usr/bin/env python3
"""Modela de raiz um Fiat Punto II (188) HGT 1.8 de 3 portas (carrocaria, jantes, luzes) e exporta-o no formato do jogo.
Uso: build_punto.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy e scikit-image)
Mesmo metodo do build_clio.py: um corpo implicito limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas, onde as janelas, luzes, portas e entradas de ar
sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y). Medidas da ficha publica (3,800 x 1,660 x 1,480 m; 2,460 m entre eixos) e proporcoes tiradas a olho de fotografias.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU = 1.230, .330, .292
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-1.95, 1.18), (-1.60, 1.31), (-1.42, 1.365), (-1.30, 1.392), (-1.065, 1.425), (-.828, 1.449), (-.59, 1.464), (-.39, 1.470), (-.19, 1.466), (-.035, 1.456), (.10, 1.437), (.28, 1.385), (.47, 1.295), (.66, 1.194), (.85, 1.090), (1.02, .994), (1.09, .968), (1.20, .945), (1.39, .910), (1.59, .862), (1.72, .818), (1.80, .782), (1.88, .738), (1.95, .685), (2.05, .60)])
FRENTE = curva([(.05, 1.80), (.17, 1.905), (.22, 1.940), (.30, 1.985), (.40, 2.010), (.47, 2.016), (.54, 2.012), (.566, 1.990), (.60, 1.968), (.664, 1.945), (.72, 1.918), (.80, 1.84), (.90, 1.65), (1.5, .90)])
TRAS = curva([(.05, 1.58), (.17, 1.66), (.22, 1.715), (.288, 1.755), (.40, 1.775), (.50, 1.780), (.575, 1.770), (.622, 1.735), (.66, 1.705), (.75, 1.690), (.842, 1.672), (.94, 1.642), (1.04, 1.592), (1.14, 1.520), (1.24, 1.440), (1.34, 1.352), (1.50, 1.20)])
LARGO = curva([(.05, .74), (.17, .790), (.24, .806), (.36, .822), (.50, .830), (.64, .829), (.76, .820), (.86, .804), (.94, .780), (1.05, .738), (1.20, .674), (1.32, .616), (1.45, .545), (1.55, .48)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .83
    cava = sum(.014 * np.exp(-((np.hypot(y - s * EIXO, z - .29) - RP - .02) / .07) ** 2) for s in (-1, 1)) * (z < .95)
    ombro = .008 * np.exp(-((z - (.655 + .05 * np.clip((.8 - y) / 2, 0, 1))) / .045) ** 2) * np.clip((1.2 - y) / .3, 0, 1) * np.clip((y + 1.5) / .4, 0, 1)      # vinco ao longo das portas
    aperto = .060 * np.clip((y - .75) / 1.2, 0, 1) ** 1.7 + (.030 + .045 * np.clip((z - .75) / .5, 0, 1)) * np.clip((-y - .6) / 1.0, 0, 1) ** 1.5
    lado = a - LARGO(z) - cava - ombro + aperto
    frente = y - FRENTE(z) + .060 * u ** 2 + .42 * u ** 6
    tras = -y - TRAS(z) + .040 * u ** 2 + .26 * u ** 7
    vidro = np.clip((y - .10) / .6, 0, 1) * .16 * (a / .7) ** 2
    capo = np.clip((y - .95) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.024 + .030 * capo) * (a / .6) ** 2.4
    topo = topo - .009 * capo * np.exp(-((a - .40 - .06 * np.clip(1.95 - y, 0, 1)) / .05) ** 2)      # vincos do capo, dos farois ao para-brisas
    topo = topo * np.where((y > .10) & (y < 1.06), .86, 1.0)
    return smax([smax([lado, topo], .080), smax([frente, tras, .165 - z], .03)], .05)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.026):
    X = np.arange(-d, .92, d); Y = np.arange(-1.95, 2.12, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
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
S = lambda px, py: (.13 + (512 - px) / 262, 1.095 + (230 - py) / 262); L_ = lambda px, py: ((547.5 - px) / 268.7, (521 - py) / 268.7)      # pontos lidos na vista de perfil: vidros (mais afastados) e chapa
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
# ---- vista de lado
for e in (EIXO, -EIXO): recorte('lado', circulo(e, .285, RP), 'cava')
VF = [(386, 281), (384, 262), (388, 240), (402, 220.5), (430, 199), (470, 177), (512, 167), (562, 164), (627, 163), (626, 202.5), (625, 267), (560, 271), (470, 277)]; VT = [(678, 169), (750, 169), (815, 174), (826, 181), (848, 220), (846, 234), (836, 240), (760, 248), (678, 256)]
recorte('lado', [S(*p) for p in ((379, 286), (378, 260), (383, 236), (398, 215.5), (427, 194), (468, 172), (511, 162), (562, 159), (658.5, 158), (658.5, 269), (560, 276), (470, 282))], 'preto_brilhante'); recorte('lado', [S(*p) for p in ((658.5, 159), (750, 162), (819, 168), (832, 177), (854, 219), (853, 236), (842, 246), (760, 255), (658.5, 264))], 'preto_brilhante')
recorte('lado', [S(*p) for p in VF], 'vidro', ('preto_brilhante',)); recorte('lado', [S(*p) for p in VT], 'vidro', ('preto_brilhante',)); linha('lado', [S(658.5, 151), S(658.5, 272)], .007, 'junta', ('pintura', 'preto_brilhante'))
linha('lado', [L_(*p) for p in ((341, 240), (331, 285), (324, 330), (325, 385), (329, 425), (333, 436), (343, 441), (480, 440), (618, 437), (636, 429), (648, 405), (656, 365), (659, 320), (659, 268))], .0055)
recorte('lado', [(EIXO - RP - .006, .165), (EIXO - RP - .012, .262), (0, .238), (-EIXO + RP + .012, .225), (-EIXO + RP + .006, .165)], 'saia', ('pintura',)); recorte('lado', circulo(*L_(287, 309), .021, 16, .017), 'luz_pisca_dir')
linha('lado', [(EIXO + RP - .01, .566), (1.62, .570), (1.73, .571)], .005); linha('lado', [(-EIXO - RP + .03, .605), (-1.60, .622), (-1.76, .622)], .005)
# ---- frente
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
FAROL = suave([(.415, .578), (.60, .579), (.76, .583), (.90, .586), (.90, .700), (.78, .700), (.70, .699), (.55, .693), (.430, .680)], 3); recorte('lado', [(1.690, .55), (1.682, .60), (1.660, .655), (1.635, .72), (2.1, .72), (2.1, .55)], 'canto', ('pintura',), lambda c: c.x > .36, .02); recorte('frente', FAROL, 'farol_', ('canto',), None, .02)
linha('frente', [(-.01, .571), (.41, .571), (.427, .684), (.55, .700), (.70, .706)], .005, filtro=FN); linha('frente', [(.41, .571), (.60, .571), (.775, .571)], .005, filtro=FN)
recorte('frente', [(-.01, .532), (.395, .530), (.398, .37), (.425, .300), (.485, .215), (-.01, .200)], 'moldura', NOVA, FN); recorte('frente', [(-.01, .518), (.335, .517), (.33, .487), (-.01, .485)], 'grelha_baixa', ('moldura',), FN); recorte('frente', [(-.01, .350), (.375, .350), (.405, .285), (.435, .225), (-.01, .215)], 'grelha_baixa', ('moldura',), FN)
for x in (.475, .545): recorte('frente', [(x, .345), (x + .026, .345), (x + .088, .262), (x + .060, .260)], 'grelha_baixa', NOVA, FN)
recorte('frente', [(-.01, .10), (.9, .10), (.9, .205), (.485, .212), (-.01, .197)], 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .75
recorte('cima', [(-.01, 1.115), (.25, 1.095), (.48, 1.030), (.62, .930), (.700, .80), (.652, .760), (.58, .845), (.44, .930), (.25, .990), (-.01, 1.005)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, 1.015), (.25, .998), (.45, .944), (.59, .855), (.662, .765), (.628, .58), (.578, .33), (.545, .180), (.42, .215), (.20, .245), (-.01, .252)], 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .980), (.25, .963), (.44, .910), (.572, .822), (.632, .745), (.602, .58), (.553, .345), (.523, .210), (.42, .243), (.20, .272), (-.01, .280)], 'vidro', ('preto_brilhante',), CP)
linha('cima', suave([(.722, .86), (.742, 1.05), (.743, 1.25), (.730, 1.45), (.705, 1.62), (.690, 1.74)], 4, False), .0055, filtro=CP)
# ---- traseira
TR = lambda c: c.y < -1.0
recorte('tras', [(-.01, .640), (.590, .640), (.606, .665), (.612, .80), (.612, .965), (.592, 1.08), (.555, 1.22), (.512, 1.352), (-.01, 1.366)], 'mala', ('pintura',), TR); recorte('tras', [(-.01, .972), (.30, .970), (.609, .966), (.590, 1.08), (.553, 1.22), (.511, 1.345), (.30, 1.352), (-.01, 1.354)], 'preto_brilhante', ('mala',), TR)
recorte('tras', [(-.01, 1.000), (.30, .998), (.50, .996), (.522, 1.008), (.520, 1.06), (.485, 1.20), (.455, 1.292), (.435, 1.310), (.25, 1.316), (-.01, 1.318)], 'vidro', ('preto_brilhante',), TR)
FT = [(-1.262, 1.372), (-1.335, 1.27), (-1.420, 1.15), (-1.500, 1.02), (-1.545, .93), (-1.590, .86), (-1.650, .800), (-1.95, .775), (-1.95, 1.45), (-1.262, 1.45)]; recorte('lado', FT, 'luz_travao', ('pintura',), TR, 0.0); recorte('tras', [(.4, .7), (.9, .7), (.9, .925), (.4, .925)], 'luz_presenca', ('luz_travao',), TR); recorte('tras', [(.4, .925), (.9, .925), (.9, 1.005), (.4, 1.005)], 'luz_marcha_atras', ('luz_travao',), TR); recorte('tras', [(.4, 1.005), (.9, 1.005), (.9, 1.085), (.4, 1.085)], 'luz_pisca_dir', ('luz_travao',), TR)
linha('tras', [(-.01, .637), (.592, .637), (.609, .662), (.615, .80), (.615, .965), (.595, 1.08), (.558, 1.22), (.514, 1.356)], .006, 'junta', ('pintura', 'mala', 'preto_brilhante', 'luz_travao', 'luz_presenca', 'luz_marcha_atras', 'luz_pisca_dir'), TR); linha('tras', [(-.01, .622), (.60, .622), (.86, .622)], .005, filtro=TR)
recorte('tras', [(-.01, .565), (.60, .562), (.79, .556), (.79, .495), (.60, .488), (.40, .486), (-.01, .484)], 'para_choques', NOVA, TR)
recorte('tras', [(.40, .312), (.60, .318), (.66, .306), (.585, .262), (.44, .286)], 'grelha_baixa', NOVA, TR); recorte('tras', [(-.01, .10), (.9, .10), (.9, .205), (-.01, .215)], 'plastico', ('pintura',), TR)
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
K.COR.update(pintura=((.72, .50, .015), .2, .30), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.018, .018, .019), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.42, .008, .008), 0, .1), luz_travao=((.42, .008, .008), 0, .1), luz_pisca_esq=((.75, .22, .01), 0, .15), luz_pisca_dir=((.75, .22, .01), 0, .15), luz_marcha_atras=((.75, .75, .75), 0, .12), jante=((.52, .53, .55), .7, .32), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), farol_fundo=((.05, .05, .053), .4, .3))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .14)
Z['pintura'] += Z.pop('mala') + Z.pop('canto', [])
for n in ('pintura', 'vidro', 'preto_brilhante', 'plastico', 'luz_presenca', 'luz_travao', 'luz_marcha_atras'): v, f, nn = zona(n); obj(n, v, f, n, nn)
relevo('junta', -.005, 'junta'); relevo('saia', .013, 'pintura'); relevo('moldura', -.006, 'plastico'); relevo('para_choques', .005, 'plastico'); relevo('grelha_baixa', -.045, 'junta', 'plastico')
relevo('farol_', -.045, 'farol_fundo', 'farol_fundo'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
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
for s in (-1, 1):
    for x, z, r, m in ((.520, .632, .042, 'luz_medios'), (.630, .636, .046, 'luz_medios')):      # farois duplos com aro cromado
        y = _acha(x, z, 1) - .012; R = K.rot(-6, 0, -s * (8 + 60 * max(0, x - .50))); K.torno((s * x, y, z), [(-.040, .010), (-.036, r * .5), (-.022, r * .82), (0, r)], m, R, 32, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(0, r), (.004, r * 1.05), (0, r * 1.12)], 'cromado', R, 32, frente=False); K.torno((s * x, y - .026, z), [(.018, .0005), (.016, .010), (0, .013)], 'cromado', R, 16, frente=False)
    y = _acha(.735, .64, 1) - .030; K.caixa((s * .722, y, .640), (.075, .012, .062), 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', .010, K.rot(-10, 0, -s * 42))
    for i in range(5):
        z = .235 + i * .024; X = [q * (.375 + .06 * (4 - i) / 4) / 8 for q in range(9)]; K.tubo([(s * x, _acha(x, z, 1) - .028, z) for x in X], .0035, 'plastico', 6)
    # espelho na cor do carro, com o braco preto
    zz = .985; x0 = _lado(.62, zz); K.loft([[(s * x, y + r * math.cos(a), z + r * .7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .02, .640, .955, .034), (x0 + .025, .632, .965, .032), (x0 + .062, .622, .985, .036))], 'plastico', 1, True)
    K.loft([[(s * x, max(.545, y + r * math.cos(a)), z + r * .80 * math.sin(a)) for a in [i * math.pi / 6 for i in range(12)]] for x, y, z, r in ((x0 + .050, .612, .990, .045), (x0 + .062, .606, .993, .068), (x0 + .11, .600, .998, .082), (x0 + .175, .592, .998, .078), (x0 + .215, .582, .996, .056), (x0 + .226, .578, .996, .030))], 'pintura', 2, True)
    K.torno((s * (x0 + .135), .543, .996), [(0, .047), (.002, .0005)], 'espelho', Matrix.Diagonal((1.45, 1, .98, 1)), 28, frente=True)
    x0 = _lado(*L_(612, 301)); y0, z0 = L_(612, 301); K.caixa((s * (x0 + .0005), y0, z0), (.010, .150, .058), 'junta', .005); K.loft([[(s * (x0 + .004 + d), y, z0 + .008 + h) for d, h in ((0, -.012), (.016, -.014), (.023, 0), (.015, .014), (0, .012))] for y, d in ((y0 - .076, 0), (y0 - .055, 0), (y0, 0), (y0 + .055, 0), (y0 + .076, 0))], 'pintura', 1, True)
    y1, z1 = L_(638, 316); K.torno((s * (_lado(y1, z1) + .002), y1, z1), [(-.004, .012), (.001, .011), (.001, .0005)], 'cromado', K.rot(0, 0, -s * 90), 16, frente=False)
    Y = [-.36 + i * .11 for i in range(11)]; K.loft([[(s * (_lado(y, .515 + h) + d), y, .515 - .0 + h) for h, d in ((-.022, 0), (-.018, .009), (.018, .009), (.022, 0))] for y in Y], 'plastico', 0); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
    K.torno((s * .20, _acha(.20, .915, 1) if 0 else 1.18, _cima(.20, 1.18)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False)
for x0, y0, x1, y1 in ((-.52, .92, .10, 1.0), (.10, .985, .60, .80)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y + .03 * math.sin(math.pi * i / 8), _cima(x, y + .03 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = .10; K.tubo([(0, y, _cima(0, y)), (0, y - .02, _cima(0, y) + .035), (0, y - .16, _cima(0, y) + .22)], .0028, 'junta', 6); K.torno((0, y, _cima(0, y) + .008), [(-.016, .020), (.010, .014), (.022, .0005)], 'plastico', K.rot(90), 16)
K.tubo([(.02, _acha(0, .955, -1) - .014, .955), (.20, _acha(.20, .985, -1) - .014, .985), (.45, _acha(.45, 1.005, -1) - .012, 1.005)], .007, 'junta', 6); K.torno((.02, _acha(0, .945, -1) - .010, .948), [(-.022, .0005), (-.020, .020), (.012, .026)], 'plastico', None, 20)
# aba no fim do tejadilho com a terceira luz de travao
sec = []
for i in range(13):
    x = -.505 + i * 1.01 / 12; k = 1 - .35 * abs(x / .505) ** 4; h = _cima(x, -1.22); y = -1.365 - .055 * k; zt = _cima(x, -1.30); sec.append([(x, -1.20, h - .004), (x, -1.24, h + .004), (x, -1.32, zt + .002), (x, y, zt - .020), (x, y + .004, zt - .036), (x, -1.32, zt - .040), (x, -1.26, zt - .03)])
K.loft(sec, 'pintura', 1, True); K.caixa((0, -1.385, _cima(0, -1.30) - .042), (.24, .022, .016), 'luz_travao', .003, K.rot(-10))
K.torno((0, _acha(0, .72, -1) - .001, .72), [(-.004, .0005), (-.004, .017), (.002, .020)], 'junta', None, 20)      # fechadura da mala
q = [(1.42 * -1 + .075 * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), .800 + .072 * math.copysign(abs(math.sin(a)) ** .6, math.sin(a))) for a in [i * math.pi / 14 for i in range(28)]]; K.tubo([(_lado(y, z) - .0005, y, z) for y, z in q], .0022, 'junta', 6, True)      # tampa do deposito, so do lado direito
def emblema(z, s, r=.036):      # disco azul com aro cromado
    y = _acha(0, z, s) + s * .002; R = K.rot(-28 if s > 0 else 0, 0, 0) if s > 0 else K.rot(-10); T = R if s < 0 else K.rot(28) ; T = T @ K.rot(0, 0, 180) if s > 0 else T
    K.torno((0, y, z), [(.004, r), (-.004, r), (-.006, r * .92), (-.004, r * .84)], 'cromado', T, 32, frente=True); K.torno((0, y, z), [(-.0042, r * .85), (-.0050, .0005)], 'emblema', T, 32, frente=True); K.texto('FIAT', Vector((0, y, z)) + T.to_3x3() @ Vector((0, -.0055, 0)), r * .52, 'cromado', T, .0015)
K.COR.update(pneu_sulco=((.004, .004, .004), 0, .9), emblema=((.02, .06, .30), .3, .25)); K.caixa((0, .06, .172), (1.30, 3.30, .012), 'junta', 0); emblema(.655, 1); emblema(.86, -1); K.texto('Punto', (-.45, _acha(.45, .705, -1) - .003, .705), .034, 'cromado', K.rot(-4, 0, 0), .004, .2); K.texto('HGT', (.47, _acha(.47, .705, -1) - .003, .705), .032, 'cromado', K.rot(-4, 0, 0), .004, .15)
K.ponteira(-.36, -1.80, .215, .038, .22)
b.free(); g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.418, 1, 0], [.405, -1, 0]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-28 + i * 236 / 24) for i in range(25)]; A = [(s * .82, e + (RP + .004) * math.cos(t), .285 + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .52, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.83, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .52, e, .30)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .75, e, .30))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
# ---- roda 185/55 R15 com jante de onze raios; a face de fora fica em +X
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .194      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.090, J), (-.093, r * .82), (-.086, r * .95), (-.070, r), (.070, r), (.086, r * .95), (.093, r * .82), (.090, J)], 'pneu', R, 64, frente=False)
for q in (-.050, -.017, .017, .050): K.torno((q, 0, 0), [(-.0035, r + .0006), (.0035, r + .0006)], 'pneu_sulco', R, 64, frente=False)
K.torno((0, 0, 0), [(.092, J + .002), (.086, J - .006), (.070, J - .012), (-.080, J - .016)], 'jante_escura', R, 56, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
K.torno((0, 0, 0), [(.091, J + .003), (.097, J - .003), (.092, J - .014), (.078, J - .018)], 'jante', R, 56, frente=False); K.torno((0, 0, 0), [(.040, .066), (.070, .064), (.076, .056), (.074, .040), (.080, .032), (.083, .026), (.083, .0005)], 'jante', R, 40, frente=False); para_fora(2)
for i in range(11):
    a = i * 2 * math.pi / 11 + math.pi / 2; d = Vector((0, math.cos(a), math.sin(a))); n = Vector((0, -d.z, d.y)); K.loft([[d * t + n * l * u + Vector((h + e, 0, 0)) for u, e in ((-1, -.030), (-1, -.006), (-.5, 0), (.5, 0), (1, -.006), (1, -.030))] for t, l, h in ((.050, .0125, .074), (.085, .0085, .078), (.135, .0080, .082), (J - .012, .0125, .086))], 'jante', 1); para_fora()
for i in range(4): a = i * math.pi / 2 + math.pi / 4; K.torno((.072, .049 * math.cos(a), .049 * math.sin(a)), [(.0, .009), (.010, .008), (.010, .0005)], 'jante_escura', R, 6, frente=False)
K.torno((.0835, 0, 0), [(0, .020), (.001, .0005)], 'emblema', R, 24, frente=False); para_fora(); K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .1285); inn = vazio('interior'); interiores.fazer('punto', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
