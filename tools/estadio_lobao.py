"""Campo de Sao Tiago, o estadio da A.D.C. Lobao, na Rua do Campo de Futebol. Pedido com imagens do exterior e do interior a 27/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno dos muros, relvado, marcacoes, bancada coberta, topo sul, balnearios, bar, abrigos e postes de luz. Aproximado, visto em fotografias: alturas, cores, portoes, degraus, cadeiras e vedacoes.
Os paineis de publicidade sao desenhos novos, sem marcas. O campo e plano; o relevo do mapa a volta sobe mais para sul do que o real, por isso o muro atras do topo sul e mais alto.
Referencial do campo: u ao longo (de norte para sul), v atravessado (de poente para nascente), a contar do canto noroeste do relvado."""
import math
import ruas, desporto
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete

O = X((-1680, 1488))[0]; T, E = np.array([.3108, .9505]), np.array([.9505, -.3108])
P = lambda u, v: O + T * u + E * v
UV = lambda p: ((np.asarray(p) - O) @ T, (np.asarray(p) - O) @ E)
R = lambda u0, u1, v0, v1: Polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
FORA = Polygon(X((-1628.5, 1463.9), (-1617, 1460.4), (-1610, 1458.6), (-1604, 1458.5), (-1599.5, 1461.4), (-1597.4, 1465), (-1596, 1470), (-1594, 1477.5), (-1591, 1485.5), (-1587, 1498), (-1582, 1513.5), (-1577.3, 1527.5), (-1573.5, 1538), (-1569, 1550.5), (-1565, 1563.5), (-1564.4, 1568.5), (-1566.2, 1573), (-1570.5, 1577), (-1580, 1580), (-1600, 1586.6),
    (-1632, 1597.2), (-1643, 1601), (-1649.5, 1602.2), (-1653.5, 1600.3), (-1656.3, 1595.5), (-1660, 1583.5), (-1670, 1552), (-1682, 1513), (-1688.3, 1492.5), (-1688.2, 1487), (-1684.5, 1483), (-1675, 1479.6), (-1660, 1474.6), (-1640, 1467.7)))       # face de fora dos muros
SEM_MURO = FORA.buffer(3)       # o muro da fonte de dados sai: este esta feito a mao
RELVADO, FAIXA = R(0, 109.4, 0, 68), R(78, 107.5, 68.6, 75.4)
Y0 = 194.4       # altitude do relvado
BAL = (25.2, 68.8, 76.3, 84.)       # balnearios: u0, u1, v0, v1
BAR = Polygon([P(-5.4, 68.8), P(-1.6, 69.6), P(3, 76.9), P(6.8, 80.4), P(8.2, 84.2), P(4, 84.6), P(-1.5, 82), P(-5.4, 78)])
PORTAO_U = (12.4, 17.6)       # portao grande, aberto
BRANCO, SUJO, AZUL, AZUL2, AZUL3, BLOCO, CIM, CINZ = (.88, .88, .86), (.84, .84, .81), (.08, .30, .66), (.10, .36, .74), (.07, .16, .44), (.50, .50, .49), (.64, .63, .60), (.42, .42, .41)
RELVA, LINHA, LARANJA = (.15, .33, .14), (.88, .90, .88), (.78, .50, .12)
NOMES = ()

def feito(m): return dentro(m, FORA)
def estradas(m, roads): pass
def pavimento(m): pass
_M = {}
def _contorno(m):
    """Contorno dos muros, afastado um metro do alcatrao."""
    if 'c' not in _M:
        g = FORA.difference(m.RALL.intersection(FORA.buffer(9)).buffer(1.)); g = max(m.polys(g), key=lambda q: q.area); _M['c'] = Polygon(g.exterior).buffer(-1.2).buffer(1.2).simplify(.08)
    return _M['c']
def passeios(m):
    if not feito(m): return Polygon()
    C = _contorno(m); return shapely.union_all([q for q in m.polys(C.buffer(3.4).difference(C.buffer(-.05)).difference(m.RALL)) if q.area > 1])
def rebaixos(m): return [R(PORTAO_U[0] - .4, PORTAO_U[1] + .4, 84.9, 88.6)] if feito(m) else []       # passeio rebaixado a frente do portao
def limpo(): return FORA.buffer(2.4)
def edificios(m, bld): pass
def relevo(m):
    """O passeio a volta do muro fica a altura da estrada ao lado, sem ondas."""
    if not feito(m): return
    C = _contorno(m); x0, z0, x1, z1 = C.buffer(7).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; q = shapely.points(m.X[s], m.Z[s]); via = m.RALL.intersection(C.buffer(16)); d = shapely.distance(via, q); i = (d > 0) & (d < 5.5) & (shapely.distance(C, q) < 4.5) & ~shapely.contains(C.buffer(-2.5), q); H = m.H.copy()
    p = shapely.get_coordinates(shapely.shortest_line(via.buffer(-.4), q[i])).reshape(-1, 2, 2)[:, 0]; h = m.H[s]; h[i] = m.bil(H, p[:, 0], p[:, 1]); m.H[s] = h
def casa(m, g, qual): pass
def relvados(m): return [RELVADO, FAIXA] if feito(m) else []
def arvores(m): return [(*P(u, v), 3, s) for u, v, s in ((82, 80, .8), (87, 82.5, 1.), (93, 80.5, .7), (97, 83, 1.1), (103, 81, .8), (108, 79.5, .7))] if feito(m) else []

