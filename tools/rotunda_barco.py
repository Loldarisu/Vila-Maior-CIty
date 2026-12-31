"""Rotunda do barco, em Canedo, e o que ha a volta: passeios com lancil, canteiros, esplanada, parque do Continente e parque a nascente. Pedido pelo dono do projeto a 31/12/2026. Chamado por bairros.py; o barco e o supermercado desenham-se em referencias.py.
Real, medido nas Ortofotos 2021 da DGT: contornos dos passeios, canteiros, parques, coberturas solares, separadores e muros. Visto no Street View, so como referencia: materiais, grade clara, arvores, paineis. Estimado: alturas, tons, que lugares estao ocupados. Os paineis grandes ficam sem publicidade."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
import ruas
from ruas import Ref, caixa, face, tubo
from referencias import X, SOLAR, LOTES, dentro
from gassamar import lado
from bar75 import _y
from canedo import _muro

A = lambda *p: X(*[(258 + x * .08, -240 + z * .08) for x, z in p])       # pontos lidos na ortofoto, a norte
B = lambda *p: X(*[(250 + x * .08, -160 + z * .08) for x, z in p])       # a sul
PARQ_C = Polygon(X(*[(225 + x * .09, -235 + z * .09) for x, z in ((500, 40), (560, 4), (640, 40), (688, 105), (718, 210), (727, 330), (718, 540), (692, 660), (610, 780), (500, 858), (405, 902), (335, 880), (270, 805), (165, 795), (125, 735), (240, 500))]))       # parque do Continente
NOMES = (); CLARO, CINZ, CASCA, SEIXO = (.76, .77, .77), (.50, .51, .52), (.17, .10, .065), (.74, .73, .69)
ZONA = Polygon(A((-420, -40), (330, -40), (900, 160), (1260, 330), (1260, 820), (960, 1240), (960, 2240), (420, 2240), (420, 1500), (-420, 1500)))
# ---- a poente da Rua do Rio Douro: passeio largo com canteiros
LARGO = Polygon(A((425, 145), (470, 145), (530, 230), (585, 400), (592, 520), (540, 640), (505, 790), (438, 838))); CANT = [Polygon(A(*q)) for q in (((444, 207), (508, 205), (524, 254), (452, 262)), ((458, 292), (538, 287), (548, 337), (466, 345)), ((468, 378), (560, 373), (568, 424), (472, 434)), ((474, 470), (578, 460), (574, 515), (480, 525)), ((488, 615), (536, 610), (526, 640), (490, 644)))]
GRADE = A((428, 150), (437, 832), (412, 868), (352, 935), (250, 1040), (120, 1105), (-60, 1140))
TALUDE = Polygon(A((345, 20), (425, 150), (435, 832), (405, 868), (345, 930), (240, 1035), (110, 1098), (0, 1122), (0, 1090), (120, 1070), (250, 980), (340, 890), (392, 760), (408, 560), (400, 350), (370, 180), (310, 60)))
# ---- a nascente: parque com platanos e murete, e a esplanada a sul
PARQ_N = Polygon(A((835, 185), (940, 190), (1062, 292), (1112, 352), (1236, 452), (960, 688), (850, 694), (765, 678), (716, 640), (692, 580), (692, 480), (740, 370))); MURO_N = A((705, 470), (690, 560), (704, 640), (745, 690), (840, 712), (962, 704), (1090, 610), (1244, 470))
ESPL = Polygon(B((895, 255), (925, 330), (948, 440), (968, 620), (985, 780), (1015, 920), (1055, 1040), (1245, 1175), (1245, 1300), (822, 1300), (868, 1108), (838, 760), (850, 480), (868, 350))); VERDE_S = Polygon(B((938, 190), (962, 280), (985, 420), (1020, 600), (1060, 860), (1150, 1050), (1245, 1130), (1245, 1172), (1055, 1036), (1018, 920), (988, 780), (970, 620), (950, 440), (928, 320)))
MURO_S = B((652, 470), (650, 590), (668, 760), (690, 960), (700, 1180), (706, 1300))
ANEL = Polygon(A((-420, 1040), (120, 1040), (330, 900), (420, 820), (520, 700), (640, 560), (820, 640), (1060, 600), (1260, 470), (1260, 660), (1010, 940), (985, 1060), (930, 1210), (800, 1380), (720, 1480), (700, 1560), (620, 1500), (560, 1500), (420, 1420), (-420, 1520)))
NORTE = Polygon(A((520, -40), (900, -40), (900, 150), (820, 210), (700, 470), (680, 480), (740, 250), (600, 130), (500, 60)))
def feito(m): return dentro(m, ZONA)
def estradas(m, roads): pass
def pavimento(m):
    """O parque a nascente era um anel de estrada com terra ao meio: passa a alcatrao inteiro."""
    if feito(m): m.RU[1] = shapely.union_all([m.RU[1], PARQ_N, PARQ_C]).buffer(0); m.SEM_MARCAS = shapely.union_all([getattr(m, 'SEM_MARCAS', Polygon()), PARQ_N, PARQ_C.buffer(.5)])
def passeios(m):
    if not feito(m): return Polygon()
    z = ZONA.buffer(6); r = m.RALL.intersection(z).difference(shapely.union_all([PARQ_N, PARQ_C]).buffer(.1)); fx = lambda d: r.buffer(d).difference(r)
    return shapely.union_all([LARGO, ESPL, fx(2.3).intersection(ANEL), fx(1.9).intersection(NORTE), fx(1.7).intersection(LineString(MURO_S).buffer(3.5))]).difference(shapely.union_all([*CANT, VERDE_S, PARQ_N, PARQ_C, Polygon(LOTES[4])]))
def lisos(m): return [PARQ_N, PARQ_C] if feito(m) else []       # parques: superficie lisa, sem seguir os altos do relevo (assenta.py)
def limpo(): return shapely.union_all([ZONA.difference(Polygon(B((0, 520), (600, 520), (640, 1400), (0, 1400)))), ESPL, VERDE_S])
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
def _painel(m, p, q, h=3.):
    """Painel grande em postes azuis, sem publicidade."""
    r = Ref(p, q, max(_y(m, p), _y(m, q))); M = m.chunks[m.cid(*p)]['mobil']; AZ = (.05, .13, .30); [caixa(M, r, u, u + .16, -.6, 2.2 + h, -.08, .08, AZ, .3, 'fted') for u in np.linspace(.4, r.L - .56, 3)]; caixa(M, r, 0, r.L, 2.1, 2.1 + h, .08, .2, (.72, .74, .76), .2, 'fctbed'); caixa(M, r, .12, r.L - .12, 2.22, 1.98 + h, .2, .21, (.84, .85, .85), .1, 'f')
def _grade(m, pts, h=1.1, cor=CLARO):
    """Grade clara de barras ao alto."""
    for l in m.lines(LineString(pts).difference(ruas.alarga(m, .25))):
        if l.length < 1.5: continue
        c = np.array(l.simplify(.05).segmentize(2.5).coords)
        for a, b in zip(c[:-1], c[1:]):
            if math.dist(a, b) < .3: continue
            r = Ref(a, b, 0); D = m.chunks[m.cid(*a)]['detalhe']; ya, yb = _y(m, a) + .1, _y(m, b) + .1; Y = lambda u: ya + (yb - ya) * u / r.L; caixa(D, r, 0, .06, Y(0) - .3, Y(0) + h, -.03, .03, cor, .4, 'fted'); [caixa(D, r, u, u + .022, Y(u) + .1, Y(u) + h - .05, -.011, .011, cor, .4, 'fted') for u in np.arange(.2, r.L - .05, .2)]
            for v in (.1, h - .05): [face(D, [r.p(0, ya + v, s * .025), r.p(r.L, yb + v, s * .025), r.p(r.L, yb + v + .05, s * .025), r.p(0, ya + v + .05, s * .025)], r.d3(0, 0, s), (*cor, .4)) for s in (1, -1)]
def exteriores(m, CHAO):
    if not feito(m): return
    import canedo_sitios as cs, entradas, jardins
    rng = np.random.default_rng(222); cor = lambda c: lambda v: (*c, 0); livre = lambda g: g.difference(m.RALL.intersection(g.buffer(6)).buffer(.06)).difference(m.SW.intersection(g.buffer(6)))
    entradas.guia(m, ZONA)
    for i, g in enumerate(CANT):       # canteiros com lancil: casca de pinheiro com seixo claro, tufos e palmeiras baixas
        g = livre(g).buffer(-.05)
        if g.area < 1: continue
        for q in m.polys(g): m.drape(q, 'detalhe', .10, attr=cor(CASCA))
        a = np.array(g.minimum_rotated_rectangle.exterior.coords); e = max((a[1] - a[0], a[2] - a[1]), key=lambda v: np.hypot(*v)); L = float(np.hypot(*e)); e /= L; c = np.array(g.centroid.coords[0]); m.drape(LineString([c - e * L * .3, c + e * L * .3]).buffer(.5).intersection(g), 'detalhe', .12, attr=cor(SEIXO))
        for k in range(3): p = c + e * L * (k - 1) * .3; m.locais.cica(m.chunks[m.cid(*p)]['detalhe'], *p, _y(m, p) + .1, .8) if (k + i) % 2 == 0 else jardins._hortensia(m, *p, rng, (.50, .56, .30))
    _grade(m, GRADE); m.OCUPADO += [LARGO, ESPL, PARQ_N, TALUDE]
    # parque a nascente: lugares junto ao murete e murete de pedra clara
    _muro(m, MURO_N, .55, (.62, .61, .58), .3); bordas = [LineString(A((742, 372), (694, 482), (694, 580), (718, 640), (766, 678))), LineString(A((860, 690), (958, 686), (1230, 455)))]; W = []; ce = np.array(PARQ_N.centroid.coords[0])
    for f in bordas:
        for s in np.arange(1.2, f.length, 2.55):
            p, q = (np.array(f.interpolate(u).coords[0]) for u in (s, min(s + .6, f.length) if s + .6 < f.length else s - .6)); t = (q - p) / (math.dist(p, q) + 1e-9); n = np.array([-t[1], t[0]]); n = n if n @ (ce - p) > 0 else -n; W.append(LineString([p + n * .2, p + n * 4.9]).buffer(.055, cap_style=2)); c = p + t * 1.27 + n * 2.6
            if rng.random() < .4 and s + 2.55 < f.length and PARQ_N.contains(Point(c)) and entradas.cabe(m, c, n): m.props.append(dict(t='carro', x=round(float(c[0]), 2), y=round(_y(m, c) + .05, 2), z=round(float(c[1]), 2), r=round(math.atan2(-n[0], -n[1]) + rng.uniform(-.04, .04), 3), mod=int(rng.integers(4))))
    m.drape(shapely.union_all(W).intersection(PARQ_N), 'marcas', .045)
    # parque do Continente: lugares dos dois lados de cada cobertura, zonas raiadas nas pontas e passagens de peoes
    lot = LOTES[4]; W = []; H = []
    for q in SOLAR:
        c = q.mean(0); e = max((q[1] - q[0], q[2] - q[1]), key=lambda v: np.hypot(*v)); L = float(np.hypot(*e)); e = e / L; e = e if e[0] > 0 else -e; f = np.array([-e[1], e[0]]); fim = L / 2 + 5.4; W.append(LineString([c - e * L / 2, c + e * fim]).buffer(.06, cap_style=2)); [W.append(LineString([c + e * u - f * 4.8, c + e * u + f * 4.8]).buffer(.06, cap_style=2)) for u in np.arange(-L / 2, fim + .1, 2.6)]
        t = Polygon([c + e * fim - f * 4.6, c + e * fim + f * 4.6, c + e * (fim + 2.2)]); H.append(t); W.append(t.exterior.buffer(.06)); W += [LineString([c + e * (fim + k) - f * 5, c + e * (fim + k + 1.6) + f * 5]).buffer(.16, cap_style=2).intersection(t) for k in np.arange(-1.6, 2.2, .75)]; W += [LineString([c + f * 6.1 * s + e * u, c + f * 6.1 * s + e * (u + .5)]).buffer(.75, cap_style=2) for s in (1,) for u in np.arange(-L / 2, fim, 1.)]
        for s in (1, -1):
            for u in np.arange(-L / 2 + 1.3, fim - 1, 2.6):
                p = c + e * u + f * s * 2.5
                if rng.random() < .3 and entradas.cabe(m, p, f): m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(*(f * s)) + rng.uniform(-.03, .03), 3), mod=int(rng.integers(4))))
    W = shapely.union_all(W).intersection(lot.union(m.RALL.intersection(lot.buffer(8)))).difference(m.BU.intersection(lot.buffer(8))); m.drape(W, 'marcas', .045)
    # esplanada a sul: bancos, candeeiros; paineis e muro do lado de poente
    for p, t in zip(B((905, 520), (912, 700), (930, 860), (960, 1010), (1060, 1130), (900, 1180)), ((.1, 1), (.1, 1), (.15, 1), (.3, 1), (.8, .6), (1, 0))): cs._banco(m, p, t)
    [cs._candeeiro(m, p, 4.2, (.10, .11, .11)) for p in B((875, 460), (885, 640), (895, 820), (905, 1000), (1010, 1140))]; _muro(m, [p for p in MURO_S if not ruas.alarga(m, .5).contains(Point(p))], 1.3, (.88, .88, .86), .24)
    p, q = B((905, 262), (930, 350)); _painel(m, p, q); [_painel(m, a, b) for a, b in (B((430, 372), (505, 395)),) if not ruas.alarga(m, .6).intersects(LineString([a, b]))]
def relvados(m): return [q for g in (TALUDE, VERDE_S) for q in m.polys(g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.1), m.SW.intersection(g.buffer(5)), LOTES[4], PARQ_C])))] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    v = [(*p, 2, s) for p, s in zip(A((850, 215), (798, 300), (735, 405), (722, 500), (735, 610), (830, 690), (925, 690), (1010, 640), (1080, 575)), (.62, .7, .4, .6, .62, .62, .62, .62, .55))] + [(*p, 2, .55) for p in B((935, 385), (938, 470), (945, 550), (950, 640), (955, 735), (870, 660), (868, 750), (872, 812), (912, 866), (878, 918), (880, 988), (965, 1100), (1062, 1090), (1115, 1135), (920, 1155), (970, 1195), (1070, 1190), (1170, 1185))]
    v += [(*p, 4, s) for p, s in zip(A((398, 250), (402, 420), (418, 600), (412, 760), (330, 960), (210, 1050), (90, 1095)), (.9, .8, .9, .8, .9, .8, .8))]; return [q for q in v if not ruas.alarga(m, .5).contains(Point(q[:2]))]
