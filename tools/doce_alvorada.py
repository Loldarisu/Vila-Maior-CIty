"""Doce Alvorada, na esquina da Rua Senhora da Piedade com a N223, em Canedo, e as ruas dai ate a capela da Senhora da Piedade. Pedido pelo dono do projeto a 31/12/2026. Chamado por bairros.py; a capela esta em canedo_sitios.py.
Real, medido nas Ortofotos 2021 da DGT: contornos do predio, da esplanada, do alcatrao, dos passeios, dos caminhos e do jardim de infancia. Visto numa captura do dono do projeto e no Street View, so como referencia: estacionamento em espinha, zonas raiadas, guarda-sois brancos, pilares laranja, totem, arvores, degraus. Estimado: alturas, tons e o interior das montras."""
import math
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point
import ruas
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO
from canedo import _jan, _muro, _varanda

D_ = lambda *p: X(*[(300 + x * .0818182, -340 + z * .0818182) for x, z in p])       # esquina
E_ = lambda *p: X(*[(325 + x * .0923077, -425 + z * .0923077) for x, z in p])       # avenida e jardim
F_ = lambda *p: X(*[(370 + x * .0923077, -520 + z * .0923077) for x, z in p])       # junto a capela
PRED = Polygon(D_((345, 365), (425, 402), (462, 385), (503, 440), (497, 520), (322, 858), (140, 765))); INF_A, INF_B = Polygon(E_((410, 318), (532, 380), (474, 530), (370, 487))), Polygon(E_((570, 398), (640, 430), (580, 575), (512, 548)))
BEGE, LARJ, ESC, TELHA, BRC, CINZ = (.88, .80, .64), (.72, .33, .10), (.13, .135, .15), (.46, .25, .17), (.90, .90, .88), (.55, .55, .54)
# bordas: passeio da Doce Alvorada (do lado da estrada) e passeio do jardim
BORDA_DA = D_((412, 246), (440, 262), (480, 286), (560, 338), (596, 374), (612, 420), (617, 490), (610, 560), (590, 625), (556, 695)); BORDA_P = D_((590, 0), (604, 60), (632, 130), (664, 185), (700, 235), (762, 330), (832, 402), (898, 430), (960, 432), (1020, 408), (1100, 352))
PRACA = Polygon(np.r_[D_((330, 170), (400, 225)), BORDA_DA, D_((540, 745), (640, 770), (880, 560), (1090, 440)), BORDA_P[::-1], D_((500, 0), (440, 110))])
TERR = Polygon(D_((500, 450), (585, 480), (592, 490), (586, 555), (567, 612), (538, 678), (445, 634), (497, 520))); QUINTAL = Polygon(D_((420, 272), (475, 306), (546, 355), (576, 388), (590, 425), (592, 484), (500, 446), (462, 385), (425, 402), (345, 365), (385, 280))); FRENTE = Polygon(D_((445, 638), (542, 684), (520, 740), (438, 905), (322, 862)))
JARD_P = Polygon(np.r_[E_((355, 600), (335, 800), (318, 960), (352, 1060), (395, 1118)), E_((560, 1275), (640, 1265), (690, 1215), (725, 1120), (775, 1040), (960, 800), (1190, 520), (1290, 330)), F_((860, 1200), (1010, 1070), (1230, 740), (1260, 560), (1180, 420), (880, 380), (720, 540), (620, 540), (560, 640), (330, 1300)), E_((700, 330), (640, 430), (580, 580), (460, 570))])
AVENIDA, CAMINHO = 'Rua do Calvário da Senhora da Piedade', X((374, -311), (387, -335), (400, -360), (414, -387), (424, -407))
RAIAS = [Polygon(D_((558, 100), (606, 128), (662, 196), (672, 236), (552, 162))), Polygon(D_((746, 466), (790, 470), (826, 566), (800, 552)))]
NOMES = ('da_predio', 'inf_a', 'inf_b')
def _liga(m):
    """Troços que ligam as pontas soltas dos caminhos do jardim a avenida e a Rua do Parque: antes acabavam na relva."""
    o = []
    for p, rua in ((X((420.7, -431.1))[0], AVENIDA), (X((447.5, -419))[0], 'Rua do Parque')):
        r = min((q for q in m.roads if q.name == rua), key=lambda q: q.g.distance(Point(p)), default=None)
        if r is not None and r.g.distance(Point(p)) < 40: q = np.array(r.g.interpolate(r.g.project(Point(p))).coords[0]); o.append(LineString([p, q]).buffer(1.9, cap_style=1))
    return shapely.union_all(o)