# ---------------------------------------------------------------- terreno
def _patio(u): return Y0 - .7 * np.clip((13 - np.asarray(u, float)) / 18, 0, 1)
def _terreno(m, C):
    """Assenta o interior no nivel do campo. So aqui, depois de feitos os passeios: a rua fica varios metros acima ou abaixo do campo e a malha do terreno, de 2 m, nao faz um degrau.
    Debaixo do passeio o terreno pode descer, porque o passeio e uma malha propria; as quadriculas que tocam no alcatrao nao mudam."""
    x0, z0, x1, z1 = C.buffer(8).bounds; i0, i1, j0, j1 = int((z0 - m.Z0) // m.G), int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G), int((x1 - m.X0) // m.G) + 2; s = np.s_[i0:i1, j0:j1]; x, z, h = m.X[s], m.Z[s], m.H[s].copy(); G = m.G
    cel = shapely.box(x[:-1, :-1], z[:-1, :-1], x[:-1, :-1] + G, z[:-1, :-1] + G); via = m.RALL.intersection(shapely.box(x0 - 9, z0 - 9, x1 + 9, z1 + 9)).buffer(.15); perto = C.buffer(3.4)
    def nos(q): o = np.zeros(h.shape, bool); o[:-1, :-1] |= q; o[1:, :-1] |= q; o[:-1, 1:] |= q; o[1:, 1:] |= q; return o
    fixo = nos(shapely.intersects(via, cel)); fora = nos(~shapely.contains(C, cel)); q = np.stack([x - O[0], z - O[1]], -1); u, v = q @ T, q @ E
    alvo = np.where((v > 68.3) & (u < 13), _patio(u), Y0); encosta = (v > 78.4) & (u > 70) | (u > 110) & (v > 71); alvo = np.where(encosta, np.maximum(h, Y0), alvo)
    # no portao o patio sobe a altura da rua em 7 m: o passeio ficava 20 cm acima do patio e o carro batia nele ao sair
    gu = sum(PORTAO_U) / 2; rua_y = float(m.bil(m.H, *P(gu, 87.5)[:, None])[0]); w = np.clip((v - 77.5) / 6, 0, 1) * np.clip(1 - (np.abs(u - gu) - 3.2) / 2.6, 0, 1); alvo = alvo + np.maximum(rua_y - alvo, 0) * w * w * (3 - 2 * w)
    livre = shapely.contains_xy(perto, x, z) & ~fixo; h = np.where(livre, np.where(fora, np.minimum(h, alvo), alvo), h); m.H[s] = h

def _chao(m, p):
    """Altura do terreno tal como o jogo o desenha, em triangulos (Mundo.altura): entre a rua e o campo difere mais de um metro da media dos quatro cantos."""
    p = np.asarray(p, float).reshape(-1, 2); u, v = (p[:, 0] - m.X0) / m.G, (p[:, 1] - m.Z0) / m.G; j, i = u.astype(int), v.astype(int); u, v = u - j, v - i; a, b, c, d = m.H[i, j], m.H[i, j + 1], m.H[i + 1, j], m.H[i + 1, j + 1]
    return np.where(u + v <= 1, a + (b - a) * u + (c - a) * v, d + (c - d) * (1 - u) + (b - d) * (1 - v))
def _muro_v(m, u): return min(float(UV(p)[1]) for p in np.array(LineString([P(u, -20), P(u, 0)]).intersection(_contorno(m)).coords))       # face de fora do muro poente
def _tira(m, a, b): return float(_chao(m, [P(u, v) for u in np.arange(a[0], b[0] + .01, .15) for v in np.arange(a[1], b[1] + .01, .15)]).max())       # terreno mais alto num retangulo
# ---------------------------------------------------------------- pecas
def _b(m, r, u0, u1, v0, v1, o0, o1, cor, faces='fcted', camada='muro_reboco', limpo_=.1):
    """Caixa de reboco ou betao, que se ve de longe e trava os carros."""
    B = m.chunks[m.cid(*(r.a + r.t * (u0 + u1) / 2))][camada]; p = r.p; w, h, d = u1 - u0, v1 - v0, o1 - o0; c = (*cor, limpo_)
    F = dict(f=((u0, v0, o1), (u1, v0, o1), (u1, v1, o1), (u0, v1, o1), (0, 0, 1), w, h), t=((u1, v0, o0), (u0, v0, o0), (u0, v1, o0), (u1, v1, o0), (0, 0, -1), w, h), c=((u0, v1, o1), (u1, v1, o1), (u1, v1, o0), (u0, v1, o0), (0, 1, 0), w, d), b=((u0, v0, o0), (u1, v0, o0), (u1, v0, o1), (u0, v0, o1), (0, -1, 0), w, d), e=((u0, v0, o0), (u0, v0, o1), (u0, v1, o1), (u0, v1, o0), (-1, 0, 0), d, h), d=((u1, v0, o1), (u1, v0, o0), (u1, v1, o0), (u1, v1, o1), (1, 0, 0), d, h))
    for f in faces: q = F[f]; a, b = q[5:]; face(B, [p(*k) for k in q[:4]], r.d3(*q[4]), c, ((0, .7), (a, .7), (a, b + .7), (0, b + .7)))
def _D(m, r, u=0): return m.chunks[m.cid(*(r.a + r.t * u))]['detalhe']
def _liso(m, g, y, cor, camada='detalhe'):
    """Poligono de nivel."""
    for q in m.polys(g):
        v, t = m.tri2d(q); c = q.centroid
        if len(t): m.chunks[m.cid(c.x, c.y)][camada].add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1, 0), v, 0, (*cor, .1), m.up(v, t))
FUNDOS = ((.86, .86, .84), (.10, .20, .50), (.86, .86, .84), (.80, .66, .30), (.12, .34, .20), (.86, .86, .84), (.62, .10, .10), (.10, .11, .13), (.16, .46, .70), (.86, .86, .84))
def _painel(m, r, u0, u1, v0, v1, o, k):
    """Painel de publicidade inventado: fundo, risca, um quadrado e linhas de texto a fingir."""
    D = _D(m, r, (u0 + u1) / 2); f = FUNDOS[k % len(FUNDOS)]; e = sum(f) > 1.8; a = ((.10, .22, .55), (.70, .12, .10), (.10, .42, .24))[k % 3] if e else (.90, .90, .88); w, h = u1 - u0, v1 - v0; caixa(D, r, u0, u1, v0, v1, o, o + .02, f, .1, 'f')
    s = h * .55; x = u0 + w * .06; caixa(D, r, x, x + s, v0 + h * .22, v0 + h * .22 + s, o + .02, o + .026, a, .1, 'f'); x += s + w * .06
    for j, c in ((.60, .92), (.40, .75), (.24, .55)): caixa(D, r, x, x + (u1 - w * .05 - x) * c, v0 + h * j, v0 + h * (j + (.17 if j == .60 else .08)), o + .02, o + .026, a if j == .60 else tuple(np.array(a) * .5 + np.array(f) * .5), .1, 'f')
