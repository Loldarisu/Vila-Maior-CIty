"""Pormenores das ruas para build_map.py: fachadas, telhados, muros, portoes, sinais, placas de rua e mobiliario urbano.
Recebe sempre o proprio build_map (m), para usar as mesmas funcoes de terreno e os mesmos blocos.
Usa geradores aleatorios proprios, por edificio ou por rua: nao altera a sequencia do mapa (arvores, alturas, provas)."""
import json, math, sys, zlib, collections as C
import numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString, box
from PIL import Image, ImageDraw, ImageFont
import letras, muros

PISO, VAO = 2.95, 2.7
DESVIO = np.array(json.load(open(sys.argv[1], encoding='utf-8')).get('locais_centro_m', [0, 0]), float)       # centro dos locais feitos a mao, quando nao e o centro do mapa
def sitio(*p): return np.array(p, float) + DESVIO
GRANITO, BRANCO, INOX = (.60, .58, .54), (.86, .85, .82), (.55, .56, .57)

# ---------------------------------------------------------------- numeros iguais aos do shader edificio.gdshader
def _mistura(a):
    a &= 0xffffffff
    for _ in range(2): a = ((a ^ (a >> 16)) * 0x45d9f3b) & 0xffffffff
    return a ^ (a >> 16)
def sorte(s, b, f, k): return (_mistura(_mistura(_mistura(s * 7 + k) + b) + f) & 0xffff) / 65536
def cod(*b): return tuple((v + .25) / 255 for v in b)
def vaos(L): return min(15, max(0, int(math.floor((L - .4) / VAO))))
def tipo_vao(s, parede, b, fl, porta, garagem, v0, vn, lateral, montra):
    """0 janela, 1 porta, 2 garagem, 3 porta de varanda, 4 janela pequena, 5 montra, 9 parede. Copia exacta da funcao vao() do shader."""
    if fl == 0:
        if porta == b + 1: return 1
        if garagem == b + 1: return 2
        if montra: return 5
    k = sorte(s, b + parede * 31, fl, 1)
    if fl > 0 and v0 <= b < v0 + vn: return 3
    if lateral: return 0 if k < .42 else 4 if k < .62 else 9
    return 4 if k < .10 else 9 if k > .90 else 0

# ---------------------------------------------------------------- pecas
class Ref:
    """Referencial de uma parede: u ao longo, v para cima, o para fora."""
    def __init__(s, a, b, y):
        s.a = np.asarray(a, float); d = np.asarray(b, float) - s.a; s.L = float(np.hypot(*d)); s.t = d / s.L; s.n = np.array([-s.t[1], s.t[0]]); s.y = y
    def p(s, u, v, o): q = s.a + s.t * u + s.n * o; return (q[0], s.y + v, q[1])
    def d3(s, u, v, o): q = s.t * u + s.n * o; return np.array([q[0], v, q[1]])
def caixa(B, r, u0, u1, v0, v1, o0, o1, cor, brilho=0., faces='fcbed'):
    """Caixa no referencial da parede. faces: f frente, t tras, c cima, b baixo, e esquerda, d direita."""
    P = r.p; col = (*cor, brilho); F = {'f': ((u0, v0, o1), (u1, v0, o1), (u1, v1, o1), (u0, v1, o1), (0, 0, 1)), 't': ((u1, v0, o0), (u0, v0, o0), (u0, v1, o0), (u1, v1, o0), (0, 0, -1)), 'c': ((u0, v1, o1), (u1, v1, o1), (u1, v1, o0), (u0, v1, o0), (0, 1, 0)),
        'b': ((u0, v0, o0), (u1, v0, o0), (u1, v0, o1), (u0, v0, o1), (0, -1, 0)), 'e': ((u0, v0, o0), (u0, v0, o1), (u0, v1, o1), (u0, v1, o0), (-1, 0, 0)), 'd': ((u1, v0, o1), (u1, v0, o0), (u1, v1, o0), (u1, v1, o1), (1, 0, 0))}
    for f in faces:
        q = F[f]; pts = [P(*c) for c in q[:4]]; face(B, pts, r.d3(*q[4]), col)
def face(B, pts, n, col, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """Quadrilatero com a frente virada para n, seja qual for a ordem dos pontos."""
    p = np.asarray(pts, float); n = np.asarray(n, float); f = np.cross(p[2] - p[0], p[1] - p[0]) @ n > 0
    B.add(p, n / (np.linalg.norm(n) + 1e-9), uv, 0, col, [0, 1, 2, 0, 2, 3] if f else [0, 2, 1, 0, 3, 2])
def tubo(B, x, z, y0, y1, r, cor, brilho=.6, n=6):
    a = np.arange(n) * 2 * math.pi / n
    for i in range(n):
        j = (i + 1) % n; q = lambda k, y: (x + r * math.cos(a[k]), y, z + r * math.sin(a[k])); w = a[i] + math.pi / n
        face(B, (q(i, y0), q(j, y0), q(j, y1), q(i, y1)), (math.cos(w), 0, math.sin(w)), (*cor, brilho))
def quadro(B, c, ang, w, h, cel, cor=(1, 1, 1, 1)):
    """Placa vertical virada para (sin ang, cos ang) com a celula cel=(u0,v0,u1,v1) do atlas."""
    n = np.array([math.sin(ang), 0, math.cos(ang)]); t = np.array([n[2], 0, -n[0]]); c = np.asarray(c, float); up = np.array([0, h / 2, 0]); u0, v0, u1, v1 = cel
    face(B, (c - t * w / 2 - up, c + t * w / 2 - up, c + t * w / 2 + up, c - t * w / 2 + up), n, cor, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))

# ---------------------------------------------------------------- casas
def plano_casa(m, i, ring, sb, piso_n, loja, edge_f):
    """Escolhe material, cores, porta, garagem e varanda. Devolve um dicionario usado nas paredes e nos pormenores."""
    r = np.random.default_rng([11, m.NUM[i]]); c = np.asarray(ring); L = [math.dist(a, b) for a, b in zip(c, np.roll(c, -1, 0))]
    dist = [edge_f.distance(Point((a + b) / 2)) for a, b in zip(c, np.roll(c, -1, 0))]
    boas = [k for k in range(len(c)) if L[k] > 3.4]; fr = min(boas, key=lambda k: dist[k]) if boas else -1
    k = r.random(); mat = 1 if k < .11 else 2 if k < .27 else 3 if k < .36 else 4 if k < .39 else 5 if k < .60 else 0      # 0 reboco 1 pedra 2 azulejo 3 dois tons 4 tijolo por acabar 5 moderna
    if loja and mat in (1, 4): mat = 0
    pal = int(r.choice(16, p=np.array([14, 14, 9, 8, 7, 5, 5, 4, 5, 4, 6, 5, 4, 4, 3, 3]) / 100)) if mat != 5 else int(r.choice([0, 1, 0, 1, 1, 6, 9, 13]))
    p = dict(r=r, mat=mat, pal=pal, frente=fr, dist=dist, L=L, porta=0, garagem=0, v0=0, vn=0, montra=bool(loja), n=piso_n, sb=sb, loja=loja)
    if fr >= 0:
        nb = vaos(L[fr]); od = list(r.permutation(nb))
        if nb: p['porta'] = int(od.pop()) + 1
        if od and not loja and L[fr] / nb > 2.75 and r.random() < .55: p['garagem'] = int(od.pop()) + 1
        if piso_n > 1 and nb > 1 and r.random() < .62: p['vn'] = int(min(nb, r.integers(1, 4) if r.random() < .6 else nb)); p['v0'] = int(r.integers(0, nb - p['vn'] + 1))
    if i in getattr(m, 'letreiro', {}): p['vn'] = 0       # a varanda tapava o nome da loja
    p['ferro'] = [(.05, .05, .055), (.05, .05, .055), (.80, .80, .78), (.06, .16, .09), (.22, .10, .06)][int(r.integers(5))]; p['guarda'] = r.random() < .68
    return m.vistas.plano(m, i, p)
