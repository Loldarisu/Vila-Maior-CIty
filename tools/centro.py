"""Centro de Vila Maior, pedido pelo dono do projeto com capturas a 26/12/2026: talho e cruzeiro, parque da igreja, Alameda Central, centro social e pre da Rua do Parque Desportivo. Para locais.py.
Real, medido nas Ortofotos 2021 da DGT: contornos, arvores, relvados, muros e fim da rua. Aproximado, visto nas capturas: alturas, janelas, letreiros e aparelhos."""
import math, sys
import ruas
import bairros
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, _tampa, dentro
from gassamar import lado, murete

A = lambda *p: X(*[(-1610 + x / 25, -18 + z / 25) for x, z in p])            # pontos lidos na ortofoto, igreja
Q = lambda *p: X(*[(-1555 + x / 25, -8 + z / 25) for x, z in p])             # Alameda Central
S = lambda *p: X(*[(-1540 + x / 18.75, -55 + z / 18.75) for x, z in p])      # centro social
P = lambda *p: X(*[(-1415 + x / 16.667, -100 + z / 16.667) for x, z in p])   # pre
GRAN, LANCIL, CAL, VIDRO, CAIX = (.66, .63, .57), (.72, .71, .67), (.93, .93, .91), (.07, .09, .11), (.16, .16, .17)

# ---- talho e cruzeiro da Rua do Padrao
_a = X((-1751.6, 83.3))[0]; _t = np.array([.788, .616]); _n = np.array([-.616, .788])
TALHO = Polygon([_a, _a + _t * 14.6, _a + _t * 14.6 + _n * 9.4, _a + _n * 9.4]); CRUZ = X((-1733.6, 84.3))[0]
# ---- Alameda Central
ZONA = Polygon([*A((60, 520), (300, 480), (800, 620)), *Q((0, 560), (700, 760), (1420, 985), (1432, 1030), (1335, 1300), (1040, 1190), (620, 1095), (0, 890)), *A((1080, 1045), (865, 1075), (770, 930), (760, 800), (380, 690), (375, 600), (270, 565), (30, 635))])
RELVA = [Polygon([*A((1105, 775), (1180, 745)), *Q((0, 600), (365, 690), (365, 805), (290, 845), (90, 775)), *A((1200, 965), (1085, 925))]), Polygon(Q((430, 700), (560, 740), (660, 800), (640, 860), (590, 900), (480, 855), (420, 810)))]
TERRACO = Polygon(A((775, 830), (860, 850), (920, 880), (940, 1010), (865, 1075), (740, 1030), (775, 930)))
ESC_E = (A((790, 720), (890, 735), (985, 815), (1080, 1045)), A((785, 830), (860, 850), (920, 880), (940, 1010)))          # degraus: linha de baixo e linha de cima
ESC_N = (A((22, 588), (258, 512)), A((38, 636), (272, 566)))
BANCOS = [Q(*q) for q in (((755, 900), (860, 850)), ((940, 950), (990, 925)), ((1035, 880), (1085, 860)), ((1250, 960), (1275, 1010)), ((1230, 1085), (1255, 1060)), ((1335, 1070), (1370, 1055)))]
GLOBOS = [*A((1130, 800), (1330, 1000), (700, 760)), *Q((300, 700), (650, 830), (1000, 900), (1240, 1040), (820, 1000))]
ARV = [(*A((420, 580), (685, 665), (990, 660), (1195, 715), (1130, 925)), *Q((225, 610), (395, 650), (590, 700), (765, 770), (950, 820), (1350, 945), (130, 790), (320, 840), (530, 895), (710, 970), (890, 1020), (1085, 1080), (1300, 1150))), Q((890, 225), (730, 355), (1375, 305), (790, 550), (1150, 650), (1260, 560), (1430, 690), (1440, 790))]
# ---- centro social
SOCIAL = Polygon(S((660, 237), (892, 306), (862, 418), (936, 440), (870, 666), (958, 691), (867, 998), (334, 838), (403, 610), (632, 680), (660, 585), (562, 552)))
PRACA_S = Polygon(S((255, 838), (334, 850), (860, 1010), (900, 890), (985, 640), (1025, 480), (900, 440), (905, 310), (1190, 410), (1150, 530), (880, 1290), (840, 1310), (700, 1375), (560, 1300), (330, 1230), (185, 1180), (215, 940)))
JARDIM_S = Polygon(S((940, 455), (1025, 480), (985, 650), (880, 655))); CANTEIRO = Polygon(S((485, 1100), (580, 1145), (545, 1240), (440, 1190)))
BAIAS = Polygon(S((1440, 300), (1390, 430), (1345, 560), (1300, 740), (1285, 900), (1225, 1110), (1130, 1380), (1000, 1400), (1200, 800), (1380, 280)))
# ---- pre
MURO_P = P((1060, 180), (890, 55), (860, 48), (800, 72), (782, 110), (790, 160), (745, 440), (650, 930), (640, 985), (850, 1265)); FUNDO_P = P((1060, 180), (890, 1170), (850, 1265)); LOTE_P = Polygon([*MURO_P, P((890, 1170))[0]])
PRE = Polygon(P((795, 515), (970, 545), (905, 910), (715, 880))); COURT = Polygon(P((665, 890), (900, 925), (885, 1015), (655, 978))); BORR_P = Polygon(P((890, 230), (1000, 215), (985, 375), (880, 360)))
LARGO_P = Polygon(P((505, 1000), (470, 1200), (428, 1415), (640, 1385), (780, 1335), (838, 1268), (640, 1000)))
FORA = box(*X((-1382, -96), (-1340, 36)).ravel()); MONTE = Polygon(P((425, 1430), (640, 1400), (800, 1350), (900, 1290), (1100, 1000), (1230, 1100), (1200, 1700), (900, 1900), (500, 1800)))
NIVEL = lambda z: np.interp(z, X((0, -97), (0, -72), (0, -44), (0, -36), (0, -25))[:, 1], (174., 176.2, 176.6, 177.3, 178.2))
CHAO = []

