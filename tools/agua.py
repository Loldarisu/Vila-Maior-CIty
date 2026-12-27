"""Rios e albufeiras para build_map.py: leito cavado no relevo e superficie de agua plana.
Real: contorno (OpenStreetMap, via Overture). Estimado: nivel (o do modelo de relevo dentro do contorno) e profundidade do leito."""
import numpy as np, shapely
import ruas
from scipy import ndimage

FUNDO = 1.1       # metros de agua no meio: o carro que la cair fica a vista
CORPOS = []       # (contorno, nivel)

def procura(m):
    """Junta os contornos que se tocam e le o nivel no relevo original. Chamar antes de modelar o relevo as estradas."""
    q = [g for g, p in m.load('water') if g.area > 400 and p.get('class') not in ('wastewater', 'swimming_pool', 'fountain') and g.geom_type in ('Polygon', 'MultiPolygon')]
    CORPOS.clear()
    for g in m.polys(shapely.union_all([a.buffer(2, join_style=2) for a in q]).buffer(-2, join_style=2)) if q else []:
        h = m.H[m.na_grelha(g)]
        if len(h) > 20: CORPOS.append((g, float(np.percentile(h, 25))))
    m.STATS['agua_ha'] = round(sum(g.intersection(m.AREA).area for g, _ in CORPOS) / 1e4, 1); m.STATS['agua_niveis'] = [round(n, 1) for _, n in CORPOS]
def relevo(m):
    """Cava o leito e levanta as margens que ficavam abaixo da agua. As estradas em terra nao se mexem."""
    for g, y in CORPOS:
        ag = m.na_grelha(g); viz = ndimage.distance_transform_edt(~ag) * m.G; d = ndimage.distance_transform_edt(ag) * m.G; est = np.clip((ndimage.distance_transform_edt(~m.na_grelha(ruas.alarga(m, 1))) * m.G - 3) / 14, 0, 1); livre = est > 0
        k = ag & livre; m.H[k] = np.minimum(m.H[k], y - np.clip(d[k] * .3, .25, FUNDO)); k = ~ag & (viz < 90); m.H[k] -= np.maximum(m.H[k] - (y + .4 + viz[k] * .6), 0) * est[k] * np.clip((90 - viz[k]) / 40, 0, 1)      # margens em talude, sem paredes a pique
        k = ~ag & (viz < 40) & livre; m.H[k] = np.maximum(m.H[k], y + .15 + viz[k] * .02)
def superficie(m):
    for g, y in CORPOS:
        g = shapely.make_valid(g.buffer(1.2, join_style=2).difference(ruas.alarga(m, .5)))
        for i, j, q in m.tiles(g):
            for p in m.polys(q):
                v, t = m.tri2d(p)
                if len(t): m.chunks[m.cid(i * 128 - m.HALF + 64, j * 128 - m.HALF + 64)]['agua'].add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1, 0), v, 0, (1, 1, 1, 1), m.up(v, t))
        m.OCUPADO.append(g)
def pinta(dr, q, cor):
    for g, _ in CORPOS:
        for p in [g] if g.geom_type == 'Polygon' else g.geoms: dr.polygon(q(p.exterior.coords), fill=cor)
