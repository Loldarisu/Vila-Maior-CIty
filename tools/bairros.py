"""Mais sitios de Vila Maior pedidos pelo dono do projeto com capturas a 26/12/2026: Cafe Palheira, Cafe Papillon, escola e Rua da Zona Industrial. Chamado por centro.py.
Real, medido nas Ortofotos 2021 da DGT: contornos, largura e eixo da rua industrial, acessos, relvados, campo e muros. Aproximado, visto nas capturas: alturas, janelas, letreiros, esplanadas, frentes dos pavilhoes e carros estacionados."""
import copy, math, sys
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, _tampa, dentro
from gassamar import lado, murete, rede
import bar75, quinta, capelas, desporto, moradas, retorta, canedo, inha, lobao_centro, escolas_canedo, giao, oficinas, mato, eleito, santarita, estadio_lobao, folgas, saniluz, sieta, costinhas, canedo_sitios, gaeta, porto_carvoeiro, guisande, larvao, rua_larvao, rua_fonte_fria, rua_ferreira_pinto, rua_lobel, rua_cruz, rua_fontenario, ruas_pequenas, estadio_canedo, ribeirinha, rotunda_barco, doce_alvorada, bifurcacao, negocios
OUTROS = [desporto, moradas, retorta, canedo, inha, lobao_centro, escolas_canedo, giao, oficinas, mato, eleito, santarita, estadio_lobao, saniluz, sieta, costinhas, canedo_sitios, gaeta, porto_carvoeiro, guisande, larvao, rua_larvao, rua_fonte_fria, rua_ferreira_pinto, rua_lobel, rua_cruz, rua_fontenario, ruas_pequenas, estadio_canedo, ribeirinha, rotunda_barco, doce_alvorada, bifurcacao, negocios, folgas]       # sitios novos: cada um com o seu ficheiro e as mesmas funcoes

L = lambda *p: X(*[(-955 + x / 15.5556, -1410 + z / 15.5556) for x, z in p])          # pontos lidos na ortofoto, Cafe Palheira
C = lambda *p: X(*[(-1710 + x * .113333, -175 + z * .113333) for x, z in p])            # Cafe Papillon
E = lambda *p: X(*[(-1655 + x * .073333, 190 + z * .073333) for x, z in p])            # escola
VIDRO, CAIX, GRAN, FERRO, BRANCO = (.07, .09, .11), (.16, .16, .17), (.66, .63, .57), (.10, .12, .12), (.90, .90, .88)
_y = lambda m, p: float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
_cor = lambda c: lambda v: (*c, 0)

# ---- Cafe Palheira, Rua da Cruz com a Rua dos Valinhos
PALHA = Polygon(L((1042, 842), (1045, 745), (1150, 728), (1150, 695), (1210, 695), (1210, 675), (1290, 678), (1283, 852)))
LOTE_L = Polygon(L((790, 930), (982, 765), (1008, 738), (1085, 682), (1240, 642), (1384, 614), (1365, 958), (1040, 936))); ESPL_L = Polygon(L((800, 925), (985, 768), (1010, 742), (1040, 720), (1042, 850), (1038, 930)))
# ---- Cafe Papillon, Avenida do Padrao
PAPI = Polygon(C((815, 592), (928, 514), (991, 604), (878, 682))); TERR_C = Polygon(C((768, 574), (925, 472), (1030, 622), (885, 722)))
# ---- escola, Rua Doutor Ferreira Pinto com a N222
ESC_A = Polygon(E((722, 660), (862, 748), (966, 608), (830, 512))); ESC_B = Polygon(E((862, 748), (1032, 868), (1101, 783), (931, 663))); ESC_C = Polygon(E((931, 663), (1101, 783), (1130, 745), (962, 624)))
M_N = E((500, 768), (712, 948), (862, 1085), (884, 1098), (906, 1088), (975, 1015)); PORT_E = E((975, 1015), (1015, 972)); M_F = E((1015, 972), (1095, 890), (1150, 825), (1272, 632)); M_T = E((1272, 632), (935, 348), (890, 352), (500, 768))
LOTE_E = Polygon([*M_N, *M_F, *M_T[1:-1]]); PASS_E = Polygon([*M_N, *M_F, *E((1400, 590), (1120, 905), (905, 1140), (850, 1140), (470, 790))])
CAMPO_E = Polygon(E((975, 412), (1186, 582), (1108, 676), (897, 502))); RELVA_E = Polygon(E((712, 745), (750, 705), (925, 868), (880, 950), (800, 900)))
# ---- Rua da Zona Industrial: eixo entre as duas filas de carros
EIXO = X((-776, -358), (-775.4, -347), (-775.2, -306), (-777.7, -288), (-783.6, -253.4), (-788.9, -232.7), (-798.7, -188), (-808.2, -148), (-820.6, -110), (-831.4, -74), (-843.6, -34.9), (-856.5, 5.9), (-868.8, 38.5), (-881.3, 77.3), (-893.4, 112)); LI = LineString(EIXO); L_NORTE = 13.6; L_SUL = 8.
ACESSOS = [(-1, z, 4.5) for z in (-319, -305, -255, -209, -168, -131, -88, -50, -1, 58.5, 75, 113)] + [(1, z, 4.5) for z in (-332, -299, -290, -254, -247, -199.5, -161, -79, -43, -7.6, 40, 91.6)]       # lado (-1 poente), z, meia largura
RELVA_Z = [Polygon(X(*q)) for q in (((-819, -392), (-813.9, -392.9), (-805.4, -381), (-796.9, -372.5), (-795.2, -360.6), (-802.8, -360.9), (-823, -364)), ((-814.6, -201.2), (-806.6, -199), (-810, -180), (-817.6, -180)), ((-838.2, -114.8), (-829.3, -114.5), (-833.1, -103.7), (-840.7, -104.6)), ((-840.7, -102), (-833.4, -101.2), (-836.5, -90.1), (-843.6, -91.8)), ((-859.5, 43.2), (-817, 54.2), (-829.7, 100), (-872, 87.5)))]
TERRA_Z = [Polygon(X(*q)) for q in (((-835, -304), (-785, -297.6), (-790, -274), (-836, -289)), ((-812.6, -101), (-761.6, -87.5), (-762.5, -69), (-816, -82.5)), ((-916.5, 27), (-875.7, 35.5), (-880.8, 49), (-918, 34)))]
CURVA = [X((x, z))[0] for x, z in ((-884, 203), (-877, 208), (-872, 214), (-864, 226), (-863, 238), (-873, 242), (-866, 253), (-892, 201), (-897, 188))]
CENTRO_Z = Polygon(X((-960, -450), (-690, -450), (-690, 140), (-960, 140)))

def feito(m): return dentro(m, LOTE_L) and dentro(m, CENTRO_Z.buffer(-20))
# ---------------------------------------------------------------- estradas
def _parte(r, i):
    """Divide uma rua no ponto i; as duas metades partilham esse ponto."""
    o = []
    for a, b in ((0, i + 1), (i, len(r.t))):
        q = copy.copy(r); s = r.t[a]; f = [x * r.L for x in r.fix]; q.t = r.t[a:b] - s; q.xz = r.xz[a:b].copy(); q.L = float(q.t[-1]); q.fix = {round((x - s) / q.L, 6) for x in f if s - .01 <= x <= r.t[b - 1] + .01} | {0., 1.}
        for k in ('br', 'tn', 'lv'): setattr(q, k, getattr(r, k)[a:b].copy())
        q.g = LineString(q.xz); o.append(q)
    return o
