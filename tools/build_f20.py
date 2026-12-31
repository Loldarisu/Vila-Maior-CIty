#!/usr/bin/env python3
"""Modela de raiz um BMW 118d F20 de 2012 (cinco portas, motor N47), com jantes BBS LM de 18 polegadas e pneus 225/40, e exporta-o no formato do jogo.
Uso: build_f20.py saida.glb        (precisa de bpy, numpy, scipy, scikit-image e shapely)
O metodo e as pecas comuns estao em carroca.py. As curvas do corpo e os contornos foram medidos em fotografias do carro do dono do projeto e da Wikimedia, so vistas: a posicao das camaras
foi calculada com os mesmos pontos em oito fotografias, com a ficha publica por escala (4,324 x 1,765 m; 2,690 m entre eixos), e o erro ficou perto dos 5 mm.
As medidas estao na altura de serie; H e quanto este carro esta rebaixado. Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from carroca import *; import carroca as C
H = .038; EIXO, RP, PNEU, ZR = 1.345, .372, .3186, .330 - H
T = dict(
 TOPO=[(-2.3, 1.212),(-1.95, 1.322),(-1.76, 1.379),(-1.5, 1.418),(-1.2, 1.432),(-0.8, 1.45),(-0.4, 1.45),(-0.1, 1.426),(0.15, 1.371),(0.34, 1.298),(0.55, 1.183),(0.75, 1.065),(0.9, 1.0),(1.05, 0.989),(1.25, 0.971),(1.45, 0.943),(1.65, 0.904),(1.8, 0.852),(1.92, 0.799),(2.0, 0.779),(2.06, 0.761),(2.2, 0.628)],
 FRENTE=[(0.05, 1.95),(0.17, 2.045),(0.22, 2.085),(0.28, 2.108),(0.36, 2.118),(0.45, 2.118),(0.55, 2.1),(0.62, 2.082),(0.7, 2.07),(0.76, 2.07),(0.82, 2.005),(0.9, 1.809),(1.5, 0.902)],
 TRAS=[(0.05, 1.9),(0.17, 2.051),(0.26, 2.102),(0.35, 2.142),(0.45, 2.171),(0.55, 2.178),(0.64, 2.178),(0.69, 2.172),(0.72, 2.14),(0.76, 2.117),(0.85, 2.114),(0.93, 2.101),(0.97, 2.074),(1.0, 2.027),(1.05, 1.949),(1.15, 1.863),(1.25, 1.779),(1.35, 1.69),(1.55, 1.484)],
 L=[(-0.86, 0.74),(-0.72, 0.799),(-0.64, 0.826),(-0.57, 0.864),(-0.48, 0.873),(-0.36, 0.883),(-0.22, 0.892),(-0.1, 0.887),(-0.02, 0.881),(0.0, 0.869),(0.02, 0.85),(0.05, 0.83),(0.08, 0.802),(0.105, 0.786),(0.14, 0.769),(0.22, 0.726),(0.32, 0.671),(0.42, 0.614),(0.5, 0.546),(0.62, 0.42)],
 BF=[(0.17, 0.131),(0.4, 0.123),(0.6, 0.114),(0.75, 0.088)],
 BF6=[(0.17, 0.397),(0.4, 0.409),(0.6, 0.495),(0.75, 0.555)],
 BT=[(0.17, 0.061),(0.45, 0.06),(0.7, 0.06),(0.95, 0.065),(1.3, 0.058)],
 BT6=[(0.17, 0.315),(0.45, 0.286),(0.7, 0.279),(0.95, 0.305),(1.3, 0.174)],
 PLAN=[(-2.25, 0.113),(-1.9, 0.053),(-1.6, 0.018),(-1.2, 0.006),(-0.6, 0.002),(0, 0.002),(0.6, 0.006),(1.0, 0.013),(1.35, 0.015),(1.6, 0.029),(1.8, 0.058),(2.15, 0.13)],
 PLANO=[(-2.2, 0.074),(-1.75, 0.075),(-1.2, 0.052),(-0.7, 0.021),(-0.2, -0.008)],
 PLANV=[(-2.1, 0.102),(-1.6, 0.058),(-1.1, 0.017),(-0.5, -0.004),(0, -0.007),(0.4, -0.003),(0.8, -0.003)],
 ESC=[(0,.021),(1,.060),(2,.188),(3,.0)])
CV = {k: curva(v) for k, v in T.items()}; ESC = [q[1] for q in T['ESC']]
def zc(y): return np.interp(y, [-2.2, -1.73, -1.21, -.28, .75, 1.35, 1.9, 2.2], [.985, .972, .954, .908, .852, .815, .78, .76])      # altura do vinco que passa pelos puxadores
def monte(v, c, l): return np.exp(-((v - c) / l) ** 2)
def degrau(v, a, b): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def piso(y): return .200 + .050 * degrau(-y, 1.62, 1.76) + .040 * degrau(-y, 1.80, 2.15)      # altura a que a chapa acaba por baixo
def forma(x, y, z):
    z = z + H; a = np.abs(x); u = a / .875; ze = np.clip(z, .17, 1.3); t = z - zc(y); sob = np.clip((t - .10) / .12, 0, 1)
    lado = a - CV['L'](np.clip(t, -.86, .7)) + CV['PLANO'](np.clip(y, -2.2, -.2)) * np.clip((t + .30) / .28, 0, 1) * (1 - sob) + CV['PLAN'](np.clip(y, -2.4, 2.4)) * (1 - sob) + CV['PLANV'](np.clip(y, -2.4, 1.0)) * sob
    for s, g in ((1, .016), (-1, .020)): lado = lado - g * degrau(z, .26, .50) * monte(np.hypot(y - s * EIXO, z - .33) - .345, .02, .075) * (t < .05) * np.clip((t + .9) / .2, 0, 1)      # abas das rodas
    meio = np.exp(-(np.clip(np.abs(y - .22) - .45, 0, 9) / .28) ** 2); lado = lado + .010 * monte(t, -.075, .055) * np.exp(-((y + .35) / 1.0) ** 6) + .009 * monte(z, .43 + .05 * np.clip((-y - .2) / .6, 0, 1.6) ** 2, .060) * meio      # cova por baixo do vinco e no fundo das portas
    frente = y - CV['FRENTE'](z) + CV['BF'](ze) * u ** 2 + CV['BF6'](ze) * u ** 6
    frente = frente + .036 * degrau(a, .285, .43) * degrau(z, .298, .312) * (1 - degrau(z, .422, .434)) * (1 - degrau(a, .462, .475))      # cova das entradas de ar
    tras = -y - CV['TRAS'](z) + CV['BT'](ze) * u ** 2 + CV['BT6'](ze) * u ** 7
    xe = .30 + (np.clip(z, .47, .62) - .48) * 1.5; tras = tras - .013 * degrau(z, .622, .640) * (1 - degrau(z, .672, .715)) - .024 * np.clip((a - xe) / .12, 0, 1) * degrau(z, .440, .490) * (1 - degrau(a, .64, .86)) - .007 * degrau(z, .395, .43) * (1 - degrau(z, .43, .46)) * (1 - degrau(a, .55, .66))      # nicho da matricula e friso de baixo
    capo = np.clip((y - .90) / .2, 0, 1); vid = np.clip((y - .05) / .5, 0, 1) * (1 - capo)
    topo = z - CV['TOPO'](y + ESC[2] * vid * (a / .7) ** 2) + (ESC[0] * (1 - capo) + ESC[1] * capo) * (a / .65) ** 2.4 - .006 * capo * (1 - degrau(y, 1.45, 1.95)) * monte(a, .33 + .20 * np.clip((2.0 - y) / 1.1, 0, 1), .075); topo = topo * (1 - .12 * degrau(y, -.05, .20) * (1 - degrau(y, .72, 1.02)))
    return smax([smax([lado, topo], .075), smax([frente, tras, piso(y) - z], .03)], .045)
corpo(forma, EIXO, RP, ZR, d=.0230)
def procura(pt, a, c):      # onde a reta pt(t) sai do corpo, entre a (dentro) e c (fora). As de carroca.py param nos 2,10 m e este carro e mais comprido
    for _ in range(4): s = np.linspace(a, c, 33); d = forma(*pt(s)) >= 0; i = int(np.argmax(d)) if d.any() else 32; a, c = s[max(i - 1, 0)], s[i]
    return float(a)
def _acha(x, z, s): return procura(lambda t: (np.full(33, abs(x)), t, np.full(33, z)), 0.0, 2.4 * s)
def _lado(y, z): return procura(lambda t: (t, np.full(33, y), np.full(33, z)), 0.0, 1.0)
def _cima(x, y): return procura(lambda t: (np.full(33, abs(x)), np.full(33, y), t), .4, 1.6)
C._acha, C._lado, C._cima = _acha, _lado, _cima; from carroca import _vira
b = C.b
def virados(): b.normal_update(); g_ = list(b.faces); N_ = grad(np.array([tuple(f.calc_center_median()) for f in g_])); return [f for f, n in zip(g_, N_) if f.normal.dot(Vector(n)) <= 0.0]
bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0065); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=.0015)      # triangulos minusculos da malha de base: alguns ficavam virados ao contrario e abriam furos nos vidros
for v in b.verts: v.co.x = 0.0 if abs(v.co.x) < .004 else v.co.x
for _ in range(6):
    L_ = virados()
    if not L_: break
    for f in L_:
        if f.is_valid: e = min(f.edges, key=lambda e: e.calc_length()); bmesh.ops.collapse(b, edges=[e], uvs=False)
print('faces viradas na malha de base:', len(virados()))
# ---- recorte visto de um angulo qualquer (graus a partir da frente, para o lado direito): os farois e os farolins dobram a esquina
def eixos(g): g = math.radians(g); return np.array([math.cos(g), -math.sin(g), 0.0]), np.array([math.sin(g), math.cos(g), 0.0])
def obliquo(g, P, nome, so=('pintura',), lim=.05):
    U, D = eixos(g)
    if nome not in C.NOMES: C.NOMES.append(nome)
    zona = {f for f in b.faces if f.normal.dot(Vector(D)) > lim}; pu = lambda c: (c.x * U[0] + c.y * U[1], c.z); us = [p[0] for p in P]; zs = [p[1] for p in P]; zona = {f for f in zona if min(us) - .04 < pu(f.calc_center_median())[0] < max(us) + .04 and min(zs) - .04 < f.calc_center_median().z < max(zs) + .04}
    for p, q in zip(P, P[1:] + P[:1]):
        L = math.dist(p, q)
        if L < 1e-6: continue
        g = []
        for f in zona:
            c = [pu(v.co) for v in f.verts]
            if max(v[0] for v in c) >= min(p[0], q[0]) - 1e-4 and min(v[0] for v in c) <= max(p[0], q[0]) + 1e-4 and max(v[1] for v in c) >= min(p[1], q[1]) - 1e-4 and min(v[1] for v in c) <= max(p[1], q[1]) + 1e-4: g.append(f)
        if not g: continue
        n = -(q[1] - p[1]) / L * U + (q[0] - p[0]) / L * np.array([0, 0, 1.0]); co = p[0] * U + np.array([0, 0, p[1]])
        zona -= set(g); r = bmesh.ops.bisect_plane(b, geom=list({x for f in g for x in list(f.verts) + list(f.edges)}) + g, plane_co=Vector(co), plane_no=Vector(n), dist=1e-5); novas = [f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)]; [f.normal_update() for f in novas]; zona.update(novas)
    k = C.NOMES.index(nome); n = 0
    for f in zona:
        if f.is_valid and dentro(pu(f.calc_center_median()), P) and C.NOMES[f[C.CAMADA]] in so: f[C.CAMADA] = k; n += 1
    if not n: print('AVISO: recorte vazio', nome)
def pousa(g, u, z, fundo=0.0):      # ponto da carrocaria visto do angulo g em (u, z), 'fundo' metros para dentro
    U, D = eixos(g); a, c = -2.6, 2.6; o = u * U + np.array([0, 0, z])
    s = np.linspace(c, a, 1200); q = o + D * s[:, None]; F_ = forma(*q.T); i = int(np.argmax(F_ < 0)); a, c = s[i], s[i - 1]
    for _ in range(25):
        m = (a + c) / 2
        if forma(*(np.array([o + D * m]).T))[0] < 0: a = m
        else: c = m
    return Vector(o + D * (a - fundo))
def bx(P): return [(p[0], p[1] - H) for p in P]      # da altura de serie para a deste carro
def vinco(vista, P, desvios):      # so parte as faces ao longo de uma linha, para a aresta sair direita
    (i, j), e, s = C.VISTA[vista]; lo, hi = min(p[1] for p in P) + min(desvios) - .03, max(p[1] for p in P) + max(desvios) + .03; Zn = {f for f in b.faces if f.normal[e] * s > .1 and lo < f.calc_center_median()[j] < hi}
    for d in desvios:
        for p, q in zip(P, P[1:]):
            p, q = (p[0], p[1] + d), (q[0], q[1] + d); L = math.dist(p, q); g = []
            for f in Zn:
                c = [v.co for v in f.verts]
                if max(v[i] for v in c) >= min(p[0], q[0]) - 1e-4 and min(v[i] for v in c) <= max(p[0], q[0]) + 1e-4 and max(v[j] for v in c) >= min(p[1], q[1]) - 1e-4 and min(v[j] for v in c) <= max(p[1], q[1]) + 1e-4: g.append(f)
            if g: co = Vector((0, 0, 0)); co[i], co[j] = p; no = Vector((0, 0, 0)); no[i], no[j] = -(q[1] - p[1]) / L, (q[0] - p[0]) / L; Zn -= set(g); r = bmesh.ops.bisect_plane(b, geom=list({x for f in g for x in list(f.verts) + list(f.edges)}) + g, plane_co=co, plane_no=no, dist=1e-5); Zn.update(f for f in r['geom'] if isinstance(f, bmesh.types.BMFace))
vinco('lado', [(y, float(zc(y)) - H) for y in np.linspace(-1.70, 1.25, 16)], (-.03, -.016, -.006, .003, .012, .024, .045))
vinco('tras', [(0, .965 - H), (.62, .965 - H)], (-.022, -.010, .0, .010, .022, .038)); vinco('tras', [(0, .69 - H), (.84, .69 - H)], (-.255, -.24, -.225, -.21, -.09, -.068, -.062, -.056, -.050, -.044, -.012, 0, .012, .024)); vinco('frente', [(.27, .30 - H), (.50, .30 - H)], (-.004, .0, .004, .008, .013, .060, .121, .126, .131, .136))
for x0 in (.285, .32, .35, .38, .41, .44, .465): vinco('frente', [(x0, .29 - H), (x0, .44 - H)], (0,))
for k in (-.004, .004, .116, .124): vinco('tras', [(.285 + k, .470 - H), (.51 + k, .620 - H)], (0,))
PB = .012; nivel = lambda v: v.co.z - (float(piso(v.co.y)) - H + PB); mexido = set()
for e in [e for e in b.edges if nivel(e.verts[0]) * nivel(e.verts[1]) < 0]:      # a orla de baixo da chapa fica numa linha limpa: o canto mais perto de cada aresta vai para cima dela
    p, q = e.verts; g0, g1 = nivel(p), nivel(q)
    if g0 * g1 >= -1e-12: continue
    k = g0 / (g0 - g1); alvo = p.co.lerp(q.co, k); v = p if k < .5 else q
    if v in mexido: v = q if v is p else p
    if v not in mexido: v.co = alvo; mexido.add(v)
b.normal_update()
# ---- vista de lado: portas e vidros
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP, 56), 'cava')
JAN = bx([(.640, .982), (.566, 1.030), (.452, 1.122), (.318, 1.212), (.183, 1.287), (.087, 1.326), (-.010, 1.352), (-.100, 1.366), (-.200, 1.376), (-.313, 1.384), (-.467, 1.390), (-.594, 1.391), (-.734, 1.386), (-.873, 1.374), (-1.012, 1.354), (-1.152, 1.327), (-1.264, 1.300), (-1.348, 1.272), (-1.403, 1.238), (-1.424, 1.200), (-1.418, 1.154), (-1.390, 1.099), (-1.343, 1.034), (-1.325, 1.027), (-1.141, 1.026), (-.863, 1.020), (-.588, 1.013), (-.370, 1.008), (-.044, .999), (.344, .987)])
VD = encolher(JAN, .023)
recorte('lado', JAN, 'preto_brilhante', filtro=lambda c: c.z > .90)
def fatia(P, lados):      # corta um contorno por retas (ponto, ponto): fica a parte a esquerda de cada uma
    from shapely.geometry import Polygon
    q = Polygon(P)
    for (x0, y0), (x1, y1) in lados: d = np.array([x1 - x0, y1 - y0]) / math.dist((x0, y0), (x1, y1)); n = np.array([-d[1], d[0]]); A = np.array([x0, y0]) - d * 5; B_ = np.array([x1, y1]) + d * 5; q = q.intersection(Polygon([A, B_, B_ + n * 5, A + n * 5]))
    return cantos(list(q.exterior.coords)[:-1], .010, 3)
R1 = [(-.281, .93), (-.368, 1.31)]; R2 = [(-.476, .93), (-.525, 1.31)]; R3 = [(-1.005, .93), (-1.041, 1.29)]; R4 = [(-1.036, .93), (-1.072, 1.29)]; R0 = [(.500, .93), (.500, 1.31)]
for L in ([R1[::-1], R0], [R3[::-1], R2], [R4]): recorte('lado', fatia(VD, L), 'vidro', ('preto_brilhante',))
linha('lado', bx(suave([(.641, .983), (.660, .960), (.690, .935), (.717, .902), (.738, .855), (.745, .775), (.747, .681), (.745, .585), (.737, .473), (.713, .314)], 4, False)), .0050)
linha('lado', bx(suave([(-.374, 1.005), (-.350, .955), (-.335, .926), (-.307, .820), (-.297, .700), (-.299, .534), (-.312, .330)], 4, False)), .0050); linha('lado', bx([(-.374, 1.005), (-.403, 1.170), (-.455, 1.392)]), .007, so=('preto_brilhante',))
linha('lado', bx(suave([(-1.337, 1.028), (-1.275, .938), (-1.227, .857), (-1.130, .724), (-1.052, .628), (-.991, .543), (-.943, .457), (-.910, .399)], 4, False)), .0050)
SOL = bx([(.976, .310), (.713, .311), (.367, .315), (-.130, .325), (-.312, .329), (-.475, .335), (-.611, .349), (-.746, .367), (-.881, .393), (-.976, .418)]); linha('lado', SOL, .0050)
linha('lado', bx([(1.600, .749), (1.545, .704), (1.480, .640)]), .0045); linha('lado', bx(suave([(-1.580, .614), (-1.691, .651), (-1.785, .690), (-1.854, .728), (-1.892, .770)], 3, False)), .0045)
# ---- farol: contorno medido em duas fotografias
FAROL = bx([(-.984, .684), (-.933, .720), (-.890, .738), (-.832, .751), (-.758, .761), (-.682, .770), (-.628, .775), (-.547, .780), (-.480, .780), (-.450, .775), (-.419, .763), (-.389, .745), (-.403, .722), (-.433, .690), (-.466, .660), (-.507, .632), (-.543, .612), (-.580, .599), (-.625, .593), (-.670, .592), (-.715, .595), (-.765, .602), (-.814, .613), (-.861, .627), (-.905, .644), (-.945, .664)])
FAR = [FAROL[0]] + suave(FAROL[1:11], 3, False) + suave(FAROL[11:] + [FAROL[0]], 3, False)[:-1]; obliquo(40, FAR, 'aro_farol'); FD = encolher(FAR, .0065); obliquo(40, FD, 'farol_', ('aro_farol',))
# ---- frente
FN = lambda c: c.y > 1.2; NOVA = ('pintura', 'junta')
RIM = bx(suave([(.012, .675), (.017, .706), (.044, .721), (.110, .727), (.190, .728), (.262, .725), (.305, .714), (.320, .688), (.318, .645), (.311, .602), (.296, .564), (.262, .545), (.200, .537), (.130, .536), (.062, .542), (.024, .562), (.012, .608)], 3)); recorte('frente', RIM, 'grelha', NOVA, FN)
linha('frente', bx(suave([(-.01, .793), (.110, .7925), (.201, .789), (.355, .782), (.451, .771), (.510, .762), (.552, .748)], 5, False)), .0050, 'junta', ('pintura', 'aro_farol'), filtro=FN)
recorte('frente', cantos(bx([(.452, .428), (.583, .430), (.705, .426), (.732, .414), (.740, .382), (.736, .332), (.724, .314), (.625, .307), (.490, .303), (.455, .328), (.436, .378)]), .012, 3), 'grelha_lado', NOVA, FN)
recorte('frente', cantos(bx([(-.01, .353), (.247, .348), (.300, .336), (.345, .303), (.119, .289), (-.01, .289)]), .008, 3), 'grelha_baixa', NOVA, FN); recorte('frente', cantos(bx([(-.01, .270), (.250, .271), (.360, .274), (.384, .254), (.300, .240), (-.01, .238)]), .008, 3), 'grelha_baixa', NOVA, FN)
recorte('frente', bx([(-.01, .10), (.440, .10), (.375, .246), (.300, .237), (-.01, .235)]), 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .66
recorte('cima', suave([(-.01, .925), (.20, .915), (.42, .880), (.57, .828), (.665, .768), (.712, .722)], 5, False) + [(.700, .660), (.58, .690), (.45, .755), (.25, .800), (-.01, .820)], 'plastico', ('pintura',), CP)
BR = [(-.01, .888), (.20, .872), (.454, .822), (.612, .768), (.706, .702), (.676, .516), (.648, .350), (.592, .206), (.560, .180), (.480, .167), (.255, .152), (-.01, .148)]
recorte('cima', BR, 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', encolher([(-.5, .888), (-.5, .148)][:0] + BR[1:-1] + [(-.2, .148), (-.2, .888)], .024), 'vidro', ('preto_brilhante',), CP)
linha('cima', suave([(.700, 1.808), (.709, 1.734), (.716, 1.600), (.720, 1.391), (.728, 1.150), (.745, 1.000), (.763, .910), (.767, .850), (.755, .785), (.728, .720)], 5, False), .0050, filtro=CP)
# ---- traseira
TR = lambda c: c.y < -1.35
FTL = bx([(.686, .971), (.703, .984), (.758, 1.002), (.810, 1.010), (.850, 1.011), (.927, 1.002), (1.012, .986), (1.052, .977), (1.067, .966), (1.071, .948), (1.067, .905), (1.061, .860), (1.051, .812), (1.040, .780), (1.024, .765), (.985, .760), (.920, .758), (.862, .759), (.824, .763), (.797, .778), (.770, .806), (.742, .850), (.713, .903), (.695, .940)])
FTL = suave(FTL, 3); obliquo(135, FTL, 'borda_t', lim=0.0); FT = encolher(FTL, .005); obliquo(135, FT, 'farolim', ('borda_t',), 0.0)
def bloco(P, nome, r=.005): obliquo(135, cantos(bx(P), r, 2), nome, ('farolim',), 0.0)
bloco([(1.040, .966), (.930, .984), (.800, .990), (.770, .978), (.800, .936), (1.043, .934)], 'pisca'); bloco([(1.050, .926), (.880, .928), (.866, .917), (.880, .907), (1.047, .906)], 'faixa_clara')
bloco([(1.030, .898), (.862, .901), (.832, .926), (.790, .926), (.772, .906), (.792, .853), (.806, .843), (1.022, .846)], 'luz_travao'); bloco([(.762, .930), (.706, .944), (.714, .918), (.758, .846), (.776, .834), (.792, .836), (.768, .880)], 'luz_presenca'); bloco([(1.022, .8405), (.810, .8385), (.806, .8335), (1.021, .8335)], 'luz_presenca', .001)
bloco([(1.022, .816), (.822, .817), (.832, .795), (.856, .784), (1.006, .783), (1.016, .792)], 'luz_marcha_atras')
MB = [(-.01, .698), (.184, .699), (.413, .7015), (.482, .705), (.530, .717), (.566, .745), (.587, .778)]; linha('tras', bx(suave(MB, 5, False)), .0065, 'junta', ('pintura', 'borda_t'), TR); linha('tras', bx([(.698, 1.006), (.676, 1.030), (.655, 1.050)]), .0050, 'junta', ('pintura', 'borda_t'), TR)
linha('lado', bx([(-1.575, 1.400), (-1.572, 1.360), (-1.580, 1.320), (-1.640, 1.250), (-1.730, 1.155), (-1.800, 1.070)]), .0050, filtro=lambda c: c.z > .98 and TR(c))
recorte('tras', cantos(bx([(-.45, 1.052), (.590, 1.050), (.655, 1.050), (.673, 1.072), (.663, 1.152), (.604, 1.285), (.545, 1.318), (.406, 1.342), (.195, 1.354), (-.45, 1.357)]), .02, 4), 'preto_brilhante', ('pintura', 'junta'), TR); recorte('tras', cantos(bx([(-.45, 1.066), (.590, 1.064), (.638, 1.066), (.658, 1.086), (.648, 1.152), (.592, 1.270), (.540, 1.304), (.406, 1.328), (.195, 1.340), (-.45, 1.343)]), .03, 5), 'vidro', ('preto_brilhante',), TR)
linha('tras', bx([(-.01, .428), (.391, .429), (.560, .431), (.622, .427), (.648, .404), (.672, .290)]), .0032, filtro=TR)
# ---- os cortes acabam em cima da superficie verdadeira
b.verts.ensure_lookup_table(); V = np.array([tuple(v.co) for v in b.verts]); meio_ = np.abs(V[:, 0]) < 1e-4
for _ in range(2): g = grad(V); V -= g * (forma(*V.T) / np.maximum((g * g).sum(1), .2))[:, None]; V[meio_, 0] = 0
for v, p in zip(b.verts, V): v.co = p
for _ in range(3):      # lascas de pintura que os cortes deixaram por marcar no meio de outra peca: ficam da cor de quem as rodeia
    for f in [f for f in b.faces if C.NOMES[f[C.CAMADA]] in ('pintura', 'farolim') and f.calc_area() < 6e-5]:
        g = {}
        for e in f.edges:
            for q in e.link_faces:
                if q is not f: g[q[C.CAMADA]] = g.get(q[C.CAMADA], 0) + e.calc_length()
        if g and max(g.values()) > .9 * sum(g.values()): f[C.CAMADA] = max(g, key=g.get)
C.NOMES.append('por_baixo')
for f in b.faces:
    if max(nivel(v) for v in f.verts) < .0008 and C.NOMES[f[C.CAMADA]] != 'cava': f[C.CAMADA] = C.NOMES.index('por_baixo')
print('faces viradas depois dos cortes:', [(C.NOMES[f[C.CAMADA]], round(f.calc_area() * 1e6, 1)) for f in virados() if f.calc_area() > 2e-7 and C.NOMES[f[C.CAMADA]] not in ('cava', 'por_baixo')][:20])
montar()
K.COR.update(pintura=((.13, .14, .15), .6, .30), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.016, .016, .017), 0, .55), friso=((.030, .030, .032), .55, .28), farol_vidro=((.6, .63, .66), 0, .03), farolim_vidro=((.16, .002, .005), 0, .03), luz_medios=((.10, .11, .125), .3, .05), luz_dia=((.80, .83, .86), .1, .15), luz_presenca=((.50, .008, .012), 0, .08), luz_travao=((.42, .004, .008), 0, .10), farolim=((.10, .002, .004), 0, .06), faixa_clara=((.42, .40, .40), .35, .12),
    luz_pisca_esq=((.26, .010, .008), 0, .1), luz_pisca_dir=((.26, .010, .008), 0, .1), luz_marcha_atras=((.50, .48, .47), .2, .12), farol_fundo=((.022, .023, .025), .3, .35), farol_prata=((.70, .72, .75), .85, .16), jante=((.50, .505, .515), .85, .27), jante_polida=((.88, .88, .89), 1, .07), jante_lado=((.13, .13, .135), .7, .40), jante_escura=((.05, .05, .053), .5, .4), jante_porca=((.30, .30, .31), .9, .3),
    pneu=((.014, .014, .014), 0, .82), pneu_sulco=((.004, .004, .004), 0, .9), azul_e=((.010, .13, .48), .1, .3), branco_e=((.80, .81, .82), .1, .3), emblema=((.010, .010, .012), .2, .25), fundo_chapa=((.10, .10, .105), 0, .95))
lente('farol_vidro', .10); lente('farolim_vidro', .28)
une('friso_b', 'borda_t'); une('plastico', 'aro_farol')
lisas('pintura', 'preto_brilhante', 'plastico', 'vidro'); v, f, nn = zona('por_baixo'); obj('por_baixo', v, f, 'junta', nn); Z['junta_f'] = Z.pop('friso_b'); v, f, nn = zona('junta_f'); obj('borda_t', v, f, 'junta', nn)
relevo('junta', -.007, 'junta'); relevo('grelha', -.060, 'junta', 'plastico'); relevo('grelha_baixa', -.060, 'junta', 'plastico'); relevo('grelha_lado', -.045, 'junta', 'plastico')
# farolim: cada bloco a sua profundidade, com um vidro vermelho por cima
TUDO = [q for n in ('farolim', 'pisca', 'faixa_clara', 'luz_travao', 'luz_presenca', 'luz_marcha_atras') for q in Z[n]]
relevo('farolim', -.006, 'farolim'); relevo('faixa_clara', -.010, 'faixa_clara', 'farolim'); relevo('luz_travao', -.014, 'luz_travao', 'farolim'); relevo('luz_presenca', -.009, 'luz_presenca', 'farolim'); relevo('luz_marcha_atras', -.012, 'luz_marcha_atras', 'farolim')
v, f, nn = zona('pisca', -.012); v0, _, _ = zona('pisca'); k = len(v); obj('pisca_b', np.concatenate([v, v0]), [(d, a, a + k, d + k) for a, d in bordo(f)], 'farolim')
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
Z['cobre_t'] = TUDO; v, f, nn = zona('cobre_t', .0012); obj('farolim_vidro', v, f, 'farolim_vidro', nn)
v0, f, nn = zona('farol_'); v1 = v0 + np.c_[np.sign(v0[:, 0]) * -.035, np.full(len(v0), -.130), np.full(len(v0), .004)]; obj('farol_', v1, f, 'farol_fundo', nn); B_ = bordo(f); k = len(v0); obj('farol_b', np.concatenate([v1, v0]), [(d, a, a + k, d + k)[::1] for a, d in B_], 'farol_fundo'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
for n in ('pintura', 'plastico', 'junta', 'preto_brilhante'):      # avesso da chapa a volta do habitaculo, para as frinchas nao deixarem ver a rua por dentro
    v, f, nn = zona(n, -.013); f = [q[::-1] for q in f if min(v[i][2] for i in q) > .90 and v[q[0]][1] < .74]; obj('avesso', v, f, 'fundo_chapa', -nn) if f else None
def para(d): _vira(lambda n: n.dot(Vector(d)))
def cont(P, s, d, r, m, fecha=True, seg=8): K.tubo([(x, _acha(x, z, s) + s * d, z) for x, z in P], r, m, seg, fecha)
def fita(g, A, B, fa, fb, m):      # tira entre dois contornos vistos do angulo g, a profundidades fa e fb; dos dois lados do carro
    U, D = eixos(g); a = [pousa(g, *p, fa) for p in A]; c = [pousa(g, *p, fb) for p in B]
    for s in (1, -1): n = len(a); K.malha('fita', [(s * p.x, p.y, p.z) for p in a + c], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], m, True); para((s * D[0], D[1], .2))
# ---- farol por dentro: pestana clara em cima, moldura prateada em baixo, dois projetores com aneis
cima_ = suave(FAROL[1:12], 4, False); baixo_ = suave([FAROL[0]] + FAROL[:12:-1], 4, False)
puxa = lambda P, d: [(u, z + d) for u, z in P]
fita(40, puxa(cima_, -.009), puxa(cima_, -.030), .010, .016, 'farol_prata'); fita(40, puxa(cima_, -.030), puxa(cima_, -.034), .016, .060, 'farol_fundo')
fita(40, puxa(baixo_[5:47], .009), puxa(baixo_[5:47], .023), .014, .030, 'farol_prata'); fita(40, puxa(baixo_[5:47], .023), puxa(baixo_[5:47], .029), .030, .070, 'farol_fundo')
def anel(c, R, r, t, m, a0=0, a1=360): K.tubo([Vector(c) + R.to_3x3() @ Vector((r * math.cos(a), 0, r * math.sin(a))) for a in [math.radians(a0 + (a1 - a0) * i / 40) for i in range(40 if a1 - a0 >= 360 else 41)]], t, m, 8, a1 - a0 >= 360)
for s in (-1, 1):
    for x, y, z, r, g in ((.686, 1.800, .678, .054, 14), (.548, 1.908, .690, .038, 10)):
        c = (s * x, y - .006, z - H); R = K.rot(0, 0, -s * g)
        K.torno(c, [(-.050, r * .62), (-.012, r * .80), (.004, r * .90), (.010, r * .98), (.004, r * 1.08), (-.045, r * 1.12)], 'farol_prata', R, 40, frente=False); para((s * .25, 1, 0))
        anel(Vector(c) + Vector((0, .010, 0)), R, r * .99, .0042, 'luz_dia')
        K.torno(c, [(-.006, .0005), (-.008, r * .22), (-.014, r * .44), (-.026, r * .60), (-.042, r * .66)], 'luz_medios', R, 32, frente=False); para((0, 1, 0))
        K.torno(c, [(-.030, r * .64), (-.028, r * .82)], 'preto_brilhante', R, 32, frente=False); para((0, 1, 0))
    for i in range(7):      # canelado escuro no canto de fora
        u = -.500 + i * .013; p0 = pousa(40, u, .668 - H + i * -.002, .040); K.tubo([p0 * 1 if s > 0 else Vector((-p0.x, p0.y, p0.z)), (lambda q: q if s > 0 else Vector((-q.x, q.y, q.z)))(pousa(40, u + .004, .738 - H, .040))], .0032, 'preto_brilhante', 6)
    # ---- rins: aro e laminas ao alto
    cont([(s * x, z) for x, z in encolher(RIM, .003)], 1, .0022, .0046, 'cromado'); cont([(s * x, z) for x, z in encolher(RIM, .009)], 1, -.004, .0046, 'preto_brilhante', seg=6)
    DR = encolher(RIM, .008)
    for i in range(9):
        x = .046 + i * .0300; zz = [z for z in np.linspace(.49, .70, 120) if dentro((x, z), DR)]; Zs = np.linspace(zz[0], zz[-1], 9); K.loft([[(s * x + q, _acha(x, z, 1) + e, z) for q, e in ((-.0060, -.050), (-.0052, -.016), (-.0018, -.009), (.0018, -.009), (.0052, -.016), (.0060, -.050))] for z in Zs], 'preto_brilhante', 0); para((0, 1, 0))
    # ---- entradas de ar: rede e nevoeiro
    for i in range(7): z = .318 + i * .0165 - H; X = passos(.476, .694 - math.sqrt(max(0, .045 ** 2 - (z + H - .372) ** 2)), 9); K.loft([[(s * x, _acha(x, z + e, 1) + d, z + e) for e, d in ((-.0035, -.040), (-.0030, -.022), (.0030, -.022), (.0035, -.040))] for x in X], 'plastico', 0); para((0, 1, 0))
    for i in range(7): x = .486 + i * .024; K.loft([[(s * (x + e), _acha(x, z, 1) + d, z) for e, d in ((-.002, -.040), (-.0018, -.026), (.0018, -.026), (.002, -.040))] for z in np.linspace(.312 - H, .424 - H, 5)], 'plastico', 0); para((0, 1, 0))
    c = Vector((s * .694, _acha(.694, .378 - H, 1) - .006, .372 - H)); R = K.rot(0, 0, -s * 22); K.torno(c, [(-.050, .046), (-.004, .042), (.002, .040), (.000, .037)], 'preto_brilhante', R, 32, frente=False); para((s * .3, 1, 0)); K.torno(c, [(-.030, .0005), (-.026, .018), (-.010, .034), (0, .0375)], 'farol_prata', R, 32, frente=False); para((0, 1, 0)); K.torno(c, [(-.018, .0005), (-.020, .009), (-.026, .011)], 'farol_prata', R, 20, frente=False); para((0, 1, 0)); K.torno(c, [(.010, .0005), (.008, .020), (0, .0375)], 'farol_vidro', R, 32, frente=False); para((0, 1, 0))
    # ---- espelho: pe preto, concha na cor do carro varrida para tras, base preta, friso claro do pisca e vidro
    y0, z0 = .385, 1.073 - H; x0 = _lado(.47, .990 - H)
    K.loft([[(s * q, y + r * math.cos(a), h + r * k * math.sin(a)) for a in [i * math.pi / 7 for i in range(14)]] for q, y, h, r, k in ((x0 - .030, .500, .995 - H, .060, .42), (x0 + .012, .478, 1.000 - H, .050, .40), (x0 + .040, .445, 1.012 - H, .044, .42), (x0 + .060, .425, 1.026 - H, .046, .55))], 'preto_brilhante', 1, True)
    ESP = ((.772, .025, -.010, .030, .026), (.782, .025, -.006, .046, .042), (.810, .022, .0, .060, .053), (.860, .014, .003, .066, .058), (.910, .0, .003, .064, .057), (.955, -.018, -.001, .056, .051), (.982, -.034, -.008, .043, .039), (.994, -.044, -.013, .026, .024), (1.000, -.052, -.015, .010, .010)); tras_ = lambda q: y0 - .040 - (q - .870) * .32
    def casca_(k0, k1, m, n, cima=True):      # concha do espelho entre dois angulos
        K.loft([[(s * q, max(tras_(q), y0 + dy + ry * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))), z0 + dz + rz * math.copysign(abs(math.sin(a)) ** .72, math.sin(a))) for a in np.linspace(math.radians(k0), math.radians(k1), n)] for q, dy, dz, ry, rz in ESP], m, 1); para((0, 0, 1 if cima else -1))
        for q, dy, dz, ry, rz in (ESP[0], ESP[-1]):      # topos
            P_ = [(s * q, max(tras_(q), y0 + dy + ry * math.copysign(abs(math.cos(a)) ** .75, math.cos(a))), z0 + dz + rz * math.copysign(abs(math.sin(a)) ** .72, math.sin(a))) for a in np.linspace(math.radians(k0), math.radians(k1), n)]; K.malha('topo', P_, [tuple(range(n))], m); para((s * (1 if q > .9 else -1), 0, 0))
    casca_(-18, 198, 'pintura', 18); casca_(-162, -18, 'preto_brilhante', 14, False)
    K.loft([[(s * q, y0 + dy + ry * .985 + .003, z0 + dz + h - .016) for h in (-.0032, .0032)] for q, dy, dz, ry, rz in ESP[2:-1]], 'faixa_clara', 0); para((0, 1, 0))
    K.loft([[(s * q, tras_(q) - .0010, z0 + dz + rz * k) for k in (-.93, -.5, 0, .5, .93)] for q, dy, dz, ry, rz in ESP], 'preto_brilhante', 0); para((0, -1, 0))
    K.loft([[(s * (.885 + (q - .885) * .90), tras_(q) - .0024, z0 + dz + rz * k * .86) for k in (-1, -.5, 0, .5, 1)] for q, dy, dz, ry, rz in ESP], 'espelho', 0); para((0, -1, 0))
    # ---- puxadores: cova na chapa e pega comprida
    for yh, zh in ((-.168, .919 - H), (-1.100, .953 - H)):
        x1 = _lado(yh, zh); K.loft([[(s * (_lado(yh + .072 * math.cos(a) * k, zh - .006 + .036 * math.sin(a) * k) + d), yh + .072 * math.cos(a) * k, zh - .006 + .036 * math.sin(a) * k) for a in [i * math.pi / 14 for i in range(28)]] for k, d in ((1, .0012), (.92, .0008), (.5, .0006), (.01, .0006))], 'junta', 0, False); para((s, 0, 0))
        K.loft([[(s * (_lado(y, zh) + e + d), y, zh + i_ + h * w) for d, h in ((-.004, -.9), (.010, -1), (.017, -.55), (.019, .1), (.015, .75), (.006, 1), (-.004, .8))] for y, e, w, i_ in ((yh - .120, -.012, .010, .0), (yh - .114, .004, .0145, .0), (yh - .095, .012, .0165, .0), (yh - .04, .0165, .0165, .001), (yh + .04, .0165, .0165, .001), (yh + .092, .012, .0155, -.001), (yh + .113, .004, .0125, -.002), (yh + .120, -.012, .008, -.002))], 'pintura', 2, True)
    # ---- frisos: em volta das janelas; pequena placa no guarda-lamas
    K.tubo([(s * (_lado(y, z) + .001), y, z) for y, z in encolher(JAN, .004)], .0048, 'friso', 6, True)
    K.caixa((s * (_lado(.820, .704 - H) + .0008), .820, .704 - H), (.004, .056, .0125), 'preto_brilhante', .0015, K.rot(0, 0, -s * 2)); K.caixa((s * (_lado(.820, .704 - H) + .0022), .830, .704 - H), (.003, .018, .006), 'cromado', .001, K.rot(0, 0, -s * 2))
    K.torno((s * .30, .955, _cima(.30, .955)), [(-.004, .011), (.006, .009), (.010, .0005)], 'plastico', K.rot(90), 12, frente=False)
    for e in (EIXO, -EIXO): aba_cava(s, e, .008, .003, a0=-17, a1=197)
    K.tubo([(s * x, y, _cima(x, y) - .0004) for x, y in suave([(.556, .190), (.560, .150), (.575, .0), (.586, -.40), (.582, -.90), (.566, -1.30), (.545, -1.52)], 5, False)], .0022, 'junta', 6)      # juntas do tejadilho: por cima da chapa, para o forro ficar inteiro por dentro
# ---- escovas, antena em barbatana, aileron com a terceira luz, oculo
escovas(((-.62, .765, .02, .850), (.02, .845, .60, .690)))
sec = []
for y, h, w in ((-1.225, .001, .010), (-1.255, .010, .021), (-1.300, .026, .027), (-1.345, .044, .026), (-1.385, .058, .021), (-1.412, .062, .012), (-1.424, .040, .008), (-1.432, .002, .006)): t = _cima(0, y); sec.append([(-w, y, t - .004), (-w * .72, y, t + h * .35), (-w * .30, y, t + h * .80), (0, y, t + h), (w * .30, y, t + h * .80), (w * .72, y, t + h * .35), (w, y, t - .004)])
K.loft(sec, 'pintura', 2); para((0, 0, 1))
sec = []
for x in passos(-.590, .590, 24):
    k = abs(x) / .590; h0 = _cima(x, -1.50); h1 = _cima(x, -1.585); yt = -1.762 + .088 * k ** 2.2; zt = 1.369 - H - .046 * k ** 2.2; yv = yt + .070; vid = lambda y, z: max(y, _acha(x, z, -1) - .004)
    sec.append([(x, -1.50, h0 - .003), (x, -1.545, _cima(x, -1.545) + .0015), (x, -1.62, (h1 + zt) / 2 + .010 - .006 * k), (x, -1.70 + .05 * k, zt + .010 - .004 * k), (x, yt, zt), (x, yt + .002, zt - .011), (x, yt + .022, zt - .020), (x, yt + .055, zt - .026), (x, _acha(x, zt - .030, -1) + .012, zt - .030)])
K.loft(sec, 'pintura', 1); para((0, -.3, 1)); L3 = [[(x, -1.762 + .088 * (abs(x) / .590) ** 2.2 + dy, 1.369 - H - .046 * (abs(x) / .590) ** 2.2 + dz) for dy, dz in ((-.0012, -.002), (-.0018, -.011), (.012, -.0185))] for x in passos(-.205, .205, 12)]; K.loft(L3, 'luz_travao', 0); para((0, -1, 0))
pt = lambda x, z, d=.014: (x, _acha(x, z - H, -1) - d, z - H); K.tubo([pt(0, 1.052, .020), pt(.05, 1.075, .024), pt(.12, 1.086, .020), pt(.28, 1.083, .016), pt(.44, 1.072, .012)][::1], .0085, 'plastico', 8); K.tubo([pt(.12, 1.078, .008), pt(.46, 1.062, .006)], .0055, 'junta', 6); K.torno(pt(0, 1.045, .012), [(-.020, .0005), (-.018, .020), (.014, .026)], 'plastico', K.rot(-40), 24)
K.tubo([(_lado(y, z) - .0004, y, z) for y, z in bx(suave([(-1.522, .990), (-1.464, 1.006), (-1.398, 1.002), (-1.350, .976), (-1.342, .945), (-1.352, .894), (-1.395, .853), (-1.453, .846), (-1.509, .861), (-1.556, .898), (-1.568, .945)], 4))], .0019, 'junta', 6, True)      # tampa do deposito, a direita
def emblema(c, T, r, m=None):      # aro, anel preto e quatro quartos azuis e brancos, com as letras
    c = Vector(c); K.torno(c, [(.010, r), (-.003, r), (-.006, r * .96), (-.004, r * .92)], 'cromado', T, 48, frente=True); K.torno(c, [(-.0035, r * .93), (-.0042, r * .60)], 'emblema', T, 48, frente=True); K.torno(c, [(-.0040, r * .62), (-.0058, r * .60), (-.0040, r * .575)], 'cromado', T, 48, frente=True)
    for k in range(4): a = [math.pi / 2 * (k + i / 8) for i in range(9)]; w = T.to_3x3() @ Vector((0, -1, 0)); K.malha('quarto', [c + T.to_3x3() @ Vector((0, -.0052, 0))] + [c + T.to_3x3() @ Vector((r * .585 * math.cos(t), -.0046, r * .585 * math.sin(t))) for t in a], [(0, i + 1, i + 2) for i in range(8)], 'branco_e' if k % 2 else 'azul_e'); _vira(lambda n: n.dot(w))
    if m:
        for l, g in (('B', 38), ('M', 0), ('W', -38)): K.texto(l, c + T.to_3x3() @ Vector((r * .765 * math.sin(math.radians(-g)), -.0044, r * .765 * math.cos(math.radians(g)))), r * .24, 'cromado', T @ K.rot(0, -g, 0), .0012)
n_ = grad(np.array([[0, _acha(0, .768 - H, 1), .768 - H]]))[0]; g_ = math.degrees(math.atan2(n_[2], n_[1])); emblema((0, _acha(0, .768 - H, 1) + .002, .768 - H + .002), K.rot(0, 0, 180) @ K.rot(-46), .041, True); emblema((0, _acha(0, .894 - H, -1) + .001, .894 - H), K.rot(-9), .043, True)
K.tubo([(_x, _acha(_x, _z - H, -1) - .0008, _z - H) for _x, _z in ((.424, .540), (.487, .535), (.459, .485), (.439, .476), (.392, .477))], .0013, 'junta', 6, True)      # tampa do gancho de reboque
K.torno((-.487, -2.02, .300 - H), [(.30, .034), (-.110, .0375), (-.116, .0365), (-.114, .0345), (.05, .0342)], 'cromado', None, 36, frente=False); K.torno((-.487, -2.02, .300 - H), [(-.085, .0322), (.16, .0322)], 'escape_dentro', None, 32, frente=False); K.virar(K.NOVOS[-1]); K.torno((-.487, -1.95, .300 - H), [(0, .0005), (0, .034)], 'escape_dentro', None, 24, frente=True)
K.torno((-.25, -1.78, .245 - H), [(-.24, .0005), (-.23, .065), (.23, .065), (.24, .0005)], 'interior_aluminio', K.rot(0, 0, 90), 20, (1, .75), frente=False)
K.NOME = '118d'; ext = fechar([[.4185 - H, 1, 0], [.5485 - H, -1, 9]], (1.36, 3.16, .06))
# ---- roda: pneu 225/40 R18 e BBS LM: dez raios em Y, aba polida e funda, parafusos a volta
vazio('roda'); r = PNEU; J = .2330
K.torno((0, 0, 0), [(-.101, J), (-.108, J + .016), (-.1125, J + .042), (-.110, r - .020), (-.104, r - .0075), (-.094, r - .0015), (-.080, r), (.080, r), (.094, r - .0015), (.104, r - .0075), (.110, r - .020), (.1125, J + .042), (.108, J + .016), (.101, J)], 'pneu', R_, 72, frente=False)
for q in (-.062, -.021, .021, .062): K.torno((q, 0, 0), [(-.0045, r + .0005), (.0045, r + .0005)], 'pneu_sulco', R_, 72, frente=False)
for q, e in ((J + .020, .1090), (J + .030, .1115), (r - .024, .1105)): K.torno((0, 0, 0), [(e - .0005, q - .0014), (e + .0012, q), (e - .0005, q + .0014)], 'pneu', R_, 72, frente=False); para_fora()
v, f = [], []
for lado in (-1, 1):      # cortes no ombro do piso
    for i in range(48):
        a = i * math.tau / 48; k = len(v)
        for x, q in ((.070, r + .0006), (.096, r - .0010), (.1055, r - .0085)):
            for d in (-.0035, .0035): w = a + (d + .02 * (x - .07)) / r; v.append((lado * x, q * math.cos(w), q * math.sin(w)))
        f += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]
o = K.malha('cortes', v, f, 'pneu_sulco')
for p in o.data.polygons:
    if p.normal.dot(Vector((0, p.center.y, p.center.z))) < 0: p.flip()
RF = .1945; XF = .050      # raio e plano da face; a aba vai dai ate a borda
K.torno((0, 0, 0), [(.0985, J + .0085), (.1035, J + .0090), (.1060, J + .0065), (.1055, J + .0010), (.1010, J - .0035), (.0930, J - .0070), (.0880, J - .0130), (.0760, J - .0165), (.0650, J - .0200), (.0600, J - .0290), (XF + .002, RF + .002), (XF, RF - .001)], 'jante_polida', R_, 72, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons if .07 < p.center.x < .095) > 0 else None
K.torno((0, 0, 0), [(XF - .010, RF + .004), (-.02, J - .030), (-.07, J - .022), (-.098, J - .004), (-.101, J + .004)], 'jante_escura', R_, 72, frente=False); q_ = K.NOVOS[-1]; K.virar(q_) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in q_.data.polygons) > 0 else None
def disco_bbs():
    from shapely.geometry import Polygon, Point; from shapely.affinity import rotate; from shapely.ops import unary_union; from shapely import contains_xy, distance, points; from mathutils.geometry import delaunay_2d_cdt
    pol = lambda a, r_: np.array([r_ * math.cos(math.radians(a)), r_ * math.sin(math.radians(a))]); braco = lambda s: Polygon([tuple(q) for q in (pol(0, .056) + (0, -.0080), pol(s * 3.6, .100) + (0, -.0050), pol(s * 8.8, .200) + (0, -.0045), pol(s * 8.8, .200) + (0, .0045), pol(s * 3.6, .100) + (0, .0050), pol(0, .056) + (0, .0080))])
    Y = unary_union([braco(1), braco(-1)]); P = unary_union([rotate(Y, 36 * i, origin=(0, 0)) for i in range(10)] + [Point(0, 0).buffer(.072, 48), Point(0, 0).buffer(RF + .003, 64).difference(Point(0, 0).buffer(RF - .0135, 64))]); P = P.buffer(.0034, 8).buffer(-.0062, 8).buffer(.0028, 8)
    porcas = [Point(.060 * math.cos(a), .060 * math.sin(a)).buffer(.0125, 12) for a in [math.tau * (i + .5) / 5 for i in range(5)]]; P = P.difference(unary_union(porcas)).intersection(Point(0, 0).buffer(RF, 64)); P = max(P.geoms, key=lambda g: g.area) if P.geom_type != 'Polygon' else P
    pts, segs, nor = [], [], []
    for k, an in enumerate([P.exterior, *P.interiors]):
        n = max(16, int(an.length / .0072)); q = np.array([an.interpolate(i / n, normalized=True).coords[0] for i in range(n)]); ar = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); q = q[::-1] if (ar > 0) != (k == 0) else q
        t = np.roll(q, -1, 0) - np.roll(q, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; o = sum(map(len, pts)); pts.append(q); nor.append(np.c_[t[:, 1], -t[:, 0]]); segs += [(o + i, o + (i + 1) % n) for i in range(n)]
    B = np.vstack(pts); N = np.vstack(nor); bo = .0022; topo = B - N * bo; g = np.arange(-.2, .2001, .0120); gx, gy = np.meshgrid(g, g); ok = contains_xy(P.buffer(-.0052), gx.ravel(), gy.ravel()); tudo = np.vstack([topo, np.c_[gx.ravel()[ok], gy.ravel()[ok]]])
    v2, _, f2, _, _, _ = delaunay_2d_cdt([Vector(q) for q in tudo], segs, [], 0, 1e-8); v2 = np.array([q[:] for q in v2]); f2 = [list(t) for t in f2 if contains_xy(P.buffer(-bo * .8), *v2[list(t)].mean(0))]
    def alt(q): ro = np.hypot(q[:, 0], q[:, 1]); return XF + .012 * np.clip((RF - ro) / (RF - .072), 0, 1) ** .8 + .22 * np.minimum(distance(points(q), P.boundary), .008) * (ro > .070) * (ro < RF - .010)
    gira = lambda t: t if (v2[t[1]][0] - v2[t[0]][0]) * (v2[t[2]][1] - v2[t[0]][1]) - (v2[t[1]][1] - v2[t[0]][1]) * (v2[t[2]][0] - v2[t[0]][0]) > 0 else t[::-1]; f2 = [gira(t) for t in f2]
    V = [np.c_[alt(v2), v2]]; F2 = [list(t) for t in f2]; o = len(v2); n = len(B); hh = alt(topo); an = [np.c_[hh - bo * (1 - math.cos(a)), B - N * bo * (1 - math.sin(a))] for a in np.linspace(0, math.pi / 2, 3)] + [np.c_[hh - .034, B - N * .001]]; V += an
    F2 += [[o + i * n + a, o + (i + 1) * n + a, o + (i + 1) * n + c, o + i * n + c] for i in range(len(an) - 1) for a, c in segs]
    q = K.malha('bbs', np.vstack(V), F2, 'jante', True); q.data.materials.append(K.mat('jante_lado')); lado_ = [abs(p.normal.x) < .35 for p in q.data.polygons]
    for p, l in zip(q.data.polygons, lado_): p.material_index = int(l)
    return q
q_ = disco_bbs(); K.virar(q_) if sum(p.normal.x * p.area for p in q_.data.polygons if p.center.x > XF - .002) < 0 else None
for i in range(30): a = math.tau * (i + .5) / 30; K.torno((XF - .002, .1885 * math.cos(a), .1885 * math.sin(a)), [(0, .0036), (.0050, .0028), (.0056, .0004)], 'jante_polida', R_, 6, frente=False); para_fora()
for i in range(5):
    a = math.tau * (i + .5) / 5; c = (0, .060 * math.cos(a), .060 * math.sin(a)); K.torno(c, [(.058, .0128), (.030, .0118)], 'jante_escura', R_, 20, frente=False); K.virar(K.NOVOS[-1]); K.torno(c, [(.030, .0118), (.030, .0005)], 'jante_escura', R_, 20, frente=False); para_fora(); K.torno(c, [(.030, .0088), (.049, .0085), (.052, .0070), (.052, .0040), (.046, .0038), (.046, .0004)], 'jante_porca', R_, 6, frente=False); para_fora()
K.torno((0, 0, 0), [(XF + .008, .0345), (XF + .0145, .0340), (XF + .0165, .0325)], 'jante', R_, 48, frente=False); para_fora(); emblema((XF + .0125, 0, 0), K.rot(0, 0, 90), .0325)
ext.data.validate()
def travao(pai, r, cor):      # disco ventilado com sino e pinca cinzenta, mais para dentro que o das outras rodas: os raios das BBS sao fundos
    R = K.rot(0, 0, 90); T_ = Matrix.Translation((-.030, 0, 0)) @ R
    for x in (-.013, .005): K.torno((0, 0, 0), [(x - .004, r * .56), (x - .004, r), (x + .004, r), (x + .004, r * .56)], 'disco', T_, 56)
    K.torno((0, 0, 0), [(-.010, r * .55), (.010, r * .55)], 'preto', T_, 40, frente=False); K.torno((0, 0, 0), [(.012, r * .57), (-.022, r * .53), (-.026, r * .48), (-.026, .0005)], 'jante_porca', T_, 40); para_fora()
    A_ = [math.radians(a) for a in range(150, 211, 6)]
    for m, r0, r1, x0, x1 in (('pinca', r * .70, r * 1.07, .004, .018), ('pinca', r * 1.02, r * 1.10, -.058, .018)): K.loft([[(x, q * math.cos(a), q * math.sin(a)) for x, q in ((x0 - .02, r0), (x0 - .02, r1), (x1 - .02, r1 - .004), (x1 - .02, r0 + .004))] for a in A_], m, 1, True)
    K.grupo('travao_malha', pai)
K.COR.update(disco=((.115, .115, .12), .8, .42), pinca=((.20, .20, .205), .5, .5)); K.travao = travao
if os.environ.get('SEM'): interiores.fazer = lambda *a: None      # SEM=1 salta o habitaculo, para ver a carrocaria depressa
exportar('f20', ext, .150)
