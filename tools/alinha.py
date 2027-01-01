"""Ruas com largura seguida. Na 0.42, 656 das 1248 ligacoes de uma rua com ela propria mudavam a largura em mais de 30 cm, e a berma, o passeio e o muro, que a seguem, faziam um "S" em cada uma. Chamado por build_map.py e fidelidade.py.
Experimentou-se tambem alisar os eixos (folga de 30 cm): nao tirava "esses", so os mudava de sitio, e por isso o tracado fica como vem da fonte."""
import collections as C, numpy as np, shapely, shapely.ops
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
def cortes(m, roads):
    """Uma rua larga que acaba noutra mais estreita passava para o outro lado dela: a ponta redonda fazia uma barriga na berma em frente, e o passeio e o muro faziam um "S" em cada entroncamento. Devolve {troco: zona que ele nao pode ocupar}."""
    no = C.defaultdict(list); out = {}
    for i, r in enumerate(roads):
        if r.cls == 'track' or len(r.xz) < 2: continue
        for a in range(len(r.v)): no[r.v[a]].append((i, a))
    dire = lambda r, a, d: (lambda s: np.array([np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]) - r.xz[a])(float(np.clip(r.t[a] + d, 0, r.t[-1])))
    for i, r in enumerate(roads):
        if r.cls in ('motorway', 'track') or r.link or len(r.xz) < 2: continue
        for e in (0, len(r.xz) - 1):
            if r.deck[e]: continue
            p = r.xz[e]; D = r.w / 2 + 8; ramo = dire(r, e, 6 if e == 0 else -6); viz = [(roads[j], a) for j, a in no[r.v[e]] if not (j == i and a == e)]; melhor = None
            for o, a in viz:       # a rua que segue em frente: o meio de um troco, ou dois que se continuam
                if 0 < a < len(o.xz) - 1: c = [dire(o, a, -D), dire(o, a, 0), dire(o, a, D)]; w = o.w; k = shapely.ops.substring(o.g, max(o.t[a] - D, 0) * o.g.length / o.L, min(o.t[a] + D, o.L) * o.g.length / o.L)
                else:
                    f = lambda q, b, d: dire(q, b, d if b == 0 else -d); u = f(o, a, 6); w = None
                    for q, b in viz:
                        if q is o or 0 < b < len(q.xz) - 1: continue
                        v = f(q, b, 6)
                        if u @ v < -.85 * np.hypot(*u) * np.hypot(*v) and np.hypot(*u) > 2 and np.hypot(*v) > 2: w = min(o.w, q.w); k = shapely.LineString(np.vstack([[p + f(o, a, d) for d in np.linspace(D, 1, 6)], [p], [p + f(q, b, d) for d in np.linspace(1, D, 6)]]))
                    if w is None: continue
                if k.length > D and (melhor is None or w > melhor[0]): melhor = (w, k)
            if melhor is None or r.w < melhor[0] + .05: continue
            k = melhor[1]; c = np.array(k.coords); s = k.project(shapely.Point(p)); t = np.array(k.interpolate(min(s + 2, k.length)).coords[0]) - np.array(k.interpolate(max(s - 2, 0)).coords[0]); z = t[0] * ramo[1] - t[1] * ramo[0]
            if abs(z) < .35 * np.hypot(*t) * np.hypot(*ramo): continue       # quase na mesma direcao: e uma bifurcacao
            i0, i1 = (np.array(k.interpolate(float(np.clip(s + d, 0, k.length))).coords[0]) - p for d in (-6, 6))
            if i0 @ i1 > -.9 * np.hypot(*i0) * np.hypot(*i1): continue       # a rua que segue dobra ali mais de 25 graus: a largura a mais serve para virar
            g = k.buffer((-1 if z > 0 else 1) * (r.w / 2 + 4), single_sided=True)
            out[i] = g if i not in out else shapely.union_all([out[i], g])
    m.STATS['entroncamentos_acertados'] = len(out); m.log('entroncamentos acertados:', len(out)); return out