def estradas(m, roads):
    m.bairros = sys.modules[__name__]; bar75.estradas(m, roads, _parte); quinta.estradas(m, roads, _parte); capelas.estradas(m, roads); [q.estradas(m, roads) for q in OUTROS]
    if not feito(m): return
    a, b = X((-938, 331), (-778, -370)); r = next(r for r in roads if r.name == 'Rua da Zona Industrial' and min(math.dist(r.xz[0], a), math.dist(r.xz[-1], a)) < 9 and min(math.dist(r.xz[0], b), math.dist(r.xz[-1], b)) < 9)
    if math.dist(r.xz[0], a) > 9: raise ValueError('sentido da rua industrial')
    z = r.xz[:, 1] - X((0, 0))[0, 1]; t = np.gradient(r.xz, axis=0); t /= np.hypot(*t.T)[:, None]; dir_ = np.c_[-t[:, 1], t[:, 0]]; velho = r.xz.copy()
    alvo = np.array([LI.interpolate(LI.project(Point(p))).coords[0] for p in r.xz]) - r.xz; curva = dir_ * (1.1 * np.interp(z, (112, 150, 245, 262), (0, 1, 1, 0)))[:, None]; k = np.interp(z, (-368, -352, 100, 135), (0, 1, 1, 0))[:, None]; s = alvo * k + curva; s[[0, -1]] = 0
    for q in roads:       # os acessos acompanham o eixo novo
        if q is r: continue
        for i in (0, len(q.xz) - 1):
            j = int(np.argmin(np.hypot(*(velho - q.xz[i]).T)))
            if 0 < j < len(velho) - 1 and math.dist(velho[j], q.xz[i]) < .3: d = np.hypot(*(q.xz - q.xz[i]).T); m.locais._mexe(q, np.clip(1 - d / 18, 0, 1)[:, None] * s[j])
    m.locais._mexe(r, s); r.oneway = False; sul, norte = _parte(r, int(np.argmin(np.abs(z - 122)))); norte.w = norte.wantes = L_NORTE; sul.w = sul.wantes = L_SUL; sul.marca = True; sul.passeio = 1.5; norte.speed = sul.speed = 50; roads[roads.index(r)] = norte; roads.append(sul)
def _rua(m, w): return next(r for r in m.roads if r.name == 'Rua da Zona Industrial' and r.w == w)
def passeios(m):
    if not feito(m): return shapely.union_all([bar75.passeios(m), quinta.passeios(m), capelas.passeios(m), *[q.passeios(m) for q in OUTROS]])
    n, s = _rua(m, L_NORTE), _rua(m, L_SUL); a = n.g.buffer(L_NORTE / 2 + 2, cap_style=2).difference(box(*X((-1000, -460), (-600, -366)).ravel())); j = X((0, 262))[0, 1]; c = s.g.buffer(-(L_SUL / 2 + 1.6), single_sided=True).intersection(box(-9e4, -9e4, 9e4, j)); c2 = s.g.buffer(L_SUL / 2 + 1.6, single_sided=True).intersection(box(-9e4, -9e4, 9e4, j)); c = max((c, c2), key=lambda g: g.centroid.x)
    p = next(r for r in m.roads if r.name == 'Avenida do Padrão' and r.g.distance(PAPI) < 25); l = p.g.intersection(PAPI.buffer(34)); f = l.buffer(p.w / 2 + 1.7, cap_style=2).difference(p.g.buffer(p.w / 2)); f = max(m.polys(f), key=lambda q: -q.distance(PAPI.centroid))
    f2 = LineString(L((800, 925), (985, 765), (1085, 680), (1240, 640), (1385, 612))).buffer(2.2, single_sided=True); f2 = f2 if f2.intersection(LOTE_L).area < 5 else LineString(L((800, 925), (985, 765), (1085, 680), (1240, 640), (1385, 612))).buffer(-2.2, single_sided=True)
    return shapely.union_all([a, c, f, f2, PASS_E, bar75.passeios(m), quinta.passeios(m), capelas.passeios(m), *[q.passeios(m) for q in OUTROS]]).difference(shapely.union_all([LOTE_E, LOTE_L, TERR_C]))
def limpo():
    return shapely.union_all([bar75.limpo(), quinta.limpo(), capelas.limpo(), *[q.limpo() for q in OUTROS], LOTE_L, TERR_C, LOTE_E.buffer(1), LI.buffer(L_NORTE / 2 + 4)])
# ---------------------------------------------------------------- edificios
def edificios(m, bld):
    if not feito(m): [q.edificios(m, bld) for q in OUTROS]; return
    m.centro.troca(m, bld, shapely.union_all([PALHA, PAPI, ESC_A, ESC_B]), ((PALHA, 'palheira', (140, 110, 106)), (PAPI, 'papillon', (120, 84, 72)), (shapely.union_all([ESC_A, ESC_B, ESC_C]).buffer(.05, join_style=2).buffer(-.05, join_style=2), 'escola', (160, 110, 88))))
    for g, p in bld:       # telhados dos pavilhoes com a cor da fotografia
        if CENTRO_Z.contains(g.centroid): p['nave_cor'] = True
    bar75.edificios(m, bld); quinta.edificios(m, bld); capelas.edificios(m, bld); [q.edificios(m, bld) for q in OUTROS]
def relevo(m):
    bar75.relevo(m); quinta.relevo(m); capelas.relevo(m); [q.relevo(m) for q in OUTROS]
    if not feito(m): return
    for g, z in ((LOTE_L, .5), (TERR_C, .5), (Polygon([*C((768, 574), (925, 472)), *C((991, 604), (878, 682))]), .5)):
        i = shapely.contains_xy(g.buffer(-.7), m.X, m.Z); n = np.median(m.H[i]); m.H[i] += (n - m.H[i]) * .9
def casa(m, g, qual):
    c = g.centroid; {'palheira': _palheira, 'papillon': _papillon, 'escola': _escola}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _anel(g): return np.array(orient(g, -1).exterior.coords)[:-1]
def _montra(*a, **k): _m.centro._montra(*a, **k)
def _plano(m, B, g, y, cor): v, k = m.tri2d(orient(g, -1)); B['cobertura'].add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1, 0), v, 0, (*cor, .1), m.up(v, k))
def _toldo(D, r, u0, u1, v, fundo, cor, queda=.55):
    """Toldo inclinado com sanefa."""
    P = r.p; n = r.d3(0, 1, .4); f = [P(u0, v, .05), P(u1, v, .05), P(u1, v - queda, fundo), P(u0, v - queda, fundo)]
    for s in (1, -1): face(D, f, n * s, (*cor, .1))
    caixa(D, r, u0, u1, v - queda - .28, v - queda, fundo - .02, fundo, cor, .1, 'ft')
def _sol(m, p, cor, fechado=False):
    """Guarda-sol, mesa e quatro cadeiras."""
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p) + .04; tubo(D, *p, y, y + 2.7, .03, (.85, .85, .83), .1, 5); k = np.arange(9) * math.pi / 4 + .3; rr, h0, h1 = (.17, .95, 2.65) if fechado else (1.45, 2.15, 2.62); q = lambda r, h, a: (p[0] + r * math.cos(a), y + h, p[1] + r * math.sin(a))
    for a, b in zip(k[:-1], k[1:]):
        for s in ((1,) if fechado else (1, -1)): face(D, [q(rr, h0, a), q(rr, h0, b), q(.03, h1, b), q(.03, h1, a)], np.array([math.cos((a + b) / 2) * .5, .8, math.sin((a + b) / 2) * .5]) * s, (*cor, .1))
def _mesa(m, p, cor, a=0.):
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p) + .04; t = np.array([math.cos(a), math.sin(a)]); r = Ref(p - t * .4, p + t * .4, y); caixa(D, r, 0, .8, .70, .74, -.4, .4, (.80, .80, .78), .1, 'fctedb'); caixa(D, r, .36, .44, 0, .7, -.04, .04, FERRO, .1, 'fted')
    for u, o, b in ((-.75, 0, 1), (1.1, 0, -1)): caixa(D, r, u, u + .42, .42, .46, o - .21, o + .21, cor, .1, 'fctedb'); caixa(D, r, u if b > 0 else u + .38, u + .04 if b > 0 else u + .42, .46, .85, o - .21, o + .21, cor, .1, 'fctedb'); [caixa(D, r, u + i, u + i + .03, 0, .42, o + j, o + j + .03, cor, .1, 'fted') for i in (0, .39) for j in (-.21, .18)]
