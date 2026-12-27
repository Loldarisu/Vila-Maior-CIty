"""Caminhos do mato de Vila Maior que existem na realidade e faltavam no mapa: ligam caminhos que acabavam no meio das arvores. Pedido pelo dono do projeto a 27/12/2026. Chamado por bairros.py, antes de folgas.
Real: tracado seguido nas Ortofotos 2021 da DGT, com as sombras clareadas. Estimado: os trocos tapados pelas copas (entre pontos vistos a menos de 110 m), a largura e o estado do piso.
CAMINHOS: nome so para os testes, largura, pontos. Cada ponta tem de cair em cima de uma rua que ja exista; fica presa a ela, para o GPS e as provas a poderem usar."""
import copy, math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from referencias import X, dentro
CAMINHOS = (
    ('linha', 3., ((-2145, -1048.3), (-2162.2, -1031.6), (-2168.6, -1012.4), (-2171.4, -993), (-2170.8, -977), (-2169, -926), (-2161.2, -887.6), (-2159.6, -864), (-2157.4, -827.6), (-2157.7, -801.6), (-2154.8, -770.4), (-2149.6, -734), (-2140.9, -697.6), (-2139.2, -683.8), (-2140, -664.7), (-2137.4, -633.5), (-2132.4, -604.8), (-2127.6, -566.4), (-2130, -540.8), (-2142, -524.8), (-2145, -508.8), (-2150, -492.8), (-2161, -454.4), (-2164.4, -432), (-2176, -398), (-2186, -366.3))),
    ('subestacao', 3., ((-2192, -360), (-2206, -340), (-2208.8, -326), (-2225.6, -295), (-2236.8, -264.4), (-2249.4, -236.4), (-2256.4, -214), (-2264.8, -188.8), (-2274.6, -163.6), (-2281.6, -141), (-2292.8, -113), (-2297.4, -99), (-2296, -74), (-2296, -49), (-2306.8, -33.4), (-2326.4, -19.4), (-2349, -15.8), (-2367, -20), (-2377.9, -18.3))),
    ('capelas', 2.8, ((-2006.2, -706.9), (-2020.4, -720), (-2037, -739), (-2050, -761), (-2059.4, -770.4), (-2070.7, -784.3), (-2082, -800), (-2096.7, -815.5), (-2108.8, -836.3), (-2121.8, -858), (-2127.9, -867.5), (-2134.8, -885), (-2138.8, -897), (-2149, -932.4), (-2146.8, -958), (-2145, -986.8), (-2143, -1022), (-2145, -1048.3))),
    ('volta', 3., ((-1605.6, -728), (-1605.6, -760), (-1612.6, -788), (-1616.8, -804.8), (-1608.4, -824.4), (-1588.8, -845.4), (-1574.8, -856.6), (-1560.8, -854.6), (-1569.2, -838.4), (-1569.2, -818.8), (-1558, -790.8), (-1538.4, -765.6), (-1516, -748.8), (-1488, -731))),
    ('cima', 2.8, ((-1560.8, -854.6), (-1538.4, -856.6), (-1521.6, -862), (-1493.6, -877.6), (-1474, -886), (-1443, -888.8), (-1412.4, -888.8), (-1404, -896))))
FEITOS = []
def feito(m): return bool(FEITOS)
def _prende(roads, p):
    """O no de uma rua em p: aproveita um vertice que la esteja, ou poe um novo sobre o eixo. Devolve o ponto exato."""
    v = [r for r in roads if r.g.distance(Point(p)) < 6 and not r.br.any()]
    if not v: return None
    r = min(v, key=lambda r: r.g.distance(Point(p))); s = float(r.g.project(Point(p))); t = np.r_[0, np.cumsum(np.hypot(*np.diff(r.xz, axis=0).T))]; nos = [f * r.L for f in r.fix] + [0, r.L]; n = min(nos, key=lambda q: abs(q - s))
    if abs(n - s) < 4: return r.xz[int(np.argmin(abs(r.t - n)))].copy()
    i = int(np.argmin(abs(t - s)))
    if abs(t[i] - s) > 1.5 or i in (0, len(t) - 1):
        i = int(np.searchsorted(t, s)); q = np.array(r.g.interpolate(s).coords[0]); r.xz = np.insert(r.xz, i, q, 0); r.t = np.insert(r.t, i, np.interp(s, t, r.t))
        for k in ('br', 'tn', 'lv'): setattr(r, k, np.insert(getattr(r, k), i, getattr(r, k)[i - 1]))
        r.g = LineString(r.xz)
    r.fix = set(r.fix) | {round(float(r.t[i] / r.L), 6)}; return r.xz[i].copy()
def estradas(m, roads):
    FEITOS.clear(); mod = next((r for r in roads if r.cls == 'track' and not r.name and not r.br.any() and not r.tn.any()), None)
    if mod is None: return
    for nome, w, pts in CAMINHOS:
        p = X(*pts)
        if not dentro(m, LineString(p)): continue
        a, b = _prende(roads, p[0]), _prende(roads, p[-1])
        if a is None or b is None: raise ValueError('caminho do mato solto: ' + nome)
        p[0], p[-1] = a, b; c = np.array(LineString(p).segmentize(5).coords)
        for _ in range(4): q = c.copy(); q[1:-1] = c[1:-1] * .5 + (c[:-2] + c[2:]) * .25; c = q
        r = copy.copy(mod); r.p = dict(mod.p, connectors=[]); r.id = 'mato_' + nome; r.name = ''; r.cls = 'track'; r.surf = 3; r.w = r.wantes = w; r.oneway = r.link = False; r.xz = c; r.t = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; r.L = float(r.t[-1]); r.fix = {0., 1.}; n = len(c); r.br = np.zeros(n, bool); r.tn = np.zeros(n, bool); r.lv = np.zeros(n, int); r.g = LineString(c); roads.append(r); FEITOS.append(r)
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
NOMES = ()
def exteriores(m, CHAO): pass
def relvados(m): return []
def arvores(m): return []
