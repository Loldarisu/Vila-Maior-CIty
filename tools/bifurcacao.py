"""Casa da bifurcacao da Rua da Boavista (Rua do Padrao 29, Vila Maior), no bico com a Rua de Cimo de Aldeia. Pedida pelo dono do projeto a 31/12/2026, com os muros em primeiro lugar. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: linha do muro e do passeio, contorno do telhado, patio e jardim. Visto no Street View, so como referencia: muro branco com capa cinzenta, em degraus pela ladeira e redondo na ponta, com chapa ondulada verde por cima e bicos de lanca,
portao verde entre pilares de granito, frente em lousa com arco, telhado escuro e chamine de pedra. Estimado: alturas, vaos do lado do jardim e o portao dos carros."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
import ruas
from ruas import Ref, caixa, face, tubo
from referencias import X, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO
from canedo import _jan

O = lambda *p: X(*[(-1540 + x * .0636364, 345 + z * .0636364) for x, z in p])       # pontos lidos na ortofoto
LOTE = Polygon(O((430, 135), (480, 178), (610, 282), (690, 342), (790, 440), (868, 490), (888, 512), (876, 548), (840, 577), (780, 606), (700, 632), (490, 664), (340, 712), (130, 778), (30, 806), (0, 640), (0, 500), (200, 356), (270, 300)))
CORPO = Polygon(O((398, 331), (605, 475), (480, 655), (289, 446))); ALA = Polygon(O((345, 312), (398, 345), (300, 452), (246, 396))); ALPENDRE = Polygon(O((452, 372), (520, 419), (490, 462), (422, 415)))
PATIO = Polygon(O((452, 196), (520, 200), (692, 345), (600, 470), (520, 415), (400, 330), (468, 262))); GAR_P = Polygon(O((430, 140), (480, 185), (452, 262), (400, 330), (345, 310), (300, 300)))
PORTAO, PORTAO_C = O((612, 283), (640, 306)), O((436, 143), (492, 190)); PONTA = O((880, 515))[0]; CIMO = LineString(O((880, 520), (840, 577), (780, 606), (700, 632), (490, 664), (340, 712), (130, 778), (30, 806)))
NOMES = ('bif_casa', 'bif_ala'); VDC, CAPA, GRAN, LOUSA, TELHA = (.05, .16, .10), (.50, .50, .48), (.50, .49, .46), (.17, .175, .19), (.12, .12, .125)

def feito(m): return dentro(m, LOTE.buffer(5))
def estradas(m, roads): GEO.clear()
GEO = {}
def _muro(m):
    """Linha do muro: a real, afastada do alcatrao do mapa o que falta para caber o passeio, e redonda na ponta."""
    if GEO.get('de') is not m.RALL:
        r = m.RALL.intersection(LOTE.buffer(15)); c = CIMO.buffer(3.2); g = LOTE.difference(r.buffer(.45)).difference(r.buffer(1.75).difference(c)); g = max(m.polys(g.buffer(-2.6).buffer(2.6)), key=lambda q: q.area); GEO.update(de=m.RALL, g=g)
    return GEO['g']
def pavimento(m): pass
def passeios(m):
    if not feito(m): return Polygon()
    g = _muro(m); r = m.RALL.intersection(LOTE.buffer(15)); f = r.buffer(3.4).difference(LOTE.buffer(-4).difference(LineString(O((430, 135), (900, 500))).buffer(6))).difference(g.buffer(.1)); z = Polygon(O((410, 100), (900, 440), (960, 520), (880, 640), (790, 640), (820, 560), (600, 330), (420, 170))); return f.intersection(z)       # calcada do Padrao, a dobrar a ponta
def rebaixos(m):
    if not feito(m): return []
    o = []
    for a, b in (PORTAO_C,): t = (b - a) / math.dist(a, b); n = np.array([t[1], -t[0]]); o.append(Polygon([a - n * .6, b - n * .6, b + n * 4, a + n * 4]))
    return [q.difference(_muro0(m)) for q in o]
def _muro0(m): return LOTE.buffer(-.1)       # chamado antes de m.RALL existir
def limpo(): return LOTE.buffer(1.2)
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, shapely.union_all([CORPO, ALA]), ((CORPO, 'bif_casa', (60, 60, 62)), (ALA, 'bif_ala', (66, 66, 68))))
def relevo(m):
    """A casa e o patio ficam num patamar; o jardim desce ate aos muros."""
    if not feito(m): return
    c = shapely.union_all([CORPO, ALA, PATIO]); i = shapely.contains_xy(c.buffer(6), m.X, m.Z); P = shapely.points(m.X[i], m.Z[i]); n = float(np.median(m.bil(m.H, *np.array(c.convex_hull.exterior.coords).T))); w = np.clip(1 - shapely.distance(c, P) / 5, 0, 1) * np.clip((shapely.distance(m.RALL.intersection(c.buffer(30)), P) - 2.2) / 3, 0, 1); m.H[i] += (n - m.H[i]) * w * .85
def casa(m, g, qual):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; D = B['detalhe']; q = CORPO if qual == 'bif_casa' else ALA; k = _anel(q); y = max(_y(m, p) for p in _anel(CORPO)) + .12; e = y + (3.1 if qual == 'bif_casa' else 2.75); lo = min(_y(m, p) for p in k) - 1; BR = (.92, .92, .90); mr = shapely.geometry.polygon.orient(q.minimum_rotated_rectangle, -1)
    m.wall_ring(B, 'muro_reboco', k, lo, e, BR, .1, y); m.gable(B, mr, mr, e, .34, .55, np.array(TELHA), .5, BR, y, 'muro_reboco', .1); R = [Ref(k[i], k[(i + 1) % len(k)], y) for i in range(len(k))]; ce = np.array(CORPO.centroid.coords[0]); fr = O((560, 380))[0] - ce
    for r in R:
        caixa(D, r, 0, r.L, 0, .45, 0, .05, LOUSA, 0, 'fc')
        if r.n @ (fr / np.hypot(*fr)) > .8 and qual == 'bif_casa':       # frente: metade em lousa, com o arco da entrada, e janelas com moldura
            esq = r.t @ np.array([.8, .55]) > 0; u = (lambda a, w: a) if esq else (lambda a, w: r.L - a - w); caixa(D, r, u(.4, 7.2), u(.4, 7.2) + 7.2, 0, 3.05, 0, .09, LOUSA, 0, 'fced'); [caixa(D, r, u(.4, 7.2), u(.4, 7.2) + 7.2, v, v + .018, .09, .095, (.10, .105, .115), 0, 'f') for v in np.arange(.3, 3., .28)]
            m.locais.arco(D, r, u(1.1, 3.6), u(1.1, 3.6) + 3.6, 2.0, 2.75, (.44, .43, .40), .1, .5); caixa(D, r, u(1.3, 3.2), u(1.3, 3.2) + 3.2, 0, 2.3, .09, .10, (.05, .05, .055), .3, 'f'); caixa(D, r, u(2.2, 1.3), u(2.2, 1.3) + 1.3, 0, 2.15, .10, .13, (.22, .12, .07), .2, 'fced'); _jan(D, r, u(5.2, 1.6), 1., 1.6, 1.25); [_jan(D, r, u(a, 1.7), .95, 1.7, 1.3) for a in (9., 12.6) if a + 1.7 < r.L]
        elif r.L > 5: [_jan(D, r, a, .95, 1.6, 1.25, estore=(.0, .5)[i % 2]) for i, a in enumerate(np.arange(1.4, r.L - 2.4, 4.2))]
    if qual == 'bif_casa':       # chamine de pedra e corpo saliente com telhado proprio
        p = O((478, 418))[0]; t = (k[1] - k[0]) / math.dist(k[0], k[1]); r = Ref(p - t * .7, p + t * .7, e); caixa(B['muro_reboco'], r, 0, 1.4, 0, 3.5, -.45, .45, (.44, .42, .38), 0, 'fcted'); caixa(D, r, -.12, 1.52, 3.5, 3.65, -.57, .57, CAPA, 0, 'fctbed')
        a = shapely.geometry.polygon.orient(ALPENDRE, -1); m.gable(B, a, a, e + .5, .42, .3, np.array(TELHA), .5, BR, y, 'muro_reboco', .1); m.wall_ring(B, 'muro_reboco', _anel(a), e - .2, e + .5, BR, .1, y)
def _chapa(m, a, b, y, h):
    """Chapa ondulada verde, vista dos dois lados, com uma fila de bicos de lanca."""
    r = Ref(a, b, y); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; n = max(2, round(r.L / .15)); U = np.linspace(0, r.L, n + 1); o = lambda i: .028 if i % 2 else -.028
    for i in range(n):
        for s in (1, -1): v = r.d3(0, 0, s) + r.d3((o(i) - o(i + 1)) * 6 * s, 0, 0); face(D, [r.p(U[i], 0, o(i)), r.p(U[i + 1], 0, o(i + 1)), r.p(U[i + 1], h, o(i + 1)), r.p(U[i], h, o(i))], v, (*(c * (1.12 if i % 2 else .88) for c in VDC), .3))
    for v in (.1, h - .06): caixa(D, r, 0, r.L, v, v + .05, -.045, .045, VDC, .3, 'fctb')
    for u in np.arange(.15, r.L, .3):
        for s in (1, -1): face(D, [r.p(u - .035, h, 0), r.p(u + .035, h, 0), r.p(u, h + .16, 0), r.p(u, h + .16, 0)], r.d3(0, 0, s), (*VDC, .3))
def _pilar(m, p, t, h=2.15): r = Ref(p - t * .24, p + t * .24, _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, .48, -.6, h, -.24, .24, GRAN, 1, 'fted'); caixa(m.chunks[m.cid(*p)]['detalhe'], r, -.06, .54, h, h + .1, -.3, .3, CAPA, 0, 'fctbed')
def _folhas(m, a, b, h=1.9):
    r = Ref(a, b, max(_y(m, a), _y(m, b)) + .06); D = m.chunks[m.cid(*a)]['mobil']
    for u0, u1 in ((.28, r.L / 2 - .03), (r.L / 2 + .03, r.L - .28)): caixa(D, r, u0, u1, .05, h * .55, -.02, .02, VDC, .3, 'ftcb'); [caixa(D, r, u0, u1, v, v + .06, -.03, .03, VDC, .3, 'ftcb') for v in (.05, h * .55, h - .06)]; [caixa(D, r, u, u + .03, h * .55, h + .08, -.015, .015, VDC, .3, 'fted') for u in np.arange(u0, u1, .14)]
def exteriores(m, CHAO):
    if not feito(m): return
    import entradas
    g = _muro(m); m.OCUPADO.append(g); casas = m.BU.intersection(LOTE.buffer(3)); CHAO += [(q, k, c) for z, k, c in ((PATIO, 255, 215), (GAR_P, 170, 130)) for q in m.polys(z.intersection(g).difference(casas)) if q.area > .5]
    anel = np.array(shapely.geometry.polygon.orient(g, 1).exterior.coords)[:-1]; i0 = int(np.argmin(np.hypot(*(anel - O((430, 135))[0]).T))); l = LineString(np.r_[anel[i0:], anel[:i0 + 1]]); f = O((30, 806))[0]
    if l.project(Point(PONTA)) > l.project(Point(f)): l = l.reverse()
    fim = l.project(Point(f)); s_ = lambda p: l.project(Point(p)); vaos = sorted(sorted((s_(a), s_(b))) for a, b in (PORTAO, PORTAO_C)); pt = lambda s: np.array(l.interpolate(s).coords[0])
    vaos[0][0] = max(vaos[0][0], .3); cor = (.90, .90, .88); s = 0.; cortes = [0.]
    # troços direitos de 3 m, cada um no seu nivel; na curva sao curtos para a ponta ficar redonda
    while s < fim - .4:
        v = next((v for v in vaos if v[0] - .05 <= s < v[1] - .05), None)
        if v: s = v[1]; cortes.append(s); continue
        curva = abs(s - s_(PONTA)) < 9; prox = min([v[0] for v in vaos if v[0] > s + .05] + [fim]); s = min(s + (.75 if curva else 3.), prox); s = prox if prox - s < .5 else s; cortes.append(s)
    topo = None
    for a, b in zip(cortes[:-1], cortes[1:]):
        if any(abs(a - v[0]) < .06 for v in vaos): topo = None; continue
        p, q = pt(a), pt(b); h = max(_y(m, p), _y(m, q)) + 1.12
        if topo is None or abs(h - topo) > .17: topo = h       # degraus de um palmo: o muro so muda de nivel quando o terreno ja desceu
        murete(m, p, q, min(_y(m, p), _y(m, q)) - .8, topo, topo, cor, .22); r = Ref(p, q, topo); D = m.chunks[m.cid(*p)]['detalhe']; caixa(D, r, -.02, r.L + .02, 0, .05, -.15, .15, CAPA, 0, 'fctbed'); _chapa(m, p, q, topo + .05, .9)
    for v in vaos: a, b = pt(v[0]), pt(v[1]); t = (b - a) / math.dist(a, b); _pilar(m, a, t); _pilar(m, b, t); _folhas(m, a, b)
    # vedacao para os vizinhos, sem se ver da rua
    c = np.array(shapely.ops.substring(l, fim, l.length).segmentize(4.).coords); Y = m.muros.rua(m, c); [murete(m, p, q, min(_y(m, p), _y(m, q)) - .8, Y(p) + 1.5, Y(q) + 1.5, (.74, .73, .70)) for p, q in zip(c[:-1], c[1:]) if math.dist(p, q) > .3]
    entradas.guia(m, LineString(O((430, 100), (900, 480), (880, 600))).buffer(4.5))
    # linha de STOP da Rua de Cimo de Aldeia e piscina
    r = min((r for r in m.roads if r.name.startswith('Rua de Cimo')), key=lambda r: r.g.distance(Point(PONTA)), default=None)
    if r is not None and r.surf == 1: k = r.g.project(Point(O((850, 600))[0])); d = 1 if r.g.interpolate(min(k + 5, r.L)).distance(Point(PONTA)) < r.g.interpolate(max(k - 5, 0)).distance(Point(PONTA)) else -1; m.strip(r, max(k - .2, 0), min(k + .2, r.L), r.w / 4 * d, r.w / 2 - .4)
    P = Polygon(O((120, 520), (165, 512), (200, 540), (195, 590), (150, 640), (110, 668), (65, 650), (55, 610), (85, 570))).buffer(1).buffer(-1); m.drape(P.buffer(.45).difference(P), 'detalhe', .09, attr=lambda v: (.80, .80, .78, 0)); m.drape(P, 'detalhe', .07, attr=lambda v: (.10, .42, .52, .8))
def relvados(m): return m.polys(_muro(m).buffer(-.2).difference(shapely.union_all([CORPO, ALA, PATIO, GAR_P]))) if feito(m) else []
def arvores(m):
    if not feito(m): return []
    return [(*p, k, s) for p, k, s in zip(O((640, 440), (700, 500), (760, 540), (640, 575), (820, 520), (275, 575), (560, 620), (700, 420), (470, 280), (515, 232), (100, 720), (330, 660)), (2, 2, 2, 2, 4, 2, 3, 3, 3, 3, 3, 3), (.55, .5, .45, .5, .8, .5, .5, .5, .4, .35, .5, .5))]
