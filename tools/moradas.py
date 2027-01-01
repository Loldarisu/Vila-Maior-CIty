"""Tres sitios pedidos pelo dono do projeto com capturas a 26/12/2026: Rua de Cedofeita 411, capela da Rua de Santa Luzia (Canedo) e Rua da Corredoura 93. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno das casas, patios, piscina, entrada em paralelos, largo da capela e eixo da rua. Aproximado, visto nas capturas (2009 e 2025): alturas, vaos, cores, vedacoes e plantas."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, _cor, VIDRO

C = lambda *p: X(*[(-1398 + x * .0373333, -683 + z * .0373333) for x, z in p])       # Cedofeita
L = lambda *p: X(*[(-528 + x * .0373333, -1336 + z * .0373333) for x, z in p])       # Santa Luzia
H = lambda *p: X(*[(-1860 + x * .0529412, -1450 + z * .0529412) for x, z in p])      # Corredoura
GRAN, GRAN2, BR = (.52, .49, .43), (.44, .41, .35), (.86, .86, .84)
# ---- Cedofeita 411: casa cinzenta e casa branca, com os anexos de tras
CA, CB = Polygon(C((376, 690), (633, 616), (725, 1000), (462, 1058))), Polygon(C((758, 614), (928, 566), (1016, 924), (848, 962))); CT, CV = Polygon(C((765, 212), (858, 210), (932, 535), (838, 560))), Polygon(C((680, 305), (772, 285), (822, 482), (708, 500)))
LOTE_C = Polygon(C((345, 700), (640, 600), (752, 610), (940, 555), (1040, 930), (1085, 1005), (862, 1088), (745, 1106), (480, 1184), (338, 1214), (395, 1060))); PATIO_B = Polygon(C((848, 966), (1022, 928), (1042, 1016), (862, 1066))); CALC_A = Polygon(C((400, 1066), (740, 1000), (748, 1036), (470, 1098), (478, 1180), (410, 1200)))
# ---- Santa Luzia
CAPELA, ALPENDRE = Polygon(L((695, 590), (850, 516), (908, 636), (748, 706))), Polygon(L((487, 682), (672, 588), (762, 752), (580, 858))); PEDRA_S, PEDRA_L = Polygon(L((-195, 1085), (398, 940), (370, 815), (-225, 950))), Polygon(L((228, 850), (370, 815), (310, 548), (168, 602)))
LARGO_L = Polygon(L((385, 770), (480, 690), (690, 520), (760, 478), (960, 465), (1010, 490), (1030, 600), (1005, 680), (740, 930), (530, 1130), (400, 950))); TERREIRO_L = Polygon(L((-60, 1060), (400, 948), (528, 1130), (300, 1330), (90, 1510), (-60, 1450)))
# ---- Corredoura 93
CP, CX, CL = Polygon(H((366, 694), (476, 656), (618, 592), (664, 766), (374, 846))), Polygon(H((619, 784), (662, 770), (733, 882), (658, 902))), Polygon(H((294, 704), (366, 694), (374, 846), (330, 838)))
OESTE = [Polygon(H((-88, 820), (280, 735), (282, 832), (-65, 912))), Polygon(H((114, 564), (233, 530), (282, 735), (156, 762)))]; TROCA_H = Polygon(H((-190, 640), (620, 560), (740, 890), (380, 950), (-180, 960)))
ENTRADA = Polygon(H((596, 462), (650, 455), (650, 560), (640, 600), (618, 586), (474, 628), (470, 648), (368, 684), (288, 700), (240, 530), (190, 540), (188, 484), (400, 470))); PATIO_H = Polygon(H((188, 484), (190, 540), (108, 562), (154, 718), (20, 756), (-10, 640), (-10, 500))); RAMPA = Polygon(H((655, 912), (738, 892), (770, 955), (990, 1212), (910, 1240), (850, 1212), (720, 1070), (662, 985)))
AGUA_H = Polygon(H((518, 978), (545, 960), (578, 965), (590, 990), (578, 1022), (600, 1052), (592, 1088), (560, 1096), (532, 1078), (512, 1030))).buffer(.25, quad_segs=4).simplify(.03); BORDA_H = AGUA_H.buffer(1.0, quad_segs=4).simplify(.05)
JARDIM_H = Polygon(H((335, 842), (374, 850), (617, 784), (656, 906), (655, 990), (712, 1078), (845, 1222), (905, 1250), (1000, 1225), (1330, 1420), (1150, 1440), (820, 1330), (560, 1240), (440, 1180)))
TUDO_H = shapely.union_all([CP, CX, CL, *OESTE, *[Polygon(H(*q)) for q in (((278, 740), (325, 740), (325, 800), (278, 800)), ((625, 765), (655, 758), (655, 785), (625, 792)), ((170, 750), (270, 728), (270, 745), (170, 768)))]]).buffer(.1, join_style=2).buffer(-.08, join_style=2)
NOMES = ('cedofeita_a', 'cedofeita_b', 'cedofeita_t', 'capela_luzia', 'pedra_luzia', 'corredoura_93')

def ced(m): return dentro(m, LOTE_C.buffer(15))
def luz(m): return dentro(m, LARGO_L.buffer(15))
def cor(m): return dentro(m, JARDIM_H.buffer(20))
def estradas(m, roads):
    if not ced(m): return
    p = Point(C((640, 1190))[0]); r = min((r for r in roads if r.name == 'Rua de Cedofeita'), key=lambda r: r.g.distance(p))
    k = np.interp(np.hypot(*(r.xz - p.coords[0]).T), (18, 42), (1, 0)); s = np.minimum(np.hypot(*(r.xz - r.xz[0]).T), np.hypot(*(r.xz - r.xz[-1]).T)); k *= np.interp(s, (0, 8), (0, 1)); r.w = r.wantes = 6.0; m.locais._mexe(r, k[:, None] * np.array([.32, 1.25]))
def pavimento(m):
    if cor(m): m.RU[2] = shapely.union_all([m.RU[2], ENTRADA.difference(m.RU[1])]).buffer(0)
def passeios(m): return LARGO_L.difference(shapely.union_all([m.RALL, CAPELA])) if luz(m) else Polygon()
def limpo(): return shapely.union_all([LOTE_C.buffer(.4), CT, CV, LARGO_L.buffer(.6), TERREIRO_L, PEDRA_S, PEDRA_L, TROCA_H, ENTRADA.buffer(.5), PATIO_H, RAMPA, JARDIM_H])
def edificios(m, bld):
    tr = m.centro.troca; u = shapely.union_all
    if ced(m): tr(m, bld, u([CA, CB]), ((CA, 'cedofeita_a', (112, 90, 78)), (CB, 'cedofeita_b', (170, 100, 70))))
    if luz(m): tr(m, bld, u([LARGO_L, PEDRA_S, PEDRA_L, Polygon(L((290, 515), (670, 350), (745, 487), (405, 730)))]), ((CAPELA, 'capela_luzia', (165, 98, 70)), (u([PEDRA_S, PEDRA_L]).buffer(.05), 'pedra_luzia', (150, 92, 70))))
    if cor(m): tr(m, bld, TROCA_H, ((TUDO_H, 'corredoura_93', (140, 105, 85)),))
def relevo(m):
    if not cor(m): return
    x0, z0, x1, z1 = BORDA_H.buffer(7).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; d = shapely.distance(BORDA_H, shapely.points(m.X[s], m.Z[s])); y = float(np.median(m.H[s][d < .5])); w = np.clip(1 - np.maximum(d - 1.5, 0) / 4, 0, 1); m.H[s] += (y - m.H[s]) * w * w * (3 - 2 * w); m.H[s] -= np.where(shapely.contains_xy(AGUA_H.buffer(.45), m.X[s], m.Z[s]), .55, 0)
# ---------------------------------------------------------------- casas
def casa(m, g, qual): c = g.centroid; {'cedofeita_a': _ced_a, 'cedofeita_b': _ced_b, 'capela_luzia': _capela, 'pedra_luzia': _pedra, 'corredoura_93': _corredoura}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _alto(m, g): c = _anel(g); return max(_y(m, p) for p in c), min(_y(m, p) for p in c)
def _empena(m, B, g, y, y0, h, cor, tel, incl, beira, camada='muro_reboco'):
    """Corpo com telhado de duas aguas; devolve as quatro paredes."""
    c = _anel(g); m.wall_ring(B, camada, c, y0, y + h, cor, .1, y); m.gable(B, shapely.geometry.polygon.orient(g, -1), g.minimum_rotated_rectangle, y + h, incl, beira, np.array(tel), .3, cor, y, camada, .1); return [Ref(c[i], c[(i + 1) % len(c)], y) for i in range(len(c))]
def _beirada(D, r, h, incl, beira, cor, e=.24):
    """Tabua larga na borda da empena, dos dois lados do bico."""
    M = r.L / 2; t = beira * incl; o = beira + .02
    for s in (0, 1):
        U = (lambda u: u) if s == 0 else (lambda u: r.L - u); q = [(-beira, h - t - e), (M, h + M * incl - e), (M, h + M * incl + .06), (-beira, h - t + .06)]
        face(D, [r.p(U(u), v, o) for u, v in q], r.d3(0, 0, 1), (*cor, .1)); face(D, [r.p(U(q[0][0]), q[0][1], 0), r.p(U(q[0][0]), q[0][1], o), r.p(M, q[1][1], o), r.p(M, q[1][1], 0)], r.d3(0, -1, 0), (*[c * .8 for c in cor], .1))
def _quad(D, r, u, v, w, h, nu=2, nv=3, aro=BR, moldura=None, topo=None):
    """Janela de quadricula branca, com moldura de granito e caixa de estore opcionais."""
    if moldura: caixa(D, r, u - .2, u + w + .2, v - .2, v + h + .24, 0, .05, moldura, 0, 'fcbed')
    caixa(D, r, u - .05, u + w + .05, v - .05, v + h + .05, .0, .08, aro, .1, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .08, .085, VIDRO, .9, 'f'); [caixa(D, r, u + w * k / nu - .02, u + w * k / nu + .02, v, v + h, .085, .1, aro, .1, 'fed') for k in range(1, nu)]; [caixa(D, r, u, u + w, v + h * k / nv - .02, v + h * k / nv + .02, .085, .1, aro, .1, 'fcb') for k in range(1, nv)]
    if topo: caixa(D, r, u - .03, u + w + .03, v + h - .32, v + h + .06, .08, .14, topo, .1, 'fcbed')
def _persiana(D, r, u, v, w, h):
    caixa(D, r, u - .06, u + w + .06, v - .05, v + h + .06, 0, .03, (.42, .42, .41), .1, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .03, .05, (.86, .86, .86), .1, 'f'); [caixa(D, r, u, u + w, x, x + .02, .05, .056, (.68, .69, .70), .1, 'f') for x in np.arange(v + .09, v + h, .1)]
def _portadas(D, r, u, v, w, h):
    caixa(D, r, u, u + w, v, v + h, 0, .1, (.84, .85, .87), .1, 'fcbed'); caixa(D, r, u + w / 2 - .015, u + w / 2 + .015, v, v + h, .1, .105, (.35, .36, .38), 0, 'f'); [caixa(D, r, u + s * w / 2 + .06, u + s * w / 2 + w / 2 - .06, x, x + .02, .1, .11, (.55, .56, .58), 0, 'f') for s in (0, 1) for x in np.arange(v + .1, v + h - .08, .075)]
def _frente(R, d): return max(R, key=lambda r: r.n @ np.asarray(d, float))
def _aplique(D, r, u, v, k=(.05, .16, .12)): caixa(D, r, u - .05, u + .05, v - .12, v + .1, 0, .08, k, .2); caixa(D, r, u - .08, u + .08, v + .02, v + .2, .1, .26, (.80, .76, .60), .9, 'fctbed'); caixa(D, r, u - .1, u + .1, v + .2, v + .24, .08, .28, k, .2)
def _vaso(m, p, rng, flor=(.62, .10, .12)):
    import jardins
    y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; tubo(D, *p, y - .05, y + .32, .17, (.55, .27, .15), .1, 7); a = np.arange(6) * math.pi / 3
    for w in a: d = np.array([math.cos(w), math.sin(w)]); q = np.array([-d[1], d[0]]) * .07; [face(D, ((p[0] - q[0], y + .3, p[1] - q[1]), (p[0] + q[0], y + .3, p[1] + q[1]), (p[0] + d[0] * .34 + q[0] * .3, y + .85, p[1] + d[1] * .34 + q[1] * .3), (p[0] + d[0] * .34 - q[0] * .3, y + .85, p[1] + d[1] * .34 - q[1] * .3)), (d[0] * s, .5, d[1] * s), (.12, .24, .07, .1)) for s in (1, -1)]
    tubo(D, *p, y + .62, y + .74, .09, flor, .1, 5)
def _ced_a(m, B):
    D = B['detalhe']; hi, lo = _alto(m, CA); y = hi + .18; PE, TEL, CI = (.56, .54, .49), (.33, .27, .24), (.52, .52, .50); R = _empena(m, B, CA, y, lo - 1, 3.0, PE, TEL, .40, .75); f = _frente(R, (.24, .97)); t = _frente(R, (-.24, -.97)); W = f.L; e = f.t[0] > 0; U = lambda x, w: x if e else W - x - w
    [_beirada(D, r, 3., .40, .75, CI) for r in (f, t)]; _persiana(D, f, U(2.1, 1.9), .05, 1.9, 2.25); _persiana(D, f, U(5.6, 1.45), .05, 1.45, 2.2); u = U(W - 1.7, 1.7)
    caixa(D, f, u, u + 1.7, 0, 2.55, 0, .015, (.13, .12, .11), 0, 'f'); caixa(D, f, u + (.25 if e else 1.05), u + (.65 if e else 1.45), .5, 1.7, .015, .02, (.34, .31, .27), 0, 'f'); caixa(D, f, *sorted((U(W - .22, .22), U(W - .22, .22) + .22)), 0, 2.6, 0, .06, PE, .1, 'fed'); _aplique(D, f, U(7.6, 0), 2.1)
    s = _frente(R, (.97, -.24)); o = _frente(R, (-.97, .24)); [_persiana(D, r, u, .9, 1.4, 1.3) for r in (s, o) for u in (3.6, 7.4, 11.2)]; caixa(D, s, 0, s.L, 2.86, 2.98, .72, .86, (.10, .11, .11), .4, 'fctb')
    for r in R: caixa(D, r, -1. if r is f else 0, r.L + (.5 if r is f else 0), -.5, -.01, 0, 1.5 if r is f else .7, (.50, .49, .46), 0, 'fced')
def _ced_b(m, B):
    """Casa branca de telha laranja, com porta, estores e caleiras verdes."""
    import jardins
    D = B['detalhe']; hi, lo = _alto(m, CB); y = hi + .1; BC, TEL, VD, ROSA = (.86, .85, .83), (.50, .30, .21), (.03, .22, .13), (.62, .56, .55); i_ = .44; R = _empena(m, B, CB, y, lo - 1, 2.85, BC, TEL, i_, .7); f, t = _frente(R, (.24, .97)), _frente(R, (-.24, -.97)); W = f.L; e = f.t[0] > 0; U = lambda x, w: x if e else W - x - w
    [_beirada(D, r, 2.85, i_, .7, (.88, .88, .87)) for r in (f, t)]; o, s = _frente(R, (-.97, .24)), _frente(R, (.97, -.24))
    for r in (o, s):       # caleiras verdes, janelas de quadricula com o estore a mostrar em cima, rodape escuro
        a = .5 if r.t @ f.n > 0 else 0; caixa(D, r, -.7, r.L + .7, 2.42, 2.56, .68, .84, VD, .4, 'fctbed'); caixa(D, r, 0, r.L, 0, 1.15, 0, .012, ROSA, 0, 'f'); caixa(D, r, 0, r.L, 1.15, 1.2, 0, .02, (.72, .70, .68), 0, 'fc'); fr = lambda x, w: r.L - x - w if r.t @ f.n > 0 else x       # x a contar da frente
        for k, (x, w) in enumerate(((2., .95), (5., .6), (7.6, .85), (10.6, .6))): _quad(D, r, fr(x, w), 1.35, w, 1.15, 2 if w < .9 else 3, 3, topo=VD if k in (0, 2) else None)
        q = r.p(fr(.35, 0), 0, .1); tubo(D, q[0], q[2], y, y + 2.45, .05, VD, .3, 6)
    # frente: porta larga verde de enrolar, porta branca, candeeiros e soleira
    x = 1.35; caixa(D, f, U(x, 2.) - .07, U(x, 2.) + 2.07, 0, 2.27, 0, .03, (.70, .69, .66), 0, 'fced'); caixa(D, f, U(x, 2.), U(x, 2.) + 2., 0, 2.2, .03, .06, VD, .15, 'f'); [caixa(D, f, U(x, 2.), U(x, 2.) + 2., v, v + .02, .06, .068, (.02, .14, .09), .1, 'f') for v in np.arange(.12, 2.15, .13)]
    x = 4.4; caixa(D, f, U(x, .95) - .06, U(x, .95) + 1.01, 0, 2.16, 0, .04, (.74, .74, .73), .1, 'fced'); caixa(D, f, U(x, .95), U(x, .95) + .95, 0, 2.1, .04, .06, (.88, .88, .87), .2, 'f'); caixa(D, f, U(x + .2, .55), U(x + .2, .55) + .55, 1.25, 1.85, .06, .065, VIDRO, .9, 'f'); caixa(D, f, U(x + .78, .08), U(x + .78, .08) + .08, 1., 1.06, .06, .12, (.6, .5, .2), .6)
    _aplique(D, f, U(.75, 0), 2.05); _aplique(D, f, U(5.75, 0), 2.05); caixa(D, f, .02, W - .02, 2.85, 2.9, 0, .02, (.70, .69, .68), 0, 'f'); caixa(D, f, 0, W, -.4, -.01, 0, .5, (.60, .58, .54), 0, 'fced')
    rng = np.random.default_rng(11); [_vaso(m, np.array(f.p(U(x, 0), 0, .75))[[0, 2]], rng, c) for x, c in ((.4, (.62, .10, .12)), (3.75, (.70, .30, .10)), (5.75, (.62, .10, .12)))]
    # chamine, antena e anexos de tras
    ch = f.p(W / 2 + .9, 0, -9.); r = Ref((ch[0] - .35, ch[2]), (ch[0] + .35, ch[2]), y); caixa(D, r, 0, .7, 3.4, 5.0, -.3, .3, BC, .1, 'fted'); caixa(D, r, -.08, .78, 5.0, 5.1, -.38, .38, (.50, .30, .22), 0); an = f.p(W / 2, 0, -5.); tubo(D, an[0], an[2], y + 4., y + 6., .025, INOX, .6, 5); r = Ref((an[0] - .6, an[2]), (an[0] + .6, an[2]), y); [caixa(D, r, .2 * k, .2 * k + .02, 5.7, 5.74, -.4 + .05 * k, .4 - .05 * k, INOX, .6, 'fctb') for k in range(6)]; caixa(D, r, 0, 1.05, 5.7, 5.73, -.015, .015, INOX, .6, 'fctb')
    for g, h, k, tl in ((CT, 2.5, BC, TEL), (CV, 2.3, (.78, .74, .70), (.45, .26, .22))):
        a, b = _alto(m, g); c = _anel(g); m.wall_ring(B, 'muro_reboco', c, b - 1, a + h, k, .1, a); m.hip(B, g, a + h, .16, .3, np.array(tl), .3); q = [Ref(c[i], c[(i + 1) % 4], a + .02) for i in range(4)]; r = _frente(q, (.24, .97)); caixa(D, r, r.L / 2 - .5, r.L / 2 + .5, 0, 2.05, 0, .04, VD, .1, 'fced')
def _capela(m, B):
    D = B['detalhe']; hi, lo = _alto(m, CAPELA.union(ALPENDRE).convex_hull); y = hi + .08; R = _empena(m, B, CAPELA, y, lo - 1, 3.1, BR, (.50, .29, .21), .36, .3); p = np.array(ALPENDRE.centroid.coords[0]) - np.array(CAPELA.centroid.coords[0]); f = _frente(R, p); W = f.L
    caixa(D, f, W / 2 - .85, W / 2 + .85, 0, 2.7, 0, .06, GRAN, 0, 'fced'); caixa(D, f, W / 2 - .65, W / 2 + .65, 0, 2.5, .06, .08, (.22, .09, .04), .15, 'f'); caixa(D, f, W / 2 - .01, W / 2 + .01, 0, 2.5, .08, .1, (.10, .04, .02), 0, 'f')
    for r in R:
        caixa(D, r, 0, r.L, 0, .4, 0, .03, (.50, .49, .47), 0, 'fc')
        if abs(r.n @ f.n) < .4: _quad(D, r, r.L / 2 - .35, 1.4, .7, 1.1, 2, 3, moldura=GRAN)
    # alpendre aberto: pilares brancos, tecto claro, cobertura baixa de telha e cruz na frente
    c = _anel(ALPENDRE); q = [Ref(c[i], c[(i + 1) % 4], y) for i in range(4)]; G = ALPENDRE.buffer(.35, join_style=2); k = _anel(G); m.wall_ring(B, 'beiral', k, y + 3.0, y + 3.28, (.88, .88, .87), .1, y + 3); v, i = m.tri2d(shapely.geometry.polygon.orient(G, -1)); [face(D, [(z[0], y + 3., z[1]) for z in (v[a[0]], v[a[1]], v[a[2]], v[a[2]])], (0, -1, 0), (.80, .80, .78, .1)) for a in i.reshape(-1, 3)]; m.bairros._plano(m, B, G, y + 3.27, (.80, .80, .78))       # laje branca plana
    M = B['mobil']; cor_ = _frente(q, -p)
    for r in q:
        if r is cor_: continue
        n = 3 if r.L > 6 else 2
        for u in np.linspace(.18, r.L - .18, n): caixa(M, r, u - .16, u + .16, -.3, 3., -.34, -.02, BR, .1, 'fted')
    r = max((Ref(c[i], c[(i + 1) % 4], y) for i in range(4)), key=lambda r: r.n @ np.array([.55, .83])); o = -.25; u = r.L * .5; caixa(D, r, u - .16, u + .16, 3.25, 3.6, o - .16, o + .16, BR, 0, 'fctbed'); caixa(D, r, u - .06, u + .06, 3.6, 4.55, o - .06, o + .06, BR, 0, 'fctbed'); caixa(D, r, u - .34, u + .34, 4.1, 4.22, o - .06, o + .06, BR, 0, 'fctbed'); [caixa(D, r, u + s * .34 - .05, u + s * .34 + .05, 4.06, 4.26, o - .08, o + .08, BR, 0, 'fctbed') for s in (-1, 1)]
    q = f.p(W / 2, 0, -.1); k = Ref(np.array([q[0], q[2]]) - f.t * .5, np.array([q[0], q[2]]) + f.t * .5, y); z = 3.1 + .36 * W / 2; PT = (.05, .05, .055)       # sineta em ferro e altifalantes no bico da empena
    [caixa(D, k, u, u + .05, z, z + 1.35, -.03, .03, PT, .3, 'fctbed') for u in (.12, .83)]; caixa(D, k, .12, .88, z + 1.3, z + 1.36, -.03, .03, PT, .3, 'fctbed'); caixa(D, k, .47, .53, z + 1.36, z + 1.95, -.03, .03, PT, .3, 'fctbed'); caixa(D, k, .32, .68, z + 1.66, z + 1.72, -.03, .03, PT, .3, 'fctbed'); tubo(D, q[0], q[2], y + z + .75, y + z + 1.15, .16, (.40, .30, .13), .5, 8); tubo(D, q[0], q[2], y + z + .65, y + z + .77, .21, (.40, .30, .13), .5, 8); [caixa(D, k, u, u + .3, z + .15, z + .4, -.05, .45, (.62, .62, .60), .2, 'fctbed') for u in (-.35, 1.05)]
    r = f; caixa(M, r, W / 2 - 2.3, W / 2 - 1.2, 0, .45, .05, .5, (.50, .47, .42), 0, 'fced')
def _pedra(m, B):
    """Casa de pedra a vista, com portao castanho e janelas de quadricula."""
    D = B['detalhe']; hi, lo = _alto(m, PEDRA_S); y = hi + .05; PD, TEL = (.80, .70, .56), (.42, .27, .19)
    for g in (PEDRA_S, PEDRA_L): m.wall_ring(B, 'muro_pedra', _anel(g), lo - 1, y + 3.7, PD, .1, y); m.hip(B, g, y + 3.7, .42, .4, np.array(TEL), .3)
    a, b = L((-195, 1085), (398, 940)); f = lado(a, b, y, np.array([.24, .97])); W = f.L; e = f.t[0] > 0; U = lambda x, w: W - x - w if e else x       # x a contar da ponta junto a capela
    for x0, x1 in ((0, 6.6), (10.2, 14.4), (15.8, W)): u = U(x0, x1 - x0); caixa(D, f, u, u + x1 - x0, 0, 1., 0, .03, (.46, .45, .42), 0, 'fc')
    u = U(6.95, 2.9); caixa(D, f, u - .32, u + 3.22, 0, 3.25, 0, .06, GRAN, 0, 'fced'); caixa(D, f, u, u + 2.9, 0, 2.95, .06, .08, (.11, .075, .06), .15, 'f'); [caixa(D, f, u + .2 * k, u + .2 * k + .015, .05, 2.9, .08, .085, (.05, .035, .03), 0, 'f') for k in range(1, 15)]; caixa(D, f, u + 1.44, u + 1.46, 0, 2.95, .085, .09, (.03, .02, .02), 0, 'f')
    [_quad(D, f, U(x, 1.05), 1.25, 1.05, 1.5, 4, 5, moldura=GRAN) for x in (1.5, 4.3, 12.)]; u = U(14.6, 1.); caixa(D, f, u - .2, u + 1.2, 0, 2.6, 0, .05, GRAN, 0, 'fced'); caixa(D, f, u, u + 1., 0, 2.4, .05, .07, (.12, .12, .12), .1, 'f'); caixa(D, f, U(0, .4), U(0, .4) + .4, 0, 3.7, 0, .05, GRAN, 0, 'fed'); caixa(D, f, U(10.4, .3), U(10.4, .3) + .3, 1.35, 1.75, .02, .2, (.05, .10, .07), .2)
    r = lado(*L((398, 940), (370, 815)), y, np.array([1., -.2])); caixa(D, r, 0, r.L, 0, .9, 0, .03, (.46, .45, .42), 0, 'fc'); q = f.p(U(2.6, 0), 0, -2.6); tubo(D, q[0], q[2], y + 4.7, y + 5.4, .08, GRAN, 0, 6)
def _corredoura(m, B):
    D = B['detalhe']; PD, TEL, TV = (.86, .76, .62), (.44, .35, .28), (.45, .27, .20); hi, lo = _alto(m, CP); y = min(hi, _y(m, H((640, 560))[0]) + .5) + .05; h = 4.3; c = _anel(CP); m.wall_ring(B, 'muro_pedra', c, lo - 1, y + h, PD, .1, y); m.hip(B, CP, y + h, .36, .5, np.array(TEL), .3)
    a, b = H((618, 592), (664, 766)); f = lado(a, b, y, np.array([1., -.25])); e = f.t @ (b - a) > 0; W = f.L; U = lambda x, w: x if e else W - x - w       # x a contar da esquina da entrada
    u = U(2.2, 1.15); caixa(D, f, u - .35, u + 1.5, 1.25, 1.55, 0, .16, GRAN, 0, 'fcbed'); caixa(D, f, u - .28, u + 1.43, 1.5, 3.45, 0, .05, GRAN, 0, 'fced'); caixa(D, f, u - .28, u + 1.43, .55, 1.3, 0, .04, GRAN2, 0, 'fed'); _portadas(D, f, u, 1.58, 1.15, 1.6); caixa(D, f, U(4.7, .5), U(4.7, .5) + .5, 0, 3.8, 0, .04, GRAN2, 0, 'fed')
    n = lado(*H((618, 592), (476, 656)), y, np.array([-.35, -.93])); e2 = n.t[0] < 0; V = lambda x, w: x if e2 else n.L - x - w; u = V(3.1, .55); caixa(D, n, u - .12, u + .67, 1.5, 2.75, 0, .04, GRAN, 0, 'fcbed'); _portadas(D, n, u, 1.62, .55, 1.); _aplique(D, n, V(1.3, 0), 3.2, (.05, .05, .05)); u = V(5.2, 2.1); caixa(D, n, u, u + 2.1, 0, 2.7, 0, .03, (.10, .10, .10), 0, 'f'); caixa(D, n, u + .5, u + 1.5, 0, 2.2, .03, .05, (.80, .80, .79), .1, 'f'); [caixa(D, n, v, v + .18, 0, 2.75, 0, .12, GRAN, 0, 'fed') for v in (u - .1, u + 2.)]
    r = lado(*H((476, 656), (366, 694)), y, np.array([-.3, -.95])); _portadas(D, r, r.L / 2 - .45, 1.5, .9, 1.2); r = lado(*H((664, 766), (374, 846)), y, np.array([.27, .96])); [_quad(D, r, u, .9, 1.3, 1.5, 3, 3, moldura=GRAN) for u in np.arange(1.8, r.L - 2, 3.6)]
    p = H((622, 735))[0]; r = Ref(p - [.32, 0], p + [.32, 0], y); caixa(D, r, 0, .64, h - .2, h + 2., -.4, .4, (.62, .56, .48), 0, 'fted'); [caixa(D, r, u, u + .08, h + 2., h + 2.2, o - .04, o + .04, (.2, .2, .2), 0, 'fted') for u in (.02, .54) for o in (-.34, .34)]; caixa(D, r, -.12, .76, h + 2.2, h + 2.28, -.52, .52, (.30, .29, .28), 0)
    a_, b_ = _alto(m, CX); ya = min(a_ + .05, y); m.wall_ring(B, 'muro_pedra', _anel(CX), b_ - 1, ya + 2.35, PD, .1, ya); m.hip(B, CX, ya + 2.35, .34, .35, np.array((.50, .41, .32)), .3); r = lado(*H((662, 770), (733, 882)), ya, np.array([.85, -.5])); u = r.L * (.62 if r.t[1] > 0 else .38); caixa(D, r, u - .55, u + .55, 0, 2.05, 0, .05, GRAN, 0, 'fced'); caixa(D, r, u - .4, u + .4, 0, 1.9, .05, .06, (.16, .13, .11), 0, 'f')
    a_, b_ = _alto(m, CL); m.wall_ring(B, 'muro_pedra', _anel(CL), b_ - 1, a_ + 2.8, PD, .1, a_); m.hip(B, CL, a_ + 2.8, .4, .3, np.array((.22, .22, .23)), .3)
    for k, g in enumerate(OESTE):       # casa e garagem ao fundo
        a_, b_ = _alto(m, g); a_ += .05; m.wall_ring(B, 'muro_pedra' if k else 'muro_reboco', _anel(g), b_ - 1, a_ + 3., PD if k else (.84, .82, .78), .1, a_); m.hip(B, g, a_ + 3., .34, .45, np.array(TV), .3); q = _anel(g); R = [Ref(q[i], q[(i + 1) % 4], a_) for i in range(4)]
        if k: r = _frente(R, (1, -.2)); u = r.L / 2 - 1.35; caixa(D, r, u - .3, u + 3., 0, 2.65, 0, .05, GRAN, 0, 'fced'); caixa(D, r, u, u + 2.7, 0, 2.35, .05, .07, (.035, .035, .04), .2, 'f'); [caixa(D, r, u, u + 2.7, v, v + .02, .07, .075, (.10, .10, .10), 0, 'f') for v in np.arange(.2, 2.3, .22)]
        else: [_quad(D, r, u, .9, 1.4, 1.3, 2, 1) for r in R if r.L > 6 and r.n[1] > 0 for u in np.arange(1.5, r.L - 2, 3.4)]
# ---------------------------------------------------------------- a volta das casas
def _muro(m, pts, alto, cor_, e=.24, fundo=1., passo=3., camada=None):
    c = np.array(LineString(pts).segmentize(passo).coords); h = m.muros.liso(m, c, alto) + alto; [murete(m, a, b, min(_y(m, a), _y(m, b)) - fundo, u, v, cor_, e) for a, b, u, v in zip(c[:-1], c[1:], h[:-1], h[1:]) if math.dist(a, b) > .1]
def _pedra_solta(m, pts, alto): 
    for l in m.lines(LineString(pts).difference(ruas.alarga(m, .1))): m.wall_line(np.array(l.coords), alto, 'muro_pedra', (.86, .76, .62), .4); m.WV.append(l)
def _ripas(D, a, b, y0, y1, h, cor_=(.88, .88, .89), p=.14):
    """Vedacao de ripas brancas ao alto."""
    r = Ref(a, b, 0); Y = lambda u: y0 + (y1 - y0) * u / r.L
    for u in np.arange(.04, r.L - .05, p): caixa(D, r, u, u + .06, Y(u), Y(u) + h, -.012, .012, cor_, .2, 'ftc')
    for v in (.12, h - .2):
        for s in (1, -1): face(D, (r.p(0, y0 + v, -s * .02), r.p(r.L, y1 + v, -s * .02), r.p(r.L, y1 + v + .06, -s * .02), r.p(0, y0 + v + .06, -s * .02)), r.d3(0, 0, -s), (*cor_, .2))
def _pilar(m, p, h, cor_, e=.2): y = _y(m, p); r = Ref(p - [e, 0], p + [e, 0], y); M = m.chunks[m.cid(*p)]; caixa(M['mobil'], r, 0, 2 * e, -.6, h, -e, e, cor_, .1, 'fted'); caixa(M['detalhe'], r, -.05, 2 * e + .05, h, h + .07, -e - .05, e + .05, (.62, .61, .58), 0)
def _ext_ced(m, CHAO):
    import jardins
    BL, VD = (.42, .43, .45), (.03, .14, .09); rng = np.random.default_rng(21); K = C((345, 1212), (408, 1198), (478, 1183), (612, 1146), (738, 1107), (812, 1090), (852, 1086), (1010, 1038), (1088, 1006))
    for a, b, tipo in ((K[0], K[1], 0), (K[1], K[2], 1), (K[2], K[3], 0), (K[3], K[4], 0), (K[4], K[5], 2), (K[6], K[7], 3), (K[7], K[8], 0)):
        D = m.chunks[m.cid(*a)]; ya, yb = _y(m, a), _y(m, b); n = max(1, round(math.dist(a, b) / 2.6)); P = [a + (b - a) * k / n for k in range(n + 1)]
        if tipo == 0:
            Y = m.muros.rua(m, P)
            for p, q in zip(P[:-1], P[1:]): u, v = Y(p) + .62, Y(q) + .62; murete(m, p, q, min(u, v) - 1.6, u, v, BL, .2); _ripas(D['detalhe'], p, q, u + .03, v + .03, .62)
        elif tipo in (1, 2): _ripas(D['mobil'], a, b, ya + .06, yb + .06, 1.25 if tipo == 1 else 1.4, p=.12)
        else:       # portao verde em chapa, duas folhas
            for p, d in ((a, np.array([.1, -1.])), (b, np.array([.35, -.95]))):
                r = Ref(p + d * .2, p + d * 2.1, max(ya, yb)); caixa(D['mobil'], r, 0, r.L, .05, 1.55, -.03, .03, VD, .2, 'ftced'); [caixa(D['detalhe'], r, 0, r.L, v, v + .06, -.05, .05, (.05, .20, .13), .2, 'ftcb') for v in (.05, .55, 1.05, 1.49)]; [caixa(D['detalhe'], r, u, u + .05, .05, 1.55, -.05, .05, (.05, .20, .13), .2, 'fted') for u in np.linspace(0, r.L - .05, 4)]
    [_pilar(m, p, 1.4, BL) for p in (K[1], K[2], K[4], K[5])]; _pilar(m, K[6], 1.75, BR, .16); _pilar(m, K[7], 1.75, BR, .16); a, b = C((728, 1010), (745, 1100)); _ripas(m.chunks[m.cid(*a)]['detalhe'], a, b, _y(m, a) + .05, _y(m, b) + .05, 1.05); p = K[3]; r = lado(p, p + (K[4] - K[3]) * .3, _y(m, p), np.array([.25, .97])); caixa(m.chunks[m.cid(*p)]['detalhe'], r, .4, .8, .15, .6, .1, .125, (.86, .86, .85), .2, 'fcbed')
    _muro(m, C((770, 965), (860, 1084)), .9, BR); _muro(m, C((1030, 930), (1088, 1004)), 1., BR); [_vaso(m, p, rng, c) for p, c in zip(C((735, 1016), (752, 1012), (872, 990), (880, 1050)), ((.70, .30, .10), (.62, .10, .12), (.78, .55, .12), (.62, .10, .12)))]; [jardins._hortensia(m, *p, rng, k) for p, k in zip(C((1020, 975), (1030, 1000), (1012, 1022), (985, 1030), (868, 1030)), ((.16, .26, .08), (.70, .28, .10), (.16, .26, .08), (.62, .12, .16), (.16, .26, .08)))]
    livre = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.05), CA, CB])); CHAO += [(q, k, c) for g, k, c in ((CALC_A, 0, 140), (PATIO_B, 255, 185), (Polygon(C((745, 1000), (770, 965), (862, 1084), (748, 1106))), 0, 130), (Polygon(C((640, 604), (755, 610), (846, 962), (770, 965), (728, 1000))), 0, 120)) for q in m.polys(livre(g)) if q.area > .5]
def _suporte(m, pts, guarda=True):
    """Muro de suporte em betao do lado da rua, com guarda branca de losangos por cima."""
    c = np.array(LineString(pts).segmentize(2.4).coords); y = [_y(m, p) + .12 for p in c]
    for a, b, u, v in zip(c[:-1], c[1:], y[:-1], y[1:]):
        if math.dist(a, b) < .3: continue
        murete(m, a, b, min(u, v) - 3.2, u, v, (.50, .50, .48), .28)
        if not guarda: continue
        r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; Y = lambda x: u + (v - u) * x / r.L; n = max(1, round(r.L / .8)); w = r.L / n; barra = lambda x0, h0, x1, h1: [face(D, [r.p(x0, Y(x0) + h0 - .02, 0), r.p(x1, Y(x1) + h1 - .02, 0), r.p(x1, Y(x1) + h1 + .02, 0), r.p(x0, Y(x0) + h0 + .02, 0)], r.d3(0, 0, s), (*BR, .3)) for s in (1, -1)]
        barra(0, .12, r.L, .12); barra(0, .98, r.L, .98); caixa(D, r, 0, .06, u, u + 1.02, -.03, .03, BR, .2, 'fted')
        for i in range(n): x = i * w; barra(x, .55, x + w * .3, .98); barra(x + w * .3, .98, x + w * .7, .98); barra(x + w * .7, .98, x + w, .55); barra(x, .55, x + w * .3, .12); barra(x + w * .7, .12, x + w, .55)
def _ext_luz(m, CHAO):
    import jardins
    [_suporte(m, l.coords, False) for l in m.lines(LineString(L((400, 955), (528, 1132))).difference(ruas.alarga(m, .15))) if l.length > .6]
    for l in m.lines(LineString(L((528, 1132), (742, 932), (1006, 682), (1030, 600), (1012, 492))).difference(ruas.alarga(m, .15))): l.length > .6 and _suporte(m, l.coords)
    _muro(m, L((960, 466), (820, 470), (690, 515), (610, 575)), 1.1, (.56, .52, .44), .35); CHAO += [(q, 0, 78) for q in m.polys(TERREIRO_L.difference(shapely.union_all([ruas.alarga(m, .05), LARGO_L, PEDRA_S])))]
    rng = np.random.default_rng(6); [jardins._hortensia(m, *(p + np.array([.4 * math.cos(k * 2.1), .4 * math.sin(k * 2.1)])), rng, c) for p, c in zip(L((640, 1262), (610, 1290), (575, 1322), (820, 1010)), ((.42, .10, .46), (.46, .12, .50), (.42, .10, .46), (.80, .56, .08))) for k in range(2) if not m.RALL.contains(Point(p))]
def _ext_cor(m, CHAO):
    y = max(_y(m, p) for p in np.array(BORDA_H.exterior.coords)[::2]) + .06; B = m.chunks[m.cid(*AGUA_H.centroid.coords[0])]['detalhe']; LJ = (.84, .81, .74)
    for g, h, k in ((BORDA_H.difference(AGUA_H), y, (*LJ, 0)), (AGUA_H, y - .12, (.16, .52, .66, .9))): v, t = m.tri2d(g); B.add(np.c_[v[:, 0], np.full(len(v), h), v[:, 1]], (0, 1, 0), v, 0, k, m.up(v, t))
    m.wall_ring({'detalhe': B}, 'detalhe', _anel(BORDA_H), y - .5, y, LJ, 0, y); c = _anel(AGUA_H)[::-1]; m.wall_ring({'detalhe': B}, 'detalhe', c, y - .12, y, (.55, .74, .80), .3, y); m.wall_ring(m.chunks[m.cid(*AGUA_H.centroid.coords[0])], 'gradil', _anel(BORDA_H), y - .2, y - .19, (.5, .5, .5), 0, y) if False else None
    CHAO += [(q, k, c) for g, k, c in ((PATIO_H, 0, 140), (RAMPA, 85, 150)) for q in m.polys(g.difference(shapely.union_all([ruas.alarga(m, .05), CP, CX, CL, *OESTE]))) if q.area > .5]
    _pedra_solta(m, H((660, 985), (718, 1074), (848, 1216), (905, 1243)), .6); _pedra_solta(m, H((775, 950), (880, 1062), (1010, 1190), (1190, 1310), (1360, 1410)), .8); _pedra_solta(m, H((188, 478), (400, 464), (594, 456)), .9)
    [_pilar(m, p, 2., (.62, .56, .48), .24) for p in H((184, 480), (184, 546))]      # portao sempre aberto, folhas encostadas para dentro
    a, b = H((184, 480), (184, 546)); D = m.chunks[m.cid(*a)]['mobil']; [(lambda r: [caixa(D, r, 0, 1.6, v, v + .05, -.02, .02, (.06, .06, .07), .4, 'ftcb') for v in (.12, 1.0, 1.75)] + [caixa(D, r, u, u + .025, .12, 1.8, -.012, .012, (.06, .06, .07), .4, 'fted') for u in np.arange(0, 1.6, .13)])(Ref(p, p + d * 1.7, _y(m, p))) for p, d in ((a + [-.2, .1], np.array([-1., .02])), (b + [-.25, -.05], np.array([-.8, .1])))]
def exteriores(m, CHAO):
    if ced(m): _ext_ced(m, CHAO); m.OCUPADO += [LOTE_C, CT, CV]
    if luz(m): _ext_luz(m, CHAO); m.OCUPADO += [LARGO_L, TERREIRO_L]
    if cor(m): _ext_cor(m, CHAO); m.OCUPADO += [ENTRADA, PATIO_H, RAMPA, JARDIM_H]
def relvados(m): return ([LOTE_C.difference(shapely.union_all([CA, CB, CALC_A, PATIO_B]))] if ced(m) else []) + ([JARDIM_H.difference(BORDA_H)] if cor(m) else [])
def arvores(m):
    o = []
    if luz(m): o += [(*p, 2, s) for p, s in zip(L((600, 540), (900, 390), (820, 360)), (.7, .8, .7))]
    if cor(m): o += [(*p, t, s) for p, t, s in zip(H((460, 1215), (640, 1275), (700, 1320), (980, 1420), (1190, 1390), (430, 1020), (425, 1120)), (2, 3, 3, 3, 2, 3, 3), (.55, .8, .7, .7, .4, .7, .8))]
    return o
