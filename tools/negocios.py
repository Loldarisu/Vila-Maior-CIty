"""Lojas, restaurantes, postos e oficinas pedidos pelo dono do projeto a 31/12/2026 (alteracoes para a 0.42). Chamado por bairros.py.
Real (OpenStreetMap e Microsoft, por Overture): plantas e ruas. Visto no Google Maps e no Street View de 2025 e 2026, so para saber como e e sem copiar nada: cores, coberturas, montras, muros, portoes e o que dizem os letreiros (so texto, sem logotipos).
Estimado: alturas, tamanho dos letreiros, numero de mesas e de carros, patios. A casa da Rua do Marco 324 segue a descricao do dono do projeto (amarela, dois pisos, escada por fora, muro baixo com grade branca): no Street View so ha uma vista de 2009, ainda em obra.
FRENTES poe montra, letreiro e toldo por cima da parede que ja existe. O resto e feito de raiz: Cepsa de Sao Vicente, BP de Guisande, casa da Rua do Marco, Ponto CTT, Cardoso, Jaimito, oficina da Zona Industrial e campo do Vale."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
import ruas
from ruas import Ref
from referencias import X, _placa, dentro
from gassamar import lado, murete, rede
from bar75 import _y, _anel, VIDRO
from canedo import _jan, _varanda, _haste

# no material 'detalhe' o brilho 0,3 e folhagem: aqui passa sempre a 0,4
_b = lambda b: .4 if abs(b - .3) < .01 else b
def caixa(B, r, u0, u1, v0, v1, o0, o1, cor, brilho=0., faces='fcbed'): ruas.caixa(B, r, u0, u1, v0, v1, o0, o1, cor, _b(brilho), faces)
def tubo(B, x, z, y0, y1, r, cor, brilho=.6, n=6): ruas.tubo(B, x, z, y0, y1, r, cor, _b(brilho), n)
def face(B, pts, n, col, *uv): ruas.face(B, pts, n, (*col[:3], _b(col[3])), *uv)
P = lambda *p: Polygon(X(*p))
u_ = lambda *v: np.array(v, float) / math.hypot(*v)
lin = lambda c: [round(x ** 2.2, 4) for x in c]      # as letras nao sao convertidas como as outras pecas
BR, CZ, ESC, VERM, VD, AMAR = (.88, .88, .86), (.45, .46, .47), (.055, .06, .065), (.70, .035, .03), (.02, .30, .12), (.90, .70, .16)
# ---- frentes de loja: ponto perto da montra, para onde olha, largura, letreiro, cor da placa, cor das letras e o resto
FRENTES = [
    dict(p=(396, -196), n=(-.35, -.94), w=9.5, tx='OMA PEÇAS AUTO', cor=(.02, .34, .30), painel=(.02, .34, .30), sub='PEÇAS E ACESSÓRIOS'),
    dict(p=(-852.5, -73.5), n=(.95, .3), w=11, tx='centrauto', cor=(.86, .87, .87), ct=(.10, .11, .12), alto=5.4, faixa=1.5, letra=1.05, janelas=4.0, sai=.45),
    dict(p=(-1185, 2186.5), n=(.74, .67), w=11, tx='QUEBRA SEGMENT', cor=(.04, .10, .30), painel=(.04, .10, .30), toldo=(.72, .72, .70), sub='PEÇAS AUTO'),
    dict(p=(243, -261), n=(.5, -.87), w=12, tx='MOSTEIRO DA VILLA', cor=(.20, .06, .05), toldo=(.30, .05, .05), sub='RESTAURANTE', mesas=3),
    dict(p=(-1211, 1108), n=(.85, -.5), w=9, tx='RESTAURANTE CASAL', cor=(.36, .08, .05), toldo=(.80, .76, .66), mesas=2),
    dict(p=(-1648, 1981), n=(.55, -.83), w=11, tx='CASA VELHA', cor=(.10, .09, .085), ct=(.90, .74, .36), toldo=(.42, .04, .04), sub='RESTAURANTE', mesas=2),
    dict(p=(-1607, 1968), n=(.65, .76), w=10, tx='TERRAÇO ESPLANADA', cor=(.09, .22, .20), toldo=(.86, .84, .78), mesas=4),
    dict(p=(606, 3203), n=(-.95, .2), w=10, tx='REFÚGIO', cor=(.13, .10, .08), toldo=(.90, .90, .87), sub='RESTAURANTE ESPLANADA', mesas=4),
    dict(p=(-853, 555), n=(-.2, .98), w=9.5, tx='CHURRASQUEIRA CASA MOURINHO', cor=(.03, .03, .035), toldo=(.03, .03, .035), sub='FRANGO NO CHURRASCO', chamine=True),
    dict(p=(-900, 518), n=(-.97, -.2), w=8.5, tx='CHURRASQUEIRA ESTRELA', cor=(.55, .07, .04), toldo=(.80, .60, .12), sub='CAFÉ', chamine=True),
    dict(p=(204, 89), n=(-.35, -.94), w=8, tx='TAKE AWAY', cor=(.62, .10, .04), toldo=(.62, .10, .04), sub='FRANGO E ENTREMEADA', chamine=True),
    dict(p=(-914, 691), n=(.12, -.99), w=16, tx='ÁSIA SHOPPING', cor=(.62, .03, .03), ct=(.96, .82, .20), alto=3.4, faixa=1.6, letra=1.0),
    dict(p=(-847, -137), n=(.25, .97), w=13, tx='JAIMITO PNEUS', cor=(.93, .70, .02), ct=(.04, .04, .05), alto=3.7, faixa=1.0, letra=.7, portoes=3),
    dict(p=(-815.7, -73), n=(-.95, -.28), w=12, tx='OFICINA', cor=(.30, .32, .34), alto=3.9, faixa=.95, portoes=1, corre=True)]
# ---- patios: poligono e piso (1 alcatrao, 2 calcada). Tiram os muros sorteados e a erva
CEP_L = P((566, 3203), (571, 3194), (590, 3186.2), (597.5, 3199), (594, 3212), (587, 3218), (576, 3222.5)); BP_L = P((-1399, 3408.5), (-1391, 3399.5), (-1371, 3394), (-1362, 3394.5), (-1353.5, 3410), (-1354.5, 3429), (-1370, 3431), (-1390, 3427), (-1402, 3424))
CARD_L = P((-1175.6, 1274.6), (-1201.8, 1301.4), (-1196.4, 1306.0), (-1170.6, 1279.6)); JAI_L = P((-862, -137.6), (-833.5, -130.6), (-826.6, -134.6), (-825, -126), (-834, -124.5), (-852, -124.6), (-864, -128.5)); OFI_L = P((-813.4, -83), (-818, -66), (-823.6, -67.5), (-819, -84.6))
CEN_L = P((-850.2, -80.6), (-855.4, -66.4), (-859.6, -53), (-845.8, -48.8), (-838.6, -76.4)); CTT_L = P((78.2, 127), (76.6, 134.6), (71.8, 133.6), (73.6, 126)); MOS_L = P((258.6, -253), (232.4, -268), (229.8, -271.6), (237.6, -277), (249, -270.6), (262, -260))
ASIA_L = P((-899, 694), (-928, 691), (-943, 689), (-944, 668), (-966, 650), (-961, 644.5), (-938, 660), (-902, 664)); REF_L = P((598.5, 3199), (607.5, 3197), (609.5, 3216), (603, 3217.6), (600.6, 3208)); TER_L = P((-1611, 1965), (-1602.4, 1959.6), (-1598.4, 1966), (-1605.6, 1978.6), (-1614.4, 1975.4))
EST_L = P((-899.6, 508.6), (-903.8, 522), (-911.4, 521), (-907.4, 506.6)); CASAL_L = P((-1210, 1101), (-1204.4, 1110.6), (-1190.4, 1104.6), (-1197.6, 1092.6)); MAR_E = P((-2072.6, -1423.4), (-2068.4, -1414.6), (-2081, -1410.6), (-2086, -1419.4)); CV_L = P((-1661, 1973.6), (-1643.6, 1984.6), (-1639, 1977.6), (-1655.6, 1967.4))
PATIOS = [(CEP_L, 1), (BP_L, 1), (CARD_L, 1), (JAI_L, 1), (OFI_L, 1), (CEN_L, 1), (CTT_L, 2), (MOS_L, 2), (ASIA_L, 1), (REF_L, 2), (TER_L, 2), (EST_L, 2), (CASAL_L, 2), (CV_L, 2), (MAR_E, 2)]
# ---- Cepsa de Sao Vicente e BP de Guisande: cobertura e loja, da planta em L da fonte
CEP_C, CEP_S = X((572, 3202), (588, 3195), (592, 3203), (576, 3210)), P((576, 3210), (584, 3206.4), (586.6, 3212.2), (578.4, 3216.2))
BP_C, BP_S = X((-1385, 3417), (-1382, 3408), (-1366, 3413.4), (-1369, 3422.4)), P((-1366, 3413.4), (-1369, 3422.4), (-1369.9, 3424.7), (-1359, 3427.2), (-1357.2, 3420), (-1359.1, 3417), (-1357.8, 3410.6), (-1360, 3406.1), (-1362.6, 3402.9), (-1365.8, 3400.7), (-1364, 3406))      # a loja da BP foi aparada pela rua de servico, que lhe passava por dentro
# ---- casa da Rua do Marco 324 e Ponto CTT
MARCO = P((-2063.6, -1438.4), (-2046.4, -1427), (-2039.4, -1437.4), (-2056.6, -1448.8)); M_LOTE = P((-2078.4, -1424.6), (-2052, -1403.4), (-2034, -1420.4), (-2026, -1436), (-2055, -1464), (-2074, -1444)); M_PATIO = P((-2076.6, -1424), (-2066, -1415.4), (-2052.6, -1424.6), (-2057, -1430.8), (-2064.4, -1437), (-2071.6, -1433.6))
CTT = P((80.2, 126), (77, 140), (92, 144), (96, 130))
# ---- campo de jogos do Vale: P0 e o canto poente; T ao longo, E atravessado (para a rua)
V0, V1, V2, V3 = X((1890.1, 2378), (1949.8, 2471.4), (2008.7, 2434), (1949, 2340.6)); VT, VE = (V1 - V0) / math.dist(V0, V1), (V3 - V0) / math.dist(V0, V3); VL, VW = math.dist(V0, V1), math.dist(V0, V3)
V = lambda a, b: V0 + VT * a + VE * b
VALE = Polygon([V(-4, -4), V(VL + 4, -4), V(VL + 4, VW + 8), V(-4, VW + 8)]); V_LARGO = Polygon([V(VL + 4.6, VW - 26), V(VL + 21, VW - 22), V(VL + 17, VW + 8), V(VL + 4.6, VW + 8)])
NOMES = ('ng_cepsa', 'ng_bp', 'ng_marco', 'ng_ctt'); CASAS = ((CEP_S, 'ng_cepsa', (205, 205, 203), Polygon([*CEP_C]).union(CEP_S).buffer(.5)), (BP_S, 'ng_bp', (175, 176, 176), Polygon([*BP_C]).union(BP_S).buffer(.5)), (MARCO, 'ng_marco', (178, 92, 62), MARCO.buffer(1.5)), (CTT, 'ng_ctt', (176, 92, 70), CTT.buffer(.5)))
def _lugares():
    a = lambda d: tuple(d); c = CEP_C; t = u_(*(c[1] - c[0])); n = u_(*(c[3] - c[0])); b = BP_C; tb = u_(*(b[3] - b[0])); nb = u_(*(b[1] - b[0])); p = lambda x, z: X((x, z))[0]
    return [('po_vicente', (c[0] + c[1]) / 2 + n * 2.05, a(t)), ('po_fornos', (b[0] + b[3]) / 2 + nb * 2.35, a(tb)), ('of_giao', p(-1192, 1291), (0.696, -0.718)), ('pj_jaimito', p(-842, -129.6), (-.97, -.24)), ('rep_industrial', p(-820.2, -74), (.27, -.96)),
        ('lo_centrauto', p(-846.6, -66), (.29, -.96)), ('lo_oma', p(398, -201), (.61, .79)), ('lo_quebra', p(-1181, 2177), (-.755, -.655)), ('re_rampinha', p(-213, 350), (-.88, .47)), ('re_mosteiro', p(240, -272.6), (-.87, -.5)), ('re_casal', p(-1199, 1102), (.5, .86)), ('re_casavelha', p(-1650, 1976.4), (-.84, -.54)), ('re_terraco', p(-1612, 1971.5), (0.555, -0.832)), ('re_refugio', p(606, 3204.5), (0.600, 0.800)),
        ('ch_mourinho', p(-859.5, 555), (-0.998, -0.067)), ('ch_estrela', p(-905.6, 514.6), (.28, -.96)), ('ch_churrasco', p(204.5, 80.5), (.95, -.31)), ('co_lili', p(-1677.5, 55.5), (.902, -.431)), ('co_super', p(-80, 350), (-.28, -.96)), ('co_asia', p(-922, 678), (.98, .1)), ('tx_jorge', p(-2069.6, -1424.4), (.80, -.60)), ('tx_carro', p(-2060.6, -1424.4), (-.80, .60)), ('ct_canedo', p(75, 130.4), (.22, -.97))]
LUGARES = _lugares()
# oficinas antigas onde os muros sorteados podiam cair em cima do lugar ou da entrada: (lugar, ponto da rua)
ENTRADAS = [((-1005.2, 290.6), (-1011.0, 303.8)), ((-2520, 2922.5), (-2526.2, 2926.1)), ((1629, -3536), (1622.9, -3534.8))]

def feito(m, g): return dentro(m, g)
def _tem(m): return [g for g, _ in PATIOS if dentro(m, g)]
def estradas(m, roads): pass
def pavimento(m):
    for g, k in PATIOS:
        if dentro(m, g): m.RU[k] = shapely.union_all([m.RU[k], g.difference(shapely.union_all([m.RU[j] for j in (1, 2, 3) if j != k]))]).buffer(0)
    if dentro(m, M_PATIO): m.RU[2] = shapely.union_all([m.RU[2], M_PATIO.difference(MARCO)]).buffer(0)
    if dentro(m, V_LARGO): m.RU[3] = shapely.union_all([m.RU[3], V_LARGO]).difference(shapely.union_all([m.RU[1], m.RU[2]])).buffer(0)
def passeios(m): return Polygon()
def limpo(): return shapely.union_all([*[g.buffer(1.4) for g, _ in PATIOS], M_LOTE.buffer(1.), CTT.buffer(5), VALE.buffer(1.5), V_LARGO.buffer(1), *[g for a, b in ENTRADAS for g in (Point(X(a)[0]).buffer(4.6), LineString(X(a, b)).buffer(2.4, cap_style=2))]])
def edificios(m, bld):
    for g, k, c, z in CASAS:
        if dentro(m, z): m.centro.troca(m, bld, z, ((g, k, c),))
def relevo(m):
    """Patios quase planos, a altura da rua do lado da entrada; o campo do Vale fica direito."""
    for g, zona in ((CEP_L, CEP_L), (BP_L, BP_L), (CARD_L, CARD_L), (JAI_L, JAI_L), (OFI_L, OFI_L), (CEN_L, CEN_L), (M_PATIO, M_PATIO.union(MARCO)), (REF_L, REF_L), (TER_L, TER_L), (MOS_L, MOS_L), (CV_L, CV_L), (CASAL_L, CASAL_L), (EST_L, EST_L)):
        if not dentro(m, g): continue
        x0, z0, x1, z1 = zona.buffer(8).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; x, z, h = m.X[s], m.Z[s], m.H[s]
        vias = [r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(g) < 22 and r.surf < 3]; vias = shapely.union_all(vias) if vias else Polygon(); b = np.array([p for p in g.exterior.segmentize(1.).coords if not vias.is_empty and vias.distance(Point(p)) < 3.2] or g.exterior.segmentize(2.).coords); y = np.array([_y(m, p) for p in b]); c = np.zeros(2)
        if len(b) > 4: c = np.linalg.lstsq(np.c_[b - b.mean(0), np.ones(len(b))], y, rcond=None)[0][:2]; c = c * min(1, .045 / max(np.hypot(*c), 1e-6))
        alvo = y.mean() + (x - b[:, 0].mean()) * c[0] + (z - b[:, 1].mean()) * c[1]; p = shapely.points(x, z); d = shapely.distance(zona, p); e = shapely.distance(vias, p) if not vias.is_empty else np.full(x.shape, 99.); w = np.clip(1 - d / 6, 0, 1) * np.clip((e - .6) / 3., 0, 1); w = w * w * (3 - 2 * w); h += (alvo - h) * w
    if dentro(m, VALE):
        i = shapely.contains_xy(Polygon([V(-1, -1), V(VL + 1, -1), V(VL + 1, VW + 1), V(-1, VW + 1)]), m.X, m.Z); n = float(np.median(m.H[i]))
        x0, z0, x1, z1 = VALE.buffer(10).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; p = shapely.points(m.X[s], m.Z[s]); d = shapely.distance(Polygon([V(-1.5, -1.5), V(VL + 1.5, -1.5), V(VL + 1.5, VW + 1.5), V(-1.5, VW + 1.5)]), p); vias = shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(VALE) < 30]); e = shapely.distance(vias, p) if not vias.is_empty else 99.; w = np.clip(1 - d / 8, 0, 1) * np.clip((e - .6) / 3., 0, 1); m.H[s] += (n - m.H[s]) * w
# ---------------------------------------------------------------- frentes de loja
def _parede(m, p, n):
    """A parede virada para n mais perto do ponto: devolve o referencial e onde fica o ponto nela."""
    p, n = X(p)[0], u_(*n); melhor = None
    for g in m.polys(m.BU.intersection(Point(p).buffer(40))):
        c = np.array(orient(g, -1).exterior.coords)
        for a, b in zip(c[:-1], c[1:]):
            if math.dist(a, b) < 3.2: continue
            r = Ref(a, b, 0); r = r if not g.buffer(-.02).contains(Point((a + b) / 2 + r.n * .1)) else Ref(b, a, 0)
            if r.n @ n < .72 or Point((a + b) / 2).distance(Point(p).buffer(40).exterior) < .3: continue
            d = LineString([a, b]).distance(Point(p)) + (1 - r.n @ n) * 6
            if melhor is None or d < melhor[0]: melhor = (d, r, float((p - r.a) @ r.t))
    return melhor
def _mesa(m, p, cor):
    m.bairros._sol(m, p, cor); m.bairros._mesa(m, p, (.30, .20, .13), .5)
def _portao(D, r, u, w, alto, aberto):
    caixa(D, r, u - .15, u + w + .15, 0, alto + .15, .02, .10, (.32, .33, .34), .2, 'fced')
    if aberto:
        caixa(D, r, u, u + w, .02, alto, .10, .11, (.045, .048, .05), 0, 'f'); caixa(D, r, u, u + w, alto - .45, alto, .11, .22, (.62, .64, .65), .4, 'fcb')
        for k, h, c in ((.3, 1.1, (.32, .04, .03)), (1.4, 1.9, (.12, .13, .14)), (2.4, .9, (.05, .10, .24))): k + .8 < w and caixa(D, r, u + k, u + k + .8, .02, h, .11, .118, c, .1, 'f')
    else: caixa(D, r, u, u + w, .02, alto, .10, .11, (.62, .64, .65), .4, 'f'); [caixa(D, r, u, u + w, v, v + .03, .11, .12, (.42, .44, .45), .2, 'fc') for v in np.arange(.4, alto, .4)]
def _pneus(m, p, k, r=.33):
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); [tubo(D, *p, y + .22 * i, y + .22 * i + .20, r - .015 * (i % 2), (.045, .045, .05), .1, 12) for i in range(k)]; v = [(p[0] + (r - .02) * math.cos(a), y + .22 * k - .02, p[1] + (r - .02) * math.sin(a)) for a in np.arange(12) * math.pi / 6]; [face(D, [v[i], v[i + 1], v[(i + 2) % 12], v[(i + 3) % 12]], (0, 1, 0), (.04, .04, .045, .1)) for i in (0, 3, 6, 9)]
def _frente(m, q):
    if not m.cabe(X(q['p'])[0], 30): return
    z = _parede(m, q['p'], q['n'])
    if z is None or z[0] > 14: m.log('negocios: sem parede para', q['tx'], z and round(z[0], 1)); return
    _, r, s = z; w = min(q['w'], r.L - .3); u0 = float(np.clip(s - w / 2, .15, r.L - w - .15)); D = m.chunks[m.cid(*r.p(u0 + w / 2, 0, .3)[::2])]['detalhe']; r.y = max(_y(m, r.p(u, 0, .8)[::2]) for u in np.linspace(u0, u0 + w, 6)) + .04; alto, fx = q.get('alto', 2.65), q.get('faixa', .85); cor = q['cor']; m.props[:] = [k for k in m.props if not (k['t'] == 'loja' and abs((np.array([k['x'], k['z']]) - r.a) @ r.n) < 1.6 and u0 - .5 < (np.array([k['x'], k['z']]) - r.a) @ r.t < u0 + w + .5)]      # tira o letreiro sorteado que la estava
    caixa(D, r, u0, u0 + w, -.6, .22, .02, .12, CZ, 0, 'fced')
    if q.get('portoes'):
        n = q['portoes']; e = w / n
        for k in range(n): _portao(D, r, u0 + e * k + .35, e - .7, alto - .25, k == 0 or q.get('corre'))
        if q.get('corre'): caixa(D, r, u0 + e * .48, u0 + e - .3, .02, alto - .2, .14, .20, (.50, .52, .54), .4, 'fcbed'); caixa(D, r, u0, u0 + w, alto - .2, alto - .08, .10, .24, (.25, .26, .27), .4, 'fcb')      # portao de correr meio aberto
    else:
        h1 = min(alto - .12, 2.75); caixa(D, r, u0, u0 + w, .22, h1 + .12, .02, .08, (.20, .20, .21), .2, 'fced'); n = max(3, round(w / 1.9)); e = w / n; pt = n // 2
        for k in range(n):
            a, b = u0 + e * k + .07, u0 + e * (k + 1) - .07
            if k == pt: caixa(D, r, a, b, .02, h1, .08, .09, VIDRO, .9, 'f'); caixa(D, r, (a + b) / 2 - .02, (a + b) / 2 + .02, .02, h1, .09, .12, (.55, .56, .57), .4, 'fed'); caixa(D, r, a + .2, b - .2, 1.0, 1.06, .09, .13, (.60, .61, .62), .5, 'fc')
            elif q.get('painel') and k in (0, n - 1): caixa(D, r, a, b, .28, h1, .08, .10, q['painel'], .2, 'f'); caixa(D, r, a + .15, b - .15, 1.1, 1.75, .10, .105, (.86, .87, .86), .1, 'f')
            else: caixa(D, r, a, b, .30, h1, .08, .09, VIDRO, .9, 'f')
        if alto > 3.2: caixa(D, r, u0, u0 + w, h1 + .12, alto, .02, .06, (.80, .81, .81), .2, 'fed')
    if q.get('janelas'): caixa(D, r, u0 - .1, u0 + w + .1, h1, alto + fx, -.4, .02, (.80, .81, .81), .2, 'ftced')      # platibanda: a parede da fonte e mais baixa do que a real
    if q.get('janelas'): v = q['janelas']; caixa(D, r, u0 + .3, u0 + w - .3, v, v + 1.0, .06, .08, VIDRO, .9, 'f'); [caixa(D, r, a - .03, a + .03, v, v + 1.0, .08, .10, (.75, .76, .76), .3, 'fed') for a in np.linspace(u0 + .3, u0 + w - .3, 9)]
    sai = q.get('sai', .20); caixa(D, r, u0, u0 + w, alto, alto + fx, .02, sai, cor, .15, 'fcbed'); ct = q.get('ct', (.95, .95, .93)); lt = q.get('letra', .56); _placa(m, *r.p(u0 + w / 2, alto + fx * (.5 if not q.get('sub') else .62), sai + .03), r.n, min(w - .5, lt * .95 * len(q['tx']) + .3), lt, q['tx'], lin(cor), lin(ct))
    if q.get('sub'): _placa(m, *r.p(u0 + w / 2, alto + .12, .23), r.n, min(w - .5, .24 * len(q['sub']) + .2), .2, q['sub'], lin(cor), lin(ct))
    if q.get('toldo'): m.bairros._toldo(D, r, u0 + .1, u0 + w - .1, alto - .02, 1.7, q['toldo'], .5)
    if q.get('chamine'): c = r.p(u0 + w * .8, 0, -2.2); K = m.chunks[m.cid(c[0], c[2])]['detalhe']; tubo(K, c[0], c[2], r.y + 5.2, r.y + 9.4, .22, (.62, .64, .66), .6, 10); tubo(K, c[0], c[2], r.y + 9.4, r.y + 9.65, .36, (.50, .52, .54), .5, 10)
    vias = shapely.union_all([k.g.buffer(k.w / 2 + 1.) for k in m.roads if k.g.distance(Point(r.p(u0, 0, 0)[::2])) < 40]); lug = [p for _, p, _ in LUGARES]
    for k in range(q.get('mesas', 0)):
        c = np.array(r.p(u0 + w * (k + .5) / q['mesas'], 0, 2.7)[::2])
        if not vias.contains(Point(c)) and all(math.dist(c, l) > 4.2 for l in lug): _mesa(m, c, q['toldo'])
# ---------------------------------------------------------------- postos
def _posto(m, c, cor, fundo, faixa, alto, nome, letra, ilha, abre=1):
    """Cobertura plana sobre quatro pilares, com a faixa a volta, e uma ilha de bombas ao meio. c: cantos, o primeiro lado ao comprido."""
    t, n = u_(*(c[1] - c[0])), u_(*(c[3] - c[0])); L, W = math.dist(c[0], c[1]), math.dist(c[0], c[3]); o = c.mean(0); y = max(_y(m, p) for p in c) + alto; r = Ref(o - t * L / 2, o + t * L / 2, y); s = 1 if r.n @ n > 0 else -1; D = m.chunks[m.cid(*o)]['detalhe']; M = m.chunks[m.cid(*o)]['mobil']; w = W / 2 + .5; g = L / 2 + .5; q = lambda a, b: o + t * a + n * b
    caixa(D, Ref(q(-g, 0), q(g, 0), y), 0, 2 * g, 0, .85, -w, w, cor, .3, 'fted'); caixa(D, Ref(q(-g, 0), q(g, 0), y), 0, 2 * g, 0, .86, -w, w, (.70, .71, .71), .1, 'c'); caixa(D, Ref(q(-g, 0), q(g, 0), y), .05, 2 * g - .05, .02, .04, -w + .05, w - .05, fundo, .1, 'b')
    for k in (-1, 1): z = Ref(q(-g, 0), q(g, 0), y); b = sorted((k * (w + .01), k * (w + .05))); caixa(D, z, 0, 2 * g, .06, .24, *b, faixa, .3, 'ftcb'); e = z.n * k; _placa(m, *z.p(g, .54, k * (w + .09)), e, letra * .72 * len(nome) + .3, letra, nome, lin(cor), lin(faixa if sum(faixa) > sum(cor) else BR))
    for a in (-L * .30, L * .30):
        for b in (-.15,): p = q(a, b); tubo(M, *p, _y(m, p) - .3, y + .1, .19, cor if sum(cor) < 1.6 else (.74, .75, .75), .4, 10)
        p = q(a * .52, 0); yb = _y(m, p); z = Ref(p - t * 1.7, p + t * 1.7, yb); caixa(M, z, 0, 3.4, -.3, .15, -.55, .55, (.62, .62, .60), .1, 'fcted'); caixa(M, z, 1., 2.4, .15, 1.05, -.3, .3, ilha, .4, 'fted'); caixa(M, z, 1., 2.4, 1.05, 1.95, -.3, .3, (.80, .81, .80), .4, 'fcted'); [caixa(M, z, 1.25, 2.15, 1.35, 1.7, k, k + .015, (.28, .38, .34), .8, 'ft') for k in (.3, -.315)]
        for k in (1, -1): [caixa(M, z, h - .09, h + .09, .95, 1.25, *sorted((k * .3, k * .36)), (.05, .05, .055), .3, 'ftced') for h in (1.2, 1.5, 1.9, 2.2)]
        for h in (.35, 3.05): e = z.p(h, 0, 0); tubo(M, e[0], e[2], yb, yb + .95, .07, (.85, .70, .05), .3, 8)
    for a in np.linspace(-L * .36, L * .36, 4):
        for b in (-W * .3, W * .3): z = Ref(q(a - .6, b), q(a + .6, b), y); caixa(D, z, 0, 1.2, -.02, .02, -.18, .18, (.97, .97, .92), .9, 'b')      # luzes por baixo
def _totem(m, p, d, cor, nome, linhas, letra):
    p = X(p)[0]; d = u_(*d); y = _y(m, p); t = np.array([d[1], -d[0]]); r = Ref(p - t * .85, p + t * .85, y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, 1.7, -.3, 5.8, -.2, .2, cor, .4, 'fcted')
    for s in (1, -1):
        a, b = sorted((s * .2, s * .23)); caixa(D, r, .1, 1.6, 4.1, 5.6, a, b, letra, .3, 'ft'); _placa(m, *r.p(.85, 4.85, s * .25), r.n * s, 1.4, .5, nome, lin(letra), lin(cor)); caixa(D, r, .1, 1.6, 1.2, 3.8, a, b, ESC, .2, 'ft')
        for k, v in enumerate(linhas): _placa(m, *r.p(.85, 3.4 - k * .62, s * .25), r.n * s, 1.3, .36, v, lin(ESC), (.75, .90, .60))
def _loja_posto(m, B, g, y, alto, parede, nome, cor, frente):
    c = _anel(g); D = B['detalhe']; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + alto, parede, .1, y); m.bairros._plano(m, B, g, y + alto - .25, (.60, .61, .61)); R = [lado(c[i], c[(i + 1) % len(c)], y, Ref(c[i], c[(i + 1) % len(c)], 0).n) for i in range(len(c))]
    for r in R:
        caixa(D, r, 0, r.L, alto - .5, alto + .08, 0, .12, cor, .2, 'fcbed')
        if r.n @ u_(*frente) > .25 and r.L > 3: n = max(2, round(r.L / 1.8)); caixa(D, r, .3, r.L - .3, .1, 2.55, .02, .05, (.72, .73, .73), .3, 'fced'); [caixa(D, r, .3 + (r.L - .6) * k / n + .06, .3 + (r.L - .6) * (k + 1) / n - .06, .16, 2.48, .05, .06, VIDRO, .9, 'f') for k in range(n)]; r.L > 5 and caixa(D, r, r.L * .55, r.L * .55 + 1.6, .5, 1.5, .06, .07, (.10, .42, .10), .2, 'f')
    r = max((r for r in R), key=lambda r: (r.n @ u_(*frente) > .5) * r.L); _placa(m, *r.p(r.L / 2, alto - .2, .15), r.n, min(r.L - .4, 3.2), .38, nome, lin(cor), lin(BR)); return R
# ---------------------------------------------------------------- casas feitas de raiz
def casa(m, g, qual):
    B = m.chunks[m.cid(g.centroid.x, g.centroid.y)]; {'ng_cepsa': _cepsa, 'ng_bp': _bp, 'ng_marco': _marco, 'ng_ctt': _ctt}[qual](m, B, orient(g, -1))
def _cepsa(m, B, g): _loja_posto(m, B, g, max(_y(m, p) for p in _anel(g)) + .08, 3.3, (.86, .86, .85), 'LOJA', VERM, (.45, -.9))
def _bp(m, B, g):
    y = max(_y(m, p) for p in _anel(g)) + .08; R = _loja_posto(m, B, g, y, 6.2, (.46, .48, .48), 'LOJA', VD, (-.95, -.2)); D = B['detalhe']      # dois pisos envidracados
    for r in R:
        if r.L > 3: caixa(D, r, .3, r.L - .3, 3.1, 5.4, .02, .05, (.30, .32, .33), .3, 'fced'); n = max(2, round(r.L / 1.5)); [caixa(D, r, .3 + (r.L - .6) * k / n + .05, .3 + (r.L - .6) * (k + 1) / n - .05, 3.16, 5.34, .05, .06, VIDRO, .9, 'f') for k in range(n)]
def _marco(m, B, g):
    """Casa amarela de dois pisos, com escada por fora ate a varanda do primeiro andar."""
    D = B['detalhe']; AM = (.90, .74, .36); c = _anel(g); y = max(_y(m, p) for p in c) + .15; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 6.1, AM, .1, y); m.hip(B, g, y + 6.1, .32, .75, np.array((.64, .30, .18)), .3)
    k = X((-2063.6, -1438.4), (-2046.4, -1427), (-2056.6, -1448.8)); f = lado(k[0], k[1], y, k[0] - k[2]); L = f.L; e = f.t @ (k[1] - k[0]) > 0; U = lambda a, w=0.: a if e else L - a - w      # frente, virada ao patio
    caixa(D, f, 0, L, -.5, .5, 0, .05, (.60, .55, .47), 0, 'fc'); caixa(D, f, 0, L, 2.95, 3.15, 0, .07, BR, .1, 'fcb')
    for a, w in ((.8, 3.0), (4.4, 3.0)): _portao(D, f, U(a, w), w, 2.4, False)
    caixa(D, f, U(8.4, 1.1) - .1, U(8.4, 1.1) + 1.2, 0, 2.3, 0, .05, BR, .1, 'fced'); caixa(D, f, U(8.4, 1.1), U(8.4, 1.1) + 1.1, .02, 2.2, .05, .06, (.24, .12, .06), .2, 'f'); [_jan(D, f, U(a, 1.4), 1., 1.4, 1.2, BR) for a in (10.6, 13.)]
    caixa(D, f, U(5., 8.6), U(5., 8.6) + 8.6, 3.0, 3.18, 0, 1.5, (.72, .70, .66), .1, 'fcbed'); [caixa(D, f, a, a + .03, 3.18, 4.12, 1.42, 1.45, BR, .3, 'fted') for a in np.arange(U(5., 8.6) + .05, U(5., 8.6) + 8.6, .16)]; caixa(D, f, U(5., 8.6), U(5., 8.6) + 8.6, 4.1, 4.16, 1.40, 1.48, BR, .3, 'ftcb')
    for a, w, v, h in ((1.2, 1.4, 4., 1.3), (6.2, 1.6, 3.2, 2.2), (9.4, 1.6, 3.2, 2.2), (15.2, 1.4, 4., 1.3)): _jan(D, f, U(a, w), v, w, h, BR, 2, .35)
    n = 17; h = 3.18 / n      # escada encostada a frente, a subir para a varanda
    for i in range(n): a = U(13.7 + (n - 1 - i) * .29, .29); caixa(D, f, a, a + .29, -.5, (i + 1) * h, .05, 1.25, (.70, .68, .64), .1, 'fced'); i % 2 == 0 and caixa(D, f, a + .13, a + .16, (i + 1) * h, (i + 1) * h + .95, 1.18, 1.21, BR, .3, 'fted')
    a0, a1 = U(13.7, 0) if e else U(13.7, 0), U(13.7 + n * .29, 0); A, Z = f.p(a0, 3.18 + .95, 1.2), f.p(a1, h + .95, 1.2); [face(D, [A, Z, (Z[0], Z[1] + .06, Z[2]), (A[0], A[1] + .06, A[2])], f.d3(0, 0, s), (*BR, .3)) for s in (1, -1)]
    for i in range(len(c)):
        r = lado(c[i], c[(i + 1) % len(c)], y, Ref(c[i], c[(i + 1) % len(c)], 0).n)
        if r.n @ f.n < .5: [_jan(D, r, a, v, 1.3, 1.25, BR, 2, .3) for a in np.arange(1.6, r.L - 2.4, 3.8) for v in (.95, 4.)]
def _ctt(m, B, g):
    """Moradia branca com telhado de telha, corpo alto a esquerda, entrada entre pilares de tijolo e o sinal vermelho junto ao muro."""
    D = B['detalhe']; c = _anel(g); k = X((80.2, 126), (77, 140), (96, 130)); y = float(np.mean([_y(m, k[0]), _y(m, k[1])])) + .7; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 3.5, BR, .1, y); m.hip(B, g, y + 3.5, .30, .5, np.array((.66, .34, .24)), .3); f = lado(k[0], k[1], y, k[0] - k[2]); L = f.L; e = f.t @ (k[1] - k[0]) > 0; U = lambda a, w=0.: a if e else L - a - w; T = (.50, .16, .09)
    o = f.a + f.t * (U(.2, 4.6) + 2.3) - f.n * 2.4; q = Polygon([o + f.t * s * 2.3 + f.n * z * 2.4 for s, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); m.wall_ring(B, 'muro_reboco', _anel(q), y - .5, y + 5.6, BR, .1, y); m.bairros._plano(m, B, q, y + 5.55, (.70, .70, .69))
    _jan(D, f, U(1., 3.), .9, 3., 1.35, BR, 3); _jan(D, f, U(1.6, 1.4), 4., 1.4, 1.1, BR); caixa(D, f, U(5.6, .5), U(5.6, .5) + .5, -.7, 3.6, 0, 1.6, T, 0, 'fced'); caixa(D, f, U(8., .5), U(8., .5) + .5, -.7, 3.9, 0, 1.6, T, 0, 'fced'); caixa(D, f, U(6.4, 1.3), U(6.4, 1.3) + 1.3, 0, 2.3, 0, .05, (.30, .16, .08), .2, 'f'); _jan(D, f, U(9.2, 3.6), .7, 3.6, 1.6, BR, 4, .5)
    for i in range(4): caixa(D, f, U(6.1, 1.9), U(6.1, 1.9) + 1.9, -.9, -.16 * i, 0, 1. + .32 * i, (.66, .64, .60), .1, 'fced')
    _placa(m, *f.p(U(6.4, 1.3) + .65, 2.75, .1), f.n, 1.9, .42, 'PONTO CTT', lin((.80, .06, .05)), lin(BR))
# ---------------------------------------------------------------- o resto
def _carro(m, x, z, dx, dz, k): p = X((x, z))[0]; m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(dx, dz), 3), mod=k % 4))
def _grade(m, a, b, muro, alto, grade, cor=BR):
    """Muro baixo com grade por cima."""
    n = max(1, round(math.dist(a, b) / 2.4)); Q = np.linspace(a, b, n + 1)
    for p, q in zip(Q[:-1], Q[1:]):
        ya, yb = _y(m, p) + alto, _y(m, q) + alto; murete(m, p, q, min(ya, yb) - alto - .8, ya, yb, muro, .22); r = Ref(p, q, 0); G = m.chunks[m.cid(*((p + q) / 2))]['gradil']; H = lambda u, v: (*(r.a + r.t * u)[:1], ya + (yb - ya) * u / r.L + v, (r.a + r.t * u)[1]); face(G, (H(0, .04), H(r.L, .04), H(r.L, grade), H(0, grade)), r.d3(0, 0, 1), (*cor, 1), ((0, 0), (r.L, 0), (r.L, 1), (0, 1)))
def _vale(m):
    """Campo do Vale: muro de blocos do lado da rua, bancada em degraus, vedacao a volta, balizas, abrigos, balneario e quatro postes de luz."""
    BL = (.50, .50, .48); lado_ = lambda a, b: zip(np.linspace(a, b, max(2, round(math.dist(a, b) / 5)) + 1)[:-1], np.linspace(a, b, max(2, round(math.dist(a, b) / 5)) + 1)[1:])
    for a, b in ((V(-3, VW + 7), V(VL + 3.6, VW + 7)), (V(-3, VW + 7), V(-3, VW * .6)), (V(VL + 3.6, VW + 7), V(VL + 3.6, VW + 1.5))):
        for p, q in lado_(a, b):
            if not shapely.union_all([r.g.buffer(r.w / 2 + .3) for r in m.roads if r.g.distance(Point(p)) < 14]).intersects(LineString([p, q])): ya, yb = _y(m, p) + 1.9, _y(m, q) + 1.9; murete(m, p, q, min(ya, yb) - 2.8, ya, yb, BL, .2)
    for a, b in ((V(-2, -2), V(VL + 2, -2)), (V(-2, -2), V(-2, VW + 1.6)), (V(VL + 2, -2), V(VL + 2, VW - 7)), (V(-2, VW + 1.6), V(VL + 2, VW + 1.6))): [rede(m.chunks[m.cid(*((p + q) / 2))]['detalhe'], p, q, _y(m, p), _y(m, q), 1.1, (.62, .64, .65)) for p, q in lado_(a, b)]
    for a in np.arange(VL * .3, VL * .7, 6.):       # tres degraus, encostados ao muro
        p, q = V(a, VW + 6.7), V(a + 6., VW + 6.7); y = max(_y(m, p), _y(m, q)); r = lado(p, q, y, V(0, 0) - V(0, 1)); D = m.chunks[m.cid(*((p + q) / 2))]['detalhe']; [caixa(D, r, 0, r.L, -.6, .42 * (3 - i), 0, .9 * (i + 1), (.62, .61, .58), 0, 'fced') for i in range(3)]
    for a, s in ((0, 1), (VL, -1)):      # balizas
        D = m.chunks[m.cid(*V(a, VW / 2))]['detalhe']; p, q = V(a, VW / 2 - 3.66), V(a, VW / 2 + 3.66); y = _y(m, V(a, VW / 2)); [tubo(D, *k, y - .1, y + 2.44, .06, BR, .3, 8) for k in (p, q)]; caixa(D, Ref(p, q, y), 0, 7.32, 2.40, 2.52, -.06, .06, BR, .3, 'ftcb'); [rede(D, g, h, y, y, 2.3, (.80, .80, .80)) for g, h in ((p - VT * s * 1.6, q - VT * s * 1.6), (p, p - VT * s * 1.6), (q, q - VT * s * 1.6))]
    for a in (VL * .36, VL * .58): p, q = V(a, -4.6), V(a + 6, -4.6); y = _y(m, V(a + 3, -3.6)); r = lado(p, q, y, VE); D = m.chunks[m.cid(*p)]['detalhe']; caixa(D, r, 0, r.L, 0, 2.1, 0, .08, (.10, .28, .20), .2, 'fced'); caixa(D, r, 0, r.L, 2.05, 2.15, 0, 1.4, (.10, .28, .20), .2, 'fctbed'); caixa(D, r, .2, r.L - .2, .40, .46, .3, .7, (.55, .40, .24), .1, 'fctb')
    a, b = V(VL - 17, VW + 6.8), V(VL - 4, VW + 6.8); y = max(_y(m, a), _y(m, b)); r = lado(a, b, y, -VE); D = m.chunks[m.cid(*a)]['detalhe']; caixa(D, r, 0, r.L, -.6, 2.8, 0, 3.6, (.82, .81, .76), .1, 'fted'); caixa(D, r, -.2, r.L + .2, 2.8, 2.95, -.2, 3.9, (.55, .30, .22), .1, 'fctbed'); [caixa(D, r, u, u + .9, 0, 2.05, 3.6, 3.65, (.12, .28, .20), .2, 'f') for u in (1.4, 5.2, 9.)]; [_jan(D, Ref(r.a + r.n * 3.6, r.a + r.n * 3.6 + r.t * r.L, y), u, 1.7, 1.2, .5) for u in (2.9, 6.8, 10.6)]; _placa(m, *r.p(r.L / 2, 2.45, 3.7), r.n, 5.6, .32, 'CAMPO DE JOGOS DO VALE', lin((.10, .28, .20)), lin(BR))
    for a, b in ((8, -3.4), (VL - 8, -3.4), (8, VW + 3.), (VL - 8, VW + 3.)): p = V(a, b); _haste(m, p, 12., (.60, .62, .63), .11); y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; r = lado(p - VT * .9, p + VT * .9, y, VE if b < 0 else -VE); caixa(D, r, 0, 1.8, 11.2, 11.9, .05, .25, (.80, .81, .80), .6, 'fctbed')
def exteriores(m, CHAO):
    m.LOCAIS_JOGO = [q for q in getattr(m, 'LOCAIS_JOGO', []) if q['id'] not in [k for k, _, _ in LUGARES]] + [dict(id=k, x=round(float(p[0]), 2), y=round(_y(m, p), 2), z=round(float(p[1]), 2), r=round(math.atan2(-d[0], -d[1]), 3)) for k, p, d in LUGARES if dentro(m, Point(p).buffer(6))]
    m.OCUPADO += _tem(m); [_frente(m, dict(q)) for q in FRENTES]
    if dentro(m, CEP_L):
        _posto(m, CEP_C, VERM, (.74, .74, .73), BR, 4.9, 'CEPSA', .62, (.72, .05, .04)); _totem(m, (586.6, 3190.2), (.8, -.6), VERM, 'CEPSA', ('1.71', '1.79', '1.84'), BR); [_mesa_verde(m, p) for p in X((570.4, 3197.4), (573.4, 3195.6))]; _carro(m, 571.6, 3216.6, .45, -.9, 1); _carro(m, 574.6, 3218, .45, -.9, 2)
    if dentro(m, BP_L):
        _posto(m, BP_C[[0, 3, 2, 1]], (.84, .86, .84), (.78, .79, .78), VD, 4.9, 'BP', .55, VD); _totem(m, (-1390.2, 3424), (-.95, -.2), VD, 'BP', ('1.71', '1.79', '1.84', '1.99'), BR); _carro(m, -1369, 3404.4, .3, .95, 0)
    if dentro(m, CARD_L): _cardoso(m)
    if dentro(m, JAI_L):
        for k, p in enumerate(X((-858.4, -134.4), (-857.6, -133.6), (-857.9, -132.6), (-835.4, -128.6), (-835.2, -127.7))): _pneus(m, p, 3 + k % 3)
        p = X((-828.4, -135.4))[0]; y = _y(m, p); r = lado(p - (0, 1.9), p + (0, 1.9), y, (1, 0)); D = m.chunks[m.cid(*p)]['mobil']; [tubo(D, *(r.a + r.t * u), y - .3, y + 2.4, .09, CZ, .3, 8) for u in (.5, 3.3)]; caixa(D, r, 0, 3.8, 2.2, 4.8, -.1, .1, (.05, .05, .055), .2, 'fctbed')
        for s in (1, -1): _placa(m, *r.p(1.9, 4.2, .13 * s), r.n * s, 3.4, .62, 'JAIMITO PNEUS', lin((.93, .70, .02)), lin(ESC)); _placa(m, *r.p(1.9, 3.25, .13 * s), r.n * s, 3.2, .36, 'PNEUS E JANTES', lin(ESC), lin(BR))
        _carro(m, -853.6, -127.4, .97, .24, 1)
    if dentro(m, OFI_L): _carro(m, -816.6, -81.2, .27, -.96, 3)
    if dentro(m, CEN_L): _carro(m, -851.6, -57.6, .95, .3, 3); _carro(m, -850.6, -61, .95, .3, 0)
    if dentro(m, M_LOTE): _marco_lote(m)
    if dentro(m, CTT_L):
        a, b, c, d = X((71.6, 137.6), (72.6, 133.8), (74.0, 126.6), (75.2, 121.6)); [murete(m, p, q, min(_y(m, p), _y(m, q)) - .8, _y(m, p) + 1.05, _y(m, q) + 1.05, BR, .22) for p, q in ((a, b),)]; p = X((76.4, 135.6))[0]; y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; _haste(m, p, 2.9, (.55, .56, .57), .05); r = lado(p - (.05, .45), p + (.05, .45), y, (-1, -.1)); caixa(D, r, 0, .9, 1.9, 2.8, -.05, .05, (.80, .06, .05), .3, 'fctbed'); [_placa(m, *r.p(.45, 2.35, .08 * s), r.n * s, .8, .4, 'CTT', lin((.80, .06, .05)), lin(BR)) for s in (1, -1)]; q = X((75.4, 136.4))[0]; tubo(D, *q, _y(m, q), _y(m, q) + 1.35, .24, (.78, .05, .04), .4, 12)      # marco do correio
    if dentro(m, ASIA_L): [_carro(m, x, 686.4 - (x + 936) * .02, .1, -.99, k) for k, x in enumerate((-937, -934, -928))]
    if dentro(m, VALE): _vale(m)
def _mesa_verde(m, p): D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); r = Ref(np.array(p) - (.4, 0), np.array(p) + (.4, 0), y); caixa(D, r, 0, .8, 0, 1.4, -.35, .35, (.72, .05, .04), .3, 'fcted'); caixa(D, r, .15, .65, .8, 1.2, .35, .36, BR, .2, 'f')      # aparelhos de ar e agua
def _cardoso(m):
    """Traseiras da Helar: receção, pneus, alinhamentos, equilibragem e lavagem, cada um com o seu portao."""
    a, b = X((-1178.57, 1272.0), (-1205.0, 1299.14)); r = lado(a, b, 0, (.7, .7)); r.y = max(_y(m, r.p(u, 0, 1.4)[::2]) for u in np.linspace(1, r.L - 1, 9)) + .04; L = r.L; D = m.chunks[m.cid(*r.p(L / 2, 0, 1)[::2])]['detalhe']; caixa(D, r, 0, L, -1.2, 4.7, .10, .16, (.80, .81, .80), .1, 'fced'); f = Ref(r.a + r.n * .14, r.a + r.n * .14 + r.t * L, r.y); AZ = (.03, .12, .34); e = f.t @ (b - a) > 0; U = lambda u, w=0.: u if e else L - u - w
    caixa(D, f, 0, L, 3.7, 4.7, .02, .22, AZ, .2, 'fcbed'); _placa(m, *f.p(L / 2, 4.2, .26), f.n, 9.6, .72, 'PNEUS E JANTES CARDOSO', lin(AZ), lin(BR)); n = 5; w = L / n
    for i, tx in enumerate(('RECEÇÃO', 'PNEUS', 'ALINHAMENTOS', 'EQUILIBRAGEM', 'LAVAGEM')):
        u = U(w * i, w)
        if i == 0: caixa(D, f, u + .8, u + w - .8, .05, 2.6, .02, .06, (.72, .73, .73), .3, 'fced'); [caixa(D, f, u + .9 + (w - 1.8) * k / 3 + .04, u + .9 + (w - 1.8) * (k + 1) / 3 - .04, .1, 2.5, .06, .07, VIDRO, .9, 'f') for k in range(3)]
        else: _portao(D, f, u + .75, w - 1.5, 3.0, i != 3)
        _placa(m, *f.p(u + w / 2, 3.42, .14), f.n, min(w - .6, .22 * len(tx) + .4), .3, tx, lin((.80, .81, .80)), lin(AZ))
    for k, (u, o) in enumerate(((w + .1, .9), (w + .1, 1.65), (2 * w - .1, .9), (4 * w, .9), (4 * w, 1.65))): _pneus(m, f.p(U(u), 0, o)[::2], 5 - k % 3)
def _marco_lote(m):
    vias = shapely.union_all([r.g.buffer(r.w / 2 + .5) for r in m.roads if r.g.distance(M_LOTE) < 25]); c = np.array(orient(M_LOTE, -1).exterior.coords); por = X((-2070.6, -1418.4))[0]
    for a, b in zip(c[:-1], c[1:]):
        for p, q in zip(*(lambda k: (k[:-1], k[1:]))(np.linspace(a, b, max(2, round(math.dist(a, b) / 2.6)) + 1))):
            k = LineString([p, q])
            if k.distance(Point(por)) < 2.7 or vias.intersects(k): continue
            _grade(m, p, q, (.86, .74, .44), .75, .8)
    a, b = c[np.argsort(np.hypot(*(c[:-1] - por).T))[:2]]; t = u_(*(b - a)); o = a + t * ((por - a) @ t)
    for s in (-1, 1): p = o + t * s * 2.9; y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; r = Ref(p - t * .2, p + t * .2, y); caixa(D, r, 0, .4, -.6, 2., -.2, .2, (.86, .74, .44), 0, 'fcted'); d = np.array(MARCO.centroid.coords[0]) - o; n = np.array([-t[1], t[0]]); n = n if n @ d > 0 else -n; q = p + n * 2.5; z = Ref(p, q, y); face(m.chunks[m.cid(*p)]['gradil'], (z.p(.1, .1, 0), z.p(2.4, .1, 0), z.p(2.4, 1.6, 0), z.p(.1, 1.6, 0)), z.d3(0, 0, 1), (*BR, 1), ((0, 0), (2.3, 0), (2.3, 1), (0, 1)))      # portao aberto
    p = o + t * 3.4; y = _y(m, p); r = Ref(p - t * .3, p + t * .3, y); r = r if r.n @ (np.array(MARCO.centroid.coords[0]) - o) < 0 else Ref(p + t * .3, p - t * .3, y); _placa(m, *r.p(.3, 1.35, .15), r.n, .5, .24, '324', lin(BR), lin(ESC))
def relvados(m): return []
RAMP_ARV = ((-212.6, 353.4, 2, .62), (-208., 351.6, 4, .55), (-203.8, 348.6, 2, .72))      # arvores do patio da Rampinha: a do meio tem a folha escura
def arvores(m): return [(*X((x, z))[0], k, e) for x, z, k, e in RAMP_ARV if dentro(m, Point(X((x, z))[0]).buffer(3))]
def mato(m): return []
