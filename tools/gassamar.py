"""Casa 651 da Rua de Gassamar, para locais.py: dois pisos em rosa com torre cinzenta, rampa, muro com sebe, portao branco e placa.
Real: posicao e planta (Ortofotos 2021 da DGT, morada oficial do INE). Aproximado: alturas, janelas, cores e jardim."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString
from ruas import Ref, caixa, face, tubo, GRANITO, BRANCO, INOX, sitio

O = sitio((-782.4, -496.7))[0]; E, N = np.array([.77, -.638]), np.array([-.638, -.77])       # canto poente da casa, eixo comprido e lado da rampa
P = lambda s, o: O + E * s + N * o
G = lambda x, z: sitio((x, z))[0]
def ret(s0, s1, o0, o1): return Polygon([P(s0, o0), P(s1, o0), P(s1, o1), P(s0, o1)])
ROSA, ROSA2, CINZA, CAIXILHO, BEIRA = (.98, .77, .67), (.96, .73, .63), (.50, .51, .53), (.93, .93, .91), (.80, .80, .78)
RUA, BAIXO, CIMA, CUME = 137.7, 139.85, 142.2, 10.       # altitudes: portao, piso de baixo e piso de cima; s do cume do telhado
MURO_X = -791.6       # face do muro para a rua
PORTAO = G(MURO_X, -503.9), G(MURO_X, -499.4)
CASA = shapely.union_all([ret(0, 19.2, -7.2, .02), ret(3.2, 11, 0, 3.7), ret(10.8, 14, -.3, 4.9), ret(13.9, 19.2, 0, 3.8)]).buffer(.01, join_style=2)
GARAGEM, TELHEIRO = ret(25, 29, -4.5, 7.4), ret(18.9, 25, 1.9, 8)
RAMPA = Polygon([PORTAO[0], P(18.2, 7.9), P(25, 7.6), P(25, 1.9), P(19.2, 3.8), P(3.2, 3.7), P(1.2, 5.6), PORTAO[1]])
PATIO = shapely.union_all([RAMPA, ret(18.8, 29.5, -4.5, 8)])
LOTE = Polygon([G(MURO_X, -526), G(MURO_X, -478.6), P(17, -10.4), P(30, -5), P(30.5, 8.5), G(-770, -526)])
JARDIM = Polygon([PORTAO[1], G(MURO_X, -478.6), P(17, -10.4), P(19.2, -7.2), P(19.2, 3.8), P(3.2, 3.7), P(1.2, 5.6)])
PASSEIO = Polygon([G(-793.75, -526), G(MURO_X, -526), G(MURO_X, -478), G(-793.1, -478)])
EM_FRENTE = G(-795.6, -501.6)       # na faixa junto ao portao: ponto de paragem do carro

def estradas(m, roads):
    for r in roads:       # a medida apanhava o passeio, que esta a sombra do muro
        if r.name == 'Rua de Gassamar' and r.g.distance(shapely.Point(G(-797.5, -500))) < 2: r.w = r.wantes = 7.5
def relevo(m):
    """Rampa do portao ate ao piso de baixo e jardim em socalco, meio piso acima da rua. A estrada e o passeio nao mudam."""
    k = np.nonzero((np.abs(m.X - O[0] - 8) < 34) & (np.abs(m.Z - O[1] - 2) < 34)); p = np.c_[m.X[k], m.Z[k]]; pt = shapely.points(p); h = m.H[k].copy(); rua = G(MURO_X, 0)[0]; dx = p[:, 0] - rua
    y_rua = m.bil(m.H, np.full(len(p), rua - 1.), p[:, 1]); s = (p - O) @ E
    jd = shapely.contains(JARDIM, pt) & (dx > 2.6); dc = shapely.distance(CASA, pt); a = np.clip(1 - dc / 11, 0, 1); h[jd] = ((y_rua + 1.45) * (1 - a) + (CIMA - .15) * a)[jd]
    dr = shapely.distance(RAMPA, pt); h[jd] = np.minimum(h, np.interp(s, [-5, -1.5, 1.2, 3.2], [139.2, 140.3, 141.4, 142.05]) + dr * .45)[jd]; ps = dr < 1.3; ps |= shapely.distance(PATIO, pt) < .5; y = np.interp(s, [-4, 8], [RUA, BAIXO - .05]); h[ps] = y[ps]
    dentro = shapely.contains(CASA.buffer(-.6), pt); h[dentro] = BAIXO - .6
    q = (dx > -.4) & (dx <= 2.6) & shapely.contains(LOTE.buffer(1), pt) & ~ps; h[q] = np.minimum(h, y_rua + .05)[q]
    fora = shapely.distance(shapely.union_all([m.RALL]), pt) < .3; m.H[k] = np.where(fora, m.H[k], h)

# ---------------------------------------------------------------- pecas
def lado(a, b, y, fora):
    r = Ref(a, b, y); return r if r.n @ np.asarray(fora) > 0 else Ref(b, a, y)
def parede(B, a, b, y0, ya, yb, cor, fora):
    """Parede com o topo inclinado: ya no ponto a, yb no ponto b."""
    if Ref(a, b, 0).n @ np.asarray(fora) < 0: a, b, ya, yb = b, a, yb, ya
    r = Ref(a, b, 0); n = np.array([r.n[0], 0, r.n[1]]); q = np.array([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])]); L = r.L
    f = np.cross(q[2] - q[0], q[1] - q[0]) @ n > 0; B['muro_reboco'].add(q, n, ((0, 0), (L, 0), (L, yb - y0), (0, ya - y0)), 0, (*cor, 1), [0, 1, 2, 0, 2, 3] if f else [0, 2, 1, 0, 3, 2])
def murete(m, a, b, y0, ya, yb, cor, e=.22):
    """Muro solido com altitudes certas em cada ponta (o de build_map segue o terreno)."""
    a, b = np.asarray(a, float), np.asarray(b, float); B = m.chunks[m.cid(*((a + b) / 2))]; r = Ref(a, b, 0); d = r.n * e / 2
    for g in (1, -1): parede(B, a + d * g, b + d * g, y0, ya, yb, cor, r.n * g)
    for q, y, g in ((a, ya, -1), (b, yb, 1)): parede(B, q + d, q - d, y0, y, y, cor, r.t * g)
    q = np.array([(a + d)[[0, 1]], (b + d), (b - d), (a - d)]); face(B['detalhe'], [(c[0], y + .005, c[1]) for c, y in zip(q, (ya, yb, yb, ya))], (0, 1, 0), (*[c * 1.03 for c in cor], 0))
def rede(D, a, b, ya, yb, h, cor, malha=.55):
    """Vedacao: postes, fio em cima e rede em diagonal larga, so para se ler ao longe."""
    r = Ref(a, b, 0); n = max(1, round(r.L / 2.4))
    for k in range(n + 1): c = r.a + r.t * r.L * k / n; y = ya + (yb - ya) * k / n; tubo(D, c[0], c[1], y - .1, y + h, .03, cor, .1)
    linha = lambda p, q, w: [face(D, [(p[0], p[1] - w, p[2]), (q[0], q[1] - w, q[2]), (q[0], q[1] + w, q[2]), (p[0], p[1] + w, p[2])], r.d3(0, 0, s), (*cor, .1)) for s in (1, -1)]
    Y = lambda u: ya + (yb - ya) * u / r.L; X = lambda u, v: (*(r.a + r.t * u),)
    for v in (.05, h / 2, h - .04): a_, b_ = r.a, r.b if hasattr(r, 'b') else r.a + r.t * r.L; linha((a_[0], Y(0) + v, a_[1]), (b_[0], Y(r.L) + v, b_[1]), .012)
    for u in np.arange(0, r.L - .01, malha / 2):
        for s in (1, -1):
            u1 = u + s * h * .6; t = 1.
            if not 0 <= u1 <= r.L: t = ((r.L if s > 0 else 0) - u) / (u1 - u); u1 = u + (u1 - u) * t
            if t > .05: p, q = X(u, 0), X(u1, 0); linha((p[0], Y(u) + .05, p[1]), (q[0], Y(u1) + .05 + (h - .09) * t, q[1]), .005)
def varanda(D, r, u0, u1, fundo, v=0.):
    """Laje, com grades brancas de barras horizontais."""
    caixa(D, r, u0, u1, v - .18, v, 0, fundo, BEIRA, 0)
    for k in range(5): h = v + .2 + k * .19; caixa(D, r, u0, u1, h, h + .045, fundo - .07, fundo - .03, BRANCO, .1); [caixa(D, r, u, u + .04, h, h + .045, 0, fundo - .03, BRANCO, .1) for u in (u0, u1 - .04)]
    for u in np.linspace(u0, u1 - .06, max(2, round((u1 - u0) / 1.2) + 1)): caixa(D, r, u, u + .06, v, v + 1., fundo - .08, fundo - .02, BRANCO, .1)
def agua(m, B, s0, s1, o0, o1, y, tel):
    """Uma agua do telhado, com beiral por baixo e rufo claro a volta. y(s): altura da telha."""
    c = np.array([P(s0, o0), P(s1, o0), P(s1, o1), P(s0, o1)]); h = np.array([y(s0), y(s1), y(s1), y(s0)]); m._roof(B['telhado'], c, h, np.array([0, 1, 2, 0, 2, 3]), tel, .4)
    v = np.c_[c[:, 0], h - .2, c[:, 1]]; B['beiral'].add(v, (0, -1, 0), c, 0, (.86, .84, .80, 0), m.up(c, np.array([0, 1, 2, 0, 2, 3]))[::-1])
    for k in range(4):
        a, b = c[k], c[(k + 1) % 4]; n = (a + b) / 2 - c.mean(0); face(B['detalhe'], [(a[0], h[k] - .2, a[1]), (b[0], h[(k + 1) % 4] - .2, b[1]), (b[0], h[(k + 1) % 4] + .05, b[1]), (a[0], h[k] + .05, a[1])], (n[0], 0, n[1]), (*BEIRA, .1))
def laje(m, B, g, y0, y1, cor):
    c = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]; m.locais._poli(m, B['detalhe'], c, y1, cor)
    for a, b in zip(c, np.roll(c, -1, 0)): n = (a + b) / 2 - c.mean(0); face(B['detalhe'], [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (n[0], 0, n[1]), (*cor, 0))
    face(B['detalhe'], [(q[0], y0, q[1]) for q in c], (0, -1, 0), (*[x * .9 for x in cor], 0))

def casa(m, g, tel):
    J, porta = m.locais.janela, m.locais.porta; B = m.chunks[m.cid(*P(9, 0))]; D = B['detalhe']; y0 = BAIXO - 1.2
    main = lambda s: 145.2 + .13 * (s if s < CUME else 2 * CUME - s); ala = lambda s: main(s) - .3; T = 147.8; b = .2       # b: espessura do telhado
    parede(B, P(0, -7.2), P(0, 0), y0, main(0) - b, main(0) - b, ROSA, -E); parede(B, P(19.2, -7.2), P(19.2, 3.8), y0, main(19.2) - b, main(19.2) - b, ROSA, E)
    for s0, s1 in ((0, CUME), (CUME, 19.2)): parede(B, P(s0, -7.2), P(s1, -7.2), y0, main(s0) - b, main(s1) - b, ROSA, -N); parede(B, P(s0, 0), P(s1, 0), y0, main(s0) - b, main(s1) - b, ROSA, N)
    parede(B, P(3.2, 0), P(3.2, 3.7), y0, ala(3.2) - b, ala(3.2) - b, ROSA, -E); parede(B, P(3.2, 3.7), P(11, 3.7), y0, ala(3.2) - b, ala(CUME) - b, ROSA2, N); parede(B, P(13.9, 3.8), P(19.2, 3.8), y0, main(13.9) - b, main(19.2) - b, ROSA2, N)
    for a, c, n in ((P(10.8, -.3), P(10.8, 4.9), -E), (P(14, -.3), P(14, 4.9), E), (P(10.8, 4.9), P(14, 4.9), N), (P(10.8, -.3), P(14, -.3), -N)): parede(B, a, c, y0, T, T, CINZA, n)
    laje(m, B, ret(10.7, 14.1, -.4, 5), T, T + .1, (.70, .70, .69))
    agua(m, B, -.6, CUME, -7.8, .3, main, tel); agua(m, B, CUME, 19.8, -7.8, .3, main, tel); agua(m, B, 13.9, 19.8, .3, 4.4, main, tel); agua(m, B, 2.6, 10.8, .3, 4.3, ala, tel * .9)
    # topo virado a rua e ala, com varandas de barras
    r = lado(P(0, -7.2), P(0, 0), CIMA, -E); J(D, r, .9, .8, 1.7, 1.35, 'persiana', CAIXILHO); J(D, r, 4.3, .8, 1.7, 1.35, 'persiana', CAIXILHO); caixa(D, r, 0, r.L, -.25, .1, 0, .05, BEIRA, 0, 'fcb')
    r = lado(P(3.2, .05), P(3.2, 3.7), CIMA, -E); J(D, r, .8, .05, 1.9, 2.05, 'persiana', CAIXILHO); varanda(D, r, 0, r.L, 1.7)
    r = lado(P(3.2, 3.7), P(10.8, 3.7), CIMA, N); u = lambda s, w: (s - 3.2 if r.t @ E > 0 else 10.8 - s - w)
    J(D, r, u(5.6, .5), .5, .5, 1.5, 'vidro', CAIXILHO); J(D, r, u(8.7, 1.4), .05, 1.4, 2.05, 'persiana', CAIXILHO); a = u(8.2, 2.5); varanda(D, r, a, a + 2.5, 1.15); caixa(D, r, a, a + 2.5, 2.35, 2.5, 0, 1.3, BEIRA, 0)
    r = lado(P(3.2, 3.7), P(10.8, 3.7), BAIXO, N); porta(D, r, u(9.2, 1.), 1., 2.05, BRANCO, False); caixa(D, r, u(7.6, .3), u(7.6, .3) + .3, 1.2, 1.6, 0, .08, (.35, .36, .38), .1); J(D, r, u(5.2, 1.3), 1.1, 1.3, .8, 'vidro', CAIXILHO)
    r = lado(P(10.8, 4.9), P(14, 4.9), BAIXO, N); caixa(D, r, 1.2, 1.75, 2.6, 6.6, 0, .03, (.10, .12, .14), .9, 'f'); caixa(D, r, 1.1, 1.2, 2.5, 6.7, 0, .06, CAIXILHO, 0, 'fed'); caixa(D, r, 1.75, 1.85, 2.5, 6.7, 0, .06, CAIXILHO, 0, 'fed')
    r = lado(P(13.9, 3.8), P(19.2, 3.8), CIMA, N); J(D, r, 1.7, .9, 1.6, 1.3, 'persiana', CAIXILHO)
    r = lado(P(0, -7.2), P(19.2, -7.2), CIMA, -N); [J(D, r, q, .85, 1.4, 1.3, 'persiana', CAIXILHO) for q in (1.8, 5.6, 9.8, 13.6)]
    r = lado(P(19.2, -7.2), P(19.2, 3.8), CIMA, E); [J(D, r, q, .85, 1.3, 1.3, 'persiana', CAIXILHO) for q in (2., 6.6)]
    # chamines e antena
    for s, o, w, h in ((1.9, -5.7, .75, 1.5), (7.4, -2.8, .4, 1.)):
        q = Ref(P(s, o) - E * w, P(s, o) + E * w, main(s)); L = q.L; caixa(D, q, 0, L, -.4, h, -.35, .35, ROSA, 0, 'fted'); caixa(D, q, .08, L - .08, h, h + .22, -.27, .27, (.13, .12, .12), 0, 'fted'); caixa(D, q, -.14, L + .14, h + .22, h + .34, -.49, .49, tuple(tel * 1.02), 0)
    x, z = P(12.2, 3.6); tubo(D, x, z, T, T + 1.5, .035, (.7, .7, .7), .5); q = Ref((x - .45, z), (x + .45, z), T + .9); caixa(D, q, 0, .9, 0, .8, .06, .1, (.74, .74, .73), .2, 'fted')
    # garagem e telheiro ao fundo da rampa
    c = np.array(GARAGEM.exterior.coords)
    for a, b_ in zip(c[:-1], c[1:]): parede(m.chunks[m.cid(*P(27, 1))], a, b_, y0, 142.3, 142.3, ROSA2, (a + b_) / 2 - c[:-1].mean(0))
    laje(m, B, GARAGEM.buffer(.3, join_style=2), 142.3, 142.5, (.88, .88, .86)); laje(m, B, TELHEIRO, 142.15, 142.3, (.90, .90, .88))
    for s, o in ((19.2, 7.7), (22, 7.7), (24.8, 7.7)): x, z = P(s, o); tubo(D, x, z, BAIXO - .1, 142.15, .06, BRANCO, .2, 8)
    r = lado(P(25, -4.5), P(25, 7.4), BAIXO, -E); caixa(D, r, r.L / 2 + 1 if r.t @ N > 0 else r.L / 2 - 4.6, r.L / 2 + 4.6 if r.t @ N > 0 else r.L / 2 - 1, 0, 2.15, 0, .05, BRANCO, .1, 'fced')

def exteriores(m):
    D = m.chunks[m.cid(*G(MURO_X, -500))]['detalhe']; ch = lambda p: float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0]); rua = lambda z: ch(G(MURO_X - 1., z)); a, b = PORTAO; pav = lambda t: lambda v: np.c_[np.full(len(v), t), np.zeros((len(v), 2)), np.ones(len(v))]
    m.drape(RAMPA.difference(CASA).difference(m.RALL), 'passeio', .06, attr=pav(.16))
    m.OCUPADO += [RAMPA, CASA]
    # muro da rua com a sebe por cima, aos trocos porque a rua sobe
    zs = np.arange(-499.4, -478.5, 2.3); rng = np.random.default_rng(651)
    for z0, z1 in zip(zs[:-1], zs[1:]): murete(m, G(MURO_X, z0), G(MURO_X, z1), rua(z0) - .5, rua(z0) + 1.65, rua(z1) + 1.65, ROSA)
    for z in np.arange(-498.6, -479.6, .42):       # sebe: tufos de folhas que caem um pouco sobre o muro
        for k in range(48):
            c = np.array([*G(MURO_X + rng.uniform(-.25, 1.5), z + rng.uniform(-.3, .3))]); y = rua(z) + rng.uniform(1.5, 3.0) - (.0 if c[0] > G(MURO_X, 0)[0] else .25); w = rng.uniform(.09, .19); t = rng.uniform(0, math.pi); d = np.array([math.cos(t), math.sin(t)]) * w; i = rng.uniform(-.35, .35, 2); tom = rng.uniform(.75, 1.2)
            q = [(c[0] - d[0], y - w * .7, c[1] - d[1]), (c[0] + d[0], y - w * .7, c[1] + d[1]), (c[0] + d[0] * .7 + i[0], y + w * .7, c[1] + d[1] * .7 + i[1]), (c[0] - d[0] * .7 + i[0], y + w * .7, c[1] - d[1] * .7 + i[1])]
            for s in (1, -1): face(D, q, (-d[1] * s, .35, d[0] * s), (.25 * tom, .36 * tom, .14 * tom, 0))
    # portao branco de chapa, com a porta pequena
    y = min(ch(a + (-.6, 0)), ch(b + (-.6, 0))); r = lado(a, b, y, (-1, 0)); L = r.L
    for u in (-.15, L - .15): caixa(D, r, u, u + .3, -.5, 2.15, -.2, .14, ROSA, 0)
    for u0, u1 in ((.17, L / 2 - .015), (L / 2 + .015, L - .17)): caixa(D, r, u0, u1, .06, 2., -.03, .02, (.94, .94, .93), .15)
    sul = r.t[1] > 0; p0 = L / 2 + .12 if sul else L / 2 - 1.27
    for u, v, w, h in ((p0, .2, .025, 1.7), (p0 + 1.15, .2, .025, 1.7), (p0, 1.88, 1.17, .025), (p0, .2, 1.17, .025)): caixa(D, r, u, u + w, v, v + h, .02, .032, (.62, .62, .61), .1, 'fcbed')
    for u in (L / 2 - .14, L / 2 + .1): caixa(D, r, u, u + .035, .85, 1.15, .02, .08, INOX, .6)
    m.wall_line(np.array([a, b]), .02, 'muro_reboco', ROSA, .1)
    murete(m, a + (.05, 0), b + (.05, 0), y - .3, y + 1.9, y + 1.9, (.90, .90, .89), .06)       # corpo solido do portao
    # a norte: murete rosa, rede verde e caixas do correio
    zs = np.arange(-526, -503.8, 2.4); verde = (.12, .26, .20)
    for z0, z1 in zip(zs[:-1], np.r_[zs[1:-1], -504.05]): murete(m, G(MURO_X, z0), G(MURO_X, z1), rua(z0) - .5, rua(z0) + .85, rua(z1) + .85, ROSA); rede(D, G(MURO_X, z0), G(MURO_X, z1), rua(z0) + .85, rua(z1) + .85, 1.05, verde)
    q = lado(G(MURO_X - .11, -505.4), G(MURO_X - .11, -504.4), rua(-505), (-1, 0)); [caixa(D, q, u, u + .42, .95, 1.4, 0, .2, (.42, .66, .60), .1) for u in (.03, .5)]
    # muro e rede ao longo da rampa, muro do jardim sobre a rampa e muro a sul
    c = [a + (.1, 0), P(4, 10), P(11, 9), P(18.2, 7.95)]; hr = lambda p: float(np.interp((np.asarray(p) - O) @ E, [-4, 8], [RUA, BAIXO]))
    for p, q in zip(c[:-1], c[1:]): murete(m, p, q, hr(p) - 1., hr(p) + .8, hr(q) + .8, ROSA2); rede(D, p, q, hr(p) + .8, hr(q) + .8, 1.4, (.80, .80, .79))
    c = [b + (.1, 0), P(-1.5, 6.8), P(1.2, 5.55), P(3.2, 3.9)]; hj = [RUA + 1.65, 140.5, 141.6, 142.2]
    for p, q, h0, h1 in zip(c[:-1], c[1:], hj[:-1], hj[1:]): murete(m, p, q, hr(p) - .6, h0, h1, ROSA)
    m.wall_line(np.array([G(MURO_X, -478.6), P(17, -10.4)]), 1.3, 'muro_reboco', (.80, .74, .66), .2)
    # placas: uma no muro, virada a estrada, e uma saliente que se le de quem vem dos dois lados
    z = -496.6; c = G(MURO_X - .2, z); COR = [.07, .16, .30]; T = 'MÁRIO DAS CASAS'
    m.props.append(dict(t='loja', k='casas', x=round(float(c[0]), 2), y=round(rua(z) + .98, 2), z=round(float(c[1]), 2), r=round(-math.pi / 2, 3), w=3.6, h=.8, tx=T, cor=COR))
    x, z = G(MURO_X - .25, -499.05); y = rua(-499); tubo(D, x + .3, z, y - .3, y + 3.75, .05, (.30, .31, .33), .5, 8)
    for s in (0, math.pi): m.props.append(dict(t='loja', k='casas', x=round(float(x) - .62, 2), y=round(y + 3.3, 2), z=round(float(z) + (.09 if s == 0 else -.09), 2), r=round(s, 3), w=1.8, h=.62, tx=T, cor=COR))
    c = a + (-.17, -.02); m.props.append(dict(t='loja', k='numero', x=round(float(c[0]) , 2), y=round(rua(-504) + 1.6, 2), z=round(float(c[1]), 2), r=round(-math.pi / 2, 3), w=.3, h=.17, tx='651', cor=[.86, .85, .82], ct=[.1, .1, .1]))
def arvores():
    o = [(*G(MURO_X + 1.0 + .35 * (k % 2), -498.4 + k * .85), 4, .62 + .1 * (k % 3)) for k in range(23)] + [(*G(-773, -524), 2, 1.3), (*G(-782.5, -515.8), 2, .8), (*G(-786.5, -510.5), 4, .9), (*G(-788.3, -488.5), 2, .6), (*P(-3.5, 1.5), 3, .45), (*P(-4.5, -4), 4, .7), (*P(-6, -9), 4, .8), (*G(-780, -486.5), 3, .55)]
    return o
