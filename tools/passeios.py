"""Passeios direitos. Os passeios assentam na malha do terreno (pontos de 2 em 2 m); como o talude comecava logo a .9 m da berma, um passeio de 1.2 m apanhava pontos do talude
e ficava torcido e aos altos e baixos (ate 25 cm em 4 m). Aqui todos os pontos da malha que tocam num passeio ficam a altura da berma da estrada ao lado, e o talude so comeca depois.
Corre depois de escolhidos os passeios e antes de se assentar o que quer que seja no terreno."""
import numpy as np, shapely
from shapely.strtree import STRtree
FORA = 2.9       # um triangulo da malha (2 x 2 m) que toque no passeio tem os cantos a menos disto
def nivela(m, SW, feito):
    """feito = pontos da malha ja mexidos pelas obras feitas a mao (pracas, pontes, ribeiros): ai manda a obra."""
    H, G = m.H, m.G; nd = m.ndimage
    if SW.is_empty: return
    pav = m.na_grelha(m.RALL); perto = m.na_grelha(SW.buffer(FORA, quad_segs=3))
    rente = m.na_grelha(m.RALL.buffer(2.4, quad_segs=3)); ii, jj = np.nonzero(perto & ~pav & (~feito | rente)); P = np.c_[jj * G + m.X0, ii * G + m.Z0]
    # berma mais proxima: so conta a que tem passeio
    bs = []
    for r in m.roads:
        for l in r.gp: bs.append((l, r.w / 2))
    T = STRtree([l for l, _ in bs]); W = np.array([w for _, w in bs]); a, b = T.query(shapely.points(P), predicate='dwithin', distance=14.); L = np.array([l for l, _ in bs], object)
    pt = shapely.points(P[a]); s = shapely.line_locate_point(L[b], pt); c = shapely.get_coordinates(shapely.line_interpolate_point(L[b], s)); d = np.hypot(*(P[a] - c).T); e = np.maximum(d - W[b], 0)
    h = m.bil(H, *(c + (P[a] - c) * (np.minimum(W[b] - .4, d) / np.maximum(d, 1e-6))[:, None]).T)       # altura do alcatrao mesmo antes da berma
    w = np.exp(-e / .8) / (e + .3) + 1e-12; soma = np.bincount(a, w, len(P)); ok = soma > 1e-9; alvo = np.bincount(a, w * h, len(P)) / np.maximum(soma, 1e-9); ii, jj, alvo = ii[ok], jj[ok], alvo[ok]
    q = ~feito[ii, jj] | (np.abs(alvo - H[ii, jj]) < .7); ii, jj, alvo = ii[q], jj[q], alvo[q]       # rente a rua, a obra so ganha se o desnivel for de proposito
    A = H.copy(); A[ii, jj] = alvo; M = np.zeros_like(pav); M[ii, jj] = True
    B = pav | M; f = B.astype(float)       # tira os saltos onde muda a berma mais proxima, sem mexer no alcatrao
    for _ in range(3): q = nd.gaussian_filter(np.where(B, A, 0), .8) / np.maximum(nd.gaussian_filter(f, .8), 1e-6); A = np.where(M, q, A)
    dh = np.where(M, A - H, 0.); D, ix = nd.distance_transform_edt(~M, return_indices=True); D *= G; v = dh[tuple(ix)]; alc = np.clip(np.abs(v) * 1.9, 4, 26); u = np.clip(1 - D / alc, 0, 1); u = u * u * (3 - 2 * u)
    est = nd.distance_transform_edt(~(pav | feito)) * G; u *= np.where(M, 1, np.clip((est - 1) / 5, 0, 1)); mexe = u * v; mexe[(pav | feito) & ~M] = 0; H += mexe
    m.STATS['passeios_nivelados_pontos'] = int(M.sum()); m.log('passeios nivelados: %d pontos, mexida media %.2f m, p99 %.2f m, maior %.2f m' % (M.sum(), np.abs(dh[M]).mean(), np.percentile(np.r_[0, np.abs(dh[M])], 99), np.abs(dh).max()))