def feito(m): return dentro(m, PRACA.buffer(20)) and dentro(m, JARD_P.buffer(10))
def _av(m): return [r for r in m.roads if r.name == AVENIDA]
def _pav(m): return [r for r in m.roads if r.cls == 'pedestrian' and not r.name and r.g.distance(JARD_P) < 1]
def estradas(m, roads):
    if not feito(m): return
    for r in roads:
        if r.cls == 'pedestrian' and not r.name and r.g.distance(LineString(CAMINHO)) < 8: r.surf = 2       # caminho em blocos
        if r.name == AVENIDA: r.w = r.wantes = 4.6
def pavimento(m):
    if not feito(m): return
    boca = LineString([CAMINHO[0], CAMINHO[0] + (CAMINHO[0] - CAMINHO[1]) / math.dist(CAMINHO[0], CAMINHO[1]) * 5.5]).buffer(2.4, cap_style=2).difference(PRACA)
    m.RU[1] = shapely.union_all([m.RU[1], PRACA.difference(PRED)]).buffer(0); m.RU[2] = shapely.union_all([m.RU[2], boca, _liga(m)]).difference(m.RU[1]); m.SEM_MARCAS = getattr(m, 'SEM_MARCAS', Polygon()).union(PRACA)
def passeios(m):
    if not feito(m): return Polygon()
    r = m.RALL.intersection(PRACA.buffer(260)); av = shapely.union_all([q.g.buffer(q.w / 2 + 2.1, cap_style=2) for q in _av(m)]).difference(shapely.union_all([X_ for X_ in (PRACA, Point(X((431, -492))[0]).buffer(24))])); f = LineString(BORDA_P).buffer(3.1, cap_style=2).difference(PRACA); cap = r.buffer(1.9).intersection(Polygon(E_((250, 560), (350, 560), (352, 1010), (250, 1010)))).difference(r)
    parque = r.buffer(1.9).difference(r).intersection(Polygon(E_((740, 1060), (770, 1040), (940, 800), (980, 830), (800, 1090))))
    return shapely.union_all([LineString(BORDA_DA).buffer(2.1, cap_style=2).difference(PRACA), LineString(D_((556, 695), (524, 758), (440, 925), (390, 1040))).buffer(1.9, cap_style=2), av, f, cap, parque]).difference(shapely.union_all([PRED, TERR.buffer(-.4)]))
def rebaixos(m):
    if not feito(m): return []
    return [Polygon(D_((545, 640), (590, 660), (556, 728), (510, 712))).difference(TERR)]       # entrada do parque das lojas, entre a esplanada e a esquina
def sem_berma(m): return [PRACA.buffer(2)] if feito(m) else []
def lisos(m): return [PRACA] if feito(m) else []
def limpo(): return shapely.union_all([PRACA.buffer(2), PRED.buffer(1.5), TERR.buffer(2.6), QUINTAL, FRENTE.buffer(1), JARD_P, INF_A.buffer(2), INF_B.buffer(2)])
def edificios(m, bld):
    if not feito(m): return
    m.centro.troca(m, bld, PRED, ((PRED, 'da_predio', (150, 88, 62)),)); m.centro.troca(m, bld, shapely.union_all([INF_A, INF_B]), ((INF_A, 'inf_a', (80, 60, 56)), (INF_B, 'inf_b', (80, 60, 56))))
