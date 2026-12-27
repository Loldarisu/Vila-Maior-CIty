"""Cafe Paris e casas ao lado, na Rua do Serrao (EN 222) com a Rua do Bairro, para locais.py.
Real: posicao e planta (Ortofotos 2021 da DGT, moradas oficiais do INE). Aproximado: alturas, janelas e cores."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString
from ruas import Ref, caixa, face, tubo, GRANITO, BRANCO, INOX, sitio
from gassamar import lado, parede, murete

F = lambda *p: sitio(*[(-458.8 + x / 14.4, -202.6 + z / 14.4) for x, z in p])       # pontos lidos na ortofoto do cafe
R4 = lambda a, b, c, d: Polygon(F((a, b), (c, b), (c, d), (a, d)))
CAL, ESCURO, TIJOLO, FERRO, CIMENTO, TELHA, GRENA = (.95, .95, .93), (.17, .17, .18), (.28, .10, .055), (.04, .04, .045), (.44, .39, .31), (.60, .31, .22), (.36, .10, .09)
CAFE, ANEXO, CASINHA = R4(637, 490, 835, 725), R4(580, 610, 637, 717), R4(455, 790, 577, 915)
ALTA, BAIXA = Polygon(F((495, 1065), (555, 1010), (715, 1130), (610, 1215))), Polygon(F((495, 1083), (601, 1219), (563, 1260), (455, 1122)))
PATIO = Polygon(F((372, 497), (637, 497), (637, 752), (436, 752), (428, 722), (384, 650), (380, 590)))
ILHA = Polygon(F((300, 625), (262, 660), (238, 720), (240, 770), (265, 840), (300, 925), (340, 995), (372, 975), (340, 915), (300, 845), (280, 770), (278, 720), (312, 640))).buffer(-.35).buffer(.35)
LARGO = Polygon(F((150, 500), (200, 497), (262, 480), (297, 435), (372, 440), (366, 560), (372, 650), (400, 700), (425, 760), (437, 880), (447, 950), (425, 1010), (405, 1100), (380, 1100), (330, 985), (235, 770), (170, 600)))
ENVOLVENTE = shapely.union_all([PATIO.buffer(1.2), R4(436, 752, 700, 950), Polygon(F((437, 940), (570, 1005), (725, 1130), (600, 1300), (430, 1125)))])
CHAO, PISO2 = 178.25, 181.1
TERRENO = ((PATIO.buffer(.8).union(CAFE.buffer(.6)), CHAO), (CASINHA.buffer(1.5), 178.7), (shapely.union_all([ALTA, BAIXA]).buffer(1.2), 179.35))
EDIFICIOS = ((CAFE, (74, 72, 72)), (CASINHA, (150, 104, 88)), (ALTA, (156, 116, 104)), (BAIXA, (156, 116, 104)))

def pavimento(m):
    """Largo de asfalto em frente ao cafe, com a placa de calcada da paragem no meio."""
    m.RU[1] = shapely.union_all([m.RU[1], LARGO]).difference(ILHA); m.RU[2] = m.RU[2].difference(LARGO); m.RU[3] = m.RU[3].difference(LARGO)
def relevo(m):
    k = np.nonzero((np.abs(m.X - F((500, 880))[0][0]) < 45) & (np.abs(m.Z - F((500, 880))[0][1]) < 45)); pt = shapely.points(np.c_[m.X[k], m.Z[k]]); h = m.H[k].copy(); est = shapely.distance(m.RALL, pt)
    for g, y in TERRENO: d = shapely.distance(g, pt); w = np.clip(1 - d / 4, 0, 1) * np.clip(est / 1.2, 0, 1); h = h * (1 - w) + y * w
    m.H[k] = h

def _empena(B, a, b, y0, ya, yb, u, yc, cor, fora):
    """Parede com o topo em bico: ya e yb nas pontas, yc no ponto a fraccao u."""
    c = a + (b - a) * u; parede(B, a, c, y0, ya, yc, cor, fora); parede(B, c, b, y0, yc, yb, cor, fora)
def _agua(m, B, c, h, cor, orla):
    """Agua do telhado: 4 cantos com a sua altura, forro por baixo e orla a volta."""
    c = np.asarray(c, float); h = np.asarray(h, float); t = np.array([0, 1, 2, 0, 2, 3]); m._roof(B['telhado'], c, h, t, cor, .3); B['beiral'].add(np.c_[c[:, 0], h - .16, c[:, 1]], (0, -1, 0), c, 0, (.80, .79, .77, 0), m.up(c, t)[::-1])
    for k in range(4):
        a, b, y, z = c[k], c[(k + 1) % 4], h[k], h[(k + 1) % 4]; n = (a + b) / 2 - c.mean(0); face(B['detalhe'], [(a[0], y - .22, a[1]), (b[0], z - .22, b[1]), (b[0], z + .04, b[1]), (a[0], y + .04, a[1])], (n[0], 0, n[1]), (*orla, .05))
def _grade(D, r, u0, u1, v, o, h=.95, cor=FERRO): 
    caixa(D, r, u0, u1, v + h - .05, v + h, o - .02, o + .02, cor, .2)
    for u in np.arange(u0, u1 + .01, .16): caixa(D, r, u - .011, u + .011, v, v + h - .04, o - .011, o + .011, cor, .2, 'fted')
def _escada(D, r, u0, u1, v0, v1, o0, o1, cor=GRANITO):
    n = max(3, round(abs(v1 - v0) / .18)); w = (u1 - u0) / n
    for k in range(n): a, b = sorted((u0 + w * k, u0 + w * (k + 1))); caixa(D, r, a, b, v0 - .6, v0 + (v1 - v0) * (k + 1) / n, o0, o1, cor, 0, 'ftced'); caixa(D, r, a, a + .03, v0 + (v1 - v0) * (k + 1) / n, v0 + (v1 - v0) * (k + 1) / n + .9, o1 - .05, o1 - .02, BRANCO, .1, 'fted')
    p, q = r.p(u0, v0 + .9, o1 - .03), r.p(u1, v1 + .9, o1 - .03); [face(D, [p, q, (q[0], q[1] + .06, q[2]), (p[0], p[1] + .06, p[2])], r.d3(0, 0, s), (*BRANCO, .1)) for s in (1, -1)]

def casa(m, g):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; {0: _cafe, 1: _casinha, 2: _alta, 3: _baixa}[next(k for k, e in enumerate(EDIFICIOS) if e[0].centroid.distance(c) < .5)](m, B)
def _cafe(m, B):
    J, P_ = m.locais.janela, m.locais.porta; D = B['detalhe']; x0, z0, x1, z1 = CAFE.buffer(-.35).bounds; zc = float(F((0, 583))[0][1]); W, y0 = np.array([-1., 0]), CHAO - 1.; ns, nn, nc = 184.75, 185.75, 188.; p = lambda x, z: np.array([x, z], float)
    for x, f in ((x0, W), (x1, -W)): _empena(B, p(x, z0), p(x, z1), y0, nn, ns, (zc - z0) / (z1 - z0), nc, CAL, f)
    parede(B, p(x0, z0), p(x1, z0), y0, nn, nn, CAL, (0, -1)); parede(B, p(x0, z1), p(x1, z1), y0, ns, ns, CAL, (0, 1))
    a, b = x0 - 1.3, x1 + .5; dn, ds = (nc - nn) / (zc - z0), (nc - ns) / (z1 - zc); _agua(m, B, [p(a, zc), p(b, zc), p(b, z0 - .7), p(a, z0 - .7)], [nc + .2, nc + .2, nn + .2 - .7 * dn, nn + .2 - .7 * dn], np.array([.30, .30, .31]), ESCURO); _agua(m, B, [p(a, zc), p(b, zc), p(b, z1 + .7), p(a, z1 + .7)], [nc + .2, nc + .2, ns + .2 - .7 * ds, ns + .2 - .7 * ds], np.array([.42, .40, .39]), ESCURO)
    # frente: a esquerda tijolo, varanda e escada; a direita duas janelas e o anexo do cafe. u = metros a partir do canto norte
    r = lado(p(x0, z0), p(x0, z1), CHAO, W); U = lambda u, w: u if r.t[1] > 0 else r.L - u - w; L = r.L
    q = U(0, 6.2); caixa(D, r, q, q + 6.2, 0, 6.35, 0, .05, TIJOLO, 0, 'fced')
    for u, w in ((.8, 1.2), (4.2, 1.1)): J(D, Ref(r.a + r.n * .05, r.a + r.t * L + r.n * .05, CHAO), U(u, w), PISO2 - CHAO + .9, w, 1.2, 'vidro')
    r2 = Ref(r.a + r.n * .05, r.a + r.t * L + r.n * .05, CHAO); P_(D, r2, U(2.6, 1.), 1., 2.1, (.11, .05, .025), True, PISO2 - CHAO); P_(D, r2, U(3.9, 1.1), 1.1, 2.2, (.11, .05, .025), True); J(D, r2, U(1., 1.8), .9, 1.8, 1.2, 'vidro')
    for u in (7.6, 11.8): J(D, r, U(u, 2.1), PISO2 - CHAO + .85, 2.1, 1.35, 'persiana')
    J(D, r, L / 2 - .5 if False else U((zc - z0) - .55, 1.1), 8.0, 1.1, .6, 'vidro'); v = PISO2 - CHAO; q = U(.2, 6.2); caixa(D, r, q, q + 6.2, v - .2, v, 0, 1.25, (.82, .81, .78), 0); _grade(D, r, q, q + 6.2, v, 1.2)
    for u in (.3, 3.2, 6.1): q = U(u, .28); caixa(D, r, q, q + .28, -.5, v - .2, .97, 1.25, TIJOLO, 0, 'fted')
    r3 = Ref(r.a, r.a + r.t * L, CHAO); e0, e1 = (U(-4.4, 0), U(.2, 0)); _escada(D, r3, e0, e1, 0, v, .1, 1.25, (.80, .79, .76))
    # porta do cafe com toldo e anexo envidracado
    P_(D, r, U(7., 1.5), 1.5, 2.3, (.80, .80, .79), True); ax0, az0, ax1, az1 = ANEXO.bounds; an = lado(p(ax0, az0), p(ax0, az1), CHAO, W); A = an.L; h = 2.75
    for s_, f in ((an, None), (lado(p(ax0, az0), p(x0, az0), CHAO, (0, -1)), None), (lado(p(ax0, az1), p(x0, az1), CHAO, (0, 1)), None)):
        caixa(D, s_, 0, s_.L, -.6, .85, -.15, 0, CAL, 0, 'fced'); caixa(D, s_, 0, s_.L, 2.15, h, -.15, .02, CAL, 0, 'fced'); caixa(D, s_, .05, s_.L - .05, .85, 2.15, -.1, -.06, (.13, .16, .18), .9, 'f'); n = max(2, round(s_.L / 1.25))
        for k in range(n + 1): u = min(max(s_.L * k / n, .05), s_.L - .05); caixa(D, s_, u - .05, u + .05, .85, 2.15, -.12, .01, BRANCO, .1, 'fed')
        caixa(D, s_, .05, s_.L - .05, 1.72, 1.78, -.1, -.01, BRANCO, .1, 'f')
    c = ANEXO.buffer(.2, join_style=2); m.locais._poli(m, D, np.array(shapely.geometry.polygon.orient(c, -1).exterior.coords)[:-1], CHAO + h + .06, (.72, .76, .78)); ang = round(math.atan2(-1, 0), 3)
    m.props.append(dict(t='loja', k='cafe', x=round(ax0 - .1, 2), y=round(CHAO + 2.47, 2), z=round((az0 + az1) / 2, 2), r=ang, w=round(A - 1., 2), h=.6, tx='CAFÉ PARIS', cor=[.93, .92, .88], ct=list(GRENA)))
    # lados e traseiras
    for a, b, f in (((x0, z0), (x1, z0), (0, -1)), ((x0, z1), (x1, z1), (0, 1)), ((x1, z0), (x1, z1), (1, 0))):
        q = lado(p(*a), p(*b), CHAO, f)
        for u in np.arange(1.8, q.L - 2, 3.6): J(D, q, u, v + .9, 1.3, 1.2, 'persiana'); J(D, q, u, .9, 1.1, 1.1, 'vidro')
    q = Ref(p(x1 - 4.4, z1 - 3.2), p(x1 - 3.5, z1 - 3.2), 186.); caixa(D, q, 0, .9, -.6, 1.6, -.6, 0, CAL, 0, 'fted'); caixa(D, q, -.1, 1., 1.6, 1.72, -.7, .1, ESCURO, 0)
def _casinha(m, B):
    J, P_ = m.locais.janela, m.locais.porta; D = B['detalhe']; g = CASINHA.buffer(-.4, join_style=2); x0, z0, x1, z1 = g.bounds; y, v = 178.7, 1.95; p = lambda x, z: np.array([x, z], float); g = shapely.geometry.polygon.orient(g, -1); c = np.array(g.exterior.coords)[:-1]
    m.locais._anel(m, B, c, y - 1, y + 5.1, CAL); m.ruas.quatro_aguas(m, B, g, y + 5.1, .52, .45, np.array(EDIFICIOS[1][1]) / 255, .2); r = lado(p(x0, z0), p(x0, z1), y, (-1, 0)); U = lambda u, w: u if r.t[1] > 0 else r.L - u - w
    caixa(D, r, 0, r.L, 4.75, 5.1, 0, .06, (.86, .85, .82), 0, 'fcb'); J(D, r, U(1.1, 1.), v + .9, 1., 1.35, 'vidro', GRANITO); P_(D, r, U(3.5, 1.1), 1.1, 2.3, (.16, .16, .17), True, v); J(D, r, U(5.8, 1.), v + .9, 1., 1.35, 'vidro', GRANITO)
    caixa(D, r, U(1., 2.1), U(1., 2.1) + 2.1, 0, 1.7, 0, .05, (.72, .73, .74), .2, 'fced'); q = U(3.2, 1.7); caixa(D, r, q, q + 1.7, -.6, v, 0, 1.2, (.84, .83, .80), 0, 'ftced'); _grade(D, r, q, q + 1.7, v, 1.17, .9, BRANCO); _escada(D, r, U(8.1, 0), U(4.9, 0), 0, v, 0, 1.2, (.84, .83, .80))
    for a, b, f in (((x0, z0), (x1, z0), (0, -1)), ((x0, z1), (x1, z1), (0, 1)), ((x1, z0), (x1, z1), (1, 0))):
        q = lado(p(*a), p(*b), y, f); [J(D, q, u, v + .9, .95, 1.3, 'persiana', GRANITO) for u in (1.4, q.L - 2.4)]
def _corpo(m, B, g, y0, alto, baixo, cor, tel, over):
    """Corpo com telhado de uma agua: alto no lado 0-3 do poligono e baixo no lado 1-2 (ordem dos pontos do poligono)."""
    c = np.array(g.exterior.coords)[:4]; ce = c.mean(0); h = [alto, baixo, baixo, alto]
    for k in range(4): a, b = c[k], c[(k + 1) % 4]; parede(B, a, b, y0, h[k], h[(k + 1) % 4], cor, (a + b) / 2 - ce)
    e = (c[1] - c[0]) / math.dist(c[0], c[1]); f = (c[3] - c[0]) / math.dist(c[0], c[3]); s = (alto - baixo) / math.dist(c[0], c[1]); o = over
    _agua(m, B, [c[0] - e * .15 - f * o, c[1] + e * o - f * o, c[2] + e * o + f * o, c[3] - e * .15 + f * o], [alto + .2 + .15 * s, baixo + .2 - o * s, baixo + .2 - o * s, alto + .2 + .15 * s], tel, (.80, .79, .77)); return c, ce
def _alta(m, B):
    J, P_ = m.locais.janela, m.locais.porta; D = B['detalhe']; y = 179.35; c, ce = _corpo(m, B, ALTA, y - 1, 188.6, 186.5, CAL, np.array(EDIFICIOS[2][1]) / 255, .8)
    r = lado(c[0], c[1], y, (c[0] + c[1]) / 2 - ce); caixa(D, r, r.L / 2 - 1.5, r.L / 2 + 1.5, 0, 2.5, 0, .05, FERRO, .2, 'fced'); J(D, r, r.L / 2 - 1., 3.7, 2., 1.4, 'persiana'); J(D, r, r.L / 2 - .5, 6.1, 1., .7, 'vidro')
    r = lado(c[1], c[2], y, (c[1] + c[2]) / 2 - ce); [J(D, r, u, v, 1.4, 1.2, 'persiana') for u in (2, 6, 9.8) for v in (.9, 3.8)]; r = lado(c[2], c[3], y, (c[2] + c[3]) / 2 - ce); [J(D, r, r.L / 2 - .8, v, 1.6, 1.2, 'persiana') for v in (.9, 3.8)]
def _baixa(m, B):
    J, P_ = m.locais.janela, m.locais.porta; D = B['detalhe']; y = 179.35; g = Polygon(np.array(BAIXA.exterior.coords)[[0, 3, 2, 1]]); c, ce = _corpo(m, B, g, y - 1, 186.6, 185.5, CAL, np.array(EDIFICIOS[3][1]) / 255, 1.)
    r = lado(c[1], c[2], y, (c[1] + c[2]) / 2 - ce); L = r.L; caixa(D, r, .2, L - .2, 2.75, 2.95, 0, 1.3, (.86, .85, .82), 0); [caixa(D, r, .2, L - .2, 2.95 + .2 + k * .19, 3.19 + k * .19, 1.22, 1.26, BRANCO, .1) for k in range(5)]; [caixa(D, r, u, u + .05, 2.95, 3.98, 1.2, 1.27, BRANCO, .1) for u in np.linspace(.2, L - .25, 6)]
    for u, w in ((1.2, 1.8), (L / 2 - .9, 1.8), (L - 3., 1.8)): J(D, r, u, 3., w, 2.1, 'persiana'); J(D, r, u, .5, w, 1.7, 'vidro')
    r = lado(c[0], c[1], y, (c[0] + c[1]) / 2 - ce); J(D, r, r.L / 2 - .7, 3.8, 1.4, 1.2, 'persiana')

def exteriores(m):
    ch = lambda p: float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0]); D = m.chunks[m.cid(*F((380, 620))[0])]['detalhe']; cor = lambda c: lambda v: (*c, 0); lr = ruas.alarga(m, .05)
    m.drape(PATIO.difference(lr).difference(CAFE), 'detalhe', .05, attr=cor(CIMENTO)); m.drape(Polygon(F((436, 752), (700, 752), (700, 790), (440, 800))).difference(lr), 'detalhe', .04, attr=cor((.74, .70, .62))); m.drape(R4(437, 800, 630, 945).difference(CASINHA).difference(lr), 'detalhe', .04, attr=cor((.84, .80, .68))); m.OCUPADO += [PATIO, R4(436, 752, 700, 945)]
    # placa da paragem: calcada com lancil
    m.drape(ILHA.buffer(-.12), 'passeio', .13, attr=lambda v: np.c_[np.full(len(v), .16), np.zeros((len(v), 2)), np.ones(len(v))]); c = np.array(ILHA.segmentize(1.2).exterior.coords)
    for a, b in zip(c[:-1], c[1:]): m.wall_line(np.array([a, b + (b - a) * .02]), .15, 'muro_reboco', (.66, .65, .62), .16) if math.dist(a, b) > 1.21 else None
    m.wall_line(c, .15, 'muro_reboco', (.66, .65, .62), .16)
    # poste e abrigo da paragem real, na ponta sul da placa, virados para a estrada principal
    c = np.array(F((318, 915))[0]); f = np.array([-.92, .39]); q = c + f * 1.1
    for p in m.props:
        if p['t'] == 'paragem' and math.dist((p['x'], p['z']), c) < 25: p.update(x=round(q[0], 2), y=round(ch(c) + .13, 2), z=round(q[1], 2), r=round(math.atan2(*f), 3), abrigo=1); break
    # frente do cafe para o largo: murete branco, pilares e grades, com duas entradas abertas
    L = F((372, 500), (380, 590), (384, 650), (428, 722), (436, 752)); l = LineString(L); q = lambda s: np.array(l.interpolate(s).coords[0]); T = l.length
    for s0, s1 in ((0, 1.6), (7.2, 10.4), (14.4, T)):
        a, b = q(s0), q(s1); ya, yb = ch(a), ch(b); murete(m, a, b, min(ya, yb) - .6, ya + .6, yb + .6, CAL); r = lado(a, b, (ya + yb) / 2, (-1, 0)); _grade(D, r, .15, r.L - .15, .6, 0, .75)
        for u in (0, r.L): caixa(D, r, u - .17, u + .17, -.5, 1.5, -.17, .17, (.80, .78, .73), 0, 'fted'); caixa(D, r, u - .22, u + .22, 1.5, 1.6, -.22, .22, CAL, 0)
    a, b = F((436, 752), (637, 752)); m.wall_line(np.array([a, b]), 1.1, 'muro_reboco', CAL, .2); a, b = F((372, 497), (560, 497)); m.wall_line(np.array([a, b]), 1.5, 'muro_reboco', CAL, .2); m.wall_line(F((437, 800), (443, 945)), .9, 'muro_reboco', CAL, .2)
    # alpendre de madeira e mesas
    x0, z0 = F((445, 648))[0]; x1, z1 = F((560, 717))[0]; y = CHAO + .05; MAD = (.17, .08, .04)
    for x in (x0, (x0 + x1) / 2, x1):
        for z in (z0, z1): tubo(D, x, z, y, y + 2.4, .06, MAD, 0, 6)
        r = Ref((x, z0 - .2), (x, z1 + .2), y); caixa(D, r, 0, r.L, 2.4, 2.54, -.05, .05, MAD, 0)
    for z in np.linspace(z0, z1, 9): r = Ref((x0 - .2, z), (x1 + .2, z), y); caixa(D, r, 0, r.L, 2.54, 2.62, -.03, .03, MAD, 0)
    for x, z in (F((480, 680))[0], F((527, 680))[0], F((470, 590))[0], F((523, 590))[0]):
        r = Ref((x - .4, z + .4), (x + .4, z + .4), y); caixa(D, r, 0, .8, .7, .74, -.8, 0, (.80, .79, .76), .1); caixa(D, r, .36, .44, 0, .7, -.44, -.36, (.25, .25, .26), .2, 'fted')
        for dx in (-.85, .85): k = Ref((x + dx - .2, z + .2), (x + dx + .2, z + .2), y); caixa(D, k, 0, .4, .42, .46, -.4, 0, (.20, .085, .035), .1); caixa(D, k, *((0, .04) if dx < 0 else (.36, .4)), .46, .88, -.4, 0, (.20, .085, .035), .1); [caixa(D, k, u, u + .04, 0, .42, w - .04, w, (.25, .25, .26), .2, 'fted') for u in (0, .36) for w in (0, -.36)]