LET = {'A': [((0, 0), (0, .8), (.15, 1), (.42, 1), (.57, .8), (.57, 0)), ((0, .42), (.57, .42))], 'D': [((0, 0), (0, 1), (.38, 1), (.57, .82), (.57, .18), (.38, 0), (0, 0))], 'C': [((.57, .75), (.57, .85), (.42, 1), (.15, 1), (0, .85), (0, .15), (.15, 0), (.42, 0), (.57, .15), (.57, .25))], 'L': [((0, 1), (0, 0), (.52, 0))],
    'O': [((.15, 0), (0, .15), (0, .85), (.15, 1), (.42, 1), (.57, .85), (.57, .15), (.42, 0), (.15, 0))], 'B': [((0, 0), (0, 1), (.38, 1), (.52, .88), (.52, .64), (.4, .52), (0, .52)), ((.4, .52), (.57, .38), (.57, .14), (.42, 0), (0, 0))], '.': [((.06, .1), (.12, .1))]}
def _letra(m, r, ch, h, cor, v0, til=False):
    D = _D(m, r); g = [LineString([(x * h, z * h) for x, z in l]).buffer(.085 * h, cap_style=2 if ch != '.' else 1, join_style=2) for l in LET[ch]]; g += [LineString([(.08 * h, 1.2 * h), (.2 * h, 1.3 * h), (.36 * h, 1.2 * h), (.48 * h, 1.3 * h)]).buffer(.05 * h, cap_style=2)] if til else []
    for q in m.polys(shapely.union_all(g)):
        v, t = m.tri2d(q)
        for a in t.reshape(-1, 3): face(D, [r.p(v[i][0], v0 + v[i][1], .03) for i in (a[0], a[1], a[2], a[2])], r.d3(0, 0, 1), (*cor, .1))
def _luz(m, p, alvo, h=19.):
    """Poste de iluminacao com escada e duas filas de projetores."""
    B = m.chunks[m.cid(*p)]['rail']; y = Y0 - .5; A = (.60, .63, .65); tubo(B, *p, y, y + h * .5, .21, A, .4, 8); tubo(B, *p, y + h * .5, y + h, .14, A, .4, 8); d = np.asarray(alvo) - p; d = d / np.linalg.norm(d); t = np.array([-d[1], d[0]]); r = lado(p - t * 1.5, p + t * 1.5, y + h, d)
    for v in (-1.1, 0.): caixa(B, r, 0, 3, v - .06, v + .06, -.06, .06, A, .4, 'ftcb'); [caixa(B, r, k, k + .62, v + .06, v + .56, .02, .3, (.80, .82, .82), .7, 'ftcbed') for k in (.05, .8, 1.58, 2.33)]
    e = Ref(p - t * .2, p + t * .2, y); [caixa(_D(m, e), e, .02, .38, v, v + .04, -.3, -.24, A, .4, 'ftc') for v in np.arange(2.6, h - 1, .6)]
def _corrimao(m, a, b, y, h=1.):
    r = Ref(a, b, y); D = _D(m, r, r.L / 2); n = max(1, round(r.L / 1.6)); [caixa(D, r, 0, r.L, v, v + .05, -.025, .025, AZUL2, .4, 'ftcb') for v in (h - .05, h * .5)]; [caixa(D, r, u - .025, u + .025, 0, h, -.025, .025, AZUL2, .4, 'fted') for u in np.linspace(.03, r.L - .03, n + 1)]
def _rede(m, r, h0, h1, h=1.9):
    """Rede alta com postes azuis, por cima do muro."""
    D = _D(m, r, r.L / 2); B = m.chunks[m.cid(*(r.a + r.t * r.L / 2))]['gradil']; c = (.16, .34, .56); tubo(D, *r.a, h0 - .1, h0 + h, .03, c, .1, 5)
    for y in (.04, h - .04): face(D, [r.p(0, h0 + y - .025, 0), r.p(r.L, h1 + y - .025, 0), r.p(r.L, h1 + y + .025, 0), r.p(0, h0 + y + .025, 0)], r.d3(0, 0, 1), (*c, .1))
    for g in (1, -1): face(B, [r.p(0, h0, 0), r.p(r.L, h1, 0), r.p(r.L, h1 + h, 0), r.p(0, h0 + h, 0)], r.d3(0, 0, g), (.70, .74, .78, 1), ((0, 0), (r.L * 1.2, 0), (r.L * 1.2, 1), (0, 1)))
def _abrigo(m, u0, u1, v, vira, cor=AZUL2, telha=(.70, .76, .80)):
    """Banco de suplentes coberto."""
    r = lado(P(u0, v), P(u1, v), Y0, E * vira); D = _D(m, r, r.L / 2); caixa(D, r, 0, r.L, 0, 1.9, -1.2, -1.15, telha, .9, 'ft'); caixa(D, r, -.05, r.L + .05, 1.9, 1.97, -1.25, .25, telha, .4, 'ftcbed'); [caixa(D, r, u, u + .06, 0, 1.95, o, o + .06, cor, .4, 'fted') for u in np.linspace(0, r.L - .06, 4) for o in (-1.2, .1)]
    for u in np.arange(.4, r.L - .6, .62): caixa(D, r, u, u + .48, .36, .44, -.95, -.5, AZUL, .2, 'fcb'); caixa(D, r, u, u + .48, .44, .82, -1.0, -.94, AZUL, .2, 'fct')