def feito(m): return dentro(m, ZONA) and dentro(m, LOTE_P)
def estradas(m, roads):
    m.centro = sys.modules[__name__]; bairros.estradas(m, roads)
    if not feito(m): return
    n = len(roads); roads[:] = [r for r in roads if not (r.cls == 'unknown' and FORA.contains(r.g.centroid))]; m.STATS['caminhos_que_nao_existem_tirados'] = n - len(roads)       # a volta da pre e pelo monte
    j = X((-1369, -110))[0]
    for r in roads:
        if r.name == 'Alameda Central' and r.g.intersects(ZONA.buffer(8)): r.surf = 2; r.w = r.wantes = 5.4; r.speed = min(r.speed, 20)
        if r.name == 'Rua do Parque Desportivo' and r.g.distance(Point(X((-1378, -26))[0])) < 6: r.w = r.wantes = 6.8; m.locais._mexe(r, np.clip((np.hypot(*(r.xz - j).T) - 4) / 14, 0, 1)[:, None] * np.array([-.6, -.1]))
def pavimento(m):
    bairros.bar75.pavimento(m); bairros.quinta.pavimento(m); bairros.capelas.pavimento(m); [q.pavimento(m) for q in bairros.OUTROS]
    if not feito(m): return
    m.RU[1] = shapely.union_all([m.RU[1], LARGO_P, BAIAS]); v = np.array([1.23, -4.22]); q = m.locais.I((392, 228), (694, 336)); g = Polygon([q[0], q[1], q[1] + v, q[0] + v]); m.RU[2] = shapely.union_all([m.RU[2], g.intersection(m.RU[1])]); m.RU[1] = m.RU[1].difference(g)
def vazio(era): return [PRE.representative_point().buffer(.2), {'medida': True, 'telha': (150, 92, 74), 'local': 'vazio', 'era': era}]
def troca(m, bld, zona, novos):
    """Troca as casas de uma zona pelas feitas a mao sem mudar a ordem da lista: o aspeto de todas as outras casas depende do lugar que ocupam. 'era' guarda a casa trocada, para build_map gastar os mesmos sorteios."""
    ix = [i for i, b in enumerate(bld) if not b[1].get('local') and b[0].intersection(zona).area >= .25 * b[0].area]; novos = [[orient(g, -1), {'medida': True, 'telha': c, 'local': k}] for g, k, c in novos]
    for n, i in enumerate(ix):
        q = novos[n] if n < len(novos) else [novos[0][0].representative_point().buffer(.2), {'medida': True, 'telha': novos[0][1]['telha'], 'local': 'vazio'}]; q[1]['era'] = bld[i]; bld[i] = q
    bld += [[g, {**p, 'extra': True}] for g, p in novos[len(ix):]]
def edificios(m, bld):
    if feito(m): troca(m, bld, shapely.union_all([TALHO, SOCIAL, PRE, PRACA_S, LOTE_P, TERRACO]), ((TALHO, 'talho', (146, 96, 80)), (SOCIAL, 'social', (150, 148, 144)), (PRE, 'pre', (150, 92, 74))))
    bairros.edificios(m, bld)
def passeios(m):
    if not feito(m): return bairros.passeios(m)
    p = LineString(MURO_P[1:]); return shapely.union_all([p.buffer(2.4, single_sided=True), p.buffer(-2.4, single_sided=True)]).difference(LOTE_P).union(bairros.passeios(m))
def limpo(): return shapely.union_all([bairros.limpo(), ZONA, PRACA_S, SOCIAL.buffer(1.5), LOTE_P.buffer(1), LARGO_P, MONTE, BAIAS, TALHO.buffer(.5), Point(CRUZ).buffer(2)])
def relevo(m):
    """Lote da pre em patamar por cima da rua, e canteiro do centro social."""
    bairros.relevo(m)
    if not feito(m): return
    i = shapely.contains_xy(LOTE_P.buffer(-1.6), m.X, m.Z); f = np.interp(m.Z[i], X((0, -37), (0, -27))[:, 1], (1., 0.)); m.H[i] = NIVEL(m.Z[i]) * f + m.H[i] * (1 - f)       # a sul encosta ao terreno
def _y(m, p): return float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])

# ---------------------------------------------------------------- edificios
def casa(m, g, qual):
    c = g.centroid; novo = next((q for q in bairros.OUTROS if qual in q.NOMES), None); return novo.casa(m, g, qual) if novo else bairros.capelas.casa(m, g, qual) if qual in bairros.capelas.NOMES else bairros.quinta.casa(m, g, qual) if qual in bairros.quinta.NOMES else bairros.bar75.casa(m, g, qual) if qual in bairros.bar75.NOMES else bairros.casa(m, g, qual) if qual in ('palheira', 'papillon', 'escola') else {'talho': _talho, 'social': _social, 'pre': _pre, 'vazio': lambda *a: None}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _estore(D, r, u, v, w, h): m = .08; caixa(D, r, u - m, u + w + m, v - m, v + h + m, 0, .04, GRAN, 0, 'fcbed'); caixa(D, r, u, u + w, v, v + h * .72, .04, .05, VIDRO, .9, 'f'); [caixa(D, r, u, u + w, v + h * (.3 + .07 * k), v + h * (.355 + .07 * k), .05, .07, (.84, .81, .73), 0, 'fc') for k in range(10)]
