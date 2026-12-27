"""Campos de jogos, cemiterios, parque infantil e igreja de Vila Maior, para build_map.py.
Real: posicao, tamanho, cor do piso e linhas do Campo do Padrao, muros do cemiterio (ortofotos 2021 da DGT e OpenStreetMap). Estimado: alturas, balizas, holofotes e a posicao de cada campa."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, GRANITO, BRANCO, INOX, sitio

RELVADO, LINHA = (.17, .30, .20), (.90, .92, .90)
# ---- Vila Maior, lido na ortofoto (m do mapa)
PADRAO = sitio((126.3, -242.5), (208.8, -186.6), (172.5, -133.1), (90., -189.6))                                           # linhas do Campo do Padrao
TAPETE = Polygon(sitio((125.6, -246.5), (142, -243), (170, -224.5), (196.5, -205.5), (214.4, -187.9), (173.1, -129.8), (85.9, -189.1)))
CEMITERIO = Polygon(sitio((-37.9, 26.9), (-31.7, 23.9), (21.7, 39.2), (17.5, 75.6), (-21.7, 61.6), (-53.2, 48.6), (-43.2, 43.2)))
BORRACHA = Polygon(sitio((96.5, -122), (99, -125.5), (103.5, -126), (106, -122.5), (106.2, -113), (104, -110), (97.5, -109.5), (95.5, -112)))
JARDIM = Polygon(sitio((170, -95), (174, -96.5), (183.5, -89.5), (179, -71.5), (166.8, -69.5), (167.5, -84)))      # recreio do jardim de infancia
CAMPINHO = Polygon(sitio((160.6, -46), (176, -45), (175, -37.5), (159.8, -39.5)))
ADRO_IGREJA = sitio((-74., 24.))[0]

def ativo(m): return bool(m.CFG.get('locais_a_mao'))
def _loc(G, g, r=14):
    """So a parte de G (rede de estradas, casas) que esta perto de g: trabalhar com o mapa todo seria muito lento."""
    a, b, c, d = g.bounds; q = shapely.clip_by_rect(G, a - r, b - r, c + r, d + r); return q if q.is_valid else shapely.make_valid(q)
def _desporto(m):
    """O modulo da zona desportiva nova, quando o mapa a inclui."""
    d = m.locais.centro.bairros.desporto; return d if d.feito(m) else None
def campos(m):
    """Campos da fonte de dados, menos os que estao feitos a mao."""
    return [g for g, p in m.luse if p.get('class') == 'pitch' and g.geom_type == 'Polygon' and 150 < g.area < 12000 and m.AREA.buffer(-8).contains(g) and not (ativo(m) and (g.intersects(TAPETE) or _desporto(m) and g.intersects(_desporto(m).RINGUE)))]
def limpo(): return shapely.union_all([TAPETE.buffer(.7), CEMITERIO.buffer(.7), BORRACHA])
def relevo(m):
    """Os campos sao planos: assenta o terreno num plano, com taludes suaves e sem mexer nas estradas."""
    for g in [q for q in campos(m) if q.area > 400] + ([TAPETE] if ativo(m) else []):
        x0, z0, x1, z1 = g.buffer(14).bounds; s = np.s_[int((z0 + m.HALF) // m.G):int((z1 + m.HALF) // m.G) + 2, int((x0 + m.HALF) // m.G):int((x1 + m.HALF) // m.G) + 2]; X, Z, H = m.X[s], m.Z[s], m.H[s]
        d = shapely.distance(g, shapely.points(X, Z)); i = d < .5
        if i.sum() < 20: continue
        A = np.c_[X[i], Z[i], np.ones(i.sum())]; k, *_ = np.linalg.lstsq(A - [*A.mean(0)[:2], 0], H[i], rcond=None); k[:2] *= min(1, .012 / (np.hypot(*k[:2]) + 1e-9)); plano = (X - A[:, 0].mean()) * k[0] + (Z - A[:, 1].mean()) * k[1] + k[2]
        e = shapely.distance(_loc(m.RALL, g, 40), shapely.points(X, Z)); e = np.where(np.isfinite(e), e, 99.); w = np.clip(1 - (d - 2) / 11, 0, 1) * np.clip((e - 1.5) / 6, 0, 1); H += (plano - H) * w * w * (3 - 2 * w)

def _cor(c): return lambda v: (*c, 0)
def _pinta(m, g, cor, dy):
    for q in m.polys(g): m.drape(q, 'detalhe', dy, attr=_cor(cor))
def _y(m, p): return float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
def _baliza(m, c, d, larg, alt):
    """Baliza no ponto c, aberta para o lado d."""
    t = np.array([-d[1], d[0]]); D = m.chunks[m.cid(*c)]; y = _y(m, c); a, b = c - t * larg / 2, c + t * larg / 2; B = D['detalhe']
    for q in (a, b): tubo(B, *q, y, y + alt, .06, LINHA, .2)
    r = Ref(a, b, y); caixa(B, r, 0, r.L, alt - .06, alt + .06, -.06, .06, LINHA, .2, 'ftcb'); f = -d * 1.6; k = (.8, .8, .8, 1)
    P = lambda q, h, o: (q[0] + f[0] * o, y + h, q[1] + f[1] * o); uv = lambda w, h: ((0, 0), (w * 1.2, 0), (w * 1.2, 1), (0, 1))
    for s in (1, -1): face(D['gradil'], (P(a, 0, 1), P(b, 0, 1), P(b, alt, .45), P(a, alt, .45)), (d[0] * s, 0, d[1] * s), k, uv(larg, alt))
def _campo(m, c, cor_linha=LINHA, w=.12, balizas=True):
    """Marcacoes de futebol no retangulo c (4 cantos; o lado comprido e c0-c1)."""
    c = np.asarray(c, float); L, W = math.dist(c[0], c[1]), math.dist(c[1], c[2]); u, v = (c[1] - c[0]) / L, (c[3] - c[0]) / W; P = lambda s, t: c[0] + u * s + v * t; f = min(1, W / 64); g = [LineString([*c, c[0]]), LineString([P(L / 2, 0), P(L / 2, W)]), Point(P(L / 2, W / 2)).buffer(9.15 * f, quad_segs=10).exterior]
    if L > 45:
        for lado in (0, 1):
            X = lambda s: s if lado == 0 else L - s
            for a, b in ((16.5 * f, 40.3 * f), (5.5 * f, 18.3 * f)): g.append(LineString([P(X(0), W / 2 - b / 2), P(X(a), W / 2 - b / 2), P(X(a), W / 2 + b / 2), P(X(0), W / 2 + b / 2)]))
            arco = Point(P(X(11 * f), W / 2)).buffer(9.15 * f, quad_segs=10).exterior; g.append(arco.difference(Polygon([P(X(-9), -9), P(X(16.5 * f), -9), P(X(16.5 * f), W + 9), P(X(-9), W + 9)])))
    _pinta(m, shapely.union_all([q.buffer(w / 2, cap_style=2) for q in g]), cor_linha, .055)
    if balizas:
        for s, d in ((0, u), (L, -u)): _baliza(m, P(s, W / 2), d, 7.32 if L > 80 else 3.2, 2.44 if L > 80 else 2.05)
def _holofote(m, p, alvo, h=15):
    B = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); tubo(B, *p, y, y + h, .16, INOX, .6, 8); d = np.asarray(alvo) - p; d = d / np.linalg.norm(d); t = np.array([-d[1], d[0]]); r = Ref(p - t * 1.3, p + t * 1.3, y + h)
    caixa(B, r, 0, r.L, -.05, .05, -.05, .05, INOX, .6, 'ftcb'); s = 1 if r.n @ d > 0 else -1
    for k in (0, .9, 1.8): caixa(B, r, k, k + .75, .05, .6, *sorted((s * .02, s * .3)), (.75, .76, .74), .9, 'ftcbed')
def _campa(D, r, L, k, rng):
    """Campa de pedra: moldura, tampo e cabeceira com cruz."""
    cor = ((.88, .87, .84), (.80, .79, .77), (.21, .21, .23), (.36, .36, .38), (.62, .59, .55))[k]; b = .45 if k in (2, 3) else .12; h = rng.uniform(.32, .55); caixa(D, r, 0, .95, -.3, h, 0, L, cor, b, 'ftced')
    a = rng.uniform(.55, 1.05); caixa(D, r, .1, .85, h, h + a, .06, .18, cor, b, 'ftced')
    if rng.random() < .55: caixa(D, r, .44, .51, h + a, h + a + .5, .09, .15, cor, b, 'ftced'); caixa(D, r, .31, .64, h + a + .27, h + a + .34, .09, .15, cor, b, 'ftcbed')
    if rng.random() < .5: q = r.p(.47, h, L * .5); c = ((.75, .12, .16), (.86, .80, .30), (.80, .45, .66), (.92, .92, .90))[rng.integers(4)]; tubo(D, q[0], q[2], q[1], q[1] + .16, .1, (.5, .4, .34), 0); tubo(D, q[0], q[2], q[1] + .16, q[1] + .36, .17, c, 0, 5)
def _cemiterio(m, g):
    rng = np.random.default_rng(int(abs(g.centroid.x * 7 + g.centroid.y))); c = np.array(shapely.geometry.polygon.orient(g.minimum_rotated_rectangle, -1).exterior.coords)[:-1]
    if math.dist(c[0], c[1]) < math.dist(c[1], c[2]): c = np.roll(c, -1, 0)
    L, W = math.dist(c[0], c[1]), math.dist(c[1], c[2]); u, v = (c[1] - c[0]) / L, (c[3] - c[0]) / W; dentro = g.buffer(-1.3); shapely.prepare(dentro); ch = m.chunks; n = 0
    piso = g.buffer(-.1).difference(_loc(m.BU, g)).difference(_loc(m.RALL, g).buffer(.1))
    for q in m.polys(piso): m.drape(q, 'passeio', .05, attr=lambda v: np.c_[np.full(len(v), .84), np.zeros((len(v), 2)), np.ones(len(v))])
    casas = _loc(m.BU, g)
    for i, s in enumerate(np.arange(2., L - 2.5, 3.35)):       # filas de campas viradas umas para as outras, com corredores
        for t in np.arange(1.6, W - 1.6, 1.22):
            if abs(t - W * .5) < 1.5 or abs(s + 1 - L * .5) < 1.7 or rng.random() < .07: continue
            a = c[0] + u * s + v * t; b = a + v * .95; e = u * 2.05; q = Polygon([a, b, b + e, a + e])
            if not dentro.contains(q) or casas.distance(q) < .8: continue
            r = Ref(a, b, _y(m, (a + b) / 2 + e / 2)); r = r if r.n @ u > 0 else Ref(b, a, r.y); _campa(ch[m.cid(*a)]['detalhe'], r, 2.05, rng.choice(5, p=(.36, .2, .14, .16, .14)), rng); n += 1
    m.OCUPADO.append(g); return n
def _muro_cemiterio(m, g):
    """Muro branco com uma entrada no ponto mais perto da rua."""
    ext = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords); borda = LineString(ext).difference(_loc(m.BU, g).buffer(.4)).difference(_loc(m.RALL, g).buffer(.6)); d = m.edge_f; pt = min((borda.interpolate(s) for s in np.arange(3, borda.length - 3, 1.5)), key=lambda q: d.distance(q)); borda = borda.difference(pt.buffer(1.7))
    for l in m.lines(borda):
        if l.length > 1.5: m.wall_line(np.array(l.coords), 1.9, 'muro_reboco', (.93, .93, .91), .24); m.WV.append(l)
def _parque(m):
    """Parque infantil do Parque de Lazer: baloico e escorrega sobre piso de borracha."""
    _pinta(m, BORRACHA, (.20, .20, .22), .05); D = m.chunks[m.cid(*sitio((101, -118))[0])]['detalhe']; VM, AM, AZ = (.78, .16, .12), (.93, .74, .12), (.12, .36, .68)
    a, b = sitio((98.5, -122.5), (102.6, -122.5)); y = _y(m, (a + b) / 2); r = Ref(a, b, y); caixa(D, r, -.1, r.L + .1, 2.2, 2.3, -.05, .05, VM, .2, 'ftcbed')
    for u in (0, r.L):
        for o in (-.9, .9): P = [r.p(u - .05, 0, o - .05), r.p(u + .05, 0, o + .05), r.p(u + .05, 2.25, .05), r.p(u - .05, 2.25, -.05)]; [face(D, P, r.d3(s, 0, 0), (*VM, .2)) for s in (1, -1)]; P = [r.p(u, 0, o - .06), r.p(u, 0, o + .06), r.p(u, 2.25, .06), r.p(u, 2.25, -.06)]; [face(D, P, r.d3(s, 0, 0), (*VM, .2)) for s in (1, -1)]
    for u in (1.1, 2.7): caixa(D, r, u, u + .5, .5, .54, -.1, .1, (.1, .1, .1), 0); [caixa(D, r, w, w + .02, .54, 2.2, -.01, .01, INOX, .6, 'fted') for w in (u, u + .48)]
    q = Ref(*sitio((99.5, -114), (101, -114)), _y(m, sitio((100, -114))[0]))
    for u in (0, 1.4):
        for o in (0, 1.2): caixa(D, q, u, u + .1, 0, 2.6, o, o + .1, AZ, .1, 'fted')
    caixa(D, q, 0, 1.5, 1.4, 1.5, 0, 1.3, AM, .1); caixa(D, q, -.15, 1.65, 2.6, 2.72, -.15, 1.45, VM, .1); s = q.n; P = lambda u, h, o: q.p(u, h, o)
    for z in (1, -1): face(D, (P(.45, 1.45, 1.3), P(1.05, 1.45, 1.3), P(1.05, .2, 3.9), P(.45, .2, 3.9)), (s[0] * .4 * z, .9 * z, s[1] * .4 * z), (*AM, .3))
    for k in range(5): caixa(D, q, .4, 1.1, .25 * k + .2, .25 * k + .26, -.35 + .06 * k, -.28 + .06 * k, VM, .1)
    for x, z in sitio((92.5, -118), (109, -121), (112, -104)):      # bancos de jardim
        e = Ref((x, z), (x + .9, z - 1.4), _y(m, (x, z))); caixa(D, e, 0, 1.65, .42, .48, 0, .42, (.42, .27, .15), .1); caixa(D, e, 0, 1.65, .55, .9, -.05, 0, (.42, .27, .15), .1); [caixa(D, e, u, u + .07, 0, .42, .02, .38, (.2, .2, .2), .2, 'fted') for u in (.1, 1.48)]
def _igreja(m):
    """Portal, janelao e relogio na frente virada ao adro, e cruz no alto."""
    c = [(g, p) for g, p in m.bld if 'Igreja' in m.name(p) and g.distance(Point(ADRO_IGREJA)) < 25]
    if not c: return
    g = shapely.geometry.polygon.orient(c[0][0], -1); R = np.array(g.exterior.coords); lados = [(a, b) for a, b in zip(R[:-1], R[1:]) if math.dist(a, b) > 4.5]; h = lambda s: Ref(*s, 0); v = ADRO_IGREJA - np.array(g.centroid.coords[0]); v = v / np.linalg.norm(v)
    a, b = max(lados, key=lambda s: h(s).n @ v * 10 + min(h(s).L, 9) - Point((s[0] + s[1]) / 2).distance(Point(ADRO_IGREJA)) * .3); f = Ref(a, b, 0); f.y = _y(m, (a + b) / 2 + f.n) + .05; D = m.chunks[m.cid(*a)]['detalhe']; M = f.L / 2
    caixa(D, f, M - 1.9, M + 1.9, 0, .16, 0, 1.5, GRANITO, 0); caixa(D, f, M - 1.35, M + 1.35, 0, 3.5, 0, .14, GRANITO, 0, 'fced'); caixa(D, f, M - 1.6, M + 1.6, 3.5, 3.75, 0, .3, GRANITO, 0); caixa(D, f, M - 1.05, M + 1.05, .16, 3.2, .14, .17, (.30, .17, .09), .15, 'f'); caixa(D, f, M - .02, M + .02, .16, 3.2, .17, .19, (.12, .07, .04), 0, 'fed')
    caixa(D, f, M - .85, M + .85, 4.5, 6.4, 0, .1, GRANITO, 0, 'fcbed'); caixa(D, f, M - .65, M + .65, 4.7, 6.2, .1, .12, (.16, .20, .26), .9, 'f'); [caixa(D, f, M + k - .025, M + k + .025, 4.7, 6.2, .12, .15, BRANCO, 0, 'fed') for k in (-.22, .22)]
PORTAGENS = sitio((-1332., -2348.), (1423., 2165.))      # Sandim (A41) e Giao (A32): sitio e tamanho da cobertura vistos na ortofoto
def _portagem(m, x, z):
    """Cobertura da praca de portagem. Sem cancelas nem cabinas na faixa: no jogo passa-se sem parar."""
    q = m.snap(Point(x, z), 60)
    if not q: return 0
    r, s = q[1], q[2]; t = m.tang(r, s); n = np.array([-t[1], t[0]]); c = np.array([x, z]); D = m.chunks[m.cid(x, z)]['detalhe']; larg = 34.; f = Ref(c - n * larg / 2, c + n * larg / 2, 0); estr = [k for k in m.roads if k.g.distance(Point(x, z)) < 25]; y = max(float(np.interp(k.g.project(Point(x, z)), k.t, k.h)) for k in estr)
    f.y = y; caixa(D, f, 0, larg, 5.6, 6.5, -6.5, 6.5, (.86, .87, .88), .1, 'ftcbed'); caixa(D, f, -.03, larg + .03, 5.85, 6.2, -6.53, 6.53, (.10, .42, .28), .2, 'fted')
    for u in np.arange(.8, larg, 3.4):
        for o in (-5, 5):
            p = c - n * larg / 2 + n * u + t * o * (1 if f.n @ t > 0 else -1)
            if m.RALL.distance(Point(p)) < .5: continue
            if m.DECKS.distance(Point(p)) < 1: continue
            tubo(D, *p, _y(m, p) - .3, y + 5.6, .22, INOX, .5, 8)
    for u in np.arange(larg / 2 - 11, larg / 2 + 11.1, 3.7):      # sinal luminoso por cima de cada via
        for o, a in ((6.5, 6.75), (-6.75, -6.5)): caixa(D, f, u - .35, u + .35, 5.0, 5.6, o, a, (.06, .36, .14), .9, 'ftbed')
    return 1
def exteriores(m):
    """Depois dos muros automaticos: tudo o que se pousa no terreno."""
    perto = lambda g: m.detalhado(g.centroid.x, g.centroid.y); n = c_ = 0; cores = m.fidelidade.medidas(m, 'campos')
    for g in campos(m):
        r = shapely.geometry.polygon.orient(g.minimum_rotated_rectangle, -1); c = np.array(r.exterior.coords)[:-1]
        if math.dist(c[0], c[1]) < math.dist(c[1], c[2]): c = np.roll(c, -1, 0)
        L, W = math.dist(c[0], c[1]), math.dist(c[1], c[2]); s = g.difference(_loc(m.BU, g).buffer(.3)).difference(_loc(m.RALL, g).buffer(.5)); m.OCUPADO.append(g)
        f = cores.get('%.0f|%.0f' % (g.centroid.x, g.centroid.y), (0, 9, 0))
        if g.area / r.area < .8 or not 1.2 < L / W < 2.6 or f[1] < f[0] + 4: continue       # so os relvados e sinteticos; os de terra ficam com o chao medido
        pequeno = L < 50; _pinta(m, s, (.22, .36, .28) if pequeno else RELVADO, .04); k = 1.2 if pequeno else 3.; u, v = (c[1] - c[0]) / L, (c[2] - c[1]) / W; _campo(m, [c[0] + (u + v) * k, c[1] + (v - u) * k, c[2] - (u + v) * k, c[3] + (u - v) * k], balizas=perto(g)); n += 1
    if ativo(m) and m.AREA.contains(TAPETE):
        _pinta(m, TAPETE, RELVADO, .04); _campo(m, PADRAO); m.OCUPADO.append(TAPETE); c = PADRAO; u = (c[1] - c[0]) / math.dist(c[0], c[1]); v = (c[3] - c[0]) / math.dist(c[0], c[3])
        for s in (.22, .78):       # balizas de futebol de sete, arrumadas nas laterais como na fotografia
            for q, d in ((c[0] + (c[1] - c[0]) * s - v * .3, v), (c[3] + (c[2] - c[3]) * s + v * .3, -v)): _baliza(m, q, d, 6., 2.)
        for s in (.07, .87):
            for q in (c[0] + (c[1] - c[0]) * s - v * 2.6, c[3] + (c[2] - c[3]) * s + v * 2.2): _holofote(m, q, c.mean(0))
        t = np.array(TAPETE.exterior.coords); ANT = [LineString([t[5], t[6]]), LineString([t[6], t[0]]), LineString([t[4], t[5]])]
        for l in ANT:
            l = l.difference(_loc(m.BU, l).buffer(.5)).difference(_loc(m.RALL, l).buffer(1))
            for l in m.lines(l): m.wall_line(np.array(l.coords), .95, 'muro_reboco', (.93, .93, .91), .15)
        _desporto(m) or _parque(m); _igreja(m)
        _muro_cemiterio(m, CEMITERIO); c_ += _cemiterio(m, CEMITERIO); m.OCUPADO.append(BORRACHA)
    for g, p in m.luse:
        if p.get('class') == 'cemetery' and g.geom_type == 'Polygon' and 300 < g.area < 9000 and m.AREA.buffer(-8).contains(g) and not (ativo(m) and g.intersects(CEMITERIO)) and perto(g) and _loc(m.RALL, g).intersection(g).area < 5: c_ += _cemiterio(m, g)
    m.STATS['portagens'] = sum(_portagem(m, *q) for q in PORTAGENS if ativo(m) and m.AREA.contains(Point(q)))
    m.STATS['campos_de_jogos'] = n + ativo(m); m.STATS['campas_estimadas'] = c_