# ---------------------------------------------------------------- muros
def _muros(m, C, rua, natural):
    """Muros a volta: blocos de cimento a norte e a poente, brancos com faixas azuis a nascente e a sul."""
    c = np.array(shapely.geometry.polygon.orient(C, 1).exterior.coords); k = int(np.argmin(np.hypot(*(c[:-1] - X((-1628.5, 1463.9))[0]).T))); c = np.r_[c[:-1][k:], c[:-1][:k + 1]]; L = LineString(c); N = int(L.length); S = np.linspace(0, L.length, N + 1); pt = lambda s: np.array(L.interpolate(s % L.length).coords[0]); A = np.array([pt(s) for s in S])
    if UV(pt(30))[1] < UV(pt(0))[1]: raise ValueError('sentido do muro do estadio')
    d = np.array([pt(s + .4) - pt(s - .4) for s in S]); n = np.c_[d[:, 1], -d[:, 0]]; n /= np.hypot(*n.T)[:, None]; n = n if not C.contains(Point(A[N // 3] + n[N // 3] * .5)) else -n
    rh = rua(A + n * 1.1); u, v = UV(A); branco = (v > 52.5) | (u > 100) & (v > 6)
    bancada = (v < -5) & (u > 24) & (u < 108.5); topo = np.where(branco, rh + 2.5, np.where(bancada, rh + 3.2, np.where(u > 100, rh + 2.8, np.maximum(Y0 + .6, rh + 2.))))
    topo = np.where((u < 9) & (v > 66), np.maximum(topo, Y0 + 2.6), topo); topo = np.where((u > 108) & (v > 58), topo + .7, topo); q = np.arange(-7, 8); g = np.exp(-(q / 2.6) ** 2); g /= g.sum(); topo = np.convolve(np.r_[topo[-8:-1], topo, topo[1:8]], g, 'valid')[:N + 1]
    perto = lambda x, z: float(L.project(Point(X((x, z))[0]))); s_uv = lambda u_, v_: float(L.project(Point(P(u_, v_))))
    ga = s_uv(PORTAO_U[0], 85), s_uv(PORTAO_U[1], 85); ab = (min(ga), max(ga)); letras_fim = perto(-1569.5, 1576.5); letras_ini = letras_fim + 11.5       # texto na curva sudeste, de poente para nascente
    marcas = [(s0, s0 + 2.4) for s0 in np.arange(3, L.length, 13.6)]; marcas = [(a, b) for a, b in marcas if not (a < letras_ini + .5 and b > letras_fim - .5) and not (a < ab[1] + 6.5 and b > ab[0] - 6)] + [(ab[1] + 5.2, ab[1] + 7.4), (letras_fim - 3.2, letras_fim - .8)]
    cortes = np.unique(np.round(np.r_[np.arange(0, L.length, 2.6), L.length, [s for q in marcas for s in q], ab], 2)); cortes = cortes[(cortes >= 0) & (cortes <= L.length)]; f = lambda y, s: float(np.interp(s, S, y))
    wn = lambda s: np.array([np.interp(s, S, n[:, 0]), np.interp(s, S, n[:, 1])])
    for s0, s1 in zip(cortes[:-1], cortes[1:]):
        if s1 - s0 < .06: continue
        md = (s0 + s1) / 2
        if ab[0] <= md <= ab[1]: continue
        a, b, w = pt(s0), pt(s1), wn(md); a, b = a - wn(s0) * .12, b - wn(s1) * .12; ya, yb = f(topo, s0), f(topo, s1); u_, v_ = UV((a + b) / 2); br = v_ > 52.5 or u_ > 100 and v_ > 6; base = min(f(rh, s0), f(rh, s1), float(m.bil(m.H, *[np.array([z]) for z in (a + b) / 2 - w * .6])[0])) - .5
        cor = AZUL2 if br and any(x <= md <= y for x, y in marcas) else SUJO if br else BLOCO; murete(m, a, b, base, ya, yb, cor, .24)
        if br: continue
        r = lado(a, b, 0, w); D = _D(m, r, r.L / 2); h0, h1 = (ya, yb) if np.allclose(r.a, a) else (yb, ya); lo = min(f(rh, s0), f(rh, s1)); hi = min(ya, yb) - .28; J = (.33, .33, .32)       # juntas dos blocos
        for i, y in enumerate(np.arange(lo + .1, hi, .25)): caixa(D, r, 0, r.L, y, y + .018, .12, .126, J, 0, 'f'); [caixa(D, r, x, x + .016, y, min(y + .25, hi), .12, .126, J, 0, 'f') for x in np.arange(.25 + .5 * (i % 2), r.L, 1.)]
        face(D, [r.p(0, h0 - .26, .125), r.p(r.L, h1 - .26, .125), r.p(r.L, h1, .125), r.p(0, h0, .125)], r.d3(0, 0, 1), (.46, .46, .44, 0))
        if int(s0 / 5.2) != int(s1 / 5.2): caixa(D, r, r.L - .34, r.L, lo - .2, min(ya, yb), .12, .15, (.60, .60, .58), 0, 'fed')
        if v_ < -5 and 24 < u_ < 108.5:       # chapa entre o muro e a cobertura
            t = Y0 + 6.55; k0, k1 = h0 + .12, h1 + .12
            if t - max(k0, k1) > .35: B = m.chunks[m.cid(*((a + b) / 2))]['muro_reboco']; [face(B, [r.p(0, k0, .02 * g_), r.p(r.L, k1, .02 * g_), r.p(r.L, t, .02 * g_), r.p(0, t, .02 * g_)], r.d3(0, 0, g_), (.66, .68, .69, .1), ((0, 1), (r.L, 1), (r.L, 3), (0, 3))) for g_ in (1, -1)]; [caixa(D, r, x, x + .05, max(k0, k1), t, .02, .05, (.60, .62, .63), .4, 'fed') for x in np.arange(.1, r.L, .32)]
        elif v_ < -5 and u_ < 24 or u_ < 0: _rede(m, r, h0, h1)
    # portoes: chapa azul encostada ao muro, com ombreiras e pala
    def porta(s, w, h, pala=0, o=.13, gomos=2):
        a, b = pt(s - w / 2), pt(s + w / 2); y = max(float(rua(np.array([a + wn(s) * .7]))[0]), float(rua(np.array([b + wn(s) * .7]))[0])) + .1; r = lado(a - wn(s) * .12, b - wn(s) * .12, y, wn(s)); D = _D(m, r); caixa(D, r, -.12, r.L + .12, -.5, h + .1, o - .02, o + .02, BRANCO, .1, 'fced'); caixa(D, r, 0, r.L, -.4, h, o + .02, o + .05, AZUL, .1, 'fced')
        [caixa(D, r, r.L * k / gomos - .015, r.L * k / gomos + .015, 0, h, o + .05, o + .06, AZUL3, .2, 'f') for k in range(1, gomos)]; [caixa(D, r, 0, r.L, h * k, h * k + .02, o + .05, o + .06, AZUL3, .2, 'f') for k in (.33, .66)]
        if pala: caixa(D, r, -.5, r.L + .5, h + .12, h + .3, 0, pala, CIM, 0, 'fcbed')
        return r
    porta(perto(-1630.4, 1464.5), 3.7, 2.9, .9, gomos=4); r = porta(s_uv(10.2, 85), 1.5, 2.1, .8); _placa(m, *r.p(r.L / 2, 2.62, .25), r.n, 1.7, .24, 'A.D.C. LOBÃO', BRANCO, AZUL3); porta(ab[1] + 3.6, 1.0, 2.1); porta(perto(-1635.5, 1598.4), 4., 2.5, gomos=4)
    s = ab[0] - 1.2; r = lado(pt(s - .9), pt(s + .9), f(rh, s), wn(s)); _placa(m, *r.p(r.L / 2, 1.95, .06), r.n, 1.5, .26, 'BILHETEIRA', BRANCO, AZUL2); [caixa(_D(m, r), r, x, x + .4, 1.2, 1.32, .0, .02, (.10, .10, .11), .1, 'f') for x in (.35, 1.05)]
    for s, sg in ((ab[0], 1), (ab[1], -1)):       # folhas do portao grande, abertas para dentro
        a = pt(s) - wn(s) * .2; y = float(m.bil(m.H, *[np.array([z]) for z in a])[0]) + .08; r = Ref(a, a - wn(s) * 2.5, y); B = m.chunks[m.cid(*a)]['mobil']; caixa(B, r, 0, r.L, .05, 2.6, -.04, .04, AZUL, .1, 'ftced'); [caixa(B, r, r.L * k, r.L * k + .03, .05, 2.6, -.05, .05, AZUL3, .2, 'ft') for k in (.25, .5, .75)]
    s = letras_ini; h = 1.3       # A.D.C. LOBAO pintado na curva
    for k, ch in enumerate('A.D.C.LOBAO'):
        w = {'.': .24, 'L': .58}.get(ch, .62) * h; a, b = pt(s), pt(s - w); r = lado(a, b, f(rh, s - w / 2) + .95, wn(s - w / 2)); r = r if np.allclose(r.a, a) else Ref(a, b, r.y); _letra(m, r, ch, h, AZUL, 0, k == 9); s -= w + .2 * h
    return lambda p: f(topo, float(L.project(Point(p))))
# ---------------------------------------------------------------- bancadas
def _coberta(m, topo):
    """Bancada poente: murete com publicidade, cinco filas de cadeiras azuis, pilares azuis e cobertura de chapa."""
    U = np.linspace(24, 108, 7); rng = np.random.default_rng(12); VER, PRE = (.66, .08, .08), (.07, .07, .08)
    for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
        r = lado(P(a, 0), P(b, 0), Y0, E); L = r.L; D = _D(m, r, L / 2); W = m.chunks[m.cid(*(r.a + r.t * L / 2))]['rail']
        _b(m, r, 0, L, -.3, .95, -1.4, -1.2, BRANCO, 'ftc'); [_painel(m, r, x + .15, x + 4.45, .12, .85, -1.2, int(rng.integers(10))) for x in np.arange(0, L - 4, 4.66)]; _b(m, r, 0, L, 0, .12, -2.9, -1.4, CIM, 'c')
        for k in range(5): _b(m, r, 0, L, .12 + .43 * k, .55 + .43 * k, -3.7 - .8 * k, -2.9 - .8 * k, BRANCO if k % 2 else CIM, 'fc')
        _b(m, r, 0, L, 0, 2.3, -9.2, -6.9, CIM, 'c')
        for x in (0, L / 2):       # degrau de betao encostado ao muro, por cima da terra da rua
            k0, k1 = sorted(float(UV(r.p(x + e, 0, 0)[::2])[0]) for e in (0, L / 2)); v0 = min(_muro_v(m, k0), _muro_v(m, k1)) + .2; h = _tira(m, (k0, v0), (k1, -8.3)) - Y0 + .06
            if h > 2.3: _b(m, r, x, x + L / 2, 2.3, h, v0, -8.3, CIM, 'fced')
        for k in range(5):
            y, o = .55 + .43 * k, -3.5 - .8 * k
            for u in np.arange(.5, L - .6, .56):
                if abs(u - L / 2) < .7: continue       # escada a meio
                face(D, [r.p(u, y + .36, o + .4), r.p(u + .46, y + .36, o + .4), r.p(u + .46, y + .34, o), r.p(u, y + .34, o)], r.d3(0, 1, 0), (*AZUL, .2)); face(D, [r.p(u, y, o + .4), r.p(u + .46, y, o + .4), r.p(u + .46, y + .36, o + .4), r.p(u, y + .36, o + .4)], r.d3(0, 0, 1), (*AZUL3, .2)); face(D, [r.p(u, y + .34, o), r.p(u + .46, y + .34, o), r.p(u + .46, y + .72, o - .06), r.p(u, y + .72, o - .06)], r.d3(0, .1, 1), (*AZUL, .2))
        atras = -9.95 if topo(P((a + b) / 2, -9.2)) < Y0 + 6.5 else -8.9; g = .8 / 9.95; T_ = m.chunks[m.cid(*(r.a + r.t * L / 2))]; f = lambda o: 6.1 - o * g       # agua a cair para o campo
        face(T_['cobertura'], [r.p(0, f(0) + .06, .1), r.p(L, f(0) + .06, .1), r.p(L, f(atras) + .06, atras), r.p(0, f(atras) + .06, atras)], r.d3(0, 1, .08), (.74, .76, .77, .1), ((0, 0), (L, 0), (L, 10), (0, 10)))
        face(W, [r.p(0, f(0), .1), r.p(L, f(0), .1), r.p(L, f(atras), atras), r.p(0, f(atras), atras)], r.d3(0, -1, -.08), (.15, .17, .18, .1)); [caixa(D, r, 0, L, f(o) - .12, f(o), o - .05, o + .05, (.10, .12, .14), .2, 'fb') for o in (-2.5, -5, -7.5)]
        _b(m, r, 0, L, 5.75, 6.65, .1, .16, PRE, 'ftcb'); j = 0
        for x in np.arange(0, L - .1, 2.8): j += 1; c = VER if j % 2 else PRE; caixa(D, r, x + .02, x + 2.78, 5.8, 6.6, .16, .18, c, .1, 'f'); caixa(D, r, x + .35, x + 2.45, 6.05, 6.32, .18, .186, (.88, .88, .86), .1, 'f')
        for x in ((0, L) if i == 5 else (0,)) if np.allclose(r.a, P(a, 0)) else ((0, L) if i == 0 else (0,)):
            q = r.p(x, 0, -1.3); tubo(W, q[0], q[2], Y0, Y0 + 6.1, .1, AZUL2, .4, 8); e = Ref(r.a + r.t * x + r.n * .05, r.a + r.t * x + r.n * -8.6, Y0); caixa(W, e, 0, e.L, 5.72, 5.84, -.05, .05, (.12, .15, .18), .1, 'ftcb')
    e = lado(P(24, -1.4), P(24, -8.6), Y0, -T); _b(m, e, 0, e.L, 0, 6.2, -.1, 0, (.72, .74, .75), 'fted'); e = lado(P(108, -2.9), P(108, -8.6), Y0, T); _b(m, e, 0, e.L, -.2, 2.3, -.1, 0, BRANCO, 'fted')
def _topo_sul(m, C, topo, natural):
    """Bancada do topo sul, descoberta: degraus brancos com espelhos azuis, muro com pilares azuis e paineis."""
    V = np.linspace(1, 66, 6); u = 109.9; n = 10; k_ = 0; TOPO = .55 + .48 * (n - 1); hi = lambda v: _tira(m, (u + 6.6, v - 1.2), (u + 8.4, v + 1.2)) + .15 - Y0
    for a, b in zip(V[:-1], V[1:]):
        r = lado(P(u, a), P(u, b), Y0, -T); L = r.L; D = _D(m, r, L / 2); f = lambda x: UV(r.p(x, 0, 0)[::2])[1]; _b(m, r, 0, L, -.3, 1., -.2, 0, BRANCO, 'ftc')
        for x in np.arange(0, L - .1, L / 3): caixa(D, r, x + .06, x + L / 3 - .06, .1, .9, 0, .02, (.12, .13, .42), .1, 'f'); caixa(D, r, x + L / 3 * .22, x + L / 3 * .72, .42, .66, .02, .026, (.86, .86, .88), .1, 'f'); caixa(D, r, x + L / 3 * .3, x + L / 3 * .64, .26, .33, .02, .026, (.70, .72, .84), .1, 'f')
        for k in range(n): o = -.45 - .6 * k; y = .55 + .48 * k; _b(m, r, 0, L, y - .48, y, o - .6, o, AZUL, 'f'); _b(m, r, 0, L, y - .48, y, o - .6, o, BRANCO, 'c'); caixa(D, r, 0, L, y - .1, y + .004, o, o + .012, BRANCO, .1, 'f'); [caixa(D, r, x, x + .5, y - .1, y + .012, o - .12, o + .012, (.82, .66, .14), .1, 'fc') for x in (L * .5,)]
        _b(m, r, 0, L, 0, TOPO, -6.6, -.45 - .6 * n, CIM, 'c')
        for x in np.arange(0, L - .1, L / 3):       # muro de suporte, que acompanha a subida da rua
            w = L / 3; h = max(hi(f(x)), hi(f(x + w / 2)), hi(f(x + w)), TOPO + 1.1); _b(m, r, x, x + w, TOPO, h, -8.3, -6.6, BRANCO, 'fced'); caixa(D, r, x, x + .5, TOPO, h + .02, -6.6, -6.52, AZUL2, .1, 'fced'); al = min(h - TOPO - .15, 1.7); _painel(m, r, x + .8, x + w - .3, h - al - .05, h - .05, -6.6, k_ * 3 + 2); k_ += 1
    e = lado(P(u, 1), P(u + 7.1, 1), Y0, -E); _b(m, e, 0, e.L, 0, TOPO, -.12, 0, BRANCO, 'fce'); e = lado(P(u, 66), P(u + 8.2, 66), Y0, E); _b(m, e, 0, e.L, 0, TOPO + .3, -.12, .1, BRANCO, 'fcted')
    r = lado(P(u, -7.5), P(u, 1), Y0, -T); _b(m, r, 0, r.L, 0, 2.3, -2.2, 0, BRANCO, 'fc'); _b(m, r, 0, r.L, 2.3, TOPO, -9.4, -2.2, CIM, 'fc')
    r = lado(P(u, -10.4), P(u, 1), Y0, -T); f = lambda x: UV(r.p(x, 0, 0)[::2])[1]; w = r.L / 4; [_b(m, r, w * k, w * (k + 1), TOPO, max(hi(f(w * (k + e))) for e in (0, .5, 1)), -8.6, -6.6, BLOCO, 'fced') for k in range(4)]
# ---------------------------------------------------------------- edificios
def _edificios(m, C, topo):
    # bar e sede, no canto nordeste: paredes viradas ao patio, laje e pala de chapa com mesas
    g = BAR.intersection(C.buffer(-.2)); y = float(_patio(-2)); alto = Y0 + 2.45; c = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]; B = m.chunks[m.cid(*g.centroid.coords[0])]; m.wall_ring(B, 'muro_reboco', c, y - 1, alto, BRANCO, .1, y); m.bairros._plano(m, B, g.buffer(.15, join_style=2).intersection(C.buffer(-.15)), alto + .05, CINZ)
    A = [P(-1.6, 69.6), P(3, 76.9), P(6.8, 80.4), P(8.2, 84.2)]; sul = P(20, 70) - P(0, 76)
    for i, (a, b) in enumerate(zip(A[:-1], A[1:])):
        r = lado(a, b, float(_patio(3)), sul); D = _D(m, r); caixa(D, r, 0, r.L, 0, .9, 0, .03, AZUL, .1, 'fc')
        if i == 0: caixa(D, r, 1.2, 2.3, 0, 2.1, .03, .06, (.62, .64, .65), .1, 'fced'); caixa(D, r, 1.3, 2.2, .1, 2., .06, .065, (.07, .09, .11), .9, 'f'); caixa(D, r, 3.2, 7., .95, 2.1, .03, .06, (.62, .64, .65), .1, 'fced'); caixa(D, r, 3.3, 6.9, 1.05, 2., .06, .065, (.07, .09, .11), .9, 'f'); caixa(D, r, 3., 7.2, .9, .97, 0, .4, (.45, .45, .44), .1, 'fcbed')
        elif i == 1: caixa(D, r, 1.5, 2.5, 0, 2.1, .03, .06, AZUL3, .2, 'fced'); caixa(D, r, 3.2, 4.4, 1.1, 2., .03, .05, (.07, .09, .11), .9, 'f')
    r = lado(A[0], A[1], float(_patio(3)), sul); D = _D(m, r, r.L / 2); q = [r.p(-.2, 2.55, 0), r.p(r.L + .2, 2.55, 0), r.p(r.L + .2, 2.3, 3.4), r.p(-.2, 2.3, 3.4)]; [face(D, q, r.d3(0, s, .07), (.62, .66, .70, .6)) for s in (1, -1)]; [caixa(D, r, x, x + .07, 0, 2.32, 3.25, 3.32, AZUL2, .1, 'fted') for x in np.linspace(0, r.L, 4)]; _placa(m, *r.p(r.L / 2, 2.05 + .75, .12), r.n, 1.6, .42, 'BAR', AZUL3, (.95, .95, .95))
    for u, v in ((10.5, 71.2), (11, 74.6), (9.9, 78.), (5.4, 71)):       # mesas e cadeiras pretas da esplanada
        a = P(u, v); y = float(m.bil(m.H, *[np.array([z]) for z in a])[0]) + .05; r = Ref(a - T * .4, a + T * .4, y); D = _D(m, r); PT = (.06, .06, .065); caixa(D, r, 0, .8, .70, .74, -.4, .4, (.16, .16, .17), .1, 'ftcbed'); caixa(D, r, .37, .43, 0, .7, -.03, .03, PT, .2, 'fted')
        for x, k in ((-.75, -.75), (1.1, 1.51)): caixa(D, r, x, x + .45, .40, .44, -.22, .22, PT, .2, 'ftcbed'); caixa(D, r, k, k + .04, 0, .85, -.22, .22, PT, .2, 'fted')
    # balnearios, um piso com cobertura plana
    u0, u1, v0, v1 = BAL; g = R(u0, u1, v0, v1).intersection(C.buffer(-1.1)); g = max(m.polys(g), key=lambda q: q.area); H = Y0 + 3.4; c = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]; B = m.chunks[m.cid(*g.centroid.coords[0])]; m.wall_ring(B, 'muro_reboco', c, Y0 - .6, H, BRANCO, .1, Y0); m.bairros._plano(m, B, g, H - .15, (.46, .47, .47))
    for a, b in ((u0, (u0 + u1) / 2), ((u0 + u1) / 2, u1)):
        r = lado(P(a, v0), P(b, v0), Y0, -E); L = r.L; D = _D(m, r, L / 2); caixa(D, r, 0, L, 0, 1., 0, .03, AZUL, .1, 'fc'); caixa(D, r, 0, L, 3.05, 3.4, 0, .5, BRANCO, .1, 'fcb')
        for x in np.arange(1.6, L - 3, 5.2): caixa(D, r, x, x + 1., .02, 2.1, .03, .06, AZUL2, .1, 'fced'); caixa(D, r, x + 1.8, x + 3.9, 1.75, 2.45, .03, .05, (.62, .64, .65), .1, 'fced'); caixa(D, r, x + 1.88, x + 3.82, 1.82, 2.38, .05, .055, (.08, .10, .12), .9, 'f')
        _painel(m, r, L * .5 - 2.2, L * .5 + 1.6, 2.5, 3.0, .03, 8)
    r = lado(P(u0, v0), P(u0, v1 - .4), Y0, -T); D = _D(m, r); caixa(D, r, 0, r.L, 0, 1., 0, .03, AZUL, .1, 'fc'); caixa(D, r, 1.2, 2.3, 0, 2.1, .03, .06, AZUL2, .1, 'fced'); caixa(D, r, 3.4, 6., 1.2, 2.2, .03, .05, (.08, .10, .12), .9, 'f')
    for a, b in ((P(20.4, 71.8), P(20.6, 80.)), (P(20.4, 71.8), P(38, 71.8))):       # muretes brancos com corrimao azul
        n = max(1, round(math.dist(a, b) / 9)); K = [a + (b - a) * k / n for k in range(n + 1)]
        for p, q in zip(K[:-1], K[1:]): r = Ref(p, q, Y0); _b(m, r, 0, r.L, -.2, .55, -.1, .1, BRANCO, 'ftced'); _corrimao(m, p, q, Y0 + .55, .65)
    g = R(69.2, 75.4, 77., 81.8); y = max(float(m.bil(m.H, *[np.array([z]) for z in p])[0]) for p in np.array(g.exterior.coords)[:-1]) + .1; c = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]; m.wall_ring(B, 'muro_reboco', c, Y0 - .5, max(y, Y0) + 2.4, BRANCO, .1, y); m.bairros._plano(m, B, g, max(y, Y0) + 2.4, (.86, .87, .87))       # arrecadacao branca
