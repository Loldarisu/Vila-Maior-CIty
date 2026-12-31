"""A senhora que traz o cafe no Jardim Bar: velhota forte, de carrapito, oculos, casaco de malha e avental. Inventada, nao imita ninguem.
Formas arredondadas fundidas umas nas outras (campo de distancias) e passadas a malha. So com a biblioteca normal do Python; demora cerca de 1 minuto.
  python tools/build_senhora.py        escreve jogo/pessoas/senhora.glb      (depois: --import)
Metros, pes em y = 0, virada para -z, a direita dela e +x. Cada peca e um no, com a origem na articulacao: ver jogo/codigo/senhora.gd"""
import json, math, struct
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
SAI = Path(__file__).resolve().parent.parent / 'jogo/pessoas/senhora.glb'
PELE, FACE, BOCA = (.80, .60, .49), (.83, .55, .46), (.68, .36, .33)
CABELO, SOBR = (.72, .71, .70), (.55, .53, .51)
MALHA, MALHA2, BLUSA, SAIA, AVENTAL, MEIA, CHINELO = (.36, .13, .17), (.30, .10, .14), (.80, .78, .74), (.13, .15, .22), (.86, .85, .81), (.60, .46, .37), (.24, .15, .13)

def elip(c, r):
    cx, cy, cz = c; a, b, d = r; m = min(r)
    def f(x, y, z):
        x -= cx; y -= cy; z -= cz; k0 = math.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / d) ** 2); k1 = math.sqrt((x / a / a) ** 2 + (y / b / b) ** 2 + (z / d / d) ** 2); return k0 * (k0 - 1) / k1 if k1 > 1e-9 else -m
    return f
def osso(p, q, ra, rb=None):
    rb = ra if rb is None else rb; ax, ay, az = p; bx, by, bz = (q[i] - p[i] for i in range(3)); L = bx * bx + by * by + bz * bz
    def f(x, y, z): x -= ax; y -= ay; z -= az; h = min(1, max(0, (x * bx + y * by + z * bz) / L)); return math.sqrt((x - bx * h) ** 2 + (y - by * h) ** 2 + (z - bz * h) ** 2) - ra - (rb - ra) * h
    return f
def saia(x, y, z):
    t = min(1, max(0, (.95 - y) / .63)); a = math.atan2(z, x); r = .235 - .9 * max(0, y - .87) ** 1.5 * 3 + .062 * math.sin(t * 1.45) + .010 * t * t * math.sin(11 * a + 1); d = (math.hypot(x, (z - .01) / .92) - r) * .9; return max(d, y - .97, .32 - y)
def corta(f, c, n): return lambda x, y, z: max(f(x, y, z), (x - c[0]) * n[0] + (y - c[1]) * n[1] + (z - c[2]) * n[2])

def valor(ps, x, y, z):
    d = 9.
    for f, k, _ in ps:
        e = f(x, y, z)
        if k < 0: h = max(0, -k - abs(d + e)) / -k; d = max(d, -e) + h * h * -k * .25; continue      # tira
        h = max(0, k - abs(d - e)) / k if d < 9 else 0; d = min(d, e) - h * h * k * .25
    return d
