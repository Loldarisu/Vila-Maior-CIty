"""Mais detalhe no pre de Vila Maior (Rua do Parque Desportivo). Chamado por centro.py, que faz a casa, o muro e o recreio de base.
Visto no local: galeria com colunas, vasos pendurados, enfeites nas janelas, portas envidracadas, painel com mapa, pilares do portao, campo verde com baliza e rede alta na ponta sul, mural pintado e arbustos a sul. Aproximado: o tamanho dos enfeites e o lugar exacto dos carros."""
import math
import numpy as np
from shapely.geometry import LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import _placa
from gassamar import lado

FERRO, BRANCO, BEGE = (.55, .59, .65), (.92, .92, .90), (.80, .77, .70)
CORES = ((.80, .30, .22), (.95, .72, .20), (.35, .60, .32), (.25, .45, .75), (.85, .45, .60))
def _flor(D, r, u, v, R, cor, o=.095):
    """Flor de papel colada no vidro: seis petalas e o meio."""
    for k in range(6): a = k * math.pi / 3; x, y = u + R * .62 * math.cos(a), v + R * .62 * math.sin(a); caixa(D, r, x - R * .3, x + R * .3, y - R * .3, y + R * .3, o, o + .006, cor, .1, 'f')
    caixa(D, r, u - R * .3, u + R * .3, v - R * .3, v + R * .3, o + .006, o + .01, (.96, .84, .30), .1, 'f')
def edificio(D, f, z, L):
    """f: parede recuada; z: linha das colunas da galeria."""
    for k, a in enumerate(np.arange(.9, L - 2, 2.55)):
        porta = k in (2, 6); w = 1.1 if porta else 1.7
        _flor(D, f, a + w * .27, 1.62, .17, CORES[k % 5]); _flor(D, f, a + w * .74, 1.86 if porta else 1.78, .14, CORES[(k + 2) % 5])
        if porta: caixa(D, f, a - .12, a + w + .12, -.02, .03, .0, .7, (.36, .37, .40), 0, 'ft'); caixa(D, f, a + .06, a + .10, .95, 1.25, .1, .15, (.75, .76, .77), .6)      # tapete e puxador
        else: caixa(D, f, a - .06, a + w + .06, .87, .94, 0, .12, (.72, .70, .66), .1, 'ftcb')      # peitoril
    c = np.linspace(.2, L - .2, 8)
    for k, (a, b) in enumerate(zip(c[:-1], c[1:])):      # vasos pendurados entre as colunas e candeeiro no teto
        u = (a + b) / 2; p = z.p(u, 0, -.16); tubo(D, p[0], p[2], z.y + 2.35, z.y + 2.93, .008, (.3, .3, .3), .1, 3); caixa(D, z, u - .13, u + .13, 2.14, 2.35, -.29, -.03, (.50, .24, .13), .1); rng = np.random.default_rng(k)
        for _ in range(16): x, v, o = u + rng.uniform(-.2, .2), rng.uniform(2.06, 2.42), rng.uniform(-.34, .02); caixa(D, z, x - .03, x + .03, v, v + .07, o - .03, o + .03, (.18, .36, .13) if rng.random() < .8 else (.80, .22, .32), 0)
        caixa(D, z, u - .3, u + .3, 2.86, 2.91, -1.2, -1.0, (.92, .92, .86), .5, 'bfced')
    for u in c: caixa(D, z, u - .17, u + .17, 0, .16, -.31, .03, (.47, .50, .57), .1, 'fted')      # base das colunas
    caixa(D, z, -.4, L + .4, 2.83, 2.95, .42, .54, (.70, .70, .68), .4, 'ftb')      # caleira
    for u in (.05, L - .05): p = z.p(u, 0, .08); tubo(D, p[0], p[2], z.y - .3, z.y + 2.9, .04, (.70, .70, .68), .4, 6)