def _montra(D, r, u, v, w, h, aro=CAIX, n=1):
    caixa(D, r, u - .1, u + w + .1, v - .1, v + h + .1, 0, .04, aro, 0, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .04, .05, VIDRO, .9, 'f'); [caixa(D, r, u + w * k / n - .03, u + w * k / n + .03, v, v + h, .05, .08, aro, .1, 'fed') for k in range(1, n)]
def _talho(m, B):
    D = B['detalhe']; c = np.array(orient(TALHO, -1).exterior.coords)[:-1]; am = (.95, .70, .26); f = lado(_a, _a + _t * 14.6, 0, -_n); L = f.L; f.y = y = max(_y(m, f.a + f.t * u + f.n * .6) for u in (1, L / 2, L - 1)) + .1; y0 = min(_y(m, q) for q in c) - .8; e = y + 6.
    m.wall_ring(B, 'muro_reboco', c, y0, e, am, .1, y); m.hip(B, Polygon(c), e, .42, .5, np.array([.40, .33, .30]), .3); u = lambda x: x      # da esquerda para a direita, visto da rua
    esq = f.t @ np.array([-.788, -.616]) > 0; U = (lambda a, w: a) if esq else (lambda a, w: L - a - w)       # visto da rua a esquerda e o lado de sul
    caixa(D, f, 0, L, -.6, .32, 0, .05, GRAN, 0, 'fc'); caixa(D, f, 0, L, e - .3, e - .12, 0, .1, GRAN, 0, 'fcb')
    _montra(D, f, U(1.5, 3.1), .75, 3.1, 1.9, GRAN, 2); _montra(D, f, U(5.4, 1.15), .05, 1.15, 2.6, GRAN); _montra(D, f, U(7.3, 3.1), .75, 3.1, 1.9, GRAN, 2); caixa(D, f, U(11.4, 1.1), U(11.4, 1.1) + 1.1, .05, 2.65, 0, .06, (.38, .50, .54), .1, 'fced')
    caixa(D, f, U(.5, 13.4), U(.5, 13.4) + 13.4, 2.88, 3.72, 0, .16, (.05, .05, .055), .2); p = f.p(L / 2, 3.3, .18); _placa(m, *p, f.n, 7.4, .74, 'TALHO VILA MAIOR', (.05, .05, .055), (.93, .16, .15))
    for s in (-1, 1):
        for k in range(5): q = L / 2 + s * (4.15 + .42 * k); caixa(D, f, q - .07, q + .07, 3.23, 3.37, .16, .175, (.92, .92, .92), .1, 'f')
        q = L / 2 + s * 6.3; caixa(D, f, q - .24, q + .24, 3.05, 3.55, .16, .175, (.85, .84, .80), .1, 'f')
    for a in (1.9, 5.3, 8.6, 11.7): _estore(D, f, U(a, 1.35), 4.0, 1.35, 1.35)
    for r in (Ref(c[k], c[(k + 1) % 4], y) for k in range(4)):
        if r.n @ f.n > .5: continue
        for a in np.arange(1.6, r.L - 1.6, 3.2): _estore(D, r, a, 4.0, 1.2, 1.25)
def _social(m, B):
    """Planta com o alpendre da entrada recortado e a fachada por cima dele, como na captura."""
    D = B['detalhe']; cor = (.83, .80, .74); a, b = S((958, 691), (867, 998)); f = lado(a, b, 0, np.array([.96, .28])); n = -f.n; t = (b - a) / math.dist(a, b); y = f.y = _y(m, a + t * 3 + f.n * 2) + .62; e = y + 4.1
    r0, r1 = a + t * 1.2, a + t * 6.2; oco = Polygon([r0 - n * .5, r1 - n * .5, r1 + n * 2.4, r0 + n * 2.4]); pl = orient(SOCIAL.difference(oco), -1); c = np.array(pl.exterior.coords)[:-1]; y0 = min(_y(m, q) for q in c) - 1; m.wall_ring(B, 'muro_reboco', c, y0, e, cor, .1, y)
    v, k = m.tri2d(orient(SOCIAL, -1)); B['cobertura'].add(np.c_[v[:, 0], np.full(len(v), e - .3), v[:, 1]], (0, 1, 0), v, 0, (.42, .42, .41, .1), m.up(v, k)); R = np.array(orient(SOCIAL, -1).exterior.coords)
    for p, q in zip(R[:-1], R[1:]): caixa(D, Ref(p, q, e), 0, math.dist(p, q), -.02, .1, -.2, .06, (.36, .36, .36), .1)
    w = lado(r0, r1, y, f.n); caixa(B['muro_reboco'], w, 0, w.L, 2.75, 4.1, -2.4, 0, cor, .1, 'ftb'); p = w.p(w.L / 2, 3.4, .03); _placa(m, *p, w.n, 3.1, .34, 'EDIFÍCIO SOCIAL', cor, (.30, .28, .25))
    caixa(B['muro_reboco'], w, 0, w.L, -2, 0, -2.45, .02, LANCIL, .1, 'fc'); fu = lado(r0 + n * 2.4, r1 + n * 2.4, y, f.n); caixa(D, fu, .4, w.L - .4, 0, 2.5, 0, .05, CAIX, .1, 'f'); [caixa(D, fu, .5 + k * .84, .5 + k * .84 + .74, .1, 2.4, .05, .06, VIDRO, .9, 'f') for k in range(5)]
    for k in range(5): caixa(B['muro_reboco'], w, -.5 - .1 * k, w.L + .5 + .1 * k, -1.6, -.14 * (k + 1) + .02, .3 * k, .3 * (k + 1), (.85, .82, .75), .1, 'fced')       # degraus
    s = lado(r1, b, y, f.n); _montra(D, s, 1. if s.t @ t > 0 else s.L - 4.2, 1., 3.2, 1.5, CAIX, 2); po = lado(a, r0, y, f.n); caixa(D, po, po.L / 2 - .1, po.L / 2 + .1, .2, 4, 0, .1, (.8, .8, .8), .1)
    for p, q in zip(R[:-1], R[1:]):       # restantes fachadas: bandas de janelas escuras
        r = Ref(p, q, y)
        if r.L < 5 or r.n @ f.n > .8 and math.dist((p + q) / 2, (a + b) / 2) < 4: continue
        for u in np.arange(1.4, r.L - 3, 5.2):
            if r.L > 20 and u > 9 and u < 14 and r.n[1] > .8: _montra(D, r, u + 3.6, .1, 1.1, 2.2, CAIX)
            _montra(D, r, u, 1.25, 2.9, 1.25, CAIX, 3); base = _y(m, r.a + r.t * (u + 1) + r.n)
            if y - base > 1.9: _montra(D, r, u, -1.3, 2.9, .7, CAIX, 3)
    r = lado(*S((892, 306), (660, 237)), y, S((800, 150))[0] - S((776, 270))[0]); caixa(D, r, r.L / 2 - .5, r.L / 2 + .5, .1, 2.3, 0, .06, CAIX, .2, 'fced')       # escada de servico a norte
    x0 = r.L / 2 - .6; ch = _y(m, r.a + r.t * x0 + r.n * 1.5); d = max(1, int(round((y - ch) / .18))); caixa(D, r, x0, x0 + 1.4, -.1, .02, 0, 1.2, LANCIL, 0); [caixa(D, r, x0 - .28 * (k + 1), x0 - .28 * k, ch - y - .3, -.18 * (k + 1) + .02, 0, 1.2, cor, 0, 'ftce') for k in range(d) if x0 - .28 * (k + 1) > -2]
