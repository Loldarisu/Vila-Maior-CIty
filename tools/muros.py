"""Muros direitos. Pedido pelo dono do projeto a 01/01/2027: o topo dos muros copiava cada alto e baixo do terreno, os cantos ficavam mais finos, um muro acabava a um palmo do outro ou da casa e havia muros por cima de muros.
Os muros automaticos (frente, vistos na fotografia, entre vizinhos e da fonte) ficam em lista e so se constroem em fecha(), depois de ligados uns aos outros. Um muro da fila tem topo em trocos direitos que acompanham a inclinacao da rua; a base vai abaixo do ponto mais fundo do terreno.
Quem poe capas, grades ou portoes em cima de um muro pede a altura a cota() ou a Muro.nos, nunca ao terreno, e faz isso dentro de m.depois()."""
import math, os, numpy as np, shapely
from scipy.linalg import solveh_banded
from shapely.geometry import LineString, Point
BAIXO = .5       # abaixo disto e lancil ou murete: segue o chao
ONDA, ONDA_V = 40., 60.       # ondas do terreno mais curtas do que isto (m) nao passam para o topo; entre vizinhos sobem a encosta e pedem mais
LIGA, CASA = 1.5, 1.25       # falha maxima que se fecha ate outro muro e ate uma casa
class Muro:
    def __init__(s, c, h, estilo, cor, e, ordem): s.l, s.h, s.estilo, s.cor, s.e, s.ordem, s.nos = LineString(c), h, estilo, cor, e, ordem, None
    @property
    def coords(s): return s.l.coords
    @property
    def length(s): return s.l.length
def _chao(m, c, n, d): q = c + n * d; return m.bil(m.H, q[:, 0], q[:, 1])
def normais(c):
    """Normal de cada troco e, em cada vertice, o deslocamento que mantem a grossura certa no canto."""
    t = np.diff(c, axis=0); t = t / np.maximum(np.hypot(*t.T), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; a, b = np.r_[n[:1], n], np.r_[n, n[-1:]]
    if np.hypot(*(c[0] - c[-1])) < .05 and len(c) > 3: a[0], b[-1] = n[-1], n[0]
    v = a + b; k = np.maximum((v * v).sum(1), 1e-9); v = v * np.minimum(2 / k, 2.2 / np.sqrt(k))[:, None]; return n, v
def perfil(m, c, h, onda=None):
    """Altura da base do muro ao longo da linha c: [(distancia, altura)] so com os pontos onde muda a inclinacao, e a profundidade de que a base precisa em cada troco."""
    l = LineString(c); L = l.length; N = max(3, int(math.ceil(L / .8)) + 1); s = np.linspace(0, L, N); p = shapely.get_coordinates(shapely.line_interpolate_point(l, s)); t = np.gradient(p, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]
    g = _chao(m, p, n, 0); a, b = _chao(m, p, n, .55), _chao(m, p, n, -.55); alvo = np.maximum(g, np.maximum(a, b) - max(h - .25, .3)); fundo = np.minimum(g, np.minimum(a, b)); w = np.ones(N); la = ((onda or ONDA) / 2 / math.pi) ** 4 / (L / (N - 1)) ** 4; f = alvo
    if N > 4:
        D = np.zeros((3, N)); i = np.arange(N - 2)
        for (x, u) in ((0, 1.), (1, -2.), (2, 1.)):
            for (y, v) in ((0, 1.), (1, -2.), (2, 1.)):
                if y >= x: np.add.at(D, (2 - (y - x), i + y), u * v * la)
        for _ in range(6):
            A = D.copy(); A[2] += w; f = solveh_banded(A, w * alvo); e = alvo - f; w = np.where(e > .12, w * 2.2, np.where(e < -.45, w * 1.8, w))       # nao fica enterrado; por baixo, tolera-se mais porque a base desce
    k = shapely.get_coordinates(LineString(np.c_[s, f * 6]).simplify(.05 * 6)); cs = np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(c), axis=0).T))]; x = np.unique(np.r_[k[:, 0], cs]); x = x[np.r_[True, np.diff(x) > .02]]; x[-1] = L; y = np.interp(x, k[:, 0], k[:, 1] / 6)
    j = np.clip(np.searchsorted(x, s, 'right') - 1, 0, len(x) - 2); q = np.zeros(len(x) - 1); np.maximum.at(q, j, np.interp(s, x, y) - fundo); q[:-1] = np.maximum(q[:-1], (np.interp(x[1:-1], x, y) - np.interp(x[1:-1], s, fundo))) if len(q) > 1 else q[:-1]; return x, y, q + .35
