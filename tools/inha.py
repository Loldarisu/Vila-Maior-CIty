"""Inha (Canedo): descida pela Rua da Ribeirinha, viaduto da Variante a EN 222 e entrada para ela. Pedido pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real: eixo da Rua da Ribeirinha (Ortofotos 2021 da DGT) e tracado da variante, ainda em obras (OpenStreetMap). Aproximado, visto nas capturas: muro de betao, rocha, vedacoes, portao. Estimado: altura e comprimento do viaduto, que o relevo obriga a passar por cima do vale; placas."""
import math
import ruas
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y

EIXO = LineString(X((2917.9, -1522.5), (2930, -1531.5), (2945, -1540.8), (2960, -1550), (2975, -1559), (2988, -1568.5), (2997, -1579), (3001.6, -1592), (3001.8, -1606), (2998.4, -1620), (2993, -1635), (2989.5, -1650), (2989, -1665)))
VARIANTE = X((2787, -1677), (3260, -1826)); ENTRADA = X((2269, -1552))[0]
ROTUNDAS = X((2414, -1822), (932, -2181))
VIA = []
def feito(m): return dentro(m, EIXO)
def estradas(m, roads):
    VIA.clear()
    if not feito(m): return
    mexidos = []       # nos das pontas que mudaram de sitio: as ruas que la chegam vao atras, senao o GPS perde a ligacao
    for r in roads:
        if r.name == 'Rua da Ribeirinha' and r.g.distance(EIXO) < 9:
            r.w = r.wantes = 4.6; k = np.clip((EIXO.length - np.array([EIXO.project(Point(p)) for p in r.xz])) / 14, 0, 1); P = np.array([EIXO.interpolate(EIXO.project(Point(p))).coords[0] for p in r.xz]); f = np.hypot(*(r.xz - P).T) < 9; d = (P - r.xz) * (k * f)[:, None]; d[[i for i in (0, -1) if r.g.distance(Point(EIXO.coords[0])) < 2 and math.dist(r.xz[i], EIXO.coords[0]) < 2]] = 0; mexidos += [(r.xz[i].copy(), d[i].copy()) for i in (0, -1)]; m.locais._mexe(r, d); VIA.append(r)
            if r.g.distance(Point(EIXO.coords[0])) < 2:       # sai da N222 a altura dela e so desce depois de se separar
                n = min((q for q in roads if q.name == 'Rua Principal' and q.cls == 'secondary'), key=lambda q: q.g.distance(EIXO.interpolate(22))); i = r.g.project(Point(EIXO.coords[0])) < r.L / 2; r.cola = (n, *((.5, 27) if i else (r.L - 27, r.L - .5)))
        if r.cls == 'primary' and r.L < 60 and any(r.g.distance(Point(p)) < 36 for p in ROTUNDAS): r.nivel = True
        if r.name == 'Travessa Moinho do Meio' and r.g.distance(EIXO) < 9: r.cls = 'track'; r.surf = 3; r.w = r.wantes = 2.8       # patio de terra, na fotografia
        if 'Variante' in r.name and r.g.distance(Point(X((2985, -1739))[0])) < 12:       # viaduto direito de encosta a encosta, em vez de descer ao fundo do vale e tocar na ponte da N222
            a, b = (r.g.project(Point(p)) for p in VARIANTE); k = (r.t > min(a, b)) & (r.t < max(a, b)); r.br = r.br | k; r.lv = np.where(k, 1, r.lv); r.alto = True; r.vao, r.pilar = 42, 1.5
    for r in roads:
        if r in VIA: continue
        for i in (0, -1):
            for q, d in mexidos:
                if np.hypot(*d) > .01 and math.dist(r.xz[i], q) < .05: m.locais._mexe(r, d * np.clip(1 - np.hypot(*(r.xz - q).T) / 15, 0, 1)[:, None]); break
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return EIXO.buffer(5.5)
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
NOMES = ()
def _fora(m, l, d, lado_):
    """Linha paralela ao eixo, a 'd' metros para o lado pedido (1 poente, -1 nascente)."""
    c = np.array(l.segmentize(2.5).coords); t = np.gradient(c, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[t[:, 1], -t[:, 0]]; return c + n * d * lado_, n * lado_
def _rocha(m, l):
    """Talude de xisto: tres filas de placas irregulares, encostadas a terra."""
    c, n = _fora(m, l, 3.1, 1); g = np.random.default_rng(222); k = len(c); h = 1.6 + 1.3 * np.sin(np.arange(k) * .55) ** 2 + g.uniform(-.4, .7, k); h[0] = h[-1] = .3; y = np.array([_y(m, p) for p in c]); L = [np.c_[c + n * (o * h[:, None] + g.uniform(-.25, .25, (k, 1))), y + v * h + (g.uniform(-.15, .15, k) if v > 0 else -.6)] for o, v in ((0, 0), (.18, .38), (.42, .74), (.95, 1.))]
    for i in range(k - 1):
        B = m.chunks[m.cid(*c[i])]['muro_pedra']
        for A, C_ in zip(L[:-1], L[1:]):
            q = [(p[0], p[2], p[1]) for p in (A[i], A[i + 1], C_[i + 1], C_[i])]; u = np.array(q[1]) - q[0]; w = np.array(q[3]) - q[0]; v = np.cross(u, w); v = v / max(np.linalg.norm(v), 1e-6); v = v if v @ np.array([-n[i][0], .3, -n[i][1]]) > 0 else -v; s = g.uniform(.75, 1.1); face(B, q, v, (.42 * s, .37 * s, .31 * s, .0))
def _placar(m, p, ang, tx):
    n = np.array([math.sin(ang), math.cos(ang)]); t = np.array([n[1], -n[0]]); y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; r = Ref(p - t * 1.5, p + t * 1.5, y); [caixa(D, r, u - .05, u + .05, -.4, 3.2, -.05, .05, (.55, .56, .57), .5, 'fted') for u in (.5, 2.5)]; caixa(D, r, 0, 3., 2., 3.3, .05, .09, (.05, .16, .42), .2, 'ftcbed'); [_placa(m, *r.p(1.5, 2.65 + .3 * (1 - 2 * i) if len(tx) > 1 else 2.65, .1), r.n, 2.6, .36, s, (.05, .16, .42), (.92, .92, .92)) for i, s in enumerate(tx)]
def exteriores(m, CHAO):
    if not feito(m) or not VIA: return
    e = shapely.ops.linemerge([r.g for r in VIA]) if len(VIA) > 1 else VIA[0].g
    if e.geom_type != 'LineString': e = max(VIA, key=lambda r: r.L).g
    if Point(e.coords[0]).distance(Point(EIXO.coords[0])) > Point(e.coords[-1]).distance(Point(EIXO.coords[0])): e = shapely.reverse(e)
    S = lambda a, b: shapely.ops.substring(e, a, b); livre = lambda p: not ruas.alarga(m, .25).contains(Point(p))
    c, n = _fora(m, S(16, 58), 2.75, -1 if _nascente(e) else 1); y = np.array([_y(m, p) for p in c]); s = np.linspace(0, 1, len(c)); top = np.maximum.accumulate((y + 4.6 - 2.2 * s)[::-1])[::-1]; [murete(m, a, b, min(u, v) - 1, p, q, (.40, .39, .36), .35) for a, b, u, v, p, q in zip(c[:-1], c[1:], y[:-1], y[1:], top[:-1], top[1:]) if livre(a) and livre(b)]
    q = 1 if not _nascente(e) else -1; L = e.length; g = S(min(300, L * .5), min(455, L * .75)); _rocha(m, g if q > 0 else shapely.reverse(g))
    p, n2 = _fora(m, S(262, 292), 3.0, -q); z = [_y(m, v) for v in p]       # portao cor de laranja e vedacao verde do lado do rio, ao pe do 124
    for i in range(len(p) - 1):
        if not (livre(p[i]) and livre(p[i + 1])): continue
        r = lado(p[i], p[i + 1], min(z[i], z[i + 1]), -n2[i]); D = m.chunks[m.cid(*p[i])]['mobil']
        if i in (4, 5): caixa(D, r, 0, r.L, .15, 1.5, -.04, .04, (.62, .20, .06), .2, 'ftc'); [caixa(D, r, u, u + .22, -.4, 1.8, -.12, .12, (.60, .58, .54), .1, 'ftced') for u in ((0,) if i == 4 else (r.L - .22,))]
        else: [caixa(D, r, 0, r.L, v, v + .04, -.02, .02, (.10, .18, .14), .2, 'ftcb') for v in (.4, .8, 1.2)] + [caixa(D, r, 0, .07, -.4, 1.3, -.04, .04, (.50, .49, .46), .1, 'fted')]
    for d in ((9, 5), (-9, -6), (7, -8), (-7, 8), (12, 8), (-13, -8)):       # placas da entrada da variante, na Rua de Valcova
        a = ENTRADA + np.array(d)
        if not ruas.alarga(m, .8).contains(Point(a)): _placar(m, a, 2.6, ('VARIANTE', 'EN 222')); break
def _nascente(e): a, b = np.array(e.interpolate(20).coords[0]), np.array(e.interpolate(30).coords[0]); t = (b - a) / 10; return np.array([t[1], -t[0]])[0] > 0
def relvados(m): return []
def arvores(m): return []
