"""Passadeiras vistas na fotografia na zona de detalhe: riscas brancas paralelas a rua, com cerca de 1 m de periodo -> passadeiras.json (x, z).
VER=imagem.jpg mostra os recortes: ha falsos (tracejados e bermas), por isso a lista e revista a olho antes de gerar o mapa."""
from base import *
from scipy import ndimage
M = fotos(); med = json.load(open(MED + 'ruas.json')); zx, zz, zr = CFG.get('detalhe_zona', [0, 0, HALF]); zr = min(zr, 1300); G_ = lambda x, z: M[np.clip(((z + HALF) * 4).astype(int), 0, PX - 1), np.clip(((x + HALF) * 4).astype(int), 0, PX - 1)].astype(np.float32).mean(-1); res = []
for r in ruas():
    if r.surf == 3 or r.cls in ('motorway', 'track') or r.L < 10 or np.hypot(*(r.xz.mean(0) - [zx, zz])) > zr + 300: continue
    q = med.get(r.id + '|%.0f|%.0f' % tuple(r.xz[0])); w = q[1] if q else r.w; d = (q[3] if q and len(q) > 3 and q[0] >= 2 and q[2] < 3 else 0)
    if w < 4.4: continue
    s = np.arange(3, r.L - 3, .5); P = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None] + 1e-9; N_ = np.c_[-T[:, 1], T[:, 0]]; o = np.arange(-w / 2 + .3, w / 2 - .3, .125)
    if len(o) < 24: continue
    V = np.stack([G_(P[:, 0] + N_[:, 0] * (o_ + d), P[:, 1] + N_[:, 1] * (o_ + d)) for o_ in o], 1); V = ndimage.uniform_filter1d(V, 5, axis=0); V = V - ndimage.uniform_filter1d(V, 13, axis=1); f = np.arange(len(o)) * .125
    E = np.max([np.abs((V * np.exp(-2j * np.pi * f / p)).mean(1)) for p in (.8, .9, 1., 1.1, 1.2)], 0); tot = V.std(1) + 3; k = E / tot * np.sqrt(2); nota = ndimage.uniform_filter1d(k * np.minimum(E, 14), 5)
    for i in np.nonzero((nota == ndimage.maximum_filter1d(nota, 25)) & (nota > float(os.environ.get('CORTE', 4.5))))[0]:
        p = P[i] + N_[i] * d
        if np.hypot(*(p - [zx, zz])) < zr and all(np.hypot(*(p - a[:2])) > 9 for a in res): res.append([*p, float(nota[i]), math.degrees(math.atan2(*T[i]))])
res.sort(key=lambda a: -a[2]); json.dump([[round(float(v), 1) for v in a[:3]] for a in res], open(MED + 'passadeiras.json', 'w')); print(len(res), [round(a[2], 1) for a in res])
if os.environ.get('VER'):
    n = min(len(res), 60); O = Image.new('RGB', (1500, 150 * ((n + 9) // 10)))
    for k, a in enumerate(res[:n]): u, v = int((a[0] + HALF - 9.4) * 4), int((a[1] + HALF - 9.4) * 4); O.paste(Image.fromarray(np.asarray(M[v:v + 75, u:u + 75])).resize((148, 148)), (k % 10 * 150, k // 10 * 150))
    O.save(os.environ['VER'])
