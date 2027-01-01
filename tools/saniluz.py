"""Saniluz, Rua Principal de Canedo (284). Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno do pavilhao e a rua. Visto no local: moldura cinzenta a volta da fachada recolhida em bordeaux, montra de dois pisos com a faixa vermelha dos produtos, letreiro escuro com o corte vermelho,
muro branco baixo com reguas cinzentas, estacionamento, oliveira e cordilinas. Aproximado: alturas, numero de lugares e paineis solares."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, _tampa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, _cor, VIDRO

A, B_, C_, D_ = X((-454.8, 462.2), (-479.6, 467.1), (-473.8, 496.5), (-449., 491.6))      # visto da rua: canto da esquerda, da direita e os dois de tras
LOJA = Polygon([A, B_, C_, D_]); NOMES = ('saniluz',); ALTO = 7.7
CINZA, BORD, ESC, VERM, BRANCO, FERRO = (.50, .51, .53), (.20, .045, .06), (.075, .085, .10), (.74, .05, .06), (.90, .90, .89), (.33, .34, .36)
GEO = {}

def feito(m): return dentro(m, LOJA.buffer(30))
def _rua(m): return next((r for r in m.roads if r.name == 'Rua Principal' and r.cls == 'primary' and r.g.distance(Point(X((-468, 440))[0])) < 6), None)
def _lote(m):
    """Linha do muro, a 5,1 m do eixo da rua, da ponta de nascente (entrada dos carros) a de poente, e o terreiro ate a fachada."""
    if 'muro' in GEO and GEO['de'] is m.roads: return GEO
    g = shapely.line_merge(shapely.union_all([r.g for r in m.roads if r.name == 'Rua Principal' and r.cls == 'primary' and r.g.distance(Point(X((-468, 440))[0])) < 30])); g = min(getattr(g, 'geoms', [g]), key=lambda l: l.distance(Point(X((-468, 440))[0]))); w = _rua(m).w / 2
    s0, s1 = g.project(Point(A + (A - D_) * .6)), g.project(Point(B_ + (B_ - C_) * .5)); sul = np.array([.19, .98]); P = []
    for s in np.linspace(s0, s1, 14): p = np.array(g.interpolate(s).coords[0]); q = np.array(g.interpolate(s + .5 * np.sign(s1 - s0)).coords[0]); t = (q - p) / math.dist(p, q); n = np.array([-t[1], t[0]]); n = n if n @ sul > 0 else -n; P.append(p + n * (w + 1.8))
    P = np.array(P); GEO.update(de=m.roads, muro=P, patio=Polygon([*P, B_ + (B_ - A) * .02, A + (A - B_) * .02]).buffer(0), berma=w); return GEO
def estradas(m, roads): GEO.clear()
def pavimento(m):
    if not feito(m) or _rua(m) is None: return
    G = _lote(m); e = LineString(G['muro'][:4]).buffer(2.6, cap_style=2).intersection(Polygon([*(G['muro'][:4] + (A - D_) / 30 * 2.4), *G['muro'][:4][::-1]]).buffer(.3)); m.RU[1] = shapely.union_all([m.RU[1], G['patio'].difference(LOJA), e])      # terreiro em asfalto e rampa de entrada
def relevo(m):
    if not feito(m): return
    G = _lote(m); i = shapely.contains_xy(shapely.union_all([LOJA, G['patio'].buffer(-1.5)]), m.X, m.Z)
    if i.any(): n = float(np.median(m.bil(m.H, *G['muro'].T))) - .05; m.H[i] += (n - m.H[i]) * .9
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, LOJA, ((LOJA, 'saniluz', (190, 190, 188)),))
def passeios(m):
    if not feito(m) or _rua(m) is None: return Polygon()
    G = _lote(m); P = G['muro']; n = (A - D_) / 30; return Polygon([*P, *(P + n * 1.9)[::-1]]).buffer(0)       # segue a frente da entrada dos carros, rebaixado (entradas.py)
def rebaixos(m):
    if not feito(m) or _rua(m) is None: return []
    P = _lote(m)['muro'][:5]; n = (A - D_) / 30; t = (P[1] - P[0]) / math.dist(P[0], P[1]); P = np.r_[[P[0] + t * .3], P[1:-1], [P[-1] - t * .5]]; return [Polygon([*(P - n * .05), *(P + n * 2.4)[::-1]]).buffer(0)]
def limpo(): return LOJA.buffer(25).intersection(Polygon([*X((-450, 438), (-488, 446), (-481, 500), (-446, 497))]))
def casa(m, g, qual):
    B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]; D = m.chunks[m.cid(*((A + B_) / 2))]['detalhe']; c = np.array(orient(LOJA, -1).exterior.coords)[:-1]; f = lado(A, B_, 0, A - D_); f.y = y = max(_y(m, f.a + f.t * u + f.n * 1.) for u in (1, 12, 24)) + .06; W = f.L; y0 = min(_y(m, p) for p in c) - 1.
    esq = f.t @ (B_ - A) > 0; U = (lambda a, w=0.: a) if esq else (lambda a, w=0.: W - a - w); b = lambda a, w: (U(a, w), U(a, w) + w)      # da esquerda para a direita, visto da rua
    pl = (.62, .63, .64); m.wall_ring(B, 'nave', c, y0, y + ALTO - .1, pl, .1, y); _tampa(m, B['cobertura'], c, y + ALTO - .5, (.78, .78, .77))
    for p, q in zip(c, np.roll(c, -1, 0)): caixa(D, Ref(p, q, y), 0, math.dist(p, q), ALTO - .25, ALTO, -.3, .06, CINZA, .2, 'ftcb')
    # moldura cinzenta saliente e fundo bordeaux em paineis
    caixa(D, f, *b(0, .65), -.6, ALTO, 0, .75, CINZA, .2, 'fcbed'); caixa(D, f, *b(W - .65, .65), -.6, ALTO, 0, .75, CINZA, .2, 'fcbed'); caixa(D, f, .65, W - .65, 6.15, ALTO, 0, .75, CINZA, .2, 'fcb'); caixa(D, f, .65, W - .65, 0, 6.15, 0, .04, BORD, .15, 'f')
    for v in (1.55, 3.1, 4.6): caixa(D, f, .65, W - .65, v, v + .025, .04, .05, (.10, .02, .03), 0, 'f')
    # montra de dois pisos: interior claro visto pelo vidro, caixilhos finos e a faixa vermelha dos produtos
    g0, gw = 2.7, W - 4.6; caixa(D, f, *b(g0, gw), .12, 5.45, .04, .07, (.22, .23, .24), .2, 'f'); caixa(D, f, *b(g0 + .05, gw - .1), .2, 2.55, .07, .08, (.12, .13, .14), .9, 'f'); caixa(D, f, *b(g0 + .05, gw - .1), 3.12, 5.38, .07, .08, (.20, .22, .24), .9, 'f'); rng = np.random.default_rng(284)
    n = 13
    for k in range(n):
        a = g0 + gw * k / n
        for v, h in ((.25, .55), (.85, .5), (3.2, .5)):
            if rng.random() < .75: x = rng.uniform(.15, .5); caixa(D, f, *b(a + x, rng.uniform(.5, .9)), v, v + h * rng.uniform(.5, 1.), .08, .083, [(.62, .60, .55), (.48, .30, .22), (.30, .40, .46), (.70, .70, .68), (.55, .12, .10)][rng.integers(5)], .5, 'f')
        caixa(D, f, *b(a + .15, gw / n - .35), 5.05, 5.12, .08, .084, (.95, .95, .90), .9, 'f')      # filas de luzes do teto
    for k in range(n + 1): caixa(D, f, *b(g0 + gw * k / n - .03, .06), .12, 5.45, .07, .13, FERRO, .2, 'fed')
    for v in (.12, 5.4, 3.02): caixa(D, f, *b(g0, gw), v, v + .07, .07, .13, FERRO, .2, 'fcb')
    caixa(D, f, *b(g0 - .15, gw + .3), 2.55, 3.05, .07, .17, VERM, .1, 'fcbed')
    for k, t in enumerate(('ILUMINAÇÃO', 'FERRAMENTAS', 'CERÂMICAS', 'SANITÁRIOS', 'CLIMATIZAÇÃO')): q = f.p(U(g0 + gw * (k + .5) / 5), 2.8, .11); _placa(m, *q, f.n, gw / 5 - .5, .34, t, VERM, (.96, .95, .94))
    a = g0 + gw * .66; caixa(D, f, *b(a, 2.2), .1, 2.45, .13, .17, FERRO, .2, 'fced'); [caixa(D, f, *b(a + .08 + 1.05 * i, .98), .14, 2.36, .17, .175, (.09, .10, .11), .9, 'f') for i in (0, 1)]      # porta de correr
    # letreiro: painel escuro com o canto cortado a vermelho; e o convite em letras vermelhas na moldura
    caixa(D, f, *b(.9, 9.6), 5.95, 7.55, .75, .83, ESC, .15, 'fcbed'); s = 1 if esq else -1; P_ = lambda a, v: f.p(U(a), v, .845); face(D, [P_(8.1, 5.95), P_(10.5, 5.95), P_(10.5, 7.55), P_(9.7, 7.55)], f.d3(0, 0, 1), (*VERM, .15))
    _placa(m, *f.p(U(5.2), 6.78, .78), f.n, 5.0, 1.15, 'saniluz', tuple(x * .5 for x in ESC), (.93, .93, .93)); k = np.arange(12) * math.pi / 6
    for i in range(12):
        if i in (1, 7): continue
        q = lambda r, t: f.p(U(1.75) + s * r * math.cos(t), 6.8 + r * math.sin(t), .85); face(D, [q(.42, k[i]), q(.42, k[i] + math.pi / 6), q(.25, k[i] + math.pi / 6), q(.25, k[i])], f.d3(0, 0, 1), (*VERM, .15))
    _placa(m, *f.p(U(W - 4.6), 6.72, .70), f.n, 7.2, .52, 'VISITE O NOSSO SHOWROOM', CINZA, VERM)
    # lado de nascente: faixa de janelas altas e porta de cargas; no telhado, paineis solares
    e = lado(A, D_, y, A - B_); [caixa(D, e, u, u + 2.4, 4.6, 5.5, .0, .05, (.12, .14, .16), .9, 'fcbed') for u in np.arange(4, e.L - 4, 3.)]; caixa(D, e, e.L - 8, e.L - 4, 0, 3.8, 0, .05, (.42, .43, .45), .2, 'fced'); w = lado(B_, C_, y, B_ - A); [caixa(D, w, u, u + 2.4, 4.6, 5.5, .0, .05, (.12, .14, .16), .9, 'fcbed') for u in np.arange(5, w.L - 4, 5.)]
    tx, tz = (B_ - A) / math.dist(A, B_), (D_ - A) / math.dist(A, D_); K = B['cobertura']
    for i in range(6):
        for j in range(3): o = A + tx * (2.5 + j * 7) + tz * (5 + i * 3.8); q = [(*(o + tx * u + tz * v), h) for u, v, h in ((0, 0, .35), (6, 0, .35), (6, 1.9, .95), (0, 1.9, .95))]; face(K, [(x, y + ALTO - .5 + h, z) for x, z, h in q], (-tz[0] * .3, 1, -tz[1] * .3), (.05, .07, .13, .5))
def exteriores(m, CHAO=None):
    if not feito(m) or _rua(m) is None: return
    import marzido, locais
    G = _lote(m); P = G['muro']; rng = np.random.default_rng(7); n = (A - D_) / 30.; i0 = 4      # os primeiros 4 pontos sao a entrada dos carros
    def reguas(p, q, h0, Y):
        D = m.chunks[m.cid(*((p + q) / 2))]['detalhe']; r = Ref(p, q, 0); ya, yb = Y(p) + h0, Y(q) + h0; murete(m, p, q, min(_y(m, p), _y(m, q)) - .6, ya, yb, BRANCO, .2)
        for v in (.16, .42, .68, .94):
            for s in (1, -1): a, b = r.p(0, ya + v, .03 * s), r.p(r.L, yb + v, .03 * s); face(D, [a, b, (b[0], b[1] + .11, b[2]), (a[0], a[1] + .11, a[2])], r.d3(0, 0, s), (*FERRO, .2))
        caixa(D, Ref(p, p + r.t * .07, ya - .1), 0, .07, 0, 1.25, -.04, .04, FERRO, .2, 'ftced')
    Y = m.muros.rua(m, P[i0:]); [reguas(P[k], P[k + 1], .55, Y) for k in range(i0, len(P) - 1)]
    a, b = P[-1], B_ + (B_ - A) / 25 * .6 + n * 1.; c = np.array(LineString([a, b]).segmentize(3.5).coords); Y = m.muros.rua(m, c); [reguas(p, q, .45, Y) for p, q in zip(c[:-1], c[1:])]
    for p in (P[i0], P[0]): y = _y(m, p); r = Ref(p - [.18, 0], p + [.18, 0], y); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, .36, -.5, 1.7, -.18, .18, BRANCO, 1, 'ftced')
    # lugares marcados junto a montra e do lado da rua, com alguns carros
    tx = (B_ - A) / math.dist(A, B_); o = A + n * 1.4
    m.drape(Polygon([A, B_, B_ + n * 1.3, A + n * 1.3]), 'detalhe', .10, attr=_cor((.56, .55, .53)))
    for k in range(9): q = o + tx * (1.4 + k * 2.75); [m.drape(h, 'marcas', .045) for h in m.polys(LineString([q, q + n * 4.9]).buffer(.055, cap_style=2).intersection(G['patio']))]
    for k in (0, 2, 3, 5, 7): q = o + tx * (2.78 + k * 2.75) + n * 2.6; m.props.append(dict(t='carro', x=round(float(q[0]), 2), y=round(_y(m, q) + .05, 2), z=round(float(q[1]), 2), r=round(math.atan2(-n[0], -n[1]) + rng.uniform(-.04, .04), 3), mod=int(rng.integers(4))))
    can = Polygon([P[i0], P[-1], P[-1] - n * 1.5, P[i0] - n * 1.5]).buffer(0).intersection(G['patio']); m.drape(can, 'detalhe', .06, attr=_cor((.25, .36, .15)))      # canteiro por dentro do muro
    for k in (5, 9, 12): q = P[k] - n * .8; marzido._iuca(m.chunks[m.cid(*q)]['detalhe'], q, _y(m, q), rng.uniform(1.1, 1.8), rng)
    import entradas; entradas.guia(m, LineString(P).buffer(6)); m.OCUPADO.append(G['patio'])
def relvados(m): return []
def arvores(m):
    if not feito(m) or _rua(m) is None: return []
    G = _lote(m); n = (A - D_) / 30.; return [(*(G['muro'][7] - n * 1.0), 3, .42)]
