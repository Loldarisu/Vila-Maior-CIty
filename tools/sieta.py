"""As duas lojas Sieta, em Canedo. Chamado por bairros.py.
Mercado (Rua Principal, esquina com a Rua de Sao Pedro, em frente a Saniluz) e frutaria (Rua Principal, perto do 940).
Real, medido nas Ortofotos 2021 da DGT: contorno das casas. Visto no local: varanda corrida, duas montras, patio com muro baixo e portao; na frutaria, a frente coberta com a faixa de fruta, o logotipo redondo e as cortinas de plastico. Aproximado: alturas, cartazes e caixotes."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, _tampa, dentro
from gassamar import lado, murete
from bar75 import _y, _cor, VIDRO

E_, D_, TD, TE = X((-532.9, 440.8), (-520.2, 437.6), (-523.5, 424.5), (-536.3, 427.6)); MERC = Polygon([E_, D_, TD, TE])
FA, FB, FC, FD = X((125.9, 233.3), (119.5, 241.2), (124.2, 245.1), (130.7, 237.1)); FRUT = Polygon([FA, FB, FC, FD]); CASA_F = Polygon(X((133.9, 238.5), (126.1, 243.4), (133., 254.4), (140.8, 249.5)))
NOMES = ('sieta_m', 'sieta_f', 'sieta_c')      # sieta_c: a casa por tras da frutaria, feita com a frente
CLARO, FERRO, BRANCO, VERM, CHAPA = (.80, .79, .74), (.72, .72, .69), (.90, .90, .88), (.70, .10, .08), (.40, .43, .46)
FRUTA = ((.78, .10, .08), (.90, .48, .08), (.92, .78, .16), (.38, .58, .14), (.45, .10, .28), (.20, .42, .14))
def feito(m): return dentro(m, MERC.buffer(25)) and dentro(m, CASA_F)
def estradas(m, roads): pass
def _muro(m):
    """Muro da rua, a 5,2 m do eixo, da ponta de poente ate a esquina."""
    g = min((r for r in m.roads if r.name == 'Rua Principal' and r.cls == 'primary'), key=lambda r: r.g.distance(Point(X((-526, 457))[0]))); L = shapely.line_merge(shapely.union_all([r.g for r in m.roads if r.name == 'Rua Principal' and r.cls == 'primary' and r.g.distance(Point(X((-526, 457))[0])) < 30])); L = min(getattr(L, 'geoms', [L]), key=lambda l: l.distance(Point(X((-526, 457))[0]))); a, b = L.project(Point(E_ + (E_ - D_) * .25)), L.project(Point(D_ + (D_ - E_) * .35)); P = []
    for s in np.linspace(a, b, 9): p, q = np.array(L.interpolate(s).coords[0]), np.array(L.interpolate(s + .5 * np.sign(b - a)).coords[0]); t = (q - p) / math.dist(p, q); n = np.array([-t[1], t[0]]); n = n if n @ (TD - D_) > 0 else -n; P.append(p + n * (g.w / 2 + 1.9))
    return np.array(P)
def _patio(m): P = _muro(m); return Polygon([*P, D_ + (D_ - E_) * .45, D_, E_, E_ + (E_ - D_) * .22]).buffer(0)
def pavimento(m):
    if feito(m): m.RU[1] = shapely.union_all([m.RU[1], _patio(m).buffer(-.12)])
def passeios(m):
    if not feito(m): return Polygon()
    P = _muro(m); n = (E_ - TE) / math.dist(E_, TE); return Polygon([*P, *(P + n * 1.8)[::-1]]).buffer(0).difference(m.RALL)
def limpo(): return shapely.union_all([MERC.buffer(1.2), Polygon([E_ + (E_ - D_) * .25, D_ + (D_ - E_) * .45, *X((-512.6, 448.), (-533, 454.5))]), FRUT.buffer(1.5), CASA_F.buffer(.6)])
def relevo(m):
    if not feito(m): return
    for g, p in ((shapely.union_all([MERC, _patio(m).buffer(-1.5)]), _muro(m)), (FRUT.union(CASA_F), np.array([FA, FB]))):
        i = shapely.contains_xy(g, m.X, m.Z)
        if i.any(): n = float(np.median(m.bil(m.H, *p.T))) + .02; m.H[i] += (n - m.H[i]) * .85
def edificios(m, bld):
    if not feito(m): return
    m.centro.troca(m, bld, MERC, ((MERC, 'sieta_m', (176, 96, 66)),)); m.centro.troca(m, bld, shapely.union_all([FRUT, CASA_F]), ((FRUT, 'sieta_f', (120, 80, 66)), (CASA_F, 'sieta_c', (120, 80, 66))))
def casa(m, g, qual):
    if qual != 'sieta_c': (_mercado if qual == 'sieta_m' else _frutaria)(m, m.chunks[m.cid(g.centroid.x, g.centroid.y)])
def _canto(P): return np.array(orient(P, -1).exterior.coords)[:-1]
def _cartaz(D, r, b, u, w, v, h, rng, o=.09):
    """Cartaz com fruta: fundo creme e manchas de cor."""
    caixa(D, r, *b(u, w), v, v + h, o, o + .01, (.90, .80, .52), .1, 'f')
    for _ in range(int(w * h * 16)): x, y, s = u + rng.uniform(.03, max(.04, w - .25)), v + rng.uniform(.02, h * .5), rng.uniform(.10, .21); caixa(D, r, *b(x, s), y, y + s * .9, o + .01, o + .012 + rng.uniform(0, .004), FRUTA[rng.integers(6)], .1, 'f')
def _caixotes(m, D, p, t, n, k, rng):
    """Caixotes de fruta em escada, encostados a parede."""
    for i in range(k):
        for j in range(2):
            c = p + t * i * .62 + n * j * .42; h = .62 - j * .3; r = Ref(c, c + t * .56, _y(m, c) + .05); caixa(D, r, 0, .56, 0, h, -.19, .19, (.50, .37, .22), .1, 'fted'); f = FRUTA[rng.integers(6)]; caixa(D, r, .03, .53, h, h + .07, -.16, .16, f, .1, 'fted')
def _mercado(m, B):
    D = m.chunks[m.cid(*((E_ + D_) / 2))]['detalhe']; c = _canto(MERC); f = lado(E_, D_, 0, E_ - TE); W = f.L; dr = f.t @ (D_ - E_) > 0; y = f.y = max(_y(m, f.a + f.t * u + f.n) for u in (1, 6, 12)) + .10; b = lambda a, w: ((a, a + w) if dr else (W - a - w, W - a)); e = y + 6.05; rng = np.random.default_rng(255)
    m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, e, CLARO, .2, y); m.hip(B, MERC, e, .34, .7, np.array([.64, .27, .15]), .3)
    for p, q in zip(c, np.roll(c, -1, 0)): caixa(D, Ref(p, q, e), -.65, math.dist(p, q) + .65, -.30, -.12, .58, .72, BRANCO, .2, 'fcbed')
    # varanda corrida, com laje, pilares do alpendre a nascente e guarda de ferro as seccoes
    v0 = 2.95; caixa(D, f, *b(0, W + 2.9), v0, v0 + .22, 0, 1.25, BRANCO, .2, 'fcbed'); l = lado(D_, TD, y, D_ - E_); caixa(D, l, 0, l.L, v0, v0 + .22, 0, 2.9, BRANCO, .2, 'fcbed')
    for u in (.15, l.L * .5, l.L - .15): p = l.p(u, 0, 2.7); r = Ref((p[0] - .13, p[2]), (p[0] + .13, p[2]), y); caixa(D, r, 0, .26, -.6, v0, -.13, .13, (.74, .70, .62), .1, 'fted')
    def guarda(r, u0, u1, o):
        for v in (.25, .55, .85, 1.08): caixa(D, r, u0, u1, v0 + v, v0 + v + .035, o - .02, o + .02, FERRO, .4)
        for u in np.arange(u0, u1 + .01, max(.9, (u1 - u0) / max(1, round((u1 - u0) / 1.5)))): caixa(D, r, u - .02, u + .02, v0 + .2, v0 + 1.1, o - .02, o + .02, FERRO, .4, 'fbed')
    guarda(f, *b(0, W + 2.9), 1.2); guarda(l, 0, l.L, 2.85); w = lado(E_, TE, y, E_ - D_); caixa(D, w, 0, .1, v0, v0 + 1.1, -.02, .02, FERRO, .4)
    for a in (.1, 3.4, 6.6, 9.9, 13.2):      # painéis de chapa recortada na guarda
        for k in range(5): caixa(D, f, *b(a + k * .22, .1), v0 + .25, v0 + 1.08, 1.17, 1.19, BRANCO, .2, 'fb')
    # andar de cima: estore corrido e janela de sacada com cortina
    caixa(D, f, *b(2.1, 1.9), v0 + .24, v0 + 2.45, 0, .05, (.86, .85, .81), .1, 'fced'); [caixa(D, f, *b(2.15, 1.8), v0 + .3 + .15 * k, v0 + .315 + .15 * k, .05, .055, (.62, .61, .58), 0, 'f') for k in range(14)]
    caixa(D, f, *b(8.0, 2.3), v0 + .24, v0 + 2.45, 0, .05, BRANCO, .1, 'fced'); [caixa(D, f, *b(8.08 + k * .74, .66), v0 + .34, v0 + 2.35, .05, .06, (.62, .64, .63), .8, 'f') for k in range(3)]
    for a in (.8, 5.3, 6.6, 11.6): caixa(D, f, *b(a, .14), v0 + 1.75, v0 + 2.1, 0, .16, (.20, .18, .15), .2, 'fcbed')
    # rés-do-chão: duas lojas com faixa vermelha, cartazes e porta
    for a, w_, tx in ((.75, 5.1, 'MERCEARIA  FRUTAS E LEGUMES'), (6.75, 5.0, 'MERCADO SIÉTA')):
        caixa(D, f, *b(a, w_), .05, 2.85, 0, .05, (.10, .10, .10), .2, 'fced'); caixa(D, f, *b(a, w_), 2.32, 2.85, .05, .11, VERM, .1, 'fcbed'); _placa(m, *f.p(sum(b(a, w_)) / 2, 2.58, .06), f.n, w_ - .5, .32, tx, VERM, (.96, .92, .80))
    for k in range(4): a = .85 + k * 1.24; caixa(D, f, *b(a, 1.14), .15, 2.25, .05, .06, VIDRO, .9, 'f'); k != 2 and _cartaz(D, f, b, a + .04, 1.06, .2, 1.98, rng, .06)
    _placa(m, *f.p(sum(b(.89, 1.06)) / 2, 1.95, .02), f.n, 1.0, .22, 'Mercearia', (.90, .80, .52), (.30, .10, .05)); _placa(m, *f.p(sum(b(4.61, 1.06)) / 2, 1.95, .02), f.n, 1.0, .22, 'Frutas', (.90, .80, .52), (.30, .10, .05))
    for k, (a, w_) in enumerate(((6.85, 2.2), (9.15, 1.0), (10.25, 1.4))): caixa(D, f, *b(a, w_), .12, 2.25, .05, .06, VIDRO, .9, 'f'); k == 2 and _cartaz(D, f, b, a + .7, .65, .3, 1.8, rng, .06)
    caixa(D, f, *b(9.95, .05), .9, 1.3, .06, .12, (.7, .7, .7), .5); t = (D_ - E_) / math.dist(E_, D_); n = f.n; _caixotes(m, D, E_ + t * 6.9 + n * .45, t, n, 3, rng); _caixotes(m, D, E_ + t * 4.1 + n * .45, t, n, 2, rng)
    # chamines
    for u, o, h, s in ((.52, -4.5, 2.6, .45), (.70, -7, 1.6, .35)): p = f.p(W * u, 0, o); r = Ref((p[0] - s, p[2]), (p[0] + s, p[2]), e); caixa(D, r, 0, 2 * s, .5, h, -s, s, CLARO, .2); caixa(D, r, -.08, 2 * s + .08, h, h + .1, -s - .08, s + .08, (.25, .25, .25), .1); caixa(D, r, .1, 2 * s - .1, h + .1, h + .4, -s + .1, s - .1, (.08, .08, .08), .1)
def _frutaria(m, B):
    D = m.chunks[m.cid(*((FA + FB) / 2))]['detalhe']; rng = np.random.default_rng(955); cH = _canto(CASA_F); AM = (.80, .66, .42); CZ = (.50, .50, .51); y = max(_y(m, p) for p in (FA, FB, (FA + FB) / 2)) + .06; y0 = min(_y(m, p) for p in cH) - 1; e = y + 6.2
    # casa amarela por tras, com a platibanda cinzenta em degraus
    m.wall_ring(B, 'muro_reboco', cH, y0, e, AM, .2, y); m.hip(B, CASA_F, e - .1, .42, -.5, np.array([.36, .24, .20]), .3)
    for p, q in zip(cH, np.roll(cH, -1, 0)):
        r = Ref(p, q, y); caixa(D, r, 0, r.L, 6.0, 6.75, -.2, .06, CZ, .2, 'ftcb'); [caixa(D, r, a, a + .9, 6.75, 7.1, -.2, .06, CZ, .2) for a in (0, r.L / 2 - .45, r.L - .9)]
        for u in (r.L * .22, r.L * .68): caixa(D, r, u - .08, u + 1.18, 3.75, 5.35, 0, .05, CZ, .2, 'fcbed'); caixa(D, r, u, u + 1.1, 3.83, 5.27, .05, .06, VIDRO, .9, 'f'); caixa(D, r, u + .52, u + .58, 3.83, 5.27, .06, .08, BRANCO, .1, 'fed')
    # frente coberta: pilares de betao, laje, faixa com fruta, logotipo e cortinas de plastico
    f = lado(FA, FB, y, FA - FD); W = f.L; dr = f.t @ (FB - FA) > 0; b = lambda a, w: ((a, a + w) if dr else (W - a - w, W - a)); dp = math.dist(FA, FD); laje = _canto(FRUT.buffer(.25, join_style=2)); cor = (.64, .63, .60); m.wall_ring(B, 'muro_reboco', laje, y + 2.75, y + 2.98, cor, .2, y); _tampa(m, D, laje, y + 2.98, (.55, .55, .53)); _tampa(m, D, laje, y + 2.75, (.70, .69, .66), True)
    m.drape(FRUT.buffer(.1), 'detalhe', .06, attr=_cor((.52, .50, .47)))
    for a in (.0, W * .22, W * .64, W - .28): caixa(m.chunks[m.cid(*FA)]['muro_reboco'], f, *b(a, .28), -.5, 2.75, -.28, 0, cor, .2, 'fted')
    caixa(D, f, *b(-.25, W + .5), 2.55, 3.10, .02, .30, (.88, .72, .30), .1, 'fcbed'); q = lambda: rng.uniform(-.2, W + .1)
    for _ in range(int(W * 11)): u, s = q(), rng.uniform(.14, .30); v = rng.uniform(2.58, 3.05 - s * .8); caixa(D, f, *b(u, s), v, v + s * .8, .30, .305 + rng.uniform(0, .006), FRUTA[rng.integers(6)], .1, 'f')
    c0 = W * .36; k = np.arange(17) * math.pi / 8      # logotipo redondo
    for R, cc, o in ((.85, (.90, .91, .86), .34), (.78, (.42, .55, .30), .345), (.74, (.92, .92, .88), .35)):
        z = lambda i: f.p(sum(b(c0, 0)) / 2 + R * math.cos(k[i]), 3.25 + R * math.sin(k[i]), o); [face(D, [z(0), z(i), z(i + 1), z(i + 2)], f.d3(0, 0, 1), (*cc, .1)) for i in range(1, 15, 2)]
    _placa(m, *f.p(sum(b(c0, 0)) / 2, 3.38, .32), f.n, 1.0, .34, 'SIETA', (.92, .92, .88), (.32, .48, .20)); _placa(m, *f.p(sum(b(c0, 0)) / 2, 3.03, .32), f.n, .8, .16, 'FRUTARIA', (.92, .92, .88), (.75, .32, .10))
    PL = (.66, .68, .68)      # cortina de plastico: tiras com brilho
    for a, w_ in ((.28, W * .22 - .30), (W * .86, W * .14 - .30)):
        for j in range(int(w_ / .2)): caixa(D, f, *b(a + j * .2, .19), .15, 2.55, -.15, -.13 + .015 * (j % 2), tuple(x * (1 if j % 2 else .92) for x in PL), .8, 'fb')
    s = lado(FA, FD, y, FA - FB); [caixa(D, s, j * .2, j * .2 + .19, .15, 2.72, -.12, -.10 + .015 * (j % 2), tuple(x * (1 if j % 2 else .92) for x in PL), .8, 'fb') for j in range(int(dp / .2))]
    z = lado(FD, FC, y, FA - FD); caixa(D, z, 0, z.L, 0, 2.75, 0, .06, (.60, .52, .40), .2, 'f'); [caixa(D, z, u, u + 1.2, 1.1, 1.5, .06, .4, (.45, .33, .20), .1, 'fctbed') for u in np.arange(.6, z.L - 1.3, 1.6)]; [caixa(D, z, u + .05, u + 1.15, 1.5, 1.68, .1, .36, FRUTA[i % 6], .1, 'ft') for i, u in enumerate(np.arange(.6, z.L - 1.3, 1.6))]
    t = (FB - FA) / math.dist(FA, FB); n = f.n; _caixotes(m, D, FA + t * (W * .24 + .5) - n * .9, t, n, 6, rng); _caixotes(m, D, FA + t * (W * .66 + .5) - n * .9, t, n, 2, rng)
    for i, (a, cc) in enumerate(((W * .66, (.20, .55, .28)), (W * .72, (.82, .18, .14)), (W * .78, (.88, .78, .18)))): caixa(D, f, *b(a + .1, .5), 1.2, 2.0, .02, .04, cc, .1, 'fb')
def exteriores(m, CHAO=None):
    if not feito(m): return
    P = _muro(m); pat = _patio(m); rng = np.random.default_rng(5); t = (P[-1] - P[0]) / math.dist(P[0], P[-1]); n = np.array([-t[1], t[0]]); n = n if n @ (TD - D_) > 0 else -n; D = m.chunks[m.cid(*P[4])]['detalhe']
    m.drape(pat.buffer(-.05), 'detalhe', .045, attr=_cor((.56, .55, .52)))
    # muro baixo da rua com o portao cinzento de correr
    Y = m.muros.rua(m, P[3:9])
    for k in range(3, 8): murete(m, P[k], P[k + 1], min(_y(m, P[k]), _y(m, P[k + 1])) - .6, Y(P[k]) + .85, Y(P[k + 1]) + .85, CLARO, .2)
    for p, h in ((P[0], 1.25), (P[3], 1.45), (P[8], 1.45)): r = Ref(p - t * .25, p + t * .25, _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, .5, -.6, h, -.16, .16, CLARO, .2, 'fcted')
    q0, q1 = P[0] + t * .25 + n * .25, P[3] - t * .25 + n * .25; r = Ref(q0, q1, max(_y(m, q0), _y(m, q1)) + .06); caixa(D, r, 0, r.L, 0, 1.2, -.03, .03, CHAPA, .4); [caixa(D, r, u, u + .04, .02, 1.18, -.045, .045, (.32, .35, .38), .4, 'fbed') for u in np.arange(.4, r.L, .8)]
    r = lado(P[7], P[8], _y(m, P[8]), -n); [caixa(D, r, r.L - 1.35 + a, r.L - 1.35 + a + .5, .25, .72, .1, .13, (.20, .20, .20), .2, 'fcbed') for a in (0, .58)]      # caixas de correio e contador
    # vedacao de chapa ondulada do lado da casa vizinha
    a, b_ = P[0] + n * .4, E_ + (E_ - D_) * .2; r = Ref(a, b_, max(_y(m, a), _y(m, b_))); caixa(m.chunks[m.cid(*a)]['chapa'], r, 0, r.L, -.7, 1.75, -.03, .03, CHAPA, .4); [caixa(D, r, u, u + .1, .2, 1.75, -.05, .05, (.34, .37, .40), .4, 'fb') for u in np.arange(0, r.L, .24)]
    f = lado(E_, D_, 0, E_ - TE); T = (D_ - E_) / math.dist(E_, D_)
    for u, o, mod in ((2.6, 3.4, 1), (8.2, 3.6, 3)): q = E_ + T * u + f.n * o; m.props.append(dict(t='carro', x=round(float(q[0]), 2), y=round(_y(m, q) + .05, 2), z=round(float(q[1]), 2), r=round(math.atan2(T[0], T[1]) + .1, 3), mod=mod))
    for k in range(4):       # vasos com flores debaixo do alpendre
        q = D_ + T * (.6 + .6 * k) + f.n * (-.3 + .5 * (k % 2)); y = _y(m, q) + .05; tubo(D, *q, y, y + .4, .2, (.62, .26, .14), .1, 8)
        for j in range(8): w = q + rng.uniform(-.2, .2, 2); r = Ref(w - [.07, 0], w + [.07, 0], y + .4 + rng.uniform(0, .25)); caixa(D, r, 0, .14, 0, .13, -.07, .07, ((.18, .36, .12), (.70, .16, .36))[j % 3 == 0], 0)
    # contentores ao lado da frutaria
    g = lado(FA, FB, 0, FA - FD); T = (FB - FA) / math.dist(FA, FB); q = FB + T * .7 - g.n * .8; r = Ref(q, q + T * .6, _y(m, q)); [caixa(m.chunks[m.cid(*q)]['mobil'], r, a, a + .55, .06, 1.05, -.3, .3, c, .2) for a, c in ((0, (.12, .30, .16)), (.7, (.25, .26, .28)))]
    m.OCUPADO += [pat, FRUT.buffer(1.5)]
def relvados(m): return []
def arvores(m): return []