def malha(ps, lo, hi, s, tinta=None):
    """surface nets numa grelha de passo s; so se olha para os blocos perto da superficie"""
    n = [int((hi[i] - lo[i]) / s) + 2 for i in range(3)]; B = 5; G = {}; P = lambda i, j, k: (lo[0] + i * s, lo[1] + j * s, lo[2] + k * s); perto = 1.9 * B * s
    for a in range(0, n[0], B):
        for b in range(0, n[1], B):
            for c in range(0, n[2], B):
                if abs(valor(ps, *P(a + B / 2, b + B / 2, c + B / 2))) > perto: continue
                for i in range(a, a + B + 1):
                    for j in range(b, b + B + 1):
                        for k in range(c, c + B + 1):
                            if (i, j, k) not in G: G[i, j, k] = valor(ps, *P(i, j, k))
    V, N, C, F, ix = [], [], [], [], {}; cant = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; ar = [(p, q) for p in range(8) for q in range(p + 1, 8) if sum(abs(cant[p][t] - cant[q][t]) for t in range(3)) == 1]
    for (i, j, k) in list(G):
        v = [G.get((i + a, j + b, k + c)) for a, b, c in cant]
        if None in v or min(v) > 0 or max(v) <= 0: continue
        m = [0., 0., 0.]; q = 0
        for a, b in ar:
            if (v[a] > 0) != (v[b] > 0): t = v[a] / (v[a] - v[b]); q += 1; m = [m[u] + cant[a][u] + (cant[b][u] - cant[a][u]) * t for u in range(3)]
        p = P(i + m[0] / q, j + m[1] / q, k + m[2] / q); e = s * .5; g = [valor(ps, *(p[u] + e * (u == w) for u in range(3))) - valor(ps, *(p[u] - e * (u == w) for u in range(3))) for w in range(3)]; L = math.hypot(*g) or 1; g = [u / L for u in g]
        ix[i, j, k] = len(V); V.append(p); N.append(g); m = [0., 0., 0.]      # a cor e a media de oito pontos a volta, para as margens nao ficarem aos degraus
        for a in cant: q = [p[u] + (a[u] - .5) * s * .9 for u in range(3)]; cor = min(((f(*q), c) for f, z, c in ps if z > 0), key=lambda t: t[0])[1]; cor = tinta(q, g, cor) if tinta else cor; m = [m[u] + cor[u] / 8 for u in range(3)]
        C.append(m)
    for (i, j, k), v in G.items():
        for u, (d, a, b) in enumerate((((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)))):
            w = G.get((i + d[0], j + d[1], k + d[2]))
            if w is None or (v > 0) == (w > 0): continue
            q = [ix.get((i - x * a[0] - y * b[0], j - x * a[1] - y * b[1], k - x * a[2] - y * b[2])) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if None in q: continue
            if v > 0: q.reverse()      # a frente olha para fora
            F += [q[0], q[1], q[2], q[0], q[2], q[3]]
    return V, N, C, F
def junta(M, o):
    n = len(M[0]); M[0].extend(o[0]); M[1].extend(o[1]); M[2].extend(o[2]); M[3].extend(i + n for i in o[3])
def toro(c, R, r, cor, eixo=0.):
    """aro dos oculos, no plano xy, rodado 'eixo' a volta de y"""
    V, N, F = [], [], []; n, m = 28, 8
    for i in range(n):
        for j in range(m):
            a, b = i * math.tau / n, j * math.tau / m; d = (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)); p = (R * math.cos(a) + r * d[0], R * math.sin(a) * .88 + r * d[1], r * d[2]); g = lambda q: (q[0] * math.cos(eixo) + q[2] * math.sin(eixo), q[1], -q[0] * math.sin(eixo) + q[2] * math.cos(eixo)); q = g(p); V.append(tuple(q[u] + c[u] for u in range(3))); N.append(g(d))
            z = lambda i, j: i % n * m + j % m; F += [z(i, j), z(i + 1, j), z(i + 1, j + 1), z(i, j), z(i + 1, j + 1), z(i, j + 1)]
    return V, N, [cor] * len(V), F
def bola(c, r, cor):
    V, N, F = [], [], []; n, m = 16, 10
    for i in range(m + 1):
        for j in range(n): a, b = i * math.pi / m, j * math.tau / n; d = (math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)); N.append(d); V.append(tuple(c[u] + r[u] * d[u] for u in range(3)))
    for i in range(m):
        for j in range(n): z = lambda i, j: i * n + j % n; F += [z(i, j), z(i, j + 1), z(i + 1, j + 1), z(i, j), z(i + 1, j + 1), z(i + 1, j)]
    return V, N, [cor] * len(V), F

