"""Avenida do Eleito Local e Rua Chao do Vale, em Canedo, com o troco que faltava em frente ao restaurante da N222. Pedido pelo dono do projeto com capturas a 27/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contornos dos predios, separador, lugares de estacionamento, posto e o troco que faltava. Visto no Street View, so como referencia: calcada em paralelos, numero de pisos, cores, varandas, montras, muros e escadas. Estimado: alturas, sitio exato de cada arvore, banco e candeeiro. Letreiros genericos, sem nomes de lojas."""
import copy, math
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point, box
import ruas
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete, rede
from bar75 import _y, _anel, VIDRO
from canedo import _varanda, _haste

V = lambda *p: X(*[(-165 + x * .15, 85 + z * .15) for x, z in p])       # pontos lidos na ortofoto da avenida
P = lambda *p: Polygon(V(*p))
AZJ, VERDE, BRC, CREME, SALM, TIJ = (.79, .79, .77), (.05, .22, .15), (.86, .86, .84), (.76, .73, .64), (.80, .52, .42), (.42, .15, .10)
CZE, LAN, GRAN, MET = (.30, .31, .32), (.60, .59, .56), (.52, .49, .43), (.62, .63, .64)
# ---- predios (contornos)
N0 = P((250, 232), (325, 242), (365, 398), (437, 655), (324, 690), (322, 660), (303, 655), (297, 600), (262, 468), (217, 478), (203, 422), (212, 355), (204, 326)); N1 = P((437, 655), (455, 763), (338, 794), (330, 773), (309, 768), (296, 715), (325, 690))
W1, W2, W3, W4 = P((369, 905), (489, 877), (514, 973), (401, 1010)), P((423, 992), (541, 958), (573, 1074), (457, 1105)), P((460, 1109), (575, 1076), (608, 1183), (494, 1217)), P((479, 1222), (586, 1192), (617, 1293), (510, 1324))
E1, E2S, E2C, E3 = P((838, 752), (983, 724), (1010, 856), (865, 883)), P((889, 978), (997, 955), (1020, 1060), (913, 1084)), P((913, 1084), (1062, 1051), (1082, 1160), (937, 1193)), P((712, 450), (840, 422), (866, 541), (899, 537), (921, 637), (828, 657), (820, 625), (785, 632), (765, 535), (735, 541))
GIM = P((717, 197), (1019, 113), (1067, 289), (772, 376)); LOJA = P((551, 562), (618, 545), (633, 622), (571, 638)); COB, TENDA = V((520, 486), (600, 466), (618, 543), (541, 563)), V((573, 640), (634, 624), (645, 664), (584, 680)); POSTO = P((478, 442), (606, 402), (660, 672), (668, 700), (590, 706), (560, 640))
PRED = {'el_n0': N0, 'el_n1': N1, 'el_w1': W1, 'el_w2': W2, 'el_w3': W3, 'el_w4': W4, 'el_e1': E1, 'el_e2s': E2S, 'el_e2c': E2C, 'el_e3': E3, 'el_gim': GIM, 'el_loja': LOJA}; NOMES = tuple(PRED)
TEL = {'el_w4': (150, 152, 154), 'el_e3': (205, 205, 203), 'el_gim': (128, 62, 60), 'el_loja': (196, 198, 200), 'el_e2c': (150, 110, 95)}
ZONA = P((370, 200), (420, 208), (610, 380), (780, 930), (905, 1300), (690, 1335), (565, 1335), (330, 780))
# ---- estacionamento em calcada, passeios e separador
BAIAS = [P((437, 425), (462, 418), (560, 742), (524, 745)), P((566, 850), (586, 846), (706, 1240), (668, 1250)), P((630, 392), (642, 389), (742, 705), (712, 712), (668, 520)), P((818, 850), (828, 848), (930, 1180), (890, 1190))]
SEM_MURO = P((560, 240), (760, 330), (790, 440), (945, 640), (760, 720), (640, 560), (560, 300))
LINHAS = list(BAIAS); BAIAS[3] = P((770, 850), (828, 848), (930, 1180), (878, 1190))       # riscos so junto ao passeio; a calcada chega a faixa
SEP = P((612, 800), (625, 782), (650, 778), (680, 784), (697, 800), (850, 1284), (842, 1296), (770, 1312), (752, 1306), (744, 1290)); PONTA = P((590, 716), (668, 700), (664, 722), (640, 734), (612, 734)); TRI = P((425, 262), (455, 266), (505, 272), (542, 282), (575, 330), (600, 385), (590, 398), (478, 428), (440, 320))
FRENTES = [P((325, 240), (400, 212), (437, 425), (524, 745), (510, 768), (455, 765), (437, 655)), P((489, 876), (540, 835), (556, 838), (566, 850), (668, 1250), (700, 1300), (640, 1330), (512, 1328), (617, 1293), (608, 1183), (575, 1076), (541, 960), (514, 973)), P((712, 712), (740, 716), (742, 705), (925, 650), (921, 637), (828, 657), (785, 632), (735, 541), (712, 450), (668, 520)), P((790, 745), (765, 765), (762, 790), (818, 850), (890, 1190), (905, 1262), (1000, 1225), (1085, 1185), (1082, 1160), (937, 1193), (889, 978), (872, 1000))]
# ---- o troco que faltava, visto na ortofoto e no Street View: calcada, da curva da Rua Chao do Vale ate a N222
LIGA = X((-222.3, 290.3), (-220.6, 297), (-218., 304), (-215.4, 311), (-212.2, 318.5), (-207.6, 327), (-201.5, 336.9)); ADRO = Polygon(X((-222, 312), (-213, 313.5), (-203, 318.5), (-197.8, 322.4), (-201, 333), (-206.5, 338.5), (-211, 333), (-216, 323)))
FRENTE_B = X((-214.4, 303.5), (-211, 315.4), (-175.6, 307), (-156, 301), (-137, 294), (-118, 288.2), (-104, 283.8)); PASS_B = LineString(FRENTE_B[1:]).buffer(-2.4, single_sided=True); PASS_B = PASS_B if PASS_B.distance(Point(X((-160, 306))[0])) < .5 else LineString(FRENTE_B[1:]).buffer(2.4, single_sided=True)
TRAS_B = X((-214.5, 302), (-180, 291.3), (-160.6, 285), (-141.6, 279.2), (-122.9, 273), (-107.6, 268.5)); GAR = LineString(TRAS_B).buffer(6.5, single_sided=True); GAR = GAR if GAR.distance(Point(X((-155, 276.5))[0])) < 1 else LineString(TRAS_B).buffer(-6.5, single_sided=True)
CALCADA = ('Avenida do Eleito Local', 'Rua Chão do Vale')
def feito(m): return dentro(m, ZONA) and dentro(m, LineString(LIGA))
def estradas(m, roads):
    if not feito(m): return
    from mato import _prende
    Z = box(*X((-245, 45), (25, 345)).ravel())
    for r in roads:
        if (r.name in CALCADA or r.id == 'e1e170ca11') and r.g.intersects(Z): r.surf = 2
        if not r.name and r.L < 30 and math.dist(r.xz[0], X((-94.4, 150.8))[0]) + math.dist(r.xz[-1], X((-73.7, 143.9))[0]) < 6: r.surf = 2
    mod = next(r for r in roads if r.name == 'Rua Chão do Vale' and r.g.distance(Point(LIGA[0])) < 6); p = LIGA.copy(); a = _prende(roads, p[0]); b = _prende([r for r in roads if r.name == 'Rua Principal' and r.cls == 'primary'], p[-1])
    if a is None or b is None: raise ValueError('Rua Chao do Vale solta')
    p[0], p[-1] = a, b; c = np.array(LineString(p).segmentize(4).coords)
    for _ in range(3): q = c.copy(); q[1:-1] = c[1:-1] * .5 + (c[:-2] + c[2:]) * .25; c = q
    r = copy.copy(mod); r.p = dict(mod.p, connectors=[]); r.id = 'e1e170ca11'; r.surf = 2; r.w = r.wantes = 6.8; r.oneway = r.link = False; r.xz = c; r.t = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; r.L = float(r.t[-1]); r.fix = {0., 1.}; n = len(c); r.br = np.zeros(n, bool); r.tn = np.zeros(n, bool); r.lv = np.zeros(n, int); r.g = LineString(c); roads.append(r)
