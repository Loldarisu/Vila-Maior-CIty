"""Paragens de autocarro. Pedido pelo dono do projeto a 01/01/2027: o muro da rua passava entre o abrigo e a estrada, porque o abrigo fica mais recuado do que o passeio. Cada paragem ganha um bocado de passeio mais fundo, livre de muros, sebes e arbustos, e so depois se fazem os muros, que passam por tras."""
import math, numpy as np, shapely
from shapely.geometry import Point, Polygon
MEIO, FUNDO = 5.4, 3.75       # metade do comprimento e fundo do passeio a partir da berma; o abrigo acaba a 3,3 m
AFUNILA = 1.6
def lugares(m, infra):
    """Onde fica cada paragem real: [(rua, s, lado, ponto do poste)]. Os sitios feitos a mao tem a sua e podem muda-la."""
    T = shapely.STRtree([r.g for r in m.roads]); out = []
    for g, p in infra:
        if p.get('class') != 'bus_stop': continue
        g = g.centroid; c = [(m.roads[i].g.distance(g), i) for i in T.query(g, predicate='dwithin', distance=15) if m.roads[i].cls != 'track']
        if not c: continue
        r = m.roads[min(c)[1]]; s = r.g.project(g) * r.L / r.g.length; b = m.at(r, s); t = m.tang(r, s); lado = 1 if (np.array([g.x, g.y]) - b) @ np.array([-t[1], t[0]]) >= 0 else -1; s, q = m.entradas.paragem(m, r, s, lado); out.append((r, s, lado, q))
    return out
def passeios(m, L):
    """O passeio de cada paragem, a afunilar nas pontas para o muro nao fazer um degrau."""
    o = []
    for r, s, lado, _ in L:
        a, b = max(s - MEIO - AFUNILA, 0), min(s + MEIO + AFUNILA, r.L); u = np.unique(np.r_[np.arange(a, b, 1.), b])
        if len(u) < 3: continue
        f = np.interp(u, [s - MEIO - AFUNILA, s - MEIO, s + MEIO, s + MEIO + AFUNILA], [1.55, FUNDO, FUNDO, 1.55]); P = np.array([m.at(r, k) for k in u]); N = np.array([(lambda t: np.array([-t[1], t[0]]) * lado)(m.tang(r, k)) for k in u]); g = Polygon(np.r_[P + N * (r.w / 2 - .1), (P + N * (r.w / 2 + f)[:, None])[::-1]]).buffer(0)
        o.append(g)
    return shapely.union_all(o) if o else Polygon()
def livre(m, L):
    """Zona da paragem e da vista para quem conduz: sem arvores, erva alta nem sebes."""
    return shapely.union_all([Point(q).buffer(7.5) for *_, q in L]) if L else Polygon()
def verifica(m, L):
    """Prova final, com a geometria toda feita: nada com mais de 35 cm entre o alcatrao e o sitio do abrigo, tirando o proprio poste. Devolve [(x, z, o que la esta)]."""
    import collections as C
    mal = []; S = C.Counter()
    for q in [p for p in m.props if p['t'] == 'paragem']:
        c = np.array([q['x'], q['z']]); f = np.array([math.sin(q['r']), math.cos(q['r'])]); l = np.array([f[1], -f[0]]); R = Polygon([c + f * a + l * b for a, b in ((1.05, -3.2), (1.05, 3.2), (-.55, 3.2), (-.55, -3.2))]); x0, z0, x1, z1 = R.bounds; o = set()
        for k in {m.cid(x, z) for x in (x0 - 30, c[0], x1 + 30) for z in (z0 - 30, c[1], z1 + 30)}:
            for n in ('muro_reboco', 'muro_pedra', 'detalhe', 'gradil', 'grade', 'chapa', 'mobil', 'fachada', 'anexo', 'nave'):
                B = m.chunks.get(k, {}).get(n)
                if B is None or not B.p: continue
                P = np.concatenate(B.p); I = np.concatenate(B.i).reshape(-1, 3); T = P[I]; ok = (T[:, :, 0].max(1) > x0) & (T[:, :, 0].min(1) < x1) & (T[:, :, 2].max(1) > z0) & (T[:, :, 2].min(1) < z1) & (T[:, :, 1].max(1) > q['y'] + .35) & (T[:, :, 1].min(1) < q['y'] + 1.9); T = T[ok][:, :, [0, 2]]
                T = T[np.hypot(*(T - c).transpose(2, 0, 1)).max(1) > .4]
                if len(T) and shapely.intersects(R, shapely.linestrings(np.concatenate([T, T[:, :1]], 1))).any(): o.add(n)
        for d in m.props:
            if d['t'] not in ('paragem', 'localidade') and R.contains(Point(d['x'], d['z'])): o.add(d['t'])
        S['paragens'] += 1
        if o: mal.append((q['x'], q['z'], '+'.join(sorted(o))))
    m.STATS['paragens_tapadas'] = len(mal); m.log('paragens verificadas: %d, com alguma coisa a frente: %d' % (S['paragens'], len(mal)), mal); return mal