def relevo(m):
    """A esplanada e o parque das lojas ficam direitos, a altura do passeio."""
    if not feito(m): return
    g = shapely.union_all([PRED, TERR, FRENTE]); i = shapely.contains_xy(g.buffer(4), m.X, m.Z); P = shapely.points(m.X[i], m.Z[i]); c = np.array(TERR.exterior.coords); n = float(np.median(m.bil(m.H, *c.T))); r = m.RALL.intersection(g.buffer(30)); w = np.clip(1 - shapely.distance(g, P) / 4, 0, 1) * np.clip((shapely.distance(r, P) - 2.4) / 4, 0, 1); m.H[i] += (n - m.H[i]) * w * .8
# ---------------------------------------------------------------- edificios
def casa(m, g, qual): c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; (_predio if qual == 'da_predio' else _infancia)(m, B, {'da_predio': PRED, 'inf_a': INF_A, 'inf_b': INF_B}[qual], qual)
def _predio(m, B, g, q):
    """Predio bege de dois pisos com aguas-furtadas; em baixo lojas com pilares laranja e faixa escura."""
    D = B['detalhe']; k = _anel(g); y = max(_y(m, p) for p in D_((445, 645), (500, 525), (322, 862))) + .12; e = y + 6.5; lo = min(_y(m, p) for p in k) - 1; m.wall_ring(B, 'muro_reboco', k, lo, e, BEGE, .1, y); ce = np.array(g.centroid.coords[0]); R = [lado(k[i], k[(i + 1) % len(k)], y, Ref(k[i], k[(i + 1) % len(k)], 0).n) for i in range(len(k))]
    # telhado de duas aguas ao comprido, em telha
    a, b, c, d = D_((345, 365), (478, 430), (322, 858), (140, 765)); T = np.array(TELHA); a, b, c, d = (p + (p - (a + b + c + d) / 4) / np.hypot(*(p - (a + b + c + d) / 4)) * .7 for p in (a, b, c, d)); m0, m1 = (a + b) / 2, (c + d) / 2; h = 3.; o = lambda p, v: (p[0], e + v, p[1])
    m0, m1 = m0 + (m1 - m0) * .12, m1 - (m1 - m0) * .05
    for P, n in (((b, c, m1, m0), b - a), ((d, a, m0, m1), a - b)): n = n / np.hypot(*n); face(B['cobertura'], [o(P[0], 0), o(P[1], 0), o(P[2], h), o(P[3], h)], (n[0] * .4, 1, n[1] * .4), (*T, .1), ((0, 0), (44, 0), (40, 7), (4, 7)))
    for P, n in (((a, b, m0), a - d), ((c, d, m1), d - a)): n = n / np.hypot(*n); face(B['cobertura'], [o(P[0], 0), o(P[1], 0), o(P[2], h), o(P[2], h)], (n[0] * .4, 1, n[1] * .4), (*T, .1))
    m.bairros._plano(m, B, g, e - .02, tuple(T)); v_, t_ = m.tri2d(shapely.geometry.polygon.orient(g.buffer(.55, join_style=2), -1)); [caixa(D, r, -.5, r.L + .5, 6.3, 6.52, 0, .6, BRC, .1, 'fcb') for r in R]
    for f in (.2, .44, .68, .9):       # aguas-furtadas do lado da rua
        p = b + (c - b) * f + (m0 - b) / math.dist(m0, b) * 1.6; t = (c - b) / math.dist(b, c); r = lado(p - t * 1.7, p + t * 1.7, e, b - a); caixa(D, r, 0, r.L, .1, 2.35, -3.2, 0, BEGE, .1, 'fed'); caixa(D, r, -.25, r.L + .25, 2.35, 2.5, -4., .35, CINZ, .1, 'fctbed'); _jan(D, r, .7, .75, 2., 1.3)
    rua = [r for r in R if r.L > 4 and (r.a + r.t * r.L / 2 - ce) @ (D_((560, 600))[0] - ce) > 0]
    for r in R:
        if r.L < 3: continue
        if any(r is q for q in rua):
            n = max(1, round(r.L / 4.6)); w = r.L / n; caixa(D, r, 0, r.L, 2.95, 3.75, 0, .5, ESC, .2, 'fcbed')
            for i in range(n + 1): u = min(max(i * w, .2), r.L - .2); caixa(B['mobil'], r, u - .2, u + .2, -.3, 2.95, 0, .42, LARJ, .1, 'fted')
            for i in range(n):
                u = i * w; caixa(D, r, u + .35, u + w - .35, .08, 2.85, .02, .06, (.40, .41, .42), .3, 'f'); caixa(D, r, u + .43, u + w - .43, .16, 2.77, .06, .065, (.07, .085, .095), .9, 'f'); caixa(D, r, u + w / 2 - .035, u + w / 2 + .035, .16, 2.77, .065, .1, (.40, .41, .42), .3, 'fed'); (i % 2 == 0 and w > 3.6 and (_varanda(D, r, u + .4, u + w - .4, 3.95, BEGE, 1.1, False, True))) or None; _jan(D, r, u + w / 2 - 1., 4.05 if i % 2 == 0 else 4.5, 2., 2.05 if i % 2 == 0 else 1.45, (.86, .86, .84), 2, (.0, .45, .8)[i % 3])
        else: [_jan(D, r, u, v, 1.4, 1.3, (.86, .86, .84), 2, .4) for v in (1., 4.4) for u in np.arange(1.4, r.L - 1.8, 4.2)]
    r = min(rua, key=lambda r: np.hypot(*(r.a + r.t * r.L / 2 - D_((500, 480))[0]))); _placa(m, *r.p(r.L / 2, 3.35, .56), r.n, min(r.L - .4, 5.2), .5, 'DOCE ALVORADA', ESC, (.93, .92, .88)); q = max((s for s in rua if s is not r), key=lambda s: s.L); s = q.L * .12 if np.hypot(*(q.a - D_((497, 520))[0])) < np.hypot(*(q.a + q.t * q.L - D_((497, 520))[0])) else q.L * .88; _placa(m, *q.p(s, 3.35, .56), q.n, 5.4, .5, 'DOCE ALVORADA', ESC, (.93, .92, .88))