def _pre(m, B):
    D = B['detalhe']; c = P((795, 515), (970, 545), (905, 910), (715, 880)); g = orient(PRE, -1); y = float(NIVEL(X((0, -58))[0, 1])) + .15; e = y + 2.95; am = (.95, .89, .70); u = (c[3] - c[0]) / math.dist(c[3], c[0]); v = (c[1] - c[0]) / math.dist(c[1], c[0]); L = math.dist(c[3], c[0]); W = math.dist(c[1], c[0])
    ret = lambda o0, o1: np.array(orient(Polygon([c[0] + v * o0, c[0] + v * o1, c[0] + v * o1 + u * L, c[0] + v * o0 + u * L]), -1).exterior.coords)[:-1]
    m.wall_ring(B, 'muro_reboco', ret(2., W), y - 1.5, e, am, .1, y); m.wall_ring(B, 'muro_reboco', ret(0, 2.1), y - 1.5, y, (.7, .69, .66), .1, y); _tampa(m, D, ret(0, 2.1), y + .01, (.66, .52, .44)); _tampa(m, D, ret(0, 2.1), e - .02, (.93, .91, .86), True); mr = orient(Polygon(ret(0, W)), -1); m.gable(B, mr, mr, e, .40, .5, np.array([.44, .32, .28]), .4, am, y, 'muro_reboco', .1)
    f = lado(c[0] + v * 2, c[3] + v * 2, y, -v); z = lado(c[0], c[3], y, -v)
    for k in np.linspace(.2, L - .2, 8): caixa(D, z, k - .12, k + .12, 0, 2.95, -.26, -.02, (.55, .60, .68), .1, 'fted')
    for k, a in enumerate(np.arange(.9, L - 2, 2.55)): _montra(D, f, a, *((.05, 1.1, 2.2) if k in (2, 6) else (.95, 1.7, 1.25)), (.90, .90, .88), 1 if k in (2, 6) else 2)
    for k, cor in enumerate(((.80, .30, .22), (.95, .72, .2), (.35, .60, .32), (.25, .45, .75), (.85, .45, .60))): a = 1.4 + k * 3.9; caixa(D, f, a, a + .5, 1.5, 2., .09, .1, cor, 0, 'f')
    r = lado(c[1], c[2], y, v); [_montra(D, r, a, 1.1, 1.5, 1.1, (.90, .90, .88), 2) for a in np.arange(1.5, L - 2, 3.4)]; q = c[0] + v * (W * .5) + u * (L * .78); caixa(D, Ref(q, q + u * .9, e), 0, .9, 1, 3., -.35, .35, (.80, .72, .60), 0)