def pavimento(m):
    if not feito(m): return
    sep = shapely.union_all([SEP, TRI, PONTA]); g = shapely.union_all(BAIAS + [ADRO]); casas = shapely.union_all([*PRED.values(), Polygon(np.r_[FRENTE_B, TRAS_B[::-1]])]).buffer(.4); asf = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.name == 'Rua Principal' and r.g.distance(ADRO) < 60])
    m.RU[1] = m.RU[1].difference(sep.buffer(-.3)).union(GIM.buffer(4.5, join_style=2).difference(GIM.buffer(.05)).intersection(shapely.union_all([q.g.buffer(9) for q in m.roads if q.g.distance(GIM) < 8]))).buffer(0); faixas = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.surf == 2 and r.g.intersects(ZONA)]); g = shapely.union_all([g, faixas.union(g).buffer(1.8).buffer(-1.8).intersection(shapely.union_all(BAIAS).buffer(2.5))]); m.RU[2] = shapely.union_all([m.RU[2], g.difference(casas)]).difference(sep).difference(m.RU[1].union(asf)).buffer(0)
def passeios(m):
    if not feito(m): return Polygon()
    return shapely.union_all([*[g.buffer(1.2, join_style=2).difference(shapely.union_all(BAIAS)) for g in FRENTES], PASS_B, *[g.buffer(2.6) for g in (SEP, PONTA, TRI)]]).difference(shapely.union_all([*ILHAS, POSTO]))
def limpo(): return shapely.union_all([ZONA, *[g.buffer(1.2) for g in PRED.values()], *[g.buffer(3.) for g in (*FRENTES, *BAIAS)], P((575, 300), (640, 345), (735, 440), (712, 470), (668, 520), (630, 392)), SEP, TRI, PONTA, POSTO, PASS_B.buffer(1.8), GAR, ADRO.buffer(1), LineString(LIGA).buffer(4.6)])
def _ilhas():
    """Canteiros de relva do separador, entre os caminhos em blocos."""
    c = LineString(V((655, 795), (797, 1290))); o = []; L = c.length; k = 5
    for i in range(k): a, b = 2.5 + i * (L - 4) / k, 2.5 + (i + 1) * (L - 4) / k - 3.2; o.append(shapely.ops.substring(c, a, b).buffer(4.1, cap_style=2).buffer(-1).buffer(1))
    return o + [TRI.buffer(-1.8).buffer(-1).buffer(1)]
ILHAS = _ilhas()
def edificios(m, bld):
    if not feito(m): return
    m.centro.troca(m, bld, shapely.union_all(list(PRED.values())), [(g, k, TEL.get(k, (166, 104, 82))) for k, g in PRED.items()])
def relevo(m): pass
# ---------------------------------------------------------------- fachadas
def _jan(D, r, u, v, w, h, aro, n=2, estore=0.):
    caixa(D, r, u - .05, u + w + .05, v - .05, v + h + .05, 0, .04, aro, .15, 'fcbed'); caixa(D, r, u, u + w, v, v + h, .04, .045, VIDRO, .9, 'f'); [caixa(D, r, u + w * k / n - .03, u + w * k / n + .03, v, v + h, .045, .06, aro, .15, 'f') for k in range(1, n)]
    if estore: caixa(D, r, u, u + w, v + h * (1 - estore), v + h, .045, .07, (.74, .74, .70), .1, 'fb')
def _malha(D, r, h0, h1, cor, u0=0, u1=None, p=.42):
    """Juntas dos azulejos lisos."""
    u1 = u1 or r.L; [caixa(D, r, u - .008, u + .008, h0, h1, 0, .004, cor, 0, 'f') for u in np.arange(u0 + p, u1 - .05, p)]; [caixa(D, r, u0, u1, v - .008, v + .008, 0, .004, cor, 0, 'f') for v in np.arange(h0 + p, h1 - .05, p)]
def _fachada(m, D, r, andares, aro, cp, gv, alt=(3.3, 2.9), rng=None, inv=False, toldo=None):
    """Um andar por texto, da esquerda para a direita de quem olha da rua: V varanda, J janela larga, j janela pequena, L montra, P porta do predio, G portao de garagem, E loja com estore, . parede."""
    v = 0.
    for z, s in enumerate(andares):
        s = s if inv else s[::-1]; w = r.L / len(s); h = alt[0] if z == 0 else alt[1]
        for i, q in enumerate(s):
            u = i * w; e = rng.choice((0., 0., .35, .7, .97))
            if q == 'J': b = min(2.3, w - .8); _jan(D, r, u + (w - b) / 2, v + .95, b, 1.35, aro, 3, e)
            elif q == 'j': b = min(1.3, w - .7); _jan(D, r, u + (w - b) / 2, v + 1.0, b, 1.25, aro, 2, e)
            elif q == 'V':
                _varanda(D, r, u + .15, u + w - .15, v + .02, cp if gv == 'cheia' else gv, 1.05, False, gv != 'cheia'); b = min(2.2, w - 1.); _jan(D, r, u + (w - b) / 2, v + .08, b, 2.15, aro, 2, e)
                if gv == 'cheia': caixa(D, r, u + .2, u + w - .2, v + 1.12, v + 1.16, 1.0, 1.04, (.20, .25, .23), .4, 'fctb')
            elif q in 'LE':
                a, b = u + .3, u + w - .3; caixa(D, r, a - .08, b + .08, .3, 2.85, 0, .05, aro, .15, 'fcbed'); caixa(D, r, a, b, .38, 2.78, .05, .055, (.06, .075, .08), .9, 'f'); caixa(D, r, (a + b) / 2 - .03, (a + b) / 2 + .03, .38, 2.78, .055, .08, aro, .15, 'fed')
                if q == 'E': caixa(D, r, a, b, .38, 2.78, .056, .075, (.40, .41, .41), .4, 'f'); [caixa(D, r, a, b, y, y + .02, .075, .08, (.27, .28, .28), 0, 'f') for y in np.arange(.5, 2.7, .22)]
                elif toldo and rng.random() < .55: m.bairros._toldo(D, r, a, b, 2.95, 1.1, toldo[int(rng.integers(len(toldo)))], .35)
            elif q == 'P': b = min(1.7, w - .4); a = u + (w - b) / 2; caixa(D, r, a - .1, a + b + .1, 0, 2.6, 0, .06, aro, .15, 'fced'); caixa(D, r, a, a + b, .08, 2.5, .06, .065, VIDRO, .9, 'f'); caixa(D, r, a + b / 2 - .05, a + b / 2 + .05, .08, 2.5, .065, .09, aro, .15, 'fed'); caixa(D, r, a - .3, a + b + .3, 2.72, 2.86, 0, .9, cp, .1, 'fcbed')
            elif q == 'G': b = w - .7; caixa(D, r, u + .35, u + .35 + b, 0, 2.3, 0, .04, (.80, .80, .78), .2, 'fced'); [caixa(D, r, u + .35, u + .35 + b, y, y + .02, .04, .045, (.58, .58, .57), 0, 'f') for y in np.arange(.4, 2.3, .4)]
        v += h
