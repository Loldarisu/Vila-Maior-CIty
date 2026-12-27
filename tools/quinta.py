"""Quinta entre a Rua da Quinta e a Rua do Fontenario, Casa Andre, loja de seguros e Mercado Ines Reis, pedidos pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contornos dos edificios, muros, patios, relvados, portoes, acessos e largo da Casa Andre. Aproximado, visto nas capturas: alturas, janelas, azulejos, letreiros, espigueiro, plantas e desniveis."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, _tecto, _pilar, VIDRO, CAIX, FERRO, BRANCO

Q = lambda *p: X(*[(-2075 + x * .05, 207 + z * .05) for x, z in p])               # pontos lidos na ortofoto, quinta a sul
N = lambda *p: X(*[(-2075 + x * .0722222, 125 + z * .0722222) for x, z in p])     # quinta a norte
A = lambda *p: X(*[(-1710 + x * .04, 168 + z * .04) for x, z in p])               # Casa Andre e seguros
M = lambda *p: X(*[(-2000 + x * .05, 375 + z * .05) for x, z in p])               # mercado
AM, CAPA = (.95, .89, .70), (.90, .89, .85)
# ---- quinta
CASA = Polygon(Q((640, 560), (905, 550), (920, 895), (655, 905))); ALA = Polygon(Q((370, 530), (640, 520), (640, 640), (560, 645), (572, 1085), (378, 1092))); ALP = Polygon(Q((655, 905), (783, 900), (785, 1010), (655, 1020))); NAVE = Polygon(Q((120, 365), (890, 325), (900, 510), (380, 530), (125, 463)))
NORTE = Polygon(Q((300, 170), (945, 137), (965, 520), (900, 522), (890, 325), (300, 350))); OESTE = Polygon(Q((122, 463), (372, 532), (365, 950), (127, 780))); TUDO = shapely.union_all([g.buffer(.12, join_style=2) for g in (CASA, ALA, ALP, NAVE, NORTE, OESTE)]).buffer(-.1, join_style=2)
P0, P1, P2, P3 = Q((1336, 818), (1399, 748), (1422, 722), (1470, 670)); RUA_Q = Q((1336, 818), (1220, 985), (950, 1300), (640, 1645)); RETEM = Q((1262, 812), (1100, 960), (960, 1100), (620, 1105))
MURO_E = [*Q((1415, 690), (1262, 668), (1250, 590), (1240, 400), (1220, 150), (1185, 20)), *N((808, 1110), (885, 1090), (900, 960), (990, 800), (955, 720), (948, 650), (985, 595), (1040, 581.5))]; MURO_N = N((1075, 500), (1060, 420), (1080, 300), (1130, 190), (1210, 90)); SUL = Q((320, 1240), (600, 1420), (538, 1570), (640, 1645))
LOTE_Q = Polygon([*RUA_Q, *SUL[::-1][1:], *Q((330, 1100), (110, 790), (105, 350), (300, 345), (300, 125)), *N((612, 1200), (610, 1140), (720, 990), (735, 880), (790, 655), (850, 560), (850, 170), (1000, 170), (1045, 330), (1050, 480), (1070, 540)), *MURO_E[::-1], P2, P1])
CIMA = Polygon(Q((1336, 818), (1262, 812), (1100, 960), (960, 1100), (620, 1105), (378, 1095), (120, 780), (120, 365), (300, 170), (960, 130), (1215, 130), (1250, 590), (1262, 668), (1415, 690), (1399, 748))); BAIXO = Polygon([*RETEM, *Q((560, 1120), (378, 1110), (330, 1235), (600, 1412), (945, 1290), (1220, 975), (1336, 818))])
RELVA_Q = [Polygon(Q((935, 530), (1000, 548), (1045, 590), (1066, 645), (935, 652))), Polygon(Q((945, 778), (1063, 778), (1040, 840), (1000, 880), (945, 897))), Polygon(Q((600, 1425), (950, 1335), (680, 1610), (545, 1572))), Polygon(N((1060, 800), (1060, 985), (900, 1000), (915, 950), (985, 805)))]
ANEXO = N((790, 662), (855, 682), (805, 895), (735, 880)); VELHAS = (Q((1278, 430), (1358, 425), (1365, 598), (1300, 600)), Q((1395, 350), (1575, 365), (1520, 602), (1445, 580))); ESPIG = N((985, 1012))[0]; PORTAO_N = X((-1995.6, 166.2))[0]
# ---- Casa Andre e seguros
ANDRE = Polygon(A((100, 800), (525, 672), (636, 955), (620, 1192), (398, 1232), (385, 895), (130, 965))); SEG = Polygon(A((598, 402), (808, 252), (1080, 648), (855, 808))); LARGO_A = Polygon(A((530, 660), (642, 953), (627, 1200), (628, 1300), (580, 1420), (680, 1300), (800, 1000), (700, 860), (590, 700)))
# ---- mercado
MERC = Polygon(M((835, 540), (1060, 645), (925, 935), (698, 830))); FRENTE_M = M((640, 800), (610, 880), (603, 960), (618, 1005), (650, 1040), (675, 1060)); FRENTE_M2 = M((735, 1098), (800, 1142), (882, 1200)); LADO_M = M((968, 1262), (985, 1150), (1000, 1010), (1090, 720), (1170, 500)); LOTE_M = Polygon([*FRENTE_M, *FRENTE_M2, *LADO_M, *M((1165, 480), (985, 375), (900, 545), (835, 540))])
RAMPA = Polygon(M((882, 1200), (968, 1262), (985, 1150), (1000, 1010), (1030, 900), (930, 940), (700, 838), (690, 870), (900, 985), (905, 1090))); RELVA_M = Polygon(M((640, 860), (690, 875), (895, 985), (898, 1090), (870, 1175), (740, 1090), (650, 1030), (620, 990), (615, 890)))
NOMES = ('quinta', 'casa_andre', 'seguros', 'mercado_ines')

def feito(m): return dentro(m, LOTE_Q) and dentro(m, SEG) and dentro(m, LOTE_M)
_h = {}
def estradas(m, roads, parte):
    if not feito(m): return
    p, c = X((-2010.8, 258)), X((-2019.6, 234.5)); r = next((r for r in roads if r.cls == 'service' and min(math.dist(r.xz[0], p[0]), math.dist(r.xz[-1], p[0])) < 2 and r.g.distance(Point(c[0])) < 2), None)
    if r is not None:       # o caminho particular ja nao atravessa o muro: a entrada e pelo portao
        a, b = parte(r, int(np.argmin(np.hypot(*(r.xz - c[0]).T)))); roads[roads.index(r)] = b if math.dist(a.xz[0], p[0]) < 2 else a
    r = next((r for r in roads if r.name == 'Travessa da Rua da Estrada' and r.g.distance(Point(X((-1973, 428))[0])) < 4), None)
    if r is not None: k = np.interp(np.hypot(*(r.xz - X((-1973, 428))[0]).T), (3, 8), (0, 1))[:, None]; r.w = r.wantes = 3.6; m.locais._mexe(r, k * np.array([-1.3, 0]))
def pavimento(m):
    if not feito(m): return
    for k in (1, 2, 3): m.RU[k] = m.RU[k].difference(LOTE_Q).difference(LOTE_M)
    m.RU[1] = shapely.union_all([m.RU[1], LARGO_A.difference(ANDRE)]).buffer(0)
def passeios(m):
    if not feito(m): return Polygon()
    return shapely.union_all([LineString([*RUA_Q[::-1], P1, P2, P3]).buffer(1.6), LineString([*FRENTE_M[2:], *FRENTE_M2]).buffer(1.2)]).difference(shapely.union_all([LOTE_Q, LOTE_M, m.RALL]))
def limpo(): return shapely.union_all([LOTE_Q, LOTE_M, ANDRE.buffer(.3), LARGO_A, *[Polygon(v).buffer(.6) for v in VELHAS], Polygon(ANEXO), Point(ESPIG).buffer(2.4)])
def edificios(m, bld):
    if not feito(m): return
    for z, g, k, c in ((TUDO, TUDO, 'quinta', (84, 76, 78)), (Polygon(A((100, 800), (505, 640), (680, 917), (300, 1090))), ANDRE, 'casa_andre', (150, 100, 82)), (SEG, SEG, 'seguros', (150, 104, 84)), (MERC, MERC, 'mercado_ines', (128, 100, 96))): m.centro.troca(m, bld, z, ((g, k, c),))
_s = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
def relevo(m):
    if not feito(m): return
    g = (P0 + P1) / 2; hg = _h['g'] = _y(m, g + np.array([.74, .67]) * 2.2); d = np.hypot(m.X - g[0], m.Z - g[1]); z0 = X((0, 0))[0, 1]
    i = shapely.contains_xy(CIMA.buffer(-.2), m.X, m.Z); w = _s((m.Z - z0 - 212) / 14); m.H[i] += ((hg + .9 * _s(d / 15) - m.H) * w)[i]; i = shapely.contains_xy(BAIXO.buffer(-.9), m.X, m.Z); m.H[i] = (hg - 1.2 * _s((d - 2) / 20))[i]; i = d < 5; m.H[i] += ((hg - m.H) * _s((5 - d) / 2.5))[i]
    a = M((925, 1232))[0]; hm = _h['m'] = _y(m, a + np.array([-.5, .85]) * 1.5); i = shapely.contains_xy(LOTE_M.buffer(-.7), m.X, m.Z); f = LineString([*FRENTE_M[2:], *FRENTE_M2, LADO_M[0]]); e = shapely.distance(f, shapely.points(m.X[i], m.Z[i])); m.H[i] = hm + .3 + 1.5 * _s(e / 13)
# ---------------------------------------------------------------- edificios
def casa(m, g, qual): c = g.centroid; {'quinta': _quinta, 'casa_andre': _andre, 'seguros': _seguros, 'mercado_ines': _mercado}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _corpo(m, B, g, y, h, cor, tel, incl=.36, beira=.6, base=-1.):
    c = _anel(g); m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) + base, y + h, cor, .1, y)
    if tel is not None: m.hip(B, g, y + h, incl, beira, np.array(tel), .3)
    return [Ref(c[i], c[(i + 1) % len(c)], y) for i in range(len(c))]
def _quinta(m, B):
    D = B['detalhe']; y = _h['y'] = _h['g'] + .9 + 1.0; ESC, VER = (.27, .22, .23), (.40, .24, .21); mt = m.centro._montra; es = m.centro._estore; no = np.array([1., 0]); AZ = (.60, .72, .76)
    R = _corpo(m, B, CASA, y, 3.7, AM, ESC, .30, 1.); alto = CASA.buffer(-2.9, join_style=2); c = _anel(alto); m.wall_ring(B, 'muro_reboco', c, y + 3.6, y + 7.5, AM, .1, y); m.hip(B, alto, y + 7.5, .32, 1., np.array(ESC), .3)
    f = max(R, key=lambda r: r.n @ no); W = f.L; norte = f.t @ np.array([0, -1.]) > 0; U = lambda a, w: a if norte else W - a - w; c0 = W / 2
    for r in R: caixa(D, r, 0, r.L, 0, .55, .0, .05, (.66, .63, .56), 0, 'fc')
    mt(D, f, c0 - 1.1, .02, 2.2, 2.5, AZ, 2); [caixa(D, f, c0 + s - .16, c0 + s + .16, 0, 2.9, 1.5, 1.82, CAPA, .1, 'fted') for s in (-2.6, 2.6)]; caixa(D, f, c0 - 3.1, c0 + 3.1, 2.9, 3.25, 0, 2., CAPA, .1); [es(D, f, U(a, 1.7), 1., 1.7, 1.4) for a in (1., 3.6, W - 5.3, W - 2.7)]
    for r in [Ref(c[i], c[(i + 1) % 4], y) for i in range(4)]: [es(D, r, u, 5., 1.6, 1.4) for u in np.arange(1., r.L - 1.7, 3.1)]
    a = f.p(c0, 0, 0); n = 6
    for i in range(n): caixa(B['muro_reboco'], f, c0 - 3.1, c0 + 3.1, -1.6, -.02 - i * .165, i * 1.05 + (0 if i else 0), (i + 1) * 1.05, CAPA, .1, 'fced')
    for s in (-3.4, 3.1): caixa(B['muro_reboco'], f, c0 + s, c0 + s + .3, -1.6, -.25, 0, 6.3, AM, .1, 'fced'); q = f.p(c0 + s + .15, -.25, 6.); tubo(D, q[0], q[2], q[1], q[1] + .75, .24, (.62, .34, .22), 0, 8); caixa(D, f, c0 + s + .1, c0 + s + .2, -.25, .55, 1., 5.4, CAPA, .1)
    for g, h, cor, tel in ((ALA, 3.5, AM, ESC), (NAVE, 4.3, (.78, .75, .66), None), (NORTE, 3.6, AM, VER), (OESTE, 3.7, AM, VER)):
        R = _corpo(m, B, g, y - .7, h, cor, tel, .22 if tel is VER else .32, .3)
        if tel is None: m.bairros._plano(m, B, g, y - .7 + h - .1, (.42, .43, .43))
        for r in R:
            q = r.p(r.L / 2, 0, .8); q = Point(q[0], q[2])
            if r.L > 5 and not TUDO.contains(q): [es(D, r, u, 1., 1.6, 1.3) for u in np.arange(1.2, r.L - 2, 4.2)]
    c = _anel(ALP); m.hip(B, ALP, y + 3., .30, .4, np.array(ESC), .3); r = max((Ref(c[i], c[(i + 1) % 4], y) for i in range(4)), key=lambda r: r.n @ np.array([0, 1.])); caixa(D, r, -.1, r.L + .1, 2.6, 3., -5.6, .05, AM, .1); [caixa(B['mobil'], r, u, u + .35, -2.4, 2.65, o - .35, o, CAPA, .1, 'fted') for u in (0, r.L / 2 - .17, r.L - .35) for o in (0, -4.9)]
def _azulejo(D, r, u0, u1, v0, v1, p=.36):
    """Azulejo de losangos ocre e azul sobre branco."""
    caixa(D, r, u0, u1, v0, v1, .0, .012, (.80, .75, .66), 0, 'f'); n = (r.n[0], 0, r.n[1]); nu, nv = int((u1 - u0) / p), int((v1 - v0) / p / 1.3)
    for i in range(nu):
        for j in range(nv):
            u, v = u0 + (i + .5) * (u1 - u0) / nu, v0 + (j + .5) * (v1 - v0) / nv; a, b = p * .40, p * .58; P = lambda x, z, o: r.p(u + x, v + z, o); face(D, (P(-a, 0, .016), P(0, -b, .016), P(a, 0, .016), P(0, b, .016)), n, (.62, .40, .16, 0)); a, b = a * .55, b * .55; face(D, (P(-a, 0, .02), P(0, -b, .02), P(a, 0, .02), P(0, b, .02)), n, (*((.80, .77, .70) if (i + j) % 2 else (.24, .32, .52)), 0))
def _riscado(D, r, u0, u1, v, fundo, cores, queda=.5, passo=.2):
    n = max(2, round((u1 - u0) / passo))
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; c = (*cores[i % 2], .1)
        for s in (1, -1): face(D, (r.p(a, v, .05), r.p(b, v, .05), r.p(b, v - queda, fundo), r.p(a, v - queda, fundo)), r.d3(0, 1, .4) * s, c); face(D, (r.p(a, v - queda - .25, fundo), r.p(b, v - queda - .25, fundo), r.p(b, v - queda, fundo), r.p(a, v - queda, fundo)), r.d3(0, 0, 1) * s, c)
def _andre(m, B):
    D = B['detalhe']; a, b, s = A((525, 672), (636, 955), (620, 1192)); y = max(_y(m, p + np.array([.6, 0])) for p in (a, b, (a + b) / 2)) + .08; R = _corpo(m, B, ANDRE, y, 6.1, (.80, .74, .64), (.46, .30, .25), .38, .5); GR, VD, BR = (.52, .49, .44), (.07, .24, .14), (.90, .90, .89)
    f = lado(a, b, y, np.array([1., -.4])); esq = f.t @ (a - b) > 0; W = f.L; U = lambda x, w: (x, x + w) if esq else (W - x - w, W - x)       # x a contar do sul, como se le da rua
    g = lado(b, s, y, np.array([1., 0]))
    for r in (f, g):
        _azulejo(D, r, 0, r.L, 1.15, 5.95)
        for k in range(9): caixa(D, r, 0, r.L, .08 + k * .12, .08 + k * .12 + .12, 0, .014, ((.42, .16, .17), (.78, .72, .70))[k % 2], 0, 'f')
        caixa(D, r, 0, r.L, 0, .08, 0, .03, (.12, .12, .13), 0, 'f')
    def vao(r, u, v0, v1, cheio=False):
        caixa(D, r, u[0] - .16, u[1] + .16, v0 - (.14 if v0 > .1 else 0), v1 + .16, .02, .06, GR, 0, 'fcbed'); caixa(D, r, *u, v0, v1, .06, .075, VD if cheio else VIDRO, .1 if cheio else .9, 'f')
    vao(f, U(.6, .9), .05, 2.3, True); vao(f, U(1.75, .75), 1.0, 2.3); vao(f, U(3.6, 1.25), .9, 2.3); vao(f, U(6., 1.35), .05, 2.35); vao(f, U(8.3, 3.), .95, 2.2); caixa(D, f, *U(8.2, 3.2), 2.2, 2.75, .05, .3, VD, .1, 'fcbed')
    for x, w in ((1.75, .75), (3.6, 1.25), (6., 1.35)): caixa(D, f, *U(x, w), 1.95 if x < 5 else 2.0, 2.35, .075, .1, VD, .1, 'fb')
    for u0 in (3.9, 4.3, 4.6): caixa(D, f, *U(u0 - .1, .2), .95, 1.2, .08, .1, (.80, .70, .45), 0, 'f')
    for k in range(9): caixa(D, f, *U(8.45 + k * .32, .2), .98, 1.12 + .08 * (k % 3), .08, .1, ((.85, .85, .82), (.20, .42, .30), (.80, .55, .15), (.25, .35, .60))[k % 4], .1, 'f')
    caixa(D, f, *U(5.15, .4), 1.15, 1.8, .02, .22, (.62, .06, .06), .1, 'fcbed'); caixa(D, f, *U(5.2, .3), 1.55, 1.6, .22, .225, (.9, .9, .9), .1, 'f'); q = f.p(sum(U(7.75, .4)) / 2, 1.9, .03); _placa(m, *q, f.n, .4, .4, 'Olá', (.90, .88, .84), (.62, .12, .12))
    for x, w in ((.3, 2.4), (2.85, 5.), (8.0, 3.7)): _riscado(D, f, *U(x, w), 2.98, 1.1, ((.08, .28, .18), (.82, .80, .74)))
    c = sum(U(6.2, 1.5)) / 2; AZU = (.05, .08, .28); caixa(D, f, c - .8, c + .8, 3.42, 4.2, .02, .05, AZU, .1, 'fcbed'); [_placa(m, *f.p(c, v, .07), f.n, 1.4, .36, t, AZU, (.95, .95, .95)) for v, t in ((4.0, 'CASA'), (3.62, 'ANDRÉ'))]
    caixa(D, f, *U(.3, 2.6), 3.3, 5.8, .02, .12, (.62, .62, .60), .1, 'fcbed'); [caixa(D, f, *U(.42 + i * .62, .54), *v, .12, .13, k, .5, 'f') for i in range(4) for v, k in (((4.0, 5.65), (.55, .60, .63)), ((3.4, 3.9), (.78, .78, .76)))]
    for x in (4., 7.1, 9.8):
        u = U(x, 1.2); caixa(D, f, u[0] - .18, u[1] + .18, 3.55 if x > 8 else 4.3, 5.75, .02, .06, GR, 0, 'fcbed'); v0 = 3.75 if x > 8 else 4.45; caixa(D, f, *u, v0, 5.6, .06, .08, BR, .1, 'f'); [caixa(D, f, u[0] + .08 + i * .56, u[0] + .56 + i * .56, v0 + .08, 5.5, .08, .09, VIDRO, .9, 'f') for i in range(2)]
    q = f.p(sum(U(2.9, .1)) / 2, 0, .07); tubo(D, q[0], q[2], y, y + 6., .05, (.35, .30, .27), .1, 6); [vao(g, (u, u + 1.1), v, v + 1.35) for u in np.arange(1.2, g.L - 1.5, 3.) for v in (1.2, 4.2)]
    for r in R:
        if r.L > 5 and max(abs(r.n @ f.n), 0) < .8 and r.n @ g.n < .8: [m.centro._estore(D, r, u, v, 1.2, 1.25) for u in np.arange(1.4, r.L - 1.8, 4.) for v in (1., 4.)]
def _seguros(m, B):
    D = B['detalhe']; a, b = A((598, 402), (855, 808)); y = max(_y(m, a + (b - a) * k + np.array([-.84, .53]) * .8) for k in (.05, .5, .95)) + .1; cor = (.84, .80, .72); c = _anel(SEG); m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 6.4, cor, .1, y); o = shapely.geometry.polygon.orient(SEG, -1); m.gable(B, o, SEG.minimum_rotated_rectangle, y + 6.4, .38, .5, np.array([.48, .31, .25]), .4, cor, y, 'muro_reboco', .1)
    f = lado(a, b, y, np.array([-.84, .53])); W = f.L; esq = f.t @ (b - a) > 0; U = lambda x, w: (x, x + w) if esq else (W - x - w, W - x); VDE, VER, BR, rng = (.05, .11, .07), (.40, .13, .06), (.86, .86, .85), np.random.default_rng(8)
    def painel(x0, x1, v0, v1):       # azulejo castanho em xadrez irregular
        nu, nv = max(1, round((x1 - x0) / .3)), max(1, round((v1 - v0) / .3)); u0, u1 = U(x0, x1 - x0)
        for i in range(nu):
            for j in range(nv): k = ((.58, .30, .14), (.66, .38, .19), (.49, .23, .10))[int(rng.integers(3))]; caixa(D, f, u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu, v0 + (v1 - v0) * j / nv, v0 + (v1 - v0) * (j + 1) / nv, 0, .02, k, .1, 'f')
    painel(0, W, 3.1, 3.7); caixa(D, f, 0, W, 2.55, 3.1, 0, .02, (.74, .71, .66), 0, 'f')
    for x0, x1 in ((.5, 2.4), (5.9, 9.7), (10.3, 14.1), (16.2, 19.6)): painel(x0, x1, .05, .95)
    for x, w, k in ((.1, .4, VDE), (2.4, .28, VER), (4., .42, VDE), (5.65, .28, VER), (9.7, .5, VDE), (14.1, .45, VER), (19.55, .4, VDE)): x + w < W and caixa(D, f, *U(x, w), 0, 2.55, 0, .07, k, .4, 'fed')
    def fechado(x, w, v0, v1): u = U(x, w); caixa(D, f, *u, v0, v1, .02, .05, BR, .1, 'f'); [caixa(D, f, *u, v, v + .015, .05, .056, (.70, .70, .69), .1, 'f') for v in np.arange(v0 + .1, v1, .12)]
    fechado(.55, 1.8, .98, 2.5); fechado(2.75, 1.2, .05, 2.5); fechado(10.4, 1.75, .98, 2.5); fechado(12.25, 1.8, .98, 2.5); fechado(16.4, 3., .98, 2.5); mt = m.centro._montra; mt(D, f, U(4.55, 1.)[0], .1, 1., 2.3, BR); mt(D, f, U(6.1, 3.3)[0], .98, 3.3, 1.5, BR); mt(D, f, U(14.75, 1.2)[0], .1, 1.2, 2.3, BR)
    caixa(D, f, *U(7.3, 1.2), 1., 2.35, .055, .06, (.18, .62, .12), .1, 'f'); caixa(D, f, *U(7.6, .32), 1.1, 2.1, .06, .065, (.55, .10, .10), .1, 'f'); u = U(4.15, 6.); caixa(D, f, *u, 2.5, 3.25, .02, .30, (.88, .88, .88), .1); VF, VM = (.10, .42, .22), (.62, .07, .08)
    def faixa(x0, x1, x2, x3, k): p = [f.p(U(x, 0)[0], v, .31) for x, v in ((x0, 2.5), (x1, 2.5), (x3, 3.25), (x2, 3.25))]; face(D, p, f.d3(0, 0, 1), (*k, .1))
    faixa(7.1, 7.5, 7.9, 8.3, VF); faixa(7.5, 8., 8.3, 8.6, VM); faixa(9.7, 10.15, 9.7, 10.15, VM); c = sum(U(4.3, 2.7)) / 2; [_placa(m, *f.p(c, v, .32), f.n, 2.5, .3, t, (.88, .88, .88), k) for v, t, k in ((3.05, 'GENERALI', VM), (2.72, 'TRANQUILIDADE', (.06, .30, .16)))]; _placa(m, *f.p(sum(U(8.55, 1.1)) / 2, 2.87, .32), f.n, 1.05, .26, 'SEGUROS', (.88, .88, .88), VF)
    for x in (1.2, 5., 8.6, 12.4, 16.4): m.centro._estore(D, f, U(x, 1.6)[0], 4.4, 1.6, 1.3)
    for i in range(4):
        k = _anel(SEG); r = Ref(k[i], k[(i + 1) % 4], y)
        if r.n @ f.n < .8: [m.centro._estore(D, r, u, v, 1.3, 1.25) for u in np.arange(1.5, r.L - 2, 4.) for v in (1., 4.3)]
def _mercado(m, B):
    D = B['detalhe']; CR, PED, VD, TEL = (.84, .78, .62), (.36, .27, .21), (.05, .26, .19), np.array([.40, .30, .27]); w, e_, ne, nw = M((698, 830), (925, 935), (1060, 645), (835, 540)); y = max(_y(m, p) for p in (w, e_)) + .15; h = 5.9; R = _corpo(m, B, MERC, y, h, CR, None); q = lambda p, v: (p[0], v, p[1]); u = (e_ - w) / math.dist(e_, w); v = (nw - w) / math.dist(nw, w); k = 1.1; alt = y + h
    r0, r1 = (w + nw) / 2 - u * k, (e_ + ne) / 2 + u * k; t = math.dist(w, nw) / 2 * .26; W_, E_, NE_, NW_ = w - u * k - v * k, e_ + u * k - v * k, ne + u * k + v * k, nw - u * k + v * k; lo = alt - k * .26 + .12; hi = alt + t + .12; P = np.array([(*W_, lo), (*E_, lo), (*r1, hi), (*r0, hi), (*NE_, lo), (*NW_, lo)]); m._roof(B['telhado'], P[:, :2], P[:, 2], np.array([0, 1, 2, 0, 2, 3, 3, 2, 4, 3, 4, 5]), TEL, .4)
    for a, b, c in ((W_, E_, 0), (NE_, NW_, 0)): face(D, (q(a, lo - .22), q(b, lo - .22), q(b, lo + .02), q(a, lo + .02)), (*([(a + b)[0] / 2 - MERC.centroid.x]), 0, (a + b)[1] / 2 - MERC.centroid.y), (.62, .58, .48, .1))
    for a, b, s in ((w, nw, -1), (e_, ne, 1)): c = (a + b) / 2; [face(B['muro_reboco'], (q(a, alt), q(b, alt), q(c, alt + t), q(c, alt + t)), (u[0] * s * z, 0, u[1] * s * z), (*CR, 1)) for z in (1, -1)]
    for a, b, l0, l1 in ((W_, E_, lo, lo), (r0, r1, hi, hi)): pass
    for p0, p1, p2, p3, h0, h1 in ((W_, E_, r1, r0, lo, hi), (NW_, NE_, r1, r0, lo, hi)): face(D, (q(p0, h0 - .04), q(p1, h0 - .04), q(p2, h1 - .04), q(p3, h1 - .04)), (0, -1, 0), (.80, .74, .60, .1))
    f = lado(w, e_, y, -v); esq = f.t @ u > 0; L = f.L; U = lambda x, n: (x, x + n) if esq else (L - x - n, L - x); mt = m.centro._montra
    caixa(B['mobil'], f, *U(6.6, 1.35), -1, h + 2.6, 0, .75, PED, .1, 'fctbed'); s = U(11., 1.1); caixa(B['mobil'], f, *s, h - .4, h + 2.5, -2.4, -1.5, PED, .1, 'fctbed')
    for x0, x1, o0, o1, v0 in ((6.52, 8.03, -.08, .83, h + 2.6), (10.92, 12.18, -2.48, -1.42, h + 2.5)):       # coroa arredondada das chamines
        a, b = U(x0, x1 - x0); caixa(D, f, a, b, v0, v0 + .12, o0, o1, (.20, .18, .17), .1, 'fctedb'); z = np.linspace(0, math.pi, 7); c = (a + b) / 2; R0 = (b - a) / 2 - .1; [face(D, (f.p(c + R0 * math.cos(i), v0 + .12 + R0 * .7 * math.sin(i), o0), f.p(c + R0 * math.cos(j), v0 + .12 + R0 * .7 * math.sin(j), o0), f.p(c + R0 * math.cos(j), v0 + .12 + R0 * .7 * math.sin(j), o1), f.p(c + R0 * math.cos(i), v0 + .12 + R0 * .7 * math.sin(i), o1)), f.d3(math.cos((i + j) / 2), math.sin((i + j) / 2), 0), (.16, .15, .15, .1)) for i, j in zip(z[:-1], z[1:])]
    rng = np.random.default_rng(6)
    for i in range(70): x, vv = rng.uniform(6.62, 7.6), rng.uniform(0, h + 2.4); g = rng.uniform(.75, 1.5); caixa(D, f, *U(x, .3), vv, vv + .14, .75, .765, tuple(np.array(PED) * g), .1, 'f')
    for x, n in ((-.9, 7.5), (7.95, 5.4)):       # varandas
        a, b = U(x, n); caixa(B['mobil'], f, a, b, 2.75, 2.98, 0, 1.35, CR, .1, 'fctbed'); [caixa(D, f, z, z + .025, 2.98, 3.85, 1.27, 1.295, FERRO, .1, 'fted') for z in np.arange(a + .05, b, .15)]; caixa(D, f, a, b, 3.85, 3.9, 1.25, 1.31, FERRO, .1, 'ftcb')
    for x in (.6, 3.4): mt(D, f, U(x, 2.4)[0], .75, 2.4, 1.6, BRANCO, 2); a, b = U(x, 2.4); [caixa(D, f, z, z + .03, .75, 2.35, .1, .13, BRANCO, .1, 'fed') for z in np.arange(a, b, .2)]; m.bairros._toldo(D, f, a - .1, b + .1, 2.7, .45, VD, .15)
    m.centro._estore(D, f, U(.7, 2.3)[0], 3.2, 2.3, 2.1); mt(D, f, U(3.7, 2.3)[0], 3.05, 2.3, 2.2, BRANCO, 2); mt(D, f, U(9., 1.8)[0], 3.05, 1.8, 2.2, BRANCO, 2); mt(D, f, U(8.7, 2.4)[0], .05, 2.4, 2.3, BRANCO, 3); m.bairros._toldo(D, f, *U(8.3, 3.8), 2.72, 1.5, VD)
    for i, k in enumerate(((.70, .08, .07), (.72, .50, .08), (.70, .08, .07), (.20, .45, .15), (.72, .35, .06))): a, b = U(11.35 + .0 if i > 2 else 7.95 + .0, .55); z = .28 * (i % 3); caixa(D, f, a, b, z, z + .26, .25 + .1 * (i > 2), .75, k, .1, 'fctbed')
    g = lado(e_, ne, y, u); sul = g.t @ (ne - e_) > 0; V = lambda x, n: x if sul else g.L - x - n; [caixa(D, g, V(4.2 + .62 * (i % 3), .56), V(4.2 + .62 * (i % 3), .56) + .56, .3 * (i // 3), .3 * (i // 3) + .28, .1, .55, (.62, .06, .06), .1, 'fctbed') for i in range(12)]; mt(D, g, V(1.4, 1.2), .05, 1.2, 2.2, FERRO); [m.centro._estore(D, g, V(x, 1.4), 3.7, 1.4, 1.4) for x in (1.5, 5.5, 10.5)]; m.centro._estore(D, g, V(9.5, 1.4), 1., 1.4, 1.3)
    for r in R:
        if r.n @ f.n < .8 and r.n @ g.n < .8: [m.centro._estore(D, r, x, z, 1.3, 1.25) for x in np.arange(1.5, r.L - 2, 4.2) for z in (1., 4.)]
# ---------------------------------------------------------------- exteriores
def _muro(m, pts, alto, cor, capa=CAPA, grade=0., suave=5):
    """Muro com topo suave (metros acima do chao mais alto dos dois lados), capa clara e, por cima, grade branca."""
    c = np.array(LineString(pts).segmentize(2.).coords); t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; y = np.array([max(_y(m, p), _y(m, p + k * 1.1), _y(m, p - k * 1.1)) for p, k in zip(c, n)]) + alto
    y = np.convolve(np.pad(y, suave // 2, 'edge'), np.ones(suave) / suave, 'valid') if suave > 1 else y
    for a, b, u, v in zip(c[:-1], c[1:], y[:-1], y[1:]):
        murete(m, a, b, min(_y(m, a), _y(m, b)) - 2.4, u, v, cor); r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; H = lambda x: u + (v - u) * x / r.L
        def tabua(x0, x1, v0, v1, o0, o1, cr):
            for o, s in ((o1, 1), (o0, -1)): face(D, [(r.p(x, 0, o)[0], H(x) + z, r.p(x, 0, o)[2]) for x, z in ((x0, v0), (x1, v0), (x1, v1), (x0, v1))], r.d3(0, 0, s), (*cr, .1))
            face(D, [(r.p(x, 0, o)[0], H(x) + v1, r.p(x, 0, o)[2]) for x, o in ((x0, o0), (x1, o0), (x1, o1), (x0, o1))], (0, 1, 0), (*cr, .1))
        if capa: tabua(0, r.L, 0, .07, -.16, .16, capa)
        if grade: tabua(0, r.L, grade, grade + .05, -.03, .03, BRANCO); [tabua(x, x + .05, .07, grade, -.02, .02, BRANCO) for x in np.arange(.06, r.L, .2)]
    return c, y
def _portao(m, eixo, dir_, L, y, alto=1.55):
    """Folha de grades brancas, aberta para dentro."""
    r = Ref(eixo, eixo + dir_ * L, y); B = m.chunks[m.cid(*eixo)]['mobil']; caixa(B, r, 0, L, .08, .5, -.025, .025, BRANCO, .1, 'ftcb'); caixa(B, r, 0, L, alto - .06, alto, -.03, .03, BRANCO, .1, 'ftcb'); [caixa(B, r, x, x + .05, .5, alto + .1, -.02, .02, BRANCO, .1, 'ftced') for x in np.arange(0, L, .16)]
def _ext_quinta(m):
    hg = _h['g']; y = _h['y']; den = np.array([-.74, -.67]); lon = (P0 - P1) / math.dist(P0, P1); B = m.chunks[m.cid(*P0)]; CZ = (.52, .51, .48)
    _muro(m, RUA_Q[:3], 1.45, AM, CAPA, .65); _muro(m, RUA_Q[2:], 1.7, AM); _muro(m, RETEM, .12, AM, CAPA, .8); _muro(m, SUL, 1.5, AM); _muro(m, [P2 - lon * .25, P3], 1.75, AM); _muro(m, [P3, MURO_E[0]], 1.75, AM); _muro(m, MURO_E, 1.5, CZ, None); _muro(m, MURO_N, 1.5, CZ, None)
    for p in (P0, P1, P2):
        _pilar(m, p, 2.05 + max(0, hg - _y(m, p)), AM, .27); q = hg + 2.05; D = B['detalhe']; caixa(D, Ref(p - [.33, 0], p + [.33, 0], q), 0, .66, 0, .1, -.33, .33, CAPA, .1)
        if p is not P2: tubo(D, *p, q + .1, q + .3, .04, FERRO, .1, 5); tubo(D, *p, q + .3, q + .62, .12, (.80, .78, .66), .3, 6); tubo(D, *p, q + .62, q + .68, .16, FERRO, .1, 6)
    for p, s in ((P0, 1), (P1, -1)): e = p - lon * s * .33 + den * .3; _portao(m, e, den, 2.15, hg)
    _portao(m, P1 - lon * .3, (P2 - P1) / math.dist(P1, P2), math.dist(P1, P2) - .6, hg); a = P2 + (P3 - P2) * .45; r = lado(a, a + (P3 - P2) / math.dist(P2, P3) * .9, hg, -den); [caixa(B['detalhe'], r, u, u + .4, .75, 1.2, .11, .15, (.62, .62, .60), .1, 'fcbed') for u in (0, .5)]
    # entrada de cima, pela Rua do Fontenario: portico amarelo com o portao de enrolar recolhido
    d = X((-1991.7, 171.3))[0] - X((-1996.6, 167))[0]; d /= np.hypot(*d); t = np.array([-d[1], d[0]]); p = PORTAO_N; yn = _y(m, p) + .05; r = lado(p - t * 2.75, p + t * 2.75, yn, d); C = m.chunks[m.cid(*p)]
    for u in (0, 4.9): caixa(C['muro_reboco'], r, u, u + .6, -2, 3.2, -.5, .5, AM, .1, 'fted')
    caixa(C['muro_reboco'], r, 0, 5.5, 2.75, 3.6, -.5, .5, AM, .1); caixa(C['detalhe'], r, -.2, 5.7, 3.6, 3.75, -.65, .65, CAPA, .1); P = r.p; [face(C['detalhe'], (P(.3, 3.75, o), P(5.2, 3.75, o), P(2.75, 4.35, o), P(2.75, 4.35, o)), r.d3(0, 0, s), (*AM, .1)) for o, s in ((.5, 1), (-.5, -1))]; caixa(C['detalhe'], r, .6, 4.9, 2.5, 2.78, -.12, .12, BRANCO, .1, 'ftb')
    q = lambda u, o=0: np.array(r.p(u, 0, o))[[0, 2]]
    for u in (0, 5.5): e = min((MURO_E[-1], MURO_N[0]), key=lambda s: math.dist(s, q(u))); math.dist(e, q(u)) > .3 and _muro(m, [q(u), e], 1.5, CZ, None, suave=1)
    # anexo comprido, casas velhas de pedra e espigueiro
    def telheiro(v, h, layer, cor, tel, inc=.32, bx=.3):
        g = Polygon(v); c = _anel(g); B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]; y = float(np.median([_y(m, s) for s in c])) + .1; m.wall_ring(B, layer, c, min(_y(m, s) for s in c) - 1, y + h, cor, .1, y); m.hip(B, g, y + h, inc, bx, np.array(tel), .4); return [Ref(c[i], c[(i + 1) % len(c)], y) for i in range(len(c))], B['detalhe']
    R, D = telheiro(ANEXO, 2.9, 'muro_reboco', AM, (.40, .24, .21)); r = max(R, key=lambda r: r.n[0] * 1. + r.L * .01); [m.centro._estore(D, r, u, .9, 1.5, 1.2) for u in np.arange(1.5, r.L - 2, 3.4)]
    for v in VELHAS: R, D = telheiro(v, 2.9, 'muro_pedra', (.62, .58, .52), (.50, .29, .21)); r = max(R, key=lambda r: r.L * .1 + r.n[0]); caixa(D, r, r.L / 2 - .5, r.L / 2 + .5, .1, 2., 0, .05, (.30, .17, .10), 0, 'f'); caixa(D, r, 1., 1.7, 1.1, 1.8, 0, .05, (.42, .24, .14), 0, 'f')
    p = ESPIG; y = _y(m, p); B = m.chunks[m.cid(*p)]; D = B['detalhe']; r = Ref(p - [1.25, 0], p + [1.25, 0], y)
    for u in (.05, 2.1): caixa(B['muro_reboco'], r, u, u + .35, -.5, 1.05, -1., 1., (.56, .54, .48), .1, 'fted')
    caixa(B['muro_reboco'], r, -.1, 2.6, 1.05, 1.2, -1.2, 1.2, (.58, .54, .44), .1); K = lambda s, h: [(p[0] + a * s[0], y + h, p[1] + b * s[1]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; b0, b1 = K((1.05, .95), 1.2), K((1.45, 1.3), 3.1); MAD = (.26, .20, .16)
    for i in range(4):
        j = (i + 1) % 4; n = np.array([(b0[i][0] + b0[j][0]) / 2 - p[0], 0, (b0[i][2] + b0[j][2]) / 2 - p[1]]); face(B['mobil'], (b0[i], b0[j], b1[j], b1[i]), n, (*MAD, .1)); A0, A1, B0, B1 = (np.array(v) for v in (b0[i], b0[j], b1[i], b1[j])); nn = n / np.linalg.norm(n) * .012
        for k in range(1, 12): s = k / 12; a, b = A0 + (A1 - A0) * s, B0 + (B1 - B0) * s; w = (A1 - A0) / 12 * .12; face(D, (a - w + nn, a + w + nn, b + w + nn, b - w + nn), n, (.13, .10, .08, 0))
    m.hip(B, Polygon([(v[0], v[2]) for v in b1]), y + 3.1, .75, .45, np.array([.42, .27, .20]), .3)
def _ext_mercado(m):
    CR, VD = (.80, .76, .66), (.04, .20, .15); G = m.bairros._gradeamento; G(m, FRENTE_M, .75, .85, CR); G(m, FRENTE_M2, .75, .85, CR); G(m, LADO_M, 1.7, 0, (.68, .66, .60)); _pilar(m, FRENTE_M2[-1], 1.5, CR, .2); _pilar(m, LADO_M[0], 1.7, CR, .2)
    # portal com telhado
    a, b = FRENTE_M[-1], FRENTE_M2[0]; r = lado(a, b, min(_y(m, a), _y(m, b)) + .05, np.array([-.5, .85])); B = m.chunks[m.cid(*a)]; D = B['detalhe']; L = r.L; [caixa(B['muro_reboco'], r, u, u + .3, -.6, 2.35, -.16, .16, CR, .1, 'fted') for u in (.0, L - .3)]; caixa(D, r, 0, L, 2.2, 2.38, -.16, .16, CR, .1); g = Polygon([np.array(r.p(u, 0, o))[[0, 2]] for u, o in ((-.5, -.75), (L + .5, -.75), (L + .5, .75), (-.5, .75))]); m.hip(B, g, r.y + 2.4, .55, .12, np.array([.50, .25, .19]), .3)
    c = L / 2; W = L - .7; caixa(B['mobil'], r, .35, L - .35, .1, 1.05, -.02, .02, VD, .1, 'ftc'); [caixa(D, r, x, x + .03, 1.05, 1.75, -.015, .015, VD, .1, 'fted') for x in np.arange(.4, L - .4, .13)]
    # painel da rua: moldura vermelha, letras verdes e trevo
    p = M((868, 1150))[0]; y = _y(m, p); B = m.chunks[m.cid(*p)]; D = B['detalhe']; tubo(B['mobil'], *p, y - .3, y + 2.7, .05, (.80, .80, .80), .3, 6); n = np.array([.83, .55]); BR, VM, V1, V2 = (.88, .88, .87), (.72, .16, .17), (.16, .46, .27), (.05, .27, .19); r0 = lado(p - np.array([-n[1], n[0]]) * .72, p + np.array([-n[1], n[0]]) * .72, y + 2.7, n); caixa(D, r0, 0, 1.44, 0, 2.3, -.08, .08, BR, .1)
    for s in (1, -1):
        r = r0 if s > 0 else Ref(np.array(r0.p(1.44, 0, 0))[[0, 2]], np.array(r0.p(0, 0, 0))[[0, 2]], y + 2.7); esq = True; o = .085; X_ = lambda x, w: (x, x + w)
        dr = r.t @ np.array([r.n[1], -r.n[0]]) > 0; X_ = (lambda x, w: (x, x + w)) if dr else (lambda x, w: (1.44 - x - w, 1.44 - x))       # x da esquerda para a direita de quem le
        for x, w, v0, v1 in ((.1, .1, .12, 2.15), (.1, 1.24, 2.05, 2.15), (.1, 1.02, .12, .22), (1.05, .08, .12, .5)): caixa(D, r, *X_(x, w), v0, v1, .08, o, VM, .1, 'f')
        [_placa(m, *r.p(sum(X_(x, w)) / 2, v, .1), r.n, w, h, t, BR, k) for x, w, v, h, t, k in ((.28, 1.08, 1.72, .26, 'MERCADO', V1), (.28, 1.08, 1.45, .26, 'INÊS REIS', V2), (.32, .9, 1.0, .17, 'Loja Alimentar', (.36, .46, .44)))]
        for i, (dx, dz) in enumerate(((-1, 1), (1, 1), (1, -1), (-1, -1))):       # quatro folhas em coracao
            for a in ((.055, .15), (.15, .055)): k = np.linspace(0, 2 * math.pi, 11); cx, cz = 1.09 + dx * a[0], .62 + dz * a[1]; c = lambda t: r.p(sum(X_(cx + .085 * math.cos(t), 0)) / 2, cz + .085 * math.sin(t), .09); [face(D, (r.p(sum(X_(cx, 0)) / 2, cz, .09), c(t0), c(t1), c(t1)), r.d3(0, 0, 1), (*(V1 if i in (0, 2) else VM), .1)) for t0, t1 in zip(k[:-1], k[1:])]
    # imagem branca, palmeiras, bordos e canteiro
    p = M((760, 960))[0]; y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; BR = (.86, .86, .84); tubo(D, *p, y - .1, y + .5, .4, (.70, .68, .62), 0, 8); tubo(D, *p, y + .5, y + 1.95, .2, BR, .1, 8); tubo(D, *p, y + 1.95, y + 2.25, .11, BR, .1, 7); r = Ref(p - np.array([.83, .55]) * .75, p + np.array([.83, .55]) * .75, y); caixa(D, r, 0, 1.5, 1.68, 1.86, -.08, .08, BR, .1)
    for q, s in zip(M((690, 985), (665, 940), (800, 1050), (840, 1000)), (1.5, 1.2, 1.9, 1.3)): D = m.chunks[m.cid(*q)]['detalhe']; y = _y(m, q); s > 1.4 and tubo(D, *q, y - .1, y + s * .8, .13, (.34, .26, .19), 0, 7); m.locais.cica(D, *q, y + (s * .8 - .3 if s > 1.4 else 0), s * .8)
    import jardins
    rng = np.random.default_rng(4); [jardins._hortensia(m, *q, rng, k) for q, k in zip(M((715, 1010), (735, 1035), (790, 1000), (820, 960), (650, 990)), ((.62, .10, .22), (.62, .10, .22), (.34, .06, .10), (.34, .06, .10), (.80, .60, .55)))]
def exteriores(m, CHAO):
    if not feito(m): return
    _ext_quinta(m); _ext_mercado(m); via = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.05), m.BU.intersection(g.buffer(5)), m.SW.intersection(g.buffer(5)), *RELVA_Q, RELVA_M, Polygon(ANEXO)]))
    for g, k, c in ((shapely.union_all([LOTE_Q.difference(Polygon(Q((300, 345), (300, 125), (660, 125), (640, 345)))), LineString([P0, P1]).buffer(1.7)]), 0, 158), (RAMPA, 255, 140), (LOTE_M.difference(RAMPA), 0, 185)): CHAO += [(q, k, c) for q in m.polys(via(g)) if q.area > .5]
    m.OCUPADO += [LOTE_Q, LOTE_M, ANDRE.buffer(.5)]
def relvados(m): return [*RELVA_Q, RELVA_M] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    return [(*p, 2, s) for p, s in zip([*N((785, 1220), (825, 1360), (860, 580), (1000, 470)), *Q((680, 1400), (740, 1390), (620, 1500), (700, 1540)), *M((850, 1010))], (.55, .4, .7, .6, .7, .8, .9, .8, .5))]
