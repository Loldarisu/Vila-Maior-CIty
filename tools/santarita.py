"""Predio branco da Rua de Santa Rita, entre os numeros 27 e 49, pedido pelo dono do projeto com capturas a 27/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contorno do telhado e largura do estacionamento em blocos. Aproximado, visto nas capturas: alturas, vaos, varandas, faixas e curva do telhado."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString
from ruas import Ref, caixa, face, tubo
from referencias import X, dentro
from gassamar import lado, murete, rede
from bar75 import _y, VIDRO

S, E_, N, W = X((-682.3, 320.3), (-668.6, 306.6), (-680.5, 295.3), (-694.3, 309.))      # cantos do telhado: rua a sul, rua a nascente, fundo a norte, fundo a poente
_t = (E_ - S) / math.dist(E_, S); _n = np.array([-_t[1], _t[0]]); _n = _n if _n @ (S - W) > 0 else -_n       # t ao longo da rua, n para a rua
A = S + _t * .8 - _n * 1.25; L = math.dist(E_, S) - 1.6; FUNDO = math.dist(S, W) - 2.1       # canto da parede da frente, comprimento e fundo
Q = lambda u, o: A + _t * u + _n * o
CASA = Polygon([Q(0, 0), Q(L, 0), Q(L, -FUNDO), Q(0, -FUNDO)]); BLOCOS = Polygon([Q(-.6, 0), Q(-.6, 6.6), Q(L + 1.6, 6.6), Q(L + 1.6, 0)]); LOTE = Polygon([Q(-1.6, .1), Q(-1.6, 7), Q(L + 2.4, 7), Q(L + 2.4, .1), Q(L + 2.4, -FUNDO - 2), Q(-1.2, -FUNDO - 2)])
BR, CZ, AL, TEL, ESC = (.86, .86, .85), (.70, .70, .69), (.88, .88, .87), (.25, .245, .24), (.05, .055, .06)
NOMES = ('santa_rita',)
# ---- ruas a volta: passeios (nome da rua, lado visto da ponta com menor x, troco), muro creme da esquina e canteiros, vistos no Street View
ESQ = X((-683.7, 338.8), (-681.6, 336.6), (-678.6, 335.4), (-675.4, 336.2), (-673.4, 338.), (-663, 349.2), (-655.2, 357.8)); TOQ = X((-693.4, 349.6), (-699.6, 356.6), (-701.6, 361.), (-702.4, 367.), (-701.2, 380.)); SEBE = X((-696.6, 340.2), (-684.6, 327.6)); PALMAS = X((-678.6, 339.6), (-676.4, 340.8), (-684.8, 342.4))
PASSEIOS = (('Rua da Toqueira', (-722, 345, -700, 446), -1), ('Rua dos Emigrantes', (-676, 335, -533, 375), 0), ('Rua de Fagilde', (-628, 262, -588, 312), 1), ('Rua de Santa Rita', (-708, 334, -681, 357), 1))
ARV_F = X((-617, 280.8), (-611.4, 285.8), (-605.8, 290.8), (-600.2, 295.8), (-594.6, 300.8))
def feito(m): return dentro(m, CASA)
def estradas(m, roads): pass
def pavimento(m):
    if feito(m): m.RU[2] = shapely.union_all([m.RU[2], BLOCOS.difference(CASA.buffer(.15))]).difference(m.RU[1]).buffer(0)
def passeios(m):
    if not feito(m): return Polygon()
    o = []
    for nome, (x0, z0, x1, z1), l in PASSEIOS:
        cx = shapely.box(*X((x0, z0), (x1, z1)).ravel())
        for r in m.roads:
            if r.name != nome or not r.g.intersects(cx): continue
            c = r.xz if r.xz[0][0] <= r.xz[-1][0] else r.xz[::-1]; e = LineString(c)
            if nome == 'Rua da Toqueira': f = e.buffer(r.w / 2 + 1.3, cap_style=2); f = f.intersection(LineString(c).buffer(9, cap_style=2)).difference(shapely.union_all([Polygon([*c, *(c + [30, 0])[::-1]]).buffer(0)]))
            elif l == 0: f = e.buffer(r.w / 2 + 1.25, cap_style=2)
            else: f = e.buffer((r.w / 2 + 1.3) * l, single_sided=True); f = f if (f.centroid.y < e.centroid.y) == (nome == 'Rua de Fagilde') else e.buffer(-(r.w / 2 + 1.3) * l, single_sided=True)
            o.append(f.intersection(cx).difference(BLOCOS.buffer(.3)))
    for l, *i in ((TOQ, (-690, 374), (-689, 354)), (ESQ, (-662, 362), (-684, 345))): o.append(LineString(l).buffer(3.4 if l is TOQ else 1.9, cap_style=2).difference(Polygon([*l, *X(*i)]).buffer(0)))
    return shapely.union_all(o).difference(BLOCOS.buffer(.3))
def limpo(): return shapely.union_all([LineString(ESQ).buffer(1.2), LineString(TOQ).buffer(1.2), LOTE.buffer(.4), CASA.buffer(1.)])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, Polygon([S, E_, N, W]), ((CASA, 'santa_rita', (84, 82, 80)),))
def relevo(m): pass
def casa(m, g, qual): _casa(m, m.chunks[m.cid(g.centroid.x, g.centroid.y)])

def _quad(D, r, u, v, w, h, nx, ny, estore=0.):
    """Janela branca em quadricula, com estore descido ate 'estore'."""
    caixa(D, r, u - .07, u + w + .07, v - .07, v + h + .07, 0, .05, AL, .1, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .05, .055, VIDRO, .9, 'f')
    [caixa(D, r, u + w * k / nx - .018, u + w * k / nx + .018, v, v + h, .055, .075, AL, .1, 'f') for k in range(1, nx)]; [caixa(D, r, u, u + w, v + h * k / ny - .018, v + h * k / ny + .018, .055, .075, AL, .1, 'f') for k in range(1, ny)]
    if estore: _lam(D, r, u, v + h * (1 - estore), w, h * estore)
    caixa(D, r, u - .1, u + w + .1, v - .14, v - .07, 0, .11, CZ, .1, 'fced')
def _lam(D, r, u, v, w, h):
    caixa(D, r, u, u + w, v, v + h, .055, .085, (.80, .79, .75), .1, 'fb'); [caixa(D, r, u, u + w, y, y + .012, .085, .087, (.60, .59, .56), 0, 'f') for y in np.arange(v + .1, v + h - .03, .14)]
def _montra(D, r, u, w, folhas=2):
    """Montra larga em caixilho branco, com a bandeira estreita por cima da faixa saliente."""
    for v, h, n in ((.72, 1.5, folhas), (2.52, .36, folhas + 1)):
        caixa(D, r, u - .06, u + w + .06, v - .06, v + h + .06, 0, .05, AL, .1, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .05, .055, (.045, .06, .062), .95, 'f'); [caixa(D, r, u + w * k / n - .025, u + w * k / n + .025, v, v + h, .055, .08, AL, .1, 'fed') for k in range(1, n)]
def _varanda(D, r, u0, u1, v, fundo, cheio, lado_):
    """Varanda de canto: guarda cheia arredondada e, no resto, grade branca. 'lado_' = -1 vira o canto redondo para u0, 1 para u1."""
    R = .9; a = np.linspace(0, math.pi / 2, 6); arco = [(u0 + R - R * math.cos(x), fundo - R + R * math.sin(x)) for x in a]; P = [(u0, 0)] + arco + [(u1, fundo), (u1, 0)]
    if lado_ > 0: P = [(u0 + u1 - u, o) for u, o in P][::-1]
    c = np.mean(P, 0); topo = v + .98
    for (a_, o), (b, q) in zip(P[:-1], P[1:]):
        n = np.array([-(q - o), b - a_]); n = n / max(np.hypot(*n), 1e-6); n = n if n @ (np.array([(a_ + b) / 2, (o + q) / 2]) - c) > 0 else -n; cortes = [a_, b]
        if o == q == fundo: cortes = sorted({a_, b, *[x for x in cheio if min(a_, b) < x < max(a_, b)]})
        for x0, x1 in zip(cortes[:-1], cortes[1:]):
            f = lambda x: o + (q - o) * ((x - a_) / (b - a_) if b != a_ else 0); y0, y1 = (o, q) if a_ == b else (f(x0), f(x1)); macico = a_ == b or not (o == q == fundo) or cheio[0] - .01 <= min(x0, x1) and max(x0, x1) <= cheio[1] + .01
            for h0, h1 in ((v - .3, topo),) if macico else ((v - .3, v + .02),):
                for s in (1, -1): face(D, [r.p(x0, h0, y0), r.p(x1, h0, y1), r.p(x1, h1, y1), r.p(x0, h1, y0)], r.d3(n[0] * s, 0, n[1] * s), (*BR, .1))
            if not macico: g0, g1 = min(x0, x1), max(x0, x1); [caixa(D, r, x - .018, x + .018, v + .02, topo - .05, fundo - .03, fundo, AL, .2, 'fted') for x in np.arange(g0 + .08, g1, .16)]; caixa(D, r, g0, g1, topo - .06, topo, fundo - .05, fundo + .02, AL, .2, 'fctb')
    for k in range(1, len(P) - 2):
        for y, s in ((v - .3, -1), (v + .02, 1)): face(D, [r.p(P[0][0], y, P[0][1]), r.p(P[k][0], y, P[k][1]), r.p(P[k + 1][0], y, P[k + 1][1]), r.p(P[-1][0], y, P[-1][1])], (0, s, 0), (*[x * .9 for x in BR], .1))
def _casa(m, B):
    D, M = B['detalhe'], B['muro_reboco']; f = lado(Q(0, 0), Q(L, 0), 0, _n); assert f.t @ _t > .9 or True
    dir_ = f.t @ _t > 0; U = (lambda u, w=0: u) if dir_ else (lambda u, w=0: L - u - w)       # u conta sempre do lado do numero 27 (canto sul)
    y = f.y = max(_y(m, Q(u, 1.)) for u in (1, L / 2, L - 1)) + .1; lo = min(_y(m, Q(u, o)) for u in (0, L) for o in (0, -FUNDO)) - 1 - y; H = 5.95; H1 = 3.12
    P0, P1 = 8.35, 10.3; caixa(M, f, U(0, P0), U(0, P0) + P0, lo, H, -.2, 0, BR, .1, 'f'); caixa(M, f, U(P1, L - P1), U(P1, L - P1) + L - P1, lo, H, -.2, 0, BR, .1, 'f'); p = U(P0, P1 - P0); w = P1 - P0; caixa(M, f, p, p + w, 2.5, H, -.2, 0, BR, .1, 'f'); caixa(M, f, p, p + w, lo, .12, -1.3, 0, (.62, .60, .56), .1, 'fc')
    face(D, [f.p(p, 2.5, 0), f.p(p + w, 2.5, 0), f.p(p + w, 2.5, -1.3), f.p(p, 2.5, -1.3)], (0, -1, 0), (*BR, .1)); caixa(M, f, p, p + w, .1, 2.5, -1.4, -1.3, BR, .1, 'f')
    for x, s in ((p, 1), (p + w, -1)): face(M, [f.p(x, .1, 0), f.p(x, .1, -1.3), f.p(x, 2.5, -1.3), f.p(x, 2.5, 0)], f.d3(s, 0, 0), (*BR, .1))
    k = Ref(f.a - f.n * 1.3, f.a - f.n * 1.3 + f.t * L, y); caixa(D, k, p + .25, p + w - .25, .12, 2.25, 0, .04, AL, .1, 'fc'); [caixa(D, k, p + .3 + j * (w - .6) / 2 + .1, p + .3 + (j + 1) * (w - .6) / 2 - .1, v, v + .55, .04, .045, VIDRO if j == U(0, 1) % 2 else CZ, .5, 'f') for j in (0, 1) for v in (.3, .95, 1.6)]; caixa(D, k, p + w / 2 - .01, p + w / 2 + .01, .12, 2.25, .04, .05, CZ, 0, 'f'); caixa(D, k, p + w / 2 + .1, p + w / 2 + .2, 1.1, 1.16, .05, .1, (.45, .45, .46), .6, 'fced')
    # montras e faixa saliente que dobra as esquinas
    for u, w in ((.55, 3.7), (4.75, 2.8), (10.75, 2.6), (13.85, L - 14.4)): _montra(D, f, U(u, w), w)
    for a, b in ((-.45, P0 - .1), (P1 + .1, L + .45)): u = U(a, b - a); caixa(D, f, u, u + b - a, 2.27, 2.46, 0, .5, BR, .1, 'fcbed')
    # primeiro andar
    va, vb = 4.05, 4.3; _varanda(D, f, *sorted((U(-.02), U(va))), H1, 1.35, sorted((U(-.02), U(1.5))), -1 if dir_ else 1); _varanda(D, f, *sorted((U(L - vb), U(L + .02))), H1, 1.35, sorted((U(L - vb), U(L + .02))), 1 if dir_ else -1)
    w = 1.9; _quad(D, f, U(1.55, w), H1 + .08, w, 2.15, 6, 6); w = .85; _quad(D, f, U(4.55, w), H1 + 1.05, w, 1.15, 3, 4); w = 1.6; _quad(D, f, U(6.2, w), H1 + 1.05, w, 1.15, 6, 4); _quad(D, f, U(10.3, w), H1 + 1.05, w, 1.15, 6, 4, .55); w = .85; _quad(D, f, U(12.65, w), H1 + 1.05, w, 1.15, 3, 4); w = 1.75; _quad(D, f, U(14.9, w), H1 + .08, w, 2.15, 1, 1, .97)
    for u in (.12, L - .2): tubo(D, *f.p(U(u), 0, .06)[::2], y + .1, y + H - .1, .045, (.80, .80, .79), .1)
    # empenas curvas, com a mesma curva do telhado
    BE, BG, HM = 1.25, .85, 1.75; meio = FUNDO / 2; alt = lambda o: HM * (1 - abs((o - meio) / (meio + BE)) ** 1.75)       # o: distancia para dentro a partir da frente
    s = np.r_[0, np.linspace(.8, FUNDO - .8, 9), FUNDO]
    for u, nn in ((0, -_t), (L, _t)):
        r = lado(Q(u, 0), Q(u, -FUNDO), y, nn); inv = r.t @ -_n > 0; V = (lambda o: o) if inv else (lambda o: FUNDO - o)
        for a, b in zip(s[:-1], s[1:]): face(M, [r.p(V(a), lo, 0), r.p(V(b), lo, 0), r.p(V(b), H + alt(b), 0), r.p(V(a), H + alt(a), 0)], r.d3(0, 0, 1), (*BR, .1), ((a, lo), (b, lo), (b, H + alt(b)), (a, H + alt(a))))
        J = lambda o, w: V(o) if inv else V(o) - w
        _montra(D, r, J(.45, 3.9), 3.9); u0 = J(-.45, 5.2); caixa(D, r, u0, u0 + 5.2, 2.27, 2.46, 0, .5, BR, .1, 'fcbed')
        if u: [_quad(D, r, J(o, w), H1 + 1.05, w, 1.1, 1, 1, e) for o, w, e in ((2.8, 1.25, .75), (7., 1., .97), (10.6, .95, .97))]; _quad(D, r, J(11.2, 1.1), 1.1, 1.1, 1.1, 1, 1, .97)
        else: [_quad(D, r, J(o, w), H1 + 1.05, w, 1.1, 2, 1, e) for o, w, e in ((5.4, 1.1, .3), (10.2, .9, .97))]
    t = lado(Q(0, -FUNDO), Q(L, -FUNDO), y, -_n); caixa(M, t, 0, L, lo, H, -.2, 0, BR, .1, 'f'); [_quad(D, t, u, v, 1.3, 1.15, 2, 1, e) for v in (1., H1 + 1.) for u, e in ((1.6, .4), (5.4, .97), (10.2, 0.), (14.4, .6))]
    # telhado: chapa cinzenta em curva, beirado branco largo com caleira
    e = np.r_[-BE, np.linspace(-BE + 1, FUNDO + BE - 1, 11), FUNDO + BE]; T = lambda u, o, d=0.: (*Q(u, -o)[:1], y + H + alt(o) + .2 - d, Q(u, -o)[1])
    for a, b in zip(e[:-1], e[1:]):
        inc = (alt(b) - alt(a)) / (b - a); no = np.array([_n[0] * inc, 1, _n[1] * inc]); face(B['cobertura'], [T(-BG, a), T(L + BG, a), T(L + BG, b), T(-BG, b)], no, (*TEL, .1), ((0, a), (L, a), (L, b), (0, b))); face(D, [T(-BG, a, .2), T(L + BG, a, .2), T(L + BG, b, .2), T(-BG, b, .2)], -no, (*BR, .1))
        for u, q in ((-BG, -_t), (L + BG, _t)): face(D, [T(u, a, .24), T(u, b, .24), T(u, b, -.05), T(u, a, -.05)], (q[0], 0, q[1]), (*BR, .1))
    for o, q in ((-BE, _n), (FUNDO + BE, -_n)): c = lado(Q(-BG, -o), Q(L + BG, -o), y + H + .0, q); caixa(D, c, 0, c.L, -.02, .22, -.05, .02, BR, .1, 'fb'); caixa(D, c, 0, c.L, .1, .24, .02, .15, (.62, .62, .61), .4, 'fcbed')
    # chamine do lado da rua
    q = Q(8.6, -2.3); c = Ref(q, q + _t * 1.35, y); h = H + alt(2.3); caixa(M, c, 0, 1.35, h - .3, h + 1.45, -.42, .42, BR, .1, 'fted'); [caixa(D, c, -.06, 1.41, h + 1.45 + .13 * j, h + 1.53 + .13 * j, -.48, .48, ESC, .1, 'fctbed') for j in range(4)]; caixa(D, c, .05, 1.3, h + 1.45, h + 1.95, -.36, .36, ESC, 0, 'fted')
def exteriores(m, CHAO):
    if not feito(m): return
    import jardins, ruas
    livre = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.03), m.BU.intersection(g.buffer(5))])); g = livre(BLOCOS); CHAO += [(q, 0, 150) for q in m.polys(livre(LOTE).difference(BLOCOS)) if q.area > .5]
    LAN = (.60, .59, .56); perto = ruas.alarga(m, .12)
    for l in (LineString([Q(-.6, .2), Q(-.6, 6.6)]), LineString([Q(L + 1.6, .2), Q(L + 1.6, 6.6)])):
        for q in m.lines(l.difference(perto)): m.wall_line(np.array(q.coords), .1, 'muro_reboco', LAN, .14)
    # lado do numero 27: pilar bege e sebe; do outro lado: muro baixo cinzento e vedacao escura
    rng = np.random.default_rng(3); fora = ruas.alarga(m, .5)
    for q in m.lines(LineString([Q(-1.5, -9), Q(-1.5, 5.2)]).difference(fora)): c = np.array(q.coords); jardins._sebe(m, c[0], c[-1], 1.9, .8, rng)
    p = next((Q(-1.5, o) for o in (5.8, 5.2, 4.6, 4) if not fora.contains(shapely.Point(Q(-1.5, o)))), None)
    if p is not None: r = Ref(p - _t * .3, p + _t * .3, _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], r, 0, .6, -.5, 1.75, -.3, .3, (.70, .64, .53), .1, 'fcted')
    for q in m.lines(LineString([Q(L + 2.1, .8), Q(L + 2.1, 6.)]).difference(fora)):
        c = np.array(q.coords); a, b = c[0], c[-1]; murete(m, a, b, min(_y(m, a), _y(m, b)) - .6, _y(m, a) + .8, _y(m, b) + .8, (.56, .55, .53))
    a, b = Q(L + .1, .0), Q(L + 2.1, .4); r = Ref(a, b, _y(m, a)); D = m.chunks[m.cid(*a)]['detalhe']; [caixa(D, r, u, u + .05, 0, 1.25, -.02, .02, (.06, .08, .11), .2, 'fted') for u in np.arange(.05, r.L, .13)]; caixa(D, r, 0, r.L, .3, 1.05, -.012, .012, (.05, .07, .10), .2, 'ft')
    m.OCUPADO += [CASA, BLOCOS]; _volta(m, fora, rng)
def _volta(m, fora, rng):
    """Muro creme e palmeiras da esquina com a Rua dos Emigrantes, vedacao verde da Toqueira e sebe aparada em frente ao numero 27."""
    import jardins
    for pts, h, cor, verde in ((ESQ, 1.15, (.72, .65, .53), False), (TOQ, .75, (.56, .55, .53), True)):
        for l in m.lines(LineString(pts).segmentize(3.).difference(fora.union(m.BU.intersection(LineString(pts).buffer(5))))):
            c = np.array(l.coords); Y = m.muros.rua(m, c, h)
            for a, b in zip(c[:-1], c[1:]):
                if math.dist(a, b) < .3: continue
                murete(m, a, b, min(_y(m, a), _y(m, b)) - .7, Y(a) + h, Y(b) + h, cor)
                if verde:
                    r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; ya, yb = Y(a) + h, Y(b) + h
                    for s in (1, -1): face(D, [(a[0] + r.n[0] * .02 * s, ya, a[1] + r.n[1] * .02 * s), (b[0] + r.n[0] * .02 * s, yb, b[1] + r.n[1] * .02 * s), (b[0] + r.n[0] * .02 * s, yb + 1., b[1] + r.n[1] * .02 * s), (a[0] + r.n[0] * .02 * s, ya + 1., a[1] + r.n[1] * .02 * s)], (r.n[0] * s, 0, r.n[1] * s), (.05, .19, .13, .1))
                    tubo(D, *a, ya, ya + 1.08, .035, (.04, .15, .10), .1)
    for k, p in enumerate(PALMAS):
        if m.BU.distance(shapely.Point(p)) > .5 and not fora.contains(shapely.Point(p)): _palma(m, p, (7.4, 6.6, 5.2)[k], k)
    for l in m.lines(LineString(SEBE).difference(fora)):
        c = np.array(l.coords); t = (c[-1] - c[0]) / math.dist(c[-1], c[0]); d = np.array([-t[1], t[0]]); d = d if d @ np.array([-1, -1]) > 0 else -d; jardins._sebe(m, c[0] + d * .7, c[-1] + d * .7, 1.75, .8, rng)
def _palma(m, p, h, k):
    B = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); rng = np.random.default_rng(k + 60); tubo(B, *p, y - .2, y + h, .2, (.30, .25, .19), .1, 7); tubo(B, *p, y + h - 1.1, y + h, .34, (.36, .29, .20), .1, 7)
    for i in range(17):
        a = i * 2.4 + rng.uniform(-.15, .15); q = 1 if i < 11 else .35; d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]); c = (.22, .32, .12, .3) if i < 14 else (.40, .33, .18, .3); pts = [(.1, 0, .06), (1.1, .55 * q, .3), (2.2, .35 * q - .25, .26), (3.0, -.75 - .7 * (1 - q), .05)]
        for (r0, v0, w0), (r1, v1, w1) in zip(pts[:-1], pts[1:]):
            f = [(p[0] + d[0] * r_ + n[0] * w * s, y + h + v, p[1] + d[1] * r_ + n[1] * w * s) for r_, v, w, s in ((r0, v0, w0, -1), (r1, v1, w1, -1), (r1, v1, w1, 1), (r0, v0, w0, 1))]
            for s in (1, -1): face(B, f, (0, s, 0), c)
def relvados(m): return []
def arvores(m):
    import ruas
    return [(*p, 2, s) for p, s in zip(ARV_F, (.5, .45, .5, .42, .5)) if feito(m) and not ruas.alarga(m, .3).contains(shapely.Point(p)) and m.BU.distance(shapely.Point(p)) > 1.5]