def _infancia(m, B, g, q):
    """Jardim de infancia: corpo baixo com cobertura plana escura e janelas largas."""
    D = B['detalhe']; k = _anel(g); y = max(_y(m, p) for p in k) + .1; m.wall_ring(B, 'muro_reboco', k, min(_y(m, p) for p in k) - 1, y + 3.7, (.90, .89, .84), .1, y); m.bairros._plano(m, B, g.buffer(-.1), y + 3.45, (.24, .18, .17)); K = ((.70, .42, .06), (.10, .30, .50), (.55, .10, .08), (.14, .38, .18))
    for i in range(len(k)):
        r = Ref(k[i], k[(i + 1) % len(k)], y); caixa(D, r, 0, r.L, 3.4, 3.75, -.1, .15, (.30, .24, .23), .1, 'fcb'); [caixa(D, r, u - .15, u + .15, 0, 3.4, 0, .05, K[(i + j) % 4], .1, 'f') for j, u in enumerate(np.arange(.8, r.L - .3, 3.6))]; [_jan(D, r, u, .9, 2.1, 1.6, (.86, .86, .84), 3) for u in np.arange(1.6, r.L - 2.4, 3.6)]
# ---------------------------------------------------------------- a volta
def _sol_branco(m, p, a, R=1.75):
    from bar75 import _sol4
    _sol4(m, p, (.90, .90, .88), a, R)