# ---------------------------------------------------------------- pecas
def _cor(c): return lambda v: (*c, 0)
def _escada(m, baixo, cima, n, ya, yb):
    """Degraus entre duas linhas com os mesmos pontos: ya em baixo, yb em cima."""
    B = m.chunks[m.cid(*baixo[0])]['muro_reboco']; I = [baixo + (cima - baixo) * k / n for k in range(n + 1)]; ce = cima.mean(0); cor = (.84, .82, .76, .1)
    for k in range(n):
        y = ya + (yb - ya) * (k + 1) / n; h = (yb - ya) / n
        for a, b, c, d in zip(I[k][:-1], I[k][1:], I[k + 1][1:], I[k + 1][:-1]):
            face(B, [(a[0], y, a[1]), (b[0], y, b[1]), (c[0], y, c[1]), (d[0], y, d[1])], (0, 1, 0), cor); f = (a + b) / 2 - (c + d) / 2; g = .6 if k == 0 else .02; face(B, [(a[0], y - h - g, a[1]), (b[0], y - h - g, b[1]), (b[0], y, b[1]), (a[0], y, a[1])], (f[0], 0, f[1]), cor)
        for a, d, o in ((I[k][0], I[k + 1][0], I[k][1]), (I[k][-1], I[k + 1][-1], I[k][-2])): f = a - o; face(B, [(a[0], ya - .6, a[1]), (d[0], ya - .6, d[1]), (d[0], y, d[1]), (a[0], y, a[1])], (f[0], 0, f[1]), cor)
    D = m.chunks[m.cid(*baixo[0])]['detalhe']
    for p, q in ((baixo[0], cima[0]), (baixo[-1], cima[-1])):       # corrimaos
        tubo(D, *p, ya, ya + .95, .025, INOX, .6, 5); tubo(D, *q, yb, yb + .95, .025, INOX, .6, 5); s = np.array([0, .05, 0]); w = np.array([q[1] - p[1], 0, p[0] - q[0]]); A_, B_ = np.array([p[0], ya + .92, p[1]]), np.array([q[0], yb + .92, q[1]]); [face(D, [A_, B_, B_ + s, A_ + s], w * z, (*INOX, .6)) for z in (1, -1)]
def _globo(m, p):
    """Candeeiro de jardim com globo."""
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); tubo(D, *p, y - .2, y + 3.1, .05, (.62, .63, .62), .6); a = np.arange(9) * math.pi / 4; n = [(.06, 3.08), (.2, 3.16), (.25, 3.33), (.2, 3.5), (.04, 3.58)]
    for (r0, h0), (r1, h1) in zip(n[:-1], n[1:]):
        for i in range(8): q = lambda r, h, k: (p[0] + r * math.cos(a[k]), y + h, p[1] + r * math.sin(a[k])); w = a[i] + math.pi / 8; face(D, [q(r0, h0, i), q(r0, h0, i + 1), q(r1, h1, i + 1), q(r1, h1, i)], (math.cos(w), (h0 + h1) / 2 - 3.33, math.sin(w)), (.86, .85, .76, .9))
def _cruzeiro(m):
    B = m.chunks[m.cid(*CRUZ)]['muro_reboco']; y = _y(m, CRUZ); d = np.array([.25, .97]); r = Ref(CRUZ - d * 1.1, CRUZ + d * 1.1, y); M = 1.1; cx = lambda a, v0, v1, o=None, f='fcted', cor=GRAN: caixa(B, r, M - a, M + a, v0, v1, -(o or a), o or a, cor, .1, f)
    cx(.98, -.4, .2); cx(.74, .2, .42); cx(.46, .42, 1.08); cx(.17, 1.08, 4.75); cx(.98, 3.98, 4.32, .165, 'fctbed')
def _stop(m):
    d = np.array([-.975, .22]); r = np.array([.22, .975]) * -1; c = X((-1729.6, 80.0))[0]; L = {'S': ((1, .8), (.8, 1), (.2, 1), (0, .8), (.2, .55), (.8, .45), (1, .2), (.8, 0), (.2, 0), (0, .2)), 'T': ((0, 1), (1, 1), (.5, 1), (.5, 0)), 'O': ((.2, 0), (0, .2), (0, .8), (.2, 1), (.8, 1), (1, .8), (1, .2), (.8, 0), (.2, 0)), 'P': ((0, 0), (0, 1), (.8, 1), (1, .85), (1, .6), (.8, .48), (0, .48))}
    for k, l in enumerate('STOP'): g = LineString([c + r * (-1.1 + k * .58 + a * .4) + d * b * 1.5 for a, b in L[l]]).buffer(.055, cap_style=2, join_style=2).intersection(m.RU[1]); [m.drape(q, 'marcas', .045) for q in m.polys(g)]
def _aparelhos(m):
    """Aparelhos de ginastica ao ar livre, azuis e cinzentos."""
    AZ, CZ = (.13, .40, .72), (.36, .38, .41)
    for k, (x, z, g) in enumerate(((-1675.6, 13.2, .4), (-1673.2, 10.6, .8), (-1670., 9.6, 1.2), (-1666.6, 9.8, 1.6), (-1677., 16.6, .1))):
        p = X((x, z))[0]; t = np.array([math.cos(g), -math.sin(g)]); D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p) + .05; r = Ref(p - t * .9, p + t * .9, y); C = lambda *a, cor=CZ, b=.1, f='fctbed': caixa(D, r, *a, cor, b, f)
        if k % 3 == 0:       # discos giratorios
            C(.84, .96, 0, 2.1, -.06, .06); C(.5, 1.3, 1.5, 1.95, .06, .1, cor=AZ); C(.5, 1.3, .55, 1., .06, .1, cor=AZ); C(.55, 1.25, 1.42, 1.48, .1, .3)
        elif k % 3 == 1:     # assentos com alavancas
            C(.82, .98, 0, 2.2, -.08, .08); C(.1, 1.7, 2.0, 2.1, -.04, .04)
            for u in (.0, 1.35): C(u, u + .45, .48, .54, -.2, .25, cor=AZ); C(u, u + .45, .62, 1.12, -.25, -.2, cor=AZ); C(u + .19, u + .26, .1, .5, -.04, .04); C(u + .19, u + .26, 1.12, 2.05, -.24, -.2)
            C(.19, 1.61, .1, .17, -.04, .04)
        else:                # eliptica
            C(.2, 1.6, .02, .12, -.05, .05); C(.84, .96, .1, 1.5, -.05, .05); C(.3, .75, .25, .3, -.3, -.12, cor=AZ); C(1.05, 1.5, .4, .45, .12, .3, cor=AZ); [C(.6, .65, .3, 1.65, o, o + .05) for o in (-.3, .25)]; C(.55, .7, 1.6, 1.65, -.4, .4)
    for a, b in (((-1678.6, 19.6), (-1677.3, 21.6)), ((-1676.8, 22.4), (-1675.1, 23.9)), ((-1664.3, 11.6), (-1662.1, 12.3))): _banco(m, X(a)[0], X(b)[0], .6)
