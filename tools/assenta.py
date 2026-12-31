"""Pisos ligados. Os terrenos feitos a mao (parques, patios, esplanadas) sao aplanados cada um por si, e onde encostavam a rua ficava um degrau de ate 1,5 m aos dentes de serra,
mesmo por baixo do passeio e da entrada. Aqui, so nesses sitios, o alcatrao, os blocos e os passeios passam a ser uma superficie lisa que parte da altura da rua; o desnivel que sobrar fica fora do piso.
Corre depois de passeios.nivela e antes de se assentar o que quer que seja no terreno. O registo diz quantas quebras havia e quantas ficam."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, shapely
from shapely.geometry import LineString
DEGRAU, FORA, MURO = .10, 2.9, 1.7       # quebra (m, em 2 m) a partir da qual se refaz; um triangulo da malha que toque no piso tem os cantos a menos de FORA; acima de MURO o desnivel e de proposito
COTAS = 'desporto', 'estadio_canedo', 'guisande', 'estadio_lobao'       # sitios com alturas guardadas pelo proprio modulo: nao se mexe la dentro
def quebras(H, P, dentro=False):
    """Maior mudanca de inclinacao em cada ponto do piso P, em metros por 2 m; dentro=True so conta com piso dos dois lados (a berma de uma rua num talude nao e um erro)."""
    o = np.zeros(H.shape)
    for e in (0, 1):
        A = np.moveaxis(H, e, 0); p = np.moveaxis(P, e, 0); q = np.zeros(A.shape); q[1:-1] = np.where(p[1:-1] & (p[:-2] & p[2:] if dentro else p[:-2] | p[2:]), np.abs(A[:-2] - 2 * A[1:-1] + A[2:]), 0); o = np.maximum(o, np.moveaxis(q, 0, e))
    return o
def liga(m, SW, roads):
    H, nd, G = m.H, m.ndimage, m.G; decks = shapely.union_all([m.DECKS, *[l.buffer(r.w / 2 + 6) for r in roads if r.cls == 'motorway' for l in r.gp]]); O = m.locais.centro.bairros.OUTROS if m.locais.ativo(m) else []; N = O and m.locais.centro.bairros.negocios; guarda = [q.limpo().buffer(3) for q in O if q.__name__ in COTAS] + ([m.locais.centro.LOTE_P.buffer(3), shapely.Polygon([m.locais.marzido.P(f, a) for f, a in ((-1, -4), (-1, 25), (32, 25), (32, -4))]), shapely.Polygon([N.V(-1, -1), N.V(N.VL + 1, -1), N.V(N.VL + 1, N.VW + 1), N.V(-1, N.VW + 1)])] if O else []); beira = [l.buffer(35) for r in roads if r.name == 'Rua da Ribeirinha' for l in r.gp]; lombas = m.locais.centro.bairros.lobao_centro.LOMBAS if m.locais.ativo(m) else []
    fixo = m.na_grelha(shapely.union_all([decks.buffer(9), *beira, *guarda, *[LineString(q).buffer(9) for q in lombas]])); piso = shapely.union_all([m.RALL, SW]); P0 = m.na_grelha(piso); P = m.na_grelha(piso.buffer(FORA, quad_segs=3)); ix = nd.distance_transform_edt(~P0, return_distances=False, return_indices=True); P &= np.abs(H - H[tuple(ix)]) < MURO
    K = quebras(H, P0, True) > DEGRAU; K &= ~fixo; eixo = m.na_grelha(shapely.union_all([l.buffer(r.w / 2 + .1) for r in roads for l in r.gp])); perto = nd.binary_dilation(m.OBRA, iterations=4); K = K & (perto | ~eixo) | (quebras(H, P0) > 2 * DEGRAU) & perto & ~fixo & ~m.na_grelha(shapely.union_all([l.buffer(r.w / 2 + 2) for r in roads for l in r.gp]))
    lisos = [g for q in O if hasattr(q, 'lisos') for g in q.lisos(m)]
    LI = m.na_grelha(shapely.union_all(lisos)) if lisos else np.zeros_like(P); Z = P & ~fixo & nd.binary_dilation(K | LI, iterations=7)
    if not Z.any(): return
    casas = m.na_grelha(m.BU); w = np.where(eixo & ~LI, 4., np.where(m.na_grelha(SW.buffer(FORA, quad_segs=3)) & ~m.na_grelha(m.RALL), .0005, .006)); w = np.where(LI, .0008, w); w[casas & Z] = .05
    n = -np.ones(H.shape, int); n[Z] = np.arange(Z.sum()); li, co, va, bb = [], [], [], []; k = 0
    for di, dj, pe in ((1, 0, 1.), (0, 1, 1.), (1, 1, .35), (1, -1, .35)):       # segunda diferenca em quatro direcoes, so por dentro do piso
        I, J = np.nonzero(P); ok = (I >= di) & (I + di < H.shape[0]) & (J - abs(dj) >= 0) & (J + abs(dj) < H.shape[1]); I, J = I[ok], J[ok]; T = [(I - di, J - dj, 1.), (I, J, -2.), (I + di, J + dj, 1.)]; ok = P[T[0][:2]] & P[T[2][:2]] & (np.abs(H[T[0][:2]] - H[I, J]) < MURO + .2) & (np.abs(H[T[2][:2]] - H[I, J]) < MURO + .2) & (Z[T[0][:2]] | Z[I, J] | Z[T[2][:2]]); T = [(a[ok], b[ok], c) for a, b, c in T]; q = np.zeros(ok.sum())
        for a, b, c in T: v = n[a, b]; d = v >= 0; li.append(k + np.nonzero(d)[0]); co.append(v[d]); va.append(np.full(d.sum(), c * pe)); q -= np.where(d, 0, H[a, b] * c * pe)
        bb.append(q); k += len(q)
    N = int(Z.sum()); r = np.sqrt(w[Z]); li.append(k + np.arange(N)); co.append(np.arange(N)); va.append(r); bb.append(r * H[Z]); A = sp.csr_matrix((np.concatenate(va), (np.concatenate(li), np.concatenate(co))), (k + N, N)); b = np.concatenate(bb)
    x = sl.spsolve((A.T @ A).tocsc(), A.T @ b); dh = np.zeros(H.shape); dh[Z] = x - H[Z]
    # a volta do piso o terreno acompanha, sem mexer debaixo das casas nem noutros pisos
    D, ix = nd.distance_transform_edt(~Z, return_indices=True); D *= G; v = dh[tuple(ix)]; u = np.clip(1 - D / np.clip(np.abs(v) * 2.2, 4, 9), 0, 1); u = u * u * (3 - 2 * u); mexe = np.where(Z, dh, np.where(v > 0, np.minimum(u * v, np.clip((H + dh)[tuple(ix)] - D * .65 - H, 0, None)), u * v));      # a subir, so o talude preciso
    mexe[(P | fixo) & ~Z] = 0; junto = nd.binary_dilation(casas, iterations=1); mexe[junto & ~Z] = 0; velho = H.copy(); H += mexe
    # taludes: numa grelha de 2 m um desnivel alto numa beira em diagonal fica aos dentes; onde se mexeu, reparte-se por varios metros
    T = [g for q in O if hasattr(q, 'encostas') for g in q.encostas(m)]; T = m.na_grelha(shapely.union_all(T)) if T else np.zeros_like(P); R = ~P & ~fixo & ~junto & ((D < 9) & (np.abs(v) > .2) | T); gx, gz = np.gradient(H, G); R &= nd.binary_dilation(np.hypot(gx, gz) > .4, iterations=2); caixa = [slice(max(q.start - 1, 0), q.stop + 1) for q in nd.find_objects(R.astype(int))[0]] if R.any() else None
    if caixa:
        h, q = H[tuple(caixa)].copy(), R[tuple(caixa)]; f = np.array([[.05, .2, .05], [.2, 0, .2], [.05, .2, .05]])
        for _ in range(30): h = np.where(q, nd.convolve(h, f, mode='nearest'), h)
        a = np.abs(v[tuple(caixa)]) + np.where(T[tuple(caixa)], 2.5, .5); g = H[tuple(caixa)]; H[tuple(caixa)] = np.clip(h, g - a, g + a); mexe = H - velho
    m.STATS['pisos_ligados_pontos'] = N; m.log('pisos ligados: %d pontos, mexida p99 %.2f m, maior %.2f m, quebras %d -> %d' % (N, np.percentile(np.abs(dh[Z]), 99), np.abs(dh).max(), K.sum(), ((quebras(H, P0, True) > DEGRAU) & ~fixo & Z).sum()))
    for r in roads: v = np.abs(m.bil(mexe, *r.xz.T)) > .002; r.h = np.where(v & ~r.deck, m.bil(H, *r.xz.T), r.h)
