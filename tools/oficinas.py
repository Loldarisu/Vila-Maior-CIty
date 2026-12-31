"""Cinco oficinas e dois stands escolhidos pelo dono do projeto com capturas a 26/12/2026, cada um com um lugar plano onde um carro entra e para. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT e nas moradas do INE: sitio, contornos e patios. Aproximado: fachadas. Estimado: portoes e letreiros das oficinas, porque as capturas delas sao so o mapa; os letreiros dizem o nome que o dono do projeto deu em 31/12/2026, so em texto e sem contactos.
LUGARES: (id, centro do lugar, direcao da frente do carro parado). Passa para mapa.json em 'locais_jogo'."""
import math
import ruas, oficina_caracas as caracas, oficina_lobao as lobao
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO
from canedo import _jan, _varanda, _haste

LARV, LARV_P = Polygon(X((-1001.7, 257), (-996.3, 259.3), (-1005.7, 283.6), (-1010.9, 281.8))), Polygon(X((-1011.2, 283.2), (-1004.9, 285), (-998.6, 287.6), (-995.6, 301.8), (-1004, 298.6), (-1013.6, 295.4), (-1009.6, 284)))
VM, VM_P = Polygon(X((-2116.2, -245.6), (-2086.1, -256.3), (-2092.9, -274.6), (-2123, -263.9))), Polygon(X((-2094.9, -281.9), (-2082, -281), (-2066, -279.5), (-2045.5, -281.3), (-2041.5, -280.4), (-2039.2, -271), (-2079.5, -260.4), (-2086, -256.4)))
FORN, FORN_P = Polygon(X((-1370.7, 3440.4), (-1360.2, 3443.3), (-1366.2, 3467.4), (-1376.8, 3464.))), Polygon(X((-1399.5, 3433.4), (-1377.4, 3434.4), (-1371.2, 3440.4), (-1377.2, 3464.2), (-1381, 3464.6), (-1400.5, 3460), (-1404.5, 3452)))
DS = Polygon(X((-877.3, 532.2), (-865.7, 534.4), (-858.6, 535.8), (-861.6, 552.4), (-876.9, 549.5), (-875.8, 544.2), (-879.6, 543.4))); DS_V = Polygon(X((-858.6, 535.8), (-856.3, 527.5), (-849.6, 528.8), (-851.4, 537.8), (-845.7, 539.), (-848.9, 555.), (-861.6, 552.4)))
DS_P = Polygon(X((-897.6, 543.4), (-893, 543), (-881.6, 545.2), (-877.2, 549.8), (-849, 555.2), (-852, 557.6), (-866, 556.8), (-884, 553.2), (-899, 547.6))); DS_C = Polygon(X((-879.4, 551.6), (-872, 553.2), (-872.6, 555.4), (-880.4, 553.8)))
LARV_N = Polygon(X((-1025, 245), (-985, 245), (-985, 294), (-1025, 294)))       # so se abre o muro do lado da rua
STAND = Polygon(X((33.5, 266.5), (46, 262), (62, 260), (76, 256), (77, 281), (33, 282.2), (31.3, 275))); ST_P = Polygon(X((49.5, 268), (59, 267), (59.5, 288), (50, 288.5)))
_u = lambda a, b: np.array(b, float) - a
LUGARES = [('of_larvao', X((-1005.2, 290.6))[0], (.32, .95)), ('of_vm', X((-2077.5, -270.5))[0], (.97, -.24)), ('of_fonte', caracas.LUGAR, caracas.FRENTE), ('of_fornos', X((-1387.5, 3447.5))[0], (-.97, -.24)), ('st_giao', X((-888.6, 547.2))[0], (-.95, -.30)), ('st_canedo', X((54.4, 274))[0], (.03, 1.)), ('of_lobao', lobao.LUGAR, lobao.FRENTE)]
PATIOS = ((LARV_P, 0, 80), (VM_P, 0, 85), (DS_P.difference(DS_C), 85, 165))
NOMES = ('of_larvao', 'of_vm', *caracas.NOMES, *lobao.NOMES, 'of_fornos', 'st_giao', 'st_giao_v', 'st_giao_t')
def feito(m, g=None): return dentro(m, g) if g is not None else any(dentro(m, q) for q in (LARV_P, VM_P, caracas.LARGO, lobao.LARGO, FORN_P, DS_P, STAND))
def estradas(m, roads): caracas.estradas(m, roads)
def pavimento(m):
    for q in (caracas.LARGO, lobao.LARGO):
        if dentro(m, q): m.RU[1] = shapely.union_all([m.RU[1], q]).buffer(0)
    if dentro(m, FORN_P): m.RU[1] = shapely.union_all([m.RU[1], FORN_P]).buffer(0)
    if dentro(m, ST_P): m.RU[1] = shapely.union_all([m.RU[1], ST_P.difference(STAND.buffer(-.3))]).buffer(0)
