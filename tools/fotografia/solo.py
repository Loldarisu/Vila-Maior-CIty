"""Arvores, piscinas e tipo de chao medidos na fotografia a cores e na de infravermelhos -> arvores.npz, piscinas.json, chao.png.
arvores.npz: x, z e raio da copa em decimetros. chao.png (2 m por ponto): vermelho = copas, verde = pavimento, azul = terra nua, 0 a 255.
A especie e a altura das arvores nao se veem na fotografia: sao estimadas em build_map.py."""
from base import *
import cv2
from scipy import ndimage
from concurrent.futures import ProcessPoolExecutor
FOLGA = 24      # m a volta de cada quadrado, para nao cortar copas
def analisa(S, I):
    """S: cores a 25 cm; I: infravermelho, vermelho e verde a 50 cm. Devolve as arvores (x, z, raio em m) e as classes de chao a 50 cm."""
    L = cv2.GaussianBlur(cv2.cvtColor(S, cv2.COLOR_RGB2LAB), (0, 0), 1.2)[::2, ::2].astype(np.float32); l, b = L[..., 0] / 2.55, L[..., 2] - 128; a = L[..., 1] - 128
    g = cv2.cvtColor(S, cv2.COLOR_RGB2GRAY).astype(np.float32); mu = cv2.blur(g, (9, 9)); sd = np.sqrt(np.maximum(cv2.blur(g * g, (9, 9)) - mu * mu, 0))[::2, ::2]
    I = cv2.GaussianBlur(I, (0, 0), .9).astype(np.float32); nd = (I[..., 0] - I[..., 1]) / (I[..., 0] + I[..., 1] + 8); veg = nd > .13
    copa = ndimage.binary_opening(veg & ((l < 34) | ((l < 47) & (sd > 10)))); br = cv2.GaussianBlur(I[..., 0], (0, 0), 2.2)      # as copas sao manchas claras no infravermelho
    d = cv2.distanceTransform(copa.astype(np.uint8), cv2.DIST_L2, 5); ds = cv2.GaussianBlur(np.minimum(d, 7), (0, 0), 1.2) + br * .05
    y, x = np.nonzero((ds == ndimage.maximum_filter(ds, 7)) & (d > 1.8)); r = np.clip(d[y, x] * .6, 1.1, 4.2); o = np.argsort(-ds[y, x]); x, y, r = x[o] * .5, y[o] * .5, r[o]; f = []; cel = {}
    for i in range(len(x)):
        c = int(x[i] // 5), int(y[i] // 5)
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 >= max(min(r[j], 3.) * 1.05, 1.7) ** 2 for u in (-1, 0, 1) for v in (-1, 0, 1) for j in cel.get((c[0] + u, c[1] + v), ())): cel.setdefault(c, []).append(i); f.append(i)
    pisc = ndimage.binary_opening((b < -7) & (a < 1) & (l > 45) & (nd < 0), iterations=2); pav = ~veg & (l > 46) & (b < 6) & ~pisc; terra = ~veg & ~pav & ~pisc & (l >= 32) & (nd < .05)
    return np.c_[x[f], y[f], r[f]], copa, pav, terra, pisc
def quadrado(q):
    i, j = q; M = fotos(); x0, z0 = i * 512 - FOLGA, j * 512 - FOLGA; n = 512 + 2 * FOLGA
    def corta(A, e):
        t = np.zeros((n * e, n * e, 3), np.uint8); a, b = max(x0, 0), max(z0, 0); c, d = min(x0 + n, SIZE), min(z0 + n, SIZE); t[(b - z0) * e:(d - z0) * e, (a - x0) * e:(c - x0) * e] = A[b * e:d * e, a * e:c * e]; return t
    T, copa, pav, terra, pisc = analisa(corta(M, 4), corta(infra(), 2)); T = T[np.all((T[:, :2] >= FOLGA) & (T[:, :2] < 512 + FOLGA), 1)] + [x0 - HALF, z0 - HALF, 0]
    m2 = lambda k: (k[2 * FOLGA:-2 * FOLGA, 2 * FOLGA:-2 * FOLGA].reshape(256, 4, 256, 4).mean((1, 3)) * 255).astype(np.uint8); P = []; lab, k = ndimage.label(pisc)
    for u, sl in enumerate(ndimage.find_objects(lab), 1):
        y, x = np.nonzero(lab[sl] == u); a_ = len(x) / 4
        if not 9 < a_ < 160: continue
        h = shapely.MultiPoint(np.c_[x, y]).minimum_rotated_rectangle
        if h.geom_type != 'Polygon' or a_ * 4 / max(h.area, 1) < .62: continue
        c = np.array(h.exterior.coords)[:4] / 2 + [sl[1].start / 2 + x0 - HALF, sl[0].start / 2 + z0 - HALF]; w = sorted((math.dist(c[0], c[1]), math.dist(c[1], c[2]))); ce = c.mean(0)
        if w[0] > 2 and w[1] / w[0] < 4 and 0 <= ce[0] + HALF - i * 512 < 512 and 0 <= ce[1] + HALF - j * 512 < 512: P.append([[round(float(v), 2) for v in p] for p in c])
    return T, np.dstack([m2(copa), m2(pav), m2(terra)]), P
if __name__ == '__main__':
    fotos(); infra(); n = SIZE // 512; J = [(i, j) for i in range(n) for j in range(n)]; C_ = np.zeros((SIZE // 2, SIZE // 2, 3), np.uint8); T, P = [], []
    with ProcessPoolExecutor(int(os.environ.get('PROCESSOS', os.cpu_count()))) as e:
        for (i, j), (t, c, p) in zip(J, e.map(quadrado, J)): T.append(t); P += p; C_[j * 256:j * 256 + 256, i * 256:i * 256 + 256] = c
    T = np.concatenate(T); casas = shapely.union_all([g for g, _ in edificios()] + [shapely.Polygon(q['r']) for q in json.load(open(MED + 'telhados.json'))]).buffer(35); P = [p for p in P if casas.contains(shapely.Polygon(p).centroid)]
    def agua(p):       # cor viva: afasta telheiros e lonas azuladas
        c = np.mean(p, 0); x, z = ((c + HALF) * 4).astype(int); q = cv2.cvtColor(np.ascontiguousarray(fotos()[z - 5:z + 6, x - 5:x + 6]), cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(float); a, b = np.median(q[:, 1:], 0) - 128; return a < -3 and math.hypot(a, b) > 14
    P = [p for p in P if agua(p)]
    np.savez_compressed(MED + 'arvores.npz', a=np.round(T * 10).astype(np.int32)); json.dump(P, open(MED + 'piscinas.json', 'w'), separators=(',', ':')); Image.fromarray(C_ // 16 * 17).save(MED + 'chao.png'); print(len(T), 'copas', len(P), 'piscinas', C_.reshape(-1, 3).mean(0) / 255)