def _palheira(m, B):
    """Predio cinzento de dois pisos com varanda recolhida e o cafe por baixo."""
    global _m; _m = m; D = B['detalhe']; c = _anel(PALHA); y = max(_y(m, p) for p in c) + .08; y = min(y, _y(m, L((1000, 830))[0]) + .3); y0 = min(_y(m, p) for p in c) - 1; e = y + 6.5; cor = (.66, .65, .63); m.wall_ring(B, 'muro_reboco', c, y0, e, cor, .1, y); _plano(m, B, PALHA, e - .3, (.52, .36, .34))
    for a, b in zip(c, np.roll(c, -1, 0)): caixa(D, Ref(a, b, e), 0, math.dist(a, b), -.02, .08, -.2, .05, (.75, .75, .74), .1)
    q = PALHA.centroid; f = lado(*L((1042, 842), (1045, 745)), y, L((0, 0))[0] - L((500, 0))[0]); W = f.L; caixa(D, f, .45, W - .45, 3.35, 5.75, .01, .03, (.20, .20, .21), 0, 'f'); caixa(D, f, 1.2, W - 1.2, 3.4, 5.5, .03, .04, VIDRO, .9, 'f'); caixa(D, f, .45, W - .45, 3.35, 3.5, 0, .12, cor, .1); caixa(D, f, .45, W - .45, 3.5, 4.35, .08, .1, (.42, .50, .50), .9, 'ft'); caixa(D, f, .45, W - .45, 4.35, 4.4, .05, .12, INOX, .6)
    _montra(D, f, .5, .05, W - 1., 2.45, CAIX, 4); _toldo(D, f, .2, W - .2, 2.95, 1.9, (.90, .88, .82))
    n = lado(*L((1045, 745), (1150, 728)), y, L((0, 0))[0] - L((0, 500))[0]); g = n.t @ (L((1150, 728))[0] - L((1045, 745))[0]) > 0; U = lambda a, w: a if g else n.L - a - w; _montra(D, n, U(.5, 3.2), .7, 3.2, 1.6, CAIX, 1); caixa(D, n, U(.5, 3.2), U(.5, 3.2) + 3.2, 2.35, 2.95, 0, .1, (.80, .80, .78), .1); _placa(m, *n.p(U(.5, 3.2) + 1.6, 2.65, .12), n.n, 2.9, .46, 'Café Palheira', (.80, .80, .78), (.62, .12, .12)); _montra(D, n, U(4.6, 1.2), 3.9, 1.2, 1.5, CAIX)
    for a, b, u in ((L((1210, 675))[0], L((1290, 678))[0], ((.8, 2.6),)), (L((1283, 852))[0], L((1042, 842))[0], ((1.5, 1.6), (6., 2.2), (11., 2.2)))):
        r = lado(a, b, y, (a + b) / 2 - np.array([q.x, q.y]))
        for x, w in u:
            if x + w < r.L: _montra(D, r, x, 3.9, w, 1.4, CAIX, 2); _montra(D, r, x, .9, w, 1.4, CAIX, 2)