def _lados(g, y): c = _anel(g); ce = np.array(g.centroid.coords[0]); return [lado(c[i], c[(i + 1) % len(c)], y, Ref(c[i], c[(i + 1) % len(c)], 0).n) for i in range(len(c))]
def _corpo(m, B, g, alto, cor, cota):
    c = _anel(g); m.wall_ring(B, 'muro_reboco', c, min(min(_y(m, p) for p in c), cota) - 1, cota + alto, cor, .1, cota); return _lados(g, cota)
def _platibanda(m, B, g, y, cor, tel, e=.25):
    """Platibanda com espessura e a cobertura recuada la dentro."""
    i = g.buffer(-e, join_style=2); m.bairros._plano(m, B, i, y - .7, tel); v, k = m.tri2d(g.difference(i)); B['cobertura'].add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1, 0), v, 0, (*[x * .9 for x in cor], .1), m.up(v, k)); D = B['detalhe']
    for r in _lados(i, y): caixa(D, r, 0, r.L, -.72, 0, -.01, 0, cor, .1, 't')
def _blocos(k):
    """Por predio: cor, aro, guarda, pisos por fachada (direcao: textos do res do chao para cima)."""
    N, S, O, L = (.29, -.96), (-.29, .96), (-.96, -.29), (.96, .29)
    return dict(el_n0=(AZJ, VERDE, 'cheia', {L: ('jjPjjjjPjjj', 'VJJJVJJVJJj', 'VJJJVJJVJJj'), N: ('jjj', 'JJJ', 'JJJ'), O: ('GjjG', 'jJVj', 'jJVj')}), el_n1=(AZJ, VERDE, 'cheia', {L: ('LPPLL', 'VJJJV', 'VJJJV'), S: ('LLEj', 'VJJj', 'VJJj'), O: ('GjG', 'jVj', 'jVj')}),
        el_w1=(AZJ, VERDE, 'cheia', {L: ('LPL', 'VJV', 'VJV'), N: ('LPLE', 'VJJV', 'VJJV'), O: ('GjG', 'jJj', 'jJj')}), el_w2=(AZJ, VERDE, 'cheia', {L: ('LPLL', 'VJJV', 'VJJV'), O: ('GjGj', 'jVJj', 'jVJj')}), el_w3=(AZJ, VERDE, 'cheia', {L: ('LPEL', 'VJVJ', 'VJVJ'), O: ('GjGj', 'jVJj', 'jVJj')}),
        el_e1=(BRC, (.70, .70, .68), CZE, {O: ('LPLL', 'jjVV', 'jjVV'), N: ('LLPL', 'VJJV', 'VJJV'), S: ('jj', 'j.', 'j.'), L: ('GGj', 'jVj', 'jVj')}), el_e2c=(CREME, (.66, .66, .64), CZE, {O: ('LEPL', 'VVVV', 'VVVV'), S: ('LLPLL', 'VJJJV', 'VJJJV'), L: ('GGj', 'jJj', 'jJj')}))[k]
def casa(m, g, qual):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; D = B['detalhe']; rng = np.random.default_rng(NOMES.index(qual) + 40)
    if qual in ('el_gim', 'el_loja', 'el_w4', 'el_e3', 'el_e2s'): return {'el_gim': _gim, 'el_loja': _posto, 'el_w4': _vidro, 'el_e3': _tijolo, 'el_e2s': _salmao}[qual](m, B, D, g, rng)
    cp, aro, gv, fac = _blocos(qual); y = _cota(m, g); alto = 3.3 + 2.9 * 2 + .75; R = _corpo(m, B, g, alto, cp, y); _platibanda(m, B, g, y + alto, cp, tuple(x / 255 * .8 for x in TEL.get(qual, (166, 104, 82)))); usados = set()
    for d, a in fac.items():
        d = np.array(d); v = [r for r in R if r.n @ d > .75 and r.L > 5 and id(r) not in usados]
        if not v: continue
        T = sum(r.L for r in v); n = len(a[0]); v.sort(key=lambda r: ((r.a + r.t * r.L / 2) @ np.array([d[1], -d[0]]))); i = 0       # da esquerda para a direita de quem olha
        for j, r in enumerate(v):
            usados.add(id(r)); q = n - i if j == len(v) - 1 else max(1, round(n * r.L / T)); q = max(1, min(q, n - i)) if i < n else 0
            if not q: continue
            inv = r.t @ np.array([d[1], -d[0]]) > 0; _fachada(m, D, r, [s[i:i + q] for s in a], aro, cp, gv, rng=rng, inv=inv, toldo=((.40, .06, .06), (.10, .22, .16), (.72, .70, .64))); i += q
    if cp is AZJ:
        for r in R: r.L > 1.5 and _malha(D, r, 0, alto, (.56, .56, .54))
    else:
        for r in R: r.L > 3 and caixa(D, r, -.35, r.L + .35, alto - .16, alto + .02, 0, .7, tuple(x * .8 for x in cp), .1, 'fcbed')
    if qual == 'el_n0':       # ultimo piso recuado
        r = Ref(*V((372, 480), (415, 640)), y + alto); r = lado(r.a, r.a + r.t * r.L, y + alto - .1, np.array([.96, .29])); caixa(B['muro_reboco'], r, 0, r.L, -.6, 2.8, -9, -2.6, AZJ, .1, 'fted'); caixa(D, r, -.4, r.L + .4, 2.8, 3., -9.4, -2., (.55, .55, .53), .1, 'fctbed'); f = Ref(r.a - r.n * 2.6, r.a - r.n * 2.6 + r.t * r.L, r.y); [_jan(D, f, u, .7, 2.4, 1.3, (.80, .80, .78), 3, .6) for u in np.arange(1.2, r.L - 3, 4.4)]
        r2 = lado(*V((395, 500), (430, 632)), y + alto, np.array([.96, .29])); [caixa(D, r2, 0, r2.L, h, h + .04, -.05, 0, (.12, .22, .18), .4, 'fctb') for h in (.3, .6)]