def constroi(m, w):
    c = np.array(w.l.simplify(.06).coords); d = np.r_[True, np.hypot(*np.diff(c, axis=0).T) > .03]; c = c[d]
    if len(c) < 2: return
    x, y, fundo = perfil(m, c, w.h, ONDA_V if w.ordem == 3 else None); cs = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; p = np.c_[np.interp(x, cs, c[:, 0]), np.interp(x, cs, c[:, 1])]; n, v = normais(p); a, b = p + v * w.e / 2, p - v * w.e / 2; h = w.h; B = m.chunks[m.cid(*p[len(p) // 2])][w.estilo]; col = w.cor
    w.nos = [(p[i], v[i], float(y[i]), float(x[i])) for i in range(len(p))]; w.x, w.y = x, y
    N = np.r_[n[:1], n, n[-1:]]; liso = np.r_[False, (n[:-1] * n[1:]).sum(1) > .9, False]; z = lambda u: np.array([u[0], 0, u[1]])
    for i in range(len(p) - 1):
        f = fundo[i]; n0 = (N[i] + N[i + 1]) / 2 if liso[i] else n[i]; n1 = (N[i + 1] + N[i + 2]) / 2 if liso[i + 1] else n[i]; n0, n1 = n0 / np.hypot(*n0), n1 / np.hypot(*n1); X = x[i], x[i + 1]; u = ((X[0], -f), (X[1], -f), (X[1], h), (X[0], h)); Y = y[i], y[i + 1]; face = lambda q, sg: [(q[j][0], Y[j] + k, q[j][1]) for j, k in ((i_, k_) for i_, k_ in zip((0, 1, 1, 0), (-f, -f, h, h)))]
        F = face((b[i], b[i + 1]), 1); B.add(np.array(F), np.array([-z(n0), -z(n1), -z(n1), -z(n0)]), u, (0, 0), col, [0, 1, 2, 0, 2, 3])
        F = face((a[i], a[i + 1]), 1); B.add(np.array([F[1], F[0], F[3], F[2]]), np.array([z(n1), z(n0), z(n0), z(n1)]), (u[1], u[0], u[3], u[2]), (0, 0), col, [0, 1, 2, 0, 2, 3])
        B.quad((b[i][0], Y[0] + h, b[i][1]), (b[i + 1][0], Y[1] + h, b[i + 1][1]), (a[i + 1][0], Y[1] + h, a[i + 1][1]), (a[i][0], Y[0] + h, a[i][1]), (0, 1, 0), uv=((X[0], 0), (X[1], 0), (X[1], .3), (X[0], .3)), col=col)
    for i, j, q, r in ((0, 0, a, b), (-1, -1, b, a)): f = fundo[j]; B.quad((q[i][0], y[i] - f, q[i][1]), (r[i][0], y[i] - f, r[i][1]), (r[i][0], y[i] + h, r[i][1]), (q[i][0], y[i] + h, q[i][1]), uv=((0, -f), (w.e, -f), (w.e, h), (0, h)), col=col)
def liso(m, c, h=1.):
    """Alturas da base, sem ondas, nos pontos de uma linha: para os muros dos sitios feitos a mao, que se poem aos trocos."""
    c = np.asarray(c, float)
    if len(c) < 2 or LineString(c).length < 2: return m.bil(m.H, c[:, 0], c[:, 1])
    x, y, _ = perfil(m, c, h); return np.interp(np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))], x, y)
def rua(m, c, h=1.):
    """Como liso(), mas devolve uma funcao: a altura da base em qualquer ponto p junto da linha c."""
    l = LineString(c)
    if l.length < 2: return lambda p: float(m.bil(m.H, *np.asarray(p, float)))
    x, y, _ = perfil(m, np.asarray(l.coords), h); return lambda p: float(np.interp(l.project(Point(p)), x, y))
def cota(m, p):
    """Altura da base do muro no ponto p; sem muro a menos de 40 cm, a do terreno."""
    q = Point(p); M = getattr(m, 'MUR_T', None); g = float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
    if M is None: return g
    k = M.query(q, predicate='dwithin', distance=.4)
    if not len(k): return g
    w = m.MUR[min(k, key=lambda i: m.MUR[i].l.distance(q))]; return float(np.interp(w.l.project(q), w.x, w.y)) if w.nos else g