def peca(nome):
    if nome == 'saia':
        def t(p, n, c):
            x, y, z = p; return AVENTAL if z < -.08 and abs(x) < .175 + .02 * (y < .9) and y > .47 else tuple(v * 1.5 for v in c) if .35 < y < .362 else c
        return malha([(saia, .02, SAIA), (elip((0, .86, .03), (.285, .16, .25)), .10, SAIA)], (-.36, .29, -.33), (.36, 1.04, .36), .012, t)
    if nome == 'tronco':      # origem na cintura, y = .92
        c = lambda y: y - .92
        ps = [(elip((0, c(.985), -.040), (.272, .200, .240)), .02, MALHA), (elip((0, c(.955), .045), (.262, .150, .222)), .06, MALHA), (elip((0, c(1.17), .012), (.220, .21, .170)), .10, MALHA), (elip((-.098, c(1.130), -.150), (.115, .108, .105)), .05, MALHA), (elip((.098, c(1.130), -.150), (.115, .108, .105)), .035, MALHA), (osso((-.165, c(1.292), .012), (.165, c(1.292), .012), .076), .09, MALHA), (elip((0, c(1.33), .055), (.12, .07, .08)), .06, MALHA), (osso((0, c(1.33), .008), (0, c(1.44), -.012), .064, .060), .025, PELE)]
        def t(p, n, c_):
            x, y, z = p; y += .92; a = abs(x)
            if c_ == PELE and y > 1.345: return PELE
            if z < -.06 and a < .175 and y < 1.045 and n[2] < -.05: return AVENTAL
            if z < -.03 and a < .012 + (y - 1.02) * .30 and y > 1.02: return PELE if y > 1.325 - .5 * a else BLUSA
            if y < .955: return MALHA2
            return MALHA2 if int((y + 2) / .021) % 2 else MALHA
        return malha(ps, (-.33, -.19, -.33), (.33, .56, .30), .0075, t)
    if nome == 'cabeca':      # origem na base do pescoco, y = 1.40
        ps = [(elip((0, .137, .005), (.080, .104, .094)), .01, PELE), (elip((-.040, .090, -.040), (.044, .041, .046)), .03, FACE), (elip((.040, .090, -.040), (.044, .041, .046)), .03, FACE), (elip((0, .040, -.034), (.064, .034, .056)), .03, PELE), (elip((0, .054, -.074), (.024, .018, .019)), .018, PELE),
              (elip((-.032, .143, -.101), (.019, .013, .016)), -.012, None), (elip((.032, .143, -.101), (.019, .013, .016)), -.012, None),
              (osso((0, .143, -.086), (0, .114, -.107), .0085, .0125), .012, PELE), (elip((-.011, .108, -.098), (.008, .007, .009)), .006, FACE), (elip((.011, .108, -.098), (.008, .007, .009)), .006, FACE)]
        for s in (-1, 1): ps += [(osso((s * .017, .1505, -.0890), (s * .047, .1470, -.0775), .0066), .006, PELE), (osso((s * .020, .1315, -.0885), (s * .044, .1310, -.0790), .0048), .006, PELE), (osso((s * .016, .1665, -.0905), (s * .047, .1650, -.0790), .0036), .003, SOBR), (elip((s * .083, .128, .008), (.010, .025, .015)), .006, FACE), (osso((0, .0775, -.0925), (s * .021, .0815, -.0840), .0046, .0030), .004, PELE)]
        ps += [(corta(elip((0, .152, .020), (.0905, .106, .094)), (0, .198, -.074), (0, -.55, -.835)), .004, CABELO), (elip((0, .212, .100), (.044, .040, .038)), .012, CABELO)]
        def t(p, n, c_):
            if c_ == CABELO: v = .90 + .12 * math.sin(p[0] * 230 + 1.5 * math.sin(p[1] * 25)) ** 2; return tuple(u * v for u in c_)
            return c_
        M = malha(ps, (-.11, -.012, -.135), (.11, .272, .155), .0040, t); aro = (.16, .11, .09)
        for s in (-1, 1): [junta(M, o) for o in (cano((0, .0795, -.0968), (s * .012, .0800, -.0942), .0034, BOCA), cano((s * .012, .0800, -.0942), (s * .0225, .0835, -.0855), .0030, BOCA), bola((s * .012, .0800, -.0942), (.0033,) * 3, BOCA), bola((s * .0225, .0835, -.0855), (.0029,) * 3, BOCA), bola((s * .032, .1405, -.0800), (.0130, .0085, .0115), (.86, .84, .80)), bola((s * .031, .1402, -.0893), (.0050, .0050, .0032), (.20, .15, .11)), bola((s * .031, .1402, -.0915), (.0024, .0024, .0016), (.02, .02, .02)), toro((s * .0335, .1385, -.1035), .0225, .0016, aro, -s * .16), cano((s * .056, .142, -.099), (s * .088, .146, -.020), .0014, aro))]
        junta(M, cano((-.011, .142, -.107), (.011, .142, -.107), .0014, aro)); return M
    if nome == 'braco': return malha([(osso((0, 0, 0), (0, -.255, 0), .069, .056), .01, MALHA)], (-.09, -.33, -.09), (.09, .09, .09), .009, lambda p, n, c: MALHA2 if int((p[1] + 2) / .021) % 2 else c)
    if nome == 'antebraco':      # do cotovelo a mao; a palma olha para +z e os dedos continuam o braco
        ps = [(osso((0, 0, 0), (0, -.19, 0), .057, .043), .01, MALHA), (osso((0, -.18, 0), (0, -.235, 0), .030, .028), .004, PELE), (elip((0, -.272, 0), (.039, .044, .019)), .02, PELE)] + [(osso((x, -.300, 0), (x * 1.05, -.300 - L, .012), .0098, .0080), .008, PELE) for x, L in ((-.027, .040), (-.009, .050), (.009, .048), (.026, .034))] + [(osso((-.030, -.255, .004), (-.047, -.298, .020), .0112, .0090), .012, PELE)]
        return malha(ps, (-.075, -.37, -.07), (.075, .07, .07), .0056, lambda p, n, c: MALHA2 if c == MALHA and (p[1] < -.182 or int((p[1] + 2) / .021) % 2) else c)
    if nome == 'perna':      # origem na anca, y = .80
        return malha([(osso((0, -.30, .01), (0, -.52, .018), .072, .064), .01, MEIA), (osso((0, -.52, .018), (0, -.735, .012), .062, .043), .05, MEIA), (elip((0, -.765, -.035), (.046, .036, .100)), .02, CHINELO)], (-.09, -.82, -.16), (.09, -.21, .11), .0095, lambda p, n, c: CHINELO if p[1] < -.755 else c)
