"""Rua das Capelas e Parque das Capelas, pedidos pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: eixo da rua, passeios, muros, largo empedrado, mudanca de piso, caminho de terra, capelas e filas de arvores. Aproximado, visto nas capturas: alturas, degraus, cruzes, faixas de tijolo do largo, plantas, candeeiros e a lomba de 13 cm."""
import math
import ruas
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, BRANCO

C = lambda *p: X(*[(-1990 + x * .05, -550 + z * .05) for x, z in p])              # pontos lidos na ortofoto
LARGO = Polygon(C((560, 912), (1016, 908), (1000, 1160), (985, 1420), (940, 1600), (700, 1552), (535, 1482))); MURO_G = Polygon(C((480, 930), (565, 932), (556, 1188), (468, 1184)))
FALSOS = [Polygon(C((1140, 1040), (1222, 1040), (1222, 1118), (1140, 1118))), Polygon(C((614, 1208), (692, 1216), (680, 1332), (600, 1324)))]
VIA_P = Polygon(C((560, 782), (1040, 778), (1100, 745), (1150, 772), (1282, 778), (1290, 850), (1200, 885), (1130, 900), (1092, 1500), (1078, 1760), (960, 1760), (992, 1500), (1030, 1000), (1036, 890), (1012, 862), (560, 850)))       # paralelos
TERRA = Polygon(C((1150, 772), (1282, 778), (1278, 660), (1262, 520), (1252, 420), (1220, 280), (1180, 300), (1192, 430), (1192, 520), (1172, 650)))
SAIBRO = Polygon(C((1290, 782), (1345, 850), (1445, 925), (1442, 1095), (1560, 1130), (1595, 1215), (1390, 1185), (1360, 1260), (1265, 1370), (1240, 1500), (1195, 1520), (1205, 1430), (1262, 1300), (1262, 1170), (1245, 1150), (1290, 1080), (1292, 900)))
PASS_L = Polygon(C((1140, 902), (1210, 892), (1290, 900), (1290, 1060), (1250, 1150), (1190, 1170), (1140, 1176), (1118, 1450), (1180, 1450), (1185, 1550), (1112, 1560), (1100, 1760), (1078, 1760), (1092, 1500)))
RELVA_P = [Polygon(C((1146, 1182), (1254, 1172), (1254, 1290), (1200, 1420), (1126, 1440))), Polygon(C((1448, 940), (1560, 1000), (1700, 1060), (1580, 1115), (1448, 1085))), Polygon(C((1395, 1200), (1590, 1235), (1640, 1330), (1640, 1440), (1400, 1420), (1300, 1370), (1370, 1270))), Polygon(C((585, 862), (1012, 868), (1012, 900), (640, 902)))]
REDONDA, OITAVADA = C((1200, 1092))[0], C((1134, 1500))[0]; CRUZES = C((1405, 890), (1400, 975), (1385, 1050)); MURO_NO = C((380, 742), (700, 744), (1030, 738), (1078, 712), (1112, 672), (1140, 625)); DEGRAUS = C((690, 1060), (690, 1200), (570, 1200), (570, 1060)); LOMBA_Z = -462.
NOMES = ('muro_capelas',)
FAIXA = []

def feito(m): return dentro(m, LARGO.buffer(20)) and dentro(m, Point(X((-1953, -320))[0]))
def _rua(m): p = X((-1945, -398))[0]; return next(r for r in m.roads if r.name == 'Rua das Capelas' and r.g.distance(Point(p)) < 4)
def estradas(m, roads):
    if not feito(m): return
    m.roads = roads; r = _rua(m); r.w = r.wantes = 5.2; k = np.interp(np.minimum(np.hypot(*(r.xz - r.xz[0]).T), np.hypot(*(r.xz - r.xz[-1]).T)), (0, 10), (0, 1)); m.locais._mexe(r, k[:, None] * np.array([.45, 0]))
def pavimento(m):
    if not feito(m): return
    m.RU[2] = shapely.union_all([m.RU[2], VIA_P]).buffer(0); m.RU[1] = m.RU[1].difference(VIA_P).difference(Polygon(C((560, 700), (1180, 700), (1180, 880), (1040, 900), (560, 900)))); m.RU[3] = shapely.union_all([m.RU[3], TERRA]).difference(VIA_P).difference(m.RU[1])
    z = X((0, LOMBA_Z))[0, 1]; g = _rua(m).g.buffer(6).intersection(m.RU[1]).intersection(box(-9e4, -9e4, 9e4, z)); m.RU[1] = m.RU[1].difference(g); m.RU[2] = m.RU[2].union(g)
    r = _rua(m); braços = [q for q in m.roads if q.name == 'Rua das Capelas' and q.oneway and q.g.distance(r.g) < 2]; FAIXA[:] = [shapely.union_all([q.g.buffer(q.w / 2 + 2.2, cap_style=2, quad_segs=6) for q in [r, *braços]]).buffer(1.5).buffer(-1.5)]