# ---------------------------------------------------------------- ligar os muros uns aos outros
def _ponta(w, k):
    c = np.array(w.l.coords); return (c[0], c[0] - c[1]) if k == 0 else (c[-1], c[-1] - c[-2])
def _estica(w, k, q):
    c = list(w.l.coords); u, d = _ponta(w, k); d = d / max(np.hypot(*d), 1e-9); v = np.asarray(q) - u; reto = abs(v[0] * d[1] - v[1] * d[0]) < .04 and v @ d > 0
    if k == 0: c = [tuple(q)] + (c[1:] if reto else c)
    else: c = (c[:-1] if reto else c) + [tuple(q)]
    w.l = LineString(c)
def fecha(m):
    """Tira os muros repetidos, fecha as falhas, constroi todos e so depois poe o que vai em cima deles."""
    _curvas(m); F = m.MUR; n0 = len(F); STR = shapely.STRtree; F.sort(key=lambda w: w.ordem); S = dict(repetidos_m=0., ligados_a_muro=0, ligados_a_casa=0, na_via_m=0.)
    via = m.fidelidade.Partido(m, shapely.union_all([m.RALL.buffer(.12), m.SW.buffer(.02)])); T = STR([w.l for w in F]); novo = [None] * len(F)
    for i, w in enumerate(F):       # manda quem vem primeiro: visto na fotografia, frente, fonte, entre vizinhos
        ot = [novo[j] for j in T.query(w.l, predicate='dwithin', distance=.45) if j < i and novo[j] is not None]; l = w.l
        if ot:
            u = shapely.union_all([o.buffer(.42, cap_style=2) for o in ot]); r = l.intersection(u); f = [q for q in m.lines(r) if q.length > 1.3]
            if f: S['repetidos_m'] += sum(q.length for q in f); l = l.difference(shapely.union_all([q.buffer(.05, cap_style=2) for q in f]))
        k = w.l.length; l2 = via.tira(l); S['na_via_m'] += max(0., l.length - l2.length); ps = [q for q in m.lines(l2 if l2.geom_type != 'MultiLineString' else shapely.line_merge(l2)) if q.length > (.6 if k < 2 else 1.2)]; novo[i] = shapely.union_all(ps) if ps else None; w.partes = ps
    G = [];
    for w in F:
        for k, q in enumerate(w.partes):
            z = w if k == 0 else Muro(q.coords, w.h, w.estilo, w.cor, w.e, w.ordem); z.l = LineString(q.coords); z.pai = w; G.append(z)
        w.todos = [z for z in G[-len(w.partes):]] if w.partes else []
    F[:] = G; T = STR([w.l for w in F]); casas = m.BU; CT = STR(shapely.get_parts(casas)); CP = shapely.get_parts(casas); port = STR([Point(p) for p in m.PORTAO_P]) if m.PORTAO_P else None
    for i, w in enumerate(F):
        for k in (0, 1):
            p, d = _ponta(w, k); d = d / max(np.hypot(*d), 1e-9); P = Point(p)
            if port is not None and len(port.query(P, predicate='dwithin', distance=.45)): continue
            viz = [F[j] for j in T.query(P, predicate='dwithin', distance=LIGA) if F[j] is not w]; raio = LineString([p, p + d * LIGA]); q = None
            if any(o.l.distance(P) < .03 for o in viz): continue
            for o in viz:
                r = raio.intersection(o.l)
                if not r.is_empty: r = np.array(shapely.get_coordinates(r)[0]); q = r if q is None or np.hypot(*(r - p)) < np.hypot(*(q - p)) else q
            if q is None and viz:
                o = min(viz, key=lambda o: o.l.distance(P)); r = np.array(o.l.interpolate(o.l.project(P)).coords[0]); v = r - p
                if np.hypot(*v) < 1.1 and v @ d > -.5 * np.hypot(*v): q = r
            tipo = 'ligados_a_muro'
            if q is None:
                for j in CT.query(raio, predicate='intersects'):
                    r = raio.intersection(CP[j].exterior)
                    if r.is_empty: continue
                    r = min(shapely.get_coordinates(r), key=lambda a: np.hypot(*(a - p)))
                    if np.hypot(*(r - p)) < CASA: q = r + d * .04; tipo = 'ligados_a_casa'
            if q is None or np.hypot(*(q - p)) < .02 or not via.tira(LineString([p, q])).length > .98 * np.hypot(*(q - p)): continue
            _estica(w, k, q); S[tipo] += 1
    if os.environ.get('MUROS_DUMP'): import pickle; pickle.dump(dict(H=m.H, X0=m.X0, Z0=m.Z0, G=m.G, muros=[(np.array(w.l.coords), w.h, w.estilo, w.cor, w.e, w.ordem) for w in F]), open(os.environ['MUROS_DUMP'], 'wb'))      # para medir o topo sem gerar o mapa
    for w in F: constroi(m, w)
    alto = [0, 0]       # quebras de mais de 10 cm no topo, medidas de 2,2 em 2,2 m: como era (a copiar o terreno) e como ficou
    for w in F:
        if not w.nos or w.l.length < 5: continue
        u = np.arange(0, w.x[-1], 2.2); q = shapely.get_coordinates(shapely.line_interpolate_point(w.l, u)); alto = [a + int((np.abs(np.diff(v, 2)) > .10).sum()) for a, v in zip(alto, (m.bil(m.H, *q.T), np.interp(u, w.x, w.y)))]
    S['quebras_antes'], S['quebras_depois'] = alto
    m.WV[:] = [w.l for w in F if w.ordem != 2]; m.WR[:] = [w.l for w in F if w.ordem == 2]; m.MUR_T = STR([w.l for w in F]); m.ADIAR = False
    for f in m.DEPOIS: f()
    m.DEPOIS.clear(); m.STATS['muros_revistos'] = {k: round(v) for k, v in S.items()}; m.log('muros revistos: %d pedidos, %d construidos, %s' % (n0, len(F), m.STATS['muros_revistos']))