def _papillon(m, B):
    """Dois pisos em rosa claro. A esquerda (visto da rua) o snack-bar envidracado; a direita, varanda recolhida debaixo de um arco largo e, por baixo, a entrada do cafe tambem recolhida."""
    global _m; _m = m; D = B['detalhe']; c = _anel(PAPI); y = _y(m, C((880, 575))[0]) + .12; pe = y + 3.05; e = y + 5.75; cor = (.90, .76, .66); BX = (.24, .025, .05); TIJ = (.84, .82, .78); base = min(_y(m, p) for p in c) - 1
    f = lado(*C((815, 592), (928, 514)), y, C((768, 574))[0] - C((885, 722))[0]); W = f.L; d = f.t @ (C((815, 592))[0] - C((928, 514))[0]) > 0; U = lambda a, w=0.: a if d else W - a - w      # da esquerda para a direita, visto da rua
    b = lambda a, w: (U(a, w), U(a, w) + w); q2 = lambda u, o: f.a + f.t * u + f.n * o
    def recorte(a, w, fundo): u0, u1 = b(a, w); return Polygon([q2(u0, .3), q2(u1, .3), q2(u1, -fundo), q2(u0, -fundo)])
    CA, CW, CF = 7.3, 7.2, 1.15; VA, VW, VF = 6.7, 8.4, 1.7      # entrada do cafe e varanda: inicio, largura e fundo
    for y0, y1, rec in ((base, pe, recorte(CA, CW, CF)), (pe, e, recorte(VA, VW, VF))): m.wall_ring(B, 'muro_reboco', _anel(PAPI.difference(rec)), y0, y1, cor, .3, y)
    m.hip(B, PAPI, e, .30, .85, np.array([.40, .29, .25]), .3)
    for a, h in zip(c, np.roll(c, -1, 0)): caixa(D, Ref(a, h, e), -.8, math.dist(a, h) + .8, -.38, -.22, .72, .86, (.86, .84, .80), .1, 'fcbed')      # beirado
    caixa(D, f, 0, W, -.5, .4, 0, .04, (.52, .47, .42), 0, 'fc'); caixa(D, f, *b(0, VA), 2.98, 3.12, 0, .07, (.86, .78, .70), 0, 'fcb')
    # varanda: laje, fundo em tijolo branco com candeeiros, arco largo, guarda branca de corrimao cinzento e floreiras
    fv = Ref(q2(U(VA, VW), -VF), q2(U(VA, VW) + VW, -VF), y); uv = lambda a, w=0.: a if d else VW - a - w; laj = [q2(u, o) for u, o in ((b(VA, VW)[0], -VF), (b(VA, VW)[1], -VF), (b(VA, VW)[1], .12), (b(VA, VW)[0], .12))]
    for yy, s in ((pe + .10, 1), (pe - .02, -1), (e - .03, -1)): face(D, [(p[0], yy, p[1]) for p in laj], (0, s, 0), (*((.60, .52, .46) if s > 0 else (.88, .86, .82)), 0))
    caixa(D, f, *b(VA, VW), 2.9, 3.17, 0, .12, (.86, .78, .70), 0, 'fcbed')
    def tijolo(r, u0, u1, v0, v1):
        caixa(D, r, u0, u1, v0, v1, 0, .015, TIJ, .1, 'f')
        for k, v in enumerate(np.arange(v0 + .13, v1, .13)): caixa(D, r, u0, u1, v, v + .018, .015, .017, (.66, .63, .58), 0, 'f'); [caixa(D, r, u, u + .016, v - .11, v, .015, .017, (.66, .63, .58), 0, 'f') for u in np.arange(u0 + .3 + .15 * (k % 2), u1, .6)]
    tijolo(fv, .05, VW - .05, 3.15, 5.65); _montra(D, fv, uv(1.2, 1.5), 3.2, 1.5, 2.05, (.90, .90, .88), 2); m.centro._estore(D, fv, uv(5.2, 1.7), 3.9, 1.7, 1.25)
    for a in (.55, 3.9, 7.6): caixa(D, fv, uv(a, .18), uv(a, .18) + .18, 4.7, 5.05, .02, .2, (.10, .10, .10), .2, 'fcbed'); caixa(D, fv, uv(a, .12), uv(a, .12) + .12, 4.75, 4.98, .2, .21, (.95, .90, .75), .5, 'f')
    m.locais.arco(D, f, *b(VA, VW), 4.55, 5.75, cor, .24, .72); m.locais.guarda(D, f, U(VA, VW) + .05, U(VA, VW) + VW - .05, 3.17, .04); caixa(D, f, U(VA, VW) + .05, U(VA, VW) + VW - .05, 4.12, 4.18, -.02, .10, (.45, .46, .48), .4); rng = np.random.default_rng(210)
    for k in range(5):       # floreiras penduradas na guarda
        a = VA + .5 + k * 1.6; caixa(D, f, *b(a, .9), 3.72, 3.92, .10, .30, (.45, .22, .14), .1)
        for j in range(9): u = U(a + .08 + j * .085); q = f.p(u, 3.9 + rng.uniform(0, .16), .2 + rng.uniform(-.08, .1)); r = Ref((q[0] - f.t[0] * .07, q[2] - f.t[1] * .07), (q[0] + f.t[0] * .07, q[2] + f.t[1] * .07), q[1]); caixa(D, r, 0, .14, 0, .13, -.06, .06, ((.16, .30, .10), (.72, .10, .18), (.20, .36, .12))[j % 3], 0)
    # entrada recolhida do cafe: tijolo branco, porta, janela com grade e arco
    fc = Ref(q2(U(CA, CW), -CF), q2(U(CA, CW) + CW, -CF), y); uc = lambda a, w=0.: a if d else CW - a - w; tijolo(fc, .04, CW - .04, 0, 3.); ch = [q2(u, o) for u, o in ((b(CA, CW)[0], -CF), (b(CA, CW)[1], -CF), (b(CA, CW)[1], .1), (b(CA, CW)[0], .1))]; face(D, [(p[0], y + .04, p[1]) for p in ch], (0, 1, 0), (.50, .44, .38, 0))
    _montra(D, fc, uc(.7, 1.05), .05, 1.05, 2.25, (.22, .10, .08)); caixa(D, fc, uc(.8, .1), uc(.8, .1) + .04, 1., 1.3, .08, .13, INOX, .6); _montra(D, fc, uc(2.7, 2.6), .85, 2.6, 1.45, (.90, .90, .88), 2); [caixa(D, fc, uc(2.7 + x, .025), uc(2.7 + x, .025) + .025, .85, 2.3, .12, .145, (.12, .12, .13), .4, 'fed') for x in np.arange(.08, 2.6, .16)]
    caixa(D, fc, uc(6., .7), uc(6., .7) + .7, 1.2, 2.1, .02, .06, (.10, .11, .13), .1, 'fcbed'); caixa(D, fc, uc(6.06, .58), uc(6.06, .58) + .58, 1.27, 2.03, .06, .062, (.85, .84, .78), .1, 'f')      # ementa
    m.locais.arco(D, f, *b(CA, CW), 2.05, 3.05, cor, .24, .55)
    # snack-bar: frente toda envidracada em caixilho escuro, com porta ao meio; por cima a janela de estore
    m.centro._estore(D, f, U(2.2, 2.2), 3.75, 2.2, 1.35); caixa(D, f, *b(.7, 5.5), .02, 2.62, 0, .05, (.09, .08, .08), .2, 'fcbed')
    for k, (a, w) in enumerate(((.85, 1.55), (2.5, 1.0), (3.6, 2.45))):
        v0 = .1 if k == 1 else .62; caixa(D, f, *b(a, w), v0, 2.0, .05, .058, VIDRO, .9, 'f'); caixa(D, f, *b(a, w), 2.08, 2.52, .05, .058, VIDRO, .9, 'f')
        if k != 1: caixa(D, f, *b(a, w), .1, .55, .05, .06, (.16, .13, .12), .2, 'f'); caixa(D, f, *b(a + w / 2 - .02, .04), .62, 2.0, .058, .08, (.09, .08, .08), .2, 'fed')
    caixa(D, f, *b(2.62, .04), .95, 1.35, .06, .12, INOX, .6); caixa(D, f, *b(4.0, 1.1), .95, 1.35, .06, .063, (.70, .10, .12), .1, 'f')
    # toldos bordeaux com o nome na sanefa
    for a, w, tx in ((.45, 5.9, 'SNACK BAR PAPILLON'), (CA - .2, CW + .4, 'CAFÉ PAPILLON')):
        _toldo(D, f, *b(a, w), 2.98, 1.55, BX, .5); _placa(m, *f.p(U(a, w) + w / 2, 2.36, 1.50), f.n, min(w - 1., 3.6), .24, tx, tuple(x * .4 for x in BX), (.95, .92, .88))
        for u in (a + .05, a + w - .05): g0, g1 = np.array(f.p(U(u), 2.5, .05)), np.array(f.p(U(u), 2.42, 1.5)); [face(D, [g0, g1, g1 + [0, .03, 0], g0 + [0, .03, 0]], np.array([f.t[0], 0, f.t[1]]) * s, (.75, .75, .73, .4)) for s in (1, -1)]
    # letreiro redondo pendurado na esquina, caixas de contadores e janelas dos outros lados
    p = f.p(U(6.55), 3.5, .55); k = np.arange(16) * math.pi / 8
    for s in (1, -1):
        for R_, cc, o in ((.42, (.93, .91, .86), .03), (.36, BX, .036)): r = lambda i: (p[0] + f.n[0] * R_ * math.cos(k[i % 16]) + f.t[0] * o * s, p[1] + R_ * math.sin(k[i % 16]), p[2] + f.n[1] * R_ * math.cos(k[i % 16]) + f.t[1] * o * s); [face(D, [r(0), r(i), r(i + 1), r(i + 2)], np.array([f.t[0], 0, f.t[1]]) * s, (*cc, .2)) for i in range(1, 14, 2)]
        _placa(m, p[0] + f.t[0] * .0 * s, p[1], p[2], f.t * s, .5, .13, 'PAPILLON', BX, (.95, .92, .88))
    caixa(D, f, U(6.5, .05), U(6.5, .05) + .05, 3.93, 3.97, 0, .6, (.1, .1, .1), .4); caixa(D, f, *b(6.45, .5), .9, 1.5, 0, .05, (.80, .79, .75), .1, 'fcbed')
    for a, b_ in zip(c, np.roll(c, -1, 0)):
        r = Ref(a, b_, y)
        if r.n @ f.n < .5: [m.centro._estore(D, r, x, v, 1.3, 1.2) for x in np.arange(2, r.L - 2, 4.2) for v in (1., 3.9)]; tubo(D, *(r.a + r.t * .3 + r.n * .08), y - .2, e - .3, .045, (.70, .62, .55), .2, 6)
    q = f.p(U(5.6, .9), 0, -3.4); r = Ref(np.array([q[0], q[2]]), np.array([q[0], q[2]]) + f.t * .9, e); caixa(D, r, 0, .9, .6, 2.0, -.35, .35, cor, .1); caixa(D, r, -.08, .98, 2.0, 2.12, -.43, .43, (.35, .33, .32), .1); caixa(D, r, .05, .85, 2.12, 2.35, -.3, .3, (.10, .10, .10), .1)
    q = f.p(U(4., .1), 0, -4.); p = np.array([q[0], e + 1.5, q[2]]); tubo(D, q[0], q[2], e + .6, e + 1.6, .025, INOX, .5, 5); g = f.n; a = np.array([g[0] * .8, .6, g[1] * .8]); u_, v_ = np.array([f.t[0], 0, f.t[1]]), np.cross(np.array([f.t[0], 0, f.t[1]]), a); [face(D, [p + a * .2 + (u_ * math.cos(j) + v_ * math.sin(j)) * .38 for j in (i, i + .785, i + 1.571, i + 2.356)], a * s, (.80, .80, .79, .3)) for i in (0, math.pi / 2, math.pi) for s in (1, -1)]      # antena parabolica
