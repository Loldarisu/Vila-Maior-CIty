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
        r = m.roads[min(c)[1]]; s = r.g.project(g) * r.L / r.g.length; b = m.at(r, s); t = m.tang(r, s); lado = 1 if (np.array([g.x, g.y]) - b) @ np.array([-t[1], t[0]]) >= 0 else -1; s, q = m.entradas.paragem(m, r, s, lado); s, q = _longe(m, r, s, lado, q); out.append((r, s, lado, q))
    return out
def _sitio(m, r, u, lado, o=1.25): t = m.tang(r, u); return m.at(r, u) + np.array([-t[1], t[0]]) * lado * (r.w / 2 + o)
def _longe(m, r, s, lado, q):
    """Uma paragem encostada a uma casa anda ao longo da rua ate ter largura: primeiro a que da para o abrigo, depois a que da para quem espera."""
    for fundo, ate in ((3.4, 14), (2.1, 26)):
        for d in np.arange(0, ate, 1.):
            for e in (1, -1):
                u = s + d * e
                if d and not 4 < u < r.L - 4: continue
                P = _sitio(m, r, u, lado); R = Polygon([_sitio(m, r, min(max(u + a, 0), r.L), lado, b) for a, b in ((-3.4, .15), (3.4, .15), (3.4, fundo), (-3.4, fundo))])
                if not m.BU.intersects(R) and (not d or not (m.RALL.intersects(R) or m.REB.distance(Point(P)) < 1.)):
                    if d: m.STATS['paragens_afastadas_de_casas'] = m.STATS.get('paragens_afastadas_de_casas', 0) + 1
                    return u, P if d else q
    return s, q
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
CAMADAS = ('muro_reboco', 'muro_pedra', 'detalhe', 'gradil', 'grade', 'chapa', 'mobil', 'fachada', 'anexo', 'nave')
def _eixos(c, a): f = np.array([math.sin(a), math.cos(a)]); return np.asarray(c, float), f, np.array([f[1], -f[0]])
def _caixa(c, a, f0, f1, l0, l1): c, f, l = _eixos(c, a); return Polygon([c + f * u + l * v for u, v in ((f0, l0), (f0, l1), (f1, l1), (f1, l0))])
def ocupado(m, c, y, R, menos=None):
    """O que ha dentro do retangulo R entre 35 cm e 1,9 m do chao: camadas da geometria e aderecos."""
    x0, z0, x1, z1 = R.bounds; o = set()
    for k in {m.cid(x, z) for x in (x0 - 30, c[0], x1 + 30) for z in (z0 - 30, c[1], z1 + 30)}:
        for n in CAMADAS:
            B = m.chunks.get(k, {}).get(n)
            if B is None or not B.p: continue
            P = np.concatenate(B.p); T = P[np.concatenate(B.i).reshape(-1, 3)]; ok = (T[:, :, 0].max(1) > x0) & (T[:, :, 0].min(1) < x1) & (T[:, :, 2].max(1) > z0) & (T[:, :, 2].min(1) < z1) & (T[:, :, 1].max(1) > y + .35) & (T[:, :, 1].min(1) < y + 1.9); T = T[ok][:, :, [0, 2]]
            T = T[np.hypot(*(T - c).transpose(2, 0, 1)).max(1) > .4]
            if len(T) and shapely.intersects(R, shapely.linestrings(np.concatenate([T, T[:, :1]], 1))).any(): o.add(n)
    for d in m.props:
        if d is not menos and d['t'] != 'paragem' and R.contains(Point(d['x'], d['z'])): o.add(d['t'])
    return o