def passeios(m): return Polygon()
def sem_passeio(): return lobao.LARGO.union(LineString(lobao.ENTRADA).buffer(2.5))       # entrada de carros
def limpo(): return shapely.union_all([LARV_P.buffer(3.5).difference(LARV_P.buffer(5).intersection(LARV_N)), VM_P.buffer(1.5), caracas.limpo(), lobao.limpo(), FORN_P.buffer(2.), DS_P.buffer(1.), VM_P, FORN_P, DS_P, ST_P, *[g.buffer(.6) for g in (LARV, VM, FORN, DS, DS_V)]])
def edificios(m, bld):
    for g, k, c in ((LARV, 'of_larvao', (170, 176, 182)), (VM, 'of_vm', (214, 214, 212))):
        if dentro(m, g): m.centro.troca(m, bld, g, ((g, k, c),))
    if dentro(m, caracas.CORPO): m.centro.troca(m, bld, caracas.CORPO, tuple(zip((caracas.GAR, caracas.BET, caracas.NAV), caracas.NOMES, ((150, 160, 170), (60, 60, 62), (150, 162, 172)))))
    if dentro(m, lobao.CORPO): m.centro.troca(m, bld, lobao.CORPO, tuple(zip((lobao.CASA, lobao.PAV, lobao.NAVE), lobao.NOMES, ((150, 92, 74), (120, 122, 124), (226, 226, 224)))))
    if dentro(m, FORN):       # o quarteirao da fonte e um so contorno: tira-se-lhe a oficina
        for b in bld:
            if b[0].intersects(FORN) and not b[1].get('local') and b[0].area > 600:
                q = max(m.polys(b[0].difference(FORN.buffer(.3, join_style=2)).buffer(-.5, join_style=2).buffer(.5, join_style=2)), key=lambda g: g.area)
                if q.geom_type == 'Polygon': b[0] = shapely.geometry.polygon.orient(Polygon(q.exterior), -1)
        m.centro.troca(m, bld, FORN, ((FORN, 'of_fornos', (140, 92, 78)),))
    if dentro(m, DS):
        v = [b[0] for b in bld if b[0].intersection(DS).area > .5 * DS.area]; n = [(DS, 'st_giao', (84, 84, 88)), (DS_V, 'st_giao_v', (138, 92, 80))]
        if v:
            r = [q for q in m.polys(v[0].difference(DS.union(DS_V).buffer(.3, join_style=2)).buffer(-.6, join_style=2).buffer(.6, join_style=2)) if q.area > 40]
            if r: n.append((Polygon(max(r, key=lambda q: q.area).exterior), 'st_giao_t', (90, 92, 96)))
        m.centro.troca(m, bld, DS.union(DS_V), n)
