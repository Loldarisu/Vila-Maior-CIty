"""Oficina ao fundo da Rua de Caracas, em Canedo, no sitio marcado pelo dono do projeto a 29/12/2026. Chamado por oficinas.py.
Real, medido nas Ortofotos 2021 da DGT: contornos dos tres corpos, largo, muro da berma e carros parados. Visto no local: garagem em chapa ondulada com o portao de correr aberto, corpo em reboco cinzento, pilar e beirado largo, muro de cimento com vedacao verde. Aproximado: alturas, o que esta la dentro e o letreiro.
A rua acaba onde comeca o largo, para o lugar do carro ficar fora da estrada. O identificador continua 'of_fonte', o da oficina que esteve na Rua Alto da Fonte."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete, rede
from bar75 import _y, _anel, VIDRO

GN, GS, GW, GO = X((1144.1, -203.2), (1142., -196.6), (1133.9, -200.8), (1137.1, -206.1))      # garagem: frente norte, frente sul e os dois de tras
BN, BS = X((1140.9, -195.5), (1133.8, -182.3)); GAR = Polygon([GN, GS, GW, GO])
BET = Polygon([GS, BN, BS, *X((1123, -186.4), (1130.1, -201.4)), GW]); NAV = Polygon([GO, GW, *X((1130.1, -201.4), (1123, -186.4)), BS, *X((1128.3, -177.6), (1121.3, -179.4), (1120.1, -185.6), (1117.8, -196.1), (1126.2, -212.2))])
CORPO = shapely.union_all([g.buffer(.05, join_style=2) for g in (GAR, BET, NAV)]).buffer(-.05, join_style=2)
LARGO = Polygon([*X((1149.8, -211.2), (1147.2, -206.2)), GN, GS, BN, BS, *X((1132.4, -177.4), (1138.6, -174.8), (1143.6, -181), (1148.3, -189.5), (1151.8, -198), (1155.2, -208.5), (1153.6, -210.4))]).buffer(0).difference(CORPO)
MURO = X((1146.4, -205.6), (1149.3, -211.6), (1152.1, -217.4), (1154.9, -223.4), (1157.1, -229.6)); FIM = X((1151.8, -210.5))[0]
LUGAR, FRENTE = X((1145.6, -199.2))[0], (-.30, .95); NOMES = ('of_fonte', 'of_fonte_b', 'of_fonte_n'); NOME = 'Zé MecânicoMunito'
CHAPA, BRANCA, REB, TELHA, VERDE = (.27, .32, .36), (.80, .81, .80), (.47, .45, .41), (.44, .50, .54), (.05, .20, .11)

def estradas(m, roads):
    """A rua passa a acabar a entrada do largo."""
    if not dentro(m, LARGO): return
    r = next(r for r in roads if r.name == 'Rua de Caracas' and r.g.distance(Point(FIM)) < 2 and r.g.distance(Point(X((1142.7, -191.2))[0])) < 2)
    i = int(np.argmin(np.hypot(*(r.xz - FIM).T))); a, b = m.bairros._parte(r, i); roads[roads.index(r)] = max((a, b), key=lambda q: q.L)
def limpo(): return shapely.union_all([CORPO.buffer(2.), LARGO.buffer(1.5), LineString(MURO).buffer(2.2)])
def _chapa(D, r, u0, u1, v0, v1, o, cor, passo=.24):
    """Chapa ondulada: fundo e ondas verticais."""
    caixa(D, r, u0, u1, v0, v1, o - .04, o, cor, .2, 'fcbed'); w = passo * .5
    for u in np.arange(u0 + .04, u1 - w, passo): caixa(D, r, u, u + w, v0, v1, o, o + .035, tuple(c * 1.12 for c in cor), .2, 'fed')
def casa(m, g, qual):
    B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]; y = _y(m, LUGAR) + .04
    if qual == 'of_fonte': return _garagem(m, y)
    alto = 4.7 if qual == 'of_fonte_b' else 5.; c = _anel(g); m.wall_ring(B, 'muro_reboco', c, min(*[_y(m, p) for p in c], y) - 1, y + alto, REB if qual == 'of_fonte_b' else (.66, .67, .66), .1, y); m.bairros._plano(m, B, orient(g, -1), y + alto - .15, (.17, .17, .18) if qual == 'of_fonte_b' else TELHA)
    if qual == 'of_fonte_b': _frente(m, y)
def _garagem(m, y):
    Q = m.chunks[m.cid(*GAR.centroid.coords[0])]; D, S, M = Q['detalhe'], Q['muro_reboco'], Q['mobil']; f = lado(GN, GS, y, X((1150, -198))[0] - GN); L = f.L; esq = f.t @ (GN - GS) > 0; b = lambda a, w: (a, a + w) if esq else (L - a - w, L - a); P = 6.3; V0, V1, AV = .3, 3.35, 3.45      # da esquerda (sul) para a direita, visto da rua
    # paredes a serio, com o vao aberto: entra-se la dentro
    for a, w, v0, v1 in ((0, V0, -1.2, 5.2), (V1, L - V1, -1.2, 5.2), (V0, V1 - V0, AV, 5.2)): caixa(S, f, *b(a, w), v0, v1, -.14, 0, BRANCA, .1, 'ftbed')
    caixa(S, f, *b(0, L), -1.2, 5.2, -P - .15, -P, (.70, .70, .67), .1, 'ft'); caixa(S, f, *b(0, .14), -1.2, 5.2, -P, -.14, (.70, .70, .67), .1, 'ed'); caixa(S, f, *b(L - .14, .14), -1.2, 5.2, -P, -.14, (.70, .70, .67), .1, 'ed')
    caixa(D, f, *b(0, L), -.2, .015, -P, .25, (.40, .39, .37), .1, 'cf'); caixa(D, f, *b(0, L), 5.05, 5.1, -P, 0, (.30, .31, .32), 0, 'b')
    # frente: faixa clara em cima, portao de correr encostado a direita, murete caiado por baixo
    _chapa(D, f, *b(0, L), 3.95, 5.2, .05, BRANCA); _chapa(D, f, *b(V0, V1 - V0), AV, 3.95, .05, BRANCA); _chapa(D, f, *b(V1, L - V1), .55, 3.95, .09, CHAPA); caixa(D, f, *b(V1, L - V1), -1., .55, 0, .10, (.78, .77, .74), .1, 'fcbed'); caixa(D, f, *b(0, V0), -.6, 3.95, 0, .10, (.24, .26, .28), .2, 'fcbed'); caixa(D, f, *b(V0, L - V0), 3.9, 4.0, .09, .17, (.20, .22, .24), .4, 'fcbed')
    # beirado largo com barrotes, pilar da esquina e grade vertical do lado norte
    q = b(-.15, L + 1.65); caixa(D, f, *q, 5.2, 5.42, -P - 1.4, 1.25, TELHA, .2, 'fcted'); caixa(D, f, *q, 5.18, 5.2, -P - 1.4, 1.25, (.62, .62, .58), .1, 'b')
    for u in np.linspace(.1, L + 1.2, 6): caixa(D, f, *b(u, .1), 5.02, 5.2, .0, 1.2, (.24, .27, .30), .2, 'fbed')
    p = f.p(sum(b(L + 1.25, .1)) / 2, 0, .85); tubo(M, p[0], p[2], y - 1.6, y + 5.2, .10, (.33, .37, .40), .4, 8)
    n = lado(GN, GO, y, GN - GS); caixa(D, n, .1, n.L - .1, -.6, 5.2, 0, .03, (.24, .26, .27), .1, 'f'); [caixa(D, n, u, u + .07, -.4, 5.15, .03, .09, (.40, .43, .45), .2, 'fed') for u in np.arange(.1, n.L - .1, .22)]
    # la dentro: prateleira, carrinho vermelho, compressor, pneus e uma jante na parede
    bx = lambda a, w, v0, v1, o0, o1, c, k=.2, B_=M: caixa(B_, f, *b(a, w), v0, v1, o0, o1, c, k, 'ftced')
    for v in (.5, 1.2, 1.9): bx(.5, 2.4, v, v + .05, -P + .05, -P + .5, (.35, .25, .16))
    for i, c in enumerate(((.55, .08, .05), (.10, .22, .45), (.62, .60, .55), (.12, .12, .13), (.60, .42, .08), (.25, .27, .28))): bx(.6 + (i % 3) * .75, .5, (.55, 1.25)[i // 3], (.95, 1.55)[i // 3], -P + .08, -P + .4, c, .2, D)
    bx(3.6, .8, .12, 1.05, -P + .3, -P + .85, (.62, .06, .04), .4); bx(3.65, .7, .32, .34, -P + .85, -P + .87, (.80, .80, .80), .6, D); bx(3.65, .7, .62, .64, -P + .85, -P + .87, (.80, .80, .80), .6, D); bx(5.0, .9, .1, .75, -P + .3, -P + .8, (.06, .16, .36), .4)
    for a, o, k in ((5.9, -1.2, 4), (5.9, -2., 3), (5.2, -1.3, 2)): q = f.p(sum(b(a, .02)) / 2, 0, o); [tubo(M, q[0], q[2], y + .22 * i + .01, y + .22 * i + .21, .32, (.045, .045, .05), .1, 12) for i in range(k)]
    # letreiro na faixa clara
    c = L / 2; caixa(D, f, *b(c - 3.0, 6.0), 4.15, 5.0, .085, .15, (.05, .10, .24), .2, 'fcbed'); _placa(m, *f.p(c, 4.575, .19), f.n, 5.6, .66, NOME, (.05, .10, .24), (.95, .95, .93))
def _frente(m, y):
    """Corpo em reboco: janela alta com estore, janela baixa, porta com alpendre de telha e iucas encostadas a parede."""
    import marzido
    D = m.chunks[m.cid(*((BN + BS) / 2))]['detalhe']; f = lado(BN, BS, y, X((1150, -185))[0] - BN); L = f.L; esq = f.t @ (BN - BS) > 0; b = lambda a, w: (L - a - w, L - a) if esq else (a, a + w)      # contado da garagem para o fundo
    caixa(D, f, 0, L, 4.55, 4.8, -.2, .16, (.36, .35, .32), .1, 'fcbted')
    for a, w, v, h, c in ((1.2, 1.7, 2.75, 1.25, (.86, .86, .84)), (1.5, 1.1, 1., .75, None), (9.6, 1.6, 2.75, 1.2, (.86, .86, .84)), (12.2, 1.4, 1.1, 1.1, None)):
        caixa(D, f, *b(a - .1, w + .2), v - .1, v + h + .1, 0, .05, (.60, .58, .53), .1, 'fcbed'); caixa(D, f, *b(a, w), v, v + h, .05, .07, c or VIDRO, .1 if c else .9, 'fced')
        if c: [caixa(D, f, *b(a, w), v + k, v + k + .02, .07, .078, (.66, .66, .64), .1, 'fcb') for k in np.arange(.12, h, .13)]
    caixa(D, f, *b(6.2, 1.1), 0, 2.15, 0, .06, (.30, .20, .13), .2, 'fced'); P = f.p; u0, u1 = b(5.6, 2.3); q = [P(u0, 2.9, .04), P(u1, 2.9, .04), P(u1, 2.45, 1.2), P(u0, 2.45, 1.2)]; [face(D, q, f.d3(0, s, .4 * s), (.36, .19, .12, .1)) for s in (1, -1)]
    rng = np.random.default_rng(102)
    for a, o, h in ((2.0, .75, 1.5), (3.1, .7, .8), (4.3, .8, 2.6), (5.0, .6, 1.2), (8.6, .7, 1.9)): t = sum(b(a, .02)) / 2; q = f.p(t, 0, o); p = np.array([q[0], q[2]]); marzido._iuca(D, p, _y(m, p), h, rng)
def exteriores(m):
    for a, b in zip(MURO[:-1], MURO[1:]):      # muro da berma, com a vedacao verde por cima
        for p, q in zip(*(lambda c: (c[:-1], c[1:]))(np.linspace(a, b, 3))): ya, yb = _y(m, p) + 1.15, _y(m, q) + 1.15; murete(m, p, q, min(ya, yb) - 2.2, ya, yb, (.46, .45, .42), .24); rede(m.chunks[m.cid(*((p + q) / 2))]['detalhe'], p, q, ya, yb, 1.5, VERDE)
    p = MURO[0]; r = Ref(p - [.2, 0], p + [.2, 0], _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, .4, -.8, 1.5, -.2, .2, (.80, .79, .76), .1, 'ftced')
    for i, (x, z) in enumerate(((1153.4, -207.4), (1151.1, -201.6), (1148.9, -195.9))): p = X((x, z))[0]; m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(-.37, .93), 3), mod=i % 4))
