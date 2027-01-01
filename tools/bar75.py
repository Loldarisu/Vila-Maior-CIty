"""Esplanada & Bar 75 com o cruzamento da N222 com a N223, e Cafe Dias, pedidos pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno do alcatrao, das ilhas, das zonas zebradas, dos muros, dos patios e dos edificios. Aproximado, visto nas capturas: alturas, janelas, faixas, letreiros, guarda-sois, plantas, placas de direcao e portico."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, dentro
from gassamar import lado, murete

J = lambda *p: X(*[(-960 + x * .0611111, 500 + z * .0611111) for x, z in p])       # pontos lidos na ortofoto, cruzamento
F = lambda *p: X(*[(-1757 + x * .04, 293 + z * .04) for x, z in p])                 # Cafe Dias
VIDRO, CAIX, FERRO, BRANCO = (.07, .09, .11), (.13, .13, .14), (.10, .12, .12), (.90, .90, .88)

# ---- cruzamento
CORTE = Polygon(J((250, 380), (560, 380), (560, 170), (850, 170), (960, 700), (1790, 700), (1790, 1240), (1130, 1500), (880, 1650), (480, 1650), (620, 1100), (560, 760), (250, 700)))
ASFALTO = Polygon(J((250, 466), (340, 492), (430, 497), (500, 474), (553, 415), (592, 320), (611, 250), (623, 170), (764, 170), (752, 300), (764, 420), (787, 520), (830, 625), (890, 706), (960, 766), (1040, 811), (1150, 851), (1290, 891), (1440, 921), (1600, 938), (1735, 934), (1790, 920),
                    (1790, 1084), (1720, 1105), (1600, 1145), (1450, 1195), (1300, 1245), (1155, 1305), (1020, 1408), (885, 1545), (817, 1650), (627, 1650), (700, 1530), (760, 1440), (815, 1350), (850, 1240), (868, 1130), (865, 1030), (830, 930), (770, 830), (700, 760), (645, 722), (250, 618)))
PONTAS = J((250, 540), (693, 170), (1790, 1000), (722, 1650))       # por aqui o alcatrao continua
# contorno pintado e lancil de cada ilha, coordenadas do mapa grande (ilhas.py)
_g = lambda *p: tuple((-960 + x * .0611111, 500 + z * .0611111) for x, z in p)
ILHAS = [((-898, 561), _g((945, 880), (1085, 1000), (1105, 1050), (1098, 1108), (1010, 1040), (955, 960)), _g((957, 903), (1075, 1006), (1094, 1052), (1088, 1090), (1016, 1032), (965, 955)), True),
         ((-881, 563), _g((1150, 940), (1500, 1020), (1235, 1100), (1215, 1040)), _g((1178, 957), (1408, 1016), (1410, 1028), (1238, 1074), (1224, 1034)), True),
         ((-901, 574), _g((948, 1105), (1020, 1195), (920, 1300)), _g((953, 1126), (1006, 1192), (944, 1240)), True),
         ((-920, 529), _g((694, 215), (681, 420), (674, 520), (660, 552), (641, 485), (650, 420)), _g((680, 395), (675, 510), (661, 536), (648, 484), (656, 420)), True)]
SITIOS = [(*c, 'ilha', 'calcada', dict(poly=p, lancil=k, riscas=r)) for c, p, k, r in ILHAS]
MEDIANAS = [Polygon(J((1235, 1172), (1290, 1148), (1640, 1048), (1710, 1040), (1650, 1078), (1300, 1174))), Polygon(J((914, 1420), (905, 1453), (810, 1558), (735, 1642), (722, 1640), (780, 1545), (860, 1452)))]
SETAS = [((1560, 1056), (-1, .24)), ((1335, 1113), (-1, .29)), ((975, 1412), (.77, -.64)), ((893, 940), (.42, .91)), ((1300, 930), (-1, -.2)), ((898, 1170), (-.05, 1))]
# ---- bar
MURO = J((660, 790), (745, 870), (810, 960), (838, 1060), (838, 1170), (815, 1280), (760, 1400), (690, 1480), (650, 1530)); FUNDO = J((650, 1530), (520, 1500), (375, 1380), (430, 1270), (520, 1010), (600, 745), (660, 790)); LOTE = Polygon([*MURO, *FUNDO[1:-1]])
SALA = Polygon(J((518, 1010), (735, 1087), (640, 1348), (425, 1270))); COZ = Polygon(J((418, 1272), (615, 1345), (570, 1462), (373, 1382))); BEGE = Polygon(J((1130, 245), (1295, 300), (1195, 600), (1002, 538), (1057, 371)))
MESAS_Q = [Polygon(J((637, 928), (703, 878), (760, 955), (695, 1003))), Polygon(J((601, 1402), (643, 1355), (693, 1405), (646, 1450)))]
# ---- Cafe Dias
TELH_D = Polygon(F((1350, 655), (1080, 885), (1415, 1295), (1612, 1128))); CORPO_D = TELH_D.buffer(-1.05, join_style=2); PT = Polygon(F((1363, 293), (1422, 364), (1360, 414), (1302, 343)))
ROSA = Polygon(F((470, 1112), (738, 905), (935, 1155), (718, 1440))); LOTE_R = Polygon(F((320, 1055), (485, 940), (625, 883), (700, 883), (762, 922), (988, 1245), (628, 1496)))
MURO_D = F((862, 688), (1170, 432)); MURO_M = F((893, 838), (940, 930), (1035, 1015), (1130, 1130), (1270, 1310)); LOTE_D = Polygon(F((862, 688), (1185, 420), (1260, 395), (1365, 478), (1390, 640), (1430, 700), (1650, 1100), (1440, 1330), (1270, 1310), (1130, 1130), (1035, 1015), (940, 930), (893, 838))); PATIO_D = Polygon(F((862, 688), (1185, 420), (1260, 395), (1365, 478), (1390, 640), (1430, 700), (1100, 930), (1035, 1015), (940, 930), (893, 838)))
SALM, TIJ = (.62, .33, .25), (.42, .12, .09)
# ---- estacionamento ao longo da N222, a poente do bar: baia em alcatrao, passeio estreito e muro de blocos com o pinhal por tras
K = lambda *p: X(*[(-1005 + x * .08, 500 + z * .08) for x, z in p])
PARQUE = K((-228, 280), (-196, 280), (0, 338), (170, 377), (330, 424), (510, 475), (716, 527)); PARQ_G = Polygon([*PARQUE, *K((758, 462), (300, 330), (0, 230), (-228, 170))]); APRON = Polygon(K((716, 531), (758, 440), (850, 465), (800, 562)))
NOMES = ('bar75', 'cozinha75', 'bege75', 'dias', 'pt_dias', 'rosa_dias')

LOTE_NORTE = Point(X((-985, 505))[0])
def feito(m): return dentro(m, LOTE) and dentro(m, LOTE_D)
def _y(m, p): return float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
_cor = lambda c: lambda v: (*c, 0)
# ---------------------------------------------------------------- estradas
def estradas(m, roads, parte):
    if not feito(m): return
    x0 = X((0, 0))[0]; perto = lambda n, p, d=2.: next(r for r in roads if r.name == n and min(math.dist(r.xz[0], p), math.dist(r.xz[-1], p)) < d and r.g.distance(Point(X(alvo[n])[0])) < 9)
    alvo = {'Avenida da Liberdade': (-868.3, 564.8), 'Rua do Larvão': (-918, 514.7), 'Rua do Moliceiro': (-1700, 368)}
    r = perto('Avenida da Liberdade', X((-889.1, 574.8))[0]); px = (r.xz[:, 0] - x0[0] + 960) / .0611111; t = np.gradient(r.xz, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; n *= np.sign(n[:, 1])[:, None]
    m.locais._mexe(r, n * np.interp(px, (1250, 1440, 1620, 1829), (0, 2.1, 2.1, 0))[:, None])       # o eixo passa pela zona zebrada
    r = perto('Rua do Larvão', X((-921.5, 539.7))[0]); z = r.xz[:, 1] - x0[1]; i = next(k for k in (range(len(z)) if abs(z[0] - 539.7) < 2 else range(len(z) - 1, -1, -1)) if z[k] < 514); a, b = parte(r, i); q = a if abs(a.xz[0, 1] - x0[1] - 539.7) < 2 or abs(a.xz[-1, 1] - x0[1] - 539.7) < 2 else b
    q.w = q.wantes = 10.8; roads[roads.index(r)] = a; roads.append(b)
    j = X((-1727, 321))[0]; r = perto('Rua do Moliceiro', j, 4); r.w = r.wantes = 5.6; m.locais._mexe(r, np.interp(np.hypot(*(r.xz - j).T), (2, 8, 18, 36), (0, .95, .95, 0))[:, None] * np.array([-.83, .55]))
def pavimento(m):
    if not feito(m): return
    m.RU[1] = shapely.union_all([m.RU[1].difference(CORTE), ASFALTO]).difference(LOTE_D).buffer(0); m.RU[2] = m.RU[2].difference(ASFALTO); m.RU[3] = m.RU[3].difference(ASFALTO); m.SEM_MARCAS = getattr(m, 'SEM_MARCAS', Polygon()).union(CORTE)
    m.RU[1] = m.RU[1].union(PARQ_G.difference(LOTE)).buffer(0)
def passeios(m):
    if not feito(m): return Polygon()
    return shapely.union_all([LineString(MURO).buffer(2.6).intersection(CORTE.buffer(6)), LineString(MURO_M[:3]).buffer(.4), PARQ_G.buffer(1.7, join_style=2).difference(m.RALL).intersection(LineString(PARQUE).buffer(2., cap_style=2)), APRON.difference(m.RALL)]).difference(shapely.union_all([LOTE, ASFALTO, LOTE_D]))
def rebaixos(m): return [APRON] if feito(m) else []       # rampa em blocos do portao ao lado do parque
def limpo(): return shapely.union_all([PARQ_G.buffer(2.6), APRON.buffer(.3), LOTE.buffer(.5), LOTE_D, PT.buffer(.5), LOTE_R, BEGE, CORTE.intersection(ASFALTO.buffer(1.5))])
def edificios(m, bld):
    if not feito(m): return
    m.centro.troca(m, bld, shapely.union_all([SALA, COZ, BEGE, *MESAS_Q]), ((SALA, 'bar75', (170, 172, 172)), (COZ, 'cozinha75', (110, 110, 108)), (BEGE, 'bege75', (150, 100, 80)))); m.centro.troca(m, bld, shapely.union_all([TELH_D, PT, LOTE_R]), ((TELH_D, 'dias', (150, 100, 82)), (PT, 'pt_dias', (120, 118, 110)), (ROSA, 'rosa_dias', (84, 84, 88))))
def relevo(m):
    if not feito(m): return
    for g, k in ((LOTE, .9), (PATIO_D, .75)):
        i = shapely.contains_xy(g.buffer(-.9), m.X, m.Z); n = np.median(m.H[i]); m.H[i] += (n - m.H[i]) * k
# ---------------------------------------------------------------- edificios
def casa(m, g, qual):
    c = g.centroid; {'bar75': _bar, 'cozinha75': _cozinha, 'bege75': _bege, 'dias': _dias, 'pt_dias': _pt, 'rosa_dias': _rosa}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _anel(g): return np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]
def _tecto(D, P, cor, b=.15):
    """Agua de cobertura vista dos dois lados."""
    P = np.array(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n = n * np.sign(n[1] or 1)
    for s in (1, -1): face(D, P if len(P) == 4 else [*P, P[-1]], n * s, (*cor, b))
def _bar(m, B):
    """Metade fechada com cobertura de chapa clara, metade aberta com pilares pretos, viga e cobertura translucida."""
    D = B['detalhe']; a, b, c, d = J((518, 1010), (735, 1087), (640, 1348), (425, 1270)); y = float(np.median([_y(m, p) for p in (a, b, c, d)])) + .12; e = y + 3.1; k = .5; p, q = a + (b - a) * k, d + (c - d) * k; W = Polygon([a, p, q, d]); base = min(_y(m, s) for s in (a, b, c, d)) - .8
    m.wall_ring(B, 'muro_reboco', _anel(W), base, e, (.30, .30, .31), .1, y); o = lambda s, h: (s[0], h, s[1]); r0, r1 = (a + p) / 2 + (d - a) * .22, (d + q) / 2 - (d - a) * .22; f = .35; u = (b - a) / math.dist(a, b) * f; v = (d - a) / math.dist(a, d) * f; A_, P_, Q_, D_ = a - u - v, p - v, q + v, d - u + v; h = e + 1.9
    for g in ((o(A_, e), o(P_, e), o(r0, h)), (o(P_, e), o(Q_, e), o(r1, h), o(r0, h)), (o(Q_, e), o(D_, e), o(r1, h)), (o(D_, e), o(A_, e), o(r0, h), o(r1, h))): _tecto(D, g, (.66, .68, .69), .35)
    for i in range(1, 14):       # juntas da chapa
        for e0, e1, t0, t1 in ((P_, Q_, r0, r1), (A_, D_, r0, r1)): s, t = e0 + (e1 - e0) * i / 14, t0 + (t1 - t0) * np.clip((i / 14 - .22) / .56, 0, 1); k_ = v / f * .03; hh = e + (h - e) * min(1, (i / 14) / .22, (1 - i / 14) / .22); s1 = s + (t - s) * min(1, (i / 14) / .22, (1 - i / 14) / .22); _tecto(D, (o(s - k_, e + .03), o(s + k_, e + .03), o(s1 + k_, hh + .03), o(s1 - k_, hh + .03)), (.50, .52, .53), .3)
    b1, c1 = b + u * 1.5 - v, c + u * 1.5 + v; _tecto(D, (o(p - v, e + .12), o(b1, e - .12), o(c1, e - .12), o(q + v, e + .12)), (.82, .80, .72), .1); _tecto(D, (o(p, .02 + y), o(b, .02 + y), o(c, .02 + y), o(q, .02 + y)), (.30, .29, .28), .1)
    for s0, s1, n, vid in ((b, c, 5, (3, 4)), (p, b, 2, ()), (q, c, 2, (0, 1))):       # lado da rua, norte e sul
        r = lado(s0, s1, y, (s0 + s1) / 2 - np.array([SALA.centroid.x, SALA.centroid.y])); dir_ = r.t @ (s1 - s0) > 0; caixa(D, r, -.1, r.L + .1, 2.62, 2.95, -.12, .1, CAIX, .1)
        for i in range(n + 1): z = r.L * i / n; caixa(m.chunks[m.cid(*s0)]['mobil'], r, z - .09, z + .09, -.6, 2.7, -.1, .08, CAIX, .1, 'fted')
        for i in range(n):
            z = (i if dir_ else n - 1 - i) * r.L / n
            if i in vid: caixa(D, r, z + .1, z + r.L / n - .1, .1, 2.6, -.02, .0, (.16, .20, .22), .9, 'ft'); caixa(D, r, z + r.L / n / 2 - .03, z + r.L / n / 2 + .03, 0, 2.62, -.04, .03, CAIX, .1, 'fted')
    r = lado(p, q, y, b - a); caixa(D, r, .4, r.L - .4, .1, 2.5, .01, .03, (.36, .24, .15), 0, 'f'); caixa(D, r, 3, 9, 0, 1.1, .5, 1.1, (.20, .13, .09), .1, 'fced'); caixa(D, r, 3, 9, 1.1, 1.16, .42, 1.18, (.55, .42, .28), .1, 'fcedb'); [caixa(D, r, 3.2 + i * .7, 3.7 + i * .7, 1.5, 1.9, .03, .06, c_, .1, 'f') for i, c_ in enumerate(((.75, .55, .2), (.3, .45, .2), (.7, .7, .65), (.6, .2, .12)) * 2)]; caixa(D, r, 10.5, 11.6, 0, 2.1, .03, .05, VIDRO, .9, 'f')
def _cozinha(m, B):
    D = B['detalhe']; c = _anel(COZ); y = max(_y(m, p) for p in c) + .05; e = y + 2.9; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - .8, e, (.86, .86, .84), .1, y); a, b, c_, d = J((418, 1272), (615, 1345), (570, 1462), (373, 1382)); o = lambda s, h: (s[0], h, s[1]); k = .62
    _tecto(D, (o(a, e + .02), o(a + (b - a) * k, e + .02), o(d + (c_ - d) * k, e + .02), o(d, e + .02)), (.34, .34, .34)); _tecto(D, (o(a + (b - a) * k, e + .25), o(b, e + .1), o(c_, e + .1), o(d + (c_ - d) * k, e + .25)), (.90, .90, .89)); r = lado(b, c_, y, b - a); m.centro._montra(D, r, 1., .9, 2.4, 1.2, CAIX, 2); caixa(D, r, r.L - 2.2, r.L - 1.2, .02, 2.1, 0, .05, CAIX, .1, 'fced')
def _bege(m, B):
    """Casa bege de dois pisos com loja por baixo, do outro lado da rua."""
    D = B['detalhe']; c = _anel(BEGE); s = J((1195, 600), (1002, 538)); y = max(_y(m, p) for p in s) + .2; e = y + 6.1; cor = (.87, .79, .60); m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, e, cor, .1, y); m.hip(B, BEGE, e, .40, .6, np.array([.46, .30, .24]), .3); f = lado(*s, y, np.array([-.3, 1.]))
    caixa(D, f, 0, f.L, 0, 3., .01, .03, (.52, .51, .49), 0, 'f'); [m.centro._montra(D, f, u, .15, w, 2.4, CAIX, k) for u, w, k in ((.6, 3.6, 3), (4.9, 1.2, 1), (6.8, 4.2, 3))]; caixa(D, f, .1, f.L - .1, 2.95, 3.12, 0, 1.1, (.88, .87, .83), .1); [m.centro._estore(D, f, u, 4., 1.8, 1.3) for u in (1.2, 5., 8.8)]
    for i in range(len(c)):
        r = Ref(c[i], c[(i + 1) % len(c)], y)
        if r.L > 5 and r.n @ f.n < .8: [m.centro._estore(D, r, u, v, 1.3, 1.25) for u in np.arange(1.5, r.L - 2, 4.) for v in (1., 4.)]
def _dias(m, B):
    """Dois pisos: cafe em baixo com toldos, habitacao em cima com varanda corrida, azulejo e beirado largo."""
    D = B['detalhe']; c = _anel(CORPO_D); fr = F((1350, 655), (1080, 885)); ctr = np.array([TELH_D.centroid.x, TELH_D.centroid.y]); y = max(_y(m, p) for p in fr) + .12; e = y + 5.9; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 3., SALM, .1, y); m.wall_ring(B, 'muro_reboco', c, y + 3., e, SALM, .1, y); m.hip(B, CORPO_D, e + .25, .36, 1.35, np.array([.40, .24, .19]), .3)
    R = [Ref(c[i], c[(i + 1) % 4], y) for i in range(4)]; f = max(R, key=lambda r: r.n @ (fr.mean(0) - ctr)); mo = max(R, key=lambda r: r.n @ (F((1040, 1090))[0] - ctr)); esq = f.t @ (fr[1] - fr[0]) > 0; U = lambda a, w: a if esq else f.L - a - w; b = lambda a, w: (U(a, w), U(a, w) + w); W = f.L
    o = lambda p, h: (p[0], h, p[1]); bei = _anel(CORPO_D.buffer(1.3, join_style=2))
    for i in range(4): p, q = c[i], c[(i + 1) % 4]; k = [min(bei, key=lambda s: math.dist(s, v)) for v in (p, q)]; face(D, (o(p, e - .02), o(q, e - .02), o(k[1], e - .06), o(k[0], e - .06)), (0, -1, 0), (.90, .89, .85, .1)); face(D, (o(k[0], e - .06), o(k[1], e - .06), o(k[1], e + .1), o(k[0], e + .1)), (*(Ref(p, q, 0).n[[0]]), 0, Ref(p, q, 0).n[1]), (.80, .78, .73, .1))
    # varanda corrida na frente, a dobrar para o Moliceiro
    AZU, BR = (.66, .52, .47), (.89, .88, .85); caixa(B['mobil'], f, -1.2, W + 1.2, 2.78, 3., 0, 1.25, BR, .1); s = mo.t @ (F((1415, 1295))[0] - F((1080, 885))[0]) > 0; V = lambda a, w: (a, a + w) if s else (mo.L - a - w, mo.L - a); caixa(B['mobil'], mo, *V(0, 4.2), 2.78, 3., 0, 1.25, BR, .1)
    caixa(D, f, 0, W, 3., 5.88, .005, .015, BR, 0, 'f'); caixa(D, mo, *V(0, 4.2), 3., 5.88, .005, .015, BR, 0, 'f')
    for a, w in ((.05, 1.3), (4.3, 2.7), (9.4, 1.3)): caixa(D, f, *b(a, w), 3., 5.88, .015, .03, AZU, 0, 'f'); [caixa(D, f, *b(a + .08 + i * .325, .12), 3.1 + j * .325, 3.22 + j * .325, .03, .034, (.84, .79, .74), 0, 'f') for i in range(int(w / .325)) for j in range(8)]
    for a, w in ((1.75, 2.2), (7.1, 2.1), (10.9, .9)): a < W - w and m.centro._montra(D, f, U(a, w), 3.1, w, 2., (.45, .42, .36), 2)
    def grade(r, u0, u1, v):
        for u in np.arange(u0, u1 + .01, .14): caixa(D, r, u - .008, u + .008, v, v + .85, 1.17, 1.186, TIJ, .1, 'ft')
        for h in (.05, .85): caixa(D, r, u0, u1, v + h, v + h + .04, 1.15, 1.2, TIJ, .1, 'ftc')
    grade(f, -1.1, W + 1.1, 3.); grade(mo, *sorted(V(0, 4.1)), 3.)
    for a, w in ((3.0, 2.7), (7.4, 2.8)): caixa(D, f, *b(a, w), 2.75, 3.95, 1.2, 1.32, SALM, .1, 'fcbed')
    p = f.p(U(7.6, 2.3) + 1.15, 3.45, 1.34); _placa(m, *p, f.n, 2.2, .42, 'TAPAS BAR', (.42, .62, .10), (.08, .09, .06))
    for i in range(7): q = f.p(.8 + i * (W - 1.6) / 6, 3.02, .95); caixa(D, Ref(np.array([q[0], q[2]]) - f.t * .2, np.array([q[0], q[2]]) + f.t * .2, q[1]), 0, .4, 0, .25, -.12, .12, (.45, .25, .18), .1, 'fced'); [tubo(D, q[0] + f.t[0] * .1 * z, q[2] + f.t[1] * .1 * z, q[1] + .25, q[1] + .65, .09, (.20, .36, .14), 0, 5) for z in (-1, 1)]
    # res do chao
    VM = (.27, .03, .05); caixa(D, f, 0, W, 0, .75, .01, .04, (.62, .60, .56), 0, 'fc'); caixa(D, f, *b(4.2, 1.7), .02, 2.3, .04, .06, CAIX, .1, 'f'); m.centro._montra(D, f, U(1.1, 2.8), .85, 2.8, 1.35, CAIX, 2); m.centro._montra(D, f, U(6.3, 2.2), .85, 2.2, 1.35, CAIX, 2); caixa(D, f, *b(9.3, 1.1), .02, 2.2, .04, .07, (.45, .28, .18), .1, 'f')
    for a, w in ((.2, 8.5), (W - 2.9, 2.9)): m.bairros._toldo(D, f, *b(a, w), 2.75, 2.1, VM); q = f.p(U(a, w) + w / 2, 2.06, 2.13); w > 4 and _placa(m, *q, f.n, 1.8, .2, 'TAPAS BAR', VM, (.92, .90, .86))
    for a in (.4, 4.4, 8.4): caixa(D, f, *b(a, .05), 0, 2.2, 2., 2.05, TIJ, .1, 'fted')
    for a, w in ((2.2, 1.9), (6.4, 1.7), (11., 1.5), (14.5, 1.5)):
        if a + w < mo.L: q = V(a, w); m.centro._montra(D, mo, q[0], 1., w, 1.2, BR if a > 8 else CAIX, 2); a > 4 and m.centro._montra(D, mo, q[0], 4., w, 1.25, BR if a > 8 else CAIX, 2)
    for r in R:
        if r is not f and r is not mo: [m.centro._estore(D, r, u, v, 1.3, 1.2) for u in np.arange(2, r.L - 2.2, 4.5) for v in (1., 3.9)]
def _pt(m, B):
    c = _anel(PT); y0 = min(_y(m, p) for p in c); m.wall_ring(B, 'betao', c, y0 - 1, y0 + 8.6, (.60, .59, .55), .1, y0); o = _anel(PT.buffer(.18, join_style=2)); D = B['detalhe']; [caixa(D, Ref(o[i], o[(i + 1) % 4], y0 + 8.6), 0, math.dist(o[i], o[(i + 1) % 4]), 0, .16, -.3, 0, (.42, .41, .39), 0, 'fcbt') for i in range(4)]; m.bairros._plano(m, B, PT, y0 + 8.62, (.45, .44, .42))
    r = max((Ref(c[i], c[(i + 1) % 4], y0) for i in range(4)), key=lambda r: r.n @ np.array([-.75, -.65])); caixa(D, r, r.L / 2 - .5, r.L / 2 + .5, .1, 2.1, 0, .04, (.30, .36, .34), .1, 'fced'); [caixa(D, r, r.L / 2 - .35, r.L / 2 + .35, v, v + .5, 0, .03, (.2, .2, .2), .1, 'f') for v in (5.4, 7.2)]
def _rosa(m, B):
    D = B['detalhe']; c = _anel(ROSA); y = max(_y(m, p) for p in c) + .15; e = y + 5.9; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, e, (.88, .68, .57), .1, y); m.hip(B, ROSA, e, .28, .6, np.array([.25, .25, .27]), .3)
    for i in range(4):
        r = Ref(c[i], c[(i + 1) % 4], y); [m.centro._estore(D, r, u, v, 1.4, 1.3) for u in np.arange(1.4, r.L - 1.8, 3.6) for v in (.95, 3.95)]
        if r.n @ np.array([.77, -.64]) > .5 or r.n @ np.array([-.6, -.8]) > .5: caixa(B['mobil'], r, .4, r.L * .6, 2.75, 2.95, 0, 1.1, BRANCO, .1); [caixa(D, r, u, u + .05, 2.95, 3.8, 1.02, 1.07, BRANCO, .1, 'fted') for u in np.arange(.45, r.L * .6, .22)]; caixa(D, r, .4, r.L * .6, 3.8, 3.87, 1., 1.09, BRANCO, .1, 'ftcb')
# ---------------------------------------------------------------- pinturas do cruzamento
LETRAS = {'S': [((1, 1), (0, 1), (0, .5), (1, .5), (1, 0), (0, 0))], 'T': [((0, 1), (1, 1)), ((.5, 1), (.5, 0))], 'O': [((0, 0), (0, 1), (1, 1), (1, 0), (0, 0))], 'P': [((0, 0), (0, 1), (1, 1), (1, .5), (0, .5))]}
def _pinturas(m):
    risco = lambda g, w: g.buffer(w / 2, cap_style=2, join_style=2); T = []; dentro_ = ASFALTO.buffer(-.38); bordas = dentro_.exterior.difference(shapely.union_all([Point(p).buffer(m_) for p, m_ in zip(PONTAS, (4.7, 4.6, 5.4, 5.9))]).intersection(ASFALTO)); extremo = shapely.union_all([LineString(J(*q)).buffer(.6) for q in (((250, 440), (250, 640)), ((600, 170), (790, 170)), ((1790, 900), (1790, 1100)), ((600, 1650), (840, 1650)))])
    T.append(risco(dentro_.exterior.difference(extremo), .15))
    T.append(risco(LineString(J((250, 542), (440, 590), (660, 655), (760, 718), (880, 818), (945, 880))), .13)); T.append(risco(LineString(J((693, 170), (694, 215))), .13)); T.append(risco(LineString(J((1710, 1040), (1790, 1008))), .13))
    for a, b in (((506, 487), (636, 566)), ((1096, 1122), (1026, 1194))): T.append(LineString(J(a, b)).buffer(.2, cap_style=2))
    for (c, d) in SETAS:
        c = J(c)[0]; d = np.array(d, float); d /= np.hypot(*d); n = np.array([-d[1], d[0]]); T += [LineString([c - d * 1.5, c + d * .7]).buffer(.08, cap_style=2), Polygon([c + d * .6 - n * .32, c + d * .6 + n * .32, c + d * 1.6])]
    for c, d in (((1008, 1112), (.62, .78)), ((585, 455), (-.06, 1))):       # STOP, lido por quem se aproxima
        c = J(c)[0]; d = np.array(d, float); d /= np.hypot(*d); n = np.array([-d[1], d[0]])
        for i, l in enumerate('STOP'): T += [LineString([c + n * (-1.12 + i * .62 + x * .4) + d * (v * 1.7 - .85) for x, v in t]).buffer(.055, cap_style=2, join_style=2) for t in LETRAS[l]]
    m.drape(shapely.union_all(T).intersection(ASFALTO), 'marcas', .045)
    import ilhas
    for g in MEDIANAS: q = np.array(g.minimum_rotated_rectangle.exterior.coords); k = int(np.argmax([math.dist(q[j], q[j + 1]) for j in range(2)])); ilhas._riscas(m, g, Polygon(), math.atan2(*(q[k + 1] - q[k])[::-1]), True)
def _painel(m, c, y, n, v, w, h, tx, cor, ct, seta=1):
    """Placa de direcao com a ponta em seta; tx vazio mostra so as costas. seta 1 aponta para a direita de quem le."""
    r = lado(np.array(c) - np.array([-n[1], n[0]]) * w / 2, np.array(c) + np.array([-n[1], n[0]]) * w / 2, y, np.array(n)); D = m.chunks[m.cid(*c)]['detalhe']; o = .06; P = r.p; dir_ = np.array([n[1], -n[0]]) if False else r.t; e = 1 if r.t @ np.array([n[1], -n[0]]) > 0 else -1; e *= seta; W = r.L; cinz = (.62, .63, .64)
    x0, x1, xp = (0, W, W + .28) if e > 0 else (W, 0, -.28)
    for s, cc in ((1, cor), (-1, cinz)):
        oo = o + .012 * s; face(D, (P(x0, v, oo), P(x1, v, oo), P(x1, v + h, oo), P(x0, v + h, oo)), (r.n[0] * s, 0, r.n[1] * s), (*cc, .2)); face(D, (P(x1, v, oo), P(xp, v + h / 2, oo), P(x1, v + h, oo), P(x1, v + h, oo)), (r.n[0] * s, 0, r.n[1] * s), (*cc, .2))
    if tx: _placa(m, *P(W / 2, v + h / 2, o + .02), r.n, W * .94, h * .74, tx, cor, ct)
def _placas(m):
    PR = (.12, .12, .13); BR = (.90, .90, .88); p = J((1295, 1018))[0]; y = _y(m, p) + .15; D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .3, y + 3.75, .05, INOX, .5, 6); n = np.array([.985, .17])
    for v, h, w, t, c, ct in ((3.35, .34, 1.45, 'V. N. GAIA', BR, PR), (2.95, .34, 1.25, 'SANDIM', BR, PR), (2.55, .34, 1.45, 'VILA MAIOR', BR, PR), (1.98, .50, 1.9, 'Z. INDUSTRIAL', (.56, .57, .55), BR), (1.5, .40, 1.7, 'CENTRO DE INSPEÇÕES', (.05, .24, .58), BR)): _painel(m, p, y, n, v, w, h, t, c, ct)
    p = J((968, 1165))[0]; y = _y(m, p) + .15; D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .3, y + 3.3, .05, INOX, .5, 6); n = np.array([.12, .99])
    for v, h, w, t, s in ((2.9, .36, 1.1, '', 1), (2.35, .48, 1.35, '', 1), (1.8, .48, 1.35, '', -1), (1.25, .48, 1.35, 'centro de inspeções', -1)): _painel(m, p, y, n if t else -n, v, w, h, t, BR, PR, s if t else -s)
    q = J((972, 1146))[0]; tubo(D, *q, y, y + .95, .28, (.09, .09, .10), .1, 9); face(D, [(q[0] + a, y + .95, q[1] + b) for a, b in ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2))], (0, 1, 0), (.04, .04, .04, .1))
    # balizador verde com a seta amarela, na ponta nascente da ilha
    q = J((1436, 1022))[0]; y = _y(m, q); D = m.chunks[m.cid(*q)]['mobil']; tubo(D, *q, y - .1, y + 1.15, .5, (.04, .11, .08), .1, 14); a0 = 0.; R = .515; P = lambda a, h: (q[0] + R * math.cos(a), y + h, q[1] - R * math.sin(a)); face(D, [(q[0] + a, y + 1.15, q[1] + b) for a, b in ((-.42, -.42), (.42, -.42), (.42, .42), (-.42, .42))], (0, 1, 0), (.05, .12, .09, .1))
    k = np.linspace(-1.05, 1.05, 13)
    for a, b in zip(k[:-1], k[1:]):       # visto de nascente a ponta fica para a direita, ou seja para norte
        for s in (1, -1): h = lambda t: .58 + s * .40 * (1.05 - t) / 2.1; g = lambda t: h(t) - s * .19 * (1 if t < .9 else .4); A = (a + b) / 2; face(D, (P(a, h(a)), P(b, h(b)), P(b, g(b)), P(a, g(a))), (math.cos(A), 0, -math.sin(A)), (.90, .55, .04, .2))
    p = J((1070, 1062))[0]; y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .2, y + 9., .09, (.62, .63, .63), .4, 7)
    for s in (1, -1): r = Ref(p, p + np.array([.8, .6]) * s * 2., y); caixa(D, r, 0, 1.6, 8.85, 8.93, -.04, .04, (.62, .63, .63), .4, 'ftcb'); caixa(D, r, 1.4, 2.2, 8.86, 9., -.14, .14, (.45, .46, .47), .4)
    import ilhas
    q = J((664, 522))[0]; ilhas.sinal(m, *q, math.pi, -45, ilhas.ALTO, .75)
# ---------------------------------------------------------------- esplanada
def _faixa(m, pts, hm):
    """Muro baixo de blocos com faixa de lona por cima, com imagens pintadas."""
    CZ = (.56, .58, .60); c = np.array(LineString(pts).segmentize(2.2).coords); h = np.array([_y(m, p + 0) for p in c]) + hm; h = np.convolve(np.pad(h, 2, 'edge'), np.ones(5) / 5, 'valid'); ctr = np.array([LOTE.centroid.x, LOTE.centroid.y]); rng = np.random.default_rng(7); u = 0
    IM = ((.46, .26, .20), (.56, .44, .30), (.30, .22, .17), (.60, .44, .40), (.36, .42, .46), (.46, .48, .32), (.62, .56, .42))
    for i in range(len(c) - 1):
        a, b = c[i], c[i + 1]; murete(m, a, b, min(_y(m, a), _y(m, b)) - 1., h[i], h[i + 1], CZ); r = lado(a, b, 0, (a + b) / 2 - ctr); D = m.chunks[m.cid(*a)]['detalhe']; ha, hb = (h[i], h[i + 1]) if math.dist(r.a, a) < .01 else (h[i + 1], h[i]); H = lambda x: ha + (hb - ha) * x / r.L
        def lona(x0, x1, v0, v1, o, cor, s=1): face(D, [(r.p(x, 0, o)[0], H(x) + v, r.p(x, 0, o)[2]) for x, v in ((x0, v0), (x1, v0), (x1, v1), (x0, v1))], (r.n[0] * s, 0, r.n[1] * s), (*cor, .1))
        lona(0, r.L, -.12, .72, .14, (.88, .87, .84)); lona(0, r.L, -.12, .72, .12, (.80, .80, .78), -1); tubo(D, *a, h[i] - .1, h[i] + .8, .025, (.6, .6, .6), .4, 4)
        m_ = (a + b) / 2; texto = min(math.dist(m_, J((838, 1120))[0]), math.dist(m_, J((700, 830))[0])) < 3.4; logo = min(math.dist(m_, J((800, 1320))[0]), math.dist(m_, J((715, 1455))[0])) < 1.1
        if texto: continue
        if logo: k = np.linspace(0, 2 * math.pi, 17); [face(D, [(r.p(r.L / 2 + R * math.cos(t), 0, o)[0], H(r.L / 2) + .3 + R * math.sin(t), r.p(r.L / 2 + R * math.cos(t), 0, o)[2]) for t in (k[j], k[j + 1])] + [(r.p(r.L / 2, 0, o)[0], H(r.L / 2) + .3, r.p(r.L / 2, 0, o)[2])] * 2, (r.n[0], 0, r.n[1]), (*cr, .1)) for R, o, cr in ((.38, .15, (.50, .33, .16)), (.32, .155, (.88, .86, .80)), (.22, .16, (.55, .37, .18))) for j in range(16)]; continue
        for x in np.arange(.2, r.L - .5, .62): q = IM[int(rng.integers(7))]; w, t = rng.uniform(.32, .48), rng.uniform(.28, .42); lona(x, x + w, .02, .02 + t, .15, q); lona(x + .08, x + w - .1, .06, t - .06, .155, tuple(min(1, v * 1.3) for v in q)); lona(x, x + w * .9, .54, .59, .15, (.45, .34, .24))
    for p, w in ((J((838, 1120))[0], 5.2), (J((700, 830))[0], 5.2)):
        L = LineString(pts); s = L.project(Point(p)); a, b = (np.array(L.interpolate(s + d).coords[0]) for d in (-1.5, 1.5)); r = lado(a, b, 0, (a + b) / 2 - ctr); q = r.p(1.5, 0, .42); _placa(m, q[0], float(np.interp(s, [L.project(Point(k)) for k in c], h)) + .30, q[2], r.n, w, .52, 'ESPLANADA & BAR 75', (.88, .87, .84), (.36, .22, .10))
def _sol4(m, p, cor, a=.3, R=1.9):
    """Guarda-sol grande quadrado."""
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p) + .04; tubo(D, *p, y, y + 2.95, .035, (.25, .25, .25), .1, 5); K = [(p[0] + R * 1.414 * math.cos(a + k * math.pi / 2), p[1] + R * 1.414 * math.sin(a + k * math.pi / 2)) for k in range(5)]
    for u, v in zip(K[:-1], K[1:]):
        n = np.array([(u[0] + v[0]) / 2 - p[0], 0, (u[1] + v[1]) / 2 - p[1]]); n /= np.linalg.norm(n)
        for s in (1, -1): face(D, ((u[0], y + 2.3, u[1]), (v[0], y + 2.3, v[1]), (p[0], y + 2.95, p[1]), (p[0], y + 2.95, p[1])), (n * .4 + [0, .9, 0]) * s, (*cor, .1)); face(D, ((u[0], y + 2.08, u[1]), (v[0], y + 2.08, v[1]), (v[0], y + 2.3, v[1]), (u[0], y + 2.3, u[1])), n * s, (*[k * .9 for k in cor], .1))
def _esplanada(m):
    VM = (.33, .05, .07); PT_ = (.12, .12, .13); _faixa(m, MURO, .78); c = np.array(FUNDO); Y = m.muros.rua(m, c[1:]); [murete(m, a, b, min(_y(m, a), _y(m, b)) - 1, *(Y(p) + 1.5 for p in (a, b)), (.62, .63, .63)) for a, b in zip(c[1:-1], c[2:-1])]
    for k, p in enumerate(J((652, 850), (690, 880), (730, 905), (662, 905), (700, 935), (745, 950), (780, 985), (690, 985), (738, 1002), (775, 1035), (650, 960), (715, 1040))): m.bairros._mesa(m, p, PT_, k * .9)
    for k, p in enumerate(J((745, 1210), (722, 1268), (700, 1325), (655, 1388), (690, 1420))): _sol4(m, p, VM, -.35 + .02 * k); m.bairros._mesa(m, p + [.6, .3], (.55, .07, .08), k * .6)
    for k, p in enumerate(J((682, 832), (752, 900), (796, 968), (820, 1050), (822, 1110), (820, 1165), (806, 1230), (786, 1295), (756, 1355), (715, 1420), (672, 1475))): D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); h = (.2, .9, .3, 1.2, .5, .1, 1., .3, .8, .2, .6)[k]; tubo(D, *p, y - .1, y + h + .1, .09, (.42, .36, .28), 0, 6); m.locais.cica(D, *p, y + h - .1, (1., 1.15, .9)[k % 3])
    # tenda branca do lado norte
    a, b = J((558, 905), (612, 922)); u = (b - a) / math.dist(a, b); q = a + np.array([-u[1], u[0]]) * 5.2; r = lado(a, b, _y(m, (a + b) / 2), a - q); D = m.chunks[m.cid(*a)]['mobil']; caixa(D, r, 0, r.L, 0, 2.5, -5.2, 0, (.90, .90, .89), .1, 'fted'); P = r.p; k = r.L / 2
    for x0, x1, s in ((0, k, -1), (r.L, k, 1)): face(D, (P(x0, 2.5, 0), P(x0, 2.5, -5.2), P(x1, 3.4, -5.2), P(x1, 3.4, 0)), r.d3(.5 * s, .85, 0), (.93, .93, .92, .1))
    for o_, s in ((0, 1), (-5.2, -1)): face(D, (P(0, 2.5, o_), P(r.L, 2.5, o_), P(k, 3.4, o_), P(k, 3.4, o_)), r.d3(0, 0, s), (.90, .90, .89, .1))
    # bandeira de pe junto a entrada
    p = J((700, 1505))[0]; y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y, y + .09, .32, (.88, .88, .88), .1, 8); tubo(D, *p, y, y + 3.1, .02, (.8, .8, .8), .3, 5); r = Ref(p, p + np.array([.62, -.78]) * .7, y)
    for i in range(12):
        for s in (1, -1): w0, w1 = (.62 if j < 10 else .62 - (j - 9) * .2 for j in (i, i + 1)); z0, z1 = .55 + i * .205, .55 + (i + 1) * .205; face(D, (r.p(.03, z0, 0), r.p(w0, z0, 0), r.p(w1, z1, 0), r.p(.03, z1, 0)), r.d3(0, 0, s), (*((.75, .10, .12), (.92, .92, .92), (.10, .16, .42))[i % 3], .1))
# ---------------------------------------------------------------- patio do Cafe Dias
def _murog(m, pts, h=.62, alto=.42):
    """Muro salmao com grade de ferro em cruzes."""
    c = np.array(LineString(pts).segmentize(2.).coords); y = list(m.muros.liso(m, c, h) + h)
    for a, b, u, v in zip(c[:-1], c[1:], y[:-1], y[1:]):
        murete(m, a, b, min(u, v) - h - 1, u, v, SALM); D = m.chunks[m.cid(*a)]['detalhe']; r = Ref(a, b, 0); H = lambda x: u + (v - u) * x / r.L; n = max(1, round(r.L / .5))
        def barra(x0, v0, x1, v1, e=.014):
            for s in (1, -1): face(D, [(r.p(x, 0, 0)[0], H(x) + w, r.p(x, 0, 0)[2]) for x, w in ((x0, v0 - e), (x1, v1 - e), (x1, v1 + e), (x0, v0 + e))] if abs(x1 - x0) > .01 else [(r.p(x, 0, 0)[0], H(x) + w, r.p(x, 0, 0)[2]) for x, w in ((x0 - e, v0), (x0 + e, v0), (x0 + e, v1), (x0 - e, v1))], (r.n[0] * s, 0, r.n[1] * s), (.30, .12, .09, .1))
        barra(0, .05, r.L, .05); barra(0, alto, r.L, alto, .02)
        for k in range(n): x0, x1 = r.L * k / n, r.L * (k + 1) / n; barra(x0, 0, x0, alto + .05); barra(x0, .05, x1, alto); barra(x0, alto, x1, .05)
def _pilar(m, p, h=1.35, cor=BRANCO, e=.24): r = Ref(p - np.array([e, 0]), p + np.array([e, 0]), _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, 2 * e, -.6, h, -e, e, cor, .1, 'fcted')
def _parque(m):
    """Parque do bar: lancil, muro de blocos a vista e carros ao alto, de frente para o muro. Na realidade os lugares nao estao riscados."""
    import entradas
    entradas.guia(m, LineString(PARQUE).buffer(3).union(APRON.buffer(1))); f = LineString(PARQUE[1:]); w = f.parallel_offset(1.85, 'right', join_style=2); w = w if w.distance(LOTE_NORTE) > f.distance(LOTE_NORTE) else f.parallel_offset(1.85, 'left', join_style=2)
    for l in m.lines(w.difference(m.RALL.intersection(w.buffer(9)).buffer(.3)).difference(APRON)): l.length > 1 and m.wall_line(np.array(l.coords), 1.05, 'muro_reboco', (.50, .50, .47), .2, acab=.5)
    rng = np.random.default_rng(75); m.OCUPADO.append(PARQ_G.buffer(1.8)); L = f.length
    for s in np.arange(4., L - 3, 2.75):
        if rng.random() > .42: continue
        p = np.array(f.interpolate(s).coords[0]); q = np.array(f.interpolate(min(s + 1, L)).coords[0]); t = (q - p) / math.dist(p, q); n = np.array([t[1], -t[0]]); n = n if n[1] < 0 else -n; c = p + n * 2.75
        if any(r.g.distance(Point(p + n * 5.2)) < r.w / 2 + .1 for r in m.roads): continue
        e = 1 if rng.random() < .75 else -1; m.props.append(dict(t='carro', x=round(float(c[0]), 2), y=round(_y(m, c) + .05, 2), z=round(float(c[1]), 2), r=round(math.atan2(-n[0] * e, -n[1] * e) + rng.uniform(-.06, .06), 3), mod=int(rng.integers(4))))
    p = K((735, 462))[0]; y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; tubo(D, *p, y - .2, y + 2.7, .03, INOX, .5, 6); r = Ref(p - [.3, 0], p + [.3, 0], y); caixa(D, r, 0, .6, 2.05, 2.65, -.05, -.03, (.03, .14, .48), .2, 'fctbed'); _placa(m, *r.p(.3, 2.35, -.06), -r.n, .5, .5, 'P', (.03, .14, .48))
def _patio(m):
    _murog(m, MURO_D); _murog(m, MURO_M[:3]); murete(m, MURO_M[2], MURO_M[3], _y(m, MURO_M[3]) - 1, *(_y(m, p) + 1. for p in MURO_M[2:4]), SALM); murete(m, MURO_M[3], MURO_M[4], _y(m, MURO_M[4]) - 1, *(_y(m, p) + 1. for p in MURO_M[3:5]), SALM); [_pilar(m, p) for p in (MURO_D[0], MURO_D[1], MURO_M[0])]
    # portao cinzento recuado
    a, b = F((1236, 570), (1368, 478)); r = lado(a, b, max(_y(m, a), _y(m, b)), np.array([-.6, -.8])); D = m.chunks[m.cid(*a)]['mobil']; G = (.36, .36, .34); caixa(D, r, .3, 4.3, .06, 1.7, -.03, .03, G, .1); caixa(D, r, 4.75, r.L - .3, .06, 1.7, -.03, .03, G, .1); [caixa(D, r, u, u + .02, .08, 1.68, .03, .035, (.24, .24, .23), .1, 'f') for u in np.arange(.4, 4.3, .12)]; [caixa(m.chunks[m.cid(*a)]['muro_reboco'], r, u, u + .35, -.8, 1.9, -.18, .18, (.60, .58, .53), .1, 'fcted') for u in (-.05, 4.35, r.L - .3)]; q = np.array(r.p(0 if r.t @ (b - a) > 0 else r.L, 0, 0))[[0, 2]]; murete(m, q, F((1340, 650))[0], _y(m, q) - 1, _y(m, q) + 1.6, _y(m, q) + 1.6, SALM)
    # portico com arcos e as letras CAFE DIAS
    a, b = F((1104, 925), (988, 975)); r = lado(a, b, _y(m, (a + b) / 2), np.array([-.6, -.8])); D = m.chunks[m.cid(*a)]['mobil']; W = r.L; esq = r.t @ (b - a) > 0; [caixa(D, r, u, u + .16, -.5, 2.7, -.08, .08, SALM, .1, 'fted') for u in (0, W * .36, W - .16)]; caixa(D, r, -.3, W + .3, 2.7, 2.88, -.09, .09, SALM, .1)
    for u0, u1 in ((.16, W * .36), (W * .36 + .16, W - .16)):
        R = (u1 - u0) / 2; k = np.linspace(0, math.pi, 13); P = lambda t, R_, o: r.p((u0 + u1) / 2 + R_ * math.cos(t), 2.62 - R + R * .98 * math.sin(t) * R_ / R, o)
        for s, t in zip(k[:-1], k[1:]): [face(D, (P(s, R, o), P(t, R, o), P(t, R - .13, o), P(s, R - .13, o)), r.d3(0, 0, z), (.88, .87, .84, .1)) for o, z in ((.06, 1), (-.06, -1))]; face(D, (P(s, R - .13, .06), P(t, R - .13, .06), P(t, R - .13, -.06), P(s, R - .13, -.06)), r.d3(-math.cos((s + t) / 2), -math.sin((s + t) / 2), 0), (.80, .79, .76, .1))
    FO = {'C': [((1, 1), (0, 1), (0, 0), (1, 0))], 'A': [((0, 0), (0, 1), (1, 1), (1, 0)), ((0, .5), (1, .5))], 'F': [((0, 0), (0, 1), (1, 1)), ((0, .5), (.8, .5))], 'E': [((1, 1), (0, 1), (0, 0), (1, 0)), ((0, .5), (.8, .5))], 'D': [((0, 0), (0, 1), (.7, 1), (1, .7), (1, .3), (.7, 0), (0, 0))], 'I': [((.5, 0), (.5, 1))], 'S': LETRAS['S']}
    n = 9; e = W / n
    for i, l in enumerate('CAFE DIAS'):
        for t in FO.get(l, ()):
            g = LineString([(x * .27, v * .42) for x, v in t]).buffer(.035, cap_style=2, join_style=2); v, k = m.tri2d(g); v = np.array(v)
            for s in (1, -1): p = np.array([r.p(i * e + .12 + x, 2.92 + z, .02 * s) for x, z in v]); ix = np.array(k).reshape(-1, 3); w = np.cross(p[ix[0][2]] - p[ix[0][0]], p[ix[0][1]] - p[ix[0][0]]) @ r.d3(0, 0, s) > 0; D.add(p, r.d3(0, 0, s), v, 0, (.86, .85, .81, .1), (ix if w else ix[:, ::-1]).ravel())
    # poste alto com reclamo, cadeiras, contentores, carrinha e sebe
    p = F((1010, 562))[0] + np.array([.5, .6]); y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .2, y + 6.4, .06, (.33, .14, .11), .1, 6); r = Ref(p, p + np.array([-.64, -.77]), y); caixa(D, r, .08, 1.15, 4.1, 6.3, -.11, .11, (.07, .07, .08), .2, 'fctbed'); [caixa(D, r, .2, 1.03, 5.1, 6., *z, (.55, .10, .10), .2, k) for z, k in (((.11, .12), 'f'), ((-.12, -.11), 't'))]; caixa(D, r, -.05, .5, 1.5, 2.5, .07, .1, (.10, .12, .11), .1, 'ftced')
    for k, p in enumerate(F((1262, 700), (1225, 730), (1165, 785), (1140, 808))): m.bairros._mesa(m, p, (.10, .10, .11), k * .8)
    for p in F((1078, 850), (1062, 866)): caixa(m.chunks[m.cid(*p)]['mobil'], Ref(p - [.28, 0], p + [.28, 0], _y(m, p)), 0, .56, .05, 1.05, -.3, .3, (.08, .26, .14), .1, 'fctbed')
    p = F((1105, 560))[0]; m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(-.77, .64), 3), mod=2))
    import jardins
    rng = np.random.default_rng(9); jardins._sebe(m, *F((1080, 985), (1145, 1065)), 1.5, 1.6, rng); m.bairros._gradeamento(m, F((320, 1055), (485, 940), (625, 883), (700, 883), (757, 922)), .85, 0, (.88, .68, .57)); c = np.array(LineString(F((320, 1055), (485, 940), (625, 883), (700, 883), (757, 922))).segmentize(.24).coords)
    for a in c: D = m.chunks[m.cid(*a)]['detalhe']; y = _y(m, a) + .84; tubo(D, *a, y, y + .62, .022, BRANCO, .1, 4)
def exteriores(m, CHAO):
    if not feito(m): return
    _parque(m); _pinturas(m); _placas(m); _esplanada(m); _patio(m); via = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.1), m.BU.intersection(g.buffer(5)), m.SW.intersection(g.buffer(5))]))
    for g, k, c in ((LOTE, 0, 150), (PATIO_D, 0, 165), (LOTE_R, 170, 150)): CHAO += [(q, k, c) for q in m.polys(via(g)) if q.area > 1]
    m.OCUPADO += [LOTE, LOTE_D, LOTE_R]