def _banco(m, a, b, e=.5): p = (a + b) / 2; r = Ref(a, b, _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, r.L, -.3, .5, -e / 2, e / 2, (.68, .67, .62), .1, 'fcted')
def _alameda(m):
    n, ya = 8, min(_y(m, p) for p in ESC_E[0]) + .02; yb = max(_y(m, p) for p in ESC_E[1]) + .12; _escada(m, *ESC_E, max(4, round((yb - ya) / .165)), ya, yb); cT = np.array(orient(TERRACO.difference(m.BU), -1).exterior.coords)[:-1] if TERRACO.difference(m.BU).geom_type == 'Polygon' else None
    if cT is not None: v, k = m.tri2d(Polygon(cT)); m.chunks[m.cid(*cT[0])]['muro_reboco'].add(np.c_[v[:, 0], np.full(len(v), yb), v[:, 1]], (0, 1, 0), v, 0, (.80, .79, .75, .1), m.up(v, k)); m.wall_ring(m.chunks[m.cid(*cT[0])], 'muro_reboco', cT, yb - 1.6, yb, (.80, .79, .75), .1, yb)
    ya = min(_y(m, p) for p in ESC_N[0]) + .02; yb = max(_y(m, p) for p in ESC_N[1]) + .1; _escada(m, *ESC_N, max(3, round((yb - ya) / .165)), ya, yb)
    a, b = A((380, 690), (755, 800)); murete(m, a, b, _y(m, a) - 1.5, _y(m, a) + .9, _y(m, b) + .9, CAL)
    for q in BANCOS: _banco(m, *q)
    for p in GLOBOS:
        if m.RALL.distance(Point(p)) > .6: _globo(m, p)
    for g in RELVA:
        for l in m.lines(g.boundary.difference(ruas.alarga(m, .25))): m.wall_line(np.array(l.coords), .12, 'muro_reboco', LANCIL, .14)
    for k in (0, 1):       # duas faixas de lajes claras entre a rua e as arvores, do lado da Rua Doutor Ferreira Pinto
        l = LineString(Q((640, 700 + 34 * k), (1480, 965 + 34 * k))); m.drape(l.buffer(.32, cap_style=2).intersection(m.RALL.union(ZONA)), 'detalhe', .052, attr=_cor((.74, .73, .69)))
    x = A((160, 268), (150, 335), (60, 520)); m.drape(LineString(x).buffer(.2, cap_style=2).intersection(m.RALL), 'detalhe', .055, attr=_cor((.70, .69, .65)))
def _praca_social(m):
    import jardins
    rng = np.random.default_rng(8); D = lambda p: m.chunks[m.cid(*p)]['detalhe']; seb = lambda a, b, h, w: jardins._sebe(m, np.asarray(a), np.asarray(b), h, w, rng)
    m.drape(CANTEIRO, 'detalhe', .06, attr=_cor((.36, .30, .23))); m.wall_line(np.array(CANTEIRO.exterior.coords), .2, 'muro_reboco', LANCIL, .15); a, b = S((875, 1015), (905, 915)); seb(a, b, 1.3, 1.1)
    for p in S((915, 990), (930, 930), (945, 870), (945, 610), (985, 560)): m.locais.cica(D(p), *p, _y(m, p), 1.5)
    for a, b in (((300, 1255), (400, 1290)), ((560, 1330), (690, 1390)), ((720, 1385), (830, 1330))): seb(*S(a, b), .8, 1.)
    for p in S((1015, 640), (1000, 690), (985, 740)): tubo(D(p), *p, _y(m, p) - .2, _y(m, p) + 8.2, .045, INOX, .6)       # mastros
    e, w = S((905, 1210), (925, 1150)); r = Ref(e, w, _y(m, e)); [caixa(D(e), r, k * 1.25, k * 1.25 + 1.1, 0, 1.75, -1.1, 0, c, .15) for k, c in enumerate(((.33, .36, .40), (.30, .34, .39), (.35, .37, .41)))]; [caixa(D(e), r, k * 1.25 + .2, k * 1.25 + .9, 1.2, 1.45, -1.12, .02, c, .1, 'ft') for k, c in enumerate(((.10, .30, .65), (.12, .48, .22), (.88, .70, .12)))]
    g = [q for q in m.roads if q.name == 'Rua Doutor Ferreira Pinto']; l = LineString(S((1345, 500), (1200, 940), (1080, 1330)))
    for s in np.arange(0, l.length, 2.5): p = np.array(l.interpolate(s).coords[0]); q = np.array(l.interpolate(min(s + 1, l.length)).coords[0]) if s + 1 < l.length else p + (p - np.array(l.interpolate(s - 1).coords[0])); t = (q - p) / math.dist(q, p); [m.drape(x, 'marcas', .045) for x in m.polys(LineString([p, p + np.array([t[1], -t[0]]) * 5]).buffer(.05, cap_style=2).intersection(m.RU[1]).intersection(BAIAS.buffer(1.5)))]