def relevo(m):
    """Cada patio fica num plano quase direito, a partir da altura da rua a entrada."""
    for g, casa_ in ((LARV_P, LARV), (VM_P, VM), (caracas.LARGO, caracas.CORPO), (lobao.LARGO, lobao.CORPO), (FORN_P, FORN), (DS_P, DS), (STAND.union(ST_P), None)):
        if not dentro(m, g): continue
        t = g if casa_ is None else g.union(casa_); x0, z0, x1, z1 = t.buffer(12).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; x, z, h = m.X[s], m.Z[s], m.H[s]
        ruas = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(g) < 25 and r.surf < 3]); q = np.array(shapely.ops.nearest_points(ruas, g)[0].coords[0]); L = g.exterior; b = np.array([p for p in L.segmentize(1.).coords if ruas.distance(Point(p)) < 2.5] or [q]); y = np.array([_y(m, p) for p in b]); c = np.zeros(2)
        if len(b) > 4: c = np.linalg.lstsq(np.c_[b - b.mean(0), np.ones(len(b))], y, rcond=None)[0][:2]; n = np.hypot(*c); c = c * min(1, .03 / max(n, 1e-6))
        if g is lobao.LARGO: c = c + lobao.QUEDA
        alvo = y.mean() + c[0] * (x - b[:, 0].mean()) + c[1] * (z - b[:, 1].mean()); p = shapely.points(x, z); d = shapely.distance(t, p); e = shapely.distance(ruas, p); w = np.clip(1 - d / 8, 0, 1) * np.clip((e - .6) / 3.5, 0, 1); w = w * w * (3 - 2 * w); h += (alvo - h) * w
# ---------------------------------------------------------------- edificios
def _corpo(m, B, g, alto, cor, cota=None):
    c = _anel(g); hs = [_y(m, p) for p in c]; y = float(np.median(hs)) + .1 if cota is None else cota; m.wall_ring(B, 'muro_reboco', c, min(*hs, y) - 1, y + alto, cor, .1, y); ce = np.array(g.centroid.coords[0]); return y, [lado(c[i], c[(i + 1) % len(c)], y, Ref(c[i], c[(i + 1) % len(c)], 0).n) for i in range(len(c))]
def _portoes(m, D, r, n, tx, cor, alto=3.6, aberto=True, uw=None):
    """Portoes de oficina (o primeiro aberto, com o escuro la dentro) e letreiro por cima."""
    u0, u1 = uw or (0, r.L); w = min(4., (u1 - u0 - .8) / n - .5); p = (u1 - u0) / n
    for i in range(n):
        u = u0 + p * (i + .5) - w / 2; caixa(D, r, u - .15, u + w + .15, 0, alto + .15, 0, .07, (.32, .33, .34), .2, 'fced'); caixa(D, r, u, u + w, .02, alto, .07, .075, (.045, .048, .05), 0, 'f') if aberto and i == 0 else (caixa(D, r, u, u + w, .02, alto, .07, .08, (.62, .64, .65), .4, 'f'), [caixa(D, r, u, u + w, v, v + .03, .08, .09, (.42, .44, .45), .2, 'fc') for v in np.arange(.4, alto, .4)])
        if aberto and i == 0: caixa(D, r, u, u + w, alto - .5, alto, .08, .2, (.62, .64, .65), .4, 'fcb'); [caixa(D, r, u + k, u + k + .9, .02, h_, .076, .08, c_, .1, 'f') for k, h_, c_ in ((.3, 1.1, (.32, .04, .03)), (1.5, 1.9, (.12, .13, .14)), (2.6, .9, (.05, .10, .24))) if k + .9 < w]
    c = (u0 + u1) / 2; caixa(D, r, max(u0, c - 2.6), min(u1, c + 2.6), alto + .45, alto + 1.25, .02, .14, cor, .2, 'fctbed'); _placa(m, *r.p(c, alto + .85, .18), r.n, min(4.4, u1 - u0 - .8), .62, tx, cor, (.93, .93, .91))
