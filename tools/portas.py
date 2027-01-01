"""Procura as portas que as casas e lojas do mapa ja tem, para as pessoas entrarem por elas. Escreve jogo/pessoas/portas.bin.
  python tools/portas.py [jogo/mapas/vila_maior]      depois de gerar o mapa (build_map.py ja o chama no fim); so le os blocos
Cada porta sao 8 numeros: x, y da soleira, z, normal x e z para fora da parede, largura, altura, tipo (0 desenhada na parede por casa.gdshader, 1 modelada)."""
import glob, gzip, json, os, struct, sys
import numpy as np
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def superficies(f):
    r = open(f, 'rb').read(); raw = gzip.decompress(r[4:]); hl = struct.unpack('<i', raw[:4])[0]; h = json.loads(raw[4:4 + hl]); o = 4 + hl
    for nome, nv, ni in (s[:3] for s in h['s']):
        g = lambda k, n: np.frombuffer(raw, '<f4', nv * n, o + nv * k).reshape(-1, n)
        yield nome, g(0, 3), g(12, 3), g(24, 2), g(32, 2), g(40, 4), np.frombuffer(raw, '<i4', ni, o + nv * 56).reshape(-1, 3); o += nv * 56 + ni * 4
def na_parede(V, N, UV, U2, C, T):      # as mesmas contas de casa.gdshader: porta b = 1 + numero do vao, com L / nb de largura
    p = np.round(C[T[:, 0], 1] * 255).astype(int) & 15; T = T[p > 0]; p = p[p > 0]; L = U2[T[:, 0], 0]; nb = np.minimum(15, np.floor((L - .4) / 2.7)); ok = (nb >= 1) & (p <= nb); T, p, L, nb = T[ok], p[ok], L[ok], nb[ok]
    a, b, c = (UV[T[:, k]].astype(float) for k in range(3)); q = np.c_[(p - .5) * L / nb, np.full(len(p), 1.1)]; M = np.stack([b - a, c - a], 2); d = np.linalg.det(M); ok = abs(d) > 1e-6; T, a, q, M = T[ok], a[ok], q[ok], M[ok]
    k = np.linalg.solve(M, (q - a)[..., None])[..., 0]; s = (k[:, 0] >= -1e-4) & (k[:, 1] >= -1e-4) & (k.sum(1) <= 1.0001); T, k = T[s], k[s]; A, B, D = (V[T[:, j]] for j in range(3)); P = A + (B - A) * k[:, :1] + (D - A) * k[:, 1:]; n = N[T[:, 0]]
    return np.c_[P[:, 0], P[:, 1] - 1.1, P[:, 2], n[:, 0], n[:, 2], np.full(len(P), 1.04), np.full(len(P), 2.17), np.zeros(len(P))]
def modeladas(V, N, T):      # faces direitas do tamanho de uma porta, em dois triangulos seguidos
    T = T[:len(T) // 2 * 2].reshape(-1, 6); Q = V[T]; n = N[T[:, 0]]; lo, hi = Q.min(1), Q.max(1); h = hi[:, 1] - lo[:, 1]; w = np.hypot(hi[:, 0] - lo[:, 0], hi[:, 2] - lo[:, 2]); quatro = np.array([len(set(t)) == 4 for t in T]) if len(T) else np.zeros(0, bool)
    ok = quatro & (h > 1.85) & (h < 2.5) & (w > .72) & (w < 1.5) & (abs(n[:, 1]) < .05); c = (lo + hi) / 2
    return np.c_[c[:, 0], lo[:, 1], c[:, 2], n[:, 0], n[:, 2], w, h, np.ones(len(T))][ok]
def fazer(pasta, saida=RAIZ + '/jogo/pessoas/portas.bin'):
    tam = json.load(open(pasta + '/mapa.json'))['tamanho']; tudo = []
    for f in sorted(glob.glob(pasta + '/blocos/*.bin')):
        cx, cz = map(int, os.path.basename(f)[:-4].split('_')); l = []
        for nome, V, N, UV, U2, C, T in superficies(f):
            if nome == 'fachada': l.append(na_parede(V, N, UV, U2, C, T))
            elif nome == 'detalhe': l.append(modeladas(V, N, T))
        if l: l = np.concatenate(l); l[:, 0] += cx * 256 - tam / 2 + 128; l[:, 2] += cz * 256 - tam / 2 + 128; tudo.append(l)
    P = np.concatenate(tudo); P = P[np.lexsort((P[:, 5], P[:, 7]))]; viu = {}; fica = []
    for i, p in enumerate(P):      # aro, folha e vidro da mesma porta contam uma vez
        k = (round(p[0] / 2), round(p[2] / 2)); perto = [j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in viu.get((k[0] + a, k[1] + b), [])]
        if any(np.hypot(*(P[j][[0, 2]] - p[[0, 2]])) < 1. and abs(P[j][1] - p[1]) < 1.5 for j in perto): continue
        viu.setdefault(k, []).append(i); fica.append(i)
    P = P[fica].astype('<f4'); P.tofile(saida); print('portas', len(P), 'desenhadas', int((P[:, 7] == 0).sum()), 'modeladas', int((P[:, 7] == 1).sum()))
if __name__ == '__main__': fazer(sys.argv[1] if len(sys.argv) > 1 else RAIZ + '/jogo/mapas/vila_maior')