def _recreio(m):
    AZ = (.55, .59, .65); z_ = lambda p: float(NIVEL(p[1])); L = LineString(MURO_P); s_ = np.arange(0, L.length + 1, 1.); pt = [np.array(L.interpolate(v).coords[0]) for v in s_]; cl = np.array(LOTE_P.centroid.coords[0])
    def rua(p):       # altura da rua ou do terreno, 2 m para fora do muro
        q = np.array(LOTE_P.exterior.interpolate(LOTE_P.exterior.project(Point(p))).coords[0]); fora = [p + 2 * np.array([math.cos(k), math.sin(k)]) for k in np.arange(0, 6.2, .52)]; o = max(fora, key=lambda w: LOTE_P.distance(Point(w))); return max(_y(m, o), _y(m, q))
    hs = np.array([rua(p) for p in pt]); g_ = np.exp(-(np.arange(-7, 8) / 3.5) ** 2 / 2); hs = np.convolve(np.pad(hs, 7, 'edge'), g_ / g_.sum(), 'valid'); topo = lambda p: float(np.interp(L.project(Point(p)), s_, hs)) + .5
    porta = Point(P((738, 480))[0]).buffer(1.3); l = L.difference(porta)
    for s in m.lines(l):
        c = np.array(s.segmentize(2.4).coords)
        for a, b in zip(c[:-1], c[1:]):
            if math.dist(a, b) < .05: continue
            h = [topo(p) for p in (a, b)]; y0 = min(_y(m, a), _y(m, b), z_(a), z_(b)) - 1.2; murete(m, a, b, y0, *h, (.74, .73, .70)); D = m.chunks[m.cid(*a)]['detalhe']; r = Ref(a, b, 0); k = lambda u: h[0] + (h[1] - h[0]) * u / r.L
            for u in np.arange(.08, r.L, .19): q = r.p(u, k(u), 0); caixa(D, Ref(a + r.t * (u - .02), a + r.t * (u + .02), k(u)), 0, .04, 0, 1., -.02, .02, AZ, .2, 'ft')
            for v in (.15, .85): A_, B_ = np.array(r.p(0, h[0] + v, .03)), np.array(r.p(r.L, h[1] + v, .03)); [face(D, [A_, B_, B_ + [0, .05, 0], A_ + [0, .05, 0]], np.array([r.n[0], 0, r.n[1]]) * w, (*AZ, .2)) for w in (1, -1)]
    p = P((738, 480))[0]; i = np.array([.99, .16]); t = np.array([-i[1], i[0]]); D = m.chunks[m.cid(*p)]['detalhe']; yp = max(_y(m, p), z_(p)); r = lado(p - t * 1.25, p + t * 1.25, yp, -i); caixa(D, r, .05, 2.45, .05, .12, -.03, .03, AZ, .2); caixa(D, r, .05, 2.45, 1.75, 1.82, -.03, .03, AZ, .2); [caixa(D, r, u, u + .04, .1, 1.95, -.02, .02, AZ, .2, 'ft') for u in np.arange(.08, 2.4, .15)]
    # muro do fundo, branco com arvores pintadas no recreio
    c = np.array(LineString(FUNDO_P).segmentize(4).coords); rng = np.random.default_rng(5)
    for j, (a, b) in enumerate(zip(c[:-1], c[1:])):
        murete(m, a, b, min(_y(m, a), z_(a), _y(m, b), z_(b)) - 1.5, *(max(z_(p) + 1.7, _y(m, p) + .6) for p in (a, b)), (.90, .92, .93)); r = lado(a, b, (z_(a) + z_(b)) / 2, np.array([-.98, -.17])); D = m.chunks[m.cid(*a)]['detalhe']
        if j < 8:
            for u in (.8, 2.6):
                if u + .9 > r.L: continue
                g = rng.uniform(.8, 1.2); caixa(D, r, u + .3, u + .45, .1, .8, .12, .13, (.42, .28, .17), 0, 'f'); caixa(D, r, u, u + .8, .7, 1.25, .12, .135, (.22 * g, .50 * g, .22 * g), 0, 'f'); caixa(D, r, u + .15, u + .62, 1.2, 1.5, .12, .135, (.28 * g, .58 * g, .25 * g), 0, 'f')
    fora = PRE.buffer(.1); m.drape(LOTE_P.buffer(-.3).difference(fora).intersection(box(*X((-1375, -99), (-1345, -69)).ravel())).difference(BORR_P), 'detalhe', .05, attr=_cor((.44, .56, .30))); m.drape(BORR_P, 'detalhe', .055, attr=_cor((.24, .25, .27))); m.drape(COURT, 'detalhe', .05, attr=_cor((.24, .55, .42)))
    faixa = Polygon(P((742, 520), (790, 525), (712, 880), (662, 885))); m.drape(faixa.difference(fora), 'detalhe', .05, attr=_cor((.24, .55, .42))); q = np.array(COURT.exterior.coords)[:-1]; md = (q[0] + q[3]) / 2 * .5 + (q[1] + q[2]) / 2 * .5; o = shapely.union_all([COURT.exterior, LineString([(q[0] + q[1]) / 2, (q[2] + q[3]) / 2]), Point(md).buffer(1.2).exterior]).buffer(.04).intersection(COURT); m.drape(o, 'detalhe', .065, attr=_cor((.92, .93, .92)))
    # brinquedos: escorrega com torre, casinha, mesa e contentor branco
    VM, AM, AZL, LJ = (.78, .16, .12), (.93, .74, .12), (.12, .36, .68), (.90, .42, .12); p = P((935, 285))[0]; y = z_(p) + .05; D = m.chunks[m.cid(*p)]['detalhe']; r = Ref(p, p + t * 1.5, y); [caixa(D, r, u, u + .1, 0, 2.5, w, w + .1, AZL, .1, 'fted') for u in (0, 1.4) for w in (0, 1.2)]; caixa(D, r, 0, 1.5, 1.15, 1.25, 0, 1.3, AM, .1); caixa(D, r, -.15, 1.65, 2.5, 2.62, -.15, 1.45, VM, .1); [face(D, [r.p(.45, 1.2, 1.3), r.p(1.05, 1.2, 1.3), r.p(1.05, .15, 3.4), r.p(.45, .15, 3.4)], (r.n[0] * .4 * w, .9 * w, r.n[1] * .4 * w), (*LJ, .1)) for w in (1, -1)]
    p = P((850, 130))[0]; y = z_(p) + .05; r = Ref(p, p + i * 1.8, y); caixa(D, r, 0, 1.8, 0, 1.15, -.8, .8, AM, .1); caixa(D, r, .6, 1.2, .1, .95, .8, .82, AZL, .1, 'f'); [face(D, [r.p(-.15, 1.1, .95 * w), r.p(1.95, 1.1, .95 * w), r.p(1.95, 1.75, 0), r.p(-.15, 1.75, 0)], (r.n[0] * w, 1.2, r.n[1] * w), (*VM, .1)) for w in (1, -1)]
    for (px, pz), cc in (((880, 440), LJ), ((840, 260), AZL), ((960, 170), VM)): p = P((px, pz))[0]; r = Ref(p, p + i * .9, z_(p) + .05); caixa(D, r, 0, .9, 0, .45, -.45, .45, cc, .1)
    p = P((1000, 250))[0]; r = Ref(p - i * 1.1, p + i * 1.1, z_(p) + .1); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, 2.2, 0, 2.5, -2.6, 2.6, (.93, .94, .94), .1, 'ftced')
