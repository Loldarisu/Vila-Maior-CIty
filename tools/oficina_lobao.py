"""Oficina da Rua Principal, 1575, em Lobao, pedida pelo dono do projeto a 29/12/2026. Chamado por oficinas.py.
Real, medido nas Ortofotos 2021 da DGT: contornos da casa, do pavilhao e das naves, patio, entrada e muros. Visto no local: casa vermelha com cantarias e portadas verdes, sacada, escada para o terraco, pavilhao branco com faixa verde em chapa, muros com gradeamento branco e carros parados. Aproximado: alturas e numero de carros.
O letreiro diz o nome pedido pelo dono do projeto, so em texto."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO

FO, FN, TN, TO = X((-2148., 1790.3), (-2136.3, 1798.2), (-2130.5, 1789.3), (-2142.2, 1781.8))      # casa: frente poente e nascente, tras nascente e poente
CASA = Polygon([FO, FN, TN, TO]); PS, PN = X((-2129.6, 1788.5), (-2119.6, 1772.4)); PAV = Polygon([TN, PS, PN, *X((-2130.5, 1764.5), (-2141.3, 1779.7)), TO])
NAVE = Polygon(X((-2159.1, 1761.5), (-2139.4, 1775.9), (-2143.3, 1781.4), (-2161.8, 1769.2))); ABA = Polygon(X((-2134.3, 1762.7), (-2131.2, 1764.6), (-2138.9, 1775.5), (-2141.6, 1773.7)))
CORPO = shapely.union_all([g.buffer(.05, join_style=2) for g in (CASA, PAV, NAVE)]).buffer(-.05, join_style=2); NOMES = ('of_lobao', 'of_lobao_p', 'of_lobao_n')
MURO_S = X((-2126.2, 1804.6), (-2123.9, 1805.9), (-2119.4, 1808.6), (-2114.9, 1811.2), (-2110.4, 1813.9)); MURO_N = X((-2110.4, 1813.9), (-2110., 1803.), (-2110.6, 1793), (-2111.1, 1783.2), (-2113.2, 1773.)); MURO_C = X((-2136., 1798.9), (-2133.8, 1800.1))
MURO_P = X((-2149.3, 1790.8), (-2154.8, 1787.6), (-2159.2, 1784.9), (-2163.6, 1782.3), (-2168., 1779.7)); ENTRADA = X((-2132.8, 1802.5), (-2126.4, 1806.3))
LARGO = Polygon([ENTRADA[0], ENTRADA[1], *MURO_S, *MURO_N[1:], *X((-2120, 1772.2)), PN, PS, TN, FN, MURO_C[1]]).buffer(0).difference(CORPO); LOTE_P = Polygon([FO, *MURO_P, *X((-2161.8, 1769.4), (-2143.3, 1781.6)), TO]).buffer(0).difference(CORPO)
DENTRO = np.array([.527, -.850]); QUEDA = -.035 * DENTRO      # o patio desce um pouco para o fundo
LUGAR, FRENTE = X((-2120.4, 1789.))[0], tuple(DENTRO)
VERM, CANT, VERDE, BRANCO, CIM = (.60, .29, .24), (.55, .50, .42), (.04, .17, .13), (.84, .84, .82), (.47, .46, .43)

def limpo(): return shapely.union_all([CORPO.buffer(1.5), LARGO.buffer(1.), LOTE_P.buffer(.8), *[LineString(q).buffer(1.6) for q in (MURO_S, MURO_N, MURO_C, MURO_P)]])
def casa(m, g, qual):
    B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]; {'of_lobao': _casa, 'of_lobao_p': _pavilhao, 'of_lobao_n': _nave}[qual](m, B, orient(g, -1))
def _vao(D, r, u, v, w, h, tipo):
    """Vao com cantaria. tipo: 'f' portadas fechadas, 'a' portadas abertas, 'p' porta verde, 'g' janela com grades."""
    caixa(D, r, u - .16, u + w + .16, v - (0 if tipo == 'p' else .18), v + h + .18, 0, .05, CANT, .1, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .05, .06, VIDRO if tipo in 'ag' else VERDE, .9 if tipo in 'ag' else .1, 'f')
    if tipo in 'fp': caixa(D, r, u + w / 2 - .015, u + w / 2 + .015, v, v + h, .06, .07, (.02, .07, .05), 0, 'f'); [caixa(D, r, u + .06, u + w - .06, k, k + .03, .06, .075, tuple(c * 1.5 for c in VERDE), .1, 'fc') for k in np.arange(v + .1, v + h - .05, .14)]
    if tipo == 'a': [caixa(D, r, a, a + w * .48, v - .02, v + h + .02, .05, .10, VERDE, .1, 'fcbed') for a in (u - w * .5, u + w * 1.02)]; [caixa(D, r, a, a + .05, v, v + h, .06, .085, BRANCO, .1, 'fed') for a in (u, u + w / 2 - .025, u + w - .05)]; caixa(D, r, u, u + w, v + h * .68, v + h * .68 + .05, .06, .085, BRANCO, .1, 'fcb')
    if tipo == 'g': [caixa(D, r, a, a + .02, v, v + h, .08, .10, (.05, .10, .08), .3, 'fed') for a in np.arange(u + .1, u + w, .16)]
def _casa(m, B, g):
    D = B['detalhe']; c = _anel(g); y = float(np.mean([_y(m, FO), _y(m, FN)])) + .12; m.wall_ring(B, 'muro_reboco', c, min(*[_y(m, p) for p in c], y) - 1, y + 6.1, VERM, .1, y); m.gable(B, g, g.minimum_rotated_rectangle, y + 6.1, .30, .55, np.array((.44, .30, .25)), .3, VERM, y, 'muro_reboco', .1)
    f = lado(FO, FN, y, FN - TN); W = f.L; esq = f.t @ (FN - FO) > 0; U = lambda a, w: a if esq else W - a - w; caixa(D, f, 0, W, -.6, .42, 0, .03, BRANCO, .1, 'fc'); caixa(D, f, -.4, W + .4, 5.92, 6.08, 0, .6, (.80, .79, .75), .1, 'fbed')
    for a, w, v, h, t in ((1.1, .85, 3.7, 1.35, 'f'), (3.1, .95, 3.65, 1.45, 'f'), (6.0, 1.05, 3.1, 2.15, 'a'), (8.9, 1.05, 3.75, 1.35, 'a'), (11.7, 1.05, 3.75, 1.35, 'a'), (2.2, .95, .1, 2.05, 'p'), (6.0, 1.05, .1, 2.15, 'p'), (8.7, 1.5, .85, 1.3, 'g'), (11.9, .95, .1, 2.05, 'p')): _vao(D, f, U(a, w), v, w, h, t)
    u = U(5.3, 2.45); caixa(D, f, u, u + 2.45, 2.88, 3.05, 0, .55, CANT, .1, 'fcbed'); [caixa(D, f, a, a + .02, 3.05, 3.95, .48, .50, VERDE, .3, 'fted') for a in np.arange(u + .05, u + 2.4, .14)]; caixa(D, f, u, u + 2.45, 3.93, 3.98, .46, .52, VERDE, .3, 'ftcb')
    e = lado(FN, TN, y, FN - FO); L = e.L; sul = e.t @ (TN - FN) > 0; b = lambda a, w: a if sul else L - a - w      # empena do patio, contada da rua para o fundo
    for a, w, v, h, t in ((3.2, 1.25, 3.6, 1.5, 'f'), (8.0, .8, 3.7, 1.3, 'f'), (3.6, .7, .9, .7, 'g')): _vao(D, e, b(a, w), v, w, h, t)
    caixa(D, e, b(2.4, 1.6), b(2.4, 1.6) + 1.6, 5.35, 5.95, 0, .05, BRANCO, .1, 'fcbed'); o = lado(FO, TO, y, FO - FN); _vao(D, o, 4., 3.6, 1., 1.4, 'f')
    # escada encostada a empena, ate ao terraco do pavilhao
    y0 = _y(m, e.p(b(5., .1), 0, .7)[::2]); n = 17; topo = _piso(m) + 3.55; h = (topo - y0) / n; S = B['muro_reboco']
    for k in range(n): a = b(5.0 + k * .32, .32); caixa(S, e, a, a + .32, y0 - y - .5, y0 - y + (k + 1) * h, .02, 1.15, (.72, .71, .68), .1, 'fced')
    for k in range(0, n, 2): q = e.p(b(5.0 + k * .32, .32) + .16, 0, 1.08); tubo(D, q[0], q[2], y0 + (k + 1) * h, y0 + (k + 1) * h + .95, .02, (.26, .13, .08), .3)
    for s in (1, -1): A, Z = e.p(b(5.0, .32) + .16, y0 - y + h + .92, 1.08), e.p(b(5.0 + (n - 1) * .32, .32) + .16, topo - y + .92, 1.08); face(D, [A, Z, (Z[0], Z[1] + .06, Z[2]), (A[0], A[1] + .06, A[2])], e.d3(0, 0, s), (.26, .13, .08, .3))
def _piso(m): q = PS + (PN - PS) * .3; n = np.array([.85, .527]); return _y(m, q + n * 1.2) + .06
def _pavilhao(m, B, g):
    D = B['detalhe']; c = _anel(g); y = _piso(m); m.wall_ring(B, 'muro_reboco', c, min(*[_y(m, p) for p in c], y) - 1, y + 3.7, BRANCO, .1, y); m.bairros._plano(m, B, g, y + 3.55, (.40, .41, .42)); f = lado(PS, PN, y, np.array([.85, .527])); L = f.L; sul = f.t @ (PN - PS) > 0; U = lambda a, w: a if sul else L - a - w
    caixa(D, f, 0, L, 3.0, 4.15, 0, .16, VERDE, .2, 'fcted'); [caixa(D, f, a, a + .12, 3.0, 4.15, .16, .195, tuple(k * 1.35 for k in VERDE), .2, 'fed') for a in np.arange(.06, L - .12, .26)]
    a, w = U(3.8, 4.6), 4.6; caixa(D, f, a - .1, a + w + .1, 0, 3.0, 0, .05, (.28, .30, .30), .3, 'fced'); caixa(D, f, a, a + w, .02, 2.95, .05, .06, (.045, .048, .05), 0, 'f')      # portao aberto, com o escuro la dentro
    for k, h, l, t in ((.3, 1.1, .9, (.32, .04, .03)), (1.6, 1.9, 1.1, (.12, .13, .14)), (3.1, .9, .8, (.05, .10, .24))): caixa(D, f, a + k, a + k + l, .02, h, .06, .065, t, .1, 'f')
    for p, l in ((9.6, 1.1), (12.3, 1.1), (16.2, 1.1)): u = U(p, l); caixa(D, f, u - .06, u + l + .06, 1.0, 2.15, 0, .04, (.60, .60, .58), .2, 'fcbed'); caixa(D, f, u, u + l, 1.06, 2.09, .04, .05, VIDRO, .9, 'f')
    s = 6.1 if sul else L - 6.1; _placa(m, *f.p(s, 3.58, .24), f.n, 3.6, .6, 'SOCIPAIS', [round(x ** 2.2, 4) for x in VERDE], (.93, .93, .91)); caixa(D, f, s - 1.95, s + 1.95, 3.2, 3.96, .16, .21, VERDE, .2, 'fcbed')
    q = np.array(g.centroid.coords[0]); tubo(D, q[0], q[1], y + 3.5, y + 5.1, .28, (.70, .72, .74), .6, 10); tubo(D, q[0], q[1], y + 5.1, y + 5.35, .42, (.70, .72, .74), .6, 10)
    p = lado(PN, X((-2130.5, 1764.5))[0], y, PN - PS); caixa(D, p, 0, p.L, 3.0, 4.15, 0, .1, VERDE, .2, 'fcted')
def _nave(m, B, g):
    c = _anel(g); hs = [_y(m, p) for p in c]; y = float(np.mean(hs)); m.wall_ring(B, 'nave', c, min(hs) - 1, y + 4.2, (.80, .81, .80), .1, y); m.hip(B, g, y + 4.2, .12, .3, np.array((.80, .80, .79)), .1); K = m.chunks[m.cid(*ABA.centroid.coords[0])]; q = _anel(ABA); yy = _y(m, ABA.centroid.coords[0]) + 3.0; m.bairros._plano(m, K, ABA, yy, (.10, .30, .28)); [tubo(K['mobil'], *p, _y(m, p) - .3, yy, .06, (.35, .37, .38), .4) for p in q]
def _gradeado(m, a, b, cor, alto, grade=1.25, tabuas=False):
    """Muro baixo com rede rigida branca e pilares por cima; 'tabuas' poe a paliçada verde por tras."""
    n = max(1, round(math.dist(a, b) / 2.5)); P = np.linspace(a, b, n + 1); Y = m.muros.rua(m, P, alto)
    for p, q in zip(P[:-1], P[1:]):
        D = m.chunks[m.cid(*((p + q) / 2))]['detalhe']; ya, yb = Y(p) + alto, Y(q) + alto; murete(m, p, q, min(ya, yb) - alto - .8, ya, yb, cor, .22); tubo(D, *p, ya - .1, ya + grade + .06, .035, BRANCO, .3)
        if not grade: continue
        r = Ref(p, q, 0); H = lambda u, v: ((lambda c: (c[0], ya + (yb - ya) * u / r.L + v, c[1]))(r.a + r.t * u))
        for v in np.arange(.06, grade, .2):
            for s in (1, -1): face(D, [H(0, v), H(r.L, v), H(r.L, v + .018), H(0, v + .018)], r.d3(0, 0, s), (*BRANCO, .2))
        for u in np.arange(.12, r.L, .16):
            for s in (1, -1): face(D, [H(u, .04), H(u + .014, .04), H(u + .014, grade), H(u, grade)], r.d3(0, 0, s), (*BRANCO, .2))
        if tabuas: [caixa(D, r, u, u + .11, ya - .1, ya + .82, -.3, -.27, (.16, .24, .13), .1, 'ftced') for u in np.arange(.02, r.L - .1, .15)]
def exteriores(m):
    for i, (a, b) in enumerate(zip(MURO_S[:-1], MURO_S[1:])): _gradeado(m, a, b, CIM, .95, tabuas=i in (1, 2))
    for a, b in zip(MURO_N[:-1], MURO_N[1:]): _gradeado(m, a, b, (.55, .54, .51), 1.5, 0)
    for a, b in zip(MURO_P[:-1], MURO_P[1:]): _gradeado(m, a, b, CIM, .8)
    _gradeado(m, *MURO_C, (.74, .73, .70), 1.35, 1.1); k = 0
    def carro(x, z, dx, dz):
        nonlocal k; p = X((x, z))[0]; m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(dx, dz), 3), mod=k * 3 % 4)); k += 1
    for z in (1807.4, 1804.4, 1801.2, 1798.2, 1795.2, 1789.2, 1786.1, 1783.1, 1777.2): carro(-2113.2 if z > 1780 else -2115., z, -.99, .03 * (z % 5 - 2))
    for x, z in ((-2127.7, 1793.2), (-2126.2, 1790.6)): carro(x, z, .85, .527)
    for x, z in ((-2151.6, 1784.8), (-2154.8, 1782.8), (-2160.9, 1778.7)): carro(x, z, -.5, .87)
