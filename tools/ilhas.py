"""Rotundas, ilhas, separadores e semaforos, para build_map.py.
Real: que sitios tem ilha, de que tipo e a posicao das arvores (vistos um a um nas Ortofotos 2021 da DGT); semaforos do OpenStreetMap (Overture).
Estimado: o contorno exato (segue os eixos e larguras das ruas do mapa), o recorte dos canteiros, o poste dos sinais e os tempos dos semaforos."""
import math, os
import numpy as np, shapely, shapely.ops
from shapely.geometry import Point, Polygon, LineString
import natureza, bar75
from ruas import tubo, face, INOX

ALTO = .17                     # topo do lancil acima do relevo: 14 cm acima do alcatrao
FORA = ('motorway', 'track', 'pedestrian', 'service', 'unknown')
CENTRO = np.array([-1536., 0.])      # as posicoes de SITIOS foram lidas com o centro do mapa em Gião; passam para qualquer centro por locais_centro_m
# x, z (um ponto dentro do poligono das ruas), tipo, topo e opcoes. Tipos: rotunda, ilha, pintada.
# livre: so o lancil, porque o meio e feito noutro ficheiro (rotunda do barco). rec: metros entre a faixa e o lancil. riscas: zona zebrada a volta. raio: circulo com esse raio em vez do contorno das ruas.
SITIOS = [
    (-1460, -140, 'rotunda', 'relva', dict(rec=.3)), (-1529, 218, 'rotunda', 'relva', dict(rec=.3)), (-779, -395, 'rotunda', 'relva', dict(rec=1.)),
    (-569, -595, 'rotunda', 'relva', dict(rec=2.5, trevo='calcada')), (127, -100, 'rotunda', 'calcada', dict(rec=1.5, trevo='relva')), (308, -153, 'rotunda', 'relva', dict(rec=2., livre=True)),
    (-549, 2072, 'rotunda', 'relva', dict(rec=2.)), (-2871, -2615, 'rotunda', 'relva', dict(rec=2.5)), (932, -2180, 'rotunda', 'relva', dict(rec=2., nova=True)), (2413, -1824, 'rotunda', 'relva', dict(rec=2., nova=True)),
    (-1570, 1389, 'rotunda', 'calcada', dict(raio=3.)), (-1267, 1415, 'rotunda', 'calcada', dict(raio=5.)),
    # Vila Maior
    (-1540, -179, 'ilha', 'relva', dict(rec=1.)), (-1383, 220, 'ilha', 'relva', dict(rec=.08)), (-1907, -17, 'ilha', 'relva', dict(rec=.8)), (-1952, -329, 'ilha', 'calcada', dict(rec=.3)),
    (-1729, 83, 'pintada', None, dict(poly=((-1734.6, 85.6), (-1730.6, 82.6), (-1724.6, 80.9), (-1728.4, 84.6), (-1732.1, 86.3)))),
    (-1007, 864, 'ilha', 'relva', dict(rec=.4)),
    # cruzamento de Fagilde e Canedo
    *bar75.SITIOS,
    (-581, -564, 'pintada', None, {}), (-542, -592, 'ilha', 'calcada', dict(rec=.8, riscas=True)), (-557, -622, 'ilha', 'calcada', dict(rec=.9, riscas=True)),
    (-361, -676, 'ilha', 'calcada', dict(rec=.8, riscas=True)), (-349, -668, 'ilha', 'calcada', dict(rec=.8, riscas=True)),
    (-170, 317, 'ilha', 'relva', dict(rec=.4)), (-167, 323, 'ilha', 'calcada', dict(rec=.08)), (-56, 290, 'pintada', None, {}), (-22, 279, 'pintada', None, {}), (22, 275, 'ilha', 'calcada', dict(rec=1.4, riscas=True)),
    (101, -101, 'ilha', 'relva', dict(rec=1.1, riscas=True)), (90, 236, 'ilha', 'relva', dict(rec=.4)), (123, -69, 'ilha', 'relva', dict(rec=1., riscas=True)), (117, 230, 'ilha', 'relva', dict(rec=.6, riscas=True)),
    (145, 154, 'ilha', 'relva', dict(rec=.4)), (150, -222, 'ilha', 'relva', dict(rec=.4)), (204, -120, 'ilha', 'relva', dict(rec=.5)), (219, 171, 'ilha', 'relva', dict(rec=.08)), (236, 107, 'ilha', 'calcada', dict(rec=.3)), (-55, 240, 'ilha', 'relva', dict(rec=.8)),
    (310, -104, 'ilha', 'calcada', dict(rec=.6, riscas=True)), (308, -189, 'ilha', 'calcada', dict(rec=.6, riscas=True)), (310, -214, 'ilha', 'calcada', dict(rec=.3)), (315, -222, 'pintada', None, {}), (340, -179, 'pintada', None, {}), (413, 201, 'pintada', None, {}),
    # Gião, Lobão, Sandim, Inha e variante
    (-460, 1438, 'ilha', 'relva', dict(rec=.08)), (-397, 1414, 'ilha', 'relva', dict(rec=.08)), (-531, 2054, 'ilha', 'calcada', dict(rec=.9, riscas=True)), (-576, 2080, 'ilha', 'calcada', dict(rec=1., riscas=True)), (-1622, 2666, 'ilha', 'relva', dict(rec=.4)),
    (-3547, 1520, 'ilha', 'relva', dict(rec=2.2)), (846, -1134, 'ilha', 'calcada', dict(rec=.4)), (1245, -492, 'pintada', None, dict(cheia=False)),
    (233, -2325, 'ilha', 'calcada', dict(rec=.4)), (220, -2337, 'ilha', 'calcada', dict(rec=.9, riscas=True)), (214, -2360, 'ilha', 'calcada', dict(rec=.9, riscas=True)), (229, -2366, 'ilha', 'calcada', dict(rec=.9, riscas=True)), (217, -2371, 'ilha', 'calcada', dict(rec=.4)), (234, -2343, 'pintada', None, {}),
    (-2845, -2633, 'ilha', 'relva', dict(rec=.6, riscas=True)), (-2899, -2630, 'pintada', None, {}), (-2526, 2934, 'ilha', 'relva', dict(rec=.8)),
    *[(x, z, 'ilha', 'calcada', dict(rec=.8, riscas=True)) for x, z in ((915, -2159), (912, -2197), (950, -2160), (947, -2204), (2403, -1802), (2390, -1838), (2433, -1807))],
    (1754, -368, 'ilha', 'relva', dict(rec=.08)), (726, -2565, 'ilha', 'relva', dict(rec=1.)), (-1425, 3520, 'ilha', 'relva', dict(rec=1.7, riscas=True)), (-1316, 3525, 'ilha', 'relva', dict(rec=.6)),
    (1323, -2333, 'pintada', None, dict(cheia=False)), (1318, -2359, 'pintada', None, dict(cheia=False)), (1331, -2344, 'pintada', None, dict(cheia=False)),
    (2552, 1696, 'ilha', 'relva', dict(rec=2.2)), (1878, 3000, 'ilha', 'calcada', dict(rec=.8)), (2878, -1164, 'ilha', 'calcada', dict(rec=.4, riscas=True))]