def cano(a, b, r, cor):
    V, N, F = [], [], []; d = [b[i] - a[i] for i in range(3)]; L = math.hypot(*d); d = [v / L for v in d]; h = (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0); x = [d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]]; l = math.hypot(*x); x = [v / l for v in x]; y = [d[1] * x[2] - d[2] * x[1], d[2] * x[0] - d[0] * x[2], d[0] * x[1] - d[1] * x[0]]
    for q in (a, b):
        for j in range(8): w = j * math.tau / 8; n = [x[u] * math.cos(w) + y[u] * math.sin(w) for u in range(3)]; N.append(n); V.append([q[u] + r * n[u] for u in range(3)])
    for j in range(8): k = (j + 1) % 8; F += [j, k, 8 + k, j, 8 + k, 8 + j]
    return V, N, [cor] * 16, F

def escreve(ms):
    b = bytearray(); vis, acs, mes, nos = [], [], [], []
    def dados(v, fmt, tipo, comp, alvo):
        while len(b) % 4: b.append(0)
        o = len(b); lin = [x for t in v for x in t] if tipo != 'SCALAR' else v; b.extend(struct.pack(f'<{len(lin)}{fmt}', *lin)); vis.append(dict(buffer=0, byteOffset=o, byteLength=len(b) - o, target=alvo)); a = dict(bufferView=len(vis) - 1, componentType=comp, count=len(v), type=tipo)
        if tipo == 'VEC3': a.update(min=[min(t[i] for t in v) for i in range(3)], max=[max(t[i] for t in v) for i in range(3)])
        acs.append(a); return len(acs) - 1
    for nome, (V, N, C, F) in ms: mes.append(dict(name=nome, primitives=[dict(attributes=dict(POSITION=dados(V, 'f', 'VEC3', 5126, 34962), NORMAL=dados(N, 'f', 'VEC3', 5126, 34962), COLOR_0=dados(C, 'f', 'VEC3', 5126, 34962)), indices=dados(F, 'I', 'SCALAR', 5125, 34963))])); nos.append(dict(name=nome, mesh=len(mes) - 1)); print('%-10s %6d triangulos' % (nome, len(F) // 3))
    while len(b) % 4: b.append(0)
    j = json.dumps(dict(asset=dict(version='2.0', generator='build_senhora.py'), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=mes, accessors=acs, bufferViews=vis, buffers=[dict(byteLength=len(b))])).encode(); j += b' ' * (-len(j) % 4)
    SAI.parent.mkdir(exist_ok=True); SAI.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + bytes(b)); print(SAI.stat().st_size // 1024, 'KB')
if __name__ == '__main__':
    PS = ['saia', 'tronco', 'cabeca', 'braco', 'antebraco', 'perna']
    with ProcessPoolExecutor(4) as ex: escreve(list(zip(PS, ex.map(peca, PS))))