def _escola(m, B):
    global _m; _m = m; D = B['detalhe']; al = (.90, .89, .85); y = max(_y(m, p) for p in E((722, 660), (1032, 868), (862, 748))) + .15; VD = (.10, .24, .16); rng = np.random.default_rng(4)
    for g, h, tel in ((ESC_A, 3.5, (.62, .42, .33)), (ESC_B, 6.4, (.42, .34, .31))):
        c = _anel(g); o = orient(g, -1); m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + h, al, .1, y); a, b = (E((722, 660))[0], E((862, 748))[0]) if g is ESC_A else (E((862, 748))[0], E((1032, 868))[0]); m.gable(B, o, o, y + h, .40, .35, np.array(tel), .4, al, y, 'muro_reboco', .1)
        for p, q in zip(c, np.roll(c, -1, 0)): caixa(D, Ref(p, q, y), 0, math.dist(p, q), -.8, .35, 0, .05, GRAN, 0, 'fc')
    fora = E((700, 900))[0] - E((850, 700))[0]; f = lado(*E((862, 748), (1032, 868)), y, fora); s = f.t @ (E((1032, 868))[0] - E((862, 748))[0]) > 0; U = lambda r, a, w: a if s else r.L - a - w
    def grupo(r, a, v, n, w=1.75, h=1.45):
        caixa(D, r, U(r, a, n * (w + .35) + .35), U(r, a, n * (w + .35) + .35) + n * (w + .35) + .35, v - .15, v + h + .15, 0, .05, GRAN, 0, 'fcbed')
        for k in range(n):
            u = U(r, a + .35 + k * (w + .35), w); caixa(D, r, u, u + w, v, v + h, .05, .07, VD, .1, 'f'); caixa(D, r, u + .06, u + w - .06, v + .06, v + h - .06, .07, .08, VIDRO, .9, 'f')
            for x in (.33, .66): caixa(D, r, u + w * x - .02, u + w * x + .02, v, v + h, .08, .1, VD, .1, 'f')
            if v < 2: [caixa(D, r, u + x, u + x + .2, v + z, v + z + .2, .085, .09, c, .1, 'f') for x, z, c in zip(rng.uniform(.15, w - .35, 4), rng.uniform(.2, h - .4, 4), ((.95, .75, .15), (.90, .35, .25), (.30, .65, .85), (.55, .80, .30)))]
    grupo(f, 1.2, 1.1, 3); grupo(f, 1.2, 4.1, 3)
    def porta(r, a):
        u = U(r, a, 1.5); caixa(D, r, u - .35, u + 1.85, 0, 2.75, 0, .08, GRAN, 0, 'fced'); caixa(D, r, u, u + 1.5, 0, 2.05, .08, .1, VD, .1, 'f'); k = np.linspace(0, math.pi, 9); [face(D, [r.p(u + .75, 2.05, .1), r.p(u + .75 + R * math.cos(i), 2.05 + R * math.sin(i), .1), r.p(u + .75 + R * math.cos(j), 2.05 + R * math.sin(j), .1), r.p(u + .75, 2.05, .1)], (r.n[0], 0, r.n[1]), (*c, .1)) for i, j in zip(k[:-1], k[1:]) for R, c in ((.75, VD),)]
        [caixa(D, r, u + .75 + 1.02 * math.cos(i) - .14, u + .75 + 1.02 * math.cos(i) + .14, 2.05 + 1.02 * math.sin(i) - .14, 2.05 + 1.02 * math.sin(i) + .14, .02, .1, GRAN, 0, 'fcbed') for i in np.linspace(0, math.pi, 9)]
    porta(f, 11.2); u = U(f, 11.65, .6); caixa(D, f, u - .15, u + .75, 3.95, 5.55, 0, .06, GRAN, 0, 'fcbed'); caixa(D, f, u, u + .6, 4.1, 5.4, .06, .08, VIDRO, .9, 'f'); w = lado(*E((722, 660), (862, 748)), y, fora); porta(w, 1.2); grupo(w, 4.2, 1.1, 3)
    # alpendre envidracado do lado do campo
    a, b, c, d = E((931, 663), (1101, 783), (1130, 745), (962, 624)); r = lado(d, c, y, d - a)
    for p, q in ((d, c), (b, c)):
        k = lado(p, q, y, (p + q) / 2 - (a + b) / 2); n = max(1, round(k.L / 1.7)); caixa(D, k, 0, k.L, -.6, .35, -.1, 0, GRAN, 0, 'ftc'); caixa(D, k, 0, k.L, .35, 2.35, -.06, -.04, VIDRO, .9, 'ft'); [caixa(D, k, u - .05, u + .05, .3, 2.45, -.1, 0, VD, .1, 'fted') for u in np.linspace(.05, k.L - .05, n + 1)]; caixa(D, k, 0, k.L, 2.35, 2.5, -.1, .02, VD, .1, 'fcbt')
    s0 = (d - a) / math.dist(d, a) * .35; t0 = (b - a) / math.dist(b, a) * .3; v = np.array([(*(a - t0), y + 3.7), (*(b + t0), y + 3.7), (*(c + s0 + t0), y + 2.45), (*(d + s0 - t0), y + 2.45)]); m._roof(B['telhado'], v[:, :2], v[:, 2], np.array([0, 1, 2, 0, 2, 3]), np.array([.60, .42, .34]), .4)
# ---------------------------------------------------------------- exteriores
def _gradeamento(m, pts, hm, hg, cor, base=None):
    """Muro baixo que acompanha o terreno, com gradeamento de ferro por cima."""
    c = np.array(LineString(pts).segmentize(3.).coords); hs = [max(_y(m, p) for p in (q, q + [.5, 0], q - [.5, 0], q + [0, .5], q - [0, .5])) + hm for q in c]
    for a, b, h0, h1 in zip(c[:-1], c[1:], hs[:-1], hs[1:]):
        murete(m, a, b, min(_y(m, a), _y(m, b)) - 1., h0, h1, cor)
        if hg: d = b - a; [face(m.chunks[m.cid(*a)]['gradil'], [(a[0], h0, a[1]), (b[0], h1, b[1]), (b[0], h1 + hg, b[1]), (a[0], h0 + hg, a[1])], (-d[1] * s, 0, d[0] * s), (*FERRO, 1), ((0, 0), (math.dist(a, b), 0), (math.dist(a, b), 1), (0, 1))) for s in (1,)]
def _ext_palheira(m):
    VM = (.70, .08, .10)
    for k, p in enumerate(L((985, 800), (960, 830), (930, 862), (900, 885), (985, 875))): _sol(m, p, VM if k != 2 else (.92, .90, .84)); _mesa(m, p + [.1, .1], (.65, .10, .10), k)
    for p in L((1015, 780), (1015, 820)): _mesa(m, p, (.65, .10, .10), .4)
    c = (.72, .72, .70); [_gradeamento(m, q, h, 0, c) for q, h in ((L((985, 765), (790, 930), (1040, 938)), 1.05), (L((1010, 736), (1085, 682), (1240, 642), (1384, 614), (1365, 958), (1040, 938)), .95))]
    for a, b in ((L((985, 765))[0], L((968, 738))[0]), (L((1010, 736))[0], L((1030, 758))[0])): r = Ref(a, b, max(_y(m, a), _y(m, b))); caixa(m.chunks[m.cid(*a)]['mobil'], r, 0, r.L, .08, 1.25, -.03, .03, (.42, .52, .60), .1, 'ftced')      # portao aberto
