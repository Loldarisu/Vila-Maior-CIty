"""O aspeto de cada casa (cor, janelas, portas) sai de sorteios feitos por ordem, casa a casa. Uma casa a mais ou a menos mudava o aspeto de todas as seguintes.
Este ficheiro guarda, para cada casa da 0.13, o estado dos sorteios nesse momento, e devolve-o a mesma casa no mapa novo: as casas em que nao se mexeu ficam iguais.
Os dados estao em dados/medidas/<CFG 'aspeto_das_casas'>.json; sem essa chave (outras localidades, mapas de ensaio) tudo funciona pela ordem, como antes."""
import math, numpy as np, shapely
from shapely.geometry import Polygon
from shapely.strtree import STRtree
import fidelidade
def _estado(e): return {'bit_generator': 'PCG64', 'state': {'state': int(e[0], 16), 'inc': int(e[1], 16)}, 'has_uint32': e[2], 'uinteger': e[3]}
def estados(m, bld):
    """{lugar na lista: estado dos sorteios}, com a chave -1 para o estado depois da ultima casa. Vazio se a localidade nao tiver o ficheiro."""
    d = fidelidade.medidas(m, m.CFG['aspeto_das_casas']) if m.CFG.get('aspeto_das_casas') else {}
    if not d: return {}
    V = [Polygon(q[0]).buffer(0) for q in d['casas']]; T = STRtree(V); pares = []
    for i, (g, p) in enumerate(bld):
        if p.get('local'): continue
        g = g.buffer(0)
        for k in T.query(g, predicate='intersects'):
            a = g.intersection(V[k]).area / max(g.union(V[k]).area, 1e-6)
            if a > .4: pares.append((-a, i, int(k)))
    r = {}; usados = set()
    for a, i, k in sorted(pares):
        if i not in r and k not in usados: r[i] = _estado([d['casas'][k][1], d['inc'], *d['casas'][k][2:]]); usados.add(k)
    r[-1] = _estado([d['fim'][0], d['inc'], *d['fim'][1:]]); m.STATS['casas_com_o_aspeto_da_versao_anterior'] = len(r) - 1; return r
def indices(m, bld):
    """O numero de cada casa na 0.42, de onde saem o material, a cor, as portas e o muro da frente. Uma casa a mais ou a menos mudava o lugar na lista, e com ele o aspeto, de todas as seguintes. Uma casa nova tira o numero do sitio onde esta.
    Dados em dados/medidas/ordem_das_casas.json: [x, z, area] de cada casa, pela ordem da 0.42."""
    novo = lambda g: 100000 + (int(round(g.centroid.x * 2)) * 73856093 ^ int(round(g.centroid.y * 2)) * 19349663) % 1000000
    d = fidelidade.medidas(m, 'ordem_das_casas') if m.CFG.get('aspeto_das_casas') else []
    if not d: return list(range(len(bld)))
    from scipy.spatial import cKDTree
    d = np.array(d, float); c = np.array([(g.centroid.x, g.centroid.y) for g, _ in bld]); a = np.array([g.area for g, _ in bld]); D, K = cKDTree(d[:, :2]).query(c, k=4, distance_upper_bound=5); r = {}; us = set()
    for x, i, k in sorted((float(D[i, j]) + 4 * abs(math.log(max(a[i], .1) / max(d[K[i, j], 2], .1))), i, int(K[i, j])) for i in range(len(bld)) for j in range(4) if np.isfinite(D[i, j])):
        if x < 5 and i not in r and k not in us: r[i] = k; us.add(k)
    m.STATS['casas_com_o_numero_da_042'] = len(r); m.log('casas com o aspeto da 0.42:', len(r), 'de', len(bld)); return [r.get(i, novo(g)) for i, (g, _) in enumerate(bld)]