def _cota(m, g):
    """Res do chao pela cota do passeio da frente, sem enterrar nem deixar a loja no ar."""
    return float(np.percentile([_y(m, p) for p in np.array(g.buffer(1.2).exterior.segmentize(2).coords)], 72)) + .12
def _face(R, d): return max((r for r in R if r.L > 4), key=lambda r: r.n @ np.asarray(d) * 50 + r.L * .2)
def _gim(m, B, D, g, rng):
    """Pavilhao gimnodesportivo: paredes bege divididas por pilares brancos, cobertura e faixa larga em chapa bordeaux nervurada, de duas aguas muito baixas, e a pala branca da entrada."""
    VR, VE, PC, PL, SO = (.30, .045, .055), (.22, .03, .04), (.74, .70, .61), (.86, .86, .83), (.52, .50, .46); c = _anel(g); y = _cota(m, g); H, T, F = 6.4, 2.3, 1.75; R = _corpo(m, B, g, H, PC, y); q = V((717, 197), (1019, 113), (1067, 289), (772, 376)); m0, m1 = (q[0] + q[3]) / 2, (q[1] + q[2]) / 2; ce = np.array(g.centroid.coords[0])
    for a, b, d in ((q[0], q[1], q[3]), (q[3], q[2], q[0])):       # duas aguas, com as juntas da chapa, e a faixa nervurada do beirado
        o = (a - d) / math.dist(a, d); a_, b_ = a + o * .7, b + o * .7; nt = (o[0] * .2, 1, o[1] * .2); face(B['cobertura'], [(a_[0], y + H, a_[1]), (b_[0], y + H, b_[1]), (m1[0], y + H + T, m1[1]), (m0[0], y + H + T, m0[1])], nt, (*VR, .1), ((0, 0), (46, 0), (46, 14), (0, 14)))
        for k in np.linspace(.04, .96, 24): u, w, e = a_ + (b_ - a_) * k, m0 + (m1 - m0) * k, (b_ - a_) / math.dist(a_, b_) * .05; face(D, [(*(u - e)[:1], y + H + .03, (u - e)[1]), (*(u + e)[:1], y + H + .03, (u + e)[1]), (*(w + e)[:1], y + H + T + .03, (w + e)[1]), (*(w - e)[:1], y + H + T + .03, (w - e)[1])], nt, (*VE, .2))
        r = lado(a_, b_, y + H, o); caixa(D, r, 0, r.L, -F, .1, -.12, .04, VR, .25, 'fb'); [caixa(D, r, u, u + .14, -F, .1, .04, .1, VR, .3, 'fed') for u in np.arange(.1, r.L - .1, .55)]; caixa(D, r, 0, r.L, .06, .14, -.14, .13, VE, .3, 'fc')
    for a, b in ((q[0], q[3]), (q[1], q[2])):       # empenas: a faixa segue a inclinacao do telhado
        r = lado(a, b, y, (a + b) / 2 - ce); topo = lambda u: H + .08 + T * (1 - abs(u - r.L / 2) / (r.L / 2 + .7)) + .0; face(B['muro_reboco'], [r.p(0, H, 0), r.p(r.L, H, 0), r.p(r.L / 2, H + T, 0), r.p(r.L / 2, H + T, 0)], r.d3(0, 0, 1), (*PC, .1))
        for u0 in (-.7, r.L + .7):
            m_ = r.L / 2; t0 = topo(u0); t1 = topo(m_); face(D, [r.p(u0, t0 - F, .3), r.p(m_, t1 - F, .3), r.p(m_, t1, .3), r.p(u0, t0, .3)], r.d3(0, 0, 1), (*VR, .25)); face(D, [r.p(u0, t0, .3), r.p(m_, t1, .3), r.p(m_, t1, -.2), r.p(u0, t0, -.2)], (0, 1, 0), (*VE, .25)); face(D, [r.p(u0, t0 - F, .3), r.p(m_, t1 - F, .3), r.p(m_, t1 - F, 0), r.p(u0, t0 - F, 0)], (0, -1, 0), (*VE, .1))
        for u in np.arange(-.5, r.L + .5, .55): v = topo(u + .07); caixa(D, r, u, u + .14, v - F, v - .02, .3, .36, VR, .3, 'fed')
    W, N, L_, S = (-.96, .29), (-.29, -.96), (.96, -.29), (.29, .96); ent = _face(R, W)
    for r in R:
        if r.L < 4: continue
        n = max(2, round(r.L / 4.7)); P = np.linspace(.22, r.L - .22, n + 1); caixa(D, r, 0, r.L, -.6, .55, 0, .06, SO, 0, 'fc'); [caixa(D, r, u - .22, u + .22, -.6, H - F + .02, 0, .32, PL, .1, 'fed') for u in P]; caixa(D, r, 0, r.L, 3.05, 3.2, 0, .05, PL, .1, 'fcb')
        for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
            if r is ent and abs((a + b) / 2 - r.L / 2) < 6.2: continue
            if r.L > 34: _jan(D, r, a + .7, 3.5, b - a - 1.4, .8, (.72, .72, .69), 4)       # frestas altas da nave
            elif i % 2: _jan(D, r, (a + b) / 2 - .75, 1.5, 1.5, .9, (.72, .72, .69), 2)
            if r.L > 34 and i == 3: caixa(D, r, a + 1.1, b - 1.1, .02, 2.35, 0, .05, VR, .2, 'fced'); caixa(D, r, (a + b) / 2 - .01, (a + b) / 2 + .01, .02, 2.35, .05, .055, VE, 0, 'f')
    # entrada: portas bordeaux com vidro, pala branca com o nome e degraus
    r, u = ent, ent.L / 2; esq = r.t @ np.array([W[1], -W[0]]) > 0
    for k in range(4): a = u - 4.6 + k * 2.4; caixa(D, r, a, a + 2., .05, 2.45, 0, .05, VR, .2, 'fced'); [caixa(D, r, a + .12 + z * .92, a + .96 + z * .92, 1.05, 2.3, .05, .06, VIDRO, .9, 'f') for z in (0, 1)]; caixa(D, r, a + .99, a + 1.01, .05, 2.45, .05, .065, VE, 0, 'f')
    caixa(B['muro_reboco'], r, u - 7, u + 7, 2.75, 3.75, 0, 1.9, PL, .1, 'fctbed'); [caixa(D, r, u + s, u + s + .3, -.6, 2.75, 1.5, 1.8, PL, .1, 'fted') for s in (-6.8, 6.5)]
    for tx, x, w in (('PAVILHÃO', -4.1, 3.6), ('GIMNODESPORTIVO', 1.9, 6.6)): _placa(m, *r.p(u + (x if esq else -x), 3.25, 1.94), r.n, w, .6, tx, PL, (.55, .05, .06))
    [caixa(B['muro_reboco'], r, u - 6 - .35 * k, u + 6 + .35 * k, -1.2, -.02 - .15 * k, 0, 2. + .35 * k, (.62, .61, .58), .1, 'fced') for k in range(3)]