def _ext_papillon(m):
    """Esplanada em pedra irregular, muro baixo com pilares e grade branca, sebe, iucas, portao duplo do 214 e mobiliario."""
    import jardins, marzido
    BX = (.24, .025, .05); be = (.90, .76, .66); a, b = C((768, 574), (925, 472)); W = math.dist(a, b); t = (b - a) / W; n = np.array([-t[1], t[0]]); n = n if n @ (PAPI.centroid.coords[0] - a) > 0 else -n; rng = np.random.default_rng(3); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; d = np.array(C((815, 592))[0] - C((928, 514))[0]); esq = t @ d < 0      # a: lado de poente
    q = lambda u, o: a + t * (u if not esq else u) + n * o
    # pavimento: pedras irregulares de varios tons com junta clara; mosaico na segunda entrada
    zona = Polygon([q(.1, .15), q(W - .1, .15), q(W - .1, 40), q(.1, 40)]).intersection(TERR_C).difference(PAPI.buffer(.02)); m.drape(zona, 'detalhe', .05, attr=_cor((.62, .57, .50))); x0, z0, x1, z1 = zona.bounds
    pts = np.array([(x + rng.uniform(-.24, .24), z + rng.uniform(-.24, .24)) for x in np.arange(x0 - 1, x1 + 1, .78) for z in np.arange(z0 - 1, z1 + 1, .78)]); perto = zona.buffer(-.05).intersection(Polygon([q(0, 0), q(W, 0), q(W, 7.4), q(0, 7.4)]))
    for g in shapely.voronoi_polygons(shapely.MultiPoint(pts)).geoms:
        for h in m.polys(g.buffer(-.045).simplify(.04).intersection(perto)):
            if h.area > .05: k = rng.uniform(.82, 1.12); m.drape(h, 'detalhe', .058, attr=_cor(tuple(np.array(((.50, .42, .34), (.46, .41, .36), (.56, .46, .36), (.44, .37, .31))[rng.integers(4)]) * k)))
    # muro da rua com dois vaos
    v1, v2 = W * .30, W * .74; vaos = ((0, v1), (v1 + 1.5, v2), (v2 + 1.7, W))
    for u0, u1 in vaos:
        p, r_ = q(u0, 0), q(u1, 0); _gradeamento(m, (p, r_), .55, 0, be); k = max(1, round((u1 - u0) / 2.3)); K = [p + (r_ - p) * i / k for i in range(k + 1)]
        for i, c in enumerate(K): r = Ref(c - t * .16, c + t * .16, _y(m, c)); caixa(m.chunks[m.cid(*c)]['muro_reboco'], r, 0, .32, -.5, 1.32, -.16, .16, be, .1, 'fted'); caixa(m.chunks[m.cid(*c)]['muro_reboco'], r, -.04, .36, 1.32, 1.40, -.2, .2, (.86, .82, .76), .1)
        for c0, c1 in zip(K[:-1], K[1:]):
            ya, yb = _y(m, c0) + .57, _y(m, c1) + .57; r = Ref(c0 + t * .17, c1 - t * .17, 0)
            for z in (.08, .62): [face(D, [r.p(0, ya + z, .02 * s), r.p(r.L, yb + z, .02 * s), r.p(r.L, yb + z + .05, .02 * s), r.p(0, ya + z + .05, .02 * s)], r.d3(0, 0, s), (*BRANCO, .1)) for s in (1, -1)]
            for v in np.arange(.08, r.L, .13): yy = ya + (yb - ya) * v / r.L; o = r.a + r.t * v; tubo(D, *o, yy + .08, yy + .66, .013, BRANCO, .1, 4)
    for u, w, mos in ((v1, 1.5, False), (v2, 1.7, True)):
        if mos: [m.drape(Polygon([q(u + i * w / 6, -.1 + j * .28), q(u + (i + 1) * w / 6, -.1 + j * .28), q(u + (i + 1) * w / 6, .18 + j * .28), q(u + i * w / 6, .18 + j * .28)]), 'detalhe', .066, attr=_cor((.86, .84, .78) if (i + j) % 2 else (.36, .22, .18))) for i in range(6) for j in range(6)]
        else:
            for j in range(2): p = q(u, .1 + j * .32); r = Ref(p, p + t * w, _y(m, q(u + w / 2, .5)) - .02); caixa(m.chunks[m.cid(*p)]['detalhe'], r, 0, w, -.3, .07 + .02 * j, -.16, .16, (.66, .62, .56), 0, 'ftced')
    # lados do lote; portao duplo branco, numero no pilar e armario de contadores do lado poente
    for l in (C((768, 574), (885, 722)), C((925, 472), (1030, 622))): _gradeamento(m, l, 1.0, 0, be)
    p0 = a - t * 3.6; yp = _y(m, p0 + t * 1.7); [caixa(m.chunks[m.cid(*c)]['muro_reboco'], Ref(c - t * .18, c + t * .18, _y(m, c)), 0, .36, -.5, 1.75, -.18, .18, be, .1, 'fcted') for c in (p0, a - t * .1)]
    for u0, u1 in ((.22, 1.66), (1.70, 3.14)): r = Ref(p0 + t * u0, p0 + t * u1, yp); marzido._portao(m.chunks[m.cid(*p0)]['detalhe'], r if r.n @ -n > 0 else Ref(p0 + t * u1, p0 + t * u0, yp), 0, 1.44, .1, 1.55)
    r = lado(a - t * .26, a + t * .06, _y(m, a), -n); _placa(m, *r.p(.16, 1.45, .10), r.n, .24, .15, '214', be, (.05, .05, .05)); r = lado(p0 - t * 1.0, p0 - t * .3, _y(m, p0), -n); caixa(m.chunks[m.cid(*p0)]['mobil'], r, 0, .7, -.1, 1.15, -.15, .15, (.72, .72, .68), .1)
    # verde: sebe verde e amarela, iucas e arvore redonda do lado nascente
    jardins._sebe(m, q(.35, .55), q(v1 - .2, .55), 1.05, .7, rng); jardins._sebe(m, q(v2 + 2., .55), q(W - .3, .55), .95, .7, rng)
    for u, o, h in ((1.0, 1.4, 1.5), (W - 1.0, 1.5, 1.1)): p = q(u, o); marzido._iuca(m.chunks[m.cid(*p)]['detalhe'], p, _y(m, p), h, rng)
    [jardins._hortensia(m, *q(u, 1.25), rng, (.85, .70, .14)) for u in (.9, 1.9, W - 2.2, W - 1.5)]
    # moldura bordeaux que fecha a esplanada do snack-bar, com vidro em baixo
    f = lado(*C((815, 592), (928, 514)), 0, -n); Lf = f.L; dir_ = f.t @ d > 0; lad = lambda u, o: f.a + f.t * (u if dir_ else Lf - u) + f.n * o; F_ = [lad(.3, 1.7), lad(.3, 3.6), lad(3.0, 3.6)]; G_ = [lad(4.3, 3.6), lad(6.6, 3.6), lad(6.6, 1.7)]
    for cam in (F_, G_):
        for p, r_ in zip(cam[:-1], cam[1:]):
            r = Ref(p, r_, _y(m, (p + r_) / 2) + .05); E_ = m.chunks[m.cid(*p)]['detalhe']; k = max(1, round(r.L / 1.35)); [caixa(E_, r, max(0, r.L * i / k - .03), max(0, r.L * i / k - .03) + .06, 0, 1.55, -.03, .03, BX, .2, 'fted') for i in range(k + 1)]; [caixa(E_, r, 0, r.L, v, v + .06, -.03, .03, BX, .2, 'fctb') for v in (.05, .78, 1.52)]; caixa(E_, r, .03, r.L - .03, .11, .78, -.008, .008, (.40, .44, .46), .9, 'ft')
    # mesas, guarda-sois fechados, vasos e a ardosia com o nome
    ES, ME = (.10, .10, .11), (.55, .56, .57)
    for k, (u, o) in enumerate(((1.5, 2.6), (3.6, 2.5), (5.4, 2.6), (8.2, 2.7), (10.6, 2.6), (13.0, 2.8), (9.4, 4.3), (12.0, 4.4))):
        p = lad(u, o)
        if zona.buffer(-.8).contains(Point(p)): _mesa(m, p, ES if k % 3 else ME, k * .8); k % 2 == 0 and _guarda_sol(m, p + f.t * .75, BX)
    for u, o in ((7.0, .4), (14.8, .5), (.35, .9), (7.0, 1.3)):
        p = lad(u, o); y = _y(m, p) + .05; E_ = m.chunks[m.cid(*p)]['detalhe']; tubo(E_, *p, y, y + .42, .19, (.46, .22, .14), .1, 9); m.locais.cica(E_, *p, y + .32, .42)
    p = lad(7.15, 2.3); y = _y(m, p) + .05; r = lado(p - f.t * .32, p + f.t * .32, y, f.n); caixa(m.chunks[m.cid(*p)]['mobil'], r, 0, .64, .05, 1.1, -.03, .03, (.10, .11, .12), .1); _placa(m, *r.p(.32, .85, -.02), r.n, .52, .13, 'Café Papillon', (.10, .11, .12), (.93, .92, .88))
    # carros ao longo da rua para nascente, meio em cima do passeio para a faixa ficar livre
    av = next(r for r in m.roads if r.name == 'Avenida do Padrão' and r.g.distance(PAPI) < 25); s = av.g.project(Point(b)); sg = 1 if np.array(av.g.interpolate(min(s + 5, av.g.length)).coords[0]) @ t > np.array(av.g.interpolate(max(s - 5, 0)).coords[0]) @ t else -1
    for k in (8, 14, 26):
        u = (s + sg * k) * av.L / av.g.length
        if not 3 < u < av.L - 3: continue
        T_ = np.array(m.tang(av, u)); c = np.array(m.at(av, u)); l = np.array([-T_[1], T_[0]]); l = l if l @ n > 0 else -l; c = c + l * (av.w / 2 + .05); m.props.append(dict(t='carro', x=round(float(c[0]), 2), y=round(_y(m, c) + .05, 2), z=round(float(c[1]), 2), r=round(math.atan2(*(T_ * (1 if T_[0] * l[1] - T_[1] * l[0] > 0 else -1))), 3), mod=int(rng.integers(4))))
def _guarda_sol(m, p, cor):
    """Guarda-sol fechado, com o pe em cimento."""
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p) + .05; tubo(D, *p, y, y + 2.75, .025, (.85, .85, .83), .1, 5); tubo(D, *p, y, y + .1, .24, (.45, .44, .42), 0, 8); k = np.arange(9) * math.pi / 4; g = lambda r, h, a: (p[0] + r * math.cos(a), y + h, p[1] + r * math.sin(a))
    for i, (a, b) in enumerate(zip(k[:-1], k[1:])): n = np.array([math.cos((a + b) / 2), .1, math.sin((a + b) / 2)]); c = tuple(x * (1. if i % 2 else .8) for x in cor); face(D, [g(.17, 1.0, a), g(.17, 1.0, b), g(.12, 1.9, b), g(.12, 1.9, a)], n, (*c, .1)); face(D, [g(.12, 1.9, a), g(.12, 1.9, b), g(.02, 2.68, b), g(.02, 2.68, a)], n, (*c, .1))
