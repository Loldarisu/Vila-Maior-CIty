"""Casa do Jorge Taxista, na esquina da Rua do Marco com a Rua do Lobel (324). Chamado por negocios.py.
O sitio foi confirmado pelo dono do projeto a 01/01/2027 com uma imagem do Street View, que serviu so para ver: dois pisos em salmao, empena virada ao cruzamento, varanda com grade branca, escada por fora, muro baixo em curva com gradeamento, portao branco para a Rua do Marco e jardim com arbustos.
Medido na Ortofoto 2021 da DGT: planta da casa, curva do muro e patio. A frente da casa recuou 2,2 m, para um carro caber entre o portao e a parede, e o muro segue a berma da rua do jogo, que passa 3 m mais perto do que a verdadeira. Estimado: alturas e o que nao se ve da rua.
E1 corre ao longo da fachada, NO aponta dela para o cruzamento."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from ruas import Ref
from referencias import X, _placa
E1 = np.array((.66, .75)) / math.hypot(.66, .75); NO = np.array((E1[1], -E1[0])); LARG, FUNDO = 9., 12.6
C_N = X((-1823.85, -1223.6))[0] - NO * 1.4; q = lambda a, b: C_N + E1 * a + NO * b      # canto norte da casa; a ao longo da fachada, b para fora
CASA = Polygon([q(0, 0), q(LARG, 0), q(LARG, -FUNDO), q(0, -FUNDO)])
# muro, do poste nascente do portao a dar a volta pela esquina e pelas traseiras ate ao poste poente
MURO = X((-1814.9, -1222.85), (-1812.9, -1222.0), (-1811.75, -1221.2), (-1811.2, -1220.1), (-1811.35, -1219.0), (-1812.0, -1218.0), (-1816.1, -1213.0), (-1819.0, -1209.6), (-1821.9, -1206.3), (-1825.2, -1202.9), (-1829.8, -1203.4), (-1838.8, -1213.0), (-1843.4, -1224.2), (-1839.7, -1233.9), (-1829.2, -1229.2), (-1818.75, -1224.45))
LOTE = Polygon(MURO); MUDA = 9      # dai para tras o muro nao tem grade
PATIO = Polygon([*X((-1818.75, -1224.45), (-1814.9, -1222.85), (-1814.3, -1220.7)), q(7.2, 2.2), q(LARG, 1.3), q(LARG, 0), q(0, 0), q(0, -9.2), q(-3.5, -9.2), q(-3.6, -4.)]).intersection(LOTE.buffer(-.1))
ENTRA = Polygon(X((-1819.9, -1227.7), (-1815.9, -1226.1), (-1814.9, -1222.7), (-1818.8, -1224.3)))      # do portao a estrada
SAL, SAL2, BR, TIJOLO = (.96, .78, .64), (.92, .81, .69), (.90, .90, .88), (.72, .47, .37); TELHA = (118, 102, 94)
DENTRO = np.array((-.384, .923)); P_JOGADOR, P_TAXI = (MURO[-1] + MURO[0]) / 2 + DENTRO * 2.85, q(-1.75, -3.2)      # o carro do jogador para logo a seguir ao portao
LUGARES = [('tx_jorge', P_JOGADOR, tuple(DENTRO)), ('tx_carro', P_TAXI, tuple(NO))]

def relevo(m):
    """O patio fica direito, a altura da rua em frente ao portao; a grelha do terreno e de 2 m, por isso so a berma faz a passagem."""
    from negocios import _y
    f = (MURO[-1] + MURO[0]) / 2; y = _y(m, f - DENTRO * 2.) + .04; vias = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(LOTE) < 25]); x0, z0, x1, z1 = PATIO.buffer(7).bounds
    s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; h = m.H[s]; p = shapely.points(m.X[s], m.Z[s]); w = np.clip(1 - (shapely.distance(PATIO, p) - 1.5) / 4, 0, 1) * np.clip(shapely.distance(vias, p) / .9, 0, 1); w = w * w * (3 - 2 * w); h += (y - h) * w
def casa(m, B, g):
    from negocios import caixa, face, tubo, _jan, _y, _anel, VIDRO
    D = B['detalhe']; y = max(_y(m, q(a, 1)) for a in (0, 4, LARG)) + .12; e = y + 5.75; c = _anel(g); m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, e, SAL, .1, y); mr = orient(CASA, -1); m.gable(B, mr, mr, e, .36, .75, np.array(TELHA) / 255, .35, SAL, y, 'muro_reboco', .1)
    f = Ref(q(LARG, 0), q(0, 0), y); ok = f.n @ NO > 0; f = f if ok else Ref(q(0, 0), q(LARG, 0), y); U = lambda a, w=0.: a if ok else LARG - a - w      # a: metros a partir da esquina nascente, a esquerda de quem ve da rua
    K = lambda a, w, *r, **k: caixa(D, f, U(a, w), U(a, w) + w, *r, **k)
    k = _anel(CASA.buffer(.05, join_style=2)); m.wall_ring(B, 'muro_reboco', k, min(_y(m, p) for p in k) - 1, y + .35, (.78, .68, .59), .1, y); D.add(np.array([[p[0], y + .35, p[1]] for p in k]), (0, 1, 0), np.array(k), 0, (.78, .68, .59, 0), [0, 1, 2, 0, 2, 3] if (k[1][0] - k[0][0]) * (k[2][1] - k[0][1]) > (k[1][1] - k[0][1]) * (k[2][0] - k[0][0]) else [0, 2, 1, 0, 3, 2])      # soco
    # alpendre do res do chao, por baixo da varanda: fundo escuro, murete, grades e porta
    K(.4, 4.5, .02, 2.62, .02, .03, (.80, .67, .54), 0, 'f'); K(.6, 2.5, .9, 2.35, .03, .05, (.07, .065, .06), .2, 'f'); K(.6, 2.5, .0, .9, .03, .12, (.80, .80, .77), .1, 'fced'); [K(a, .035, .9, 2.35, .05, .085, (.16, .12, .10), .3, 'fed') for a in np.arange(.65, 3.1, .2)]; K(.6, 2.5, 1.6, 1.64, .05, .09, (.16, .12, .10), .3, 'fcb')
    K(3.5, 1.0, .02, 2.15, .03, .06, (.20, .12, .08), .2, 'fced'); K(3.65, .7, 1.1, 2.0, .06, .07, VIDRO, .9, 'f'); K(5.7, 1.0, .7, 1.5, .0, .05, BR, .1, 'fced'); K(5.78, .84, .78, 1.42, .05, .06, VIDRO, .9, 'f')
    # piso de cima: vao recuado (mais escuro) com janela e porta, janela a direita
    K(.25, 4.7, 2.95, 5.45, .0, .02, (.84, .70, .58), 0, 'f'); _jan(D, f, U(.9, 1.7), 3.75, 1.7, 1.35, BR, 2, .8); K(3.5, .95, 2.95, 5.1, .02, .05, (.30, .18, .11), .2, 'fced'); K(3.66, .63, 3.9, 4.95, .05, .06, VIDRO, .9, 'f'); K(.05, .22, 2.95, 5.5, 0, .32, (.20, .17, .15), .1, 'fed'); K(4.95, .22, 2.95, 5.5, 0, .32, SAL, 0, 'fed'); _jan(D, f, U(6.3, 1.5), 3.75, 1.5, 1.25, BR, 2, .55); K(6.15, 1.8, 5.05, 5.22, 0, .09, BR, .1, 'fcbed')
    # varanda e escada com grade branca
    K(-.05, 5.75, 2.72, 2.92, 0, 1.35, (.84, .80, .74), .1, 'fcbed'); barra = lambda a, v0, v1, o: K(a, .025, v0, v1, o, o + .025, BR, .3, 'fted')
    [barra(a, 2.92, 3.84, 1.28) for a in np.arange(0, 5.6, .15)]; K(0, 5.62, 3.82, 3.88, 1.26, 1.33, BR, .3, 'ftcb'); K(0, 5.62, 3.02, 3.05, 1.28, 1.31, BR, .3, 'ftcb'); K(-.02, .05, 3.82, 3.88, 0, 1.33, BR, .3, 'ecbdf'); [K(-.01, .025, 2.92, 3.84, o, o + .025, BR, .3, 'fted') for o in np.arange(.12, 1.3, .15)]
    n = 15; h = 2.92 / n; w = .235
    for i in range(n): a = 5.7 + i * w; v = 2.92 - h * (i + 1); K(a, w, max(-.5, v - .32), v, .06, 1.24, (.82, .78, .72), .1, 'fcbed') if i < n - 1 else None; barra(a + .1, max(v, 0), v + .95, 1.20)
    K(5.7 + 11 * w, .12, -.5, 2.92 - h * 12 - .2, .1, 1.2, SAL, 0, 'fed')
    A, Z = f.p(U(5.7), 3.84, 1.22), f.p(U(5.7 + n * w), .93, 1.22); [face(D, [A, Z, (Z[0], Z[1] + .06, Z[2]), (A[0], A[1] + .06, A[2])], f.d3(0, 0, s), (*BR, .3)) for s in (1, -1)]
    for a in (.0, LARG - .1): K(a, .1, .2, 5.5, 0, .1, BR, .2, 'fed')      # tubos de queda
    for i in range(4):      # os outros tres lados
        r = Ref(c[i], c[(i + 1) % 4], y); r = r if not CASA.contains(Point((r.a + r.t * r.L / 2) + r.n * .2)) else Ref(c[(i + 1) % 4], c[i], y)
        if r.n @ NO < .5: [_jan(D, r, a, v, 1.3, 1.2, BR, 2, .4) for a in np.arange(1.6, r.L - 2.2, 3.9) for v in (1.0, 3.8)]
    for a, b in ((2.4, -9.), (6.3, -3.4)):      # chamines
        p = q(a, b); yt = e + (LARG / 2 - abs(a - LARG / 2)) * .36; r = Ref(p - E1 * .35, p + E1 * .35, yt); caixa(D, r, 0, .7, -.5, .95, -.3, .3, SAL2, 0, 'fted'); caixa(D, r, -.08, .78, .95, 1.05, -.38, .38, (.55, .50, .46), .1); caixa(D, r, .08, .62, 1.05, 1.3, -.22, .22, (.10, .09, .09), 0)
    p = q(3.6, -2.4); k = np.array([p[0], e + 2.6, p[1]]); tubo(D, *p, e + 1., e + 2.5, .035, (.62, .64, .65), .5, 6); g_ = np.array([NO[0] * .7 - E1[0] * .5, .55, NO[1] * .7 - E1[1] * .5]); g_ /= np.linalg.norm(g_); u = np.cross(g_, (0, 1, 0)); u /= np.linalg.norm(u); v = np.cross(u, g_)      # antena parabolica
    for s in (1, -1):
        for i in range(12): a, b = i * math.tau / 12, (i + 1) * math.tau / 12; P = lambda t, R, o: k + g_ * o + (u * math.cos(t) + v * math.sin(t)) * R; face(D, [P(a, .8, .22), P(b, .8, .22), P(b, .4, .05), P(a, .4, .05)], g_ * s, (.84, .84, .83, .4)); face(D, [P(a, .4, .05), P(b, .4, .05), k, k], g_ * s, (.84, .84, .83, .4))

def _muro(m, a, b, alto, grade):
    """Muro em reboco com o topo direito entre as pontas, capeamento claro e grade de tubo branco."""
    from negocios import face, _y
    from gassamar import murete
    n = max(1, round(math.dist(a, b) / 3.)); Q = np.linspace(a, b, n + 1)
    for p, s in zip(Q[:-1], Q[1:]):
        ya, yb = _y(m, p) + alto, _y(m, s) + alto; murete(m, p, s, min(ya, yb) - alto - .8, ya, yb, SAL2, .24)
        if not grade: continue
        r = Ref(p, s, 0); G = m.chunks[m.cid(*((p + s) / 2))]['gradil']; H = lambda u, v: (*(r.a + r.t * u)[:1], ya + (yb - ya) * u / r.L + v, (r.a + r.t * u)[1]); face(G, (H(0, .03), H(r.L, .03), H(r.L, .72), H(0, .72)), r.d3(0, 0, 1), (*BR, 1), ((0, 0), (r.L, 0), (r.L, 1), (0, 1)))
def _moita(D, c, y, R, h, cor, rng):
    """Arbusto redondo: uma bola de folhagem irregular, com poucas faces."""
    n, k = 9, 5; P = [[(c[0] + R * math.sin(j * math.pi / k) * math.cos(i * math.tau / n) * w, y + h / 2 - h / 2 * math.cos(j * math.pi / k), c[1] + R * math.sin(j * math.pi / k) * math.sin(i * math.tau / n) * w) for i, w in enumerate(rng.uniform(.86, 1.14, n))] for j in range(k + 1)]
    from ruas import face      # brilho 0,3 = folhagem
    for j in range(k):
        for i in range(n):
            z = [P[j][i], P[j][(i + 1) % n], P[j + 1][(i + 1) % n], P[j + 1][i]]; d = np.mean(z, 0) - (c[0], y + h / 2, c[1]); u = R * 6.3 * i / n; face(D, z, d / np.linalg.norm(d) + (0, .7, 0), (*((np.array(cor) * .75 + .17) * rng.uniform(.9, 1.1)), .3), ((u, j * .3), (u + .6, j * .3), (u + .6, j * .3 + .3), (u, j * .3 + .3)))
def lote(m):
    from negocios import caixa, tubo, _y, lin, ESC
    rng = np.random.default_rng(324); D = lambda p: m.chunks[m.cid(*p)]['detalhe']; vias = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(LOTE) < 25]); d = min(vias.distance(Point(p)) for p in MURO); m.log('casa do taxista: muro a %.1f m do alcatrao, casa a %.1f m' % (d, vias.distance(CASA)))
    for i, (a, b) in enumerate(zip(MURO[:-1], MURO[1:])): _muro(m, a, b, .80 if i < MUDA or i > 12 else 1.15, i < MUDA or i > 12)
    for g in (PATIO, ENTRA.difference(vias.buffer(.05))): m.drape(g, 'detalhe', .06, attr=lambda v: (*TIJOLO, 0))
    a, b = MURO[-1], MURO[0]; t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if n @ (q(4, 0) - a) > 0 else -n
    for p, s in ((a, 1), (b, -1)):      # postes e as duas folhas do portao, abertas para dentro
        y = _y(m, p); r = Ref(p - t * .2, p + t * .2, y); caixa(D(p), r, 0, .4, -.6, 1.75, -.2, .2, SAL2, 0, 'fted'); caixa(D(p), r, -.04, .44, 1.75, 1.83, -.24, .24, BR, .1); o = p + t * s * .25; z = Ref(o, o + n * 1.75 - t * s * .15, y); L = z.L
        for v in (.12, .80, 1.50): caixa(D(p), z, 0, L, v, v + .05, -.02, .02, BR, .3, 'ftcb')
        for u in np.arange(0, L, .13): caixa(D(p), z, u, u + .03, .12, 1.5 + .12 * math.sin(math.pi * u / L), -.015, .015, BR, .3, 'fted')
    r = Ref(b - t * .2, b + t * .2, _y(m, b)); s = 1 if r.n @ n < 0 else -1; _placa(m, *r.p(.2, 1.35, .22 * s), r.n * s, .32, .18, '324', lin(BR), lin(ESC))
    i0 = X((-1814.3, -1220.7))[0]; _muro(m, i0, q(7.2, 2.2), .30, False); _muro(m, q(7.2, 2.2), q(LARG + .6, 1.3), .30, False)      # murete entre o patio e o jardim
    c = X((-1813.9, -1217.9))[0]; y = _y(m, c); tubo(D(c), *c, y - .2, y + .42, .85, (.82, .72, .60), 0, 14); _moita(D(c), c, y + .2, .72, .55, (.20, .28, .12), rng); tubo(D(c), *c, y + .6, y + 1.15, .07, (.72, .74, .76), .3, 8); tubo(D(c), *c, y + 1.15, y + 1.25, .22, (.72, .74, .76), .3, 10)      # canteiro redondo
    for (x, z), R, h, k in (((-1816.2, -1215.4), 1.05, 2.1, (.13, .20, .09)), ((-1818.6, -1211.9), .7, 1.1, (.22, .30, .13)), ((-1812.9, -1220.6), .45, .7, (.26, .33, .15)), ((-1821.3, -1208.9), .8, 1.3, (.18, .26, .11)), ((-1832.6, -1226.6), .8, 1.2, (.21, .28, .12)), ((-1835.9, -1224.3), .6, .9, (.26, .32, .15))): p = X((x, z))[0]; _moita(D(p), p, _y(m, p) - .05, R, h, k, rng)
ARVORES = ((-1817.6, -1213.9, 3, .55), (-1838.2, -1227.6, 2, .30), (-1835.4, -1216.2, 3, .60))