PATIO_G = Polygon(X((-80, 121), (-73, 117), (-67.5, 113), (-65.5, 113.5), (-64.6, 124), (-62.5, 136), (-59, 146), (-62, 146), (-66, 138), (-72, 131), (-76, 126)))       # patio entre a avenida e o pavilhao
def _vedacao_gim(m):
    """Murete claro com barras bordeaux, portao de correr e candeeiros em cogumelo, do lado da avenida."""
    VR, CL = (.30, .045, .055), (.80, .79, .74); G = lambda *p: X(*[(-80 + x * .08, 85 + z * .08) for x, z in p]); fora = ruas.alarga(m, .35).union(m.BU.intersection(GIM.buffer(30)).buffer(.3))
    m.OCUPADO.append(PATIO_G)
    for pts in (G((8, 500), (45, 540), (95, 582), (107, 655)), G((172, 640), (228, 800))):
        for l in m.lines(LineString(pts).difference(fora)):
            if l.length < 1.5: continue
            c = np.array(l.segmentize(3.).coords)
            for a, b in zip(c[:-1], c[1:]):
                if math.dist(a, b) < .3: continue
                h = max(_y(m, a), _y(m, b)) + .55; murete(m, a, b, min(_y(m, a), _y(m, b)) - .6, h, h, CL); r = Ref(a, b, h); D = m.chunks[m.cid(*a)]['detalhe']; [caixa(D, r, u, u + .03, 0, .95, -.015, .015, VR, .3, 'fted') for u in np.arange(.08, r.L, .2)]; [caixa(D, r, 0, r.L, v, v + .05, -.025, .025, VR, .3, 'ftcb') for v in (.08, .85)]
    a, b = G((107, 655), (172, 640)); r = Ref(a, b, max(_y(m, a), _y(m, b)) + .05); D = m.chunks[m.cid(*a)]['detalhe']
    if not fora.intersects(LineString([a, b])):
        for p in (a, b): k = Ref(p - r.t * .2, p + r.t * .2, _y(m, p)); caixa(m.chunks[m.cid(*p)]['muro_reboco'], k, 0, .4, -.5, 1.8, -.2, .2, CL, .1, 'fcted')
        [caixa(D, r, u, u + .03, .05, 1.5, -.015, .015, VR, .3, 'fted') for u in np.arange(.3, r.L - .2, .2)]; [caixa(D, r, .25, r.L - .25, v, v + .06, -.03, .03, VR, .3, 'ftcb') for v in (.05, .7, 1.45)]
    for p in G((30, 580), (120, 590), (190, 720)):
        if fora.contains(Point(p)): continue
        y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; tubo(D, *p, y - .2, y + 2.7, .05, (.20, .21, .21), .3, 6); tubo(D, *p, y + 2.7, y + 2.95, .16, (.86, .76, .46), .9, 8); tubo(D, *p, y + 2.95, y + 3.05, .34, (.20, .21, .21), .3, 8)
def _vidro(m, B, D, g, rng):
    """Edificio de escritorios com a frente de vidro, moldura avermelhada e um corpo de azulejo com oculos redondos."""
    y = _cota(m, g) + .3; H = 10.6; MO = (.45, .17, .16); R = _corpo(m, B, g, H, AZJ, y); _platibanda(m, B, g, y + H, AZJ, (.42, .43, .44))
    for d, corpo in (((.96, .29), True), ((-.29, .96), False)):
        r = _face(R, d); inv = r.t @ np.array([d[1], -d[0]]) > 0; w = r.L - (4.2 if corpo else 0); u0 = 0 if inv or not corpo else r.L - w; caixa(D, r, u0 + .2, u0 + w - .2, .2, 3.1, 0, .04, (.06, .075, .085), .9, 'f'); caixa(D, r, u0, u0 + w, 3.1, 3.55, 0, .3, (.08, .13, .30), .2, 'fctb')
        caixa(D, r, u0 + .3, u0 + w - .3, 3.6, H - .5, 0, .25, (.24, .34, .40), .95, 'fed'); [caixa(D, r, u - .025, u + .025, 3.6, H - .5, .25, .28, (.55, .60, .62), .4, 'f') for u in np.linspace(u0 + .3, u0 + w - .3, max(4, round(w / 1.15)))]; [caixa(D, r, u0 + .3, u0 + w - .3, v - .025, v + .025, .25, .28, (.55, .60, .62), .4, 'f') for v in np.linspace(3.6, H - .5, 6)]
        caixa(D, r, u0, u0 + w, H - .5, H + .1, 0, .5, MO, .2, 'fcbed'); [caixa(D, r, u, u + .35, 3.55, H - .5, 0, .5, MO, .2, 'fed') for u in (u0, u0 + w - .35)]; [caixa(D, r, u - .04, u + .04, .2, 3.1, .04, .1, (.5, .52, .53), .4, 'fed') for u in np.linspace(u0 + .2, u0 + w - .2, 7)]
        if corpo:
            uc = r.L - 2.1 if inv else 2.1
            for v in (5.4, 8.6): a = np.linspace(0, 2 * math.pi, 13); [face(D, [r.p(uc, v, .03), r.p(uc + .65 * math.cos(p), v + .65 * math.sin(p), .03), r.p(uc + .65 * math.cos(q), v + .65 * math.sin(q), .03), r.p(uc + .65 * math.cos(q), v + .65 * math.sin(q), .03)], r.d3(0, 0, 1), (*VIDRO, .9)) for p, q in zip(a[:-1], a[1:])]
            _malha(D, r, 0, H, (.56, .56, .54), *((r.L - 4.1, r.L) if inv else (0, 4.1)))
    r = _face(R, (.96, .29)); [caixa(B['muro_reboco'], r, .3, r.L - .3, -1.2 if k == 2 else -.2 - .17 * k, -.02 - .17 * k, 0, 1. + .4 * k, (.68, .62, .50), .1, 'fced') for k in range(3)]
    p = V((655, 1300))[0]; k = Ref(p - [.8, -.24], p + [.8, -.24], _y(m, p)); caixa(m.chunks[m.cid(*p)]['mobil'], k, 0, 1.6, -.4, 5.4, -.25, .25, (.05, .10, .26), .2, 'fcted')