def _ext_escola(m):
    cz = (.74, .73, .69); _gradeamento(m, M_N, .55, .95, cz); _gradeamento(m, M_F, 1.1, .95, cz); _gradeamento(m, M_T, .9, 0, cz); c = np.array(LineString(M_T).segmentize(6).coords)
    for a, b in zip(c[:-1], c[1:]):
        if Point((a + b) / 2).distance(CAMPO_E) < 6: rede(m.chunks[m.cid(*a)]['detalhe'], a, b, _y(m, a) + .8, _y(m, b) + .8, 2.6, (.16, .32, .24))
    a, b = PORT_E; y = max(_y(m, a), _y(m, b)); r = Ref(a, b, y); [caixa(m.chunks[m.cid(*a)]['muro_reboco'], Ref(q - r.t * .22, q + r.t * .22, _y(m, q)), 0, .44, -.5, 2.1, -.22, .22, GRAN, .1, 'fcted') for q in (a, b)]; q = a + r.t * .25; f = b - r.t * .25; face(m.chunks[m.cid(*a)]['gradil'], [(q[0], y + .05, q[1]), (f[0], y + .05, f[1]), (f[0], y + 1.75, f[1]), (q[0], y + 1.75, q[1])], (r.n[0], 0, r.n[1]), (*FERRO, 1), ((0, 0), (r.L, 0), (r.L, 1), (0, 1)))
    m.drape(CAMPO_E, 'detalhe', .05, attr=_cor((.25, .38, .28))); q = _anel(CAMPO_E); i = int(np.argmin([math.dist(q[k], E((975, 412))[0]) for k in range(4)])); q = np.roll(q, -i, 0); l = [CAMPO_E.exterior]; p = [E((975, 412))[0], E((1186, 582))[0], E((1108, 676))[0], E((897, 502))[0]]; l += [LineString([(p[0] + p[1]) / 2, (p[2] + p[3]) / 2])]
    for u, v in ((p[0], p[3]), (p[1], p[2])): l.append(Point((u + v) / 2).buffer(3.4).exterior)
    m.drape(shapely.union_all(l).buffer(.05).intersection(CAMPO_E), 'detalhe', .065, attr=_cor((.90, .91, .88)))
    for (u, v), d in (((p[0], p[3]), p[1] - p[0]), ((p[1], p[2]), p[0] - p[1])):       # balizas
        o = (u + v) / 2; t = (v - u) / math.dist(u, v); y = _y(m, o); D = m.chunks[m.cid(*o)]['mobil']; [tubo(D, *(o + t * s * 1.5), y, y + 2, .05, BRANCO, .1, 5) for s in (1, -1)]; caixa(D, Ref(o - t * 1.5, o + t * 1.5, y), 0, 3, 1.95, 2.05, -.05, .05, BRANCO, .1, 'fctb')
    o = E((1085, 838))[0]; D = m.chunks[m.cid(*o)]['mobil']; y = _y(m, o); tubo(D, *o, y, y + 3.1, .07, (.12, .32, .62), .1, 6); r = lado(*(E((1058, 832))[0], E((1082, 802))[0]), y, E((1200, 900))[0] - o); r = Ref(o - r.t * .9, o + r.t * .9, y); caixa(D, r, 0, 1.8, 2.7, 3.8, .1, .15, BRANCO, .1, 'fctbed'); caixa(D, r, .6, 1.2, 2.85, 3.3, .15, .16, (.2, .2, .2), .1, 'f'); caixa(D, r, .65, 1.15, 2.85, 2.88, .16, .6, (.85, .35, .12), .1, 'fctb')       # cesto
    q = E((742, 700), (925, 855)); murete(m, *q, min(_y(m, p) for p in q) - .5, *[_y(m, p) + .28 for p in q], (.86, .80, .55), .5); p = E((800, 830))[0]; r = Ref(p, p + [1.6, .3], _y(m, p)); caixa(m.chunks[m.cid(*p)]['detalhe'], r, 0, 1.6, .38, .45, -.25, .25, (.15, .45, .85), .1, 'fctbed'); [caixa(m.chunks[m.cid(*p)]['detalhe'], r, u, u + .1, 0, .4, -.2, .2, (.15, .45, .85), .1, 'fted') for u in (.1, 1.4)]
    # placa de Vila Maior na esquina
    p = E((848, 1098))[0]; y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .2, y + 3.6, .06, (.12, .12, .12), .1, 6); t = np.array([-.42, .91]); r = lado(p - t * 1.05, p + t * 1.05, y, np.array([1., .4])); caixa(D, r, 0, 2.1, 2.3, 3.6, -.05, .05, (.80, .81, .80), .1, 'fctbed'); _placa(m, *r.p(1.15, 3.33, .07), r.n, 1.7, .3, 'VILA MAIOR', (.80, .81, .80), (.12, .12, .12))
    for k, w in enumerate((1.25, 1.1, .5, 1.2)): caixa(D, r, .2, .2 + w, 2.98 - k * .17, 3.04 - k * .17, .05, .056, (.25, .25, .25), .1, 'f')
    caixa(D, r, 1.55, 1.9, 2.72, 2.78, .05, .056, (.1, .1, .1), .1, 'f'); face(D, [r.p(1.8, 2.62, .057), r.p(2., 2.75, .057), r.p(1.8, 2.88, .057), r.p(1.8, 2.75, .057)], (r.n[0], 0, r.n[1]), (.1, .1, .1, .1))
