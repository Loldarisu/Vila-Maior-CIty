"""Mede a faixa de rodagem de cada rua: perfil transversal mediano em janelas -> dados/medidas/ruas.json [janelas, largura, dispersao, desvio do eixo]."""
from base import *
from scipy import ndimage
from skimage import color as K
from multiprocessing import Pool
O = np.arange(-12, 12.01, .25)
def bermas(P):
    m = ndimage.gaussian_filter1d(np.median(P, 0), 1, axis=0); c = np.median(m[np.abs(O) < 1.3], 0); D = np.sqrt(((m - c) ** 2 * np.array([.8, 1.6, 1.6]) ** 2).sum(1)); r = []
    for s in (1, -1):
        e = None
        for o in np.arange(1.25, 11, .25):
            if all(D[np.argmin(abs(O - s * (o + q)))] > 7 for q in (0, .25, .5, .75)): e = o; break
        r.append(e)
    return r[1], r[0]
def mede(q):
    c, xz = q; g = shapely.LineString(xz); s = np.arange(6, g.length - 6, 1.)
    if c == 'motorway' or len(s) < 10 or np.abs(xz).max() > HALF - 8: return None
    p = shapely.get_coordinates(shapely.line_interpolate_point(g, s)); t = shapely.get_coordinates(shapely.line_interpolate_point(g, s + 1)) - p; t /= np.hypot(*t.T)[:, None] + 1e-9; n = np.c_[-t[:, 1], t[:, 0]]
    v = ((p[:, None] + n[:, None] * O[None, :, None] + HALF) * 4).astype(int); P = K.rgb2lab(M[v[..., 1], v[..., 0]]); W = []
    for a in range(0, max(len(s) - 8, 1), 12):
        L, R = bermas(P[a:a + 26])
        if L and R and 2 < L + R < 18: W.append((L + R, (R - L) / 2))
    return (len(W), *np.median(W, 0), *np.percentile([w[0] for w in W], [25, 75])) if W else None
M = fotos()
if __name__ == '__main__':
    R = ruas()
    with Pool(4) as e: o = e.map(mede, [(r.cls, r.xz) for r in R], chunksize=16)
    d = {r.id + '|%.0f|%.0f' % tuple(r.xz[0]): [int(m[0]), round(float(m[1]), 2), round(float(m[4] - m[3]), 2), round(float(m[2]), 2)] for r, m in zip(R, o) if m}
    os.makedirs(MED, exist_ok=True); json.dump(d, open(MED + 'ruas.json', 'w'), separators=(',', ':')); print(len(d), 'de', len(R), 'ruas; largura p10/50/90', np.percentile([v[1] for v in d.values()], [10, 50, 90]))