def _tijolo(m, B, D, g, rng):
    """Dois predios de tijolo com os cantos creme, varandas com guarda metalica e lajes salientes."""
    CRM = (.78, .73, .58); y = _cota(m, g) + .5; H = 9.3; R = _corpo(m, B, g, H, CRM, y); _platibanda(m, B, g, y + H, CRM, (.62, .62, .61))
    for r in R:
        oeste = r.n @ np.array([-.96, -.29]) > .8 or r.n @ np.array([-.97, .25]) > .8
        if oeste and r.L > 12 or r.L > 12 and r.n[1] > .8:
            c = r.L / 2; b = r.L * .27; caixa(D, r, c - b, c + b, -1.2, H + .15, 0, .22, TIJ, .1, 'fced'); f = Ref(r.a + r.n * .22, r.a + r.n * .22 + r.t * r.L, y); [caixa(D, f, c - b, c + b, v, v + .012, 0, .004, (.30, .11, .08), 0, 'f') for v in np.arange(-.3, H, .3)]
            for z in range(3):
                v = .1 + z * 3.; [_jan(D, f, c + k * b * .62 - .65, v + .75, 1.3, 1.55, (.16, .16, .17), 2, rng.choice((0., .5, .9))) for k in (-1, 1)]
                for u0, u1 in ((.3, c - b - .1), (c + b + .1, r.L - .3)): _varanda(D, r, u0, u1, v, MET, 1.3, False, True); _jan(D, r, (u0 + u1) / 2 - .95, v + .05, 1.9, 2.2, (.62, .60, .52), 2, rng.choice((0., .5, .95)))
                if z == 2: [caixa(D, r, u0, u1, H - .25, H + .02, 0, 1.6, (.60, .57, .48), .1, 'fcbed') for u0, u1 in ((.0, c - b), (c + b, r.L))]
            caixa(D, f, c - .95, c + .95, -.5, 2.3, 0, .05, (.06, .07, .08), .8, 'f'); caixa(D, f, c - 1.2, c + 1.2, 2.45, 2.6, 0, 1., (.50, .48, .42), .1, 'fcbed'); [caixa(B['muro_reboco'], f, c - 1.2, c + 1.2, -1.6, -.52 - .17 * k, 0, 1. + .33 * k, (.58, .56, .52), .1, 'fced') for k in range(3)]
        elif r.L > 5: [_jan(D, r, u, z * 3. + .95, 1.3, 1.3, (.16, .16, .17), 2, rng.choice((0., .4, .9))) for z in range(3) for u in np.arange(1.4, r.L - 1.8, 4.2)]
def _salmao(m, B, D, g, rng):
    """Predio salmao: loja recuada com colunas brancas, marquises de vidro nas pontas e um terraco corrido no ultimo piso; empena norte em chapa cinzenta."""
    y = _cota(m, g) + .45; H = 9.6; R = _corpo(m, B, g, H, SALM, y); _platibanda(m, B, g, y + H, SALM, (.52, .33, .26)); f = _face(R, (-.96, -.29)); L = f.L; W = (.84, .84, .82); a, b, c = 0, 0, 0
    caixa(D, f, .2, L - .2, .1, 2.9, 0, .03, (.07, .075, .08), .8, 'f'); [caixa(D, f, u - .05, u + .05, .1, 2.9, .03, .08, W, .1, 'fed') for u in np.linspace(.2, L - .2, 6)]; caixa(B['muro_reboco'], f, 0, L, 3.1, 6.35, 0, 1.5, SALM, .1, 'fcbed'); g_ = Ref(f.a + f.n * 1.5, f.a + f.n * 1.5 + f.t * L, y)
    [caixa(D, f, u - .17, u + .17, -.6, 3.1, 1.1, 1.44, W, .1, 'fted') for u in (.3, L * .33, L * .67, L - .3)]; caixa(B['muro_reboco'], f, 0, L, -1.6, .08, 0, 1.5, (.60, .57, .52), .1, 'fced')
    for u in (.4, L - 4.2): caixa(D, g_, u, u + 3.8, 3.75, 5.75, 0, .06, W, .1, 'fcbed'); [caixa(D, g_, u + .08 + k * .94, u + .08 + k * .94 + .82, 3.85 + j * .95, 3.85 + j * .95 + .85, .06, .065, (.40, .46, .47), .9, 'f') for k in range(4) for j in (0, 1)]
    [_jan(D, g_, u, 4.1, 1.4, 1.1, W, 2) for u in (L * .37 - .1, L * .63 - 1.2)]; [_jan(D, f, u, 6.4, 1.5, 2.15, W, 2, .5) for u in np.linspace(1.2, L - 2.7, 4)]; [caixa(D, f, 0, L, v, v + .04, 1.4, 1.44, W, .4, 'fctb') for v in (6.7, 7., 7.25)]; [caixa(D, f, u - .02, u + .02, 6.35, 7.25, 1.4, 1.44, W, .4, 'fed') for u in np.linspace(.05, L - .05, 12)]; caixa(D, f, L * .27, L * .73, H - .3, H + .55, 0, 1.3, SALM, .1, 'fctbed'); caixa(D, g_, L * .45, L - .8, 3.0, 3.5, 0, .1, (.12, .13, .15), .2, 'fcb')
    n = _face(R, (-.21, -.98)); caixa(D, n, 0, n.L, -.4, H, 0, .06, (.20, .205, .21), .4, 'fced'); [caixa(D, n, u, u + .1, -.4, H, .06, .1, (.15, .155, .16), .2, 'fed') for u in np.arange(.2, n.L, .45)]
    t = _face(R, (.96, .29)); [_jan(D, t, u, v, 1.3, 1.3, W, 2, rng.choice((0., .5, .9))) for v in (1.1, 4.3, 7.2) for u in np.arange(1.2, t.L - 1.6, 3.4)]
