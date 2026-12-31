"""Bombas BP de Giao, na N223 com a Rua Agostinho da Mota Pereira, pedidas pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno da cobertura, da loja, da lavagem, do armazem e do muro em curva. Aproximado, visto nas capturas: altura e curva da cobertura, bombas, totem, letreiros, escada das traseiras. Abastece-se ao lado da ilha do meio (po_giao, em locais.gd); os pneus e as jantes (of_giao, Cardoso) ficam atras da Helar, em negocios.py. As mangueiras sao inventadas."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import murete
from bar75 import _y, _anel, VIDRO
from canedo import _haste

G = lambda *p: X(*[(-1280 + x / 14, 1200 + z / 14) for x, z in p])       # ortofoto das bombas
W, S, E, N = G((328, 603), (497, 773), (812, 455), (650, 285)); uh, vh = (N - W) / math.dist(N, W), (S - W) / math.dist(S, W); LU, LV = math.dist(N, W), math.dist(S, W)
LOJA = Polygon(G((672, 306), (835, 430), (947, 545), (868, 635), (752, 522), (616, 392))); COBERT = Polygon([W, S, E, N])
HELAR = Polygon(G((1285, 873), (1420, 1008), (1050, 1388), (915, 1255))); LAVA = G((640, 955), (805, 1110), (760, 1165), (595, 1005))
MURO = G((985, 478), (1100, 548), (1180, 598), (1240, 640), (1272, 680), (1270, 740), (1228, 790), (1300, 868)); LOTE = Polygon(G((400, 175), (560, 235), (700, 300), (985, 490), (1180, 608), (1235, 650), (1262, 690), (1258, 735), (1215, 790), (1270, 872), (905, 1250), (790, 1260), (110, 650), (110, 610)))
BAIXO = Polygon(G((1245, 795), (1285, 690), (1420, 760), (1530, 850), (1540, 980), (1425, 1000), (1300, 868))); RELVA = Polygon(G((425, 265), (438, 300), (300, 500), (262, 490), (330, 385)))
VD, PT, LR = (.02, .20, .09), (.05, .055, .06), (.80, .38, .03)
NOMES = ('bp_loja', 'bp_helar')
def feito(m): return dentro(m, LOTE.buffer(20))
def estradas(m, roads): pass
def pavimento(m):
    if feito(m): g = shapely.union_all([LOTE.difference(RELVA), BAIXO]).difference(shapely.union_all([LOJA, HELAR])); m.RU[1] = shapely.union_all([m.RU[1], g]).difference(RELVA).buffer(0)
def passeios(m): return Polygon()
def limpo(): return shapely.union_all([LOTE, BAIXO, HELAR.buffer(1), LineString(MURO).buffer(1)])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, COBERT.union(LOJA), ((LOJA, 'bp_loja', (170, 70, 50)),)); m.centro.troca(m, bld, HELAR.buffer(1), ((HELAR, 'bp_helar', (200, 200, 198)),))
def relevo(m):
    """Plataforma das bombas, plana, segura pelo muro em curva; o patio das traseiras acompanha a rua."""
    if not feito(m): return
    g = LOTE.union(HELAR); x0, z0, x1, z1 = g.buffer(14).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; x, z, h = m.X[s], m.Z[s], m.H[s]; p0 = G((230, 450))[0]; y0 = _y(m, p0); k = shapely.contains_xy(g, x, z); c = np.linalg.lstsq(np.c_[x[k] - p0[0], z[k] - p0[1]], h[k] - y0, rcond=None)[0]; f = min(1, .015 / max(np.hypot(*c), 1e-6)); alvo = y0 + f * (c[0] * (x - p0[0]) + c[1] * (z - p0[1]))
    p = shapely.points(x, z); d = shapely.distance(g, p); ruas = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(g) < 20]); e = shapely.distance(ruas, p); w = np.clip(1 - d / 5, 0, 1) * np.clip((e - .8) / 5, 0, 1); w = w * w * (3 - 2 * w); h += (alvo - h) * w
def casa(m, g, qual): c = g.centroid; {'bp_loja': _loja, 'bp_helar': _helar}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _paredes(m, B, g, alto, cor, telhado, y=None):
    c = _anel(g); hs = [_y(m, p) for p in c]; y = float(np.median(hs)) + .1 if y is None else y; m.wall_ring(B, 'muro_reboco', c, min(hs) - 1, y + alto, cor, .1, y); m.bairros._plano(m, B, g, y + alto - .3, telhado); return y, [Ref(c[i], c[(i + 1) % len(c)], y) for i in range(len(c))]
def _loja(m, B):
    D = B['detalhe']; y, R = _paredes(m, B, LOJA, 3.9, PT, (.44, .16, .11))
    for r in R:
        if r.L < 4: continue
        if r.n @ (-uh) > .3 or r.n @ vh > .3:       # frentes viradas para as bombas e para o estacionamento
            caixa(D, r, .4, r.L - .4, .1, 2.8, 0, .04, VIDRO, .9, 'f'); [caixa(D, r, u - .04, u + .04, .1, 2.8, .04, .08, (.14, .15, .15), .2, 'fed') for u in np.linspace(.4, r.L - .4, max(3, int(r.L / 1.6)))]; caixa(D, r, 0, r.L, 2.8, 3.9, 0, .18, (.03, .05, .04), .1, 'fcbed'); r.L > 9 and _placa(m, *r.p(r.L * .5, 3.35, .22), r.n, 4.6, .5, 'PINGO DOCE & GO', (.03, .05, .04), (.62, .74, .20))
        caixa(D, r, 0, r.L, 3.8, 3.95, -.1, .1, VD, .4, 'fcb')
def _helar(m, B):
    """Loja e armazem: frente preta e baixa para as bombas, volume cinzento em cima, traseiras brancas com escada."""
    D = B['detalhe']; CZ = (.25, .27, .26); y0 = _y(m, G((880, 1220))[0]); y, R = _paredes(m, B, HELAR, 7.4, CZ, (.80, .80, .79), y0 + .1)
    for r in R:
        frente = r.n @ (LOTE.centroid.coords[0] - np.array(HELAR.centroid.coords[0])) > 0 and r.L > 20; chao = min(_y(m, r.p(u, 0, 1.2)[::2]) for u in (.5, r.L - .5)) - y
        [caixa(D, r, u, u + .03, 0 if not frente else 4.2, 7.4, 0, .02, (.19, .20, .195), .2, 'f') for u in np.arange(.5, r.L, .5)]; caixa(D, r, 0, r.L, 7.3, 7.5, -.1, .08, (.40, .41, .41), .4, 'fcb')
        if frente: caixa(D, r, 0, r.L, 0, 4.2, 0, .12, PT, .1, 'fced'); caixa(D, r, 1., r.L - 1., .2, 2.9, .12, .15, VIDRO, .9, 'f'); [caixa(D, r, u, u + .08, .2, 2.9, .15, .2, (.20, .20, .20), .2, 'fed') for u in np.linspace(1., r.L - 1., 9)]; caixa(D, r, r.L * .5 - 2.6, r.L * .5 + 2.6, 2.9, 4.3, .12, .3, LR, .2, 'fctbed'); _placa(m, *r.p(r.L * .5, 3.6, .34), r.n, 3.6, .9, 'helar', LR, (.05, .05, .05))
        elif chao < -1.2: caixa(D, r, 0, r.L, chao - .3, .3, 0, .1, (.70, .70, .68), .1, 'fced'); r.L > 8 and [caixa(D, r, u, u + 1.8, chao, chao + 2.2, .1, .13, (.10, .10, .11), .2, 'f') for u in (r.L * .3, r.L * .65)]
def _mangueiras(D, r):
    """Duas mangueiras com pistola de cada lado da bomba: saem do topo, fazem a barriga quase no chao e voltam ao descanso."""
    V = ((0, 1.86, .30), (.01, 1.92, .42), (.03, 1.66, .50), (.07, 1.1, .54), (.13, .60, .53), (.21, .38, .48), (.29, .50, .44), (.31, .80, .41), (.28, 1.06, .39))
    for s in (1, -1):
        for c, k in ((1.06, 1), (2.34, -1)):
            Q = [np.array(r.p(c + k * a, v, s * o)) for a, v, o in V]
            for a, b in zip(Q[:-1], Q[1:]):
                d = (b - a) / np.linalg.norm(b - a); u = r.d3(1, 0, 0); u = u - d * (u @ d); u = u / np.linalg.norm(u); v = np.cross(d, u)
                for w, n in ((u, v), (v, u)): [face(D, [a - w * .022, b - w * .022, b + w * .022, a + w * .022], n * z, (.03, .03, .035, .2)) for z in (1, -1)]
            h = c + k * .28; caixa(D, r, h - .10, h + .10, .94, 1.22, *sorted((s * .3, s * .34)), (.62, .64, .20), .3, 'ftced'); caixa(D, r, h - .04, h + .04, 1.0, 1.24, *sorted((s * .34, s * .45)), (.05, .32, .12), .2, 'ftced')
def _cobertura(m):
    """Cobertura verde em asa: baixa junto a loja, a subir em curva para a ponta virada a estrada."""
    D = m.chunks[m.cid(*COBERT.centroid.coords[0])]['detalhe']; y = _y(m, W * .5 + S * .5 + uh * 9); h = lambda u, v: y + 4.75 + 4.1 * max(1 - u / (LU * .8), 0) ** 1.9 * (1 - .35 * v / LV); P = lambda u, v, b=0: (*(W + uh * u + vh * v)[:1], h(u, v) - b, (W + uh * u + vh * v)[1]); us, vs = np.linspace(0, LU, 13), np.linspace(0, LV, 5)
    def quad(q, n, c): face(D, q, n, (*c, .4))
    for a, b in zip(us[:-1], us[1:]):
        for c, d in zip(vs[:-1], vs[1:]):
            k = np.cross(np.subtract(P(b, c), P(a, c)), np.subtract(P(a, d), P(a, c))); k = k / np.linalg.norm(k); k = k if k[1] > 0 else -k; quad([P(a, c), P(b, c), P(b, d), P(a, d)], k, (.03, .16, .08)); quad([P(a, c, .3), P(b, c, .3), P(b, d, .3), P(a, d, .3)], -k, (.03, .12, .07))
        for v, s in ((0, -1), (LV, 1)): quad([P(a, v, .45), P(b, v, .45), P(b, v, -.12), P(a, v, -.12)], (vh[0] * s, 0, vh[1] * s), VD)
    for c, d in zip(vs[:-1], vs[1:]):
        for u, s in ((0, -1), (LU, 1)): quad([P(u, c, .45), P(u, d, .45), P(u, d, -.12), P(u, c, -.12)], (uh[0] * s, 0, uh[1] * s), VD)
    for u, v in ((5.5, 3.6), (5.5, 13.2), (15.5, 3.6), (15.5, 13.2)): p = W + uh * u + vh * v; tubo(m.chunks[m.cid(*p)]['mobil'], *p, _y(m, p) - .3, h(u, v) - .25, .16, (.02, .12, .06), .4, 8)
    for u in (8.5, 14.2):       # duas ilhas de bombas
        for v in (5.2, 11.6):
            p = W + uh * u + vh * v; yb = _y(m, p); r = Ref(p - vh * 1.7, p + vh * 1.7, yb); B = m.chunks[m.cid(*p)]['mobil']; caixa(B, r, 0, 3.4, -.2, .14, -.55, .55, (.62, .62, .60), .1, 'fcted'); caixa(B, r, 1., 2.4, .14, 1.05, -.3, .3, (.78, .79, .78), .4, 'fted'); caixa(B, r, 1., 2.4, 1.05, 1.9, -.3, .3, (.04, .10, .06), .4, 'fcted'); [caixa(B, r, 1.25, 2.15, 1.3, 1.65, o, o + .015, (.30, .42, .36), .8, 'ft') for o in (.3, -.315)]; _mangueiras(m.chunks[m.cid(*p)]['detalhe'], r)
def _totem(m):
    p = G((372, 372))[0]; y = _y(m, p); r = Ref(p - uh * .85, p + uh * .85, y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, 1.7, -.3, 6., -.22, .22, VD, .4, 'fcted'); BRC = (.86, .87, .85); a = np.linspace(0, 2 * math.pi, 17)
    for s in (1, -1):
        q = lambda u0, u1, v0, v1, o, c: face(D, [r.p(u0, v0, o * s), r.p(u1, v0, o * s), r.p(u1, v1, o * s), r.p(u0, v1, o * s)], r.d3(0, 0, s), (*c, .4)); q(.05, 1.65, 4., 5.95, .23, BRC)
        for R, c, o in ((.62, (.10, .42, .08), .24), (.46, (.62, .68, .08), .25), (.24, (.86, .84, .40), .26)): [face(D, [r.p(.85, 4.95, o * s), r.p(.85 + R * (1 if i % 2 == 0 else .82) * math.cos(a[i]), 4.95 + R * (1 if i % 2 == 0 else .82) * math.sin(a[i]), o * s), r.p(.85 + R * (.82 if i % 2 == 0 else 1) * math.cos(a[i + 1]), 4.95 + R * (.82 if i % 2 == 0 else 1) * math.sin(a[i + 1]), o * s), r.p(.85 + R * (.82 if i % 2 == 0 else 1) * math.cos(a[i + 1]), 4.95 + R * (.82 if i % 2 == 0 else 1) * math.sin(a[i + 1]), o * s)], r.d3(0, 0, s), (*c, .4)) for i in range(16)]
        q(.05, 1.65, 3.4, 3.85, .23, PT); [q(.95, 1.55, 2.75 - i * .55, 3.1 - i * .55, .23, (.03, .06, .04)) for i in range(4)]; q(.05, 1.65, .2, .6, .23, (.78, .76, .06))
def _lavagem(m):
    c = LAVA; t, n = (c[1] - c[0]) / math.dist(c[0], c[1]), (c[3] - c[0]) / math.dist(c[3], c[0]); L, Q = math.dist(c[0], c[1]), math.dist(c[0], c[3]); y = max(_y(m, p) for p in c) + .05; r = Ref(c[0], c[1], y); s = 1 if r.n @ n > 0 else -1; D = m.chunks[m.cid(*c.mean(0))]['mobil']; o0, o1 = sorted((0, s * Q))
    caixa(D, r, -.2, L + .2, 3.3, 3.9, o0 - .2, o1 + .2, VD, .4, 'fctbed'); [caixa(D, r, u - .08, u + .08, -.3, 3.3, o0 + .2, o1 - .2, (.70, .72, .70) if 0 < i < 4 else VD, .2, 'fted') for i, u in enumerate(np.linspace(.1, L - .1, 5))]
    for o, k in ((o0 - .2, -1), (o1 + .2, 1)): _placa(m, *r.p(L / 2, 3.6, o + .05 * k), r.n * k, 3., .46, 'LAVAGEM', [round(x ** 2.2, 4) for x in VD], (.93, .93, .91))      # os pneus passaram para tras da Helar (negocios.py)
def exteriores(m, CHAO):
    if not feito(m): return
    m.OCUPADO += [LOTE, BAIXO, HELAR]; _cobertura(m); _totem(m); _lavagem(m); livre = lambda p, d=.4: not shapely.union_all([r.g.buffer(r.w / 2 + d) for r in m.roads if r.g.distance(Point(p)) < 12]).contains(Point(p))
    c = np.array(LineString(MURO).segmentize(2.).coords); o = np.array(LOTE.centroid.coords[0])
    for a, b in zip(c[:-1], c[1:]):       # muro alto em curva com vedacao
        if not (livre(a) and livre(b)): continue
        d = (a + b) / 2 - o; d = d / np.hypot(*d); yp = [max(_y(m, q - d * 1.6), _y(m, q)) + .45 for q in (a, b)]; lo = min(_y(m, a + d * 2.2), _y(m, b + d * 2.2), *yp) - 1; murete(m, a, b, lo, *yp, (.62, .61, .58), .3); r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; caixa(D, r, 0, .05, yp[0], yp[0] + 1.1, -.03, .03, (.03, .13, .08), .4, 'fted'); [[face(D, [r.p(0, yp[0] + v, 0), r.p(r.L, yp[1] + v, 0), r.p(r.L, yp[1] + v + .03, 0), r.p(0, yp[0] + v + .03, 0)], r.d3(0, 0, s), (*VD, .2)) for s in (1, -1)] for v in (.3, .55, .8, 1.05)]
    for i, p in enumerate(G((540, 205), (575, 222), (610, 240), (645, 262))): livre(p) and _haste(m, p, 7., (.72, .73, .74), .045)
    for p in G((432, 262), (1010, 1010)):
        if livre(p): y = _y(m, p); r = Ref(p - uh * .4, p + uh * .4, y); D = m.chunks[m.cid(*p)]['detalhe']; _haste(m, p, 3.6, (.30, .31, .32), .06); caixa(D, r, 0, .8, 1.5, 3.5, .07, .14, LR, .2, 'ftcbed')
    for p in G((1310, 735), (1360, 765)):       # contentores vermelhos do patio de baixo
        if livre(p, 1.6): y = _y(m, p); t = G((1420, 795))[0] - G((1310, 735))[0]; t = t / np.hypot(*t); r = Ref(p - t * 1.5, p + t * 1.5, y); caixa(m.chunks[m.cid(*p)]['mobil'], r, 0, 3., 0, 1.5, -.8, .8, (.48, .04, .03), .4, 'fcted')
    [_haste(m, p, 8., (.10, .11, .11), .07) for p in G((880, 690), (530, 890), (1240, 700)) if livre(p, .6)]
def relvados(m): return [RELVA] if feito(m) else []
def arvores(m): return []
