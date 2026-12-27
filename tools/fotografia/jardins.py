"""Patios, relvados, hortas e anexos dos quintais, medidos na fotografia so na zona ZONA -> jardins.json. Correr depois de solo.
patio: [cor media, contorno]; relva e terra: contorno; anexos: retangulo do telhado de telha e cor. Nada disto vem do Street View."""
from base import *
import cv2
from scipy import ndimage
from shapely import STRtree
import fidelidade
ZONA = CFG.get('jardins_zona', [-2450, -1050, -900, 750])
# telhados sem telha (chapa, fibrocimento, laje) confirmados a olho na fotografia: um ponto dentro de cada um
LISOS = [(-1803, -15), (-1784, 385), (-2258, -467), (-1661, 186), (-1590, 468), (-1539, 130), (-1660, 79), (-2160, 306), (-1887, 27), (-2247, -455), (-1713, -117), (-1816, 421), (-1562, 128), (-1839, 244), (-1892, -116), (-1419, -33)]
ARMAZEM = [[-1463.4, -504.4], [-1456.3, -505.3], [-1447.4, -482.3], [-1456.3, -479.6]]
def mascara(gs, x0, z0, n, e=4):
    t = np.zeros((n[1], n[0]), np.uint8); q = lambda r: np.round((np.array(r.coords) - [x0, z0]) * e * 16).astype(np.int32)
    for g in gs:
        for p in pol(g): cv2.fillPoly(t, [q(p.exterior)] + [q(i) for i in p.interiors], 1, shift=4)
    return t > 0