def _posto(m, B, D, g, rng):
    """Posto de combustivel no meio da avenida: loja branca, cobertura com pilares azuis em cunha, duas ilhas de bombas e a lavagem automatica sob uma tenda."""
    AZP, CZC = (.02, .30, .36), (.60, .61, .61); y = _cota(m, g); R = _corpo(m, B, g, 4.3, (.80, .80, .78), y); _platibanda(m, B, g, y + 4.3, (.80, .80, .78), (.62, .63, .64))
    for r in R:
        if r.L > 9: caixa(D, r, r.L * .3, r.L - .5, .3, 2.9, 0, .05, (.40, .41, .42), .4, 'fced'); caixa(D, r, r.L * .3 + .1, r.L - .6, .4, 2.8, .05, .055, (.06, .075, .08), .9, 'f'); [caixa(D, r, u - .04, u + .04, .4, 2.8, .055, .09, (.40, .41, .42), .4, 'fed') for u in np.linspace(r.L * .3 + .1, r.L - .6, 6)]
        elif r.n[1] < -.5: caixa(D, r, .5, r.L - .5, .1, 2.8, 0, .05, (.06, .075, .08), .9, 'f'); caixa(D, r, .3, r.L - .3, 3., 3.7, 0, .12, AZP, .2, 'fcbed'); _placa(m, *r.p(r.L / 2, 3.35, .16), r.n, 3.2, .45, 'CANÍDIO', AZP, (.92, .93, .92))
    c = COB; yc = max(_y(m, p) for p in c); M = B['mobil']; k = Polygon(c); a = _anel(k.buffer(.9, join_style=2)); m.wall_ring(B, 'muro_reboco', a, yc + 4.6, yc + 5.7, CZC, .1, yc); m.bairros._plano(m, B, Polygon(a), yc + 5.66, (.66, .67, .68)); v, t = m.tri2d(Polygon(a)); D.add(np.c_[v[:, 0], np.full(len(v), yc + 4.6), v[:, 1]], (0, -1, 0), v, 0, (.80, .80, .79, .1), m.up(v, t)[::-1])
    for r in _lados(Polygon(a), yc): caixa(D, r, 0, r.L, 4.6, 4.72, 0, .03, AZP, .4, 'fcb')
    e = (c[1] - c[0]) / math.dist(c[1], c[0]); s = (c[3] - c[0]) / math.dist(c[3], c[0]); ce = c.mean(0)
    for q in (-3., 3.):
        p = ce + s * q; r = Ref(p - e * .3, p + e * .3, _y(m, p)); top = yc + 4.6 - r.y
        for o, nn in ((-.22, -1), (.22, 1)): face(M, [r.p(.05, 0, o), r.p(.55, 0, o), r.p(1.2, top, o * 1.8), r.p(-.6, top, o * 1.8)], r.d3(0, 0, nn), (*AZP, .2))
        for u0, u1, nn in ((.05, -.6, -1), (.55, 1.2, 1)): face(M, [r.p(u0, 0, -.22), r.p(u0, 0, .22), r.p(u1, top, .4), r.p(u1, top, -.4)], r.d3(nn, -.15, 0), (*AZP, .2))
        for w in (-1.7, 1.7): b = p + e * w; k2 = Ref(b - e * .55, b + e * .55, _y(m, b)); caixa(M, k2, 0, 1.1, .12, 1.75, -.3, .3, (.74, .75, .75), .2, 'fcted'); [caixa(D, k2, .15, .95, 1.05, 1.55, o0, o1, (.05, .06, .07), .7, f) for o0, o1, f in ((.3, .31, 'f'), (-.31, -.3, 't'))]; caixa(D, k2, 0, 1.1, 1.6, 1.78, -.32, .32, AZP, .2, 'fcted')
        i0 = Ref(p - e * 2.9, p + e * 2.9, _y(m, p)); caixa(B['muro_reboco'], i0, 0, 5.8, -.3, .13, -.6, .6, LAN, .1, 'fcted')
    c = TENDA; yc = max(_y(m, p) for p in c); [tubo(M, *p, _y(m, p) - .2, yc + 3., .09, (.62, .30, .10), .1) for p in c]; o = c.mean(0); TN = (.09, .085, .08)
    for a, b in zip(c, np.roll(c, -1, 0)):
        for w in (1, -1): face(D, [(a[0], yc + 3., a[1]), (b[0], yc + 3., b[1]), (o[0], yc + 4.1, o[1]), (o[0], yc + 4.1, o[1])], (0, w, 0), (*TN, .1))
    e = (c[1] - c[0]) / math.dist(c[1], c[0]); r = Ref(o - e * 1.9, o + e * 1.9, _y(m, o)); caixa(M, r, 0, 3.8, 2.2, 2.75, -.6, .6, (.80, .80, .79), .2, 'fctbed'); [(caixa(M, r, u, u + .45, 0, 2.2, -.6, .6, (.78, .78, .77), .2, 'fted'), [tubo(M, *(r.p(u + d, 0, 0)[::2]), r.y + .15 + h, r.y + .6 + h, .34, k, .05) for h, k in ((0, (.03, .03, .03)), (.45, (.55, .10, .06)), (.9, (.05, .32, .20)), (1.35, (.55, .10, .06)))]) for u, d in ((0, .8), (3.35, -.35))]
# ---------------------------------------------------------------- ruas e jardins
def _banco(m, p, t):
    r = Ref(p - t * .9, p + t * .9, _y(m, p) + .12); D = m.chunks[m.cid(*p)]['mobil']; [caixa(D, r, 0, 1.8, .42, .46, o, o + .1, (.07, .15, .10), .2, 'fctb') for o in (-.24, -.1, .04)]; [caixa(D, r, 0, 1.8, v, v + .1, -.3, -.26, (.07, .15, .10), .2, 'fctb') for v in (.56, .72)]; [caixa(D, r, u, u + .06, 0, .85 if o < 0 else .42, o, o + .05, (.06, .06, .06), .2, 'fted') for u in (.15, 1.6) for o in (-.3, .1)]