def recreio(m, P, NIVEL, MURO, COURT, FUNDO, y_, porta):
    t = np.array([-.16, .99]); i = np.array([.99, .16]); yp = max(y_(m, porta), float(NIVEL(porta[1]))); D = m.chunks[m.cid(*porta)]['detalhe']; M = m.chunks[m.cid(*porta)]['muro_reboco']
    for s in (-1, 1): p = porta + t * 1.42 * s; r = Ref(p - t * .2, p + t * .2, yp); caixa(M, r, 0, .4, -.8, 2.0, -.2, .2, BEGE, .2, 'fted'); caixa(D, r, -.05, .45, 2.0, 2.08, -.25, .25, (.62, .60, .56), .1)
    p = porta - t * 3.; r = lado(p - t * .8, p + t * .8, yp, -i); caixa(D, r, 0, 1.6, .95, 1.95, .16, .22, (.36, .38, .42), .2)      # painel com o mapa colorido
    for k, (a, b, w, h) in enumerate(((.08, 1.0, .5, .4), (.6, 1.1, .45, .5), (1.07, 1.02, .45, .35), (.12, 1.45, .4, .42), (.55, 1.62, .55, .26), (1.12, 1.42, .4, .45))): caixa(D, r, a, a + w, b, b + h, .22, .225 + k * .001, CORES[k % 5], .1, 'f')
    _placa(m, *r.p(.8, 2.08, .1), r.n, 1.6, .2, 'JARDIM DE INFÂNCIA', (.90, .90, .86), (.12, .20, .40))
    # baliza no campo e rede alta na ponta sul, com a faixa vermelha e branca em baixo
    q = np.array(COURT.exterior.coords)[:-1]; y = float(NIVEL(q[2][1])) + .05; a, b = q[3], q[2]; n = (q[0] + q[1]) / 2 - (a + b) / 2; n /= math.hypot(*n); r = lado(a, b, y, n); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; c = r.L / 2
    for u in (c - 1.5, c + 1.44): caixa(D, r, u, u + .06, 0, 1.9, .5, .56, BRANCO, .1); caixa(D, r, u, u + .06, 0, .05, -.3, .5, BRANCO, .1); face(D, [r.p(u, 0, -.3), r.p(u, .06, -.3), r.p(u, 1.9, .5), r.p(u, 1.84, .5)], r.d3(1, 0, 0), (*BRANCO, .1)); face(D, [r.p(u + .06, 0, -.3), r.p(u + .06, .06, -.3), r.p(u + .06, 1.9, .5), r.p(u + .06, 1.84, .5)], r.d3(-1, 0, 0), (*BRANCO, .1))
    caixa(D, r, c - 1.5, c + 1.5, 1.84, 1.9, .5, .56, BRANCO, .1); no = max(2, round(r.L / 3.4)); alto = 4.6; o = -.35
    for k in range(no + 1): p = r.p(r.L * k / no, 0, o); tubo(D, p[0], p[2], y - .4, y + alto, .045, (.62, .64, .66), .4, 6)
    for w in (1, -1):
        for v in np.arange(.9, alto, .42): face(D, [r.p(0, v, o + .004 * w), r.p(r.L, v, o + .004 * w), r.p(r.L, v + .018, o + .004 * w), r.p(0, v + .018, o + .004 * w)], r.d3(0, 0, w), (.24, .34, .28, 0))
        for u in np.arange(.4, r.L, .42): face(D, [r.p(u, .5, o + .004 * w), r.p(u + .018, .5, o + .004 * w), r.p(u + .018, alto, o + .004 * w), r.p(u, alto, o + .004 * w)], r.d3(0, 0, w), (.24, .34, .28, 0))
    for k in range(int(r.L / .9)): caixa(D, r, k * .9, min(r.L, k * .9 + .9), .05, .5, o + .02, o + .06, (.80, .14, .12) if k % 2 else BRANCO, .1, 'ftb')
    # animais pintados no mural do fundo, entre as arvores que ja la estavam
    F = LineString(FUNDO); AN = ((.62, .45, .30), (.90, .62, .20), (.55, .56, .60), (.85, .55, .60))
    for k in range(6):
        s = 5.6 + k * 4.; p, g = np.array(F.interpolate(s).coords[0]), np.array(F.interpolate(s + 1.3).coords[0]); yy = float(NIVEL(p[1])); r = lado(p, g, yy, np.array([-.98, -.17])); D = m.chunks[m.cid(*p)]['detalhe']; c = AN[k % 4]; C = lambda u0, u1, v0, v1, cor=c, o=.137: caixa(D, r, u0, u1, v0, v1, .12, o, cor, 0, 'f')
        C(.1, .85, .45, .82); C(.78, 1.12, .7, 1.05); [C(u, u + .1, .15, .46) for u in (.14, .32, .6, .74)]; C(.82, .9, 1.04, 1.16); C(1.0, 1.08, 1.04, 1.16); C(1.0, 1.05, .9, .95, (.05, .05, .05), .139); C(.0, .12, .66, .72); C(-.1, 1.3, .06, .16, (.30, .55, .24), .135)
    # escorrega: escada, guardas da torre e bordos da pista
    p = P((935, 285))[0]; y = float(NIVEL(p[1])) + .05; D = m.chunks[m.cid(*p)]['detalhe']; r = Ref(p, p + t * 1.5, y); VM = (.78, .16, .12)
    for k in range(5): v = .22 + k * .23; caixa(D, r, .45, 1.05, v, v + .05, -.62 + k * .12, -.52 + k * .12, VM, .1)
    for u in (.4, 1.05): [face(D, [r.p(u + .05 * (w > 0), 0, -.72), r.p(u + .05 * (w > 0), 0, -.62), r.p(u + .05 * (w > 0), 1.9, .06), r.p(u + .05 * (w > 0), 1.9, -.04)], r.d3(w, 0, 0), (.12, .36, .68, .1)) for w in (1, -1)]
    for u in (.03, 1.42): [caixa(D, r, u, u + .05, 1.35 + .16 * k, 1.41 + .16 * k, .1, 1.2, CORES[k], .1) for k in range(4)]
    for u in (.42, 1.04): [face(D, [r.p(u + .04 * (w > 0), 1.2, 1.3), r.p(u + .04 * (w > 0), .15, 3.4), r.p(u + .04 * (w > 0), .36, 3.4), r.p(u + .04 * (w > 0), 1.42, 1.3)], r.d3(w, 0, 0), (*VM, .1)) for w in (1, -1)]
    # carros encostados ao muro
    v = next((v for v in m.roads if v.name == 'Rua do Parque Desportivo' and v.g.distance(LineString(MURO[3:])) < 8 and abs(v.w - 6.8) < 1), None)
    if v is not None and not v.g.is_empty:
        L = LineString([p for p in MURO if p[0] < -1366.5])
        for s, mod in ((3.5, 1), (36., 0), (42.5, 2)) if not L.is_empty else ():       # meio em cima do passeio, para a faixa ficar livre
            p = Point(L.interpolate(s)); u = v.g.project(p); c, e = np.array(v.g.interpolate(u).coords[0]), np.array(v.g.interpolate(u + .5).coords[0]); d = (e - c) / math.dist(e, c); w = np.array([p.x, p.y]) - c; c = c + w / math.hypot(*w) * (v.w / 2 + .3); m.props.append(dict(t='carro', x=round(float(c[0]), 2), y=round(y_(m, c) + .05, 2), z=round(float(c[1]), 2), r=round(math.atan2(d[0], d[1]), 3), mod=mod))
def arvores(P): return [(*P((560, 1180))[0], 2, .95), *[(*p, 4, s) for p, s in zip(P((700, 1080), (735, 1125), (780, 1180), (690, 1130)), (1.1, .9, 1.2, .8))]]
