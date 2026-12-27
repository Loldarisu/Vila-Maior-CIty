"""Desvio dos edificios da fonte face a fotografia: soma o contraste das bordas em grupos de 40 vizinhos -> desvios.json."""
from base import *
from scipy import ndimage
from scipy.spatial import cKDTree
from multiprocessing.pool import ThreadPool
import cv2
M = fotos(); Gm = np.zeros((PX // 2, PX // 2), np.uint8)
def lote(q):
    i, j = q; S = cv2.GaussianBlur(cv2.cvtColor(np.asarray(M[j * 2048:(j + 1) * 2048, i * 2048:(i + 1) * 2048]), cv2.COLOR_RGB2LAB).astype(np.float32), (0, 0), 1.6)
    g = np.sqrt((cv2.Sobel(S, cv2.CV_32F, 1, 0) ** 2).sum(2) + (cv2.Sobel(S, cv2.CV_32F, 0, 1) ** 2).sum(2)); Gm[j * 1024:(j + 1) * 1024, i * 1024:(i + 1) * 1024] = cv2.resize(np.minimum(g, 120), (1024, 1024), interpolation=cv2.INTER_AREA)
with ThreadPool(4) as e: e.map(lote, [(i, j) for i in range(SIZE // 512) for j in range(SIZE // 512)])
T = [q for g, _ in load('building') for q in pol(g) if q.area >= 9 and AREA.buffer(-8).contains(q.centroid)]; B = [q for q in T if q.area >= 25]; peq = [q for q in T if q.area < 25]
sh = np.arange(-7, 7.01, .5); dx, dz = np.meshgrid(sh, sh); Sc = np.zeros((len(B), dx.size), np.float32)
for i, q in enumerate(B):
    p = shapely.get_coordinates(q.exterior.segmentize(.6))[:-1]; u = (p[:, :1] + HALF + dx.ravel()) * 2; v = (p[:, 1:] + HALF + dz.ravel()) * 2
    s = Gm[np.clip(v, 0, PX // 2 - 1).astype(int), np.clip(u, 0, PX // 2 - 1).astype(int)].mean(0); Sc[i] = (s - s.mean()) / (s.std() + 1e-6) * min(len(p), 90) / 60
ce = np.array([[q.centroid.x, q.centroid.y] for q in B]); k = cKDTree(ce); dd, ix = k.query(ce, 40); D = []
for i in range(len(B)):
    m = ndimage.gaussian_filter((Sc[ix[i]] * np.exp(-(dd[i] / 90) ** 2)[:, None]).sum(0).reshape(dx.shape), 1); a = np.unravel_index(m.argmax(), m.shape); D.append((dx[a], dz[a]))
D = np.array(D); fino = []
for i in range(len(B)):
    m = ndimage.gaussian_filter(Sc[i].reshape(dx.shape) - .10 * ((dx - D[i, 0]) ** 2 + (dz - D[i, 1]) ** 2), .7); a = np.unravel_index(m.argmax(), m.shape); fino.append((float(dx[a]), float(dz[a])))
o = {chave(q): f for q, f in zip(B, fino)}
for q in peq: o[chave(q)] = [float(v) for v in np.median(D[k.query((q.centroid.x, q.centroid.y), 5)[1]], 0)]
json.dump(o, open(MED + 'desvios.json', 'w'), separators=(',', ':')); print(len(o), 'edificios; desvio p10/50/90', np.percentile(np.hypot(*np.array(fino).T), [10, 50, 90]))