def _frente(R, v): return max(R, key=lambda r: r.n @ np.asarray(v, float) * 100 + min(r.L, 60) * .5 if r.L > 3.5 else -1e3)
def casa(m, g, qual):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; D = B['detalhe']; AZ, ESC = (.04, .11, .27), (.07, .075, .08)
    if qual == 'of_larvao': y, R = _corpo(m, B, g, 5.4, (.66, .67, .67), _y(m, X((-1008, 285))[0]) + .06); m.bairros._plano(m, B, g, y + 5.2, (.46, .48, .50)); _portoes(m, D, _frente(R, (.3, .95)), 1, 'OFICINA DO TINO', AZ)
    elif qual == 'of_vm':
        y, R = _corpo(m, B, g, 7., (.74, .74, .72), _y(m, X((-2086, -266))[0]) + .06); m.gable(B, shapely.geometry.polygon.orient(g, -1), g.minimum_rotated_rectangle, y + 7., .3, .14, np.array((.80, .80, .79)), .2, (.74, .74, .72), y, 'muro_reboco', .1); _portoes(m, D, _frente(R, (.93, -.35)), 3, 'OFICINA DO SIMÃO', AZ, 4.2)
        for r in R: r.L > 25 and [_jan(D, r, u, 4.6, 2.6, 1.1, n=3) for u in np.arange(2, r.L - 3, 5)]
    elif qual in caracas.NOMES: caracas.casa(m, g, qual)
    elif qual in lobao.NOMES: lobao.casa(m, g, qual)
    elif qual == 'of_fornos': y, R = _corpo(m, B, g, 6., (.72, .71, .68), _y(m, X((-1377, 3452))[0]) + .06); m.hip(B, g, y + 6., .3, .25, np.array((.40, .32, .28)), .3); f = _frente(R, (-.97, -.24)); _portoes(m, D, f, 4, 'OFICINA DO CARLOS', AZ, 4.)
    elif qual == 'st_giao': _stand(m, B, g)
    elif qual == 'st_giao_v':
        y, R = _corpo(m, B, g, 6.4, (.80, .80, .78)); m.hip(B, g, y + 6.4, .35, .3, np.array((.40, .32, .28)), .3); f = _frente(R, (-.2, .98)); f.y = y; caixa(D, f, .5, f.L - .5, .1, 2.7, 0, .04, VIDRO, .9, 'f'); caixa(D, f, .4, f.L - .4, 2.7, 3.2, 0, .14, (.42, .05, .05), .2, 'fcbed'); [_jan(D, f, u, 3.9, 1.1, 1.5, (.16, .14, .13)) for u in np.arange(1., f.L - 1.6, 2.8)]
    else: y, R = _corpo(m, B, g, 5., (.62, .62, .60)); m.bairros._plano(m, B, g, y + 4.9, (.20, .21, .22))
def _stand(m, B, g):
    """Dois pisos em bege: montras entre pilares de pedra castanha, varanda corrida, chamine de tijolo e escada do lado poente."""
    D = B['detalhe']; BG, PC, MD = (.72, .60, .47), (.20, .145, .11), (.17, .075, .045); y, R = _corpo(m, B, g, 6.5, BG, max(_y(m, p) for p in X((-876.9, 551), (-862, 554))) + .1); m.hip(B, g.convex_hull, y + 6.5, .85, .3, np.array((.23, .20, .19)), .3); f = _frente(R, (-.2, .98)); L = f.L; p = f.t[0] > 0; U = lambda u, w=0: u if p else L - u - w
    caixa(D, f, 0, L, 0, 3., 0, .1, PC, .4, 'fced'); n = 4; w = L / n; [(caixa(D, f, U(i * w + .3, w - .6), U(i * w + .3, w - .6) + w - .6, .12, 2.75, .1, .12, VIDRO, .9, 'f'), caixa(D, f, U(i * w + w / 2) - .03, U(i * w + w / 2) + .03, .12, 2.75, .12, .15, (.06, .06, .06), .4, 'fed')) for i in range(n)]
    caixa(D, f, 0, L, 3., 3.25, 0, 1.35, BG, .1, 'fcbed'); _varanda(D, f, .1, L - .1, 3.25, BG, 1.35); caixa(D, f, U(.4, L - .8), U(.4, L - .8) + L - .8, 3.35, 6., .0, .03, MD, .2, 'f'); [_jan(D, f, U(u, 2.6), 3.4, 2.6, 2.2, (.80, .80, .78), 2, .95) for u in (.9, 5., L - 4.)]; _placa(m, *f.p(L / 2, 3.62, 1.4), f.n, 3., .5, 'DS AUTO', BG, (.08, .07, .07))
    q = np.array(g.centroid.coords[0]); r = Ref(q - [1., 0], q + [1., 0], y); caixa(D, r, 0, 2., 6.2, 9., -.6, .6, (.27, .10, .06), 0, 'fted'); caixa(D, r, -.15, 2.15, 9., 9.2, -.75, .75, (.07, .07, .07), .1, 'fctbed'); e = _frente(R, (-.98, -.2)); e.y = y; [caixa(B['mobil'], e, .3 + i * .28, .58 + i * .28, -.2, .3 + i * .29, .05, 1.3, (.56, .50, .42), .1, 'ftced') for i in range(int(min(11, (e.L - .5) / .28)))]