def ajusta(m, L):
    """Antes de por os postes e os abrigos, com os sitios feitos a mao ja construidos: cada abrigo que bate num muro chega-se a berma ao lado do poste, e a paragem que tem alguma coisa a frente anda um pouco ao longo da rua."""
    S = dict(abrigo_ao_lado=0, sem_abrigo=0, mudadas=0, nomes_mudados=0); D = {(round(float(q[0]), 2), round(float(q[1]), 2)): (r, s, lado) for r, s, lado, q in L}
    for p in [p for p in m.props if p['t'] == 'paragem' and p.get('abrigo') != 'proprio']:
        for d in m.props:       # o nome da terra nao fica a tapar o abrigo
            if d['t'] == 'localidade' and math.dist((d['x'], d['z']), (p['x'], p['z'])) < 5.5:
                c, f, l = _eixos((p['x'], p['z']), p['r']); v = (np.array([d['x'], d['z']]) - c) @ l; q = np.array([d['x'], d['z']]) + l * (math.copysign(5.5, v) - v)
                if m.RALL.contains(Point(q)): q = np.array([d['x'], d['z']]) + l * (-math.copysign(5.5, v) - v)
                if not m.RALL.contains(Point(q)): d.update(x=round(float(q[0]), 2), z=round(float(q[1]), 2), y=round(float(m.bil(m.H, *q)), 2)); S['nomes_mudados'] += 1
        def serve(q, a, y): return not ocupado(m, q, y, _caixa(q, a, 1.05, -.3, -3.2, 3.2))
        q = np.array([p['x'], p['z']]); k = D.get((p['x'], p['z']))
        if k and not serve(q, p['r'], p['y']):
            r, s, lado = k; f0 = _eixos(q, p['r'])[1]; C = []       # a rua pode estar partida em trocos curtos: segue pelos que tem o mesmo nome
            for o in m.roads:
                if o is not r and (o.cls == 'track' or getattr(o, 'name', '') != getattr(r, 'name', '') or o.g.distance(Point(q)) > 40): continue
                for u in np.arange(4, o.L - 4, 1.):
                    c0 = m.at(o, u)
                    if math.dist(c0, q) > 42: continue
                    t = m.tang(o, u); g = 1 if np.array([t[1], -t[0]]) @ f0 > 0 else -1; c = _sitio(m, o, u, g); C.append((math.dist(c, q), c, math.atan2(t[1] * g, -t[0] * g)))
            C.sort(key=lambda v: v[0]); feito = False
            for solo in (m.SW, m.LIMPO):       # primeiro um passeio; num largo feito a mao, tambem a calcada dele
                for _, c, a in C:
                    y = float(m.bil(m.H, *c))
                    if solo.contains(Point(c)) and not m.RALL.intersects(_caixa(c, a, .9, -.3, -3.2, 3.2)) and not m.REB.distance(Point(c)) < 1. and serve(c, a, y): p.update(x=round(float(c[0]), 2), z=round(float(c[1]), 2), y=round(y, 2), r=round(a, 3)); S['mudadas'] += 1; feito = True; break
                if feito: break
        q = np.array([p['x'], p['z']]); a, y = p['r'], p['y']
        if not ocupado(m, q, y, _caixa(q, a, -.7, -2.1, -1.85, 1.85)): continue
        for v in (2.3, -2.3):
            R = _caixa(q, a, .3, -1.05, v - 1.85, v + 1.85)
            if not ocupado(m, q, y, R) and m.SW.contains(R.buffer(-.15)): p.update(lado_abrigo=v); S['abrigo_ao_lado'] += 1; break
        else: p['abrigo'] = 'sem'; S['sem_abrigo'] += 1
    m.STATS['paragens_ajustadas'] = S; m.log('paragens ajustadas:', S)
def verifica(m, L):
    """Prova final, com a geometria toda feita: nada com mais de 35 cm entre o alcatrao e quem espera, tirando o proprio poste e o abrigo. Devolve [(x, z, o que la esta)]."""
    mal = []; n = 0
    for q in [p for p in m.props if p['t'] == 'paragem']:
        v = q.get('lado_abrigo', 0); n += 1; o = ocupado(m, (q['x'], q['z']), q['y'], _caixa((q['x'], q['z']), q['r'], 1.05, -.3, -.4 if v < 0 else -3.2, .4 if v > 0 else 3.2))
        if o: mal.append((q['x'], q['z'], '+'.join(sorted(o))))
    m.STATS['paragens_tapadas'] = len(mal); m.log('paragens verificadas: %d, com alguma coisa a frente: %d' % (n, len(mal)), mal); return mal
