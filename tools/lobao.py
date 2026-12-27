"""Rua do Comercio (EN 223), em Lobao: Cafe Ritual Imaginario e entrada do Hollywood. Para locais.py.
Real, lido nas Ortofotos 2021 da DGT: posicao, contorno, patio, canteiros e filas de carros. Aproximado: alturas, cores e pormenores.
Ponto de encontro previsto (ainda sem funcao no jogo): ENCONTRO, no patio do Hollywood, com a zona LIVRE plana e sem obstaculos."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo, INOX
from gassamar import lado
import referencias
from referencias import X, dentro, _placa, _tampa, CINZ, ESC

orient = lambda g: shapely.geometry.polygon.orient(g, -1)
aro = lambda g: np.array(orient(g).exterior.coords)[:-1]
# ---- cafe: u ao longo da frente (de sul para norte), o para fora, em direcao a estrada
FA, FB = X((-1317.4, 2927.3), (-1312., 2913.2)); RF = Ref(FA, FB, 0); LF = RF.L; FUNDO = 14.
def loc(g): return shapely.transform(g, lambda c: RF.a + RF.t * c[:, :1] + RF.n * c[:, 1:])
def curvo(u0, u1, o0, o1, r, cantos):
    """Retangulo com os cantos de fora (e: esquerdo, d: direito) arredondados."""
    b = box(u0, o0, u1, o1); g = b.buffer(-r).buffer(r)
    if 'e' not in cantos: g = g.union(box(u0, o0, u0 + r, o1))
    if 'd' not in cantos: g = g.union(box(u1 - r, o0, u1, o1))
    return g.union(box(u0, o0, u1, o0 + r))
RES = loc(box(.5, -FUNDO, LF - .5, -1.7)); CORPO = loc(box(.8, -FUNDO, LF - .8, -1.5).union(box(5.2, -2, 10.7, 0)))
ESQ, DIR = loc(curvo(-.1, 5.2, -6, .15, 1.7, 'e')), loc(curvo(10.7, LF + .1, -6, .15, 1.7, 'd'))
RECUO, CASOTA = loc(curvo(3.6, 11.6, -11.5, -1.6, 1.5, 'ed')), loc(box(4.6, -10.5, 10.4, -3.2))
TERRACO = loc(box(-.3, -1.8, LF + .3, 3.6)); FRENTE = Polygon(X((-1310.9, 2912.3), (-1303.6, 2911.8), (-1297, 2911.8), (-1304.5, 2932.6), (-1312.2, 2931.4), (-1317.6, 2927.6), (-1312, 2913.2)))
ENVOLVE = shapely.union_all([loc(box(-.8, -FUNDO - .8, LF + .8, 4)), FRENTE])
PESSEGO, PESS_L, MOSAICO = (.80, .64, .49), (.50, .33, .21), (.36, .22, .14)
# ---- hollywood
PATIO = Polygon(X((-1370, 2790.8), (-1302.5, 2793), (-1302.5, 2810.4), (-1282.4, 2810.4), (-1282.4, 2818.2), (-1303.7, 2818.8), (-1303.7, 2836), (-1333, 2838), (-1356, 2841), (-1358.3, 2836), (-1363, 2835), (-1363.8, 2820.5), (-1358.4, 2819), (-1358.8, 2809.5), (-1369.6, 2809.8)))
CANT_N = Polygon(X((-1302.5, 2793), (-1283, 2793), (-1282, 2795.3), (-1279.9, 2804.5), (-1280.1, 2809.3), (-1282.4, 2810.4), (-1302.5, 2810.4)))
CANT_S = Polygon(X((-1282.4, 2818.2), (-1279.2, 2819.6), (-1278.8, 2834.4), (-1303.7, 2836.6), (-1303.7, 2818.8)))
GRADE_N, GRADE_S = X((-1282.4, 2810.4), (-1280.1, 2809.3), (-1279.9, 2804.5), (-1282, 2795.3), (-1283, 2791)), X((-1282.4, 2818.2), (-1279.2, 2819.6), (-1278.8, 2834.4))
ENTRADA = Polygon(X((-1283, 2791), (-1277, 2791), (-1270, 2812), (-1272, 2834.4), (-1278.8, 2834.4), (-1279.2, 2819.6), (-1282.4, 2818.2), (-1282.4, 2810.4), (-1280.1, 2809.3), (-1279.9, 2804.5), (-1282, 2795.3)))
LIVRE = Polygon(X((-1354, 2801.5), (-1305, 2801.5), (-1305, 2829), (-1354, 2829))); ENCONTRO = X((-1328, 2822))[0]
CARROS = [(-1352, 2796.2, 0), (-1346.2, 2796, 1), (-1340.6, 2796.2, 0), (-1334.8, 2796.4, 0), (-1328.9, 2796.2, 0), (-1323.6, 2796.5, 1), (-1318.3, 2796.3, 0), (-1310.6, 2796.8, 0), (-1306.4, 2797, 1), (-1326.3, 2833.2, 1), (-1320, 2833.9, 0), (-1314.2, 2833.8, 1), (-1308.2, 2833.2, 0)]
referencias.LOTES.append(PATIO)

def _alt(m, p): return float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
def limpo(): return shapely.union_all([ENVOLVE, PATIO, CANT_N, CANT_S, ENTRADA])
def edificios(m, bld):
    if not dentro(m, RES): return
    t = loc(box(0, -FUNDO - 6, LF, 0)); bld[:] = [b for b in bld if b[0].intersection(t).area < .3 * b[0].area]; bld.append([orient(RES), {'medida': True, 'telha': (109, 105, 108), 'local': 'lobao'}])
def relevo(m):
    """O patio do Hollywood fica ao nivel do caminho que o atravessa; o largo do cafe ao nivel da estrada."""
    if not dentro(m, PATIO): return
    r = min((r for r in m.roads if r.cls == 'service'), key=lambda r: r.g.distance(Point(ENCONTRO))); hall = shapely.union_all([PATIO, CANT_N, CANT_S]); y0 = _alt(m, X((-1303.5, 2925))[0])
    for g, alvo in ((hall, None), (ENVOLVE, y0)):
        x0, z0, x1, z1 = g.buffer(7).bounds; k = np.nonzero((m.X > x0) & (m.X < x1) & (m.Z > z0) & (m.Z < z1)); pt = shapely.points(np.c_[m.X[k], m.Z[k]]); h = m.H[k].copy(); d = shapely.distance(g, pt); w = np.clip(1 - d / 6, 0, 1) * np.clip(shapely.distance(m.RALL, pt) / 1.5, 0, 1)
        if alvo is None: e = shapely.get_coordinates(shapely.line_interpolate_point(r.g, shapely.line_locate_point(r.g, pt))); alvo = m.bil(m.H, e[:, 0], e[:, 1])
        m.H[k] = h * (1 - w) + alvo * w

def _bloco(m, B, g, y0, y1, cor, topo, baixo=False):
    c = aro(g); m.wall_ring(B, 'muro_reboco', c, y0, y1, cor, .1, y0); D = B['detalhe']; v, t = m.tri2d(g.buffer(-.005)); i = m.up(v, t)
    D.add(np.c_[v[:, 0], np.full(len(v), y1), v[:, 1]], (0, 1, 0), v, 0, (*topo, 0), i)
    if baixo: D.add(np.c_[v[:, 0], np.full(len(v), y0), v[:, 1]], (0, -1, 0), v, 0, (*PESS_L, 0), i[::-1])
def casa(m, g):
    B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]; D = B['detalhe']; J, P_ = m.locais.janela, m.locais.porta; y = _alt(m, X((-1311, 2921))[0]) + .15; laje = (.42, .38, .32)
    _bloco(m, B, RES, y - 1.2, y + 3.2, PESSEGO, laje); _bloco(m, B, CORPO, y + 3.2, y + 8.2, PESSEGO, laje, True)
    for q in (ESQ, DIR): _bloco(m, B, q, y + 3.1, y + 4.75, PESSEGO, laje, True); _bloco(m, B, q, y + 6.35, y + 8.35, PESSEGO, laje, True)
    _bloco(m, B, RECUO, y + 8.2, y + 9.8, PESSEGO, laje); _bloco(m, B, CASOTA, y + 9.8, y + 11, PESSEGO, (.12, .12, .13))
    r = Ref(RF.a, RF.b if hasattr(RF, 'b') else RF.a + RF.t * LF, y); s = Ref(r.a - r.n * 1.7, r.a + r.t * LF - r.n * 1.7, y); c = Ref(r.a - r.n * 1.5, r.a + r.t * LF - r.n * 1.5, y)
    for u in (.35, 4.6, 7.6, 10.4, LF - .75): caixa(D, r, u, u + .4, -.8, 3.12, -.45, 0, MOSAICO, .1, 'fted')
    # loja do rés do chao: montras escuras do cafe a esquerda, outra loja a direita
    for u0, u1 in ((.8, 4.5), (4.9, 7.5), (10.7, LF - .8)):
        caixa(D, s, u0, u1, .1, 2.6, 0, .05, (.03, .035, .04), .9, 'fced'); n = max(2, round((u1 - u0) / 1.2))
        for k in range(n + 1): u = u0 + (u1 - u0 - .06) * k / n; caixa(D, s, u, u + .06, .1, 2.6, .05, .1, ESC, .3, 'fed')
        caixa(D, s, u0, u1, 2.05, 2.11, .05, .1, ESC, .3, 'fcb')
    J(D, s, 8.3, .9, 1.7, 1.6, 'vidro', ESC); _placa(m, *r.p(3.9, 2.8, .1), r.n, 5.6, .56, 'RITUAL IMAGINÁRIO', (.03, .03, .03), (.90, .88, .82))
    J(D, r, 6., 5.0, 1.5, 1.1, 'vidro', PESS_L); J(D, r, 8.7, 5.0, 1.5, 1.1, 'persiana', PESS_L)
    for u0, u1 in ((.8, 5.1), (10.8, LF - .8)): caixa(D, c, u0, u1, 4.75 - 0, 6.35, 0, .02, MOSAICO, .1, 'f')
    J(D, c, 1.9, 4.85, 1.8, 1.35, 'vidro', ESC); J(D, c, 11.5, 4.85, 1.5, 1.35, 'persiana', ESC)
    for a, b, f in ((0, 1, -r.t), (2, 3, r.t)):       # lados
        o = lado(r.p(.8 if a == 0 else LF - .8, 0, -6.2)[::2], r.p(.8 if a == 0 else LF - .8, 0, -FUNDO)[::2], y, f); [J(D, o, u, 4.6, 1.3, 1.2, 'persiana', PESS_L) for u in (1., 4.8)]
    k = r.p(9.4, 0, -4.4); tubo(D, k[0], k[2], y + 11, y + 13, .025, INOX, .5, 5); a = Ref((k[0] - .7, k[2]), (k[0] + .7, k[2]), y + 12.8); caixa(D, a, 0, 1.4, 0, .03, -.02, .02, INOX, .5); [caixa(D, a, u, u + .02, -.01, .02, -.35, .35, INOX, .5) for u in np.arange(.05, 1.4, .22)]
    k = r.p(6.6, 0, -5); a = Ref((k[0] - .35, k[2]), (k[0] + .35, k[2]), y + 11); caixa(D, a, 0, .7, 0, .9, -.35, .35, (.10, .09, .08), 0)

def _globos(D, x, z, y):
    tubo(D, x, z, y - .2, y + 3., .05, ESC, .3, 7); r = Ref((x - .45, z), (x + .45, z), y + 2.75); caixa(D, r, 0, .9, 0, .05, -.025, .025, ESC, .3)
    for q, h in ((x - .45, 2.95), (x + .45, 2.95), (x, 3.15)):
        for k in range(3): v = .17 * math.cos((k - 1) * .75); tubo(D, q, z, y + h - .15 + k * .1, y + h - .05 + k * .1, v, (.80, .80, .76), .4, 9)
def _mesa(D, x, z, y, a, sombra):
    t = np.array([math.cos(a), math.sin(a)]); tubo(D, x, z, y, y + .72, .03, INOX, .6, 6); tubo(D, x, z, y + .72, y + .75, .38, (.62, .63, .64), .6, 12)
    for k in range(4):
        d = np.array([math.cos(a + k * math.pi / 2), math.sin(a + k * math.pi / 2)]); p = np.array([x, z]) + d * .75; l = np.array([-d[1], d[0]]); r = Ref(p - l * .22, p + l * .22, y); s = 1 if r.n @ d > 0 else -1; caixa(D, r, 0, .44, .42, .46, -.21, .21, (.62, .63, .64), .5); caixa(D, r, 0, .44, .46, .84, *sorted((s * .18, s * .21)), (.62, .63, .64), .5)
        for u in (0, .41): [caixa(D, r, u, u + .03, 0, .42, o, o + .03, INOX, .6, 'fted') for o in (-.2, .17)]
    if sombra:
        tubo(D, x, z, y + .75, y + 2.5, .03, (.55, .55, .53), .2, 6); c = [np.array([x, z]) + (t * i + np.array([-t[1], t[0]]) * j) * 1.45 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for p, q in zip(c, c[1:] + c[:1]):
            for n in (1, -1): face(D, [(p[0], y + 2.2, p[1]), (q[0], y + 2.2, q[1]), (x, y + 2.7, z), (x, y + 2.7, z)], (0, n, 0), (.80, .80, .78, 0))
def _cerca(m, L, fora):
    """Murete baixo com grade de ferro por cima."""
    for a, b in zip(L[:-1], L[1:]):
        m.wall_line(np.array([a, b]), .38, 'muro_reboco', (.46, .48, .50), .24); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; ya, yb = _alt(m, a), _alt(m, b); Q = math.dist(a, b); n = max(1, round(Q / 2.4))
        for k in range(n):
            p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; r = Ref(p, q, (ya + (yb - ya) * (k + .5) / n)); caixa(D, r, 0, r.L, 1.28, 1.33, -.02, .02, (.05, .06, .07), .3); caixa(D, r, 0, r.L, .5, .54, -.02, .02, (.05, .06, .07), .3); caixa(D, r, 0, .06, .3, 1.42, -.03, .03, (.05, .06, .07), .3, 'fted')
            for u in np.arange(.15, r.L, .15): caixa(D, r, u - .01, u + .01, .38, 1.3, -.01, .01, (.05, .06, .07), .3, 'fted')
def _palma(m, p, h, s):
    D = m.chunks[m.cid(*p)]['detalhe']; y = _alt(m, p); tubo(D, *p, y - .2, y + h, .17, (.16, .11, .07), 0, 8); [tubo(D, *p, y + v, y + v + .12, .2, (.20, .14, .09), 0, 8) for v in np.arange(.3, h, .4)]
    for a, k in ((0, 1.), (.17, .8)): m.locais.cica(D, *p, y + h - .35 * s + a, s * k)

def exteriores(m):
    if not dentro(m, PATIO): return
    pedra = lambda v: np.c_[np.full(len(v), .16), np.zeros((len(v), 2)), np.ones(len(v))]; prim = shapely.union_all([r.g.buffer(r.w / 2 + .05) for r in m.roads if r.cls != 'service' and r.g.distance(Point(ENCONTRO)) < 200])
    # ---- cafe
    m.drape(FRENTE.difference(prim).difference(TERRACO), 'passeio', .05, attr=pedra); D = m.chunks[m.cid(*RF.a)]['detalhe']; y = _alt(m, X((-1311, 2921))[0]) + .15; m.OCUPADO.append(ENVOLVE)
    r = Ref(RF.a, RF.a + RF.t * LF, y); c = aro(TERRACO); m.wall_ring(m.chunks[m.cid(*RF.a)], 'muro_reboco', c, y - .8, y, (.62, .60, .56), .1, y - .8); _tampa(m, D, c, y, (.36, .32, .26))
    for u, o, a, s in ((1.4, 1.2, .3, 1), (3.9, 2.4, .8, 0), (5.6, 1., .1, 1), (8.6, 1.6, .5, 0)): p = r.p(u, 0, o); _mesa(D, p[0], p[2], y, a, s)
    for u0, u1 in ((-1.9, -.4), (LF + .4, LF + 1.9)):       # canteiros com plantas
        caixa(D, r, u0, u1, -.6, .42, -1.5, 3.4, PESS_L, 0, 'fted'); caixa(D, r, u0 + .12, u1 - .12, .3, .36, -1.4, 3.3, (.10, .07, .04), 0, 'c')
        for o, s in ((-.6, 1.), (1., 1.25), (2.6, .9)): p = r.p((u0 + u1) / 2, 0, o); m.locais.cica(D, p[0], p[2], y + .3, s)
    for u in (-1.1, LF + 1.1): p = r.p(u, 0, .2); _globos(D, p[0], p[2], y + .3)
    a, b = X((-1312.6, 2931.2), (-1306.2, 2933.6)); q = lado(a, b, y - .15, RF.t)       # contentores encostados ao muro do vizinho
    for k, t in enumerate(((.05, .10, .06), (.03, .07, .20), (.40, .28, .03), (.07, .07, .075))): caixa(D, q, .3 + k * .8, .95 + k * .8, .08, 1., .35, 1., (.07, .075, .08), .2); caixa(D, q, .27 + k * .8, .98 + k * .8, 1., 1.08, .3, 1.05, t, .2)
    # ---- hollywood
    m.drape(ENTRADA.difference(prim), 'passeio', .05, attr=pedra); m.OCUPADO += [CANT_N, CANT_S, ENTRADA]
    _cerca(m, GRADE_N, 1); _cerca(m, GRADE_S, 1); a, b = X((-1278.8, 2834.6), (-1303.7, 2836.8)); m.wall_line(np.array([a, b]), 1.3, 'muro_reboco', (.80, .79, .76), .2)
    G = [GRADE_N[0], GRADE_S[0]]; D = m.chunks[m.cid(*G[0])]['detalhe']; FE = (.05, .06, .07)
    for k, g in enumerate(G):       # pilares e portao de correr em duas folhas, aberto para dentro
        yg = _alt(m, g); r = Ref(g - [.3, 0], g + [.3, 0], yg); caixa(D, r, 0, .6, -.5, 1.45, -.3, .3, (.10, .12, .14), .1); d = np.array([-1., .06 if k else -.06]); f = Ref(g + d * .4, g + d * 4.1, yg)
        for v in (.12, .75, 1.35): caixa(D, f, 0, f.L, v, v + .05, -.025, .025, FE, .3)
        for u in np.arange(0, f.L, .14): caixa(D, f, u, u + .022, .12, 1.38, -.011, .011, FE, .3, 'fted')
    for L, n, s in ((GRADE_N, 9, 1.1), (GRADE_S, 9, 1.1)):       # mastros sem bandeira, por dentro da grade
        l = LineString(L[1:]); cx = (CANT_N if L is GRADE_N else CANT_S).centroid
        for k in range(n): q = np.array(l.interpolate(.6 + (l.length - 1.2) * k / (n - 1)).coords[0]); q = q + np.array([-1., 0]) * s; yq = _alt(m, q); E = m.chunks[m.cid(*q)]['detalhe']; tubo(E, *q, yq - .2, yq + 9.5, .055, (.30, .32, .33), .4, 7); tubo(E, *q, yq + 9.5, yq + 9.62, .09, (.30, .32, .33), .4, 7)
    for p in X((-1287, 2808.6), (-1287, 2820.2)):       # candeeiros de dois bracos
        yq = _alt(m, p); tubo(D, *p, yq - .2, yq + 7.6, .08, (.30, .32, .33), .4, 8); r = Ref(p - [0, 2.1], p + [0, 2.1], yq + 7.6); caixa(D, r, 0, r.L, 0, .08, -.04, .04, (.30, .32, .33), .4); [caixa(D, r, u, u + .75, -.1, .08, -.14, .14, (.45, .46, .46), .4) for u in (0, r.L - .75)]
    for x, z, h, s in ((-1289.5, 2807.3, 2.3, 1.5), (-1289, 2822.3, 3.4, 1.7), (-1294, 2806, 1.2, 1.3), (-1284.5, 2824, 1., 1.2), (-1292, 2826, 1.6, 1.4), (-1286, 2801, 1.4, 1.3)): _palma(m, X((x, z))[0], h, s)
    for x, z, k in CARROS: p = X((x, z))[0]; m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_alt(m, p) + .03, 2), z=round(float(p[1]), 2), r=round(math.pi * k + .04 * math.sin(x), 3), mod=int(abs(x * 7)) % 4))