def cor_parede(p, k):
    fr = k == p['frente']; lat = 0 if fr else 1
    return cod(p['pal'] % 128 + 16 * p['mat'] + p['pal'] // 128 * 128, (p['porta'] + 16 * p['garagem']) if fr else 0, (p['v0'] + 16 * p['vn']) if fr else 0), lat, int(fr and p['montra'])
def paredes(m, B, ring, y0, eave, p, base):
    c = np.asarray(ring); H = eave - base
    for k, (a, b) in enumerate(zip(c, np.roll(c, -1, 0))):
        L = p['L'][k]
        if L < .05: continue
        f = (L * 20 + .5) % 1; Lc = L + (.004 if f < .06 else -.004 if f > .94 else 0)      # longe do arredondamento: o jogo tem de chegar ao mesmo numero de parede
        r = Ref(a, b, base); (c1, c2, c3), lat, mon = cor_parede(p, k); n = np.array([r.n[0], 0, r.n[1]])
        B['fachada'].quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], eave, a[1]), (b[0], eave, b[1]), n, uv=((L, y0 - base), (0, y0 - base), (0, H), (L, H)), u2=(Lc, H + 100 * (lat + 2 * mon)), col=(c1, c2, c3, (p['sb'] + .25) / 255))
        if p['dist'][k] < 45 and L > 1.2 and m.detalhado(*a): pormenores(m, B, r, Lc, H, p, k, lat, mon)
def _chao(m, r, us, o, v): return min([v, *(float(m.bil(m.H, x, z)) - y - .08 for x, y, z in (r.p(u, 0, o) for u in us))])      # o degrau e o tubo da chuva chegam ao chao, mesmo onde o terreno desce
def pormenores(m, B, r, Lc, H, p, k, lat, mon):
    D = B['detalhe']; rr = p['r']; fr = k == p['frente']; nb = vaos(Lc); wid = int(math.floor(Lc * 20 + .5)); s = p['sb']; mat = p['mat']; peito = GRANITO if mat in (0, 1, 2) and sorte(s, 0, 0, 2) < .7 else BRANCO
    if nb and H > 2:
        bw = Lc / nb
        for fl in range(int((H + .35) / PISO)):
            for b in range(nb):
                t = tipo_vao(s, wid, b, fl, p['porta'] if fr else 0, p['garagem'] if fr else 0, p['v0'] if fr else 0, p['vn'] if fr else 0, lat, mon); u = (b + .5) * bw; v = fl * PISO
                if t == 0: caixa(D, r, u - .74, u + .74, v + .875, v + .94, -.02, .075, peito, 0, 'fcb')
                if t == 4: caixa(D, r, u - .36, u + .36, v + 1.36, v + 1.41, -.02, .06, peito, 0, 'fcb')
                if t == 1:
                    caixa(D, r, u - .8, u + .8, _chao(m, r, (u - .8, u + .8), .42, -.6), .02, 0, .42, GRANITO, 0, 'fced')
                    if p['vn'] == 0 and rr.random() < .55 and not mon: caixa(D, r, u - .95, u + .95, 2.42, 2.54, 0, .85, BRANCO, 0, 'fcbed')
                    caixa(D, r, u + .74, u + .83, 1.82, 1.98, 0, .10, (.30, .30, .30), .2, 'fced')      # candeeiro da porta
    if fr:
        for u in ((.12,), (r.L - .12,), (.12, r.L - .12))[int(rr.integers(3))]: caixa(D, r, u - .04, u + .04, _chao(m, r, (u,), .09, -.3), H - .1, .01, .09, BRANCO if mat != 5 else (.35, .36, .37), .1, 'fed')
        if p['vn'] and H > 5: varanda(B, r, Lc / nb * p['v0'] + .25, Lc / nb * (p['v0'] + p['vn']) - .25, PISO, p)
        if mon: toldo(D, r, rr, H)
        elif rr.random() < .6: caixa(D, r, *(lambda u: (u, u + .32))(min(r.L - .6, .5)), 1.1, 1.55, 0, .09, (.62, .63, .62), .1, 'fced')      # contador da luz
    elif rr.random() < .16 and H > 2.8:      # ar condicionado
        u = rr.uniform(.6, max(.7, r.L - 1.6)); v = (H - 3.2 if H > 5 else 0) + 2.25; caixa(D, r, u, u + .82, v, v + .56, .06, .36, (.80, .80, .78), 0, 'fcbed'); caixa(D, r, u + .08, u + .55, v + .06, v + .5, .3, .368, (.16, .16, .17), 0, 'f')
def varanda(B, r, u0, u1, v, p):
    D = B['detalhe']; o = 1.15; caixa(D, r, u0, u1, v - .19, v - .02, 0, o, BRANCO, 0, 'fcbed')
    if p['guarda']:
        for a, b in (((u0 + .04, o - .05), (u1 - .04, o - .05)), ((u0 + .04, 0), (u0 + .04, o - .05)), ((u1 - .04, o - .05), (u1 - .04, 0))):
            l = math.dist(a, b); q = [r.p(a[0], v, a[1]), r.p(b[0], v, b[1]), r.p(b[0], v + 1, b[1]), r.p(a[0], v + 1, a[1])]; face(B['grade'], q, r.d3(0, 0, 1), (*p['ferro'], 1), ((0, 0), (l, 0), (l, 1), (0, 1)))
    else:
        for a in ((u0, u1, o - .12, o), (u0, u0 + .12, 0, o - .12), (u1 - .12, u1, 0, o - .12)): caixa(D, r, a[0], a[1], v - .02, v + .92, a[2], a[3], BRANCO, 0, 'ftced')
        caixa(D, r, u0 - .03, u1 + .03, v + .92, v + .97, o - .16, o + .03, GRANITO, 0, 'ftcbed')