def _papeleira(m, p): D = m.chunks[m.cid(*p)]['mobil']; y = _y(m, p) + .12; tubo(D, *p, y - .2, y + 1.1, .03, (.20, .20, .20), .4); q = p + [.2, 0]; tubo(D, *q, y + .5, y + .98, .17, (.12, .22, .14), .2, 8)
def exteriores(m, CHAO):
    if not feito(m): return
    import jardins
    perto = ruas.alarga(m, .2); casas = m.BU.intersection(ZONA.buffer(60)); livre = lambda g: g.difference(shapely.union_all([m.RALL.intersection(g.buffer(5)).buffer(.05), casas, m.SW.intersection(g.buffer(5))])); rng = np.random.default_rng(9)
    CHAO += [(q, k, c) for g, k, c in ((POSTO, 0, 165), (PATIO_G, 0, 35), (Polygon(V((524, 480), (604, 460), (624, 545), (544, 566))), 255, 105), (GAR, 85, 125)) for q in m.polys(livre(g)) if q.area > .5]
    for g in ILHAS:       # lancil dos canteiros
        for l in m.lines(g.exterior.difference(perto)): m.wall_line(np.array(l.coords), .2, 'muro_reboco', LAN, .14)
    c = LineString(V((655, 795), (797, 1290))); L = c.length; k = 5; t = np.array(c.coords[1]) - c.coords[0]; t /= np.hypot(*t); n = np.array([-t[1], t[0]])
    for i in range(1, k):       # bancos nos caminhos entre canteiros
        s = 2.5 + i * (L - 4) / k - 1.6; q = np.array(c.interpolate(s).coords[0]); _banco(m, q + n * 2.4, n); _banco(m, q - n * 2.4, -n); i % 2 and _papeleira(m, q + n * 4.6)
    for q in V((752, 1262), (806, 1244)): r = Ref(q - n * 1.1, q + n * 1.1, _y(m, q)); break
    # painel de rua, abrigo de contentores e escultura do lado da N222
    p = V((775, 1235))[0]; r = lado(p - n * 1.6, p + n * 1.6, _y(m, p), t); M = m.chunks[m.cid(*p)]['mobil']; caixa(M, r, 1.5, 1.7, -.3, 2.4, -.08, .08, (.16, .17, .18), .4, 'fted'); caixa(M, r, 0, 3.2, 2.4, 4.2, -.12, .12, (.16, .17, .18), .4, 'fctbed'); caixa(M, r, .08, 3.12, 2.48, 4.12, .12, .125, (.12, .25, .38), .2, 'f'); caixa(M, r, .08, 3.12, 2.48, 4.12, -.125, -.12, (.55, .53, .46), .2, 't')
    p = V((772, 1190))[0]; y = _y(m, p); a = np.linspace(0, 2 * math.pi, 11); perfil = ((0, 1.5), (.7, 1.25), (1.4, .95), (2., .75), (2.5, .3), (2.6, 0)); BZ = (.16, .27, .24)
    for (h0, r0), (h1, r1) in zip(perfil[:-1], perfil[1:]):
        for u, w in zip(a[:-1], a[1:]): f = lambda h, R, x: (p[0] + R * (1 + .18 * math.sin(3 * x + h)) * math.cos(x), y + .1 + h, p[1] + R * (1 + .18 * math.sin(3 * x + h)) * math.sin(x) * .75); face(M, [f(h0, r0, u), f(h0, r0, w), f(h1, r1, w), f(h1, r1, u)], (math.cos((u + w) / 2), .45, math.sin((u + w) / 2)), (*BZ, .4))
    # riscos brancos dos lugares, em espinha direita
    for g, w in zip(LINHAS, (1, 1, -1, -1)):
        q = g.minimum_rotated_rectangle; c_ = LineString([(np.array(g.exterior.coords[0]) + g.exterior.coords[1]) / 2, (np.array(g.exterior.coords[2]) + g.exterior.coords[3]) / 2])
        for s in np.arange(1.2, c_.length - .5, 2.5):
            o = np.array(c_.interpolate(s).coords[0]); l = LineString([o - n * 5, o + n * 5]).buffer(.05, cap_style=2).intersection(g.buffer(-.15)).intersection(m.RU[2])
            for x in m.polys(l): x.area > .1 and m.drape(x, 'marcas', .045)
    # muros e escadas a frente dos predios
    def mur(a, b, h, cor, sebe=0., ferro=None):
        for l in m.lines(LineString(V(a, b)).difference(perto.union(casas))):
            if l.length < 1.2: continue
            c = np.array(l.segmentize(6).coords); base = m.muros.liso(m, c, h)
            for p, q, yp, yq in zip(c[:-1], c[1:], base[:-1], base[1:]):
                murete(m, p, q, min(_y(m, p), _y(m, q)) - .8, yp + h, yq + h, cor)
                if ferro: rr = Ref(p, q, 0); H_ = lambda u: yp + (yq - yp) * u / rr.L; D = m.chunks[m.cid(*p)]['detalhe']; [tubo(D, *(p + rr.t * u), H_(u) + h, H_(u) + h + .6, .018, ferro, .2, 4) for u in np.arange(.1, rr.L, .3)]; [face(D, [(p[0], yp + h + v, p[1]), (q[0], yq + h + v, q[1]), (q[0], yq + h + v + .04, q[1]), (p[0], yp + h + v + .04, p[1])], (*(rr.n * w)[:1], 0, (rr.n * w)[1]), (*ferro, .2)) for v in (.1, .56) for w in (1, -1)]
    T5 = (.40, .15, .10); [mur(*q) for q in (((632, 372), (668, 462), .7, (.72, .69, .60), 0, (.34, .10, .08)), ((688, 458), (766, 440), .7, (.72, .69, .60), 0, (.34, .10, .08)), ((702, 455), (724, 535), .75, T5), ((753, 560), (772, 628), .75, T5), ((872, 990), (898, 1090), .6, BRC), ((901, 1096), (925, 1195), .8, BRC, 0, BRC), ((820, 760), (848, 872), .7, BRC, 0, CZE), ((462, 670), (478, 755), .5, AZJ), ((395, 480), (430, 610), .35, AZJ))]
    sb = lambda a, b, h, w: (lambda q: perto.union(casas).intersects(LineString(q)) or jardins._sebe(m, q[0], q[1], h, w, rng))(V(a, b))
    [sb(*q) for q in (((708, 470), (724, 525), .9, .9), ((760, 566), (775, 616), .9, .9), ((345, 285), (354, 315), 1.4, 1.3), ((362, 345), (369, 368), 1.4, 1.3), ((378, 408), (384, 430), 1.2, 1.2), ((405, 505), (409, 520), 1.1, 1.1), ((418, 552), (422, 566), 1.1, 1.1), ((560, 1000), (566, 1025), .8, .8), ((880, 1025), (886, 1045), 1.3, 1.2))]
    _vedacao_gim(m)
    # traseiras dos predios da N222: portoes brancos de garagem
    for a, b in zip(TRAS_B[:-1], TRAS_B[1:]):
        r = lado(a, b, 0, np.array([-.3, -.95])); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; q = max(1, round(r.L / 5.2))
        for i in range(q): u = (i + .5) * r.L / q - 1.5; y = _y(m, r.p(u + 1.5, 0, .8)[::2]); z = Ref(r.a, r.a + r.t * r.L, y); caixa(D, z, u, u + 3., -.1, 2.35, .05, .1, (.80, .80, .78), .2, 'fced'); [caixa(D, z, u, u + 3., v, v + .02, .1, .105, (.58, .58, .57), 0, 'f') for v in np.arange(.4, 2.3, .4)]
    # ecopontos junto a entrada da rua que faltava
    for i, k in enumerate(((.16, .17, .17), (.16, .17, .17))):
        p = X((-213.6 + i * 2.2, 333.2 + i * 3))[0]
        if not ruas.alarga(m, .9).contains(Point(p)): r = Ref(p - [.6, .8], p + [.6, .8], _y(m, p)); M = m.chunks[m.cid(*p)]['mobil']; caixa(M, r, 0, r.L, 0, 1.75, -.7, .7, k, .1, 'fcted'); caixa(M, r, .4, r.L - .4, 1.1, 1.5, .7, .72, ((.10, .35, .16), (.62, .50, .08))[i], .1, 'f')
    m.OCUPADO += [*PRED.values(), POSTO, SEP, PONTA, *FRENTES, *BAIAS, GAR]
def relvados(m): return [q for g in ILHAS for q in m.polys(g.difference(ruas.alarga(m, .1)))] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    c = LineString(V((655, 795), (797, 1290))); t = np.array(c.coords[1]) - c.coords[0]; t /= np.hypot(*t); n = np.array([-t[1], t[0]]); o = []; R = np.random.default_rng(6)
    for i, s in enumerate(np.arange(4.5, c.length - 3, 6.2)):       # platanos do separador, em duas filas desencontradas
        q = np.array(c.interpolate(s).coords[0]) + n * (2.3 if i % 2 else -2.3) + R.uniform(-.4, .4, 2)
        if shapely.union_all(ILHAS[:-1]).buffer(-.5).contains(Point(q)): o.append((*q, 2, R.uniform(.78, 1.)))
    o += [(*q, 2, R.uniform(.7, .95)) for q in V((475, 300), (505, 315), (485, 345), (525, 340), (500, 375), (545, 370), (470, 392))]
    fora = ruas.alarga(m, .5).union(m.BU.intersection(ZONA.buffer(40)).buffer(1.6)); o += [(*q, 2, s) for q, s in zip(V((380, 262), (405, 345), (428, 432), (505, 712), (497, 740), (546, 868), (690, 1275), (752, 735), (725, 726), (775, 800), (800, 868), (905, 1235), (940, 1215)), (.5, .55, .4, .45, .5, .55, .5, .6, .55, .6, .55, .5, .5)) if not fora.contains(Point(q))]
    return o + [(*q, 2, s) for q, s in zip(X((-190, 322.6), (-183, 320.6), (-174, 317.8), (-165, 315.2), (-150, 311.4), (-143, 309.4)), (.75, .8, .7, .8, .75, .7)) if not ruas.alarga(m, .3).contains(Point(q))]