AZUL, BRANCO = (.02, .17, .52), (.96, .96, .95)
PLANO = []      # preenchido por planear(): dict(q, mi, nucleo, zona, furo, tipo, topo, op, vz)

class Ilha:
    def __init__(s, **k): s.__dict__.update(k)
def ativo(m): return bool(m.CFG.get('ilhas'))
def partes(g, minimo=0.): return [q for q in ([g] if g.geom_type == 'Polygon' else [q for h in getattr(g, 'geoms', []) for q in partes(h)]) if q.area > minimo]
def _une(l): return shapely.union_all(l) if len(l) else Polygon()
def _raio(g): return shapely.maximum_inscribed_circle(g, .1).length if not g.is_empty else 0.

# ---------------------------------------------------------------- por onde passam os carros
def _faixa(xz, w, sentido_unico):
    """Mesma faixa que transito.gd: um quarto da largura para a direita, ou o eixo nas ruas estreitas de sentido unico."""
    d = 0. if sentido_unico and w < 9 else w * .25; t = np.gradient(xz, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; return xz + np.c_[-t[:, 1], t[:, 0]] * d
def _alisa(p):
    """Mesmo percurso que CarroIA.medir: pontos de 4 em 4 metros, alisados duas vezes."""
    l = LineString(p); n = int(l.length // 4) + 1; q = np.array([l.interpolate(min(i * 4., l.length)).coords[0] for i in range(n)] + [l.coords[-1]])
    for _ in range(2): q[1:-1] = (q[:-2] + q[2:]) / 4 + q[1:-1] / 2
    return q
def corredores(roads, zona):
    """Area varrida pelos carros do transito a volta de uma ilha: todas as combinacoes de entrada e saida em cada cruzamento."""
    R = [r for r in roads if r.cls not in FORA and r.surf != 3 and r.g.distance(zona) < 14]; perna = []; out = []
    for r in R:
        n = len(r.xz); nos = sorted({0, n - 1} | {int(np.argmin(np.abs(r.t - f * r.L))) for f in r.fix})
        for a, b in zip(nos[:-1], nos[1:]):
            for i, j in ((a, b), (b, a)):
                if r.oneway and i > j: continue
                p = r.xz[i:j + 1] if i < j else r.xz[j:i + 1][::-1]
                if len(p) > 1: perna.append((tuple(np.round(p[0], 1)), tuple(np.round(p[-1], 1)), p, _faixa(p, r.w, r.oneway)))
    for a0, a1, pa, fa in perna:
        for b0, b1, pb, fb in perna:
            if a1 != b0 or b1 == a0: continue
            for x, y in ((fa, fb), (pa, pb)):
                u = x[-1] - x[-2]; u = u / (np.hypot(*u) + 1e-9); k = 0
                while k < len(y) - 1 and (y[k] - x[-1]) @ u < -.4 and math.dist(y[k], x[-1]) < 5: k += 1
                p = [x[0]]
                for q in [*x[1:], *y[k:]]:
                    if math.dist(p[-1], q) > .6: p.append(q)
                if len(p) > 2: out.append(LineString(_alisa(np.array(p))))
    return _une([l.buffer(1.5, quad_segs=3) for l in out if l.distance(zona) < 2])

# ---------------------------------------------------------------- contorno
def _redondo(g, tipo):
    """Pontas arredondadas, como as dos lancis verdadeiros. Nas rotundas alisa tambem os cantos do eixo da rua."""
    if tipo == 'rotunda':
        c = np.array(g.exterior.simplify(.05).coords)[:-1]
        for _ in range(3): d = np.roll(c, -1, 0); c = np.stack([c * .75 + d * .25, c * .25 + d * .75], 1).reshape(-1, 2)
        return Polygon(c).simplify(.02)
    r = min(.3, _raio(g) * .6); return g.buffer(-r).buffer(r, quad_segs=4).simplify(.03)
def planear(m, roads):
    """Contorno de cada ilha: o que sobra entre as ruas, menos a folga, os caminhos que a atravessam e as trajetorias do transito."""
    dx = np.array(m.CFG.get('locais_centro_m', [0, 0]), float) - CENTRO; PLANO.clear(); perdidos = []
    R = [r for r in roads if r.cls not in FORA]; g = [shapely.set_precision(r.g, .1) for r in R]; Q = list(shapely.get_parts(shapely.polygonize(list(shapely.get_parts(shapely.union_all(g)))))); tq = shapely.STRtree(Q); tr = shapely.STRtree([r.g for r in roads])
    for x, z, tipo, topo, op in SITIOS:
        p = Point(x + dx[0], z + dx[1]); i = tq.query(p, predicate='intersects')
        if not m.AREA.contains(p): continue
        if 'poly' in op: q = Polygon(np.array(op['poly']) + dx)
        elif len(i): q = min((Q[k] for k in i), key=lambda a: a.area)
        else: perdidos.append((x, z)); continue
        perto = [roads[k] for k in tr.query(q.buffer(12), predicate='intersects')]; vz = [r for r in perto if r.cls not in FORA and r.g.intersection(q.exterior.buffer(.3)).length > 2]
        solo = [r for r in perto if r.cls not in ('track', 'pedestrian') and not r.br.any() and not r.tn.any()]
        mi = q if 'poly' in op else q.difference(_une([r.g.buffer(r.w / 2, quad_segs=5) for r in solo])); nucleo = Polygon()
        if tipo != 'pintada':
            nucleo = q.centroid.buffer(op['raio'], quad_segs=10) if 'raio' in op else Polygon(np.array(op['lancil']) + dx) if 'lancil' in op else mi.buffer(-op['rec'])
            if tipo == 'ilha': nucleo = nucleo.difference(corredores(roads, q))
            nucleo = _une([b for a in partes(nucleo, 1.2) for b in partes(_redondo(a, tipo), 1.2) if _raio(b) > .22])
        s = max((1, 2), key=lambda k: sum(r.L for r in vz if r.surf == k)) if vz else 1
        PLANO.append(Ilha(q=q, mi=mi, nucleo=nucleo, tipo=tipo, topo=topo, op=op, vz=vz, surf=s, furo=_une([a.buffer(-.1) for a in partes(nucleo) if _raio(a) > 4]), centro=np.array(q.centroid.coords[0])))
    if perdidos: m.log('ilhas sem poligono de ruas:', perdidos)
def pavimento(m, roads):
    """Fecha o piso a volta das ilhas; as grandes ficam com terra e relva verdadeiras la dentro."""
    planear(m, roads)
    for i in PLANO:
        if 'poly' not in i.op: m.RU[i.surf] = m.RU[i.surf].union(i.mi.buffer(.3)); m.SEPAR = m.SEPAR.union(i.mi)
    furos = _une([i.furo for i in PLANO]); m.RU[1] = m.RU[1].difference(furos); m.RU[2] = m.RU[2].difference(furos); m.RU[3] = m.RU[3].difference(furos)
def relevo(m):
    """As rotundas grandes tem o meio um pouco mais alto do que a estrada."""
    for i in PLANO:
        if i.tipo != 'rotunda' or i.furo.is_empty or i.op.get('livre'): continue
        a, b, c, d = i.furo.bounds; k = (slice(int((b + m.HALF) // m.G), int((d + m.HALF) // m.G) + 2), slice(int((a + m.HALF) // m.G), int((c + m.HALF) // m.G) + 2)); X, Z = m.X[k], m.Z[k]
        e = np.where(shapely.contains_xy(i.furo, X, Z), shapely.distance(i.furo.boundary, shapely.points(X, Z)), 0); R = max(_raio(i.furo), 5.); u = np.clip((e - 2.4) / (R * .6), 0, 1); m.H[k] += min(.9, R * .05) * u * u * (3 - 2 * u)
def limpo(): return _une([i.nucleo.buffer(.6) if i.furo.is_empty else i.mi for i in PLANO])

# ---------------------------------------------------------------- pecas
def _lancil(m, g):
    """Lancil a volta: face de fora, face de dentro e topo com 18 cm."""
    dentro = g.buffer(-.18, join_style=2); m.drape(g.difference(dentro), 'lancil', ALTO)
    for p, sg in [(p, 1) for p in partes(g)] + [(p, -1) for p in partes(dentro)]:
        for anel in (p.exterior, *p.interiors):
            c = np.array(LineString(anel).segmentize(2.).coords); y = m.bil(m.H, c[:, 0], c[:, 1])
            for a, b, ya, yb in zip(c[:-1], c[1:], y[:-1], y[1:]):
                L = math.dist(a, b)
                if L < .02: continue
                n = np.array([b[1] - a[1], a[0] - b[0]]) / L; n = -n if p.contains(Point((a + b) / 2 + n * .05)) else n
                face(m.chunks[m.cid(*((a + b) / 2))]['lancil'], ((a[0], ya - .15, a[1]), (b[0], yb - .15, b[1]), (b[0], yb + ALTO, b[1]), (a[0], ya + ALTO, a[1])), (n[0] * sg, 0, n[1] * sg), (1, 1, 1, 1), ((0, 0), (L, 0), (L, .32), (0, .32)))
def _calcada(v): return np.c_[np.full(len(v), .16), np.zeros((len(v), 2)), np.ones(len(v))]
def _topo(m, g, topo, dy):
    if topo == 'calcada': m.drape(g, 'passeio', dy, attr=_calcada)
    elif topo == 'saibro': m.drape(g, 'terra', dy)
    else: m.drape(g, 'relva', dy, attr=lambda v: (.78, 1., .62, 1.))
def _riscas(m, zona, nucleo, eixo, cheia):
    """Zona zebrada: contorno e riscas a 45 graus, so sobre o pavimento e longe das passadeiras."""
    pas = _une([LineString([m.at(r, max(s - 2.3, 0)), m.at(r, min(s + 2.3, r.L))]).buffer(r.w / 2 + .4, cap_style=2) for r, s in m.PASSAGENS if r.g.distance(zona) < 4])
    zona = _une(partes(zona.difference(pas).buffer(-.12).buffer(.12), 1.)); dentro = zona.buffer(-.13); m.drape(zona.difference(dentro).difference(nucleo.buffer(.42)), 'marcas', .045)      # sem risco encostado ao lancil
    dentro = _une(partes(dentro.buffer(-.3).buffer(.3), 1.))      # onde a zona e estreita ficam so os contornos
    if not cheia or dentro.is_empty: return
    a, b, c, d = zona.bounds; o = np.array([(a + c) / 2, (b + d) / 2]); R = math.hypot(c - a, d - b) / 2 + 1; t = np.array([math.cos(eixo + math.pi / 4), math.sin(eixo + math.pi / 4)]); n = np.array([-t[1], t[0]])
    m.drape(_une([LineString([o + n * k - t * R, o + n * k + t * R]).buffer(.24, cap_style=2) for k in np.arange(-R, R, 1.35)]).intersection(dentro), 'marcas', .045)
def sinal(m, x, z, ang, seta, y0=.0, alto=1.35):
    """Sinal redondo azul com seta, virado para (sin ang, cos ang). seta: angulo da ponta em graus (0 = direita de quem le, -45 = direita e para baixo)."""
    y = float(m.bil(m.H, x, z)) + y0; B = m.chunks[m.cid(x, z)]['detalhe']; n = np.array([math.sin(ang), 0, math.cos(ang)]); t = np.array([n[2], 0, -n[0]]); r = .32; c = np.array([x, y + alto + r, z]) + n * .045; tubo(B, x, z, y - .3, y + alto + 2 * r, .03, INOX, .6, 6)
    def poli(pts, o, cor, v=1):
        p = np.array([c + t * a + np.array([0, b, 0]) + n * o for a, b in pts]); ix = np.array([[0, i, i + 1] for i in range(1, len(pts) - 1)]); f = np.cross(p[2] - p[0], p[1] - p[0]) @ n * v > 0
        B.add(p, n * v, 0, 0, (*cor, .2), (ix if f else ix[:, ::-1]).ravel())
    disco = lambda q: [(q * math.cos(a), q * math.sin(a)) for a in np.arange(24) * math.pi / 12]; e = math.radians(seta); u, w = np.array([math.cos(e), math.sin(e)]), np.array([-math.sin(e), math.cos(e)])
    poli(disco(r), 0, BRANCO); poli(disco(r), -.006, (.42, .43, .44), -1); poli(disco(r - .025), .004, AZUL)
    poli([u * a + w * b for a, b in ((-.21, -.038), (.06, -.038), (.06, .038), (-.21, .038))], .008, BRANCO); poli([u * a + w * b for a, b in ((.04, -.125), (.225, 0), (.04, .125))], .008, BRANCO)
def _sinais_rotunda(m, i, roads):
    """Seta para a direita na placa central, em frente a cada entrada."""
    anel = i.q.exterior; feitos = []
    for r in roads:
        if r.cls in FORA or r in i.vz or r.g.distance(anel) > .4: continue
        for k, livre in ((0, not r.oneway), (-1, True)):
            c = r.xz[k]
            if not livre or anel.distance(Point(c)) > .4: continue
            d = c - i.centro; d = d / np.hypot(*d); l = LineString([i.centro, i.centro + d * 60]).intersection(i.nucleo)
            if l.is_empty: continue
            p = np.array(l.interpolate(max(l.length - .8, l.length * .6)).coords[0])
            if all(math.dist(p, f) > 3.5 for f in feitos): feitos.append(p); sinal(m, *p, math.atan2(*d), 0, ALTO if i.furo.is_empty else 0)
    return len(feitos)
def _sinais_ilha(m, i):
    """Obrigacao de contornar pela direita, na ponta da ilha virada para quem chega."""
    n = 0; pos = []; v = np.array(i.q.exterior.coords)[:-1]; nos = {}
    for r in i.vz:
        for k in (0, -1): nos.setdefault(tuple(np.round(r.xz[k], 1)), []).append((r, k))
        for f in r.fix: j = int(np.argmin(np.abs(r.t - f * r.L))); 0 < j < len(r.xz) - 1 and nos.setdefault(tuple(np.round(r.xz[j], 1)), []).extend([(r, j)])
    for g in partes(i.nucleo):
        for c in sorted((c for c in nos if i.q.exterior.distance(Point(c)) < .3), key=lambda c: g.distance(Point(c))):
            c = np.array(c); alvo = np.array(shapely.ops.nearest_points(g, Point(c))[0].coords[0]); d = alvo - c; L = float(np.hypot(*d))
            if not 1.2 < L < 26 or n >= 2 * len(partes(i.nucleo)): continue
            d /= L; dir_ = np.array([-d[1], d[0]]); segue = False       # ha uma rua que sai deste ponto e passa a direita da ilha?
            for r, k in nos[tuple(np.round(c, 1))]:
                k = k % len(r.xz)
                for s in ((1,) if r.oneway else (1, -1)):
                    j = k + s * min(3, len(r.xz) - 1)
                    if 0 <= j < len(r.xz): e = r.xz[j] - c; e = e / (np.hypot(*e) + 1e-9); segue |= bool(e @ d > .5 and -.05 < e @ dir_)
            p = alvo + d * min(.55, _raio(g))
            if segue and g.buffer(.01).contains(Point(p)) and all(math.dist(p, o) > 5 for o in pos): pos.append(p); n += 1; sinal(m, *p, math.atan2(-d[0], -d[1]), -45, ALTO, .75)
    return n
def desenhar(m, roads):
    S = m.C.Counter()
    for i in PLANO:
        S[i.tipo] += 1; a = np.array(i.q.minimum_rotated_rectangle.exterior.coords); k = int(np.argmax([math.dist(a[j], a[j + 1]) for j in range(2)])); eixo = math.atan2(*(a[k + 1] - a[k])[::-1])
        pas = _une([LineString([m.at(r, max(s - 1.9, 0)), m.at(r, min(s + 1.9, r.L))]).buffer(r.w / 2 + 6, cap_style=2) for r, s in m.PASSAGENS if i.tipo == 'ilha' and r.g.distance(i.q) < .5])      # as passadeiras cortam a ilha
        if not pas.is_empty: i.nucleo = _une([q for q in partes(i.nucleo.difference(pas), 1.) if _raio(q) > .3]) if i.furo.is_empty else i.nucleo
        if i.tipo == 'pintada' or i.op.get('riscas'): _riscas(m, i.mi.buffer(0 if 'poly' in i.op else -.2).difference(i.nucleo.buffer(.25)), i.nucleo, eixo, i.op.get('cheia', True))
        if i.nucleo.is_empty: continue
        S['ilhas_com_lancil'] += 1; S['lancil_m'] += round(i.nucleo.length); _lancil(m, i.nucleo); dentro = i.nucleo.buffer(-.18, join_style=2)
        if i.op.get('livre'): continue
        if i.furo.is_empty: _topo(m, dentro, i.topo, ALTO - .01)
        elif i.tipo == 'rotunda':
            faixa = i.nucleo.buffer(-1.6); _topo(m, dentro.difference(faixa), 'calcada', ALTO - .01); R = _raio(faixa)
            for q in partes(faixa):       # face de dentro da faixa de calcada
                c = np.array(q.exterior.segmentize(2.).coords); y = m.bil(m.H, *c.T)
                for a, b, ya, yb in zip(c[:-1], c[1:], y[:-1], y[1:]): d = i.centro - (a + b) / 2; math.dist(a, b) > .02 and face(m.chunks[m.cid(*((a + b) / 2))]['lancil'], ((a[0], ya - .15, a[1]), (b[0], yb - .15, b[1]), (b[0], yb + ALTO - .01, b[1]), (a[0], ya + ALTO - .01, a[1])), (d[0], 0, d[1]), (1, 1, 1, 1))
            if i.topo != 'relva': _topo(m, faixa, i.topo, .05)
            if 'trevo' in i.op: _topo(m, _une([Point(i.centro + np.array([math.cos(w), math.sin(w)]) * R * .52).buffer(R * .34) for w in np.arange(4) * math.pi / 2 + .5]).intersection(faixa), i.op['trevo'], .08)
        S['sinais'] += _sinais_rotunda(m, i, roads) if i.tipo == 'rotunda' else _sinais_ilha(m, i)
    m.STATS['ilhas'] = dict(S); return S
def arvores(m):
    """(x, z, tipo, escala) das copas que a fotografia mostra dentro das ilhas; nas rotundas ainda por construir em 2021 nao ha."""
    a = np.load(natureza.pasta(m) + '/arvores.npz')['a'] / 10.; o = []
    for i in PLANO:
        if i.nucleo.is_empty or i.op.get('nova') or i.op.get('livre'): continue
        k = shapely.contains_xy(i.nucleo.buffer(-.45), a[:, 0], a[:, 1]); pos = []
        for x, z, r in a[k][:, :3]:
            if any(math.dist((x, z), q) < 2.2 for q in pos): continue
            pos.append((x, z)); t = 4 if r < .8 else 3 if r < 1.6 else 2; o.append((x, z, t, float(np.clip(r / natureza.RAIO[t] * 1.05, .25, .8))))
    m.STATS['arvores_nas_ilhas'] = len(o); return np.array(o).reshape(-1, 4)

# ---------------------------------------------------------------- semaforos
def semaforos(m, infra, props):
    """Postes, linhas de paragem e fases. Cruzamento: uma fase por eixo. Passadeira: os dois sentidos na mesma fase."""
    F = []
    for g, p in infra:
        st = dict(p.get('source_tags') or []) if not isinstance(p.get('source_tags'), dict) else p['source_tags']
        if p.get('class') == 'traffic_signals': s = m.snap(g, 4); s and F.append(('cruzamento', s[1], s[2]))
        elif p.get('class') == 'crossing' and st.get('crossing') == 'traffic_signals': s = m.snap(g, 3); s and F.append(('passadeira', s[1], s[2]))
    grupos = []
    for tipo, r, s in F:
        c = m.at(r, s); q = next((q for q in grupos if q['tipo'] == tipo == 'cruzamento' and math.dist(q['c'], c) < 45), None)
        if q is None: q = dict(tipo=tipo, c=c, ap=[]); grupos.append(q)
        if tipo == 'passadeira': q['ap'] += [(r, s - sg * 3., sg) for sg in ((1,) if r.oneway else (1, -1))]
        else:
            nos = [float(r.t[int(np.argmin(np.abs(r.t - f * r.L)))]) for f in r.fix]; nos = [t for t in nos if m.deg[r.v[int(np.argmin(np.abs(r.t - t)))]] >= 3 and abs(t - s) > .5]
            if nos: t = min(nos, key=lambda t: abs(t - s)); q['ap'].append((r, s, 1 if t > s else -1))
    n = 0
    for k, q in enumerate(grupos):
        if not q['ap']: continue
        ang = [math.atan2(*(m.tang(r, s) * sg)[::-1]) for r, s, sg in q['ap']]; ref = ang[0]
        for (r, s, sg), a in zip(q['ap'], ang):
            s = float(np.clip(s, .5, r.L - .5)); d = m.tang(r, s) * sg; dr = np.array([-d[1], d[0]]); fase = 0 if q['tipo'] == 'passadeira' or abs(math.cos(a - ref)) > .7 else 1; linha = m.at(r, s) + dr * r.w / 4; w = r.w / 2 - .35
            m.strip(r, s - .2, s + .2, r.w / 4 * sg if not r.oneway else 0, w if not r.oneway else r.w - .6)
            for o in (.55, .8, 1.2, 1.7):
                p = m.at(r, s) + dr * (r.w / 2 + o) + d * 1.2
                if not m.RALL.contains(Point(p)) and not m.BB.contains(Point(p)): break
            m.prop('semaforo', *p, math.atan2(-d[0], -d[1]), g=k, f=fase, k=q['tipo'], lx=round(float(linha[0]), 2), lz=round(float(linha[1]), 2), dx=round(float(d[0]), 4), dz=round(float(d[1]), 4), w=round(r.w / 2, 2)); n += 1
    m.STATS['semaforos'] = n; m.STATS['semaforos_grupos'] = {t: sum(q['tipo'] == t for q in grupos) for t in ('cruzamento', 'passadeira')}
def lista(): return [[round(float(i.centro[0]), 1), round(float(i.centro[1]), 1), i.tipo, round(math.hypot(i.q.bounds[2] - i.q.bounds[0], i.q.bounds[3] - i.q.bounds[1]) / 2, 1), round(i.nucleo.area)] for i in PLANO]
