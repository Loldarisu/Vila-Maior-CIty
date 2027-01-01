"""Ruas direitas: largura seguida e eixos sem tremor (fim de 2026: 560 de 905 cruzamentos mudavam a largura da mesma rua em mais de 30 cm, 231 em mais de 1,5 m, e a berma, o passeio e o muro faziam um "S" em cada um).
O tracado da fonte foi clicado ponto a ponto sobre a fotografia, com erros de uns palmos, e cada rua era depois encostada ao meio da faixa: a berma, o passeio e o muro, que seguem o eixo, saiam aos "S".
Aqui todas as ruas se ajeitam ao mesmo tempo: o tracado menos dobrado possivel sem sair de uma folga a volta do que estava. Uma curva verdadeira tem metros de flecha e fica; um tremor de palmos desaparece. Os cruzamentos mexem-se em conjunto."""
import collections as C, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl, shapely
from shapely.geometry import LineString
FOLGA, SITIO = .3, .1       # quanto um eixo se pode mexer (m): em geral, e junto aos sitios feitos a mao, medidos a partir da rua
CLASSES = 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street', 'service', 'unknown', 'pedestrian'
def _esses(R):
    """Quantas vezes uma rua vira para um lado e logo a seguir para o outro, com menos de 14 graus."""
    n = 0
    for r in R:
        if len(r.xz) < 4: continue
        h = np.unwrap(np.arctan2(*np.diff(r.xz, axis=0).T[::-1])); k = np.degrees(np.diff(h)); g = []; i = 0
        while i < len(k):
            j = i
            while j + 1 < len(k) and np.sign(k[j + 1]) == np.sign(k[i]): j += 1
            g.append((k[i:j + 1].sum(), r.t[i + 1], r.t[j + 1])); i = j + 1
        g = [q for q in g if abs(q[0]) > 3]; n += sum(b[1] - a[2] < 30 and a[0] * b[0] < 0 and min(abs(a[0]), abs(b[0])) < 14 for a, b in zip(g[:-1], g[1:]))
    return int(n)