def folga(ruas, meio=.12):
    """Zona onde nao pode haver muro: o alcatrao, 90 cm para cada lado e o canto de dentro das curvas, que o carro corta ao virar. 'meio' e metade da espessura do muro."""
    return shapely.union_all([r.g.buffer(r.w / 2 + .9, cap_style=2) for r in ruas]).buffer(4, quad_segs=6).buffer(meio - 4, quad_segs=6)
def afasta(c, z, maximo=2.):
    """Empurra para a borda de 'z' os pontos que estao la dentro."""
    c = np.array(c, float); P = shapely.points(c); k = np.flatnonzero(shapely.contains(z, P))
    for i in k:
        q = np.array(shapely.ops.nearest_points(z.boundary, P[i])[0].coords[0])
        if np.hypot(*(q - c[i])) <= maximo: c[i] = q
    return c
def _curvas(m):
    """Curvas apertadas onde o carro do jogador tocava nos muros (dados/medidas/curvas_apertadas.json, [x, z]): os muros sorteados recuam ate a folga. Perto dos portoes ficam onde estao."""
    n = 0; port = shapely.MultiPoint(m.PORTAO_P) if m.PORTAO_P else Point(1e6, 1e6)
    import referencias
    for x, z in referencias.X(*(m.fidelidade.medidas(m, 'curvas_apertadas') or [[1e6, 1e6]])):
        P = Point(x, z); R = [r for r in m.roads if r.cls not in ('motorway', 'track') and r.g.distance(P) < 14]
        if not R: continue
        Z = folga(R).intersection(P.buffer(13))
        for w in m.MUR:
            if w.l.distance(P) > 13 or not w.l.intersects(Z): continue
            c = np.array(w.l.segmentize(.8).coords); q = afasta(c, Z); d = np.hypot(*(q - c).T); q = np.where((shapely.distance(port, shapely.points(c)) < 1.6)[:, None], c, q)
            if d.max() > .05: w.l = LineString(q).simplify(.04); n += 1
    m.log('muros afastados das curvas apertadas:', n)
def berma(m):
    """Entre o alcatrao e o muro, nas ruas sem passeio, ficava uma tira de terra de largura incerta: passa a ser calcada rasa, com a largura certa."""
    w = [q.l.buffer(1.25, cap_style=2) for q in m.MUR if q.ordem < 2]
    if not w or m.BERMA.is_empty: return shapely.Polygon()
    g = shapely.union_all(w).buffer(2.3, join_style=2, mitre_limit=2).buffer(-2.3, join_style=2, mitre_limit=2).intersection(m.BERMA).intersection(m.fr_).difference(m.LIMPO); g = g.buffer(-.12, join_style=2, mitre_limit=2).buffer(.12, join_style=2, mitre_limit=2); g = [q.simplify(.05) for q in m.polys(g) if q.area > 2.5]; m.OCUPADO += [q.buffer(.3) for q in g]; return shapely.union_all(g)
def de(w): return [q for q in w.todos if q.nos] if hasattr(w, 'todos') else [w] if getattr(w, 'nos', None) else []