def _totem(m, p, d):
    y = _y(m, p); t = np.array([d[1], -d[0]]); r = Ref(p - t * .95, p + t * .95, y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, 1.9, -.3, 6.2, -.2, .2, (.56, .58, .59), .5, 'fcted')
    for s in (1, -1):
        a, b = ((.2, .23), (-.23, -.2))[s < 0]; [caixa(D, r, .12, 1.78, v0, v1, a, b, c, .2, 'ft') for v0, v1, c in ((4.5, 5.9, (.80, .81, .81)), (3.2, 4.3, (.05, .05, .055)), (2.5, 3., (.36, .38, .39)), (1.8, 2.3, (.05, .05, .055)))]; _placa(m, *r.p(.95, 3.75, .25 * s), r.n * s, 1.5, .5, 'DS AUTO', (.05, .05, .055), (.92, .92, .92)); _placa(m, *r.p(.95, 2.05, .25 * s), r.n * s, 1.5, .3, 'COMPRA E VENDA', (.05, .05, .055), (.92, .92, .92))
def exteriores(m, CHAO):
    m.LOCAIS_JOGO = [dict(id=k, x=round(float(p[0]), 2), y=round(_y(m, p), 2), z=round(float(p[1]), 2), r=round(math.atan2(-d[0], -d[1]), 3)) for k, p, d in LUGARES if dentro(m, Point(p).buffer(8))]
    for g, k, c in PATIOS:
        if dentro(m, g): CHAO += [(q, k, c) for q in m.polys(g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.05), m.BU.intersection(g.buffer(5)), m.SW.intersection(g.buffer(5))]))) if q.area > .4]
    m.OCUPADO += [q for q in (LARV_P, VM_P, caracas.LARGO, lobao.LARGO, lobao.LOTE_P, FORN_P, DS_P) if dentro(m, q)]; carro = lambda x, z, dx, dz, k: m.props.append(dict(t='carro', x=round(float(X((x, z))[0][0]), 2), y=round(_y(m, X((x, z))[0]) + .05, 2), z=round(float(X((x, z))[0][1]), 2), r=round(math.atan2(dx, dz), 3), mod=k % 4))
    if dentro(m, caracas.LARGO): caracas.exteriores(m)
    if dentro(m, lobao.LARGO): lobao.exteriores(m)
    if dentro(m, VM_P): [carro(-2071 + 2.9 * i, -263.4 - .78 * i, .3, .95, i) for i in range(4)]
    if dentro(m, FORN_P): carro(-1384.5, 3459, -.97, -.24, 1); carro(-1385.4, 3455.6, -.97, -.24, 2)
    if dentro(m, STAND): [carro(x, z, .25, -.97, k) for k, (x, z) in enumerate(((37, 270.5), (40.2, 269.6), (43.4, 268.8), (63, 264.2), (66.2, 263.6), (69.4, 263), (72.6, 262.4), (71, 273), (67.6, 273.4), (39, 279), (42.4, 279)))]
    if dentro(m, DS_P): _totem(m, X((-870.8, 555.1))[0], np.array([-.55, .83])) if not ruas.alarga(m, .5).contains(Point(X((-870.8, 555.1))[0])) else _totem(m, X((-877.5, 552.4))[0], np.array([-.55, .83]))
def relvados(m): return [DS_C] if dentro(m, DS_P) else []
def arvores(m): return []
