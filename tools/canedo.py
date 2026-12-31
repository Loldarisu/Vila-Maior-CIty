"""Rua Principal de Canedo (690 a 1252), Jardim Bar e Continente, pelas capturas do dono do projeto de 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno dos predios, do edificio do Jardim Bar, da esplanada, do Continente e do stand. Aproximado, visto nas capturas: alturas, vaos, varandas, cores e letreiros.
Estimado: a USF (mais recente do que a fotografia aerea): esta no terreno certo, entre a casa vizinha e a entrada do Intermarche, com o tamanho lido nas capturas."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, dentro
from gassamar import lado, murete, parede
from bar75 import _y, _anel, _cor, VIDRO

BEGE, BEGE2, ROSA, TIJOLO, BRANCO, LAR = (.70, .60, .43), (.66, .55, .40), (.68, .47, .40), (.55, .24, .14), (.80, .79, .76), (.60, .23, .10)
TEL, TELB, GRAN, ESCURO = (.40, .31, .27), (.68, .67, .64), (.52, .49, .43), (.07, .075, .08)
# ---- predios: (frente a, frente b, tras b, tras a), parede, telhado, varandas, pisos de cima, estilo
def _fila(f, t, *est): f, t = X(*f), X(*t); return [(np.array([f[i], f[i + 1], t[i + 1], t[i]]), *e) for i, e in enumerate(est)]
PREDIOS = _fila(((-210.5, 315.6), (-175.4, 306.8), (-156, 300.7), (-137, 293.6), (-117.8, 287.7), (-103.6, 283.2)), ((-214.5, 302), (-180, 291.3), (-160.6, 285), (-141.6, 279.2), (-122.9, 273), (-107.6, 268.5)),
        (BEGE, TEL, BEGE2, 2, 'r'), (BEGE2, TEL, BEGE, 2, 'r'), (BEGE, TEL, BEGE2, 2, 'r'), (ROSA, (.36, .22, .18), ROSA, 2, 'r'), (BEGE, TEL, BEGE2, 2, 'r')) + \
    _fila(((8.1, 250.8), (24, 247.8), (42.1, 244.2), (62.5, 238.), (79.8, 229), (94.8, 223), (106, 213.4)), ((4, 236), (19.4, 230.4), (37.5, 225.3), (60.2, 217.3), (76.1, 213.4), (83.4, 210.2), (94.8, 200.6)),
        (BEGE, TEL, ESCURO, 2, 'g'), (BEGE2, TEL, BEGE, 2, 'r'), (ROSA, TEL, ROSA, 2, 'r'), (TIJOLO, TEL, BEGE, 2, 'r'), (TIJOLO, TELB, BEGE, 2, 'r'), (BEGE, TELB, BEGE2, 2, 'r')) + \
    _fila(((113.5, 204.9), (121.4, 190), (125.2, 178.4), (130, 157), (136.2, 138.3), (140, 121.3), (141.3, 103.2)), ((100.4, 194.1), (105.5, 184), (109.5, 173.7), (115.8, 154.2), (118.6, 133.8), (122, 112.3), (126.5, 99.2)),
        (BEGE, TELB, BEGE2, 2, 'r'), (BEGE, TELB, BEGE2, 2, 'r'), (BEGE2, TEL, BEGE, 2, 'r'), (ROSA, TEL, ROSA, 2, 'r'), (BEGE, TEL, BEGE2, 2, 'r'), (BEGE2, TEL, BEGE, 2, 'r')) + \
    _fila(((329.5, -24), (325.3, -5), (318.5, 17.5), (312.5, 28)), ((338.6, -23.5), (342.4, -4.5), (334.5, 22), (324.5, 36.5)), *[((.74, .74, .73), (.36, .22, .17), LAR, 3, 'o')] * 3)
TALHO_I = len(PREDIOS) - 1
# predios da Rua Principal a poente do posto da GNR, vistos no local a 29/12/2026: habitacao com varandas redondas ('h'), lojas com grades e o bloco de tijolo claro
PREDIOS += _fila(((448.4, -246.5), (431.3, -242.05), (414.2, -237.6)), ((443.6, -264.8), (426.5, -260.3), (409.4, -255.8)), *[((.76, .60, .52), TELB, BRANCO, 2, 'h')] * 2) + _fila(((396.5, -227.), (371.7, -217.6)), ((389.5, -245.4), (364.8, -235.8)), ((.80, .80, .78), TELB, (.70, .71, .71), 2, 'g')) + \
    _fila(((357., -174.7), (375.7, -181.8)), ((361.8, -159.1), (381., -165.5)), ((.84, .67, .50), TELB, BRANCO, 3, 'r')) + _fila(((374.4, -185.3), (393., -191.5)), ((379.5, -170.), (397.7, -175.5)), ((.84, .67, .50), TELB, BRANCO, 3, 'r')) + _fila(((391.9, -194.5), (407.8, -200.)), ((396.9, -178.4), (413.3, -183.4)), ((.84, .67, .50), TELB, BRANCO, 3, 'r'))
GP = [Polygon(q[0]).buffer(0) for q in PREDIOS]
# largos abertos a frente destes predios: (lote, carros estacionados: sitio e rumo)
FRENTES = [(Polygon(X((413.4, -238), (409, -222), (446, -236), (449.5, -247))), ()), (Polygon(X((371, -217.6), (375.5, -207), (400, -217.5), (397.3, -227.2))), ((379, -212.6), (390.5, -217.2))),
    (Polygon(X((356.4, -175), (362, -197.5), (386, -211), (412, -220.5), (408.6, -200), (392.5, -193.5), (375, -184))), ((372, -191), (379, -194), (389.5, -199.5), (396, -202), (405, -205)))]
LOJA = ('CAFÉ', 'CMP', 'SEGUROS', 'MODA', 'FARMÁCIA', 'SUPER POUPANÇA', '', 'PADARIA', 'ÓTICA', '', 'CABELEIREIRO', 'FLORISTA', 'IMOBILIÁRIA', '', 'SAPATARIA')
# ---- USF: referencial da rua, u para poente e v para dentro do terreno
_t, _n = np.array([-.969, .247]), np.array([.247, .969]); U0 = X((-113, 311.6))[0]
def US(*p): return np.array([U0 + _t * u + _n * v for u, v in p])
USF, USF_E, USF_P, USF_R = Polygon(US((13, 6.2), (30, 6.2), (30, 50), (13, 50))), Polygon(US((2.4, .2), (12.6, .2), (12.6, 15), (2.4, 15))), Polygon(US((3.4, 15), (12.6, 15), (12.6, 48), (3.4, 48))), Polygon(US((30.4, 7), (34, 7), (34, 50), (30.4, 50)))
FLOR = Polygon(X((-40, 303.6), (-22, 299), (-18.6, 316.6), (-37.3, 322.3))); FLOR_T = Polygon(X((-43, 293.5), (-24.5, 288.8), (-22, 299), (-40, 303.6)))
VIDR = Polygon(X((-214.5, 356.2), (-203.7, 352.2), (-189.5, 371), (-196, 380), (-201, 377))); VIDR_L = Polygon(X((-218, 350), (-204.5, 343.4), (-201.5, 351.5), (-214.5, 356.2)))
STAND = Polygon(X((33.5, 266.5), (46, 262), (62, 260), (76, 256), (77, 281), (33, 282.2), (31.3, 275)))
# ---- Jardim Bar
JB1, JB2 = X((178.1, 92.1), (197, 84.9), (203.9, 104.9), (185.1, 111.7)), X((197, 84.9), (208.1, 81.1), (218.7, 108.9), (207.6, 113.2)); JB = shapely.union_all([Polygon(JB1), Polygon(JB2)]).buffer(.05, join_style=2)
ja, jb = X((208.1, 81.1), (218.7, 108.9)); jt = (jb - ja) / math.dist(ja, jb); jn = np.array([-jt[1], jt[0]]); jn = jn if jn[0] > 0 else -jn
J = lambda u, o: ja + jt * u + jn * o
ESPL = Polygon([J(14.6, .1), J(14.6, 6.2), J(22.8, 6.2), J(22.8, .1)]); CALC = Polygon([J(-1, .1), J(-2.2, 12), J(24.4, 14.5), J(24.4, .1)]); LUG = Polygon([J(24.6, 4.), J(24.6, 14), J(46, 16), J(46, 9)]); CRUZ = J(11.8, 4.6)
CONT = Polygon(X((215.6, -236.3), (258.7, -213), (229.2, -163.8), (189, -188)))
NOMES = ('canedo_p', 'usf', 'flor', 'vidro_canedo', 'jardim')

def feito(m): return all(dentro(m, g) for g in (GP[0], GP[-1], JB, USF.buffer(5), CONT))
def estradas(m, roads): pass
def pavimento(m):
    if feito(m): m.RU[2] = shapely.union_all([m.RU[2], USF_E.buffer(.2), LUG]).difference(m.RU[1]).buffer(0); m.RU[1] = shapely.union_all([m.RU[1], USF_P]).buffer(0)
def passeios(m):
    if not feito(m): return Polygon()
    fr = shapely.union_all([LineString(q[0][:2]).buffer(2.4, cap_style=2) for q in PREDIOS]).buffer(1).buffer(-1); return shapely.union_all([fr, CALC, Polygon(US((12.6, -.5), (12.6, 4.4), (36, 4.4), (36, -4)))]).difference(shapely.union_all([m.RALL, JB, ESPL.buffer(.1), *GP]))
def limpo(): return shapely.union_all([*[g for g, _ in FRENTES], *[g.buffer(1.5) for g in GP], USF, USF_E, USF_P, USF_R, FLOR, FLOR_T, VIDR, VIDR_L, STAND, JB, CALC, LUG, CONT.buffer(1)])
def edificios(m, bld):
    if not feito(m): return
    for b in bld:
        if b[1].get('local') == 'super' and b[0].distance(CONT) < 1: b[0] = shapely.geometry.polygon.orient(CONT, -1)
    bld[:] = [b for b in bld if b[1].get('local') == 'super' or b[0].intersection(CONT).area < .3 * b[0].area]; T = m.centro.troca; tl = (130, 90, 76)
    T(m, bld, shapely.union_all([g.buffer(1.5) for g in GP]), [(g, 'canedo_p', tl) for g in GP])
    for z, g, k in ((shapely.union_all([USF, USF_P, USF_E]), USF, 'usf'), (FLOR.buffer(1).union(FLOR_T), FLOR, 'flor'), (VIDR.buffer(.5).union(VIDR_L), VIDR, 'vidro_canedo'), (JB.buffer(1).union(CALC), JB, 'jardim')): T(m, bld, z, ((g, k, tl),))
def relevo(m):
    if not feito(m): return
    g = shapely.union_all([USF, USF_P, USF_R]); i = shapely.contains_xy(g, m.X, m.Z); y = float(np.median(m.H[shapely.contains_xy(USF_E, m.X, m.Z)])); x0, z0, x1, z1 = g.buffer(12).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; P = shapely.points(m.X[s], m.Z[s]); d = shapely.distance(g, P); e = shapely.distance(m.RALL.difference(USF_P).intersection(g.buffer(40)), P); w = np.clip(1 - np.maximum(d - 1, 0) / 9, 0, 1) * np.clip((e - .8) / 4, 0, 1); m.H[s] += (y + .1 - m.H[s]) * w * w * (3 - 2 * w)
# ---------------------------------------------------------------- edificios
def casa(m, g, qual):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]
    if qual == 'canedo_p': i = min(range(len(GP)), key=lambda k: GP[k].centroid.distance(c)); return _predio(m, B, i)
    {'usf': _usf, 'flor': _flor, 'vidro_canedo': _vidrado, 'jardim': _jardim}[qual](m, B)
def _jan(D, r, u, v, w, h, aro=(.74, .74, .72), n=2, estore=0.):
    caixa(D, r, u - .06, u + w + .06, v - .06, v + h + .06, 0, .035, aro, .1, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .035, .04, VIDRO, .9, 'f'); [caixa(D, r, u + w * k / n - .025, u + w * k / n + .025, v, v + h, .04, .055, aro, .1, 'f') for k in range(1, n)]
    if estore: caixa(D, r, u, u + w, v + h * (1 - estore), v + h, .04, .06, (.78, .77, .73), .1, 'fb')
def _varanda(D, r, u0, u1, v, cor, fundo=1.15, redonda=False, grade=False):
    """Varanda com guarda cheia (ou em ferro), direita ou de cantos redondos."""
    if redonda: R = min(1., (u1 - u0) / 2.2); a = np.linspace(0, math.pi / 2, 4); P = [(u0, 0)] + [(u0 + R - R * math.cos(x), fundo - R + R * math.sin(x)) for x in a] + [(u1 - R + R * math.sin(x), fundo - R + R * math.cos(x)) for x in a] + [(u1, 0)]
    else: P = [(u0, 0), (u0, fundo), (u1, fundo), (u1, 0)]
    c = np.mean(P, 0)
    for (a, o), (b, q) in zip(P[:-1], P[1:]):
        n = np.array([-(q - o), b - a]); n = n / max(np.hypot(*n), 1e-6); n = n if n @ (np.array([(a + b) / 2, (o + q) / 2]) - c) > 0 else -n
        for v0, v1 in ((v - .18, v + .02), *(((v + .02, v + .95),) if not grade else ((v + .92, v + .97), (v + .5, v + .53), (v + .15, v + .18)))):
            for s in (1, -1): face(D, [r.p(a, v0, o), r.p(b, v0, q), r.p(b, v1, q), r.p(a, v1, o)], r.d3(n[0] * s, 0, n[1] * s), (*cor, .1))
        if grade: [caixa(D, r, a + (b - a) * k - .015, a + (b - a) * k + .015, v, v + .95, o + (q - o) * k - .015, o + (q - o) * k + .015, cor, .2, 'fed') for k in np.linspace(0, 1, max(2, int(math.hypot(b - a, q - o) / .35)))]
    for k in range(1, len(P) - 2):
        for y, s in ((v - .18, -1), (v + .02, 1)): t = [r.p(P[j][0], y, P[j][1]) for j in (0, k, k + 1, k + 1)] if k + 1 < len(P) - 1 else None; t and face(D, t, (0, s, 0), (*[x * .8 for x in cor], .1))
    k = len(P) - 2; [face(D, [r.p(P[0][0], y, P[0][1]), r.p(P[k][0], y, P[k][1]), r.p(P[-1][0], y, 0), r.p(P[-1][0], y, 0)], (0, s, 0), (*[x * .8 for x in cor], .1)) for y, s in ((v - .18, -1), (v + .02, 1))]
def _predio(m, B, i):
    q, cp, ct, cv, n, est = PREDIOS[i]; D = B['detalhe']; g = GP[i]; c = _anel(g); A, C_, E_, F = q; ce = np.array(g.centroid.coords[0]); f = lado(A, C_, 0, (A + C_) / 2 - ce); y = f.y = max(_y(m, f.a + f.t * u + f.n * 1.2) for u in (1, f.L / 2, f.L - 1)) + .12; H0, HP = 3.5, 2.9; top = H0 + n * HP + .25; lo = min(_y(m, p) for p in c) - 1
    m.wall_ring(B, 'muro_reboco', c, lo, y + top, cp, .1, y)
    if ct == TELB: m.bairros._plano(m, B, g, y + top - .35, ct)
    else: m.hip(B, g, y + top, .26, .45, np.array(ct), .3)
    L = f.L; k = max(2, round(L / 4.6)); w = L / k; caixa(D, f, 0, L, H0 - .35, H0 - .05, 0, .12, tuple(x * .8 for x in cp), .1, 'fcb')
    for j in range(k):       # lojas no res do chao, com pilares e letreiros
        u = j * w; caixa(D, f, u - .18 if j else 0, u + .18, 0, H0 - .3, 0, .3, tuple(x * .9 for x in cp), .1, 'fed'); a, b = u + .3, u + w - .3
        if est == 'h':       # so habitacao: janelas com estore e uma entrada ao meio
            if j == k // 2: caixa(D, f, a, a + 1.8, 0, 2.5, 0, .05, (.70, .70, .69), .1, 'fced'); caixa(D, f, a + .15, a + 1.65, .1, 2.35, .05, .055, VIDRO, .9, 'f'); caixa(D, f, a - .3, a + 2.1, 2.55, 2.75, 0, 1., (.45, .20, .13), .1, 'fctbed')
            else: _jan(D, f, a + .5, .95, 1.4, 1.35, n=2, estore=(0, .5, 1.)[(i + j) % 3])
            continue
        if est != 'o' and j == k // 2: caixa(D, f, a, b, 0, H0 - .4, 0, .02, tuple(x * .7 for x in cp), .1, 'f'); caixa(D, f, (a + b) / 2 - .65, (a + b) / 2 + .65, 0, 2.3, .02, .05, (.70, .70, .69), .1, 'fced'); caixa(D, f, (a + b) / 2 - .5, (a + b) / 2 + .5, .15, 2.15, .05, .055, VIDRO, .9, 'f'); continue
        caixa(D, f, a, b, .25, 2.75, 0, .03, VIDRO, .9, 'f'); caixa(D, f, a, b, 0, .25, 0, .06, GRAN, 0, 'fc'); [caixa(D, f, x - .03, x + .03, .25, 2.75, .03, .06, (.22, .22, .23), .2, 'fed') for x in np.linspace(a, b, 4)]
        tx = LOJA[(i * 3 + j) % len(LOJA)] if not (i == TALHO_I and j == k // 2) else 'TALHO JARDIM'; cl = ((.42, .06, .06) if 'TALHO' in tx else ((.10, .18, .36), (.12, .13, .14), (.55, .54, .50), (.10, .28, .18), (.45, .10, .08))[(i + 2 * j) % 5]); caixa(D, f, a, b, 2.75, 3.12, .0, .1, cl, .1, 'fcb')
        if tx and (i + j) % 2 == 0 or 'TALHO' in tx: p = f.p((a + b) / 2, 2.94, .13); _placa(m, *p, f.n, min(b - a - .3, .32 * len(tx) + .6), .3, tx, cl, (.90, .90, .88) if sum(cl) < 1.2 else (.1, .1, .12))
        if (i + 2 * j) % 5 == 3 and est != 'o': m.bairros._toldo(D, f, a, b, 2.72, 1.25, ((.72, .70, .62), (.40, .10, .10), (.14, .30, .20))[(i + j) % 3], .4)
    for z in range(n):       # habitacao: varandas e janelas alternadas
        v = H0 + z * HP
        for j in range(k):
            u = j * w; var = (j % 3 != 1) if est not in 'oh' else (j % 3 != 1 or k < 3 or est == 'h'); es = (.0, .45, .8, .25)[(i * 5 + z * 3 + j * 7) % 4]
            if var: _varanda(D, f, u + .35, u + w - .35, v + .02, cv, 1.15, est in 'oh', est == 'g'); _jan(D, f, u + .7, v + .08, 1.5, 2.1, n=2, estore=es); _jan(D, f, u + 2.55, v + .95, min(1.2, w - 3.1), 1.2, n=1, estore=es) if w > 4 else None
            else: _jan(D, f, u + .5, v + .85, w - 1., 1.35, n=3, estore=es) if est != 'o' else [_jan(D, f, u + x, v + .85, 1.35, 1.25, n=2, estore=es) for x in (.5, w - 1.85)]
        if est == 'o': caixa(D, f, 0, L, v - .02, v + .02, 0, .015, (.58, .58, .57), 0, 'f')
    t = lado(E_, F, y, (E_ + F) / 2 - ce); [_jan(D, t, u, v + .8, 1.3, 1.3, estore=.4 * ((int(u) + z) % 3)) for z, v in enumerate([.3] + [H0 + k_ * HP for k_ in range(n)]) for u in np.arange(1.2, t.L - 1.8, 3.4) if i > 4 or v + .7 > _y(m, t.p(u + .6, 0, 1.)[::2]) + 2.45 - y]
    for a, b in ((A, F), (C_, E_)):       # empenas que ficam a vista
        r = lado(a, b, y, (a + b) / 2 - ce); p = (a + b) / 2 + r.n * 1.
        if not any(h.contains(Point(p)) for h in GP): [_jan(D, r, u, H0 + z * HP + .8, .8, 1.2, n=1) for z in range(n) for u in np.arange(2.2, r.L - 2, 4.6)]
    p = f.p(L * .3, 0, -5.5); r = Ref((p[0] - .7, p[2]), (p[0] + .7, p[2]), y); caixa(D, r, 0, 1.4, top, top + 2.3, -.45, .45, tuple(x * .85 for x in cp), .1, 'fted'); caixa(D, r, -.1, 1.5, top + 2.3, top + 2.42, -.55, .55, (.30, .22, .18), 0)
def _betao(D, r, h, topo=None):
    """Marcas das tabuas de cofragem no betao."""
    rng = np.random.default_rng(int(r.L * 10)); [caixa(D, r, u, u + .02, 0, h, 0, .006, (.36, .36, .34), 0, 'f') for u in np.arange(.6, r.L - .3, 1.2)]; caixa(D, r, 0, r.L, h * .66, h * .66 + .03, 0, .008, (.34, .34, .32), 0, 'f'); [caixa(D, r, u, u + rng.uniform(.1, .35), h - rng.uniform(.6, 1.9), h, 0, .004, (.44, .43, .40), 0, 'f') for u in rng.uniform(0, max(r.L - .5, .1), int(r.L * .7))]
def _usf(m, B):
    D = B['detalhe']; BT = (.56, .55, .52); a, b, c, d = US((13, 6.2), (30, 6.2), (30, 50), (13, 50)); y = max(_y(m, p) for p in US((12.6, 4.4), (22, 4.4), (12, 20))) + .1; lo = min(_y(m, p) for p in (a, b, c, d)) - 1; e = US((13, 17))[0]; HB, HA = 4.0, 5.3
    for p, q, h0, h1, f in ((a, b, HA, HB, -_n), (b, c, HB, HB, _t), (c, d, HB, HB, _n), (d, e, HB, HB, -_t), (e, a, HB, HA, -_t)): parede(B, p, q, lo, y + h0, y + h1, BT, f)
    m.bairros._plano(m, B, USF.buffer(-.1), y + HB - .5, (.52, .52, .50)); f = lado(a, b, y, -_n); r = lado(d, a, y, -_t); w = lado(b, c, y, _t); [_betao(D, q, HB) for q in (f, r, w)]
    U = lambda R, p0, x, l: x if R.t @ (np.asarray(p0) - R.a) < .1 * R.L else R.L - x - l       # x a contar do canto da entrada
    u = U(f, a, 6.8, 4.2); caixa(D, f, u, u + 4.2, .1, 2.8, 0, .03, VIDRO, .9, 'f'); [caixa(D, f, x - .04, x + .04, .1, 2.8, .03, .07, (.30, .32, .32), .4, 'fed') for x in np.linspace(u, u + 4.2, 4)]
    u = U(r, a, .4, 6.5); caixa(D, r, u, u + 6.5, 0, 2.9, 0, .03, VIDRO, .9, 'f'); [caixa(D, r, x - .05, x + .05, 0, 2.9, .03, .08, (.16, .20, .18), .4, 'fed') for x in np.linspace(u, u + 6.5, 6)]; [_jan(D, r, U(r, a, x, 2.4), 1.0, 2.4, 1.2, (.30, .32, .32)) for x in (12, 18, 24, 30, 36)]
    for x, l in ((1.2, 6.), (12, 9.), (24, 9.), (35.5, 6.)): u = U(w, b, x, l); caixa(D, w, u, u + l, .2, 3.0, 0, .03, (.10, .20, .18), .9, 'f'); [caixa(D, w, z - .04, z + .04, .2, 3.0, .03, .16, (.50, .56, .55), .4, 'fed') for z in np.arange(u, u + l + .01, .75)]
    p = US((9.5, 7))[0]; k = lado(*US((12.6, 4.6), (28, 4.6)), y, -_n)       # muro baixo com o letreiro
    h = [max(_y(m, z) for z in (k.a, k.a + k.t * k.L)) + .95] * 2; murete(m, k.a, k.a + k.t * k.L, lo, *h, BT, .45); s = k.t @ _t > 0; q = Ref(k.a + k.n * .235, k.a + k.t * k.L + k.n * .235, h[0]); _placa(m, *q.p(1.1 if s else q.L - 1.1, -.5, .02), k.n, 1.7, .5, 'USF CANEDO', BT, (.26, .26, .25))
def _flor(m, B):
    D = B['detalhe']; c = _anel(FLOR); a, b = X((-40, 303.6), (-22, 299)); CZ, DK = (.34, .345, .35), (.16, .10, .08); f = lado(a, b, 0, np.array([-.25, -.97])); y = f.y = max(_y(m, f.p(u, 0, 2)[::2]) for u in (1, 9, 17)) + .1; lo = min(_y(m, p) for p in c) - 1; m.wall_ring(B, 'muro_reboco', c, lo, y + 5.6, (.50, .49, .47), .1, y); m.bairros._plano(m, B, FLOR, y + 5.5, (.42, .20, .16)); L = f.L; e = f.t[0] > 0; V = lambda x, w: x if e else L - x - w
    for x, w, h0, h1 in ((0, 7.2, 5.4, 6.7), (10.2, L - 10.2, 6.7, 5.9)):       # dois volumes cinzentos salientes no andar de cima
        u = V(x, w); h0, h1 = (h0, h1) if e else (h1, h0); q = [(u, 3.1), (u + w, 3.1), (u + w, h1), (u, h0)]; face(D, [f.p(s, v, 1.3) for s, v in q], f.d3(0, 0, 1), (*CZ, .1)); [face(D, [f.p(s, 3.1, 1.3), f.p(s, 3.1, -3), f.p(s, h, -3), f.p(s, h, 1.3)], f.d3(o, 0, 0), (*CZ, .1)) for s, h, o in ((u, h0, -1), (u + w, h1, 1))]; face(D, [f.p(u, 3.1, 0), f.p(u + w, 3.1, 0), f.p(u + w, 3.1, 1.3), f.p(u, 3.1, 1.3)], (0, -1, 0), (*CZ, .1)); face(D, [f.p(u - .1, h0 + .05, 1.5), f.p(u + w + .1, h1 + .05, 1.5), f.p(u + w + .1, h1 + .05, -5), f.p(u - .1, h0 + .05, -5)], (0, 1, 0), (.40, .19, .15, .1))
        g = Ref(f.a + f.n * 1.3, f.a + f.n * 1.3 + f.t * L, y); t = [(u + .9, 3.6), (u + w - .9, 3.6), (u + w - .9, h1 - 1.0), (u + w * .5, max(h0, h1) - 1.0), (u + .9, h0 - 1.2)]; face(D, [g.p(*t[i], .03) for i in (0, 1, 2, 4)], g.d3(0, 0, 1), (*VIDRO, .9)); [caixa(D, g, s - .05, s + .05, 3.55, h0 - 1. if h0 < h1 else h1 - 1., .03, .07, (.78, .78, .77), .1, 'fed') for s in (u + .9, u + w * .5, u + w - .9)]; caixa(D, g, u + .85, u + w - .85, 3.5, 3.6, .03, .1, (.78, .78, .77), .1, 'fcb')
    u = V(7.2, 3.); _jan(D, f, u + .4, 3.3, 2.2, 1.9, (.75, .75, .74), 2); caixa(D, f, u, u + 3., 3.2, 4.2, 1.1, 1.13, (.45, .55, .58), .9, 'ft')
    caixa(D, f, .3, L - .3, .1, 2.7, 0, .04, (.05, .06, .065), .9, 'f'); [caixa(D, f, s - .06, s + .06, 0, 3.1, .04, .2, DK, .1, 'fed') for s in np.linspace(.3, L - .3, 8)]; m.bairros._toldo(D, f, .2, L - .2, 3.05, 2.4, (.035, .035, .04), .5); _placa(m, *f.p(L / 2, 2.42, 2.45), f.n, 3.6, .26, 'FLOR DE CANEDO', (.035, .035, .04), (.86, .86, .84))
def _vidrado(m, B):
    """O Quim da Rampinha: sala envidracada de caixilho castanho por cima de um muro de azulejo branco, com beirado castanho, porta de lado e varanda de balaustres. Visto no Street View de 2021 e 2025, so como referencia."""
    D = B['detalhe']; c = _anel(VIDR); a, b = X((-214.5, 356.2), (-203.7, 352.2)); f = lado(a, b, 0, np.array([-.35, -.94])); y = f.y = max(_y(m, f.p(u, 0, 1.5)[::2]) for u in (1, 6, 10)) + .05; lo = min(_y(m, p) for p in c) - 1; CST, AZU, JUN = (.13, .065, .045), (.90, .90, .88), (.66, .66, .64)
    m.wall_ring(B, 'muro_reboco', c, lo, y + 5.2, (.86, .85, .82), .1, y); g = VIDR.buffer(.75, join_style=2); m.bairros._plano(m, B, g, y + 5.62, (.34, .15, .12)); m.wall_ring(B, 'cobertura', _anel(g), y + 5.12, y + 5.62, CST, .1, y); m.wall_ring(B, 'cobertura', _anel(VIDR.buffer(.85, join_style=2)), y + 5.50, y + 5.66, (.30, .13, .10), .1, y)
    for i in range(len(c)):
        r = lado(c[i], c[(i + 1) % len(c)], y, Ref(c[i], c[(i + 1) % len(c)], 0).n)
        if r.L < 3: continue
        rua = r.n @ f.n > .8; caixa(D, r, 0, r.L, -.4, 1.9, 0, .03, AZU, .4, 'f'); [caixa(D, r, 0, r.L, v, v + .012, .03, .034, JUN, 0, 'f') for v in np.arange(.2, 1.9, .2)]; [caixa(D, r, u, u + .012, 0, 1.9, .03, .034, JUN, 0, 'f') for u in np.arange(.2, r.L, .2 if rua else .6)]
        n = max(2, round(r.L / 2.1)); caixa(D, r, 0, r.L, 1.9, 2.02, 0, .16, CST, .2, 'fcbed'); caixa(D, r, 0, r.L, 2.02, 2.62, .02, .05, (.60, .63, .62), .4, 'f'); caixa(D, r, 0, r.L, 2.62, 2.74, .03, .13, CST, .2, 'fcb'); caixa(D, r, 0, r.L, 2.74, 5.12, .02, .05, (.16, .24, .30), .9, 'f'); caixa(D, r, 0, r.L, 4.35, 4.43, .05, .11, CST, .2, 'fcb')
        for u in np.linspace(.06, r.L - .06, n + 1): caixa(D, r, u - .07, u + .07, 1.9, 5.15, .04, .16, CST, .2, 'fed')
        if rua:
            for k in range(n): u = r.L * (k + .5) / n; caixa(D, r, u - .7, u + .7, 3.0, 3.85, .052, .056, (.55, .45, .30), .4, 'f'); caixa(D, r, u - .25, u + .25, 4.75, 4.85, .052, .058, (.98, .95, .82), .9, 'f')      # cortinas e luzes la dentro
    W = f.L; e = f.t[0] > 0; U = lambda u, w=0.: u if e else W - u - w
    _placa(m, *f.p(W / 2, 1.42, .10), f.n, min(W - .8, 7.6), .52, 'O QUIM DA RAMPINHA', (.79, .79, .75), (.26, .03, .02)); caixa(D, f, W / 2 - 4., W / 2 + 4., 1.08, 1.76, .034, .06, AZU, .4, 'fcb'); caixa(D, f, U(.7, .55), U(.7, .55) + .55, .55, 1.15, .035, .06, (.38, .38, .24), .4, 'f')      # caixa do contador
    # entrada do lado poente: porta castanha, alpendre pequeno e degraus; do outro lado, muro com balaustres
    s = lado(X((-214.5, 356.2))[0], X((-201., 377.))[0], y, np.array([-.84, .54])); z = s.t @ (X((-201., 377.))[0] - X((-214.5, 356.2))[0]) > 0; V = lambda u, w=0.: u if z else s.L - u - w
    caixa(D, s, V(2.2, 1.5) - .12, V(2.2, 1.5) + 1.62, .35, 2.72, .03, .18, CST, .2, 'fcbed'); caixa(D, s, V(2.2, 1.5), V(2.2, 1.5) + 1.5, .35, 2.6, .18, .19, (.30, .36, .38), .9, 'f'); caixa(D, s, V(1.7, 2.5), V(1.7, 2.5) + 2.5, 2.8, 2.92, 0, 1.4, (.36, .15, .11), .2, 'fctbed'); [caixa(D, s, V(1.9, 2.1), V(1.9, 2.1) + 2.1, -.5, .12 * (3 - k), 0, .7 + .32 * k, (.60, .58, .54), .1, 'fced') for k in range(3)]; _placa(m, *s.p(V(5.2, 2.6) + 1.3, 1.45, .10), s.n, 2.6, .34, 'RESTAURANTE', (.79, .79, .75), (.26, .03, .02))
    P0, P1 = X((-203.2, 351.6), (-200.6, 345.4)); n = 6; H = lambda k: P0 + (P1 - P0) * k / n
    for k in range(n):
        p, q = H(k), H(k + 1); ya, yb = _y(m, p) + 1.15 - .05 * k, _y(m, q) + 1.10 - .05 * k; murete(m, p, q, min(ya, yb) - 2., ya, yb, AZU, .2); t = (q - p) / math.dist(p, q); r = Ref(p, q, min(ya, yb)); caixa(D, r, 0, r.L, .58, .68, -.12, .12, CST, .2, 'ftcb')
        for u in np.arange(.1, r.L, .22): w = p + t * u; tubo(D, *w, min(ya, yb) - .05, min(ya, yb) + .6, .045, CST, .2, 6)
def _granito(D, r, u, v, w, h, varanda=False):
    caixa(D, r, u - .2, u + w + .2, v - .2, v + h + .24, 0, .06, GRAN, 0, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .06, .065, VIDRO, .9, 'f'); [caixa(D, r, u + w * k / 2 - .03, u + w * k / 2 + .03, v, v + h, .065, .09, (.84, .84, .82), .1, 'f') for k in range(3)]; [caixa(D, r, u, u + w, v + h * k / 3 - .02, v + h * k / 3 + .02, .065, .09, (.84, .84, .82), .1, 'f') for k in range(1, 3)]; varanda and _varanda(D, r, u - .4, u + w + .4, v - .1, (.80, .80, .78), .75, False, True)
def _jardim(m, B):
    """Casa antiga de dois pisos; no lado do largo a churrasqueira e, em cima, a esplanada coberta do Jardim Bar."""
    D = B['detalhe']; M = B['mobil']; BR = (.74, .73, .70); c = _anel(JB); lo = min(_y(m, p) for p in c) - 1; n = lado(*X((178.1, 92.1), (208.1, 81.1)), 0, np.array([-.3, -.95])); y = max(_y(m, n.p(u, 0, 1.5)[::2]) for u in (1, 15, 30)) + .15; n.y = y; top = y + 6.6
    m.wall_ring(B, 'muro_reboco', c, lo, top, BR, .1, y); [m.hip(B, Polygon(q), top, .34, .7, np.array(TEL), .3) for q in (JB1, JB2)]; L = n.L; k = 8; w = L / k
    for j in range(k): u = j * w + w / 2 - .6; _granito(D, n, u, 3.9, 1.2, 1.9, j in (2, 5)); caixa(D, n, j * w + .35, (j + 1) * w - .35, .15, 2.7, 0, .03, VIDRO, .9, 'f'); caixa(D, n, j * w - .3 if j else 0, j * w + .3, 0, 3., 0, .07, (.33, .32, .30), .1, 'fed')
    caixa(D, n, 0, L, 3., 3.2, 0, .1, GRAN, 0, 'fcb'); caixa(D, n, 0, L, 6.35, 6.6, 0, .25, BR, .1, 'fb'); pn = lado(*X((178.1, 92.1), (185.1, 111.7)), y, np.array([-.95, .3])); [_granito(D, pn, u, 3.9, 1.1, 1.7) for u in (3, 8, 13, 17.5)]
    e = lado(ja, jb, y, jn); s = e.t @ jt > 0; V = lambda u, w=0: u if s else e.L - u - w; yb = _y(m, J(22.6, 5.)) + .15; b = yb - y       # u a contar da esquina da Rua Principal; b = piso da esplanada
    for u in (2., 6.2, 10.4): caixa(D, e, V(u, 2.4) - .1, V(u, 2.4) + 2.5, 3.9, 5.7, 0, .05, (.84, .84, .82), .1, 'fcbed'); caixa(D, e, V(u, 2.4), V(u, 2.4) + 2.4, 4., 5.6, .05, .055, VIDRO, .9, 'f'); caixa(D, e, V(u, 2.4), V(u, 2.4) + 2.4, 5.1, 5.6, .055, .075, (.70, .70, .67), .1, 'fb'); caixa(D, e, V(u, 2.4) + 1.17, V(u, 2.4) + 1.23, 4., 5.6, .055, .08, (.84, .84, .82), .1, 'f')
    for u, w_, tx, cr in ((5., 3.6, 'O CHURRASCO', (.20, .06, .12)), (.6, 3.6, 'OURIVESARIA', (.16, .10, .09))):
        _placa(m, *e.p(V(u, w_) + w_ / 2, 3.35, .1), jn, w_, .62, tx, cr, (.86, .72, .30)); caixa(D, e, V(u + .3, 2.8), V(u + .3, 2.8) + 2.8, 0, 2.6, 0, .05, (.22, .23, .24), .2, 'fced'); caixa(D, e, V(u + 1., 1.3), V(u + 1., 1.3) + 1.3, .05, 2.4, .05, .07, (.62, .63, .63), .4, 'f'); caixa(D, e, V(u + 1.12, 1.06), V(u + 1.12, 1.06) + 1.06, .15, 2.25, .07, .075, VIDRO, .9, 'f'); caixa(D, e, V(u + .2, 3.2), V(u + .2, 3.2) + 3.2, 2.62, 2.7, 0, .9, (.60, .61, .60), .4, 'fcbed')
    # esplanada: base verde, piso, pilares, guarda e cobertura clara com faixa bege
    VD, x0, x1, F = (.02, .12, .075), 14.6, 22.8, 6.2; u0 = V(x0, x1 - x0); u1 = u0 + x1 - x0; caixa(M, e, u0, u1, min(-1.5, b - 2.6), b, .05, F, VD, .2, 'fced'); caixa(D, e, u0, u1, b, b + .02, .05, F, (.32, .20, .15), .1, 'c'); T = b + 2.75; esq = V(x0) if s else V(x0)
    for u, o in [(u, F - .12) for u in np.linspace(u0 + .1, u1 - .1, 3)] + [(u0 + .1, .3), (u1 - .1, .3), (u0 + .1, F / 2), (u1 - .1, F / 2)]: caixa(M, e, u - .08, u + .08, b, T, o - .08, o + .08, VD, .4, 'fted')
    for v in (.3, .55, .8, 1.05):
        caixa(D, e, u0, u1, b + v - .025, b + v + .025, F - .14, F - .09, VD, .4, 'ftcb')
        a_ = u0 if s else u1 - .05; caixa(D, e, a_, a_ + .05, b + v - .025, b + v + .025, .1, F - .1, VD, .4, 'edcb')
    caixa(D, e, u0 - .45, u1 + .45, T, T + .3, -.0, F + .5, (.62, .57, .46), .1, 'fbed'); face(D, [e.p(u0 - .45, T + .3, F + .5), e.p(u1 + .45, T + .3, F + .5), e.p(u1 + .45, T + .95, 0), e.p(u0 - .45, T + .95, 0)], e.d3(0, 1, .1), (.84, .84, .82, .1)); [face(D, [e.p(u, T + .3, 0), e.p(u, T + .3, F + .5), e.p(u, T + .95, 0), e.p(u, T + .95, 0)], e.d3(o, 0, 0), (.62, .57, .46, .1)) for u, o in ((u0 - .45, -1), (u1 + .45, 1))]; [caixa(D, e, u - .04, u + .04, T - .12, T - .01, .1, F, VD, .2, 'fbed') for u in np.linspace(u0, u1, 5)]
    caixa(D, e, u0 + 2.2, u0 + 4.6, b, b + 2.4, 0, .04, (.10, .09, .09), .1, 'fced'); _placa(m, *e.p(u0 + 3.4, b + 2.62, .06), jn, 1.9, .32, 'JARDIM BAR', (.30, .29, .26), (.72, .70, .62)); caixa(D, e, u1 - 3., u1 - .6, b + .8, b + 2.3, 0, .05, VIDRO, .9, 'f')
    for u in (1.5, 3.9, 6.4):
        for o in (2., 4.4):
            r = Ref(e.a + e.t * (u0 + u - .35) + e.n * o, e.a + e.t * (u0 + u + .35) + e.n * o, yb); caixa(D, r, 0, .7, .70, .74, -.35, .35, (.45, .45, .44), .4, 'fctedb'); caixa(D, r, .31, .39, 0, .7, -.04, .04, (.12, .12, .12), .4, 'fted'); [(caixa(D, r, x, x + .42, .42, .46, -.2, .2, (.13, .11, .10), .1, 'fctedb'), caixa(D, r, x + z, x + z + .04, .02, .85, -.2, .2, (.13, .11, .10), .1, 'fted')) for x, z in ((-.62, 0), (.9, .38))]
# ---------------------------------------------------------------- a volta
def _cruzeiro(m, p, d):
    B = m.chunks[m.cid(*p)]['muro_reboco']; y = _y(m, p); r = Ref(p - d * 1.1, p + d * 1.1, y); M = 1.1; cx = lambda a, v0, v1, o=None, f='fcted': caixa(B, r, M - a, M + a, v0, v1, -(o or a), o or a, (.60, .57, .50), .1, f)
    cx(.72, -.5, .3); cx(.56, .3, .5); cx(.40, .5, 1.45); cx(.54, 1.45, 1.62); cx(.17, 1.62, 4.7, .15); cx(.86, 3.85, 4.17, .15, 'fctbed')
def _haste(m, p, h, cor=(.55, .56, .57), r=.05): tubo(m.chunks[m.cid(*p)]['detalhe'], *p, _y(m, p) - .3, _y(m, p) + h, r, cor, .5, 6)
def _setas(m, p, ang, nomes):
    """Placas de direcao, umas por cima das outras."""
    _haste(m, p, 4.2, r=.07); n = np.array([math.sin(ang), math.cos(ang)]); t = np.array([n[1], -n[0]]); y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; q = p + t * .75
    for i, tx in enumerate(nomes): v = y + 4.0 - i * .42; r = Ref(q - t * .9, q + t * .9, v); caixa(D, r, 0, 1.8, -.17, .17, -.03, .03, (.80, .81, .81), .4, 'ftcbed'); [_placa(m, q[0] + n[0] * .06 * s, v, q[1] + n[1] * .06 * s, n * s, 1.6, .24, tx, (.80, .81, .81), (.05, .06, .10)) for s in (1, -1)]
def _guarda(m, a, b, h=1.0, cor=(.12, .22, .18), p=1.6):
    n = max(1, round(math.dist(a, b) / 6)); P = [a + (b - a) * k / n for k in range(n + 1)]
    for u, w in zip(P[:-1], P[1:]):
        yu, yw = _y(m, u), _y(m, w); r = Ref(u, w, 0); D = m.chunks[m.cid(*u)]['mobil']; Y = lambda s: yu + (yw - yu) * s / r.L
        for v in (.35, .68, h):
            for s in (1, -1): face(D, [r.p(0, yu + v - .03, s * .025), r.p(r.L, yw + v - .03, s * .025), r.p(r.L, yw + v + .03, s * .025), r.p(0, yu + v + .03, s * .025)], r.d3(0, 0, s), (*cor, .4))
        for s in np.arange(0, r.L, p): caixa(D, r, s - .03, s + .03, Y(s) - .3, Y(s) + h, -.03, .03, cor, .4, 'fted')
def _muro(m, pts, alto, cor, e=.24, passo=3.):
    c = np.array(LineString(pts).segmentize(passo).coords); h = np.array([_y(m, p) for p in c]) + alto; [murete(m, a, b, min(_y(m, a), _y(m, b)) - 1, u, v, cor, e) for a, b, u, v in zip(c[:-1], c[1:], h[:-1], h[1:]) if math.dist(a, b) > .1]
def exteriores(m, CHAO):
    if not feito(m): return
    livre = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.05), m.BU.intersection(g.buffer(5)), m.SW.intersection(g.buffer(5))])); BT = (.56, .55, .52)
    for i, (g, carros) in enumerate(FRENTES):
        CHAO += [(q, 85, 140) for q in m.polys(livre(g)) if q.area > .4]; m.OCUPADO.append(g); f = PREDIOS[TALHO_I + 1 + (0, 2, 4)[i]][0]; t = (f[1] - f[0]) / math.dist(f[0], f[1]); n = np.array([-t[1], t[0]])
        for k, p in enumerate(X(*carros) if carros else ()):
            if not ruas.alarga(m, 1.6).contains(Point(p)): m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(*(n if k % 2 else -n)), 3), mod=(k * 3 + i) % 4))
    CHAO += [(q, k, c) for g, k, c in ((FLOR_T, 255, 150), (VIDR_L, 170, 130), (STAND, 0, 80), (Polygon(US((12.6, 4.4), (30.4, 4.4), (30.4, 6.2), (12.6, 6.2))), 255, 180), (Polygon(US((12.6, 6), (13, 6), (13, 48), (12.6, 48))), 0, 150)) for q in m.polys(livre(g)) if q.area > .4]
    # USF: pilar da entrada, muros do terreno, guardas e relvado
    p = US((1.7, 1.2))[0]; r = Ref(p - _t * .7, p + _t * .7, _y(m, p)); caixa(m.chunks[m.cid(*p)]['mobil'], r, 0, 1.4, -.5, 1.7, -.2, .2, (.24, .25, .26), .2, 'fcted'); _muro(m, US((2.6, 3), (3., 48), (34.4, 50.4), (34.4, 8)), .9, BT); _guarda(m, *US((30.2, 6.4), (34.4, 6.4)), 1.0, (.20, .21, .22)); _guarda(m, *US((12.9, 5.2), (12.9, 15)), 1.0, (.20, .21, .22)); [_haste(m, p, 4.2, (.18, .19, .20), .07) for p in US((12.2, 16), (12.2, 32), (32, 7))]
    # Flor de Canedo: guarda-sois pretos e vedacao baixa de madeira
    q = X((-40, 299), (-35.8, 298), (-31.6, 297), (-27.4, 296), (-41, 295.2), (-36.8, 294.2)); [m.bairros._sol(m, p, (.035, .035, .04)) for p in q]; [m.bairros._mesa(m, p + [1.4, .3], (.42, .22, .08)) for p in q]
    a, b = X((-43, 293.4), (-24.5, 288.7)); r = lado(a, b, 0, np.array([-.25, -.97]))
    for u in np.arange(.3, r.L - .3, .42):
        if abs(u - r.L * .62) > 1.1: z = r.a + r.t * u; k = Ref(z, z + r.t * .3, _y(m, z)); caixa(m.chunks[m.cid(*z)]['mobil'], k, 0, .28, -.2, .95, -.03, .03, (.24, .15, .10), .1, 'fted')
    # stand: muro branco baixo, bandeiras
    s = m.lines(LineString(X((31.3, 275), (33.5, 266.8), (46, 262.3), (62, 260.3), (75.5, 256.4))).difference(ruas.alarga(m, .35))); [_muro(m, l.coords, .75, (.84, .84, .82)) for l in s if l.length > 2]
    for p, k in zip(X((60, 262.6), (62.4, 262.2), (64.8, 261.7)), ((.05, .15, .45), (.50, .05, .06), (.05, .25, .12))): _haste(m, p, 6.5); y = _y(m, p); r = Ref(p, p + [1.5, .3], y); caixa(m.chunks[m.cid(*p)]['detalhe'], r, .05, 1.5, 5.3, 6.4, -.01, .01, k, .1, 'ft')
    L_ = lambda p: not ruas.alarga(m, .4).contains(Point(p)); p = X((29.5, 262))[0]; p = next((p + np.array(d) for d in ((0, 0), (2, 6), (4, 8), (-14, 10), (-18, 9)) if L_(p + np.array(d))), None); p is not None and _setas(m, p, -math.pi / 2, ('CANEDO', 'BARREIRO', 'PAÇÔ', 'MOTA'))
    # Jardim Bar: cruzeiro, muro do jardim, platanos
    _cruzeiro(m, CRUZ, jt); _muro(m, [J(24.4, 1.5), J(24.6, 3.6), J(46, 8.6)], 2.0, (.66, .63, .57)); _muro(m, [J(14.2, 6.6), J(23.6, 6.6)], .22, (.55, .53, .48), .35)
    # largo dos platanos: guarda verde ao longo da rua e baliza listada na esquina
    g = LineString(X((181, 78.5), (191, 75.3), (201, 71.8))).difference(ruas.alarga(m, .7)); [_guarda(m, np.array(l.coords[0]), np.array(l.coords[-1])) for l in m.lines(g) if l.length > 3]
    # Continente: vedacao clara junto a rotunda
    for l in m.lines(LineString(X((246, -152.5), (256, -147.5), (268, -148), (278, -153), (287, -163), (291.5, -174))).difference(ruas.alarga(m, 1.7))):
        c = np.array(l.segmentize(3.).coords); [_guarda(m, a, b, 1.05, (.74, .75, .74), .5) for a, b in zip(c[:-1], c[1:]) if math.dist(a, b) > .5]
    m.OCUPADO += [*GP, USF, USF_E, USF_P, USF_R, FLOR_T, VIDR_L, STAND, CALC, LUG]
def relvados(m): return [USF_R] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    return [(*J(u, o), 2, s) for u, o, s in ((27, 5.6, 1.0), (33.5, 7.2, 1.05), (40, 8.8, .95))] + [(*p, 2, .3) for p in US((11.6, 9), (32, 20), (32, 32))] + [(*p, 2, .5) for p in X((416.5, -229.5), (427.5, -233.5), (438.5, -237.5), (383.5, -206.8)) if not ruas.alarga(m, .7).contains(Point(p))]