def toldo(D, r, rr, H):
    c = [(.50, .07, .06), (.07, .22, .12), (.08, .16, .36), (.62, .56, .44)][int(rr.integers(4))]; w = min(r.L - .5, 6.5); u0 = (r.L - w) / 2; v = 2.42
    q = [r.p(u0, v, .05), r.p(u0 + w, v, .05), r.p(u0 + w, v - .38, 1.15), r.p(u0, v - .38, 1.15)]
    face(D, q, r.d3(0, 1, .35), (*c, 0)); face(D, q, r.d3(0, -1, -.35), (*(x * .6 for x in c), 0)); caixa(D, r, u0, u0 + w, v - .58, v - .38, 1.14, 1.15, c, 0, 'ft')

# ---------------------------------------------------------------- telhados
def rectangulos(g, mrr):
    """Decompoe uma planta em L, T ou U nos rectangulos maximos que a cobrem. Devolve poligonos ou None se a planta nao for assim."""
    c = np.array(mrr.exterior.coords)[:-1]; t = c[1] - c[0]; a = math.atan2(t[1], t[0]); R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); q = shapely.transform(g, lambda p: p @ R.T)
    def eixos(v):
        v = np.sort(v); o = [[v[0]]]
        for x in v[1:]: (o[-1].append(x) if x - o[-1][-1] < .9 else o.append([x]))
        return np.array([np.mean(x) for x in o])
    v = np.array(q.exterior.coords)[:-1]; X, Y = eixos(v[:, 0]), eixos(v[:, 1])
    if not (2 <= len(X) <= 9 and 2 <= len(Y) <= 9): return None
    shapely.prepare(q); M = np.array([[q.intersection(box(X[i], Y[j], X[i + 1], Y[j + 1])).area > .55 * (X[i + 1] - X[i]) * (Y[j + 1] - Y[j]) for j in range(len(Y) - 1)] for i in range(len(X) - 1)]); falta = M.copy(); out = []
    while falta.any() and len(out) < 5:
        best = None
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                for k in range(i + 1, M.shape[0] + 1):
                    for l in range(j + 1, M.shape[1] + 1):
                        if M[i:k, j:l].all() and falta[i:k, j:l].any():
                            ar = (X[k] - X[i]) * (Y[l] - Y[j])
                            if best is None or ar > best[0]: best = (ar, i, k, j, l)
        if best is None: break
        _, i, k, j, l = best; falta[i:k, j:l] = False; out.append(box(X[i], Y[j], X[k], Y[l]))
    if falta.any() or not out: return None
    u = shapely.union_all(out)
    if u.intersection(q).area < .90 * u.union(q).area or min(min(b.bounds[2] - b.bounds[0], b.bounds[3] - b.bounds[1]) for b in out) < 1.2: return None
    return [shapely.transform(b, lambda p: p @ R) for b in out]
def quatro_aguas(m, B, rect, ye, incl, over, col, seed):
    """Telhado de quatro aguas exacto sobre um rectangulo, com cumeeira."""
    q = Polygon(rect.exterior).buffer(over, join_style=2, mitre_limit=3); q = q.minimum_rotated_rectangle; c = np.array(q.exterior.coords)[:-1]
    if math.dist(c[0], c[1]) < math.dist(c[1], c[2]): c = np.roll(c, -1, 0)
    L, W = math.dist(c[0], c[1]), math.dist(c[1], c[2]); a, b = (c[1] - c[0]) / L, (c[3] - c[0]) / W; y = ye - over * incl; h = W / 2 * incl; r0, r1 = c[0] + a * W / 2 + b * W / 2, c[1] - a * W / 2 + b * W / 2
    for pts, ys in (([c[0], c[1], r1, r0], [y, y, y + h, y + h]), ([c[2], c[3], r0, r1], [y, y, y + h, y + h]), ([c[1], c[2], r1], [y, y, y + h]), ([c[3], c[0], r0], [y, y, y + h])):
        v = np.array(pts); t = np.array([0, 1, 2, 0, 2, 3] if len(v) == 4 else [0, 1, 2])
        if len(v) == 4 and math.dist(v[2], v[3]) < .02: v, ys, t = v[:3], ys[:3], np.array([0, 1, 2])
        m._roof(B['telhado'], v, np.array(ys), t, col, seed)
    for p0, p1, y0, y1 in ((r0, r1, y + h, y + h), *((c[i], r, y, y + h) for i, r in ((0, r0), (3, r0), (1, r1), (2, r1)))): cumeeira(B, p0, p1, y0, y1, col, seed)
    m.fascia(B, np.array(shapely.geometry.polygon.orient(q, -1).exterior.coords)[:-1], y, seed)
def cumeeira(B, p0, p1, y0, y1, col, seed):
    L = math.dist(p0, p1)
    if L < .3: return
    d = (np.asarray(p1) - p0) / L; n = np.array([-d[1], d[0]]) * .15; A, Z = np.array([p0[0], y0, p0[1]]), np.array([p1[0], y1, p1[1]]); alto = np.array([0, .07, 0]); f = tuple(min(1, x * .97) for x in col)
    for s in (1, -1): o = np.array([n[0] * s, -.035, n[1] * s]); face(B['telhado'], (A + o, Z + o, Z + alto, A + alto), (n[0] * s, .30, n[1] * s), (*f, seed), ((0, 0), (0, L), (.17, L), (.17, 0)))
def empena(B, p, LL, WW, ey, rh, seed, col):
    """Espessura das aguas nas empenas e cumeeira de um telhado de duas aguas. p(s, t, y) e o referencial do telhado."""
    ax = np.array(p(1, 0, 0)) - np.array(p(0, 0, 0))
    for s, sg in ((0, -1), (LL, 1)):
        for t in (0, WW): face(B['beiral'], (p(s, t, ey - .12), p(s, WW / 2, ey + rh - .12), p(s, WW / 2, ey + rh + .015), p(s, t, ey + .015)), ax * sg, (.80, .77, .72, 0))
    bx = np.array(p(0, 1, 0)) - np.array(p(0, 0, 0))
    for t, sg in ((0, -1), (WW, 1)): face(B['beiral'], (p(0, t, ey - .12), p(LL, t, ey - .12), p(LL, t, ey + .015), p(0, t, ey + .015)), bx * sg, (.80, .77, .72, 0))
    a, b = p(0, WW / 2, ey + rh), p(LL, WW / 2, ey + rh); cumeeira(B, np.array([a[0], a[2]]), np.array([b[0], b[2]]), a[1], b[1], col, seed)
