"""Ruas com largura seguida. Na 0.42, 656 das 1248 ligacoes de uma rua com ela propria mudavam a largura em mais de 30 cm, e a berma, o passeio e o muro, que a seguem, faziam um "S" em cada uma. Chamado por build_map.py e fidelidade.py.
Experimentou-se tambem alisar os eixos (folga de 30 cm): nao tirava "esses", so os mudava de sitio, e por isso o tracado fica como vem da fonte."""
import collections as C, numpy as np, shapely
def seguidas(roads):
    """Pares de trocos que sao a mesma rua a continuar em frente: [(troco, ponta, troco, ponta)]; ponta e 0 ou -1."""
    ch = lambda c: (round(float(c[0]), 1), round(float(c[1]), 1)); no = C.defaultdict(list); out = []
    for i, r in enumerate(roads):
        if r.cls in ('motorway', 'track', 'service') or r.link or len(r.xz) < 2: continue
        for a, b in ((0, 1), (-1, -2)): d = r.xz[b] - r.xz[a]; no[ch(r.xz[a])].append((i, a, d / max(np.hypot(*d), 1e-9), r))
    for L in no.values():
        ps = sorted((float(a[2] @ b[2]), i, j) for i, a in enumerate(L) for j, b in enumerate(L) if i < j and a[0] != b[0] and a[3].name == b[3].name and (a[3].name or len(L) == 2) and a[3].surf == b[3].surf and a[3].oneway == b[3].oneway); us = set()
        for c, i, j in ps:
            if c < -.7 and not us & {i, j}: us |= {i, j}; out.append((L[i][0], L[i][1], L[j][0], L[j][1]))
    return out
def larguras(m, roads, sitios):
    """A largura medida na fotografia salta de troco para troco (carros, sombras). Ao longo da mesma rua so muda onde a mudanca se aguenta umas dezenas de metros; onde ha um sitio feito a mao fica a que la estava."""
    par = seguidas(roads); viz = C.defaultdict(dict)
    for i, a, j, b in par: viz[i][a] = (j, b); viz[j][b] = (i, a)
    B = [q for g, _ in m.load('building') for q in m.polys(g) if q.area > 20]; T = shapely.STRtree(B); casa = lambda r: min((B[k].distance(r.g) for k in T.query(r.g, predicate='dwithin', distance=7)), default=9.)
    visto = set(); n = [0, 0]; degrau = lambda k: int(sum(abs(roads[i].w - roads[j].w) > k for i, _, j, _ in par)); antes = degrau(.3); P = 130.
    for i0 in sorted(viz):
        if i0 in visto: continue
        i, e = i0, 0; F = {i0}       # recua ate ao principio da rua
        while e in viz[i] and viz[i][e][0] not in F: i, k = viz[i][e]; e = -1 if k == 0 else 0; F.add(i)
        e = -1 if e == 0 else 0; cad = [i]; visto.add(i)
        while e in viz[i] and viz[i][e][0] not in visto: i, k = viz[i][e]; e = -1 if k == 0 else 0; cad.append(i); visto.add(i)
        if len(cad) < 2: continue
        R = [roads[i] for i in cad]; W = np.array([r.w for r in R]); V = np.unique(W); p = np.array([r.L * (8 if r.g.intersects(sitios) else 3 if getattr(r, 'wreal', False) else 1) for r in R]); c = p[:, None] * np.abs(W[:, None] - V) + 1e4 * ((V > W[:, None] + .05) & (V / 2 + .4 > np.array([casa(r) for r in R])[:, None])); s = P * np.abs(V[:, None] - V); D = c[0]; volta = []
        for k in range(1, len(R)): q = D[:, None] + s; volta.append(q.argmin(0)); D = q.min(0) + c[k]
        x = int(D.argmin()); w = [x]
        for q in reversed(volta): x = int(q[x]); w.append(x)
        for r, x in zip(R, reversed(w)): n[int(abs(r.w - V[x]) > .05)] += 1; r.w = float(V[x])
    m.STATS['larguras_seguidas'] = dict(degraus_antes=antes, degraus_depois=degrau(.3), trocos_mudados=n[1]); m.log('larguras seguidas:', m.STATS['larguras_seguidas'], 'de', len(par))