def contornos(k, x0, z0, area, eps):
    o = []; c, h = cv2.findContours(k.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if h is None: return o
    f = lambda r: cv2.approxPolyDP(r, eps * 4, True)[:, 0].astype(float) / 4 + [x0 + .125, z0 + .125]
    for i, r in enumerate(c):
        if h[0][i][3] >= 0 or cv2.contourArea(r) < area * 16: continue
        fu = []; j = h[0][i][2]
        while j >= 0:
            if cv2.contourArea(c[j]) > 6 * 16 and len(f(c[j])) > 2: fu.append(f(c[j]))
            j = h[0][j][0]
        a = f(r)
        if len(a) > 2: o += [p for p in pol(shapely.make_valid(shapely.Polygon(a, fu))) if p.area > area]
    return o
if __name__ == '__main__':
    x0, z0, x1, z1 = ZONA; n = ((x1 - x0) * 4, (z1 - z0) * 4); a, b = (x0 + HALF) * 4, (z0 + HALF) * 4; S = np.array(fotos()[b:b + n[1], a:a + n[0]]); I = np.array(infra()[b // 2:(b + n[1]) // 2, a // 2:(a + n[0]) // 2])
    T = json.load(open(MED + 'telhados.json')); A = json.load(open(MED + 'anexos.json')); casas = [g for g, _ in edificios()] + [shapely.Polygon(q['r']) for q in T if fidelidade._boa(q)]; fora = casas + [shapely.Polygon(q['r']) for q in A]; med = json.load(open(MED + 'ruas.json'))
    rs = [r.g.buffer(med.get(r.id + '|%.0f|%.0f' % tuple(r.xz[0]), [0, r.w])[1] / 2 + .4) for r in ruas()]; cx = shapely.box(*ZONA); sel = lambda gs: [g for g in gs if g.intersects(cx)]; casas, fora, rs = sel(casas), sel(fora), sel(rs); feito = mascara(fora, x0, z0, n) ; est = mascara(rs, x0, z0, n)
    L = cv2.GaussianBlur(cv2.cvtColor(S, cv2.COLOR_RGB2LAB), (0, 0), 1.1).astype(np.float32); l, u, v = L[..., 0] / 2.55, L[..., 1] - 128, L[..., 2] - 128; J = cv2.resize(cv2.GaussianBlur(I, (0, 0), .8), n, interpolation=cv2.INTER_LINEAR).astype(np.float32); nd = (J[..., 0] - J[..., 1]) / (J[..., 0] + J[..., 1] + 8); del J, L
    gr = cv2.cvtColor(S, cv2.COLOR_RGB2GRAY).astype(np.float32); mu = cv2.blur(gr, (13, 13)); sd = np.sqrt(np.maximum(cv2.blur(gr * gr, (13, 13)) - mu * mu, 0)); perto = cv2.distanceTransform((~feito).astype(np.uint8), cv2.DIST_L2, 5) < 22 * 4; livre = ~feito & ~est
    # anexos: telha a vista fora dos edificios conhecidos
    telha = livre & (u > 7.5) & (v > 4) & (l > 26) & (v < u * 1.75) & (nd < .08); telha = ndimage.binary_opening(ndimage.binary_closing(telha, iterations=2) & livre, iterations=4); lab, k = ndimage.label(telha); an = []; st = STRtree(fora)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        q = lab[sl] == i; ar = q.sum() / 16
        if not 11 < ar < 330: continue
        y, x = np.nonzero(q); h = shapely.MultiPoint(np.c_[x, y][::max(1, len(x) // 1500)]).minimum_rotated_rectangle
        if h.geom_type != 'Polygon' or ar * 16 / max(h.area, 1) < .62: continue
        c = np.array(h.exterior.coords)[:4] / 4; w = sorted((np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1])))); c += [sl[1].start / 4 + x0, sl[0].start / 4 + z0]; g = shapely.Polygon(c)
        if w[0] < 2.4 or w[1] / w[0] > 7: continue
        m_ = np.array(g.centroid.coords[0]); P = shapely.get_coordinates(g.exterior.segmentize(1)); d = (P - m_) / np.hypot(*(P - m_).T)[:, None]; val = lambda Q: np.stack([k_[np.clip(((Q[:, 1] - z0) * 4).astype(int), 0, n[1] - 1), np.clip(((Q[:, 0] - x0) * 4).astype(int), 0, n[0] - 1)] for k_ in (l * 2.55, u, v)], 1)
        nit = float(np.median(np.linalg.norm(val(P + d * .9) - val(P - d * .7), axis=1)))
        if nit < 14: continue
        s = np.median(S[sl][q], 0); an.append(dict(r=[[round(float(t), 2) for t in p] for p in c], c=[int(t) for t in s], n=round(nit)))
    tm = mascara([shapely.Polygon(q['r']) for q in an], x0, z0, n); livre &= ~tm
    veg = nd > .13; pav = livre & perto & ~veg & (nd < .07) & ((l > 60) & (v < 11) & (u < 6) | (l > 47) & (v < 4.2) & (u < 3) & (sd < 11)); pav = ndimage.binary_closing(ndimage.binary_opening(pav, iterations=3), iterations=5) & livre
    pav = ndimage.binary_opening(pav, iterations=4); rel = livre & perto & (nd > .10) & (l > 30) & (sd < 15); rel = ndimage.binary_opening(ndimage.binary_closing(rel, iterations=3) & livre & ~pav, iterations=4)
    ter = livre & perto & ~veg & ~pav & (l > 30) & (u > 3) & (v > 6) & (sd < 12); ter = ndimage.binary_opening(ndimage.binary_closing(ter, iterations=3) & livre & ~pav & ~rel, iterations=6)
    ar = lambda p: [[round(float(t), 2) for t in q] for q in list(p.exterior.coords)[:-1]]; cor = lambda p: [int(t) for t in S[int((p.representative_point().y - z0) * 4), int((p.representative_point().x - x0) * 4)]]
    P, R, H = contornos(pav, x0, z0, 9, .35), contornos(rel, x0, z0, 14, .5), contornos(ter, x0, z0, 18, .6); fu = lambda p: [ar(shapely.Polygon(i)) for i in p.interiors]
    lisos = []; resto = []
    for p in P:
        q = next((q for q in LISOS if p.buffer(1).contains(shapely.Point(q))), None); h = p.buffer(-1).buffer(1).minimum_rotated_rectangle if q else None
        if q and h.geom_type == 'Polygon' and h.area < 420: lisos.append(dict(r=ar(h)[:4], c=cor(p), n=99))
        elif not p.intersects(shapely.Polygon(ARMAZEM)): resto.append(p)
    P = resto; lisos.append(dict(r=ARMAZEM, c=[196, 186, 172], n=99)); print(len(lisos), 'telhados lisos'); an += lisos
    json.dump(dict(patio=[[cor(p), ar(p), *fu(p)] for p in P], relva=[[ar(p), *fu(p)] for p in R], terra=[[ar(p), *fu(p)] for p in H], anexos=an), open(MED + 'jardins.json', 'w'), separators=(',', ':'))
    print(len(P), 'patios', round(sum(p.area for p in P)), 'm2;', len(R), 'relvados', round(sum(p.area for p in R)), ';', len(H), 'terras', round(sum(p.area for p in H)), ';', len(an), 'anexos', round(sum(shapely.Polygon(q['r']).area for q in an)))