def _marcacoes(m):
    a, b, c, d = 4.5, 105.2, 2.3, 65.7; L, W = b - a, d - c; Q = lambda s, t: P(a + s, c + t); l = [LineString([Q(0, 0), Q(L, 0), Q(L, W), Q(0, W), Q(0, 0)]), LineString([Q(L / 2, 0), Q(L / 2, W)]), Point(Q(L / 2, W / 2)).buffer(9.15, quad_segs=9).exterior]; la = []
    for z in (0, 1):
        x = (lambda s: s) if z == 0 else (lambda s: L - s)
        for p, w in ((16.5, 40.3), (5.5, 18.3)): l.append(LineString([Q(x(0), W / 2 - w / 2), Q(x(p), W / 2 - w / 2), Q(x(p), W / 2 + w / 2), Q(x(0), W / 2 + w / 2)]))
        l.append(Point(Q(x(11), W / 2)).buffer(9.15, quad_segs=9).exterior.difference(Polygon([Q(x(-9), -9), Q(x(16.5), -9), Q(x(16.5), W + 9), Q(x(-9), W + 9)]))); l.append(LineString([Q(x(10.9), W / 2), Q(x(11.1), W / 2)]))
        o = (lambda s, t: Q(x(3.5 + s), 1.5 + t)); la += [LineString([o(0, 0), o(44, 0), o(44, W - 3), o(0, W - 3), o(0, 0)]), LineString([o(0, W / 2 - 1.5), o(44, W / 2 - 1.5)]), Point(o(22, W / 2 - 1.5)).buffer(6, quad_segs=7).exterior]       # os dois campos de sete, atravessados
        la += [LineString([o(10, e), o(10, abs(e - 9)), o(34, abs(e - 9)), o(34, e)]) if e == 0 else LineString([o(10, e), o(10, e - 9), o(34, e - 9), o(34, e)]) for e in (0, W - 3)]
    for i in range(12): _liso(m, R(109.4 * i / 12, 109.4 * (i + 1) / 12, 0, 68), Y0 + .03, tuple(np.array(RELVA) * (1.05 if i % 2 else .95)))
    _liso(m, FAIXA, Y0 + .03, RELVA); lb = shapely.union_all([q.buffer(.06, cap_style=2) for q in l])
    for g, cor, y in ((shapely.union_all([q.buffer(.045, cap_style=2) for q in la]).difference(lb), LARANJA, .05), (lb, LINHA, .055)):       # em partes, para cada bloco do mapa ter as suas
        for k in range(8): _liso(m, g.intersection(R(k * 13.7, (k + 1) * 13.7, -1, 69)), Y0 + y, cor)
    for s, e in ((0, T), (L, -T)): desporto._baliza(m, Q(s, W / 2), e, Y0 + .04, (.90, .90, .90), 7.32, 2.44)
    for u, e in ((79.5, T), (106.5, -T)): desporto._baliza(m, P(u, 72), e, Y0 + .04, (.90, .90, .90), 3., 2.)