def exteriores(m, CHAO):
    if not feito(m): return
    import canedo_sitios as cs, entradas, ilhas
    rng = np.random.default_rng(807); fora = m.RALL.intersection(JARD_P.buffer(60)).buffer(.06).union(m.SW.intersection(JARD_P.buffer(60))).union(m.BU.intersection(JARD_P.buffer(60))); livre = lambda g: g.difference(fora); m.OCUPADO += [PRACA, TERR, QUINTAL, FRENTE, INF_A.buffer(2), INF_B.buffer(2)]
    CHAO += [(q, k, c) for g, k, c in ((TERR, 255, 178), (QUINTAL, 170, 130), (FRENTE, 85, 150), (Polygon(D_((290, 325), (345, 365), (140, 765), (90, 735))), 0, 120), (Polygon(E_((735, 432), (930, 490), (915, 520), (725, 465))), 170, 150), (shapely.union_all([INF_A, INF_B]).buffer(1.8), 0, 160)) for q in m.polys(livre(g)) if q.area > .5]
    entradas.guia(m, shapely.union_all([LineString(BORDA_DA).buffer(5), LineString(BORDA_P).buffer(6), *[r.g.buffer(5.5) for r in _av(m)]]))
    # esplanada: murete com guarda branca, guarda-sois brancos, mesas e totem
    b = LineString(BORDA_DA); w = b.parallel_offset(2.25, 'right', join_style=1); w = w if w.distance(PRED) < b.distance(PRED) else b.parallel_offset(2.25, 'left', join_style=1); c = np.array(w.segmentize(2.4).coords); c = c if c[0][1] < c[-1][1] else c[::-1]
    Y = m.muros.rua(m, c)
    for p, q in zip(c[:-1], c[1:]):
        if math.dist(p, q) < .25 or m.REB.distance(Point((p + q) / 2)) < .4: continue
        ya, yb = Y(p) + .75, Y(q) + .75; murete(m, p, q, min(ya, yb) - 1.6, ya, yb, (.66, .65, .62), .26); r = Ref(p, q, 0); D = m.chunks[m.cid(*p)]['detalhe']; caixa(D, r, 0, .05, ya, ya + .55, -.025, .025, BRC, .3, 'fted'); [face(D, [r.p(0, ya + v, s * .02), r.p(r.L, yb + v, s * .02), r.p(r.L, yb + v + .045, s * .02), r.p(0, ya + v + .045, s * .02)], r.d3(0, 0, s), (*BRC, .3)) for v in (.12, .32, .52) for s in (1, -1)]
    P = D_((536, 528), (572, 536), (527, 570), (562, 582), (512, 608), (547, 622), (494, 644), (530, 656)); a = math.atan2(*(P[1] - P[0])[::-1]) + math.pi / 4
    for i, p in enumerate(P): _sol_branco(m, p, a); [m.bairros._mesa(m, q, BRC, i * .7 + k) for k, q in enumerate((p + [.75, .3], p - [.8, .5])) if k <= i % 2 and TERR.buffer(-1.15).contains(Point(q))]
    p = D_((566, 640))[0]; y = _y(m, p); r = lado(p - np.array([.5, .35]), p + np.array([.5, .35]), y, D_((640, 560))[0] - p); M = m.chunks[m.cid(*p)]['mobil']; caixa(M, r, 0, r.L, -.4, 4.6, -.16, .16, (.24, .14, .09), .1, 'fcted'); [_placa(m, *r.p(r.L / 2, 3.9 - i * .5, .18 * s), r.n * s, r.L - .1, .34, tx, (.24, .14, .09), (.92, .88, .78)) for s in (1, -1) for i, tx in enumerate(('DOCE', 'ALVORADA'))]
    for p in D_((478, 312), (598, 455), (560, 660)): cs._candeeiro(m, p, 3.6, (.05, .05, .055))
    for u in np.linspace(0, 1, 5): p, q = D_((548, 690), (520, 748)); cs._pilarete(m, p + (q - p) * u, .8, (.14, .14, .15), .06)
    W = []; p, q, i0 = D_((452, 668), (345, 872), (538, 688)); t = (q - p) / math.dist(p, q); n = i0 - p; n = n - t * (n @ t); n /= np.hypot(*n)       # lugares em frente das lojas
    for k, u in enumerate(np.arange(1.5, math.dist(p, q) - 1, 2.55)): W.append(LineString([p + t * u + n * 1.6, p + t * u + n * 6.2]).buffer(.055, cap_style=2)); k in (1, 2, 4, 6, 7) and entradas.cabe(m, p + t * (u + 1.27) + n * 3.9, n) and m.props.append(dict(t='carro', x=round(float((p + t * (u + 1.27) + n * 3.9)[0]), 2), y=round(_y(m, p + t * (u + 1.27) + n * 3.9) + .05, 2), z=round(float((p + t * (u + 1.27) + n * 3.9)[1]), 2), r=round(math.atan2(-n[0], -n[1]) + rng.uniform(-.03, .03), 3), mod=int(rng.integers(4))))
    # estacionamento em espinha junto ao jardim
    f = shapely.ops.substring(LineString(BORDA_P), 14, 55); V = []
    for s in np.arange(1., f.length - 1, 3.):
        p, q = (np.array(f.interpolate(u).coords[0]) for u in (s, s + .6)); t = (q - p) / math.dist(p, q); n = np.array([-t[1], t[0]]); n = n if PRACA.contains(Point(p + n)) else -n; d = n * .87 - t * .5; V.append(LineString([p + n * .15, p + d * 5.4]).buffer(.06, cap_style=2)); c = p + t * 1.5 + d * 2.75
        if rng.random() < .55 and entradas.cabe(m, c, d): m.props.append(dict(t='carro', x=round(float(c[0]), 2), y=round(_y(m, c) + .05, 2), z=round(float(c[1]), 2), r=round(math.atan2(-d[0], -d[1]) + rng.uniform(-.03, .03), 3), mod=int(rng.integers(4))))
    m.drape(shapely.union_all(W), 'detalhe', .05, attr=lambda v: (.80, .80, .78, 0)); Z = [shapely.union_all(V).intersection(PRACA)]
    for g in RAIAS: a = np.array(g.minimum_rotated_rectangle.exterior.coords); k = int(np.argmax([math.dist(a[j], a[j + 1]) for j in range(2)])); ilhas._riscas(m, g, Polygon(), math.atan2(*(a[k + 1] - a[k])[::-1]), True)
    # linha da N223 a atravessar a boca da praca, passadeira e eixo da Rua Senhora da Piedade
    n223 = [D_((556, 716), (640, 650), (740, 590), (880, 505), (1090, 385))]; l = LineString(n223[0]); Z += [shapely.ops.substring(l, s, s + 1.).buffer(.08, cap_style=2) for s in np.arange(0, l.length - 1, 2.)]; e = LineString(D_((560, 740), (660, 690), (770, 628), (900, 545), (1090, 430))); Z += [shapely.ops.substring(e, s, s + 3.).buffer(.06, cap_style=2) for s in np.arange(4, e.length - 3, 7.)]; m.drape(shapely.union_all(Z).intersection(m.RU[1]), 'marcas', .045)
    # avenida: bancos, candeeiros, cruz e calcario do Calvario; degraus na boca do caminho de blocos
    for r in _av(m):
        for s in np.arange(16, r.L - 6, 24):
            c = m.at(r, s); t = m.tang(r, s); nn = np.array([-t[1], t[0]])
            for z in (1, -1): p = c + nn * z * (r.w / 2 + 2.7); not fora.contains(Point(p)) and (cs._candeeiro(m, p, 4., (.10, .11, .11)) if z > 0 else cs._banco(m, p, t))
    p = F_((645, 1145))[0]; y = _y(m, p); r = Ref(p - [1., 0], p + [1., 0], y); M = m.chunks[m.cid(*p)]['mobil']; GR = (.62, .60, .55); [caixa(M, r, .35 * k - .5, 2.5 - .35 * k, -.4, .22 + .2 * k, -1.5 + .35 * k, 1.5 - .35 * k, GR, 0, 'fcted') for k in range(3)]; caixa(M, r, .78, 1.22, .6, 3.9, -.2, .2, GR, 0, 'fcted'); caixa(M, r, .1, 1.9, 2.7, 3.1, -.19, .19, GR, 0, 'fctbed')
    [cs._pilarete(m, p, .5, GR, .12) for p in E_((455, 1175), (485, 1215), (580, 1262), (610, 1262)) if not m.RALL.contains(Point(p))]
    # muro de pedra da Rua do Parque e vedacao colorida do jardim de infancia
    for l in m.lines(LineString(E_((790, 1045), (960, 815), (1185, 540), (1290, 345))).difference(ruas.alarga(m, .4)).difference(m.SW.buffer(.1)).difference(_liga(m).buffer(.4))): l.length > 2 and _muro(m, l.coords, .5, (.46, .43, .37), .4)
    K = ((.70, .42, .06), (.10, .30, .50), (.55, .10, .08), (.14, .38, .18)); v = np.array(LineString(E_((372, 500), (470, 545), (505, 560), (588, 590))).segmentize(.34).coords)
    for i, (a, b) in enumerate(zip(v[:-1], v[1:])):
        if not fora.contains(Point(a)): r = Ref(a, a + (b - a) * .7, _y(m, a)); caixa(m.chunks[m.cid(*a)]['detalhe'], r, 0, r.L, 0, 1.15, -.03, .03, K[i % 4], .2, 'fcted')