def exteriores(m):
    if not feito(m): CHAO.clear(); bairros.exteriores(m, CHAO); return
    _cruzeiro(m); _stop(m); _aparelhos(m); _alameda(m); _praca_social(m); _recreio(m); fora = shapely.union_all([m.RALL.intersection(ZONA.union(PRACA_S).buffer(20)).buffer(.1), m.BU.intersection(ZONA.union(PRACA_S).buffer(20)), Polygon(np.r_[ESC_E[0], ESC_E[1][::-1]]), TERRACO, *RELVA, m.equipamentos.CEMITERIO])
    CHAO[:] = [(q, 85, 150) for g in (ZONA, PRACA_S.difference(shapely.union_all([JARDIM_S, CANTEIRO]))) for q in m.polys(g.difference(fora))]; m.OCUPADO += [LOTE_P, LARGO_P, BAIAS, ZONA, PRACA_S]; bairros.exteriores(m, CHAO)
def relvados(m): return [q for g in (*RELVA, JARDIM_S, *bairros.relvados(m)) for q in m.polys(g.difference(ruas.alarga(m, .1)))] if CHAO else []
def arvores(m):
    """(x, z, tipo, escala): alameda e largo do centro social vistos na ortofoto; silvas e arbustos do monte, estimados."""
    if not feito(m): return np.array(bairros.arvores(m), float).reshape(-1, 4)
    o = [(*p, 2, .52 + .06 * math.sin(p[0] * 3 + p[1])) for p in ARV[0]] + [(*p, 2, s) for p, s in zip(ARV[1], (.36, .4, .5, .75, .85, .4, .45, .35))]; R = np.random.default_rng(12); x0, z0, x1, z1 = MONTE.bounds; perto = ruas.alarga(m, 2.2).union(LOTE_P.buffer(1.5)).union(m.BU.intersection(MONTE.buffer(9)).buffer(2.5)); pts = []
    for x, z in R.uniform((x0, z0), (x1, z1), (900, 2)):
        if len(pts) < 85 and MONTE.contains(Point(x, z)) and not perto.contains(Point(x, z)) and all(math.dist(q, (x, z)) > 2. for q in pts): pts.append((x, z)); o.append((x, z, 4, R.uniform(.8, 1.7)))
    return np.array(o + bairros.arvores(m))
def contorna_cruzeiro(rj):
    """So nas linhas que o GPS, o transito e a GNR seguem: quem entra no Largo do Padrao passa a norte do cruzeiro, quem sai passa mais a sul, e ninguem por cima dele."""
    de, para = X((-1724.9, 79.1), (-1730.1, 81.1), (-1734.6, 83.7), (-1734.2, 87.5), (-1730.4, 86.9), (-1726.9, 84.9)), X((-1725.3, 78.3), (-1730.2, 79.5), (-1734.7, 81.7), (-1734.4, 89.8), (-1730.3, 89.2), (-1726.6, 86.4)); n = 0
    for r in rj:
        if r['n'] != 'Largo do Padrão': continue
        for p in r['p'][1:-1]:
            i = int(np.argmin(np.hypot(*(de - [p[0], p[2]]).T)))
            if math.dist(de[i], (p[0], p[2])) < .6: p[0], p[2] = (round(float(v), 1) for v in para[i]); n += 1
        i = next((k for k, p in enumerate(r['p']) if math.dist(para[2], (p[0], p[2])) < .2), None)
        if i is not None and i + 1 < len(r['p']): q = X((-1737.1, 84.2))[0]; r['p'].insert(i + 1, [round(float(q[0]), 1), r['p'][i][1], round(float(q[1]), 1)])
    return n
