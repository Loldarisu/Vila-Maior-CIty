"""Zona desportiva de Vila Maior: complexo do campo de futebol, ringue, parque com lago e casa do 25 da Rua Doutor Ferreira Pinto. Pedido do dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: posicao e tamanho do edificio, do quiosque, do estacionamento, do lago, do ringue, dos muros, dos relvados e das arvores. Aproximado, visto nas capturas: alturas, cores, paineis, ponte, mesas e vedacoes. As pinturas do muro e os paineis sao desenhos novos."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, dentro
from gassamar import lado, murete, rede
from bar75 import _y, _anel, _cor, BRANCO, VIDRO

_K = .0611111
G = lambda *p: X(*[(-1525 + x * .1444444, -320 + z * .1444444) for x, z in p])       # pontos lidos na ortofoto geral
D = lambda *p: X(*[(-1495 + x * _K, -185 + z * _K) for x, z in p])                   # ortofoto da rotunda e do parque
E = lambda *p: X(*[(-1390 + x * _K, -165 + z * _K) for x, z in p])                   # ortofoto do ringue
VERDE, CIM, BETAO = (.05, .20, .12), (.55, .54, .50), (.40, .39, .36)
RINGUE = Polygon(E((1003, 1118), (1372, 540), (1645, 712), (1276, 1290)))
LAGO = Polygon(D((960, 978), (1030, 978), (1062, 1005), (1072, 1045), (1068, 1180), (1062, 1232), (925, 1250), (918, 1160), (893, 1090), (893, 1030), (915, 995)))
RELVADO = Polygon(np.r_[D((885, 680), (1000, 665), (1060, 700), (1500, 975), (1800, 1165)), E((60, 860), (225, 935), (200, 1040)), D((1620, 1300), (1440, 1250), (1370, 1570), (1260, 1670), (760, 1490), (712, 1330), (690, 1090), (690, 950), (760, 880), (790, 700))]).buffer(0)
CANTEIRO = Polygon(D((475, 315), (605, 405), (480, 428), (388, 460), (372, 460)))
TERREIRO = Polygon(G((435, 848), (525, 905), (835, 1125), (850, 1145), (965, 1225), (950, 1250), (800, 1170), (690, 1135), (640, 1118), (560, 1140), (455, 1085), (330, 1000)))
LUGARES = Polygon(G((222, 948), (402, 1068), (366, 1130), (182, 1000)))
MURO = np.r_[D((1240, 575), (1470, 730), (1545, 712), (1795, 890)), E((0, 490), (920, 1110), (1015, 965))]
PASS_N = Polygon(np.r_[D((362, 466), (480, 430), (600, 405), (690, 445), (760, 470), (900, 455), (960, 490), (1090, 480), (1240, 575), (1470, 730), (1545, 712), (1795, 890)), E((0, 490), (920, 1110), (950, 1210), (0, 700)), D((1300, 760), (1100, 640), (900, 560), (700, 560), (480, 560))]).buffer(0)
CLUBE = Polygon(D((1045, 145), (1485, 455), (1420, 548), (978, 238))); QUIOSQUE = Polygon(D((880, 205), (918, 228), (842, 348), (804, 324))); PALA = D((925, 133), (968, 160), (930, 222), (885, 195))
CASA25 = Polygon(G((83, 843), (187, 868), (160, 972), (55, 945))); LOTE25 = Polygon(G((70, 740), (212, 765), (205, 862), (178, 990), (100, 966), (35, 950)))
NOMES = ('clube', 'moderna')
AZUL, VERM, AMAR = (.06, .16, .50), (.58, .07, .08), (.80, .60, .08)

def feito(m): return all(dentro(m, g) for g in (RINGUE.buffer(5), LAGO.buffer(40), CASA25.buffer(5)))
def estradas(m, roads): pass
def pavimento(m):
    if feito(m): m.RU[1] = shapely.union_all([m.RU[1], TERREIRO.difference(shapely.union_all([CLUBE, QUIOSQUE])), LUGARES]).buffer(0)       # terreiro e estacionamento em alcatrao
def passeios(m):
    if not feito(m): return Polygon()
    volta = m.RALL.intersection(RELVADO.buffer(12)).buffer(2.6, join_style=1); return shapely.union_all([PASS_N, volta.intersection(RELVADO.buffer(6)).difference(Polygon(D((1370, 1570), (1440, 1250), (1620, 1300), (1700, 1700), (1300, 1700))))]).difference(shapely.union_all([m.RALL, CANTEIRO]))
def limpo(): return shapely.union_all([RINGUE.buffer(1.5), RELVADO, CANTEIRO, TERREIRO, LUGARES.buffer(.5), PASS_N, LOTE25.buffer(2.5), LineString(MURO).buffer(1)])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, shapely.union_all([CLUBE, CASA25]), ((CLUBE, 'clube', (120, 60, 56)), (CASA25, 'moderna', (150, 150, 150))))
def _nivel(m, g): i = shapely.contains_xy(g, m.X, m.Z); return float(np.median(m.H[i]))
NIVEL = {}
def relevo(m):
    if not feito(m): return
    for g, f in ((RINGUE, 5.), (LAGO.buffer(.8), 7.)):
        x0, z0, x1, z1 = g.buffer(f + 4).bounds; s = np.s_[int((z0 + m.HALF) // m.G):int((z1 + m.HALF) // m.G) + 2, int((x0 + m.HALF) // m.G):int((x1 + m.HALF) // m.G) + 2]; P = shapely.points(m.X[s], m.Z[s]); d = shapely.distance(g, P); i = d == 0; y = float(np.median(m.H[s][i])); e = shapely.distance(m.RALL.intersection(g.buffer(40)), P); e = np.where(np.isfinite(e), e, 99.); w = np.clip(1 - np.maximum(d - 1, 0) / f, 0, 1) * np.clip((e - .5) / 3, 0, 1); m.H[s] += (y - m.H[s]) * w * w * (3 - 2 * w)
        if g is RINGUE: NIVEL['ringue'] = y
        else: NIVEL['lago'] = y; k = shapely.contains_xy(LAGO.buffer(.35), m.X[s], m.Z[s]); m.H[s] -= np.where(k, 1.0, 0)
# ---------------------------------------------------------------- edificios
def casa(m, g, qual): c = g.centroid; {'clube': _clube, 'moderna': _moderna}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _jan(D_, r, u, v, w, h, aro=(.75, .75, .74)): caixa(D_, r, u - .05, u + w + .05, v - .05, v + h + .05, 0, .04, aro, .1, 'fcbed'); caixa(D_, r, u, u + w, v, v + h, .04, .05, VIDRO, .9, 'f')
def _figura(D_, r, u, v, h, cor, o):
    """Jogador muito simples: camisola, calcoes, pernas e cabeca."""
    k = h / 2; P = (.55, .36, .26); caixa(D_, r, u - .24 * k, u + .24 * k, v + .95 * k, v + 1.55 * k, o, o + .006, cor, .1, 'f'); caixa(D_, r, u - .2 * k, u + .2 * k, v + .62 * k, v + .95 * k, o, o + .006, (.88, .88, .88), .1, 'f'); caixa(D_, r, u - .12 * k, u + .12 * k, v + 1.6 * k, v + 1.9 * k, o, o + .006, P, .1, 'f')
    for s, a in ((-1, .3), (1, .1)): caixa(D_, r, u + s * .12 * k - .06 * k, u + s * .12 * k + .06 * k, v + a * k, v + .62 * k, o, o + .006, P, .1, 'f'); caixa(D_, r, u + s * .32 * k - .06 * k, u + s * .32 * k + .06 * k, v + (1. + a) * k, v + 1.5 * k, o, o + .006, P, .1, 'f')
def _faixa(D_, m, r, u0, u1, v0, v1, a, b, o=.03):
    """Painel de clube: duas cores, uma diagonal clara e jogadores."""
    caixa(D_, r, u0, u1, v0, v1, 0, o, a, .1, 'fcbed'); w = u1 - u0; h = v1 - v0; q = [r.p(u, v, o + .004) for u, v in ((u0 + w * .45, v0), (u1, v0), (u1, v1), (u0 + w * .6, v1))]; face(D_, q, r.d3(0, 0, 1), (*b, .1)); q = [r.p(u, v, o + .006) for u, v in ((u0 + w * .42, v0), (u0 + w * .46, v0), (u0 + w * .61, v1), (u0 + w * .57, v1))]; face(D_, q, r.d3(0, 0, 1), (.88, .88, .88, .1))
    n = max(1, int(w / 1.6)); [_figura(D_, r, u0 + w * (i + .5) / n, v0 + .05 * h, h * .88, ((.88, .88, .88), VERM, AZUL)[(i + (a is AZUL)) % 3] if a is not VERM else ((.88, .88, .88), AZUL)[i % 2], o + .01) for i in range(n)]
def _clube(m, B):
    D_ = B['detalhe']; a, b = D((978, 238), (1420, 548)); c = _anel(CLUBE); t = (b - a) / math.dist(a, b); f = lado(a, b, 0, np.array([-t[1], t[0]])); f = f if f.n @ (np.array(CLUBE.centroid.coords[0]) - a) < 0 else Ref(b, a, 0); W = f.L; y = f.y = max(_y(m, p + f.n * .7) for p in (a, b, (a + b) / 2)) + .08; esq = f.t @ t > 0; U = lambda x, w: (x, x + w) if esq else (W - x - w, W - x)       # x a contar da ponta do quiosque
    BR = (.80, .77, .72); m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 5., BR, .1, y); TV = (.36, .11, .10); k = _anel(CLUBE.buffer(.9, join_style=2)); g = CLUBE.buffer(.9, join_style=2)
    m.wall_ring(B, 'cobertura', k, y + 5., y + 5.35, TV, .1, y + 5); m.bairros._plano(m, B, g, y + 5.35, (.40, .16, .15)); v, i = m.tri2d(shapely.geometry.polygon.orient(g, -1)); [face(D_, [(q[0], y + 5., q[1]) for q in (v[t_[0]], v[t_[1]], v[t_[2]], v[t_[2]])], (0, -1, 0), (.70, .68, .64, .1)) for t_ in i.reshape(-1, 3)]
    for x, w in ((.8, 6.5), (13.2, 6.), (21., 5.5), (27.5, 4.6)): caixa(D_, f, *U(x, w), 3.7, 4.35, 0, .02, (.10, .11, .12), .6, 'f'); [caixa(D_, f, *U(x + j * w / 5 - .04, .08), 3.7, 4.35, .02, .04, BR, .1, 'f') for j in range(1, 5)]
    for (x, w), (p, q) in zip(((8., 4.6), (14.4, 4.4), (22.4, 3.2)), ((AZUL, VERM), (VERM, AZUL), (AZUL, VERM))): _faixa(D_, m, f, *U(x, w), 2.55 if x < 20 else 2.7, 3.6 if x < 20 else 3.5, p, q)
    for x in (5.2, 12.9, 20.2, 29.): caixa(D_, f, *U(x, 1.), 0, 2.15, 0, .04, (.42, .05, .06), .2, 'fced')
    for x in (1.2, 3., 15.4, 24.2): _jan(D_, f, U(x, 1.1)[0], 1.3, 1.1, .8)
    _faixa(D_, m, f, *U(7., 4.6), .7, 2.1, VERM, AZUL); caixa(D_, f, 0, W, 0, .3, 0, .03, (.42, .41, .39), 0, 'fc')
    e = lado(*D((978, 238), (1045, 145)), y, -t); caixa(D_, e, .1, e.L - .1, .3, 4.8, 0, .02, (.86, .86, .86), .1, 'f'); q = [e.p(u, v, .03) for u, v in ((.1, .3), (e.L * .7, .3), (e.L * .3, 4.8), (.1, 4.8))]; face(D_, q, e.d3(0, 0, 1), (.10, .24, .52, .1)); _placa(m, *e.p(e.L / 2, 4.3, .05), e.n, e.L - .8, .5, 'COMPLEXO DESPORTIVO', (.86, .86, .86), (.10, .12, .20)); _figura(D_, e, e.L * .66, .8, 2.9, VERM, .04)
    h = lado(*D((1045, 145), (1485, 455)), y, -f.n); caixa(D_, h, .4, h.L - .4, 1.5, 4.6, 0, .02, (.13, .13, .14), 0, 'f')       # bancada coberta, virada ao campo
    for i in range(3): caixa(D_, h, .4, h.L - .4, 1.5 - .1, 1.5 + .45 * (3 - i), .02 + i * .28, .3 + i * .28, (.52, .51, .48), 0, 'fced'); [caixa(D_, h, u, u + .42, 1.5 + .45 * (3 - i), 1.52 + .45 * (3 - i) + .26, .1 + i * .28, .16 + i * .28, (AZUL, VERM)[int(u / 5.5) % 2], .1, 'fc') for u in np.arange(.8, h.L - 1, .55)]
    for u in np.arange(.4, h.L, 5.3): caixa(D_, h, u - .15, u + .15, 1.5, 5., .8, 1., BR, .1, 'fed')
    # quiosque do bar e pala de chapa
    c = _anel(QUIOSQUE); yq = max(_y(m, p) for p in c) + .06; m.wall_ring(B, 'muro_reboco', c, yq - 1, yq + 2.5, (.86, .86, .84), .1, yq); m.hip(B, QUIOSQUE, yq + 2.5, .30, .55, np.array((.52, .16, .10)), .3)
    for j in range(4):
        r = Ref(c[j], c[(j + 1) % 4], yq); caixa(D_, r, 0, r.L, 0, .75, 0, .02, (.08, .20, .50), .1, 'f'); caixa(D_, r, 0, r.L, .75, .85, 0, .03, VERM, .1, 'fc')
        if r.L > 5: [_jan(D_, r, u, 1.15, 1.2, .95) for u in np.arange(.7, r.L - 1.3, 1.75)]
    m.bairros._plano(m, B, Polygon(PALA), yq + 3.1, (.55, .57, .58)); m.wall_ring(B, 'cobertura', _anel(Polygon(PALA)), yq + 2.95, yq + 3.1, (.50, .52, .53), .1, yq); [tubo(D_, *p, yq - .3, yq + 3., .05, INOX, .6, 6) for p in PALA]
def _moderna(m, B):
    """Casa branca com volumes em pedra escura, varanda saliente no andar de cima."""
    D_ = B['detalhe']; c = _anel(CASA25); BR, LS, CX = (.84, .84, .83), (.075, .078, .085), (.30, .31, .32); y = max(_y(m, p) for p in c) + .1; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 6.3, BR, .1, y); m.bairros._plano(m, B, CASA25, y + 6., (.46, .46, .45))
    R = [Ref(c[i], c[(i + 1) % 4], y) for i in range(4)]; f = max(R, key=lambda r: r.n[1]); W = f.L; o = f.t[0] > 0; U = lambda x, w: (x, x + w) if o else (W - x - w, W - x)       # x a contar do poente
    for r in R: caixa(D_, r, 0, r.L, 6.1, 6.32, -.25, .04, (.70, .71, .71), .1, 'fct')
    def ardosia(r, u0, u1, v0, v1, o_=.02, n=0):
        caixa(D_, r, u0, u1, v0, v1, 0, o_, LS, .1, 'fcbed'); rng = np.random.default_rng(3 + n); [caixa(D_, r, u, min(u + w, u1), v, v + .07, o_, o_ + .02, (*(np.array((.12, .125, .135)) * rng.uniform(.6, 1.5)),), .1, 'fc') for v in np.arange(v0 + .06, v1 - .08, .3) for u, w in zip(rng.uniform(u0, u1 - .5, int((u1 - u0) * .8) + 1), rng.uniform(.5, 1.3, 99))]
    ardosia(f, *U(.15, 7.6), 3.1, 6.05); a, b = U(8., W - 8.); F = 1.7       # moldura branca saliente
    caixa(B['mobil'], f, a, b, 2.75, 3.1, 0, F, BR, .1, 'fbced'); caixa(D_, f, a, b, 6., 6.32, 0, F, BR, .1, 'fbced')
    for u in (a, b - .3): caixa(D_, f, u, u + .3, 3.1, 6., 0, F, BR, .1, 'fed')
    caixa(D_, f, a + 1., b - 1.6, 3.15, 5.4, .02, .05, CX, .4, 'f'); caixa(D_, f, a + 1.1, b - 1.7, 3.2, 4.7, .05, .06, VIDRO, .9, 'f'); [caixa(D_, f, a + 1.1, b - 1.7, v, v + .05, .06, .08, (.72, .73, .73), .1, 'fc') for v in np.arange(4.7, 5.35, .11)]
    [caixa(D_, f, a + .3, b - .3, v, v + .035, F - .1, F - .06, INOX, .6, 'fc') for v in (3.4, 3.65, 3.9, 4.1)]; [caixa(D_, f, u, u + .04, 3.1, 4.12, F - .1, F - .05, INOX, .6, 'fed') for u in np.linspace(a + .4, b - .45, 5)]
    caixa(D_, f, *U(1., 5.4), 0, 2.4, 0, .04, (.22, .23, .24), .2, 'fced'); [caixa(D_, f, *U(1., 5.4), v, v + .02, .04, .05, (.12, .12, .13), .1, 'f') for v in (.6, 1.2, 1.8)]; _jan(D_, f, U(9., 3.8)[0], .1, 3.8, 2.3, CX); caixa(D_, f, *U(7., 1.1), 0, 2.4, 0, .05, (.10, .10, .11), .2, 'fced')
    for k, r in enumerate(R):
        if r is f: continue
        ardosia(r, .1, r.L * .4, 0, 3., n=k + 1); [_jan(D_, r, u, v, 2., h, CX) for u in np.arange(r.L * .45, r.L - 2.2, 3.4) for v, h in ((.9, 1.5), (3.6, 1.9))]
# ---------------------------------------------------------------- pecas
def _baliza(m, c, d, y, cor, larg=3., alt=2.):
    B = m.chunks[m.cid(*c)]; t = np.array([-d[1], d[0]]); r = Ref(c - t * larg / 2, c + t * larg / 2, y); s = 1 if r.n @ d > 0 else -1; M = B['mobil']
    for u in (0, larg): caixa(M, r, u - .05, u + .05, 0, alt, -.05, .05, cor, .2, 'fted'); caixa(B['detalhe'], r, u - .03, u + .03, .0, .06, *sorted((0, -s * 1.1)), cor, .2, 'cfted'); face(B['detalhe'], (r.p(u - .03, alt, 0), r.p(u + .03, alt, 0), r.p(u + .03, 0, -s * 1.1), r.p(u - .03, 0, -s * 1.1)), r.d3(0, .5, -s), (*cor, .1))
    caixa(M, r, -.05, larg + .05, alt - .05, alt + .05, -.05, .05, cor, .2, 'ftcbed'); k = (.75, .78, .76, 1)
    for g in (1, -1): face(B['gradil'], (r.p(0, 0, -s * 1.1), r.p(larg, 0, -s * 1.1), r.p(larg, alt, 0), r.p(0, alt, 0)), r.d3(0, .4 * g, -s * g), k, ((0, 0), (larg * 1.2, 0), (larg * 1.2, 1), (0, 1)))
def _muro(m, pts, alto, cor, fundo=1.2, passo=3.):
    c = np.array(LineString(pts).segmentize(passo).coords); h = np.array([_y(m, p) for p in c]) + alto; [murete(m, a, b, min(_y(m, a), _y(m, b)) - fundo, u, v, cor) for a, b, u, v in zip(c[:-1], c[1:], h[:-1], h[1:]) if math.dist(a, b) > .1]
def _painel(m, a, b, v0, v1, y, cor, tx='', ct=(.10, .12, .16)):
    r = Ref(np.asarray(a, float), np.asarray(b, float), y); D_ = m.chunks[m.cid(*r.a)]['detalhe']; caixa(D_, r, 0, r.L, v0, v1, -.02, .02, cor, .1, 'ftcbed'); tx and [_placa(m, *r.p(r.L / 2, (v0 + v1) / 2, .04 * s), r.n * s, r.L * .85, (v1 - v0) * .5, tx, cor, ct) for s in (1, -1)]
LETRAS = {'V': [((0, 1), (.4, 0), (.8, 1))], 'I': [((.15, 0), (.15, 1))], 'L': [((.05, 1), (.05, 0), (.6, 0))], 'A': [((0, 0), (.4, 1), (.8, 0)), ((.2, .38), (.6, .38))], 'M': [((0, 0), (.08, 1), (.45, .4), (.82, 1), (.9, 0))], 'O': [((.4, 0), (.05, .25), (.05, .75), (.4, 1), (.75, .75), (.75, .25), (.4, 0))], 'R': [((.05, 0), (.05, 1), (.55, .95), (.6, .6), (.05, .5), (.65, 0))]}
LARG = dict(V=.8, I=.3, L=.6, A=.8, M=.9, O=.8, R=.65)
def _pintura(m, r, u0, v0, h, texto, cores, contorno, o=.014):
    """Letras grossas pintadas a spray, desenhadas de raiz com tracos."""
    D_ = m.chunks[m.cid(*(r.a + r.t * u0))]['detalhe']; u = u0
    for k, ch in enumerate(texto):
        if ch == ' ': u += .5 * h; continue
        g = shapely.union_all([LineString([(u + x * h * .95 + .05 * h * math.sin(7 * z + k), v0 + z * h * (1 + .08 * math.sin(k * 2.3))) for x, z in l]) for l in LETRAS[ch]])
        for j, (b, c) in enumerate(((.2, contorno), (.125, cores[k % len(cores)]))):
            for q in m.polys(g.buffer(b * h, quad_segs=3).simplify(.01)):
                v, t = m.tri2d(q); n = r.d3(0, 0, 1)
                for a in t.reshape(-1, 3): face(D_, [r.p(*v[i], o + j * .008) for i in (a[0], a[1], a[2], a[2])], n, (*c, 0))
        q = [r.p(u + .02 * h, v0 + .72 * h, o + .02), r.p(u + .1 * h, v0 + .72 * h, o + .02), r.p(u + .1 * h, v0 + .86 * h, o + .02), r.p(u + .02 * h, v0 + .86 * h, o + .02)]; face(D_, q, r.d3(0, 0, 1), (.85, .85, .85, 0)); u += (LARG[ch] + .32) * h
def _mesa(m, p, ang):
    d = np.array([math.cos(ang), math.sin(ang)]); r = Ref(p - d * .9, p + d * .9, _y(m, p)); M = m.chunks[m.cid(*p)]['mobil']; MD = (.24, .17, .11); caixa(M, r, 0, 1.8, .70, .76, -.38, .38, MD, .1, 'fctedb'); [caixa(M, r, 0, 1.8, .40, .45, s, s + .28, MD, .1, 'fctedb') for s in (-.85, .57)]; [caixa(M, r, u, u + .1, 0, .7, -.75, .75, MD, .1, 'fted') for u in (.25, 1.45)]
def _ponte(m, a, b, y, larg=1.3, alto=.75):
    """Ponte de passeio em arco, com corrimao de ferro verde."""
    r = Ref(a, b, y); M = m.chunks[m.cid(*((a + b) / 2))]; D_ = M['detalhe']; n = 12; u = np.linspace(0, r.L, n + 1); h = .08 + alto * np.sin(np.pi * u / r.L); FV = (.06, .13, .10)
    for i in range(n):
        for s, c, k in ((0, (.34, .26, .18), 'tabuleiro'), (-.14, FV, 'x')): q = [r.p(u[i], h[i] + s, larg / 2), r.p(u[i + 1], h[i + 1] + s, larg / 2), r.p(u[i + 1], h[i + 1] + s, -larg / 2), r.p(u[i], h[i] + s, -larg / 2)]; face(M['mobil'] if k != 'x' else D_, q, (0, 1 if k != 'x' else -1, 0), (*c, .1))
        for o in (-larg / 2, larg / 2):
            for v, w in ((-.14, .18), (.45, .04), (.95, .06)):
                for z in (1, -1): face(D_, [r.p(u[i], h[i] + v, o + z * .02), r.p(u[i + 1], h[i + 1] + v, o + z * .02), r.p(u[i + 1], h[i + 1] + v + w, o + z * .02), r.p(u[i], h[i] + v + w, o + z * .02)], r.d3(0, 0, z), (*FV, .4))
    for i in range(0, n + 1): [caixa(D_, r, u[i] - .02, u[i] + .02, h[i] - .1, h[i] + 1., o - .02, o + .02, FV, .4, 'fted') for o in (-larg / 2, larg / 2)]
def _lago(m):
    y = NIVEL['lago']; PD = (.26, .25, .23); c = np.array(LAGO.exterior.segmentize(1.1).coords); rng = np.random.default_rng(4)
    for a, b in zip(c[:-1], c[1:]): t = (b - a) / max(math.dist(a, b), .01); e = y + rng.uniform(.02, .16); murete(m, a - t * .06, b + t * .06, y - 1.4, e, e + rng.uniform(-.04, .04), tuple(np.array(PD) * rng.uniform(.8, 1.25)), rng.uniform(.34, .55))
    v, t = m.tri2d(LAGO); m.chunks[m.cid(*LAGO.centroid.coords[0])]['agua'].add(np.c_[v[:, 0], np.full(len(v), y - .22), v[:, 1]], (0, 1, 0), v, 0, (1, 1, 1, 1), m.up(v, t))
    _ponte(m, *D((890, 1195), (1090, 1170)), y); p = D((1100, 1060))[0]; r = Ref(p - [.6, 0], p + [.6, 0], _y(m, p)); M = m.chunks[m.cid(*p)]['mobil']; caixa(M, r, 0, 1.2, -.2, .75, -.6, .6, (.55, .53, .47), 0, 'fctedb'); caixa(M, r, -.08, 1.28, .75, .85, -.68, .68, (.62, .60, .55), 0, 'fctedb')
def _ringue(m, CHAO):
    y = NIVEL['ringue']; c = E((1003, 1118), (1372, 540), (1645, 712), (1276, 1290)); W, N, L, S = c; u = (N - W) / math.dist(N, W); v = (S - W) / math.dist(S, W); CHAO.append((RINGUE, 0, 112)); C_, La = math.dist(W, N), math.dist(W, S)
    J = [LineString([W + u * s, S + u * s]) for s in np.arange(4.2, C_ - 1, 4.2)] + [LineString([W + v * s, N + v * s]) for s in np.arange(La / 5, La - 1, La / 5)]; m.drape(shapely.union_all([j.buffer(.03, cap_style=2) for j in J]), 'detalhe', .03, attr=_cor((.22, .21, .19)))
    for a, b in ((W + v * 1.6, S), (S, L), (L, N), (N, W)):
        murete(m, a, b, y - 1.5, y + .45, y + .45, (.34, .40, .34)); n = max(1, round(math.dist(a, b) / 14)); P = [a + (b - a) * k / n for k in range(n + 1)]; [rede(m.chunks[m.cid(*p)]['detalhe'], p, q, y + .45, y + .45, 3.0, VERDE, .9) for p, q in zip(P[:-1], P[1:])]
    for p, d in (((W + S) / 2 + u * 1.6, u), ((N + L) / 2 - u * 1.6, -u)): _baliza(m, p, d, y + .02, (.05, .30, .18))
    for s, h, w in ((15., 1.5, 3.), (21., 2.2, 1.2)): _painel(m, W + u * s + v * .15, W + u * (s + w) + v * .15, .8, .8 + h, y, (.80, .80, .78), 'BAR DO CAMPO' if w > 2 else '')
def exteriores(m, CHAO):
    if not feito(m): return
    livre = lambda g: g.difference(shapely.union_all([q.intersection(g.buffer(6)) for q in (ruas.alarga(m, .1), m.BU, m.SW)])); CHAO += [(q, k, c) for g, k, c in ((LOTE25.difference(CASA25), 255, 170),) for q in m.polys(livre(g)) if q.area > 1]
    a, b = G((222, 948), (402, 1068)); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); L = math.dist(a, b); m.drape(shapely.union_all([LineString([a + t * s, a + t * s + n * 4.6]).buffer(.05, cap_style=2) for s in np.arange(.6, L, 2.45)]).intersection(LUGARES), 'detalhe', .06, attr=_cor((.80, .80, .78)))
    _muro(m, D((475, 312), (690, 445), (760, 470), (905, 455)), .65, BETAO); _muro(m, MURO, 1.9, BETAO)
    c = MURO[4:7]; fora = np.array([-.5, 1.]); r = lado(MURO[4], MURO[5], 0, fora); u = r.t if r.t[0] > 0 else -r.t; k = math.dist(MURO[4], MURO[5])       # pinturas na ponta do muro, viradas para a rua
    for s, tx, cs, ct in ((k - 13.5, 'VILA', ((.50, .60, .16), (.62, .30, .30), (.62, .58, .54), (.42, .56, .22)), (.05, .05, .06)), (k - 7.2, 'MAIOR', ((.32, .38, .56), (.45, .50, .62)), (.10, .12, .24))):
        a = MURO[4] + u * s; b = a + u * 6.8; y = max(_y(m, a - r.t * 0 + r.n * .3), _y(m, b + r.n * .3)) + .15; q = lado(a, b, y, fora); q.a = q.a + q.n * .115; _pintura(m, q, .4, .12, 1.25, tx, cs, ct)
    # vedacao verde com paineis entre o terreiro e o campo, e nos topos
    import equipamentos
    P = G((522, 902), (640, 985)); Q = G((522, 890), (806, 476)); rng = np.random.default_rng(9); TX = (('PADARIA', AMAR), ('VILA MAIOR', (.82, .82, .80)), ('', (.82, .82, .80)), ('OFICINA', AZUL), ('CAFÉ', VERM), ('', AMAR), ('TALHO', (.82, .82, .80)), ('FLORISTA', (.12, .36, .20))); j = 0
    for a, b in ((P[0], P[1]), (Q[0], Q[1])):
        n = max(1, round(math.dist(a, b) / 12)); K = [a + (b - a) * i / n for i in range(n + 1)]
        for p, q in zip(K[:-1], K[1:]):
            y0, y1 = _y(m, p), _y(m, q); rede(m.chunks[m.cid(*p)]['detalhe'], p, q, y0 + .1, y1 + .1, 2.1, VERDE, 1.1); t = (q - p) / math.dist(p, q)
            for s in (1.6, 6.8): tx, cor = TX[j % len(TX)]; j += 1; _painel(m, p + t * s, p + t * (s + 3.), 1.0, 1.95, (y0 + y1) / 2 + .1, cor, tx, (.88, .88, .88) if sum(cor) < 1.4 else (.08, .12, .30))
    g0, g1 = G((650, 428), (395, 795)); d = (g1 - g0) / math.dist(g0, g1); [equipamentos._baliza(m, p, e, 5., 2.) for p, e in ((g0, d), (g1, -d))]       # campo de terra ao lado
    _ringue(m, CHAO); _lago(m)
    for p, a in zip(D((1185, 1140), (1225, 1200), (1290, 1160), (1200, 1345), (1195, 1435)), (.2, .5, -.2, 1.4, 1.5)): _mesa(m, p, a)
    for p in D((985, 960), (1165, 1060), (1130, 1310), (900, 1330)): m.centro._globo(m, p)
    # muro de pedra escura e portao do 25
    LS = (.085, .088, .095); W = G((38, 948), (100, 964), (143, 976)); c = np.array(LineString(W).segmentize(3.).coords); h = [_y(m, p) + (2. if i < 3 else 1.6) for i, p in enumerate(c)]; rng = np.random.default_rng(5)
    for a, b, ha, hb in zip(c[:-1], c[1:], h[:-1], h[1:]):
        t_ = max(ha, hb); y0 = min(_y(m, a), _y(m, b)); murete(m, a, b, y0 - 1, t_, t_, LS, .3); r = lado(a, b, y0, np.array([-.2, 1.])); D_ = m.chunks[m.cid(*a)]['detalhe']; [caixa(D_, r, q, min(q + w, r.L), v, v + .06, .15, .175, (*(np.array((.12, .125, .135)) * rng.uniform(.6, 1.35)),), .1, 'fc') for v in np.arange(.1, t_ - y0 - .08, .14) for q, w in zip(rng.uniform(0, r.L - .4, 2), rng.uniform(.3, .9, 2))]
    a, b = G((143, 976), (172, 984)); y = max(_y(m, a), _y(m, b)); r = lado(a, b, y, np.array([-.2, 1.])); M = m.chunks[m.cid(*a)]['mobil']; caixa(M, r, .05, r.L - .05, .06, 1.6, -.03, .03, (.12, .13, .15), .2, 'fted'); [caixa(M, r, .05, r.L - .05, v, v + .03, .03, .04, (.32, .33, .35), .2, 'fc') for v in (.45, .85, 1.25)]; murete(m, *G((172, 984), (182, 987)), y - 1, y + 1.7, y + 1.7, LS, .4); _muro(m, G((182, 987), (207, 862), (212, 766)), 1.3, (.80, .80, .78))
    m.OCUPADO += [RINGUE.buffer(1), RELVADO, CANTEIRO, TERREIRO, LUGARES, PASS_N, LOTE25]
def relvados(m): return [RELVADO.difference(LAGO.buffer(.3)), CANTEIRO] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    N = list(D((590, 485), (757, 505), (1090, 540), (1225, 622), (1318, 675), (1400, 728), (1490, 748), (1600, 778), (1705, 848), (1790, 905))) + list(E((70, 580), (175, 650), (365, 775), (570, 925), (690, 995), (780, 1055))) + list(D((822, 672), (1050, 672), (1140, 728), (1240, 795), (1340, 862), (1440, 925), (1530, 985), (1625, 1050), (1725, 1118), (790, 830), (690, 945), (712, 1390)))
    J = zip(D((955, 725), (1035, 778), (1130, 838), (1230, 892), (868, 905), (1045, 872), (1130, 960), (1218, 1015), (1370, 985), (1450, 1020), (1120, 1135), (820, 1165), (785, 1300), (1255, 1275), (1250, 1370), (1070, 1378), (1095, 1472), (1225, 1478), (1085, 1278), (1172, 1565), (1265, 1600), (1590, 1140), (900, 1460), (560, 395), (500, 385)), (.5, .5, .55, .55, .5, .4, .4, .45, .85, .7, .75, 1.05, .6, .55, .5, .5, .5, .5, .55, .6, .8, .5, .3, .4, .35))
    return [(*p, 2, .36 + .06 * math.sin(i * 1.9)) for i, p in enumerate(N)] + [(*p, 2, s) for p, s in J]