def _torre(m, p):
    """Poste metalico em trelica da linha eletrica."""
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p) - .3; H = 23.; w = lambda h: 1.15 * (1 - h / H * .8); c = (.55, .42, .38); K = [np.array(k) for k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    def barra(a, b, e=.05): a, b = np.array(a), np.array(b); d = b - a; n = np.cross(d, (0.3, .9, .2)); n = n / np.linalg.norm(n) * e; o = np.cross(d, n); o = o / np.linalg.norm(o) * e; [face(D, [a - i, b - i, b + i, a + i], j * s, (*c, .1)) for i, j in ((n, o), (o, n)) for s in (1, -1)]
    P_ = lambda k, h: (p[0] + K[k % 4][0] * w(h), y + h, p[1] + K[k % 4][1] * w(h)); hs = np.r_[np.linspace(0, H, 11)]
    for k in range(4): barra(P_(k, 0), P_(k, H), .07); [barra(P_(k + (i % 2), a), P_(k + 1 - (i % 2), b), .035) for i, (a, b) in enumerate(zip(hs[:-1], hs[1:]))]
    for h in (H - 1, H - 4): barra((p[0] - 2.6, y + h, p[1]), (p[0] + 2.6, y + h, p[1]), .08)
def _industrial(m):
    r = _rua(m, L_NORTE); g = r.g; s0 = g.project(Point(EIXO[-1])); T = lambda s: np.array(m.tang(r, s)); at = lambda s: np.array(m.at(r, s)); zs = {}
    ab = {sg: sorted((LI.project(Point(X((float(np.interp(z, EIXO[:, 1] - X((0, 0))[0, 1], EIXO[:, 0] - X((0, 0))[0, 0])), z))[0])), w) for l, z, w in ACESSOS if l == sg) for sg in (-1, 1)}
    P = lambda s, sg, o: (lambda q, t: q + np.array([-t[1], t[0]]) * -sg * o)(np.array(LI.interpolate(s).coords[0]), (lambda a, b: (b - a) / math.dist(a, b))(np.array(LI.interpolate(max(s - 1, 0)).coords[0]), np.array(LI.interpolate(min(s + 1, LI.length)).coords[0])))      # a contar da rotunda para sul; sg 1 nascente
    rng = np.random.default_rng(21); via = [q.g.buffer(q.w / 2 + 1.5) for q in m.roads if q is not r and q.g.distance(LI) < 30 and q.name != 'Rua da Zona Industrial']; via = shapely.union_all(via)
    for sg in (-1, 1):
        livre = [(max(a, 8), min(b, LI.length - 4)) for a, b in zip([8] + [s + w for s, w in ab[sg]], [s - w for s, w in ab[sg]] + [LI.length])]
        for k, (a, b) in enumerate(livre):
            if b - a < 3: continue
            pts = [P(s, sg, L_NORTE / 2 + 2.15) for s in np.linspace(a, b, max(2, int((b - a) / 4) + 1))]; l = LineString(pts).difference(m.BU.intersection(LI.buffer(40)).buffer(.3)).difference(via)
            for q in m.lines(l):
                if q.length > 2: _gradeamento(m, q.coords, (.55, .9, .7)[k % 3], (1.1, 0, 1.)[k % 3], ((.78, .77, .74), (.86, .85, .82), (.64, .64, .62))[k % 3])
            s = a + rng.uniform(1.5, 4)       # carros estacionados, com lugares vazios pelo meio
            while s < b - 3:
                if rng.random() < .30: p = P(s, sg, L_NORTE / 2 - 1.05); t = P(s + 1, sg, 5) - P(s - 1, sg, 5); m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(t[0], t[1]) + (math.pi if sg < 0 else 0) + rng.uniform(-.03, .03), 3), mod=int(rng.integers(4))))
                s += 5.6
    # frente dos pavilhoes virada para a rua: faixa de cor, janelas dos escritorios, montra e portao
    COR = ((.62, .12, .12), (.13, .15, .18), (.14, .30, .52), (.80, .80, .78), (.24, .26, .28), (.52, .14, .14), (.20, .40, .32)); k = 0
    for b, p in m.bld:
        d = b.distance(LI)
        if b.area < 420 or d > 34 or not CENTRO_Z.contains(b.centroid): continue
        o = b.minimum_rotated_rectangle; o = o if b.area / o.area > .86 else b; c = np.array(orient(o, -1).exterior.coords)[:-1]; ls = [(LI.distance(Point((u + v) / 2)), i) for i, (u, v) in enumerate(zip(c, np.roll(c, -1, 0))) if math.dist(u, v) > 9]
        if not ls: continue
        i = min(ls)[1]; ty = m.bil(m.H, *np.array(orient(b, -1).exterior.coords)[:-1].T); y = float(np.median(ty)) + max(0, float(ty.max()) - float(np.median(ty))) * .5; f = lado(c[i], c[(i + 1) % 4 if len(c) == 4 else (i + 1) % len(c)], y, np.array(LI.interpolate(LI.project(b.centroid)).coords[0]) - np.array([b.centroid.x, b.centroid.y])); D = m.chunks[m.cid(*f.a)]['detalhe']; h = float(np.clip(p.get('height') or 7.5, 5, 12)); cr = COR[k % 7]; k += 1; W = f.L; nv = p.get('nave') or {}; cr = tuple(nv.get('faixa', cr))
        caixa(D, f, .1, W - .1, h - 1.35, h - .15, .02, .12, cr, .1, 'fcbed'); e = W * .55 if k % 2 else 0; caixa(D, f, .4 + e, W * .45 - .2 + e, 0, h - 1.4, .02, .07, tuple(nv.get('painel', (.80, .80, .78) if k % 3 else (.30, .31, .33))), .1, 'fced')
        n = max(2, int(W * .42 / 2.4)); [m.centro._montra(D, f, .9 + e + j * 2.4, 3.7, 1.9, 1.3, CAIX) for j in range(n) if h > 6.4 and .9 + e + j * 2.4 + 1.9 < W * .45 + e]; m.centro._montra(D, f, .9 + e, .1, min(W * .45 - 1.6, 5.4), 2.4, CAIX, 3)
        q = W * .72 if not e else W * .22; caixa(D, f, q - 2.1, q + 2.1, 0, min(4.3, h - 1.6), .02, .09, (.62, .64, .66) if k % 2 else cr, .1, 'fced'); [caixa(D, f, q - 2.05, q + 2.05, v, v + .04, .09, .1, (.35, .36, .38), .1, 'f') for v in np.arange(.5, min(4.2, h - 1.7), .5)]
    q = X((-905.5, 104))[0]; _torre(m, q)
    # guardas azuis e passeios do viaduto
    u = _rua(m, L_SUL); s = np.nonzero(u.deck)[0]
    if len(s):
        a, b = max(u.t[s[0]] - 3.5, 0), min(u.t[s[-1]] + 3.5, u.L); v = np.linspace(a, b, max(2, int((b - a) / 2) + 1)); c = np.array([m.at(u, x) for x in v]); h = np.interp(v, u.t, u.h) + .035; t = np.array([m.tang(u, x) for x in v]); n = np.c_[-t[:, 1], t[:, 0]]; AZ = (.07, .16, .52)
        for sg in (1, -1):
            i, e = c + n * sg * (L_SUL / 2), c + n * sg * (L_SUL / 2 + 1.5); g = c + n * sg * (L_SUL / 2 + 1.42)
            for j in range(len(v) - 1):
                B = m.chunks[m.cid(*c[j])]; q3 = lambda p, k, d: (p[k][0], h[k] + d, p[k][1]); w = (0, 0, 0, 0); at_ = (.84, 0, 0, 1); face(B['muro_reboco'], [q3(i, j, .16), q3(i, j + 1, .16), q3(e, j + 1, .16), q3(e, j, .16)], (0, 1, 0), (.70, .68, .63, .1)); face(B['muro_reboco'], [q3(i, j, -.1), q3(i, j + 1, -.1), q3(i, j + 1, .16), q3(i, j, .16)], (-n[j][0] * sg, 0, -n[j][1] * sg), (.62, .61, .58, .1)); M = B['mobil']
                for z, k in ((.98, .09), (.72, .05), (.50, .05), (.28, .05)):
                    for f, o in ((.03, 1), (-.03, -1)): p = g + n * sg * f; face(M, [q3(p, j, .16 + z), q3(p, j + 1, .16 + z), q3(p, j + 1, .16 + z + k), q3(p, j, .16 + z + k)], (n[j][0] * sg * o, 0, n[j][1] * sg * o), (*AZ, .1))
                p = g + n * sg * .05; o = g - n * sg * .05; face(M, [q3(o, j, 1.23), q3(o, j + 1, 1.23), q3(p, j + 1, 1.23), q3(p, j, 1.23)], (0, 1, 0), (*AZ, .1)); r_ = Ref(g[j] - t[j] * .05, g[j] + t[j] * .05, h[j]); caixa(M, r_, 0, .1, .1, 1.22, -.07, .07, AZ, .1, 'fted')
def exteriores(m, CHAO):
    bar75.exteriores(m, CHAO); quinta.exteriores(m, CHAO); capelas.exteriores(m, CHAO); [q.exteriores(m, CHAO) for q in OUTROS]
    if not feito(m): return
    _ext_palheira(m); _ext_papillon(m); _ext_escola(m); _industrial(m); via = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.1), m.BU.intersection(g.buffer(5)), m.SW.intersection(g.buffer(5))]))
    z = shapely.union_all([b.buffer(13) for b, _ in m.bld if b.area > 250 and CENTRO_Z.contains(b.centroid)] + [LI.buffer(24)]).buffer(6).buffer(-6).intersection(CENTRO_Z).difference(shapely.union_all(RELVA_Z + TERRA_Z)); perto = LI.buffer(27)
    for g, k, c in ((ESPL_L, 255, 205), (LOTE_L.difference(ESPL_L), 0, 165), (TERR_C, 85, 175), (LOTE_E.difference(shapely.union_all([RELVA_E, CAMPO_E])), 0, 96), (z.difference(perto), 0, 150), (z.intersection(perto), 0, 122)): CHAO += [(q, k, c) for q in m.polys(via(g)) if q.area > 1]
    m.OCUPADO += [LOTE_L, TERR_C, LOTE_E, *m.polys(z)]
def mato(m): return [g for q in OUTROS if hasattr(q, 'mato') for g in q.mato(m)]
def relvados(m): return [RELVA_E, *RELVA_Z, *quinta.relvados(m), *capelas.relvados(m), *[g for q in OUTROS for g in q.relvados(m)]] if feito(m) else [g for q in OUTROS for g in q.relvados(m)]
def arvores(m):
    """(x, z, tipo, escala) vistas na ortofoto."""
    if not feito(m): return [a for q in OUTROS for a in q.arvores(m)]
    return [(*p, 2, s) for p, s in zip(E((590, 800), (690, 905), (905, 1108), (1048, 925), (1222, 775), (1290, 655)), (.8, .95, .5, .6, .75, .8))] + [(*p, 3, 1.1) for p in CURVA] + [(*p, 2, s) for p, s in zip(X((-811.5, -178), (-822.5, -71), (-823.5, -66), (-846, 14), (-798, -370), (-795, -366)), (.7, .55, .5, .5, .5, .4))] + quinta.arvores(m) + capelas.arvores(m) + [a for q in OUTROS for a in q.arvores(m)]
