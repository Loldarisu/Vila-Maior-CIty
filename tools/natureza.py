"""Arvores, piscinas e tipo de chao medidos nas ortofotos (tools/fotografia/solo.py), para build_map.py.
Real: posicao e tamanho das copas, piscinas, onde ha relva, terra e pavimento. Estimado: especie, altura das arvores e profundidade das piscinas."""
import os, json, math
import equipamentos
import numpy as np, shapely
import ruas
from PIL import Image
from scipy import ndimage
from shapely.geometry import Polygon
RAIO = (4.66, 5.13, 6.16, 2.54, 1.42)      # meia largura de cada arvore do jogo: eucalipto, pinheiro, carvalho, oliveira, arbusto

def pasta(m): return os.path.join(m.BASE, m.CFG.get('medidas', '../dados/medidas'))
def ativo(m): return os.path.exists(pasta(m) + '/chao.png')
def chao(m):
    """Fraccao de copas, pavimento e terra, com 2 m por ponto. As sombras ficam com o que esta a volta."""
    a = np.asarray(Image.open(pasta(m) + '/chao.png')); k = (a.shape[0] * 2 - m.SIZE) // 4; n = m.SIZE // 2; a = a[k:k + n, k:k + n].astype(np.float32) / 255; g = lambda q, s: ndimage.gaussian_filter(q, s)
    copa = g(a[..., 0], 1.6); casa = ndimage.distance_transform_edt(m.raster([(m.BU, 1)], 2) == 0) * 2 < 26; pav = a[..., 1] * casa; terra = a[..., 2] + a[..., 1] * ~casa
    # normaliza pelo que se conseguiu classificar
    veg = np.clip(1 - a.sum(2), 0, 1) * .8 + a[..., 0]; t = g(pav + terra + veg, .8) + .02; return copa > .5, np.clip(g(pav + .5 * terra, .8) / t, 0, 1)
def limpo(m):
    """Sitio das piscinas: os muros e as arvores estimados nao passam por cima."""
    return shapely.union_all([Polygon(c).buffer(.9, join_style=2) for c in json.load(open(pasta(m) + '/piscinas.json'))]) if ativo(m) else Polygon()
def piscinas(m):
    P = json.load(open(pasta(m) + '/piscinas.json')); n = 0; feitos = shapely.union_all([m.locais.limpo(), equipamentos.limpo()]) if m.locais.ativo(m) else Polygon()
    for c in P:
        g = Polygon(c)
        if not m.AREA.buffer(-5).contains(g): continue
        BU, RA = equipamentos._loc(m.BU, g), equipamentos._loc(m.RALL, g)
        if g.intersection(BU).area > .15 * g.area or not RA.is_empty and RA.distance(g) < 1 or m.DECKS.distance(g) < 3 or feitos.intersects(g): continue
        g = shapely.geometry.polygon.orient(g.difference(BU.buffer(.4)).minimum_rotated_rectangle.buffer(-.05, join_style=2), -1); borda = g.buffer(.75, join_style=2)
        if g.geom_type != 'Polygon' or g.area < 7 or (m.MUROS and m.MUROS_T.intersects(g)): continue
        v = np.array(borda.segmentize(1.5).exterior.coords); h = m.bil(m.H, v[:, 0], v[:, 1]); y = float(h.max()) + .06
        if np.ptp(h) > 2.2: continue
        B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]['detalhe']; lajes = (.80, .77, .70, 0)
        def plano(q, y, cor):
            v, t = m.tri2d(q); B.add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1, 0), v, 0, cor, m.up(v, t))
        plano(borda.difference(g), y, lajes); plano(g, y - .14, (.16, .52, .66, .9))
        for q, y0, y1, s, cor in ((borda, float(h.min()) - .3, y, 1, lajes), (g, y - .14, y, -1, (.55, .74, .80, .3))):
            r = np.array(shapely.geometry.polygon.orient(q, -1).exterior.coords)
            for a, b in zip(r[:-1], r[1:]):
                d = (b - a) / math.dist(a, b); f = np.array([d[1], 0, -d[0]]) if q.contains(shapely.Point(*((a + b) / 2 - np.array([d[1], -d[0]]) * .02))) else np.array([-d[1], 0, d[0]]); f = f * s
                p = np.array([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]); k = [0, 1, 2, 0, 2, 3]
                if np.cross(p[2] - p[0], p[1] - p[0]) @ f < 0: k = [0, 2, 1, 0, 3, 2]
                B.add(p, f, ((0, 0), (1, 0), (1, 1), (0, 1)), 0, cor, k)
        m.OCUPADO.append(borda); n += 1
    m.STATS['piscinas_medidas'] = n
def arvores(m, mata, ruido, longe_casa):
    """Copas medidas mais o enchimento da mata cerrada, onde a fotografia nao separa as copas. Devolve x, z, tipo, escala."""
    a = np.load(pasta(m) + '/arvores.npz')['a'] / 10.; a = a[np.abs(a[:, :2]).max(1) < m.HALF - 2]; R = m.np.random.default_rng(m.CFG.get('semente', 7) + 5); le = lambda A, x, z, r: A[np.clip(((z + m.HALF) / r).astype(int), 0, A.shape[0] - 1), np.clip(((x + m.HALF) / r).astype(int), 0, A.shape[1] - 1)]
    s = 6.4; n = int(m.SIZE / s); i, j = np.meshgrid(np.arange(n), np.arange(n)); q = np.c_[((i + R.uniform(.1, .9, i.shape)) * s - m.HALF).ravel(), ((j + R.uniform(.1, .9, i.shape)) * s - m.HALF).ravel()]; q = q[le(mata, q[:, 0], q[:, 1], 2)]; q = q[m.cKDTree(a[:, :2]).query(q)[0] > 4.6]; m.STATS['copas_medidas'] = len(a)
    x, z, r = np.r_[a[:, 0], q[:, 0]], np.r_[a[:, 1], q[:, 1]], np.r_[a[:, 2], R.uniform(1.8, 3., len(q))]; dentro = le(ndimage.uniform_filter(mata.astype(np.float32), 11), x, z, 2) > .55; u = R.random(len(x)); n1 = le(ruido, x, z, 8); perto = le(longe_casa, x, z, 2) < 22
    tm = np.where(n1 + (u - .5) * .7 > 0, 0, np.where(u < .72, 1, 2)); tf = np.where(r < 1.5, np.where(u < .55, 4, 3), np.where(r < 2.4, np.where(perto | (u < .5), 3, 2), np.where(u < .8, 2, 1))); t = np.where(dentro, np.where(r < 1.5, 2, tm), tf)
    e = np.where(dentro, np.where(r < 1.5, .34, .60 + .13 * r), np.clip(r / np.array(RAIO)[t] * 1.08, .25, 1.15)) * np.clip(R.normal(1, .1, len(x)), .75, 1.3)
    # fora da estrada, dos passeios e das casas: a copa pode passar por cima, o tronco nao
    mau = m.raster([(shapely.union_all([ruas.alarga(m, 1.), m.DECKS.buffer(3), m.SW.buffer(.3)]), 1), (m.BU.buffer(.9), 1)], 1); k = le(mau, x, z, 1) == 0
    grande = (t == 0) | (t == 1); k &= ~(grande & (le(longe_casa, x, z, 2) < 5)); return x[k], z[k], t[k].astype(int), np.clip(e[k], .25, 1.6)