def no_telhado(B, g, ye, p, m):
    """Antena parabolica e antena de televisao."""
    r = p['r']; k = r.random(); q = np.array(g.representative_point().coords[0]); D = B['detalhe']; h = min(math.sqrt(g.area) * .19, 2.4)
    if k < .38:      # parabolica virada a sul-sudeste
        x, z = q + r.uniform(-.8, .8, 2); y = ye + h + .75; tubo(D, x, z, ye, y, .025, INOX, .6, 4); n = np.array([.42, .60, .68]); u = np.cross(n, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, n); c = np.array([x, y, z]) + n * .12; a = np.linspace(0, 2 * math.pi, 11)
        for i in range(10):
            e0, e1 = (c + (u * math.cos(t) + w * math.sin(t)) * .42 for t in (a[i], a[i + 1]))
            for s in (1, -1): face(D, (c - n * .1, e0, e1, e1), n * s, (.72, .72, .70, 0))
    if .25 < k < .62:
        x, z = q + r.uniform(-1.2, 1.2, 2); y = ye + h + 2.3; tubo(D, x, z, ye, y, .022, INOX, .6, 4); R = Ref((x, z), (x + .8, z + .6), y - .15)
        for i in range(6): caixa(D, R, i * .19 - .3, i * .19 - .285, 0, .015, -.28 + i * .02, .28 - i * .02, INOX, .6, 'ftcb')
        caixa(D, R, -.3, .7, 0, .02, -.01, .01, INOX, .6, 'ftcb')

