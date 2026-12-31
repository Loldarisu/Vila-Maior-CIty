"""Piscina municipal e as duas escolas de Canedo, pedidas pelo dono do projeto com capturas a 26/12/2026 e refeitas com mais detalhe a 29/12/2026 (frente da rua, estacionamento, abrigo, portoes, recreio). Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contornos das escolas, do pavilhao, dos recreios, muros e acessos. Aproximado, visto nas capturas: alturas, janelas, vedacoes, cores, portoes. Estimado: a piscina (mais recente do que a fotografia aerea), posta no terreno que em 2021 estava em obras, junto ao acesso novo, com o tamanho lido nas capturas."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO
from canedo import _jan, _muro, _guarda, _haste

O = lambda *p: X(*[(-230 + x / 4, -510 + z / 4) for x, z in p])       # ortofoto das escolas
PIS_L = X((-72, -342), (-108, -368), (-123, -347), (-87, -321)); PISC = Polygon(PIS_L); PIS_P = Polygon(X((-68, -347), (-108, -376), (-114, -369), (-108, -368), (-72, -342)))
BA, BB, BC = Polygon(O((985, 553), (1080, 600), (975, 775), (878, 727))), Polygon(O((1133, 663), (1217, 708), (1140, 835), (1045, 787))), Polygon(O((1036, 678), (1100, 709), (1085, 738), (1020, 706)))
PORTARIA, FERR = Polygon(O((968, 497), (978, 488), (1003, 504), (995, 517))), Polygon(O((1215, 921), (1255, 937), (1230, 1007), (1187, 989)))
EB_A, EB_B, EB_T = Polygon(O((1222, 1103), (1365, 1158), (1366, 1237), (1198, 1160))), Polygon(O((1367, 1160), (1435, 1165), (1440, 1290), (1408, 1288), (1408, 1256), (1367, 1256))), Polygon(O((1337, 1257), (1407, 1257), (1407, 1322), (1335, 1312)))
PAV = Polygon(O((1357, 947), (1457, 962), (1435, 1125), (1357, 1114), (1360, 1087), (1296, 1077), (1305, 1010), (1339, 1014), (1344, 978), (1354, 978)))
REC1 = Polygon(O((890, 455), (1040, 540), (1395, 735), (1290, 930), (1270, 940), (1225, 1035), (1120, 985), (1150, 890), (1020, 850), (860, 740), (750, 610), (820, 435))); REC2 = Polygon(O((1375, 895), (1490, 915), (1470, 1140), (1370, 1160), (1230, 1100), (1290, 990), (1345, 945)))
REC3 = Polygon(O((1135, 1000), (1200, 1040), (1230, 1100), (1200, 1165), (1330, 1240), (1330, 1310), (1300, 1335), (1090, 1085), (1100, 1050)))
CAMPO = Polygon(O((1262, 708), (1395, 778), (1300, 930), (1190, 865))); AREIA = Polygon(O((825, 540), (890, 575), (850, 640), (775, 600))); ADRO_E = Polygon(O((1405, 1290), (1470, 1270), (1462, 1340), (1440, 1370), (1330, 1340), (1335, 1312), (1407, 1322)))
VED_V = O((822, 432), (900, 458), (960, 488)), O((1006, 512), (1130, 580), (1149, 590.5)), O((1167, 600.5), (1390, 722), (1440, 745), (1490, 830), (1500, 900), (1478, 1150)); VED_B = O((1130, 1120), (1180, 1190), (1240, 1262), (1290, 1312)), O((1340, 1345), (1390, 1368), (1430, 1372), (1452, 1352)), O((1470, 1255), (1476, 1160))
MOSTR = O((1040, 565))[0]; PORTOES = O((960, 488), (1006, 512)), O((1149, 590.5), (1167, 600.5)); ABRIGO = X((38.6, -377.2))[0]
NOMES = ('piscina_can', 'esc_a', 'esc_b', 'esc_c', 'esc_portaria', 'esc_ferr', 'eb_a', 'eb_b', 'eb_t', 'eb_pav')
CASAS = dict(zip(NOMES, (PISC, BA, BB, BC, PORTARIA, FERR, EB_A, EB_B, EB_T, PAV)))

def feito(m): return all(dentro(m, g) for g in (PISC, REC1, REC2))
def estradas(m, roads):
    if feito(m):
        for r in roads:
            if r.name == 'Alameda Alfredo Henriques' and r.g.distance(Point(X((150, -262))[0])) < 9: r.surf = 2       # cubos de granito, como nas capturas do 215
# ---- frente da rua: x de cada troco ao longo da via de servico
LUGARES, ILHA_AB, PORTAO_2, PONTA, BAIA = ((49.5, 56.2), (64.6, 118.)), (30., 49.5), (56.2, 64.6), 121., (-10., 13.)       # BAIA: paragem funda a poente do portao
def _via(m):
    """Via de servico em frente da escola: dados para medir ao longo dela (s) e para dentro (o, a partir do eixo)."""
    p = Point(X((68, -368))[0]); via = min((r for r in m.roads if not r.name and r.oneway), key=lambda r: r.g.distance(p), default=None)
    if via is None or via.g.distance(p) > 6: return None
    dentro_ = np.array(REC1.centroid.coords[0]); g = via.g if via.xz[0][0] < via.xz[-1][0] else LineString(via.xz[::-1]); c = np.array(g.coords); sx = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; S = lambda x: float(np.interp(X((x, 0))[0][0], c[:, 0], sx))
    def pt(s, o): p = np.array(g.interpolate(s).coords[0]); f = np.array(g.interpolate(min(s + 1, g.length)).coords[0]) - np.array(g.interpolate(max(s - 1, 0)).coords[0]); f /= np.hypot(*f); n = np.array([-f[1], f[0]]); n = n if n @ (dentro_ - p) > 0 else -n; return p + n * o, f, n
    def tira(x0, x1, o0, o1): u = np.linspace(S(x0), S(x1), max(2, int(abs(x1 - x0) / 3) + 1)); return Polygon([pt(s, o0)[0] for s in u] + [pt(s, o1)[0] for s in u[::-1]]).buffer(0)
    return via, S, pt, tira
def pavimento(m):
    """Os lugares sao piso a serio, em blocos, e nao so cor no chao."""
    if not feito(m) or not (v := _via(m)): return
    via, S, pt, tira = v; h = via.w / 2; m.RU[2] = shapely.union_all([m.RU[2], *[tira(a, b, h - .4, h + 4.9) for a, b in LUGARES]]).difference(shapely.union_all([m.RU[1], REC1])); m.RU[1] = m.RU[1].union(tira(*BAIA, h - .4, h + 3.9).difference(REC1.buffer(1.8)))
def passeios(m):
    if not feito(m) or not (v := _via(m)): return Polygon()
    via, S, pt, tira = v; h = via.w / 2; return shapely.union_all([tira(-16., BAIA[0], h, h + 6.9), tira(BAIA[0] - 1, BAIA[1] + 1, h + 3.9, h + 6.9), tira(BAIA[1], ILHA_AB[0] + 1, h, h + 6.9), tira(ILHA_AB[0], ILHA_AB[1], h, h + 6.9), tira(PORTAO_2[0], PORTAO_2[1], h, h + 6.9), tira(ILHA_AB[1] - 1, PONTA, h + 4.9, h + 6.9), tira(LUGARES[1][1], PONTA, h, h + 6.9)]).difference(shapely.union_all([REC1.buffer(.35), PORTARIA.buffer(.1)]))
def rebaixos(m):
    if not feito(m) or not (v := _via(m)): return []
    via, S, pt, tira = v; h = via.w / 2; return [tira(57.2, 62.6, h, h + 6.9).difference(REC1.buffer(.35))]       # entrada dos carros, pelo segundo portao
def limpo(): return shapely.union_all([REC1, REC2, REC3, PISC.buffer(3), PIS_P, ADRO_E, *[g.buffer(1) for g in CASAS.values()]])
def edificios(m, bld):
    if not feito(m): return
    for ks in (('piscina_can',), ('esc_a', 'esc_b', 'esc_c'), ('esc_portaria',), ('esc_ferr',), ('eb_a', 'eb_b', 'eb_t'), ('eb_pav',)): m.centro.troca(m, bld, shapely.union_all([CASAS[k].buffer(2) for k in ks]), [(CASAS[k], k, (150, 148, 144)) for k in ks])
def relevo(m):
    """Cada recinto fica num patamar, com o talude do lado de fora."""
    if not feito(m): return
    for g, porta in ((shapely.union_all([PISC.buffer(3), PIS_P]), X((-86, -362))[0]), (shapely.union_all([REC1, BA, BB, BC, FERR]), O((985, 482))[0]), (shapely.union_all([REC2, PAV]), None), (shapely.union_all([EB_A, EB_B, EB_T, REC3, ADRO_E]), O((1462, 1310))[0])):
        x0, z0, x1, z1 = g.buffer(16).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; x, z, h = m.X[s], m.Z[s], m.H[s]; k = shapely.contains_xy(g, x, z); A = np.c_[x[k], z[k], np.ones(k.sum())]; c = np.linalg.lstsq(A, h[k], rcond=None)[0]; o = np.array(g.centroid.coords[0]); n = np.hypot(c[0], c[1]); f = min(1, .018 / max(n, 1e-6)); y0 = _y(m, porta) if porta is not None else float(h[k].mean()); p0 = porta if porta is not None else o
        alvo = y0 + f * (c[0] * (x - p0[0]) + c[1] * (z - p0[1])); p = shapely.points(x, z); d = shapely.distance(g, p); e = shapely.distance(m.RALL.intersection(g.buffer(40)), p) if m.RALL.intersects(g.buffer(40)) else np.full(x.shape, 99.); w = np.clip(1 - d / 13, 0, 1); w = w * w * (3 - 2 * w) * np.clip((e - .8) / 5, 0, 1); h += (alvo - h) * w
# ---------------------------------------------------------------- edificios
def casa(m, g, qual): c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; {'piscina_can': _piscina, 'esc_portaria': _portaria}.get(qual, _bloco)(m, B, CASAS[qual], qual)
def _corpo(m, B, g, alto, cor, telhado=(.60, .60, .58), margem=1.2):
    c = _anel(g); hs = [_y(m, p) for p in c]; y = float(np.median(hs)) + .12; m.wall_ring(B, 'muro_reboco', c, min(hs) - 1, y + alto, cor, .1, y); m.bairros._plano(m, B, g, y + alto - .5, telhado); return y, [Ref(c[i], c[(i + 1) % len(c)], y) for i in range(len(c))]
def _bloco(m, B, g, q):
    D = B['detalhe']
    if q in ('esc_a', 'esc_b', 'esc_c'):       # escola de blocos bege com faixa de betao em cima
        alto = 7.6 if q != 'esc_c' else 4.2; bg, bt = (.94, .83, .60), (.72, .70, .64); y, R = _corpo(m, B, g, alto, bg)
        for r in R:
            caixa(D, r, 0, r.L, alto - 1.3, alto, 0, .1, bt, 0, 'fcbed'); caixa(D, r, 0, r.L, 0, .5, 0, .05, bt, 0, 'fc'); [caixa(D, r, 0, r.L, v, v + .015, 0, .004, (.56, .47, .32), 0, 'f') for v in np.arange(.9, alto - 1.4, .4)]; n = max(1, int(r.L / 4.8)); w = r.L / n
            rua = q != 'esc_c' and r.n @ np.array([.52, -.85]) > .8       # a fachada da rua e quase toda cheia: poucas janelas altas, com o estore corrido
            for k in range(n):
                caixa(D, r, k * w, k * w + .3, 0, alto - 1.3, 0, .06 if rua else .14, bt, 0, 'fed')
                for v in ((1.0, 4.3) if alto > 5 else (1.0,)):
                    if rua: (k + int(v)) % 2 and (caixa(D, r, k * w + w / 2 - .6, k * w + w / 2 + .6, v, v + 1.7, 0, .05, (.74, .74, .70), .1, 'fcbed'), caixa(D, r, k * w + w / 2 - .5, k * w + w / 2 + .5, v + .1, v + 1.6, .05, .06, (.86, .85, .80), .1, 'f'))
                    else: _jan(D, r, k * w + .9, v, w - 1.5, 1.25, (.80, .80, .77), 3, (.0, .4, .0, .7)[(k + int(v)) % 4])
            if r.L > 14: [_foco(D, r, u) for u in np.arange(3.6, r.L - 2, 9.)]
        if alto > 5: a = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; t = (a[1] - a[0]) if math.dist(a[0], a[1]) > math.dist(a[1], a[2]) else (a[2] - a[1]); l = np.hypot(*t); t = t / l; c = np.array(g.centroid.coords[0]); [caixa(D, Ref(c + t * (s * l - 3.4), c + t * (s * l + 3.4), y), 0, 6.8, alto - .5, alto + .9, -3., 3., (.40, .41, .42), .1, 'fctbed') for s in ((-.32, 0, .32) if q == 'esc_a' else (.05,))]
    elif q == 'esc_ferr': y, R = _corpo(m, B, g, 3.2, (.62, .60, .55), (.48, .46, .43)); [caixa(D, r, 0, r.L, 2.9, 3.2, 0, .25, (.44, .42, .38), 0, 'fcb') for r in R]
    elif q == 'eb_pav':
        y, R = _corpo(m, B, g, 6.6, (.70, .70, .69), (.84, .85, .85)); [caixa(D, r, 0, r.L, 4.6, 5.8, 0, .04, (.62, .70, .72), .6, 'f') for r in R if r.L > 9]; [caixa(D, r, 0, r.L, 6.3, 6.7, 0, .12, (.52, .53, .53), .4, 'fcb') for r in R]
    else:       # EB Canedo: paineis claros e faixas de janelas
        alto = {'eb_a': 7.4, 'eb_b': 6.6, 'eb_t': 9.4}[q]; cl = (.73, .72, .69); y, R = _corpo(m, B, g, alto, cl)
        for r in R:
            if r.L < 3: continue
            [caixa(D, r, u, u + .02, 0, alto, 0, .005, (.56, .55, .53), 0, 'f') for u in np.arange(2.4, r.L - .5, 2.4)]; caixa(D, r, 0, r.L, alto - .08, alto + .05, -.1, .06, (.50, .50, .49), .1, 'fcb')
            if q == 'eb_t': caixa(D, r, r.L * .2, r.L * .8, 5.8, 6.4, 0, .02, VIDRO, .9, 'f'); caixa(D, r, r.L * .15, r.L * .85, .7, 2.7, 0, .02, VIDRO, .9, 'f'); [caixa(D, r, r.L * k, r.L * k + .08, .7, 2.7, .02, .05, cl, .1, 'fed') for k in (.3, .45, .6, .72)]
            else:
                for v in (1., 4.4):
                    if v + 1.7 < alto and r.L > 7: caixa(D, r, .9, r.L - .9, v, v + 1.5, 0, .02, VIDRO, .9, 'f'); caixa(D, r, .7, r.L - .7, v + 1.5, v + 1.75, 0, .35, cl, .1, 'fcbed'); [caixa(D, r, u, u + .1, v, v + 1.5, .02, .06, (.34, .35, .36), .2, 'fed') for u in np.linspace(.9, r.L - 1., max(3, int(r.L / 2.4)))]
def _piscina(m, B, g, q):
    """Edificio baixo e comprido, branco, com o piso de cima recuado, uma ponta escura e a consola da entrada."""
    D = B['detalhe']; BR, ES = (.84, .84, .81), (.10, .105, .11); y, R = _corpo(m, B, g, 7.6, BR); f = next(r for r in R if r.L > 40 and r.n @ (X((-60, -400))[0] - r.a) > 0); L = f.L; U = (lambda u, w=0: u) if (f.t @ (PIS_L[1] - PIS_L[0])) > 0 else (lambda u, w=0: L - u - w)       # u a contar da ponta do acesso
    caixa(D, f, U(L - 6.5, 6.5), U(L - 6.5, 6.5) + 6.5, 0, 7.6, 0, .05, ES, .6, 'fced'); [caixa(D, r, 0, r.L, 0, 7.6, 0, .05, ES, .5, 'f') for r in R if abs(r.n @ f.n) < .3 and Point(PIS_L[1]).distance(LineString([r.a, r.a + r.t * r.L])) < 1]
    caixa(D, f, U(-1.5, 24), U(-1.5, 24) + 24, 3.1, 4.3, 0, 2.6, BR, .1, 'fctbed'); caixa(D, f, U(2.2, 1.), U(2.2, 1.) + .5, 0, 3.1, 1.6, 2.3, BR, .1, 'fted'); caixa(D, f, U(.6, 9.5), U(.6, 9.5) + 9.5, .1, 3., 0, .03, VIDRO, .9, 'f'); [caixa(D, f, U(u), U(u) + .07, .1, 3., .03, .08, (.20, .21, .21), .4, 'fed') for u in np.linspace(.7, 10., 6)]
    for u, w in ((3.5, 5.5), (29.5, 5.5)): caixa(D, f, U(u, w), U(u, w) + w, 4.7, 6.5, 0, .02, VIDRO, .9, 'f'); [caixa(D, f, U(u, w) + w * k, U(u, w) + w * k + .06, 4.7, 6.5, .02, .05, (.30, .32, .32), .4, 'fed') for k in (.33, .66)]
    caixa(D, f, 0, L, 7.45, 7.68, -.1, .08, (.62, .62, .60), .1, 'fcb'); _placa(m, *f.p(U(17.), 3.72, 2.64), f.n, 6., .5, 'PISCINA MUNICIPAL', BR, (.12, .40, .18)); [_placa(m, *f.p(U(20.5), 5.8 - i * .5, .06), f.n, 2.6, .42, s, BR, (.12, .40, .18)) for i, s in enumerate(('PISCINA', 'CANEDO'))]
    c = np.array(g.centroid.coords[0]); [caixa(D, Ref(c + f.t * s - f.t * 1.2, c + f.t * s + f.t * 1.2, y), 0, 2.4, 7.1, 8.4, -1., 1., (.62, .63, .64), .4, 'fctbed') for s in (-14, -6, 11)]
def _foco(D, r, u): caixa(D, r, u - .03, u + .03, 5.2, 5.28, 0, .5, (.05, .16, .10), .2, 'fctbed'); caixa(D, r, u - .16, u + .16, 5.28, 5.5, .3, .62, (.05, .16, .10), .2, 'fctbed')
def _portaria(m, B, g, q):
    y, R = _corpo(m, B, g, 2.9, (.60, .58, .52)); D = B['detalhe']; m.hip(B, g, y + 2.9, .5, .3, np.array((.40, .31, .27)), .15); [_jan(D, r, r.L * .25, 1., r.L * .5, 1.1, (.10, .22, .15)) for r in R if r.L > 3]
# ---------------------------------------------------------------- a volta
def _gradil(m, pts, base, alto, cor, corm, ondas=False):
    """Murete com varas; nas ondas, as varas sao as curvas beges da EB."""
    for l in m.lines(LineString(pts).segmentize(3.).difference(ruas.alarga(m, .3))):
        if l.length < 1.5: continue
        c = np.array(l.segmentize(3.).coords); _muro(m, c, base, corm, .28)
        for a, b in zip(c[:-1], c[1:]):
            if math.dist(a, b) < .3: continue
            ya, yb = _y(m, a) + base, _y(m, b) + base; r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; Yy = lambda u: ya + (yb - ya) * u / r.L; p = .42 if ondas else .26
            for u in np.arange(p / 2, r.L, p):
                if ondas: [face(D, [r.p(u - .05, Yy(u) + v0, o0), r.p(u + .05, Yy(u) + v0, o0), r.p(u + .05, Yy(u) + v1, o1), r.p(u - .05, Yy(u) + v1, o1)], r.d3(0, 0, s), (*cor, .2)) for (v0, o0), (v1, o1) in (((0, 0), (alto * .5, .09)), ((alto * .5, .09), (alto, -.02))) for s in (1, -1)]
                else: caixa(D, r, u - .018, u + .018, Yy(u), Yy(u) + alto, -.018, .018, cor, .4, 'fed')
            for v in (.18, alto - .22):
                for s in (1, -1): face(D, [r.p(0, ya + v, s * .03), r.p(r.L, yb + v, s * .03), r.p(r.L, yb + v + .05, s * .03), r.p(0, ya + v + .05, s * .03)], r.d3(0, 0, s), (*cor, .2))
def encostas(m): return [REC1.buffer(13), REC2.buffer(13), REC3.buffer(13)] if feito(m) else []       # terra a volta dos patios: encosta corrida, sem bicos (assenta.py)
def _encosta(m):
    """Dentro dos recintos, onde o patio cai para a rua e um talude: fica com erva e nao com cimento."""
    R = shapely.union_all([REC1, REC2, REC3]); x0, z0, x1, z1 = R.bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; g = np.gradient(m.H[s], m.G); k = np.hypot(*g) > .3
    g = shapely.union_all(shapely.box(m.X[s][k] - 1.1, m.Z[s][k] - 1.1, m.X[s][k] + 1.1, m.Z[s][k] + 1.1)).buffer(1.5).buffer(-1.5).intersection(R).difference(shapely.union_all([CAMPO, *[LineString(q).buffer(4) for q in PORTOES], m.RALL.intersection(R.buffer(30)), m.SW.intersection(R.buffer(30))])); return shapely.union_all([q for q in m.polys(g) if q.area > 15])
def exteriores(m, CHAO):
    if not feito(m): return
    m.OCUPADO += [REC1, REC2, REC3, PISC, PIS_P, ADRO_E]; tira = shapely.union_all([_encosta(m), m.RALL.intersection(REC1.buffer(180)).buffer(.1), m.BU.intersection(REC1.buffer(180)), m.SW.intersection(REC1.buffer(180))]); hortas = shapely.union_all([Polygon(O(*q)) for q in (((820, 435), (895, 460), (790, 600), (752, 608)), ((1370, 790), (1400, 760), (1380, 740)))])
    CHAO += [(q, k, c) for g, k, c in ((REC1.difference(CAMPO).difference(AREIA), 0, 75), (CAMPO, 0, 100), (AREIA, 0, 205), (REC2, 0, 85), (REC3, 0, 80), (ADRO_E, 85, 170), (PIS_P, 255, 190)) for q in m.polys(g.difference(tira)) if q.area > .8]
    VD, BGE, RSA = (.02, .11, .06), (.68, .65, .56), (.60, .46, .40); [_gradil(m, v, .7, 1.55, VD, (.50, .48, .44)) for v in VED_V]; [_gradil(m, v, 1.0, 1.5, BGE, RSA, True) for v in VED_B]
    _frente_rua(m, CHAO); _recreio(m)
    for p in O((1015, 545), (1026, 551), (1037, 557)): _haste(m, p, 9., (.62, .63, .64), .05)
    # campo de jogos: balizas e tabelas
    a, b = O((1328, 743), (1245, 897)); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]])
    for p in (a + t * 3, b - t * 3): y = _y(m, p); r = Ref(p - n * 1.55, p + n * 1.55, y); D = m.chunks[m.cid(*p)]['detalhe']; [caixa(D, r, u, u + .1, -.2, 2.1, -.05, .05, (.85, .85, .85), .4, 'fted') for u in (0, 3.)]; caixa(D, r, 0, 3.1, 2.05, 2.15, -.05, .05, (.85, .85, .85), .4, 'ftcb')
    # entrada da EB pela alameda: consola, parede com o nome e portao
    p, q = O((1466, 1300), (1448, 1296)); r = lado(p + (np.array([0, -4.2])), p + (np.array([0, 4.2])), 0, np.array([1., .1])); y = r.y = _y(m, p) + .08; B = m.chunks[m.cid(*p)]; CL = (.76, .75, .72)
    if not ruas.alarga(m, .3).intersects(LineString([r.a, r.a + r.t * r.L])): caixa(B['mobil'], r, 0, 3., -.6, 3.1, -.35, .0, CL, .1, 'fcted'); caixa(B['mobil'], r, 7.2, 8.4, -.6, 3.4, -4., .0, CL, .1, 'fcted'); caixa(B['detalhe'], r, -.6, 8.4, 3.1, 3.9, -5., .5, CL, .1, 'fctbed'); [caixa(B['detalhe'], r, u, u + .035, 0, 2.2, -.2, -.16, (.40, .38, .34), .4, 'fted') for u in np.arange(3.1, 7.2, .2)]; _placa(m, *r.p(1.5, 1.9, .03), r.n, 2.2, .5, 'eb canedo', CL, (.24, .23, .21))
    # piscina: parque infantil de vedacao as cores e arvores novas
    a, b = X((-84, -360.5), (-98, -371)); r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']
    for i, u in enumerate(np.arange(0, r.L, .3)):
        v = r.a + r.t * u
        if not ruas.alarga(m, .3).contains(Point(v)): k = Ref(v, v + r.t * .22, _y(m, v)); caixa(D, k, 0, .22, 0, .95, -.03, .03, ((.55, .08, .06), (.70, .42, .05), (.12, .34, .14), (.10, .24, .48))[i % 4], .2, 'fcted')
    [_haste(m, p, 7.5, (.58, .59, .60), .06) for p in X((-66, -352), (-101, -381), (-40, -395)) if not ruas.alarga(m, .5).contains(Point(p))]
def _portao(m, a, b, pilar=(.72, .71, .67), aberto=False):
    """Portao verde de duas folhas entre pilares claros."""
    VD = (.02, .13, .07); t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); y = max(_y(m, a), _y(m, b)); L = math.dist(a, b)
    for p in (a, b): r = Ref(p - t * .22, p + t * .22, _y(m, p)); caixa(m.chunks[m.cid(*p)]['mobil'], r, 0, .44, -.5, 2.3, -.22, .22, pilar, .1, 'fcted')
    for p, d in ((a + t * .3, t), (b - t * .3, -t)):
        e = -n * (1 if n[1] < 0 else -1) if aberto else d; r = Ref(p, p + e * (L / 2 - .32), y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, r.L, .08, .62, -.02, .02, VD, .3, 'ftcb'); [caixa(D, r, 0, r.L, v, v + .06, -.03, .03, VD, .3, 'ftcb') for v in (.08, 1.05, 1.95)]; [caixa(D, r, u, u + .035, .6, 2.0, -.018, .018, VD, .3, 'fted') for u in np.arange(0, r.L, .15)]
def _abrigo_onda(m, p, t, n):
    """Abrigo de paragem com a cobertura em onda e a parede branca de tras, sem o mural."""
    y = _y(m, p); r = Ref(p - t * 4.4, p + t * 4.4, y); r = r if r.n @ n > 0 else Ref(r.a + r.t * r.L, r.a, y); B = m.chunks[m.cid(*p)]; D = B['detalhe']; caixa(B['mobil'], r, 1.2, 7.4, -.4, 1.75, -.95, -.75, (.84, .84, .81), .1, 'fcted'); ES = (.07, .08, .09); onda = lambda u: 2.55 + .26 * math.sin(u * 1.45 + .6); U = np.linspace(-.3, r.L + .3, 23)
    for a, b in zip(U[:-1], U[1:]):
        for v, s in ((.07, 1), (0, -1)): face(D, [r.p(a, onda(a) + v, -1.3), r.p(b, onda(b) + v, -1.3), r.p(b, onda(b) + v, 1.), r.p(a, onda(a) + v, 1.)], (0, s, 0), (*ES, .4))
        for o, s in ((1., 1), (-1.3, -1)): face(D, [r.p(a, onda(a), o), r.p(b, onda(b), o), r.p(b, onda(b) + .09, o), r.p(a, onda(a) + .09, o)], r.d3(0, 0, s), (*ES, .4))
    [caixa(B['mobil'], r, u - .04, u + .04, -.4, onda(u), o - .04, o + .04, (.16, .30, .24), .4, 'fted') for u in (.5, r.L / 2, r.L - .5) for o in (-1.1, .7)]; caixa(D, r, 1.6, 7., .42, .48, -.6, -.2, (.34, .22, .13), 0, 'fctbed'); [caixa(D, r, u, u + .06, -.2, .42, -.55, -.25, ES, .3, 'fted') for u in (1.9, 4.2, 6.6)]
def _frente_rua(m, CHAO):
    """Do lado da rua: lugares em blocos com riscos, passeio com lancil e o abrigo da paragem em cima dele, portoes, e o jardim com vedacao verde entre a rua e a via de servico."""
    import entradas, ilhas, jardins
    if not (v := _via(m)): return
    via, S, pt, tira_ = v; _portao(m, *PORTOES[0]); _portao(m, *PORTOES[1]); h = via.w / 2; rng = np.random.default_rng(31); VDE = (.03, .15, .08)
    faixa = tira_(-16, PONTA, h, h + 6.9); m.OCUPADO.append(faixa); W = [LineString([pt(s, h - .02)[0] for s in np.linspace(S(a), S(b), 20)]).buffer(.06, cap_style=2) for a, b in LUGARES]; solto = m.RALL.intersection(faixa.buffer(3)).buffer(.05).union(m.SW.intersection(faixa.buffer(3))).union(REC1); CHAO += [(q, 170, 118) for q in m.polys(faixa.difference(solto)) if q.area > .5]
    for a, b in LUGARES:       # lugares ao alto, com riscos brancos; so alguns estao ocupados
        n_ = max(1, round((S(b) - S(a)) / 2.5)); e = (S(b) - S(a)) / n_
        for k in range(n_ + 1):
            s = S(a) + k * e; p, f, n = pt(s, h); W.append(LineString([p, p + n * 4.75]).buffer(.06, cap_style=2))
            if k < n_ and rng.random() < .42: c_, f, n = pt(s + e / 2, h + 2.5); m.props.append(dict(t='carro', x=round(float(c_[0]), 2), y=round(_y(m, c_) + .05, 2), z=round(float(c_[1]), 2), r=round(math.atan2(n[0], n[1]) + rng.uniform(-.03, .03), 3), mod=int(rng.integers(4))))
    m.drape(shapely.union_all(W), 'marcas', .045); entradas.guia(m, faixa.buffer(1.5))
    def sinal(s, o, cor, tx):       # chapa quadrada num poste
        p, f, n = pt(s, o); y = _y(m, p) + .13; _haste(m, p, 2.75, r=.03); q = -f; r = Ref(p - n * .3, p + n * .3, y); r = r if r.n @ q > 0 else Ref(p + n * .3, p - n * .3, y); caixa(m.chunks[m.cid(*p)]['detalhe'], r, 0, .6, 2.15, 2.75, .03, .05, cor, .2, 'fctbed'); _placa(m, *r.p(.3, 2.45, .06), r.n, .5, .5, tx, cor)
    sinal(S(48.6), h + .5, (.03, .14, .48), 'P'); sinal(S(65.3), h + 5.3, (.03, .14, .48), 'P')
    p, f, n = pt(S(38.6), h + 2.6); _abrigo_onda(m, p, f, -n); m.OCUPADO.append(Point(p).buffer(5))
    perto = min((q for q in m.props if q['t'] == 'paragem'), key=lambda q: math.dist((q['x'], q['z']), p), default=None)
    if perto and math.dist((perto['x'], perto['z']), p) < 30: v = pt(S(45.2), h + .7)[0]; perto.update(x=round(float(v[0]), 2), y=round(_y(m, v) + .13, 2), z=round(float(v[1]), 2), r=round(math.atan2(n[0], n[1]), 3), abrigo='proprio')
    m.drape(tira_(31.5, 48., -h + .25, h - .3).intersection(m.RALL).difference(tira_(31.75, 47.75, -h + .5, h - .55)), 'detalhe', .046, attr=lambda v: (.72, .56, .06, 0))       # zona de paragem dos autocarros, a amarelo
    # jardim entre a rua e a via de servico: canteiro com lancil, relva, tufos floridos, magnolias, vedacao baixa e candeeiros de dois bracos
    rua = min((r for r in m.roads if r.name == 'Rua do Centro Social'), key=lambda r: r.g.distance(Point(X((78, -373))[0]))); lado_ = [pt(s, -h - .06)[0] for s in np.linspace(S(16), S(122), 50)]; fora_ = [np.array(rua.g.interpolate(rua.g.project(Point(p))).coords[0]) for p in lado_]
    J = Polygon([*lado_, *fora_[::-1]]).buffer(0).difference(m.RALL.intersection(faixa.buffer(30)).buffer(.12)).difference(m.SW.intersection(faixa.buffer(30)).buffer(.1)); J = [q for q in m.polys(J.buffer(-.4).buffer(.38)) if q.area > 6]; tufos = 0
    for g in J:
        ilhas._lancil(m, g); d = g.buffer(-.18, join_style=2); m.drape(d, 'relva', ilhas.ALTO - .01, attr=lambda v: (.78, 1., .62, 1.)); m.OCUPADO.append(g)
        for l in m.lines(g.buffer(-.42).exterior.intersection(rua.g.buffer(rua.w / 2 + 1.3))):       # vedacao baixa do lado da rua
            if l.length < 2: continue
            c = np.array(l.simplify(.05).segmentize(2.4).coords)
            for a, b in zip(c[:-1], c[1:]):
                if math.dist(a, b) < .3: continue
                r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; ya, yb = _y(m, a) + .15, _y(m, b) + .15; caixa(D, Ref(a, a + r.t * .05, ya), 0, .05, -.2, .62, -.025, .025, VDE, .3, 'fted'); [face(D, [r.p(0, ya + u, 0), r.p(r.L, yb + u, 0), r.p(r.L, yb + u + .035, 0), r.p(0, ya + u + .035, 0)], r.d3(0, 0, e), (*VDE, .3)) for u in (.16, .36, .56) for e in (1, -1)]
    if J:
        T = shapely.union_all(J)
        for s in np.arange(S(18), S(121), 1.7):
            a = pt(s, -h)[0]; c = T.intersection(LineString([a, np.array(rua.g.interpolate(rua.g.project(Point(a))).coords[0])]))
            if c.is_empty or c.length < 1.3: continue
            q = np.array(c.interpolate(rng.uniform(.35, .65), normalized=True).coords[0]); jardins._hortensia(m, *q, rng, [(.86, .87, .84), (.60, .62, .82), (.72, .30, .42), (.86, .87, .84)][int(rng.integers(4))]); tufos += 1
        for x in (27, 52, 77, 102):       # candeeiros de dois bracos
            p, f, n = pt(S(x), -h - .75)
            if T.buffer(-.2).contains(Point(p)):
                _haste(m, p, 7.6, (.30, .32, .33), .07); y = _y(m, p); r = Ref(p - n * 1.5, p + n * 1.5, y); D = m.chunks[m.cid(*p)]['detalhe']; caixa(D, r, 0, 3., 7.5, 7.58, -.035, .035, (.30, .32, .33), .4, 'fctb'); [caixa(D, r, u, u + .6, 7.42, 7.55, -.13, .13, (.22, .23, .24), .4, 'fctbed') for u in (-.25, 2.65)]
        m.JARDIM_ESCOLA = T
def _recreio(m):
    """Riscos do campo, tabelas, bancos corridos do lado nascente e balizas do campo de areia."""
    a, b, c, d = O((1262, 708), (1395, 778), (1300, 930), (1190, 865)); G = Polygon([a, b, c, d]).buffer(-1.4, join_style=2); BRC = lambda v: (.82, .82, .80, 0); m_ = lambda p, q: (p + q) / 2
    R = [G.exterior.buffer(.05), LineString([m_(a, d), m_(b, c)]).intersection(G).buffer(.05), Point(G.centroid).buffer(1.9).exterior.buffer(.05)]; m.drape(shapely.union_all(R), 'detalhe', .05, attr=BRC)
    for p, q in ((m_(a, b), G.centroid), (m_(d, c), G.centroid)):       # tabelas de basquete
        q = np.array(q.coords[0]); f = (q - p) / math.dist(p, q); p = p + f * 1.1; y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; tubo(D, *p, y - .2, y + 3.1, .07, (.60, .61, .62), .4, 6); t = np.array([-f[1], f[0]]); r = Ref(p - t * .9, p + t * .9, y); r = r if r.n @ f > 0 else Ref(p + t * .9, p - t * .9, y); caixa(D, r, 0, 1.8, 2.85, 3.9, .75, .8, (.86, .86, .85), .2, 'fctbed'); caixa(D, r, .85, .95, 3., 3.1, 0, .78, (.60, .61, .62), .3, 'ctb'); caixa(D, r, .67, 1.13, 3.02, 3.06, .82, 1.27, (.70, .20, .06), .3, 'fctbed')
    f = (c - b) / math.dist(b, c); n = np.array([-f[1], f[0]]); n = n if n @ (b - a) > 0 else -n
    for u in np.arange(3, math.dist(b, c) - 5, 6.): p = b + f * u + n * 1.6; r = Ref(p, p + f * 4.5, _y(m, p + f * 2.2)); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, 4.5, .38, .48, -.22, .22, (.62, .61, .58), .1, 'fctbed'); [caixa(D, r, x, x + .3, -.2, .38, -.18, .18, (.56, .55, .52), .1, 'fted') for x in (.3, 2.1, 3.9)]
    for p, q in ((O((800, 570))[0], O((870, 610))[0]),):       # areia: postes e rede de voleibol
        r = Ref(p, q, max(_y(m, p), _y(m, q))); D = m.chunks[m.cid(*p)]['detalhe']; [tubo(D, *z, r.y - .2, r.y + 2.45, .05, (.60, .61, .62), .4, 6) for z in (p, q)]; [caixa(D, r, 0, r.L, v, v + .03, -.01, .01, (.80, .80, .78), .1, 'ft') for v in np.arange(1.5, 2.45, .18)]; [caixa(D, r, u, u + .02, 1.5, 2.42, -.01, .01, (.80, .80, .78), .1, 'ft') for u in np.arange(.2, r.L, .4)]
    # EB: faixa de azulejos as cores no muro da alameda, por tras das ondas
    rng = np.random.default_rng(8); K = ((.60, .12, .08), (.78, .52, .08), (.12, .36, .16), (.10, .26, .50), (.80, .78, .70), (.52, .26, .44))
    for l in m.lines(LineString(VED_B[2]).difference(ruas.alarga(m, .3))):
        for p, q in zip(*(lambda c: (c[:-1], c[1:]))(np.array(l.segmentize(.55).coords))): r = lado(p, q, _y(m, (p + q) / 2), np.array([1., .1])); D = m.chunks[m.cid(*p)]['detalhe']; [caixa(D, r, 0, r.L, v, v + .27, .14, .155, K[int(rng.integers(6))], .3, 'f') for v in (.15, .43, .71)]
def relvados(m): return [Polygon(O((1398, 780), (1450, 800), (1490, 900), (1375, 890), (1335, 900))), *m.polys(_encosta(m))] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    v = [(*p, 2, s) for p, s in zip(O((1090, 590), (1062, 578), (1130, 612), (1160, 628), (1420, 830), (1450, 860), (1410, 870), (905, 520), (930, 620), (890, 690), (1150, 1130), (1190, 1210), (1270, 1290)), (.5, .5, .55, .5, .6, .6, .6, .5, .5, .5, .5, .45, .45))] + [(*p, 4, .85) for p in O((905, 474), (925, 484), (945, 495), (1040, 545), (1058, 553), (1076, 563), (1108, 581), (1124, 590), (1185, 624), (1204, 634), (1224, 645), (1246, 657))] + [(*p, 2, .4) for p in X((-74, -353), (-80, -357), (-104, -375))]; 
    if w := _via(m):       # magnolias do jardim da frente
        via, S, pt, tira = w; rua = min((r for r in m.roads if r.name == 'Rua do Centro Social'), key=lambda r: r.g.distance(Point(X((78, -373))[0])))
        for x in (35, 58, 70, 84, 95, 109): a = pt(S(x), -via.w / 2)[0]; b = np.array(rua.g.interpolate(rua.g.project(Point(a))).coords[0]); k = math.dist(a, b) - rua.w / 2; k > 1.7 and v.append((*(a + (b - a) / math.dist(a, b) * k / 2), 2, .5))
    return [q for q in v if not ruas.alarga(m, .8).contains(Point(q[:2]))]