def _zona(): return box(*X((-1975, LOMBA_Z - 2), (-1925, -329)).ravel())
def passeios(m):
    if not feito(m) or not FAIXA: return Polygon()
    bairro = shapely.union_all([q.g.buffer(q.w / 2 + .1) for q in m.roads if q.name == 'Rua do Bairro' and q.g.distance(FAIXA[0]) < 5]); a = FAIXA[0].intersection(_zona()).difference(bairro); ilha = shapely.union_all([Polygon(i) for g in m.polys(m.RALL) if g.distance(FAIXA[0]) < 1 for i in g.interiors if Polygon(i).area < 120])
    oeste = Polygon(C((938, 1605), (985, 1420), (1000, 1160), (1018, 908), (1030, 908), (992, 1500), (962, 1765), (925, 1765)))
    return shapely.union_all([a.difference(ilha), LARGO, PASS_L, oeste]).difference(shapely.union_all([m.RALL, VIA_P, *RELVA_P]))
def limpo(): return shapely.union_all([LARGO.buffer(.5), MURO_G, *FALSOS, VIA_P.buffer(2), TERRA.buffer(.8), SAIBRO, PASS_L, *RELVA_P, LineString(MURO_NO).buffer(1.2), *[f.buffer(.8) for f in FAIXA]])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, shapely.union_all([MURO_G, *FALSOS]), ((MURO_G, 'muro_capelas', (140, 138, 132)),))
def relevo(m):
    """Lomba: os paralelos e o largo ficam 13 cm acima do alcatrao, com uma rampa a entrada, como na rua da igreja."""
    if not feito(m): return
    i = shapely.contains_xy(LARGO.buffer(-.8), m.X, m.Z); A_ = np.c_[m.X[i], m.Z[i], np.ones(i.sum())]; k = np.linalg.lstsq(A_, m.H[i], rcond=None)[0]; m.H[i] += (A_ @ k - m.H[i]) * .85      # largo em plano inclinado
    g = shapely.union_all([m.RU[2].intersection(LARGO.buffer(40)), LARGO, PASS_L]).buffer(.6); d = shapely.contains_xy(g, m.X, m.Z); e = m.ndimage.distance_transform_edt(d) * m.G; m.H[d] += .13 * np.clip(e[d] / 2.4, .35, 1)
def casa(m, g, qual):
    c = _anel(MURO_G); y = min(_y(m, p) for p in c); B = m.chunks[m.cid(*c[0])]; D = B['detalhe']; e = max(_y(m, p) for p in c) + 2.5; m.wall_ring(B, 'muro_reboco', c, y - 1, e, (.52, .51, .48), .1, y); m.bairros._plano(m, B, MURO_G, e - .15, (.42, .42, .41)); r = max((Ref(c[i], c[(i + 1) % 4], e) for i in range(4)), key=lambda r: r.n[0])
    caixa(D, r, -.1, r.L + .1, -.12, .05, -.3, .06, (.62, .61, .58), .1); f = r.t[1] < 0; u0 = r.L - 6.4 if f else .4; caixa(D, r, u0, u0 + 6, -.62, -.22, 0, .03, (.07, .07, .08), .1, 'f'); [caixa(D, r, u0, u0 + 6, -.6 + k * .1, -.56 + k * .1, .03, .06, (.36, .35, .33), .1, 'fc') for k in range(4)]
    for v in (-.7, -1.2, -1.7, -2.2): caixa(D, r, 0, r.L, v, v + .02, 0, .012, (.36, .35, .33), 0, 'f')
# ---------------------------------------------------------------- pecas
def _cruz(D, p, y, h, cor, e=.07, r=None):
    r = r or Ref(p - [0, .5], p + [0, .5], y); caixa(D, r, .5 - e, .5 + e, 0, h, -e, e, cor, .1, 'fctedb'); w = h * .3; caixa(D, r, .5 - w, .5 + w, h * .66, h * .66 + 2 * e, -e, e, cor, .1, 'fctedb')