# ---------------------------------------------------------------- muros
def muro(m, w, hgt, estilo, rr):
    """Capeamento e gradeamento sobre um muro de wall_line, quando ele ja estiver ligado aos outros e construido."""
    if w is None: return
    if m.ADIAR: m.depois(lambda: muro(m, w, hgt, estilo, rr)); return
    cap = m.detalhado(*w.coords[0]) and (estilo == 'muro_reboco' or rr.random() < .5); cor = GRANITO if rr.random() < .65 else (.74, .72, .68); grade = hgt < 1.0 and rr.random() < .62; fer = FERRO[rr.randrange(len(FERRO))]
    for z in muros.de(w):
        B = m.chunks[m.cid(*z.nos[len(z.nos) // 2][0])]; e = z.e / 2 + .035; q = lambda j, o, h: (z.nos[j][0][0] + z.nos[j][1][0] * o, z.nos[j][2] + hgt + h, z.nos[j][0][1] + z.nos[j][1][1] * o)
        for i in range(len(z.nos) - 1):
            s, t = z.nos[i][3], z.nos[i + 1][3]; d = z.nos[i + 1][0] - z.nos[i][0]; d = d / max(np.hypot(*d), 1e-9); n3 = np.array([-d[1], 0, d[0]])
            if cap:
                D = B['detalhe']; k = (*cor, 0)
                face(D, (q(i, -e, .05), q(i + 1, -e, .05), q(i + 1, e, .05), q(i, e, .05)), (0, 1, 0), k); face(D, (q(i, e, -.03), q(i + 1, e, -.03), q(i + 1, e, .05), q(i, e, .05)), n3, k); face(D, (q(i, -e, -.03), q(i + 1, -e, -.03), q(i + 1, -e, .05), q(i, -e, .05)), -n3, k)
            if grade: face(B['gradil'], (q(i, 0, .05), q(i + 1, 0, .05), q(i + 1, 0, .8), q(i, 0, .8)), n3, (*fer, 1), ((s, 0), (t, 0), (t, 1), (s, 1)))
FERRO = [(.045, .045, .05), (.045, .045, .05), (.05, .14, .08), (.78, .78, .76), (.20, .09, .05), (.24, .25, .26)]
def portao(m, a, b, hgt, rr):
    """Dois pilares e um portao entre dois trocos de muro; um em cada quatro fica aberto para dentro."""
    L = math.dist(a, b)
    if not 2.4 < L < 6: return
    if m.ADIAR: m.PORTAO_P += [a, b]; m.depois(lambda: portao(m, a, b, hgt, rr)); return
    ONDE['portao'].append((float(a[0]), float(a[1]), 0.))
    a, b = np.asarray(a, float), np.asarray(b, float); ya, yb = (muros.cota(m, p) for p in (a, b)); B = m.chunks[m.cid(*((a + b) / 2))]; h = max(hgt, 1.15) + .22; cor = GRANITO if rr.random() < .6 else BRANCO
    for p, y in ((a, ya), (b, yb)):
        r = Ref(p, p + (b - a) / L, y); caixa(B['detalhe'], r, -.19, .19, -.4, h, -.19, .19, cor, 0, 'fted'); caixa(B['detalhe'], r, -.24, .24, h, h + .08, -.24, .24, GRANITO, 0, 'ftcbed')
    if rr.random() < .18: return
    fer = FERRO[rr.randrange(len(FERRO))]; chapa = rr.random() < .45; aberto = rr.random() < .25; t = (b - a) / L; n = np.array([-t[1], t[0]])
    for p, y, s in ((a, ya, 1), (b, yb, -1)):      # duas folhas
        w = L / 2 - .22; d = n * (-1 if m.RALL_D.distance(Point(*(p + n))) < m.RALL_D.distance(Point(*(p - n))) else 1) if aberto else t * s; p0 = p + t * s * .2; p1 = p0 + d * w; y1 = y if aberto else (ya + yb) / 2; n3 = (-d[1], 0, d[0])
        q = ((p0[0], y + .06, p0[1]), (p1[0], y1 + .06, p1[1]), (p1[0], y1 + h - .1, p1[1]), (p0[0], y + h - .1, p0[1]))
        if chapa: [face(B['chapa'], q, np.array(n3) * z, (*fer, .1), ((0, 0), (w, 0), (w, h), (0, h))) for z in (1, -1)]
        else: face(B['gradil'], q, n3, (*fer, 1), ((0, 0), (w, 0), (w, 1), (0, 1)))

# ---------------------------------------------------------------- atlas de sinais e placas de rua
SINAIS = ['stop', 'cedencia', 'paragem', 'v50', 'v30', 'v60', 'passadeira', 'curva_dir', 'curva_esq', 'proibido', 'sentido_unico', 'rotunda', 'v90', 'v120', 'ecoponto', 'costas']
AW, AH = 2048, 4096
def cel_sinal(n): i = SINAIS.index(n); x, y = i % 8 * 256, i // 8 * 256; return ((x + 3) / AW, (y + 3) / AH, (x + 253) / AW, (y + 253) / AH)
def cel_loc(i): x, y = i % 4 * 512, 512 + i // 4 * 96; return ((x + 2) / AW, (y + 2) / AH, (x + 510) / AW, (y + 94) / AH)
def cel_rua(i, y0): x, y = i % 12 * 170, y0 + i // 12 * 88; return ((x + 1) / AW, (y + 1) / AH, (x + 169) / AW, (y + 87) / AH)
def atlas(locs, ruas, destino):
    A = Image.new('RGBA', (AW, AH), (128, 128, 128, 0)); F = letras.F('LiberationSans-Bold'); ft = lambda s: ImageFont.truetype(F, s); V, W, K, Z = (184, 16, 24, 255), (240, 240, 236, 255), (14, 14, 14, 255), (14, 62, 140, 255); S = 4
    def sinal(nome, f): im = Image.new('RGBA', (256 * S, 256 * S), (128, 128, 128, 0)); d = ImageDraw.Draw(im); f(d, lambda *p: [tuple(c * S for c in q) for q in p]); i = SINAIS.index(nome); A.paste(im.resize((256, 256), Image.LANCZOS), (i % 8 * 256, i // 8 * 256))
    disco = lambda d, r, c: d.ellipse([(128 - r) * S, (128 - r) * S, (128 + r) * S, (128 + r) * S], fill=c); tx = lambda d, x, y, t, s, c: d.text((x * S, y * S), t, font=ft(s * S), fill=c, anchor='mm')
    oit = lambda r: [(128 + r * math.cos(math.pi / 8 + i * math.pi / 4), 128 + r * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]
    sinal('stop', lambda d, q: (d.polygon(q(*oit(125)), fill=W), d.polygon(q(*oit(117)), fill=V), tx(d, 128, 128, 'STOP', 84, W)))
    sinal('cedencia', lambda d, q: (d.polygon(q((4, 20), (252, 20), (128, 238)), fill=V), d.polygon(q((49, 46), (207, 46), (128, 185)), fill=W)))
    for v in (30, 50, 60, 90, 120): sinal(f'v{v}', lambda d, q, v=v: (disco(d, 125, V), disco(d, 98, W), tx(d, 128, 130, str(v), 112 if v < 100 else 84, K)))
    sinal('proibido', lambda d, q: (disco(d, 125, W), disco(d, 121, V), d.rectangle(q((32, 104), (224, 152)), fill=W)))
    quad = lambda d, q, c=Z: (d.rounded_rectangle(q((3, 3), (253, 253)), 14 * S, fill=W), d.rounded_rectangle(q((9, 9), (247, 247)), 10 * S, fill=c))
    sinal('sentido_unico', lambda d, q: (quad(d, q), d.polygon(q((128, 30), (190, 104), (150, 104), (150, 226), (106, 226), (106, 104), (66, 104)), fill=W)))
    def peao(d, q): quad(d, q); d.polygon(q((128, 26), (238, 222), (18, 222)), fill=W); [d.polygon(q((x, 222), (x + 14, 222), (x + 17, 206), (x + 6, 206)), fill=K) for x in (44, 76, 108, 140, 172)]; d.ellipse(q((120, 66), (142, 88)), fill=K); [d.line(q(*l), fill=K, width=w * S, joint='curve') for l, w in (([(130, 90), (126, 140)], 20), ([(127, 136), (146, 168), (150, 202)], 13), ([(125, 136), (112, 168), (94, 198)], 13), ([(130, 98), (152, 124), (168, 122)], 9), ([(128, 98), (106, 116), (102, 138)], 9))]
    sinal('passadeira', peao)
    tri = lambda d, q: (d.polygon(q((128, 14), (253, 234), (3, 234)), fill=V), d.polygon(q((128, 62), (212, 210), (44, 210)), fill=W))
    def curva(s): X = lambda x: 128 + (x - 128) * s; return lambda d, q: (tri(d, q), d.line(q((X(110), 202), (X(110), 166), (X(116), 150), (X(130), 140)), fill=K, width=17 * S, joint='curve'), d.polygon(q((X(124), 122), (X(158), 124), (X(140), 156)), fill=K))
    sinal('curva_dir', curva(1)); sinal('curva_esq', curva(-1))
    def rot(d, q):
        disco(d, 125, W); disco(d, 119, Z)
        for k in range(3): a0 = k * 120 + 20; d.arc([64 * S, 64 * S, 192 * S, 192 * S], a0, a0 + 72, fill=W, width=22 * S); t = math.radians(a0 - 2); e = lambda r, da: (128 + r * math.cos(t + da), 128 + r * math.sin(t + da)); d.polygon(q(e(80, 0), e(28, 0), e(56, -.52)), fill=W)      # contra o ponteiro do relogio
    sinal('rotunda', rot)
    def bus(d, q): quad(d, q); d.rectangle(q((40, 40), (216, 216)), fill=W); d.rounded_rectangle(q((62, 76), (194, 166)), 10 * S, fill=K); [d.rectangle(q((x, 88), (x + 24, 120)), fill=W) for x in (72, 101, 130, 159)]; [d.ellipse(q((x, 154), (x + 26, 180)), fill=K, outline=W, width=3 * S) for x in (78, 152)]
    sinal('paragem', bus); sinal('ecoponto', lambda d, q: (d.rectangle(q((0, 0), (256, 256)), fill=(232, 232, 226, 255)), tx(d, 128, 128, 'ECOPONTO', 40, (30, 90, 50, 255)))); sinal('costas', lambda d, q: d.rectangle(q((0, 0), (256, 256)), fill=(130, 132, 134, 255)))
    d = ImageDraw.Draw(A)
    def cabe(t, w, s): 
        while ft(s).getlength(t) > w and s > 9: s -= 1
        return ft(s)
    for i, t in enumerate(locs): x, y = i % 4 * 512, 512 + i // 4 * 96; d.rectangle((x, y, x + 511, y + 95), fill=K); d.rectangle((x + 7, y + 7, x + 504, y + 88), fill=W); d.text((x + 256, y + 48), t.upper(), font=cabe(t.upper(), 470, 62), fill=K, anchor='mm')
    y0 = 512 + math.ceil(len(locs) / 4) * 96; TIPOS = ('Rua', 'Travessa', 'Avenida', 'Largo', 'Beco', 'Praça', 'Estrada', 'Caminho', 'Viela', 'Praceta', 'Alameda', 'Calçada')
    assert y0 + math.ceil(len(ruas) / 12) * 88 <= AH, f'atlas de placas cheio: {len(ruas)} ruas'
    for i, t in enumerate(ruas):
        x, y = i % 12 * 170, y0 + i // 12 * 88; d.rectangle((x, y, x + 169, y + 87), fill=(236, 236, 230, 255)); d.rectangle((x + 5, y + 5, x + 164, y + 82), outline=Z, width=3); p = t.split(); l1 = p[0] if p[0] in TIPOS and len(p) > 1 else ''; r = p[1:] if l1 else p; L = [' '.join(r)]
        if len(L[0]) > 13 and len(r) > 1: k = min(range(1, len(r)), key=lambda k: abs(len(' '.join(r[:k])) - len(' '.join(r[k:])))); L = [' '.join(r[:k]), ' '.join(r[k:])]
        L = ([l1] if l1 else []) + L; h = 70 / len(L)
        for j, s in enumerate(L): d.text((x + 85, y + 9 + h * (j + .5)), s, font=cabe(s, 148, int(min(h * .95, 27))), fill=Z, anchor='mm')
    A.save(destino); return y0

# ---------------------------------------------------------------- sinais, placas e mobiliario
ONDE = C.defaultdict(list)      # posicoes, para os testes de imagem (variavel RUAS_ONDE)
def poste_sinal(m, nome, x, z, ang, alto=2.2, tam=.62):
    ONDE[nome].append((float(x), float(z), float(ang)))
    y = float(m.bil(m.H, x, z)); B = m.chunks[m.cid(x, z)]; f = np.array([math.sin(ang), math.cos(ang)]); tubo(B['detalhe'], x, z, y - .3, y + alto + tam * .9, .03, INOX, .6, 6); c = (x + f[0] * .045, y + alto + tam / 2, z + f[1] * .045); cel = cel_sinal(nome)
    quadro(B['placas'], c, ang, tam, tam, cel); u0, v0, u1, v1 = cel; quadro(B['placas'], (c[0] - f[0] * .008, c[1], c[2] - f[1] * .008), ang + math.pi, tam, tam, (u1, v0, u0, v1), (.30, .31, .32, 0))      # costas cinzentas com o mesmo recorte
def sinalizacao(m):
    """Sinais verticais. Reais: STOP, cedencia, paragens, passadeiras, sentidos unicos, limites do OSM, curvas (geometria). A posicao exacta do poste e estimada."""
    S = C.Counter(); URB = m.urban; ocup = [(p['x'], p['z']) for p in m.props if p['t'] in ('stop', 'give_way', 'paragem')]; dono = m.STRtree([r.g for r in m.roads])
    def livre(q, r, folga=2.5): pt = Point(q); return m.cabe(q, 4) and not m.RB.contains(pt) and not m.BB.contains(pt) and not m.DECKS.intersects(pt.buffer(1)) and m.MUROS_T.distance(pt) > .25 and all(math.dist(q, o) > folga for o in ocup)
    def por(nome, r, s, sg, dentro=True, tam=.62):      # sg: sentido de quem le (+1 = sentido do troco)
        s = float(np.clip(s, 0, r.L)); t = m.tang(r, s) * sg; d = np.array([-t[1], t[0]])
        for o in (.62, .9, 1.7):
            q = m.at(r, s) + d * (r.w / 2 + o + (.35 if tam > .7 else 0))
            if livre(q, r): ocup.append(tuple(q)); poste_sinal(m, nome, *q, math.atan2(-t[0], -t[1]), 2.2 if dentro else 1.5, tam); S[nome] += 1; return True
        return False
    for p in m.props:
        if p['t'] in ('stop', 'give_way'): poste_sinal(m, dict(stop='stop', give_way='cedencia')[p['t']], p['x'], p['z'], p['r'], 2.2, .72); S[p['t']] += 1
        if p['t'] == 'paragem': paragem(m, p, S)
    dentro = lambda r, s: URB.contains(Point(m.at(r, s)))
    for r, s in m.PASSAGENS:
        if any(o['t'] == 'semaforo' and math.dist((o['lx'], o['lz']), m.at(r, s)) < 6 for o in m.props): continue      # com semaforo nao leva a placa, que tapava as luzes
        for sg in ((1,) if r.oneway else (1, -1)): por('passadeira', r, s - 2.6 * sg, sg)
    nos = C.defaultdict(list)
    for r in m.roads:
        if r.cls in ('track', 'motorway', 'pedestrian') or r.link: continue
        nos[r.v[0]].append((r, 0)); nos[r.v[-1]].append((r, 1))
    rot = [q for q in m.polygonize([r.g for r in m.roads if r.oneway and not r.link and r.cls != 'motorway']) if 60 < q.area < 3500 and 4 * math.pi * q.area / q.length ** 2 > .80]; anel = shapely.union_all([q.exterior.buffer(.5) for q in rot]) if rot else Polygon(); S['rotundas'] = len(rot)
    for r in m.roads:
        if r.cls in ('track', 'motorway', 'pedestrian', 'service', 'unknown') or r.link or r.surf == 3: continue
        no_anel = anel.contains(r.g) or r.g.intersection(anel).length > .5 * r.L
        if r.oneway and not no_anel and r.L > 25:
            if any(not q.oneway for q, _ in nos[r.v[0]] if q is not r): por('sentido_unico', r, 7, 1)
            if any(not q.oneway for q, _ in nos[r.v[-1]] if q is not r): por('proibido', r, r.L - 6, -1)
        if rot and not no_anel:
            for s, sg in ((0, -1), (r.L, 1)):
                if anel.intersects(Point(m.at(r, s)).buffer(1.5)) and not (r.oneway and sg < 0): por('rotunda', r, s - sg * 9, sg)
        if r.limite and f'v{r.limite}' in SINAIS:      # onde o limite muda, no sentido de entrada
            for e, s, sg in ((0, 9, 1), (1, r.L - 9, -1)):
                if r.oneway and sg < 0 or r.L < 30: continue
                viz = [q for q, _ in nos[r.v[0 if e == 0 else -1]] if q is not r and q.cls not in ('service', 'unknown')]
                if any(q.speed != r.limite for q in viz): por(f"v{r.limite}", r, s, sg, dentro(r, s))
        if r.cls in ('primary', 'secondary', 'tertiary') and not no_anel:      # curva apertada: viragem superior a 50 graus em 45 m
            s = np.arange(0, r.L, 3.); 
            if len(s) < 18: continue
            p = np.array([m.at(r, q) for q in s]); h = np.unwrap(np.arctan2(*np.gradient(p, axis=0).T[::-1])); w = 15; vir = h[w:] - h[:-w]; ult = -999
            for k in range(1, len(vir) - 1):
                if abs(vir[k]) > .87 and abs(vir[k]) >= abs(vir[max(0, k - 12):k + 13]).max() and s[k] - ult > 90:
                    ult = s[k]
                    for sg in ((1,) if r.oneway else (1, -1)):
                        ini = s[k] - 60 if sg > 0 else s[k] + w * 3 + 60
                        if 4 < ini < r.L - 4: por('curva_dir' if vir[k] * sg > 0 else 'curva_esq', r, ini, sg, dentro(r, ini), .8)
    return S
def paragem(m, p, S):
    x, z, a = p['x'], p['z'], p['r']; f = np.array([math.sin(a), math.cos(a)]); lado = np.array([f[1], -f[0]]); y = p['y']; B = m.chunks[m.cid(x, z)]; tubo(B['detalhe'], x, z, y - .3, y + 2.75, .03, INOX, .6, 6); S['paragens'] += 1
    for sg in (1, -1): c = np.array([x, z]) + lado * sg * .045; b = math.atan2(lado[0] * sg, lado[1] * sg); quadro(B['placas'], (c[0], y + 2.45, c[1]), b, .55, .55, cel_sinal('paragem'))      # lida por quem chega dos dois lados
    v_ = p.get('lado_abrigo', 0); q0 = np.array([x, z]) + (lado * v_ + f * .3 if v_ else -f * .75); r_ = zlib.crc32(f'{x}{z}'.encode()) % 100      # abrigo atras do poste, de frente para a rua
    corp = Polygon([q0 - lado * 1.8, q0 + lado * 1.8, q0 + lado * 1.8 - f * 1.3, q0 - lado * 1.8 - f * 1.3])
    if p.get('abrigo') in ('proprio', 'sem'): return       # ja tem um feito a mao, ou nao cabe (paragens.ajusta)
    if not p.get('abrigo') and (r_ > 55 or m.RALL_D.distance(corp) < (.3 if v_ else .5)) or m.BB.intersects(corp) or m.DECKS.intersects(corp) or not m.AREA.contains(corp): return
    S['abrigos'] += 1; ONDE['abrigo'].append((float(x), float(z), float(a))); m.OCUPADO.append(corp); D = B['mobil']; r = Ref(q0 - f * 1.3 - lado * 1.7, q0 - f * 1.3 + lado * 1.7, y); 
    if r.n @ f < 0: r = Ref(r.a + r.t * r.L, r.a, y)
    esc = (.16, .17, .18); vid = (.40, .47, .48); caixa(D, r, -.1, r.L + .1, 2.3, 2.42, -.05, 1.4, esc, .3, 'ftcbed'); caixa(D, r, 0, r.L, .25, 2.1, 0, .03, vid, .9, 'ftc')
    for u in (0, r.L - .07): caixa(D, r, u, u + .07, -.4, 2.3, 0, .07, esc, .5, 'fted'); caixa(D, r, u, u + .07, -.4, 2.3, 1.2, 1.27, esc, .5, 'fted')
    caixa(D, r, 0, .03, .25, 2.1, .1, 1.1, vid, .9, 'edcft'); caixa(D, r, .5, r.L - .5, .42, .48, .15, .55, (.34, .22, .13), 0, 'ftcbed'); [caixa(D, r, u, u + .06, -.3, .42, .2, .5, esc, .5, 'fted') for u in (.8, r.L - .86)]
    caixa(D, r, -.02, .3, 2.44, 2.62, 1.36, 1.4, (.10, .28, .52), 0, 'ftced')
def localidades(m, y0_loc):
    for p in m.props:
        if p['t'] != 'localidade': continue
        w = max(1.2, len(p['n']) * .10 + .3); B = m.chunks[m.cid(p['x'], p['z'])]; f = np.array([math.sin(p['r']), math.cos(p['r'])]); l = np.array([f[1], -f[0]]); c = (p['x'], p['y'] + 1.85, p['z']); h = w * 96 / 512 + .06
        quadro(B['placas'], c, p['r'], w, h, cel_loc(y0_loc[p['n']])); quadro(B['placas'], (c[0] - f[0] * .02, c[1], c[2] - f[1] * .02), p['r'] + math.pi, w, h, cel_sinal('costas'), (.6, .6, .6, 0))
        for s in (-1, 1): q = np.array([c[0], c[2]]) + l * s * w * .36 - f * .05; tubo(B['detalhe'], *q, p['y'] - .3, c[1] + h / 2, .03, INOX, .6, 6)
def nomes_das_ruas(m, frentes):
    """Placa toponimica na esquina: na fachada mais proxima do inicio e do fim de cada rua, se houver casa; se nao, num poste."""
    onde = C.defaultdict(list); shapely.prepare(m.SW)       # sem isto, procurar o lugar de cada poste demorava minutos
    for r in m.roads:
        if r.name and r.cls in ('primary', 'secondary', 'tertiary', 'residential', 'living_street', 'unclassified', 'pedestrian') and r.name.split()[0] not in ('A41', 'A1', 'A32'): onde[r.name].append(r)
    ft = m.cKDTree([(f[0].a + f[0].t * f[0].L / 2) for f in frentes]); out = []
    for nome, rs in sorted(onde.items()):
        n = C.Counter(v for r in rs for v in (r.v[0], r.v[-1])); pts = [r_e for r in rs for r_e in ((r, 0) if n[r.v[0]] == 1 else None, (r, 1) if n[r.v[-1]] == 1 else None) if r_e][:3] or [(rs[0], 0)]
        for r, e in pts:
            s = min(12, r.L / 2) if e == 0 else max(r.L - 12, r.L / 2); c = m.at(r, s)
            if not m.cabe(c, 15): continue
            for k in ft.query_ball_point(c, 26):
                R, H, uso = frentes[k]; u = float(np.clip((c - R.a) @ R.t, .6, R.L - .6)); q = R.a + R.t * u; d = c - q
                if uso or H < 2.7 or d @ R.n < 1 or np.linalg.norm(d) > r.w / 2 + 9: continue
                frentes[k][2] = True; u = .5 if (c - R.a) @ R.t < R.L / 2 else R.L - .5; out.append((nome, R.a + R.t * u + R.n * .03, R.y + 2.62, math.atan2(*R.n), None)); break
            else:
                t = m.tang(r, s); d = np.array([-t[1], t[0]]); q = c + d * (r.w / 2 + .8)
                for k in np.arange(.8, 4.2, .2):       # o poste fica atras do passeio, e nao no meio dele
                    if not m.SW.intersects(Point(c + d * (r.w / 2 + k)).buffer(.3)): q = c + d * (r.w / 2 + k); break
                pt = Point(q)
                if not m.RB.contains(pt) and not m.BB.contains(pt) and not m.DECKS.intersects(pt): out.append((nome, q, float(m.bil(m.H, *q)) + 2.0, math.atan2(-d[0], -d[1]), 1))
    return out
def placas_rua(m, onde, nomes, y0):
    for nome, q, y, a, poste in onde:
        ONDE['rua_poste' if poste else 'rua'].append((float(q[0]), float(q[1]), float(a)))
        B = m.chunks[m.cid(*q)]; cel = cel_rua(nomes.index(nome), y0); f = np.array([math.sin(a), math.cos(a)]); L, A = (.48, .248) if poste else (.60, .31); quadro(B['placas'], (q[0], y, q[1]), a, L, A, cel)
        if poste: quadro(B['placas'], (q[0] - f[0] * .03, y, q[1] - f[1] * .03), a + math.pi, L, A, cel); p = q - f * .015; l = np.array([f[1], -f[0]]) * .2; [tubo(B['detalhe'], *(p + l * s), y - 2.4, y + .16, .02, INOX, .6, 4) for s in (1, -1)]
def rails(m):
    """Guardas metalicas onde o terreno cai junto a estrada: mais de 1,3 m a 4,5 m da berma, fora das zonas com casas. As das autoestradas estao em guardas.py."""
    km = 0; juntas = m.cKDTree(m.junc)
    for r in m.roads:
        if r.cls not in ('primary', 'secondary', 'tertiary') or r.L < 30: continue
        s = np.arange(0, r.L, 2.); p = np.array([m.at(r, q) for q in s]); _, nn = m.frame(p) if len(p) > 1 else (0, 0); dk = np.interp(s, r.t, r.deck.astype(float)) > 0; jd = juntas.query(p)[0]
        for sg in (1, -1):
            e = p + nn * sg * (r.w / 2 + .95); lo = p + nn * sg * (r.w / 2 + 4.5); pt = shapely.points(e); cai = m.bil(m.H, p[:, 0], p[:, 1]) - m.bil(m.H, lo[:, 0], lo[:, 1]) > 1.3
            ok = cai & m.cabem(e, 4) & ~dk & (jd > r.w / 2 + 9) & (m.RALL_D.distancias(pt) > .45) & (shapely.distance(m.DECKS, pt) > 2) & ~shapely.contains(m.BB, pt) & ~shapely.contains(m.urban, pt)
            i = 0
            while i < len(s):
                if not ok[i]: i += 1; continue
                j = i
                while j + 1 < len(s) and ok[j + 1] and j - i < 60: j += 1
                if j - i >= 7: ONDE['rail'].append((*map(float, e[(i + j) // 2]), float(math.atan2(*(nn[(i + j) // 2] * -sg))))); rail(m, e[i:j + 1], nn[i:j + 1] * -sg); km += (j - i) * 2
                i = j + (0 if j - i >= 60 else 1)
    return round(km / 1000, 1)
def rail(m, e, n, ini=True, fim=True):
    y = m.bil(m.H, e[:, 0], e[:, 1]); B = m.chunks[m.cid(*e[len(e) // 2])]; R = B['rail']; P = ((.42, .0), (.50, .05), (.58, .0), (.66, .05), (.74, .0)); k = len(e); y = y.copy(); y[0] -= .35 * ini; y[-1] -= .35 * fim      # extremidades enterradas; ini e fim a falso quando a guarda continua noutro pedaco
    for a in range(k - 1):
        for (h0, o0), (h1, o1) in zip(P, P[1:]):
            q = lambda i, h, o: (e[i][0] + n[i][0] * o, y[i] + h, e[i][1] + n[i][1] * o); face(R, (q(a, h0, o0), q(a + 1, h0, o0), q(a + 1, h1, o1), q(a, h1, o1)), (n[a][0], (o0 - o1) * 8, n[a][1]), (.50, .51, .52, .8))
        if a % 2 == 0: r = Ref(e[a] - n[a] * .06, e[a] - n[a] * .06 + np.array([n[a][1], -n[a][0]]), y[a]); caixa(B['detalhe'], r, -.04, .04, -.3, .72, -.05, .05, (.45, .46, .47), .6, 'fted')
def mobiliario(m):
    """Ecopontos (posicao real) e contentores verdes (posicao estimada)."""
    S = C.Counter(); feito = []
    def lugar(r, s, comp, sg):
        t = m.tang(r, s); d = np.array([-t[1], t[0]]) * sg; q = m.at(r, s) + d * (r.w / 2 + 1.9 + (.0 if r.cls == 'residential' else 1.1)); R = Ref(q - t * comp / 2 * sg, q + t * comp / 2 * sg, 0)
        if R.n @ d > 0: R = Ref(R.a + R.t * R.L, R.a, 0)
        pl = Polygon([R.a - R.n * .8, R.a + R.t * comp - R.n * .8, R.a + R.t * comp + R.n * .8, R.a + R.n * .8]); hs = m.bil(m.H, *np.array(pl.exterior.coords).T)
        if np.ptp(hs) > .35 or m.RALL_D.distance(pl) < .6 or m.BB.intersects(pl) or m.DECKS.distance(pl) < 3 or not m.AREA.buffer(-5).contains(pl) or (m.MUROS and m.MUROS_T.distance(pl) < .3) or any(o.intersects(pl) for o in m.OCUPADO) or any(math.dist(q, o) < 90 for o in feito) or m.SW.intersects(pl): return None
        R.y = float(hs.max()); feito.append(q); m.OCUPADO.append(pl); return R
    for g, p in m.infra:
        if p.get('class') != 'recycling' or not m.AREA.contains(g): continue
        s = m.snap(g.centroid, 60); R = next((x for ds in (0, 6, -6, 12, -12) for sg in (1, -1) if s and (x := lugar(s[1], float(np.clip(s[2] + ds, 3, max(3, s[1].L - 3))), 4.4, sg))), None)
        if not R: continue
        S['ecopontos_reais'] += 1; ONDE['ecoponto'].append((*map(float, R.a), float(math.atan2(*R.n)))); D = m.chunks[m.cid(*R.a)]['mobil']
        for i, c in enumerate(((.05, .22, .50), (.06, .32, .13), (.72, .52, .05))): u = i * 1.5; caixa(D, R, u, u + 1.3, -.2, 1.45, -.6, .6, c, .15, 'fted'); caixa(D, R, u - .02, u + 1.32, 1.45, 1.62, -.62, .62, tuple(x * .8 for x in c), .15, 'ftced'); caixa(D, R, u + .35, u + .95, 1.1, 1.28, .59, .61, (.02, .02, .02), 0, 'f')
    for r in m.roads:
        if r.cls != 'residential' or r.L < 40 or zlib.crc32(r.id.encode()) % 10 > 5: continue
        h = zlib.crc32(r.id.encode()); s = r.L * (.3 + h % 40 / 100)
        if not m.urban.contains(Point(m.at(r, s))): continue
        R = lugar(r, s, 1.3, 1 if h % 2 else -1)
        if R: S['contentores'] += 1; ONDE['contentor'].append((*map(float, R.a), float(math.atan2(*R.n)))); D = m.chunks[m.cid(*R.a)]['mobil']; c = (.05, .17, .09); caixa(D, R, .05, 1.25, .12, 1.0, -.35, .35, c, .1, 'ftbed'); caixa(D, R, 0, 1.3, 1.0, 1.14, -.42, .42, (.06, .20, .11), .1, 'ftcbed'); [caixa(D, R, u, u + .1, -.15, .16, o, o + .12, (.03, .03, .03), 0, 'ftced') for u in (.1, 1.1) for o in (-.3, .2)]
    return S

_LARGAS = {}
def alarga(m, d):
    """Toda a area das ruas alargada 'd' metros. Guardada, porque a conta leva segundos no mapa inteiro e os sitios pedem-na ponto a ponto."""
    import shapely
    if _LARGAS.get(0) is not m.RALL: _LARGAS.clear(); _LARGAS[0] = m.RALL
    d = float(d) or 1e-9
    if d not in _LARGAS: _LARGAS[d] = m.RALL.buffer(d); shapely.prepare(_LARGAS[d])
    return _LARGAS[d]