def relvados(m): return [q for q in m.polys(JARD_P.difference(shapely.union_all([m.RALL.intersection(JARD_P.buffer(5)).buffer(.1), m.SW.intersection(JARD_P.buffer(5)), INF_A.buffer(1.8), INF_B.buffer(1.8), Polygon(E_((735, 432), (930, 490), (915, 520), (725, 465)))]))) if q.area > 2] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    o = [(*p, 2, s) for p, s in zip(E_((430, 940), (380, 945), (465, 755), (515, 675), (440, 860), (640, 870), (560, 1010), (700, 1000), (740, 930), (760, 1010), (870, 610), (780, 500), (930, 360), (1020, 430), (1070, 410), (950, 590), (1030, 560), (690, 1080), (880, 850), (930, 820), (980, 250), (860, 370)), (.55, .5, .5, .5, .6, .7, .7, .65, .6, .6, .6, .6, .6, .75, .8, .7, .7, .65, 1.05, 1., .6, .7))] + [(*p, 2, s) for p, s in zip(F_((640, 690), (650, 770), (780, 660), (850, 690), (780, 900), (830, 960), (870, 970), (960, 620), (890, 760), (1000, 850), (1120, 860), (1060, 760), (1100, 690), (600, 830), (1160, 540)), (.7, .7, .75, .75, .8, .75, .7, .7, .7, .7, .7, .7, .65, .65, .7))]
    for r in _av(m):       # fila de arvores de cada lado da avenida
        for i, s in enumerate(np.arange(9, r.L - 9, 9.)): c = m.at(r, s); t = m.tang(r, s); o.append((*(c + np.array([-t[1], t[0]]) * (r.w / 2 + 3.2) * (1 if i % 2 else -1)), 2, .62 + .05 * math.sin(s)))
    mau = ruas.alarga(m, .6); return [q for q in o if not mau.contains(Point(q[:2])) and not m.BU.contains(Point(q[:2])) and not m.SW.contains(Point(q[:2]))]