def _porta(D, r, c, w, h, granito=(.52, .50, .46)):
    """Porta em arco de ferro, com moldura de granito."""
    k = np.linspace(0, math.pi, 9); z = h - w / 2; P = lambda R, t, o: r.p(c + R * math.cos(t), z + R * math.sin(t) * 1.25, o)
    for s in (-1, 1): caixa(D, r, c + s * (w / 2 + .1) - .1, c + s * (w / 2 + .1) + .1, 0, z, -.4, .1, granito, 0, 'fced')
    caixa(D, r, c - w / 2, c + w / 2, 0, z, -.4, .05, (.05, .05, .06), .1, 'f')
    for a, b in zip(k[:-1], k[1:]): face(D, (P(w / 2, a, .1), P(w / 2, b, .1), P(w / 2 + .2, b, .1), P(w / 2 + .2, a, .1)), r.d3(0, 0, 1), (*granito, 0)); face(D, (r.p(c, z, .05), P(w / 2, a, .05), P(w / 2, b, .05), P(w / 2, b, .05)), r.d3(0, 0, 1), (.05, .05, .06, .1))
    [caixa(D, r, x - .012, x + .012, .05, z + .25, .05, .07, (.20, .20, .20), .4, 'f') for x in np.linspace(c - w / 2 + .08, c + w / 2 - .08, 7)]; [caixa(D, r, c - w / 2, c + w / 2, v, v + .03, .05, .07, (.20, .20, .20), .4, 'f') for v in (.5, 1.2, z)]
def _anelado(c, R, n, a0=0.): a = a0 + np.arange(n) * 2 * math.pi / n; return np.c_[c[0] + R * np.cos(a), c[1] + R * np.sin(a)]
def _redonda(m):
    """Capela redonda, com cornija e cupula branca."""
    c = REDONDA; B = m.chunks[m.cid(*c)]; D = B['detalhe']; y = _y(m, c); R = 2.35; n = 20; BR = (.90, .90, .89); m.wall_ring(B, 'muro_reboco', _anel(Polygon(_anelado(c, R, n))), y - .8, y + 3.2, BR, .1, y); N_ = [(R + .22, 3.12), (R + .22, 3.32), (R - .05, 3.36), (R * .93, 3.9), (R * .74, 4.5), (R * .45, 4.95), (.06, 5.15)]; a = np.arange(n + 1) * 2 * math.pi / n
    q = lambda r, h, t: (c[0] + r * math.cos(t), y + h, c[1] + r * math.sin(t))
    for i in range(n):
        w = (a[i] + a[i + 1]) / 2; face(D, (q(R, 3.12, a[i]), q(R, 3.12, a[i + 1]), q(R + .22, 3.12, a[i + 1]), q(R + .22, 3.12, a[i])), (0, -1, 0), (.60, .59, .56, .1))
        for (r0, h0), (r1, h1) in zip(N_[:-1], N_[1:]): s = math.atan2(max(r0 - r1, 0), h1 - h0 + 1e-6); face(D, (q(r0, h0, a[i]), q(r0, h0, a[i + 1]), q(r1, h1, a[i + 1]), q(r1, h1, a[i])), (math.cos(w) * math.cos(s), math.sin(s), math.sin(w) * math.cos(s)), (*((.62, .61, .58) if h0 < 3.3 else (.86, .86, .85)), .1))
    _cruz(D, c, y + 5.1, .9, (.60, .59, .56)); r = lado(c + [R * .995, -.9], c + [R * .995, .9], y, np.array([1., 0])); _porta(D, r, .9, 1.3, 2.5)
def _oitavada(m):
    """Capela branca de oito lados, com cunhais de granito e telhado em piramide."""
    c = OITAVADA; B = m.chunks[m.cid(*c)]; D = B['detalhe']; y = _y(m, c); R = 2.15; G = (.50, .48, .43); BR = (.90, .90, .89); p = _anel(Polygon(_anelado(c, R, 8, math.pi / 8))); m.wall_ring(B, 'muro_reboco', p, y - .8, y + 2.9, BR, .1, y)
    for i in range(8):
        r = Ref(p[i], p[(i + 1) % 8], y); caixa(D, r, -.02, .2, 0, 2.9, 0, .06, G, 0, 'fed'); caixa(D, r, r.L - .2, r.L + .02, 0, 2.9, 0, .06, G, 0, 'fed'); caixa(D, r, -.05, r.L + .05, 2.72, 2.98, -.1, .16, G, 0); caixa(D, r, 0, r.L, 0, .35, 0, .05, G, 0, 'fc')
    q = _anel(Polygon(_anelado(c, R + .12, 8, math.pi / 8)))
    for i in range(8): a, b = q[i], q[(i + 1) % 8]; n = Ref(a, b, 0).n; face(D, ((a[0], y + 2.98, a[1]), (b[0], y + 2.98, b[1]), (c[0], y + 5.1, c[1]), (c[0], y + 5.1, c[1])), (n[0] * .7, .7, n[1] * .7), (.88, .88, .87, .1))
    _cruz(D, c, y + 5., .7, G); r = max((Ref(p[i], p[(i + 1) % 8], y) for i in range(8)), key=lambda r: r.n @ np.array([.7, .75])); _porta(D, r, r.L / 2, 1., 2.3)