def exteriores(m, CHAO):
    if not feito(m): return
    C = _contorno(m); w = C.buffer(12).bounds; H0 = m.H.copy(); rua = lambda p: m.bil(H0, np.asarray(p, float)[:, 0], np.asarray(p, float)[:, 1]); _terreno(m, C); topo = _muros(m, C, rua, rua); _marcacoes(m); _coberta(m, topo); _topo_sul(m, C, topo, rua); _edificios(m, C, topo)
    # lajes de cimento a norte e a poente, por tras das balizas e ao lado da bancada
    dentro_ = C.buffer(-.1); _liso(m, R(-9, -.15, -12, 68.2).intersection(dentro_), Y0 + .1, CIM, 'cobertura'); _liso(m, R(-.15, 23.9, -12, -.15).intersection(dentro_), Y0 + .1, CIM, 'cobertura')
    r = lado(P(0, 0), P(0, 68), Y0, T); [_b(m, r, r.L * k / 6, r.L * (k + 1) / 6, -.2, .9, -.2, 0, BRANCO, 'ftced') for k in range(6)]; [_painel(m, r, x, x + 4.2, .1, .8, 0, int(x)) for x in np.arange(1, r.L - 5, 4.6)]; [_corrimao(m, r.a + r.t * r.L * k / 6 - r.n * .1, r.a + r.t * r.L * (k + 1) / 6 - r.n * .1, Y0 + .9, .35) for k in range(6)]
    r = lado(P(0, -.1), P(24, -.1), Y0, E); [_b(m, r, r.L * k / 2, r.L * (k + 1) / 2, -.2, .95, -.2, 0, BRANCO, 'ftced') for k in range(2)]; [_painel(m, r, x, x + 4.2, .12, .85, 0, int(x) + 3) for x in np.arange(.6, r.L - 4, 4.7)]
    for k in range(4): r = lado(P(2, -4.2 - k * .75), P(23.8, -4.2 - k * .75), Y0, E); _b(m, r, 0, r.L, .1 + .42 * k, .52 + .42 * k, -.75, 0, AZUL, 'f'); _b(m, r, 0, r.L, .1 + .42 * k, .52 + .42 * k, -.75, 0, BRANCO, 'ced')
    # vedacao nascente: rede e corrimao azul com paineis; aberta em frente ao portao
    j = 0
    for a, b in ((.3, PORTAO_U[0]), (PORTAO_U[1], 45), (45, 77.6)):
        r = lado(P(a, 68.2), P(b, 68.2), Y0, E); n = max(1, round(r.L / 3.1)); _corrimao(m, P(a, 68.2), P(b, 68.2), Y0 + .05, 1.1)
        for k in range(n):
            s = r.L / n; q = lado(P(a, 68.2), P(b, 68.2), Y0, -E); B = m.chunks[m.cid(*(r.a + r.t * s * (k + .5)))]['mobil']; caixa(B, r, k * s + .06, (k + 1) * s - .06, .12, 1., -.02, .02, (.11, .12, .13), .1, 'ftc')
            for e in (r, q): _painel(m, e, k * s + .08, (k + 1) * s - .08, .14, .98, .02, j)
            j += 1
    r = lado(P(68.8, 75.9), P(108.6, 75.9), Y0, -E); n = 8       # muro de suporte da encosta nascente
    for k in range(n):
        a, b = r.a + r.t * r.L * k / n, r.a + r.t * r.L * (k + 1) / n; h = [max(1.3, max(float(m.bil(m.H, *[np.array([z]) for z in p - r.n * o])[0]) for o in (.2, .8, 1.4)) - Y0 + .15) for p in (a, b)]; murete(m, a, b, Y0 - .4, Y0 + h[0], Y0 + h[1], BRANCO, .24); q = Ref(a, b, Y0); D = _D(m, q); face(D, [q.p(0, h[0] - .55, .13), q.p(q.L, h[1] - .55, .13), q.p(q.L, h[1] - .2, .13), q.p(0, h[0] - .2, .13)], q.d3(0, 0, 1), (*AZUL2, .1))
    r = lado(P(109.6, 66), P(109.6, 76), Y0, -T); _b(m, r, 0, r.L, -.3, max(1.4, max(float(m.bil(m.H, *[np.array([z]) for z in P(111, v)])[0]) for v in (68, 71, 75)) - Y0 + .2), -.24, 0, BRANCO, 'ftced')
    for a, b in ((28, 37), (71.5, 80.5)): _abrigo(m, a, b, .6, 1)
    _abrigo(m, 58, 67.5, 70.2, -1, BRANCO, (.86, .87, .87))
    meio = P(54, 34); [_luz(m, P(u, v), meio) for u, v in ((-.9, -1.4), (109.3, -.4), (-.9, 68.9), (109.2, 68.4))]
    patio = shapely.union_all([R(-7, 25.2, 68.3, 86), R(25.2, 77.6, 68.3, 76.3)]).intersection(C.buffer(.3)).difference(BAR); m.drape(patio, 'passeio', .05, attr=lambda v: np.c_[np.full(len(v), .5), np.zeros((len(v), 2)), np.ones(len(v))])
    m.OCUPADO += [C.difference(R(76, 112, 77, 90))]
