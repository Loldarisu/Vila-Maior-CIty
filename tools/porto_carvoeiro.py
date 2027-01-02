"""Porto Carvoeiro, em Canedo: largo, cais, marina, barcos, capela de Sao Lourenco e a descida da Rua do Rio Douro. Pedido e aprovado pelo dono do projeto (ponto 8, 29/12/2026). Chamado por bairros.py.
Real: ruas, casas, contorno do Douro (Overture/OpenStreetMap) e alturas do terreno. Visto no Street View de 2020 e 2025, so como referencia e sem copiar nada: piso, cores, muros, forma do cais, da marina e da capela.
Aproximado: medidas do cais e da marina (mais novos do que os dados abertos, feitos a olho), alturas, a planta da casa branca do largo e os barcos."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo
from referencias import X, _tampa, dentro
from gassamar import lado
from bar75 import _y, _anel, VIDRO
from gaeta import _macico, _pano, _moldura_janela
import muros
from canedo_sitios import _arco, _banco, _candeeiro

PEDRA, BETAO, LAJE, MAD, BR, ARDOSIA = (.66, .62, .54), (.60, .59, .56), (.74, .73, .70), (.20, .14, .10), (.86, .87, .87), (.13, .135, .15)
AGUA, YC, YL = 12., 14., 14.6       # nivel do rio (modelo de relevo), do cais e do largo junto a estrada
A_, B_, FIM, LG = X((1738, -4566), (1850, -4432), (1719, -4532), (1722, -4541)); U = (B_ - A_) / math.dist(A_, B_); V = np.array([U[1], -U[0]]); LC = math.dist(A_, B_); P = lambda s, o=0.: A_ + U * s + V * o       # s ao longo do cais, o para o rio
CAIS = Polygon([P(0), P(LC), P(LC - 3, -22), P(LC - 7, -25), P(150, -25), P(141, -21), P(136, -15), P(56, -15), P(44, -24), P(0, -24)])
LARGO = Polygon([*X((1716.5, -4549), (1711.5, -4540.5), (1716.5, -4530)), *X((1722.8, -4528.4), (1735.4, -4521.8), (1741.5, -4519.5), (1750, -4511)), P(56, -15), P(44, -24), P(0, -24)]).buffer(0)
MARGEM = [P(LC - 3, -15), P(LC), P(0), P(0, -20)]; alto = lambda o: YC + (YL - YC) * -max(min(o, 0), -25) / 24
BORDO = 2.7       # a laje do bordo tapa o talude que a malha do terreno faz junto a agua
CAPELA = Polygon(X((1695.8, -4551.9), (1686.3, -4559.6), (1683.2, -4555.8), (1692.7, -4548.2)))
CASAS = {'pc_capela': CAPELA}; NOMES = tuple(CASAS); ALDEIA = []; TUDO = box(*X((1590, -4640)).ravel(), *X((1860, -4350)).ravel())
MATA = box(*X((1000, -4900)).ravel(), *X((2400, -3760)).ravel())
VIELAS = ('Rua Capela de Carvoeiro', 'Rua da Bela Vista', 'Calçada da Praia')

VEREDAS = [LineString(X(*c)).buffer(w, cap_style=2) for w, c in ((1.5, ((1695.4, -4545.2), (1688, -4548.9), (1680.5, -4553.7), (1675.3, -4557.8), (1649.4, -4576.6), (1641.7, -4576.9))), (.9, ((1764.8, -4478.3), (1752.7, -4474.6), (1744.1, -4482), (1737, -4502.5), (1729.3, -4512.7), (1712.4, -4511.8), (1697.3, -4504.9), (1685, -4494.6))), (.9, ((1721.1, -4512.3), (1717.1, -4523.3), (1719.4, -4531.6))))]       # vielas so para peoes nos dados abertos

def feito(m): return dentro(m, CAIS.buffer(30))
def estradas(m, roads):
    ALDEIA.clear()
    if not feito(m): return
    for r in list(roads):
        d = np.hypot(*(r.xz - FIM).T)
        if r.name == 'Rua do Rio Douro' and d.min() < 3:
            i = int(np.argmin(abs((r.L - r.t if d[-1] < d[0] else r.t) - 185))); a, b = m.centro.bairros._parte(r, i); k = (a, b) if d[0] < d[-1] else (b, a); roads[roads.index(r)] = a; roads.append(b)
            k[0].w = k[0].wantes = 5.4; k[0].surf = 2; k[0].passeio = .1; k[0].marca = False; k[1].w = k[1].wantes = 6.2; ALDEIA.append(k[0])
        elif r.name in VIELAS and r.g.distance(Point(FIM)) < 130: r.w = r.wantes = min(r.w, 3.4); r.surf = 2; r.passeio = .1; ALDEIA.append(r)
def pavimento(m):
    if feito(m): m.RU[2] = shapely.union_all([m.RU[2], LARGO, *[g.difference(CAPELA.buffer(.3)) for g in VEREDAS]]).difference(shapely.union_all([m.RU[1], CAIS])).buffer(0)
def passeios(m): return Polygon()
def sem_passeio(): return shapely.union_all([LARGO.buffer(3), CAIS.buffer(2), *[r.g.buffer(9) for r in ALDEIA]])
def limpo(): return shapely.union_all([LARGO.buffer(1.5), CAIS.buffer(3), CAPELA.buffer(3), *[r.g.buffer(r.w / 2 + 2.6) for r in ALDEIA]])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, CAPELA.buffer(1), ((CAPELA, 'pc_capela', (70, 72, 78)),))
def mata(m, f, lc):
    """Nas encostas do Douro os dados abertos quase nao tem mata desenhada; junta-se a da cobertura do solo."""
    z = MATA.intersection(lc)
    if z.area > 1: z = z.difference(shapely.union_all([g for g, _ in m.load('water') if g.area > 2e4 and g.intersects(MATA)]).buffer(25))
    return shapely.union_all([f, z]) if z.area > 1 else f
def sem_agua(m, g): return g.difference(CAIS) if feito(m) else g
def relevo(m):
    """Rua do Rio Douro: as ultimas centenas de metros descem ate ao largo, que fica pouco acima da agua (o modelo de relevo, com pontos de 30 m, deixa-o 6 m alto demais). Largo e cais planos."""
    if not feito(m): return
    from scipy.interpolate import PchipInterpolator
    r = ALDEIA[0]; s = r.t if np.hypot(*(r.xz[0] - FIM)) < 3 else r.L - r.t; h = m.bil(m.H, *r.xz.T); o = np.argsort(s); s, h, xz = s[o], h[o], r.xz[o]
    f = PchipInterpolator([0, 20, 36, 60, 110, s[-1] - 4, s[-1]], [YL, YL, YL + .1, 16.6, 24.3, np.interp(s[-1] - 4, s, h), h[-1]]); L = LineString(xz); z = shapely.union_all([L.buffer(46), LARGO.buffer(30), CAIS.buffer(20)]); x0, z0, x1, z1 = z.bounds
    w = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; Q = np.stack([m.X[w], m.Z[w]], -1); q = shapely.points(Q); H = m.H[w].copy(); d = shapely.distance(L, q); u = shapely.line_locate_point(L, q); d_ = f(u) - np.interp(u, s, h)
    k = np.clip((46 - d) / 40, 0, 1); H += d_ * k * k * (3 - 2 * k); dl = shapely.distance(LARGO, q); dc = shapely.distance(CAIS, q); e = np.clip((Q - A_) @ V / -24, 0, 25 / 24); y = YC + (YL - YC) * e; jr = shapely.distance(L, q) < 3
    k = np.clip(1 - (np.minimum(dl, dc) - 2.6) / 9, 0, 1); k = k * k * (3 - 2 * k); H = np.where(jr & (np.minimum(dl, dc) > .1), H, H + (y - H) * k); a, o_ = (Q - A_) @ U, (Q - A_) @ V
    rio = (o_ > -BORDO) & (dc < 9) | (dc <= 0) & (shapely.distance(LineString(MARGEM), q) < BORDO); H = np.where((dc <= 0) & ~rio, H - .08, H); m.H[w] = np.where(rio, AGUA - 1.1, H)

# ---------------------------------------------------------------- edificios
def casa(m, g, qual): _capela(m)
def _capela(m):
    """Capela pequena de estilo gotico: parede em pedra escurecida, telhado de ardosia muito inclinado e, na frente, uma torre com quatro pinaculos e agulha."""
    c = _anel(CAPELA); B = m.chunks[m.cid(*CAPELA.centroid.coords[0])]; D = B['detalhe']; fr_ = max(range(4), key=lambda i: (Ref(c[i], c[(i + 1) % 4], 0).n[0]) - Ref(c[i], c[(i + 1) % 4], 0).L); y = max(_y(m, c[fr_]), _y(m, c[(fr_ + 1) % 4])) + .15; cor = (.62, .59, .52); m.wall_ring(B, 'muro_pedra', c, min(_y(m, p) for p in c) - 1.5, y + 4.4, cor, 1, y); m.gable(B, CAPELA, CAPELA.minimum_rotated_rectangle, y + 4.4, 1.15, .2, np.array(ARDOSIA), .3, cor, y, 'muro_pedra', .1)
    R = [Ref(c[i], c[(i + 1) % 4], y) for i in range(4)]; f = R[fr_]; L = f.L
    _arco(D, f, L / 2, 0, 1.9, 3.1, (.74, .71, .63), .03, 0); _arco(D, f, L / 2, 0, 1.4, 2.8, (.16, .20, .15), .05); _arco(D, f, L / 2, 4.6, .9, 1.5, VIDRO, .04, .8)
    for r in R:
        if r.L > 7: [(_arco(D, r, r.L * k, 1.3, 1., 2.3, (.74, .71, .63), .02, 0), _arco(D, r, r.L * k, 1.45, .7, 1.95, VIDRO, .04, .8)) for k in (.25, .5, .75)]; [caixa(D, r, r.L * k - .2, r.L * k + .2, -1.5, 3.7, 0, .4, cor, 0, 'fced') for k in (.03, .375, .625, .97)]
    p = f.a + f.t * L / 2 - f.n * 1.1; w = 1.15; q = lambda e: [p + f.t * a * e + f.n * b * e for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = _anel(Polygon(q(w))); m.wall_ring(B, 'muro_pedra', t, y + 4, y + 10.2, cor, 1, y); _tampa(m, D, t, y + 10.2, cor)
    for r in [Ref(t[i], t[(i + 1) % 4], y) for i in range(4)]: _arco(D, r, w, 7.4, .95, 2., (.07, .07, .08), .03); caixa(D, r, -.08, 2 * w + .08, 6.9, 7.1, 0, .1, (.72, .69, .61), 0); caixa(D, r, -.08, 2 * w + .08, 10., 10.25, 0, .12, (.72, .69, .61), 0)
    def agulha(c, y0, y1, e, n=8):
        k = np.arange(n + 1) * 2 * math.pi / n
        for a, b in zip(k[:-1], k[1:]): g = lambda i: (c[0] + e * math.cos(i), y0, c[1] + e * math.sin(i)); x = (a + b) / 2; face(D, [g(a), g(b), (c[0], y1, c[1]), (c[0], y1, c[1])], (math.cos(x), .3, math.sin(x)), (*ARDOSIA, .1))
    agulha(p, y + 10.2, y + 15., 1.05); [(tubo(D, *v, y + 10.2, y + 11.1, .14, cor, 0, 6), agulha(v, y + 11.1, y + 12.5, .2, 6)) for v in q(w - .08)]; tubo(D, *p, y + 14.9, y + 15.9, .03, (.1, .1, .1), .2, 4); r = Ref(p - f.t * .25, p + f.t * .25, y + 15.45); caixa(D, r, 0, .5, 0, .06, -.03, .03, (.1, .1, .1), .2)

# ---------------------------------------------------------------- cais e marina
def _cais(m):
    """Muro do cais ate ao fundo do rio e laje de bordo; o carro anda por cima dela."""
    c = [P(LC - 3, -15), P(LC), P(0), P(0, -24)]; F = CAIS.buffer(.12, join_style=2)
    for a, b in zip(c[:-1], c[1:]):
        L = math.dist(a, b); n = max(1, round(L / 9)); a, b = np.array(a), np.array(b)
        for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; _macico(m, p, q, AGUA - 2.2, YC, YC + (alto(-24) - YC) * (b @ V < a @ V - 20) * 0, BETAO, .3, 'muro_reboco', (False, False))
    for s in np.arange(-.2, LC, 8.):       # lajes de betao, um pouco inclinadas para o rio
        for o0, o1 in ((.2, -6), (-6, -15), (-15, -25.2)):
            for g in m.polys(Polygon([P(s, o0), P(s + 8, o0), P(s + 8, o1), P(s, o1)]).intersection(F)):
                if g.area > .05: v, k = m.tri2d(g); c = g.centroid; m.chunks[m.cid(c.x, c.y)]['muro_reboco'].add(np.c_[v[:, 0], [alto(float((p - A_) @ V)) + .02 for p in v], v[:, 1]], (0, 1, 0), v, 0, (*(LAJE if int(s / 8 + o1) % 2 else tuple(x * .96 for x in LAJE)), .1), m.up(v, k))
        r = lado(P(max(s, 0), .15), P(min(s + 8, LC), .15), YC, V); caixa(m.chunks[m.cid(*P(s + 4, -1))]['detalhe'], r, 0, r.L, -.34, .02, 0, .07, LAJE, 0, 'fcb')
    for s in np.arange(6, LC - 2, 12.): D = m.chunks[m.cid(*P(s, -.6))]['detalhe']; p = P(s, -.55); tubo(D, *p, YC, YC + .42, .13, (.12, .12, .13), .3, 8); tubo(D, *p, YC + .42, YC + .54, .2, (.12, .12, .13), .3, 8)       # cabecos de amarracao
    [_candeeiro(m, P(s, -13.6), 5.2, (.30, .31, .33)) for s in (66, 90, 114)]; _candeeiro(m, P(152, -23.6), 5.2, (.30, .31, .33)); [_banco(m, P(s, -13.), V) for s in (72, 96, 120)]
    l = LineString([P(58, -14.9), P(136, -14.9), P(141, -20.9), P(150, -24.9), P(LC - 7, -24.9), P(LC - 3.1, -22), P(LC - 3.1, -17)]); K = [np.array(l.interpolate(u).coords[0]) for u in np.linspace(0, l.length, 24)]       # muro baixo do lado da encosta; ao fundo o cais alarga para se dar a volta
    for a, b in zip(K[:-1], K[1:]): ya, yb = (alto(float((q - A_) @ V)) + .55 for q in (a, b)); _macico(m, a, b, YC - 1, ya, yb, PEDRA, .4, 'muro_pedra')
def _prancha(m, a, b, w, y, cor=(.33, .30, .27), aro=(.52, .53, .55)):
    a, b = np.asarray(a, float), np.asarray(b, float); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; r = Ref(a, b, y); caixa(D, r, 0, r.L, -.45, .0, -w / 2, w / 2, aro, .1, 'fted'); caixa(D, r, 0, r.L, .0, .03, -w / 2 + .08, w / 2 - .08, cor, 0, 'c'); [caixa(D, r, 0, r.L, 0, .05, o, o + .08, aro, .1, 'ftc') for o in (-w / 2, w / 2 - .08)]
    for u in np.arange(.5, r.L, .5): caixa(D, r, u - .012, u + .012, .031, .034, -w / 2 + .08, w / 2 - .08, (.12, .11, .10), 0, 'c')
def _passadico(m, a, b, ya, yb):
    """Passadico branco com guardas em trelica, do cais para o pontao."""
    a, b = np.asarray(a, float), np.asarray(b, float); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; r = Ref(a, b, 0); L = r.L; Y = lambda u: ya + (yb - ya) * u / L
    face(D, [r.p(0, ya, -.6), r.p(L, yb, -.6), r.p(L, yb, .6), r.p(0, ya, .6)], (0, 1, 0), (.42, .42, .42, .1))
    def vara(u0, v0, u1, v1, o): t = np.array([u1 - u0, v1 - v0]); t /= np.hypot(*t); n = np.array([-t[1], t[0]]) * .03; [face(D, [r.p(u0 - n[0], v0 - n[1], o), r.p(u1 - n[0], v1 - n[1], o), r.p(u1 + n[0], v1 + n[1], o), r.p(u0 + n[0], v0 + n[1], o)], r.d3(0, 0, g), (*BR, .3)) for g in (1, -1)]
    N = max(3, round(L / 1.2))
    for o in (-.6, .6):
        vara(0, ya, L, yb, o); vara(0, ya + 1, L, yb + 1, o)
        for i in range(N): u0, u1 = L * i / N, L * (i + 1) / N; vara(u0, Y(u0), u0, Y(u0) + 1, o); vara(*((u0, Y(u0), u1, Y(u1) + 1) if i % 2 else (u0, Y(u0) + 1, u1, Y(u1))), o)
def _marina(m):
    """Pontao comprido, paralelo ao cais, com seis bracos atravessados e estacas."""
    y = AGUA + .5; S = np.linspace(82, 150, 6); a = 9.
    for s, e in zip(S[:-1], S[1:]): _prancha(m, P(s, a), P(e, a), 2.2, y)
    for i, s in enumerate(S):
        _prancha(m, P(s, a + 1.1), P(s, a + 10), 1.3, y); D = m.chunks[m.cid(*P(s, a))]['detalhe']; [tubo(D, *P(s + .9, o), AGUA - 1.5, AGUA + 3., .16, (.34, .35, .36), .2, 8) for o in (a + 1.4, a + 9.7)]
    for s in (S[1] + 4, S[4] + 4): _passadico(m, P(s, -.3), P(s, a - 1.1), YC + .03, y + .04)
    for i, (s, o, t, cor) in enumerate(((86, 14.2, 'lancha', (.88, .89, .90)), (92.2, 14.6, 'bote', (.10, .17, .34)), (99.6, 14., 'lancha', (.12, .20, .38)), (113.4, 14.4, 'bote', (.19, .13, .09)), (120.6, 14.2, 'lancha', (.86, .86, .84)), (133.6, 14.4, 'lancha', (.42, .10, .09)), (146.6, 14.2, 'bote', (.70, .71, .70)))): _barco(m, P(s, o), V if i % 2 else -V, t, cor)
    for s, o, t, cor, g in ((30, 7, 'bote', (.15, .11, .08), .2), (48, 13, 'bote', (.16, .16, .17), -.4), (22, 26, 'lancha', (.84, .85, .86), .5), (66, 38, 'bote', (.10, .19, .36), 1.), (170, 22, 'lancha', (.80, .80, .78), .3)): _barco(m, P(s, o), U * math.cos(g) + V * math.sin(g), t, cor)       # fundeados ao largo
def _barco(m, p, d, tipo, cor):
    """Bote de madeira de proa e popa levantadas, ou lancha pequena com para-brisas e motor fora de borda."""
    D = m.chunks[m.cid(*p)]['detalhe']; d = np.asarray(d, float) / np.hypot(*d); n = np.array([-d[1], d[0]]); L, W = (5.6, .82) if tipo == 'bote' else (5.2, .95); k = np.linspace(-1, 1, 9); y = AGUA
    w = W * np.clip(1 - np.abs(k) ** 2.6, .04, 1) if tipo == 'bote' else W * np.where(k < 0, .92, np.clip(1 - np.abs(k) ** 2.4, .04, 1)); s = .38 + (.55 * np.abs(k) ** 3 if tipo == 'bote' else .28 + .3 * np.clip(k, 0, 1) ** 2); Q = lambda i, o, v: (lambda c: (c[0], y + v, c[1]))(p + d * k[i] * L / 2 + n * o); dentro_ = (.45, .35, .24) if tipo == 'bote' else (.80, .80, .78)
    for i in range(8):
        for g in (1, -1):
            f = np.array([n[0] * g, .25, n[1] * g]); face(D, [Q(i, g * w[i] * .72, -.25), Q(i + 1, g * w[i + 1] * .72, -.25), Q(i + 1, g * w[i + 1], s[i + 1]), Q(i, g * w[i], s[i])], f, (*cor, .35)); face(D, [Q(i, g * w[i] * .9, .1), Q(i + 1, g * w[i + 1] * .9, .1), Q(i + 1, g * w[i + 1], s[i + 1]), Q(i, g * w[i], s[i])], -f, (*dentro_, .1))
            face(D, [Q(i, g * w[i], s[i] + .02), Q(i + 1, g * w[i + 1], s[i + 1] + .02), Q(i + 1, g * w[i + 1] * .86, s[i + 1] + .02), Q(i, g * w[i] * .86, s[i] + .02)], (0, 1, 0), (*(np.array(cor) * .5 + .3), .2))
        face(D, [Q(i, -w[i] * .9, .1), Q(i + 1, -w[i + 1] * .9, .1), Q(i + 1, w[i + 1] * .9, .1), Q(i, w[i] * .9, .1)], (0, 1, 0), (*dentro_, .1))
    r = Ref(p - n * W * .8, p + n * W * .8, y); q = r.n @ d; [caixa(D, r, 0, 1.6 * W, .3, .36, z - .14, z + .14, (.38, .28, .18) if tipo == 'bote' else (.24, .25, .28), .1, 'ftc') for z in ((-1.2, .1, 1.3) if tipo == 'bote' else (-1.3,))]
    if tipo == 'lancha':
        face(D, [Q(0, -w[0], s[0]), Q(0, w[0], s[0]), Q(0, w[0] * .72, -.25), Q(0, -w[0] * .72, -.25)], (-d[0], 0, -d[1]), (*cor, .35)); z = .55 * q; caixa(D, r, .1, 1.6 * W - .1, .6, 1.1, z - .02, z + .02, (.35, .45, .5), .9, 'ftced'); e = Ref(p - d * (L / 2 + .3) - n * .16, p - d * (L / 2 + .3) + n * .16, y); caixa(D, e, 0, .32, .55, 1., -.22, .22, (.07, .07, .08), .4); caixa(D, e, .1, .22, -.3, .55, -.08, .08, (.12, .12, .13), .3)
        for g in (1, -1): face(D, [Q(5, g * w[5] * .9, s[5]), Q(8, 0, s[8]), Q(8, 0, s[8]), Q(5, 0, s[5] + .08)], (0, 1, 0), (*dentro_, .3))
def _nos(m):
    """Cruzamentos das vielas: 6 m sem muro, para o carro poder virar."""
    n = {}
    for r in m.roads:
        if r.g.distance(TUDO) < 5:
            for i, v in enumerate(r.v): n.setdefault(v, [r.xz[i], 0])[1] += 1 if i in (0, len(r.v) - 1) else 2
    return [Point(p).buffer(6) for p, k in n.values() if k > 2 and any(r.g.distance(Point(p)) < .5 for r in ALDEIA)]
def _muros(m):
    """Muros de pedra solta das ruas da aldeia: de suporte do lado da encosta, baixos do lado do rio. Param nas casas, no largo e nos cruzamentos."""
    vias = shapely.union_all([r.g.buffer(r.w / 2 + .15) for r in m.roads if r.g.distance(TUDO) < 5]); casas = m.BU.intersection(TUDO).buffer(1.1); nao = shapely.union_all([vias, casas, LARGO.buffer(.6), CAIS.buffer(.5), *_nos(m)])
    folga = muros.folga([r for r in m.roads if r.g.distance(TUDO) < 5 and r.w < 6], .21)
    for r in ALDEIA:
        for g in (1, -1):
            s = np.arange(0, r.L, 2.8); x = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]
            if len(s) < 3: continue
            _, n = m.frame(x); e = muros.afasta(x + n * g * (r.w / 2 + .55), folga); h = np.array([_y(m, p) for p in x]); z = np.array([max(_y(m, p + k * g * 3.2), _y(m, p + k * g * 1.6)) for p, k in zip(e, n)]) - h; t = h + np.where(z > .7, np.clip(z + .35, 1., 2.6), .62)
            for i in range(len(s) - 1):
                if LineString([e[i], e[i + 1]]).intersects(nao) or z[i] < -.2 and i % 9 > 6: continue
                _macico(m, e[i], e[i + 1], min(_y(m, e[i]), _y(m, e[i + 1]), h[i]) - .8, t[i], t[i + 1], PEDRA, .42, 'muro_pedra')
def exteriores(m, CHAO):
    if not feito(m): return
    m.RIO = [float(v) for v in (*X((1024, -4864))[0], *X((2304, -3584))[0], AGUA)]; _cais(m); _marina(m); _muros(m); m.OCUPADO += [LARGO.buffer(.5), CAIS.buffer(2)]; CHAO += [(q, 0, 205) for q in m.polys(CAIS)]
    _candeeiro(m, X((1737, -4525.6))[0], 5., (.30, .31, .33))
def relvados(m): return []
def arvores(m):
    """Encostas da outra margem, cobertas de pinheiros, eucaliptos e mato alto."""
    if not feito(m): return []
    return []
