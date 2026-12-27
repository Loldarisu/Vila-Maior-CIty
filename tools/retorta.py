"""Rua da Retorta (Sandim) e o rio que passa por baixo dela, pedidos pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: eixo da rua, sitio da ponte, curso do rio, casa de pedra da Travessa do Marco, casa do 753 e vinha. Aproximado, visto nas capturas: guardas verdes, muretes, vedacoes, canicos. Estimado: nivel da agua e profundidade do leito (o relevo Copernicus tapa o vale com a copa das arvores). A rua real tem 3 a 4 m; no jogo tem 4,8 m para o transito se cruzar."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, dentro
from gassamar import lado, murete, rede
from bar75 import _y, _anel, VIDRO

A = lambda *p: X(*[(-2710 + x * .2333333, -1440 + z * .2333333) for x, z in p])       # ortofoto geral
R2 = lambda *p: X(*[(-2615 + x * .0588235, -1325 + z * .0588235) for x, z in p])      # ortofoto da ponte
M3 = lambda *p: X(*[(-2185 + x * .08, -1370 + z * .08) for x, z in p])                # ortofoto da Travessa do Marco
EIXO = LineString(np.r_[A((1266, 1085), (1263, 1030), (1256, 960), (1215, 893), (1130, 868), (1020, 857), (920, 855), (760, 826), (650, 775)), R2((660, 1005), (560, 905), (478, 810), (432, 735), (440, 665), (500, 605), (560, 583), (640, 578), (740, 607), (850, 662), (960, 735), (1080, 820), (1200, 875), (1330, 888), (1500, 860), (1640, 818)), A((900, 668), (1000, 605), (1060, 582), (1200, 545), (1400, 518), (1480, 490), (1580, 462), (1700, 474), (1800, 492)), X((-2262, -1319), (-2230, -1313.5), (-2185, -1306), (-2150, -1301), (-2125, -1298.5), (-2108, -1297))])
PONTE = R2((500, 605))[0]
_RIO = [(*p, h) for p, h in zip(A((1450, 1370), (1500, 1290), (1560, 1200), (1612, 1110), (1640, 1000), (1628, 905), (1550, 835), (1400, 800), (1250, 765), (1120, 735), (1000, 722), (880, 728), (760, 738), (680, 738)), (82., 81.8, 81.5, 81.3, 81., 80.9, 80.7, 80.5, 80.4, 80.3, 80.25, 80.2, 80.15, 80.1))] + [(*p, h) for p, h in zip(R2((780, 900), (680, 790), (600, 700), (500, 605), (468, 510), (490, 420), (540, 345), (650, 255), (900, 125), (1200, 0)), (80.1, 80.08, 80.05, 80., 79.97, 79.95, 79.9, 79.8, 79.6, 79.4))] + [(*p, h) for p, h in zip(A((770, 420), (820, 335), (880, 275), (1000, 215), (1110, 165), (1200, 90), (1290, 20)), (79.2, 79., 78.9, 78.7, 78.5, 78.2, 78.))]
RIO = LineString([p[:2] for p in _RIO])
CASA_P, ANEXO_P, ALA_P = Polygon(M3((980, 950), (1052, 948), (1056, 1086), (977, 1086))), Polygon(M3((977, 1086), (1056, 1086), (1054, 1130), (1050, 1192), (985, 1196))), Polygon(M3((1054, 1130), (1160, 1130), (1160, 1186), (1050, 1192)))
CASA_A = Polygon(A((1364, 1044), (1404, 1030), (1420, 1079), (1380, 1093)))
VINHA = Polygon(R2((640, 440), (820, 330), (1250, 330), (1300, 420), (1090, 600), (980, 640), (900, 590), (770, 520)))
NOMES = ('retorta_pedra', 'retorta_753')
TROCO = []

def feito(m): return dentro(m, RIO) and dentro(m, EIXO)
def estradas(m, roads):
    TROCO.clear()
    if not feito(m): return
    r = next(r for r in roads if r.name == 'Rua Retorta' and r.g.distance(Point(PONTE)) < 12); a, b = m.bairros._parte(r, int(np.argmin(np.hypot(*(r.xz - A((1266, 1085))[0]).T)))); b = min((a, b), key=lambda q: q.g.distance(Point(PONTE))); roads[roads.index(r)] = b; roads.append(a if b is not a else b)
    s = np.minimum(np.hypot(*(b.xz - b.xz[0]).T), np.hypot(*(b.xz - b.xz[-1]).T)); k = np.interp(s, (0, 14), (0, 1)); P = np.array([EIXO.interpolate(EIXO.project(Point(p))).coords[0] for p in b.xz]); b.w = b.wantes = 4.8; b.passeio = .3; m.locais._mexe(b, (P - b.xz) * k[:, None])
    d = np.hypot(*(b.xz - PONTE).T); b.br = b.br | (d < 5.2); b.br[int(np.argmin(d))] = True; TROCO.append(b)
    t = next((q for q in roads if q.cls == 'track' and q.g.distance(Point(M3((950, 1080))[0])) < 6), None)
    if t is not None: t.w = t.wantes = 3.4       # o caminho de monte a direita da casa de pedra: terra, para se entrar de carro
def pavimento(m):
    if not feito(m): return
    b = TROCO[0]; g = b.g.buffer(b.w / 2 + .3, cap_style=2).intersection(shapely.union_all([Polygon(A((1225, 1062), (1305, 1062), (1305, 975), (1225, 975))), Polygon(A((840, 820), (960, 820), (960, 890), (840, 890)))])).intersection(m.RU[1]); m.RU[1] = m.RU[1].difference(g); m.RU[2] = m.RU[2].union(g)       # dois bocados em paralelos, como nas capturas
def passeios(m): return Polygon()
def limpo(): return shapely.union_all([RIO.buffer(3.4), CASA_P.buffer(.5), ANEXO_P, ALA_P, VINHA.buffer(1)])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, shapely.union_all([CASA_P, ANEXO_P]), ((shapely.union_all([CASA_P, ANEXO_P, ALA_P]).buffer(.05, join_style=2), 'retorta_pedra', (140, 88, 84)),)); m.centro.troca(m, bld, CASA_A, ((CASA_A, 'retorta_753', (170, 100, 64)),))
def relevo(m):
    """Abre o leito do rio, sem tocar no pavimento, e assenta as margens baixas acima da agua."""
    if not feito(m): return
    g = RIO.buffer(34); x0, z0, x1, z1 = g.bounds; s = np.s_[int((z0 + m.HALF) // m.G):int((z1 + m.HALF) // m.G) + 2, int((x0 + m.HALF) // m.G):int((x1 + m.HALF) // m.G) + 2]; P = shapely.points(m.X[s], m.Z[s]); d = shapely.distance(RIO, P); u = shapely.line_locate_point(RIO, P); t = [RIO.project(Point(p[:2])) for p in _RIO]; y = np.interp(u, t, [p[2] for p in _RIO])
    e = shapely.distance(m.RALL.intersection(g.buffer(6)).difference(m.DECKS), P); H = m.H[s]; w = np.clip((e - .9) / 1.6, 0, 1); alvo = y - .9 + np.maximum(d - 1.4, 0) * .6; H += np.where(d < 34, np.minimum(alvo - H, 0), 0) * w * np.clip((34 - d) / 8, 0, 1)
    k = (d > 2.6) & (d < 12); H += np.where(k, np.maximum(y + .15 + (d - 2.6) * .03 - H, 0), 0) * w
# ---------------------------------------------------------------- casas
def casa(m, g, qual): c = g.centroid; {'retorta_pedra': _pedra, 'retorta_753': _amarela}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _pedra(m, B):
    D = B['detalhe']; q = m.bairros.moradas; PD = (.74, .63, .52); hi, lo = q._alto(m, CASA_P); y = _y(m, M3((980, 950))[0]) + .05; h = max(3.7, hi + 2.3 - y); c = _anel(CASA_P); m.wall_ring(B, 'muro_pedra', c, lo - 1, y + h, PD, .1, y); m.gable(B, shapely.geometry.polygon.orient(CASA_P, -1), CASA_P.minimum_rotated_rectangle, y + h, .42, .3, np.array((.44, .28, .26)), .3, PD, y, 'muro_pedra', .1)
    f = lado(*M3((980, 950), (1052, 948)), y, np.array([0, -1.])); u = f.L * (.72 if f.t[0] < 0 else .28); caixa(D, f, u - .75, u + .75, 0, 2.3, 0, .06, (.50, .49, .47), 0, 'fced'); caixa(D, f, u - .55, u + .55, 0, 2.1, .06, .08, (.24, .09, .05), .1, 'f'); r = lado(*M3((980, 950), (977, 1086)), y, np.array([-1., 0])); caixa(D, r, r.L * .45, r.L * .45 + .5, 1.4, 1.9, 0, .15, (.55, .53, .48), .1)
    for g, h2, cor in ((ANEXO_P, 2.7, (.50, .49, .47)), (ALA_P, 2.4, PD)):
        a, b = q._alto(m, g); m.wall_ring(B, 'muro_reboco' if g is ANEXO_P else 'muro_pedra', _anel(g), b - 1, a + h2, cor, .1, a); m.hip(B, g, a + h2, .28, .3, np.array((.42, .28, .22)), .3)
    a, b = q._alto(m, ANEXO_P); r = lado(*M3((977, 1088), (985, 1194)), a, np.array([-1., 0])); caixa(D, r, r.L * .4, r.L * .4 + 1.2, 0, 2., 0, .05, (.40, .46, .42), .1, 'fced')
def _amarela(m, B):
    D = B['detalhe']; q = m.bairros.moradas; hi, lo = q._alto(m, CASA_A); y = hi + .1; c = _anel(CASA_A); m.wall_ring(B, 'muro_reboco', c, lo - 1, y + 3.1, (.86, .74, .42), .1, y); m.hip(B, CASA_A, y + 3.1, .40, .6, np.array((.52, .30, .20)), .3)
    for i in range(4): r = Ref(c[i], c[(i + 1) % 4], y); [m.centro._estore(D, r, u, .95, 1.4, 1.3) for u in np.arange(1.4, r.L - 1.6, 3.4)]
# ---------------------------------------------------------------- pecas
def _agua(m):
    c = np.array(RIO.segmentize(4.).coords); t = [RIO.project(Point(p[:2])) for p in _RIO]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; y = np.interp(s, t, [p[2] for p in _RIO]); d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]] * 3.; L, R = c + n, c - n
    for i in range(len(c) - 1): v = np.array([L[i], L[i + 1], R[i + 1], R[i]]); m.chunks[m.cid(*c[i])]['agua'].add(np.c_[v[:, 0], [y[i], y[i + 1], y[i + 1], y[i]], v[:, 1]], (0, 1, 0), v, 0, (1, 1, 1, 1), m.up(v, np.array([0, 1, 2, 0, 2, 3])))
def _canicos(m, p, rng, alto=1.5):
    y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']
    for k in range(14):
        a = rng.uniform(0, 6.28); b = p + rng.uniform(-.75, .75, 2); h = alto * rng.uniform(.6, 1.1); t = np.array([math.cos(a), math.sin(a)]) * .035; q = np.array([-t[1], t[0]]) * rng.uniform(1, 6); c = np.array((.20, .34, .09)) * rng.uniform(.7, 1.25)
        for z in (1, -1): face(D, ((b[0] - t[0], y - .1, b[1] - t[1]), (b[0] + t[0], y - .1, b[1] + t[1]), (b[0] + q[0] * 3 + t[0] * .2, y + h, b[1] + q[1] * 3 + t[1] * .2), (b[0] + q[0] * 3 - t[0] * .2, y + h, b[1] + q[1] * 3 - t[1] * .2)), (q[0] * z, .6, q[1] * z), (*c, .3))
def _borda(m, s0, s1, lado_, fora, passo=3.):
    """Pontos ao longo da rua, 'fora' metros para la da berma; lado_ 1 = direita de quem vai para norte e depois nascente."""
    b = TROCO[0]; s = np.linspace(s0, s1, max(2, int(abs(s1 - s0) / passo) + 1)); o = []
    for q in s: t = np.array(m.tang(b, q)); o.append(np.array(m.at(b, q)) + np.array([-t[1], t[0]]) * lado_ * (b.w / 2 + fora))
    return np.array(o)
def exteriores(m, CHAO):
    if not feito(m): return
    rng = np.random.default_rng(31); b = TROCO[0]; _agua(m); S = lambda p: b.g.project(Point(p)) * b.L / b.g.length; sp = S(PONTE); VD = (.05, .24, .12); ida = 1 if S(A((1256, 960))[0]) < sp else -1
    # guardas verdes de tubo na ponte
    for l in (1, -1):
        P = _borda(m, sp - 9, sp + 9, l, .12, 1.8); ys = [float(np.interp(S(p), b.t, b.h)) for p in P]; D = m.chunks[m.cid(*PONTE)]
        for i, (p, y) in enumerate(zip(P, ys)):
            tubo(D['detalhe'], *p, y - .3, y + 1.02, .035, VD, .4, 6)
            if i + 1 < len(P):
                q, z = P[i + 1], ys[i + 1]; r = Ref(p, q, 0)
                for v in (.98, .55):
                    for o in (1, -1): face(D['mobil'], (r.p(0, y + v - .035, o * .03), r.p(r.L, z + v - .035, o * .03), r.p(r.L, z + v + .035, o * .03), r.p(0, y + v + .035, o * .03)), r.d3(0, 0, o), (*VD, .3))
                    face(D['mobil'], (r.p(0, y + v + .035, .03), r.p(r.L, z + v + .035, .03), r.p(r.L, z + v + .035, -.03), r.p(0, y + v + .035, -.03)), (0, 1, 0), (*VD, .3))
    # encontros de pedra por baixo do tabuleiro
    t = np.array(m.tang(b, sp)); n = np.array([-t[1], t[0]])
    for g in (-1, 1): c = PONTE + t * g * 4.6; y = float(np.interp(sp + g * 4.6, b.t, b.h)); l = c - n * (b.w / 2 + .3), c + n * (b.w / 2 + .3); murete(m, *l, 78.6, y - .9, y - .9, (.36, .34, .30), .7)
    # murete baixo de pedra do lado do rio, a seguir a ponte
    dr = lambda p: 1 if (np.asarray(p) - np.array(m.at(b, S(p)))) @ np.array([-m.tang(b, S(p))[1], m.tang(b, S(p))[0]]) > 0 else -1
    lr = dr(R2((880, 820))[0]); s0, s1 = S(R2((700, 590))[0]), S(R2((1200, 875))[0]); P = _borda(m, s0, s1, lr, .35, 1.6); H_ = [_y(m, p) + .34 for p in P]; [murete(m, p, q, min(u, v) - 1.4, u, v, tuple(np.array((.50, .47, .42)) * rng.uniform(.8, 1.15)), .34) for p, q, u, v in zip(P[:-1], P[1:], H_[:-1], H_[1:])]
    # vedacao de rede com postes de madeira do lado do vale
    lv = dr(A((1000, 800))[0]); s0, s1 = S(A((1258, 965))[0]), S(A((830, 840))[0]); P = _borda(m, s0, s1, lv, .9, 9.); MD = (.30, .25, .20)
    for p, q in zip(P[:-1], P[1:]): rede(m.chunks[m.cid(*p)]['detalhe'], p, q, _y(m, p), _y(m, q), 1.25, MD, 1.6)
    # 753: muro de placas de betao, portao e contentor
    P = _borda(m, S(A((1264, 1068))[0]), S(A((1256, 985))[0]), dr(A((1300, 1020))[0]), 1.1, 2.4); BT = (.50, .49, .46)
    for i, (p, q) in enumerate(zip(P[:-1], P[1:])):
        y = max(_y(m, p), _y(m, q)); M = m.chunks[m.cid(*p)]
        if i in (3, 4): r = Ref(p, q, y); caixa(M['mobil'], r, 0, r.L, .1, 1.7, -.03, .03, (.30, .33, .33), .4, 'fted'); continue
        murete(m, p, q, y - 1.2, y + 1.7, y + 1.7, tuple(np.array(BT) * (1 if i % 2 else .94)), .12); r = Ref(p, p + (q - p) * .06, y); caixa(M['detalhe'], r, -.08, .08, -.3, 1.8, -.12, .12, (.46, .45, .43), 0, 'fcted')
    p = P[-1] + (P[-1] - P[-2]) * .5; r = Ref(p - [.55, 0], p + [.55, 0], _y(m, p)); M = m.chunks[m.cid(*p)]['mobil']; caixa(M, r, 0, 1.1, .1, 1.15, -.5, .5, (.06, .24, .12), .2, 'fctedb'); caixa(M, r, -.05, 1.15, 1.15, 1.25, -.55, .55, (.05, .18, .09), .2, 'fctedb')
    # canicos nas margens perto da rua
    for s in np.arange(RIO.project(Point(R2((780, 900))[0])) - 34, RIO.project(Point(R2((780, 900))[0])) + 75, 2.1):
        c = np.array(RIO.interpolate(s).coords[0]); t = np.array(RIO.interpolate(s + 1).coords[0]) - c
        for g in (1, -1):
            p = c + np.array([-t[1], t[0]]) * g * rng.uniform(2.9, 4.1)
            if rng.random() < .75 and m.RALL.distance(Point(p)) > 1.4 and m.DECKS.distance(Point(p)) > 1: _canicos(m, p, rng)
    # vinha baixa em fiadas
    u = R2((1250, 330))[0] - R2((640, 440))[0]; u = u / np.hypot(*u); n = np.array([-u[1], u[0]]); c = np.array(VINHA.centroid.coords[0])
    for k in np.arange(-14, 14.1, 2.6):
        for l in m.lines(LineString([c + n * k - u * 40, c + n * k + u * 40]).intersection(VINHA)):
            if l.length < 4: continue
            p, q = np.array(l.coords[0]), np.array(l.coords[-1]); N_ = max(1, int(l.length / 1.1)); P = [p + (q - p) * i / N_ for i in range(N_ + 1)]; D = m.chunks[m.cid(*p)]['detalhe']
            for i, (a, z) in enumerate(zip(P[:-1], P[1:])):
                y = (_y(m, a) + _y(m, z)) / 2; r = Ref(a, z, y); h = rng.uniform(1.0, 1.6); e = rng.uniform(.14, .38); o = rng.uniform(-.12, .12); caixa(D, r, -.1, r.L * rng.uniform(.7, 1.1), rng.uniform(.3, .6), h, o - e, o + e, tuple(np.array((.17, .27, .07)) * rng.uniform(.75, 1.25)), .3, 'fctbed'); i % 4 == 0 and tubo(D, *a, y - .1, y + 1.6, .05, MD, 0, 5)
    # travessa do Marco: muro de cimento e cancela de rede ao lado da casa de pedra
    a, z, w = M3((1005, 742), (1003, 895), (988, 940)); [murete(m, p, q, min(_y(m, p), _y(m, q)) - 1, _y(m, p) + 1.2, _y(m, q) + 1.2, (.62, .61, .58), .2) for p, q in ((a, (a + z) / 2), ((a + z) / 2, z))]; rede(m.chunks[m.cid(*z)]['detalhe'], z, w, _y(m, z), _y(m, w), 1.4, (.30, .32, .30), .5)
    m.OCUPADO += [RIO.buffer(3), CASA_P, ANEXO_P, ALA_P, VINHA]
def relvados(m): return []
def arvores(m):
    if not feito(m): return []
    return [(*p, 2, s) for p, s in zip(R2((830, 1010), (905, 1000), (980, 930), (640, 800), (385, 520), (400, 420), (440, 330), (700, 170), (780, 110)), (1., 1.1, .9, .6, .7, .9, 1., .9, .8))] + [(*p, 2, 1.15) for p in M3((880, 1060), (860, 1160))]
