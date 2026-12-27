"""Folgas na faixa da direita: sitios onde um muro, um pilar ou uma casa feitos a mao entravam na faixa de quem vai pela direita. Chamado por bairros.py, depois dos outros.
Afasta o eixo da rua do obstaculo, aos poucos, ou aperta a rua; os cruzamentos nunca mudam de sitio, senao o GPS perde a ligacao. Encontrados com o teste 'faixas'.
SITIOS: (nome da rua ou '' se nao tiver, obstaculo x, z, desvio em metros, comprimento da curva para cada lado, largura nova ou None)."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point
from referencias import X, dentro
SITIOS = (('Rua de Cedofeita', -1365.9, -642.5, .45, 22, None), ('Rua de Cedofeita', -1380.7, -638.7, .45, 22, None), ('Rua de São Tiago', -1941, 2631.4, .9, 26, 7.), ('Rua das Capelas', -1935.3, -474.9, .4, 14, None), ('Rua do Fontenário', -1997, 228.3, .45, 16, None),
    ('Rua do Moliceiro', -1719, 330.7, .4, 14, None), ('', -2016.5, 205.9, .3, 14, 5.2), ('', -2006.5, 173.4, .3, 14, 5.2), ('', -1997.1, 168.5, .5, 8, 3.2),
    ('Travessa da Rua da Estrada', -1968.8, 418., .1, 14, 3.3), ('Rua da Corredoura', -1804, -1385.8, .1, 18, 3.4))
ACESSO = LineString(X((-96.5, 403.6), (-95.5, 408.4), (-92.2, 411.6), (-88, 413.6), (-84, 416), (-79.7, 417.8)))       # nas traseiras da Rua Principal de Canedo: o caminho de servico passava por dentro da loja das bombas
def feito(m): return False
def estradas(m, roads):
    U = {}
    for n, x, z, d, c, w in SITIOS:
        p = X((x, z))[0]; P = Point(p)
        if not dentro(m, P.buffer(1)): continue
        v = [r for r in roads if r.name == n and r.cls not in ('track', 'footway', 'path', 'steps') and r.g.distance(P) < 6]
        if not v: continue
        r = min(v, key=lambda r: r.g.distance(P))
        if w: r.w = r.wantes = min(r.w, w)
        a = U.setdefault(id(r), (r, []))[1]; a.append((p, d, c))
    for r, L in U.values():
        c = np.array(LineString(r.xz).coords); t = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; s = np.zeros_like(c); nos = np.array([0, 1, *r.fix]) * t[-1]; pontas = np.clip(abs(t[:, None] - nos).min(1) / 5, 0, 1); f = np.zeros(len(c))
        for p, d, k in L:
            q = r.g.interpolate(r.g.project(Point(p))); u = np.array([q.x, q.y]) - p; u /= max(np.hypot(*u), 1e-6); g = np.clip(1 - abs(t - r.g.project(q)) / k, 0, 1); g = g * g * (3 - 2 * g) * d; m_ = g > f; s[m_] = (u * g[:, None])[m_]; f = np.maximum(f, g)
        m.locais._mexe(r, s * pontas[:, None])
    if dentro(m, ACESSO):
        for r in roads:
            if r.cls == 'service' and math.dist(r.xz[-1], ACESSO.coords[-1]) < 1 and r.g.distance(Point(ACESSO.coords[0])) < 1.5 and not r.name:
                r.w = r.wantes = 3.8; k = r.g.project(Point(ACESSO.coords[0])); L = r.g.length; u = np.array([r.g.project(Point(p)) for p in r.xz]); s = np.zeros_like(r.xz); q = u > k
                s[q] = np.array([ACESSO.interpolate((v - k) / (L - k), normalized=True).coords[0] for v in u[q]]) - r.xz[q]; s[-1] = 0; m.locais._mexe(r, s)
def pavimento(m): pass
def passeios(m): return shapely.geometry.Polygon()
def limpo(): return shapely.geometry.Polygon()
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
NOMES = ()
def exteriores(m, CHAO): pass
def relvados(m): return []
def arvores(m): return []
