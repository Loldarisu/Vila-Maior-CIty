"""Ruas do Marzido, de Cedofeita, do Larvao e do Padrao, Parque das Capelas e relevo a volta das casas, em Vila Maior. Para locais.py.
Real, visto nas Ortofotos 2021 da DGT: passeios, marcas, estacionamento, escola, adro e caminhos do parque. Aproximado: alturas, capelinhas e nivelamento dos terrenos."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo, DESVIO
from referencias import X, _solo, _tampa, dentro, PEDRA, CINZ

BR = (.80, .80, .78)
# passeios de um so lado: rua, caixa onde existe, ponto do lado certo, largura
PASSEIOS = [('Rua de Cedofeita', (-1450, -532, -1394, -440), (-1426, -488), 1.3), ('Rua de Cedofeita', (-1240, -695, -1188, -650), (-1208, -692), 1.5), ('Rua do Larvão', (-1206, 200, -1088, 290), (-1168, 243), 1.2), ('Rua do Larvão', (-946, 330, -900, 472), (-903, 420), 1.4), ('Rua do Marzido', (-1897, -523, -1878, -438), (-1903, -480), .8)]
FALTAM = [Polygon(X((-1304.2, 265.6), (-1297.4, 260.8), (-1294.2, 266.1), (-1301.1, 270.4))), Polygon(X((-1297.2, 260.3), (-1284.3, 253.6), (-1281.6, 258.9), (-1293.8, 265.8)))]       # encostadas a rua, tapadas pela medida da largura
TELHAS = ((150, 84, 78), (150, 152, 156))
ADRO = Polygon(X((-1962.3, -503.1), (-1940.4, -504.5), (-1943.2, -471.4), (-1958, -472.6), (-1963, -475.2)))
CAMINHOS = [LineString(X((-1930.5, -495.4), (-1926.7, -495), (-1910, -488.3), (-1903.3, -475), (-1893.5, -450))), LineString(X((-1936.5, -473.5), (-1931, -474), (-1928, -486), (-1927, -495)))]
CAPELINHAS = [X((-1933.3, -474.3))[0]]
CURVA_FAJOUCO = Point(X((-1640, 952))[0]).buffer(8)       # sem muro por dentro da curva: o pilar ficava na trajetoria dos carros
RECREIO = Polygon(X((-1618, 247.6), (-1611.7, 241.3), (-1582, 262), (-1591, 272.8))); CAMPO = X((-1589.2, 227.8), (-1573.9, 239.5), (-1562.6, 224.8), (-1577.9, 213.1))
LUGARES = [((-1675, 206, -1592, 284), 1), ((-1675, 206, -1592, 284), -1), ((-1590, 278, -1530, 332), -1)]       # troco da Rua do Padrao com estacionamento marcado, e o lado

def estradas(m, roads):
    p = Point(X((-1306, 279))[0])
    for r in roads:
        if r.name == 'Rua de Cedofeita' and r.w >= 5.4: r.marca = True       # tem eixo e bermas pintados
        if r.name == 'Rua do Larvão' and r.g.distance(p) < 6 and r.L > 200:
            r.w = r.wantes = 7.; j = X((-1310, 278))[0]; d = np.hypot(*(r.xz - j).T); k = np.clip(d / 9, 0, 1) * np.clip(1 - (d - 30) / 25, 0, 1); m.locais._mexe(r, k[:, None] * np.array([.68, 1.1]))
def pavimento(m):
    for g in FALTAM: m.RU[1] = m.RU[1].difference(g.buffer(.5, join_style=2))
def edificios(bld):
    t = shapely.union_all(FALTAM); bld[:] = [b for b in bld if b[0].intersection(t).area < .2 * b[0].area]
    for g, c in zip(FALTAM, TELHAS): bld.append([shapely.geometry.polygon.orient(g, -1), {'medida': True, 'telha': c, 'height': 3.2}])
def passeios(m):
    cap = m.locais.centro.bairros.capelas.feito(m); o = [] if cap else [ADRO]      # o largo novo vem de capelas.py
    for nome, cx, ref, w in PASSEIOS:
        a, b = X(cx[:2], cx[2:]); B = box(*a, *b); q = Point(X(ref)[0])
        for r in m.roads:
            if r.name != nome or not r.g.intersects(B): continue
            l = r.g.intersection(B); fx = l.buffer(r.w / 2 + w, cap_style=2).difference(l.buffer(r.w / 2, cap_style=2)); ps = [p for p in m.polys(fx) if p.area > 5]
            if ps: o.append(min(ps, key=q.distance))
    return shapely.union_all(o)
def limpo(): return shapely.union_all([ADRO, RECREIO, Polygon(CAMPO), *[c.buffer(1.3) for c in CAMINHOS], *[Point(c).buffer(3) for c in CAPELINHAS], CURVA_FAJOUCO])
def nivela(m):
    """Cada casa assenta num terreno quase plano, como na realidade: o declive natural fica para as bermas do lote. So na zona detalhada; as estradas, as aguas e os sitios feitos a mao nao mexem."""
    n = 0; alt = []; som = np.zeros_like(m.H); pes = np.zeros_like(m.H); fx = shapely.union_all([m.locais.limpo(), m.DECKS.buffer(6)]); shapely.prepare(fx); H0 = m.H.copy(); G, HF = m.G, m.HALF
    for g, p in m.bld:
        c = g.centroid
        if p.get('local') or g.area < 40 or g.area > 1200 or not m.detalhado(c.x, c.y) or fx.intersects(g): continue
        R = 9.; x0, z0, x1, z1 = g.bounds; i0, i1 = max(0, int((z0 - R + HF) / G)), min(m.N, int((z1 + R + HF) / G) + 2); j0, j1 = max(0, int((x0 - R + HF) / G)), min(m.N, int((x1 + R + HF) / G) + 2)
        xx, zz = np.meshgrid(np.arange(j0, j1) * G - HF, np.arange(i0, i1) * G - HF); d = shapely.distance(g, shapely.points(xx, zz)); h = H0[i0:i1, j0:j1]; q = d < 1.5
        if q.sum() < 4: continue
        w = np.clip(1 - (d - 2.5) / 6, 0, 1); w = w * w * (3 - 2 * w); alvo = float(np.median(h[q])); som[i0:i1, j0:j1] += w * (alvo + (h - alvo) * .22 - h); pes[i0:i1, j0:j1] += w; n += 1; alt.append(float(np.ptp(h[q])))
    k = pes > 1e-4; dz = np.zeros_like(som); dz[k] = som[k] / np.maximum(pes[k], 1)
    est = np.asarray(m.ndimage.distance_transform_edt(~m.na_grelha(shapely.union_all([m.RALL, m.DECKS]).buffer(.6)))) * G; t = np.clip((est - 1.5) / 5, 0, 1); dz *= t * t * (3 - 2 * t); ii, jj = np.nonzero(np.abs(dz) > .01); s = shapely.contains_xy(fx, jj * G - HF, ii * G - HF); dz[ii[s], jj[s]] = 0
    m.H += dz; m.STATS['terrenos_nivelados'] = n; m.STATS['desnivel_debaixo_das_casas_mediana_m'] = round(float(np.median(alt)), 2) if alt else 0; m.log('terrenos nivelados', n, 'maior mexida %.2f m' % np.abs(dz).max())

def _capelinha(m, c):
    """Capela pequena, redonda e branca, com cupula."""
    B = m.chunks[m.cid(*c)]; D = B['detalhe']; y = float(m.bil(m.H, *[np.array([v]) for v in c])[0]); a = np.linspace(0, 2 * math.pi, 13)[:-1]; pt = lambda r: np.c_[c[0] + r * np.cos(a), c[1] + r * np.sin(a)]; anel = np.array(shapely.geometry.polygon.orient(Polygon(pt(1.75)), -1).exterior.coords)[:-1]
    m.wall_ring(B, 'muro_reboco', anel, y - .6, y + 2.7, (.95, .95, .93), .1, y); n = [(1.95, 2.7), (1.75, 3.15), (1.3, 3.65), (.7, 4.), (.05, 4.12)]
    for (r0, h0), (r1, h1) in zip(n[:-1], n[1:]):
        p, q = pt(r0), pt(r1)
        for k in range(12): j = (k + 1) % 12; w = a[k] + math.pi / 12; face(D, [(p[k][0], y + h0, p[k][1]), (p[j][0], y + h0, p[j][1]), (q[j][0], y + h1, q[j][1]), (q[k][0], y + h1, q[k][1])], (math.cos(w) * .6, .8, math.sin(w) * .6), (.80, .80, .78, 0))
    r = Ref(c + [-1.78, .55], c + [-1.78, -.55], y); r = r if r.n[0] < 0 else Ref(c + [-1.78, -.55], c + [-1.78, .55], y); caixa(D, r, 0, 1.1, 0, 2.2, -.3, .05, (.10, .05, .03), .1); caixa(D, Ref(c - [.05, 0], c + [.05, 0], y + 4.1), 0, .1, 0, .8, -.05, .05, PEDRA, 0); caixa(D, Ref(c - [.25, 0], c + [.25, 0], y + 4.1), 0, .5, .45, .55, -.05, .05, PEDRA, 0)
def exteriores(m):
    cor = lambda c: lambda v: (*c, 0); fora = ruas.alarga(m, .05).union(m.BU)
    cap = m.locais.centro.bairros.capelas; novo = cap.feito(m)
    for c in CAMINHOS: g = c.buffer(1., cap_style=2); m.drape(g.difference(fora).difference(shapely.union_all([cap.SAIBRO, cap.PASS_L]) if novo else Polygon()), 'detalhe', .05, attr=cor((.42, .39, .34))); m.OCUPADO.append(g)
    for c in () if novo else CAPELINHAS: _capelinha(m, c)
    m.OCUPADO += [ADRO, RECREIO, Polygon(CAMPO)]; m.drape(RECREIO.difference(fora), 'asfalto', .028, attr=m.edge_attr); m.drape(Polygon(CAMPO).difference(fora), 'detalhe', .05, attr=cor((.10, .19, .11)))
    c = CAMPO; e = (c[1] - c[0]) / math.dist(c[0], c[1]); f = (c[3] - c[0]) / math.dist(c[0], c[3]); L, W = math.dist(c[0], c[1]), math.dist(c[0], c[3]); q = lambda a, b: c[0] + e * a + f * b; o = [LineString([q(.5, .5), q(L - .5, .5), q(L - .5, W - .5), q(.5, W - .5), q(.5, .5)]), LineString([q(.5, W / 2), q(L - .5, W / 2)]), Point(q(L / 2, W / 2)).buffer(1.8).exterior]
    m.drape(shapely.union_all([l.buffer(.04) for l in o]).difference(fora), 'detalhe', .065, attr=cor(BR))
def marcas(m):
    """Lugares de estacionamento pintados ao longo da Rua do Padrao."""
    for cx, s in LUGARES:
        a, b = X(cx[:2], cx[2:]); B = box(*a, *b)
        for r in m.roads:
            if r.name != 'Rua do Padrão' or r.w < 9 or not B.contains(Point(r.xz[len(r.xz) // 2])): continue
            for u0, u1 in m.spans(r, 6):
                t = np.arange(u0 + 1, u1 - 1, 5.6)
                for u in t:
                    if any(q is r and abs(u - v) < 8 for q, v in m.PASSAGENS): continue
                    m.strip(r, u, u + .16, s * (r.w / 2 - 1.35), 2.); m.strip(r, u - .5, u + .66, s * (r.w / 2 - 2.35), .12)