def _arvs(m):
    """Platanos dos dois passeios: (x, z, tipo, escala)."""
    r = _rua(m); o = []; L = r.L; s0 = r.g.project(Point(X((-1950, -352))[0])); s1 = r.g.project(Point(X((-1937, -458))[0]))
    for k, s in enumerate(np.arange(min(s0, s1), max(s0, s1), 8.6)):
        c = np.array(m.at(r, s)); t = np.array(m.tang(r, s)); n = np.array([-t[1], t[0]]); [o.append((*(c + n * g * (r.w / 2 + .75)), 2, .64 + .09 * math.sin(k * 2.1 + g))) for g in (1, -1)]
    return o
def _brancos(m, pts, h, cor=(.55, .55, .53), fiadas=True):
    """Muro de blocos de cimento com o topo a acompanhar a rua."""
    c = np.array(LineString(pts).segmentize(3.).coords); y = np.array([_y(m, p) for p in c]) + h
    for a, b, u, v in zip(c[:-1], c[1:], y[:-1], y[1:]): math.dist(a, b) > .2 and murete(m, a, b, min(_y(m, a), _y(m, b)) - 1.2, u, v, cor)
def exteriores(m, CHAO):
    if not feito(m): return
    from bar75 import _cor
    import jardins, ilhas
    r = _rua(m); z0 = X((0, LOMBA_Z))[0, 1]; TJ = (.44, .20, .14); GR = (.52, .51, .48)
    # fiada de pedra clara na lomba e na passagem para a terra
    s = r.g.project(Point(X((-1937, LOMBA_Z))[0])); c = np.array(m.at(r, s)); t = np.array(m.tang(r, s)); n = np.array([-t[1], t[0]]); a, b = C((1150, 774), (1282, 780))
    for p, q in ((c - n * 2.6, c + n * 2.6), (a, b)): L = int(math.dist(p, q)); u = (q - p) / math.dist(p, q); [m.drape(LineString([p + u * (k + .02), p + u * (k + .97)]).buffer(.3, cap_style=2).intersection(m.RALL), 'detalhe', .05, attr=_cor((.78, .77, .73) if k % 2 else (.72, .71, .67))) for k in range(L + 1)]
    # faixas de tijolo do largo
    V = [((x, 905), (x - 18, 1560)) for x in (645, 745, 890, 965)] + [((820, 905), (815, 1010)), ((705, 1360), (700, 1520)), ((860, 1360), (855, 1560))]; Hz = [((540, z), (1010, z + 6)) for z in (950, 1120, 1215, 1275, 1360, 1510)] + [((640, 1012), (745, 1014)), ((885, 1160), (1000, 1162)), ((740, 1330), (985, 1333))]
    m.drape(shapely.union_all([LineString(C(*q)).buffer(.13, cap_style=2) for q in V + Hz]).intersection(LARGO.buffer(-.3)).difference(Polygon(DEGRAUS)), 'detalhe', .145, attr=_cor(TJ))
    d = DEGRAUS; ctr = d.mean(0); y = max(_y(m, p) for p in d) + .1
    for k in range(3): q = Polygon([p + (ctr - p) / np.hypot(*(ctr - p)) * k * .5 for p in d]); e = y + .16 * (k + 1); m.wall_ring(m.chunks[m.cid(*ctr)], 'muro_reboco', _anel(q), y - 1, e, (.60, .60, .57), .1, y); m.bairros._plano(m, {'cobertura': m.chunks[m.cid(*ctr)]['muro_reboco']}, q, e, (.66, .66, .63))
    # muros da rua: fora dos passeios, sem tapar as entradas
    if FAIXA:
        outras = shapely.union_all([q.g.buffer(q.w / 2 + 2.6) for q in m.roads if q.name != 'Rua das Capelas' and q.g.distance(FAIXA[0]) < 12]); l = FAIXA[0].exterior.intersection(_zona().buffer(-.5)).difference(outras).difference(m.BU.buffer(.4)); l = shapely.ops.linemerge(l) if l.geom_type != 'LineString' else l
        for q in m.lines(l): q.length > 3 and _brancos(m, q.coords, 1.0)
    _brancos(m, MURO_NO, 1.0); _brancos(m, C((938, 1602), (925, 1770)), .9)
    _redonda(m); _oitavada(m); m.drape(SAIBRO.difference(shapely.union_all([ruas.alarga(m, .05), m.SW])), 'detalhe', .05, attr=_cor((.38, .33, .26)))
    for p in CRUZES:
        y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; k = Ref(p - [0, .9], p + [0, .9], y); caixa(D, k, 0, 1.8, -.3, .22, -.9, .9, (.82, .82, .80), .1); caixa(D, k, .5, 1.3, .22, .95, -.4, .4, (.86, .86, .84), .1); _cruz(D, p, y + .95, 2.9, (.90, .90, .89), .13)
    for p in C((1300, 800), (1435, 935), (1440, 1100), (1275, 1290), (1215, 1470), (1600, 1220)): m.centro._globo(m, p)
    rng = np.random.default_rng(15); [jardins._hortensia(m, *p, rng, (.70, .30, .08)) for p in ()]
    for p in C((1500, 1050), (1560, 1300), (1480, 1330)):       # mesas de pedra do parque
        y = _y(m, p); k = Ref(p - [.9, 0], p + [.9, 0], y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, k, 0, 1.8, .68, .76, -.4, .4, (.82, .82, .80), .1, 'fctedb'); [caixa(D, k, u, u + .15, 0, .68, -.25, .25, (.78, .78, .76), .1, 'fted') for u in (.25, 1.4)]; [caixa(D, k, 0, 1.8, .0, .42, o, o + .28, (.80, .80, .78), .1, 'fcted') for o in (-1.0, .72)]
    # placa castanha na ilha da entrada
    i = min((i for i in ilhas.PLANO if i.tipo == 'ilha'), key=lambda i: math.dist(i.centro, X((-1952, -329))[0]), default=None)
    if i is not None and not i.nucleo.is_empty and math.dist(i.centro, X((-1952, -329))[0]) < 12:
        p = np.array(i.nucleo.centroid.coords[0]); y = _y(m, p) + .1; D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .2, y + 2.75, .035, INOX, .6, 6); CT = (.30, .12, .06); r = lado(p - [.62, -.15], p + [.62, -.15], y, np.array([.2, 1.])); caixa(D, r, 0, 1.27, 2.2, 2.72, .03, .06, BRANCO, .2, 'fctbed'); caixa(D, r, .02, 1.25, 2.22, 2.7, .06, .066, CT, .2, 'f')
        [_placa(m, *r.p(.76, v, .07), r.n, .9, h, tx, CT, (.93, .92, .88)) for v, h, tx in ((2.58, .14, 'parque das'), (2.38, .2, 'Capelas'))]; e = r.t @ np.array([1., 0]) > 0; U = lambda x: x if e else 1.27 - x; face(D, (r.p(U(.08), 2.46, .068), r.p(U(.2), 2.36, .068), r.p(U(.2), 2.56, .068), r.p(U(.2), 2.56, .068)), r.d3(0, 0, 1), (.93, .92, .88, .1)); caixa(D, r, min(U(.2), U(.3)), max(U(.2), U(.3)), 2.44, 2.48, .066, .07, (.93, .92, .88), .1, 'f')
    CHAO += [(q, 85, 120) for q in m.polys(RELVA_P[0].buffer(0).intersection(Polygon()))]; m.OCUPADO += [LARGO, VIA_P, TERRA, SAIBRO, PASS_L, *FAIXA, *RELVA_P, MURO_G]
def relvados(m): return list(RELVA_P) if feito(m) else []
def arvores(m):
    if not feito(m): return []
    return _arvs(m) + [(*p, 2, s) for p, s in zip(C((1112, 1240), (1108, 1345), (1090, 1690), (1120, 960), (1175, 930), (1200, 1255), (1168, 1370), (1660, 1080), (1700, 1290), (1520, 1290), (1580, 1500), (1450, 1530), (700, 885), (860, 885), (960, 885), (950, 1020), (912, 1448)), (.4, .42, .6, .38, .4, .35, .3, 1.2, 1.1, .7, 1., 1.1, .4, .35, .3, .3, .3))]