def eixos(m, roads, sitios):
    ch = lambda c: (round(float(c[0]), 1), round(float(c[1]), 1)); no = {}; P = []; mexe = []; R = [r for r in roads if r.cls in CLASSES and not r.link and not getattr(r, 'nivel', False) and getattr(r, 'cola', None) is None and len(r.xz) > 1 and not (r.lv != 0).any()]; rs = {id(r) for r in R}
    for r in roads:
        r._i = []
        for c in r.xz:
            k = ch(c)
            if k not in no: no[k] = len(P); P.append(c); mexe.append(True)
            r._i.append(no[k])
            if id(r) not in rs: mexe[no[k]] = False
    P = np.array(P); mexe = np.array(mexe); n = len(P); li, co, va = [], [], []; k = 0
    def tres(a, b, c, peso=1.):
        nonlocal k
        u, v = np.hypot(*(P[b] - P[a])), np.hypot(*(P[c] - P[b]))
        if min(u, v) < .3: return
        q = peso * np.sqrt(2 / (u + v)); li.extend((k, k, k)); co.extend((a, b, c)); va.extend((q / u, -q * (1 / u + 1 / v), q / v)); k += 1
    pontas = C.defaultdict(list)
    for r in R:
        for i in range(1, len(r._i) - 1): tres(*r._i[i - 1:i + 2])
        for i, j in ((0, 1), (-1, -2)): d = P[r._i[j]] - P[r._i[i]]; pontas[r._i[i]].append((r, r._i[j], d / max(np.hypot(*d), 1e-9)))
    for v, L in pontas.items():       # a rua que segue em frente num cruzamento conta como uma so
        ps = sorted((float(a[2] @ b[2]) - .3 * (a[0].cls == b[0].cls) - .3 * (bool(a[0].name) and a[0].name == b[0].name), i, j) for i, a in enumerate(L) for j, b in enumerate(L) if i < j and a[1] != b[1]); us = set()
        for c, i, j in ps:
            if float(L[i][2] @ L[j][2]) < -.85 and not us & {i, j}: us |= {i, j}; tres(L[i][1], v, L[j][1])
    S = shapely.intersects_xy(sitios, P[:, 0], P[:, 1]) if not sitios.is_empty else np.zeros(n, bool); folga = np.where(S, SITIO, FOLGA); larg = np.full(n, 9.)
    for r in R: larg[r._i] = np.minimum(larg[r._i], r.w)
    folga = np.minimum(folga, np.where(larg < 4, .35, 9)); A = sp.csr_matrix((va, (li, co)), (k, n)); E = (A.T @ A).tocsc(); w = np.full(n, 2e-5); w[~mexe] = 1e3; X = P.copy(); antes = _esses(R)
    for _ in range(14):
        X = np.c_[tuple(sl.spsolve(E + sp.diags(w, format='csc'), w * P[:, e]) for e in (0, 1))]; d = np.hypot(*(X - P).T); w = np.where(mexe, np.clip(w * np.clip(d / (folga * .9), .55, 4) ** 1.6, 2e-5, 50), w)
    v = X - P; d = np.hypot(*v.T); v *= np.minimum(1, folga / np.maximum(d, 1e-9))[:, None]; X = P + np.where(mexe[:, None], v, 0)
    for r in R:
        r.xz = X[r._i].copy(); r.g = LineString(r.xz); t = np.r_[0, np.cumsum(np.hypot(*np.diff(r.xz, axis=0).T))]; f = r.t / r.L; r.fix = {round(float(np.interp(q, f, t / t[-1])), 6) for q in r.fix}; r.t = t; r.L = float(t[-1])
    d = np.hypot(*(X - P).T)[mexe]; m.STATS['eixos_sem_tremor'] = dict(antes=antes, depois=_esses(R), desvio_medio_m=round(float(d.mean()), 2)); m.log('eixos sem tremor:', m.STATS['eixos_sem_tremor'], 'desvio p95 %.2f m' % np.percentile(d, 95))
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
    visto = set(); n = [0, 0]; degrau = lambda k: int(sum(abs(roads[i].w - roads[j].w) > k for i, _, j, _ in par)); antes = degrau(.3); P = .5 * 90
    for i0 in sorted(viz):
        if i0 in visto: continue
        i, e = i0, 0; F = {i0}       # recua ate ao principio da rua
        while e in viz[i] and viz[i][e][0] not in F: i, k = viz[i][e]; e = -1 if k == 0 else 0; F.add(i)
        e = -1 if e == 0 else 0; cad = [i]; visto.add(i)
        while e in viz[i] and viz[i][e][0] not in visto: i, k = viz[i][e]; e = -1 if k == 0 else 0; cad.append(i); visto.add(i)
        if len(cad) < 2: continue
        R = [roads[i] for i in cad]; W = np.array([r.w for r in R]); V = np.unique(W); p = np.array([r.L * (30 if r.g.intersects(sitios) else 3 if getattr(r, 'wreal', False) else 1) for r in R]); c = p[:, None] * np.abs(W[:, None] - V) + 1e4 * ((V > W[:, None] + .05) & (V / 2 + .4 > np.array([casa(r) for r in R])[:, None])); s = P * np.abs(V[:, None] - V); D = c[0]; volta = []
        for k in range(1, len(R)): q = D[:, None] + s; volta.append(q.argmin(0)); D = q.min(0) + c[k]
        x = int(D.argmin()); w = [x]
        for q in reversed(volta): x = int(q[x]); w.append(x)
        for r, x in zip(R, reversed(w)): n[int(abs(r.w - V[x]) > .05)] += 1; r.w = float(V[x])
    m.STATS['larguras_seguidas'] = dict(degraus_antes=antes, degraus_depois=degrau(.3), trocos_mudados=n[1]); m.log('larguras seguidas:', m.STATS['larguras_seguidas'], 'de', len(par))
