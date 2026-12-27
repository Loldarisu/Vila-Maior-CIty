"""Locais feitos a mao para build_map.py: Avenida da Igreja (cafe e loja) e a casa junto a Travessa do Ribeiro, em Vila Maior.
Posicoes e tamanhos: medidos nas Ortofotos 2021 da DGT. Alturas, janelas e cores das fachadas: modelo aproximado, por afinar com fotografias proprias.
Ativa-se com "locais_a_mao": true no ficheiro da localidade."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, GRANITO, BRANCO, INOX, DESVIO
import gassamar, serrao, referencias, vilamaior, lobao, centro

I = lambda *p: np.array([(-185 + x * .13, -40 + z * .13) for x, z in p]) + DESVIO       # pontos lidos na ortofoto da igreja
R = lambda *p: np.array([(-300 + x * .08, -750 + z * .08) for x, z in p]) + DESVIO      # pontos lidos na ortofoto da Rua do Marzido
CREME, CREME2, CINZA, CAL, GRENA, VIDRO, LAJE = (.97, .92, .77), (.98, .96, .88), (.40, .41, .44), (.93, .93, .91), (.42, .10, .14), (.10, .12, .14), (.80, .79, .75)

# ---- Avenida da Igreja
PAV = Polygon(I((224, 722), (770, 478), (800, 500), (825, 574), (232, 838)))
ENTRADA = Polygon(I((150, 745), (224, 722), (232, 838), (236, 866), (150, 868)))      # asfalto entre a Avenida do Padrao e a lomba
VERDE = LineString(I((246, 779), (742, 539))).buffer(1.5, cap_style=2)
PASS_N = Polygon(I((236, 707), (766, 461), (770, 478), (224, 722))); PASS_S = Polygon(I((232, 838), (825, 574), (832, 594), (243, 864)))
ADRO = Polygon(I((772, 440), (768, 402), (782, 380), (935, 343), (1000, 362), (1075, 420), (1075, 560), (905, 592), (832, 588), (800, 500)))
PREDIO = Polygon(I((303, 828), (430, 771), (467, 860), (337, 917))); PREDIO2 = Polygon(I((473, 770), (590, 714), (634, 800), (503, 848))); ALA = Polygon(I((352, 925), (412, 900), (468, 1030), (402, 1052)))
OESTE = Polygon(I((104, 906), (212, 868), (256, 936), (150, 992)))
LARGO = Polygon(I((180, 870), (215, 700), (275, 280), (325, 205), (780, 345), (1080, 340), (1080, 600), (840, 600), (640, 830), (470, 1060), (300, 1060)))
# ---- casa da Rua do Marzido
LOTE = Polygon(R((688, 402), (545, 612), (238, 420), (425, 190))); CASA = Polygon(R((495, 278), (640, 385), (525, 548), (378, 445)))
VIZINHA = Polygon(R((345, 567), (463, 640), (350, 800), (240, 715)))
P_M = Polygon(R((694, 402), (547, 622), (562, 634), (709, 414)))

DEPOIS = []
# letreiros com o nome publico do estabelecimento (Overture Maps, places): tipo e texto. Posicao aproximada: a da casa mais proxima do ponto.
NOMES = {'Café Paris': None, 'Café Vila Maior - Kebab Original': ('cafe', 'CAFÉ VILA MAIOR'), 'Mercearia da Vila': ('mercado', 'MERCEARIA DA VILA'), 'VMauto Bosch car service -Auto Reparadora Vila Maior lda': ('oficina', 'VMAUTO'), 'Agência Vila Maior': ('servicos', 'AGÊNCIA VILA MAIOR'),
    'Centro Médico De Vila Maior': None, 'Orquídea Mística Store Florista': ('florista', 'ORQUÍDEA MÍSTICA'), **referencias.NOMES}
CORES = dict(cafe=[.35, .12, .07], mercado=[.08, .28, .5], oficina=[.12, .14, .2], servicos=[.10, .24, .34], florista=[.30, .12, .34], restaurante=[.45, .08, .08], farmacia=[.05, .45, .2], padaria=[.55, .32, .08], moda=[.10, .10, .12])

def ativo(m): return bool(m.CFG.get('locais_a_mao'))
def _mexe(r, s):
    r.xz = r.xz + s; r.g = LineString(r.xz); t = np.r_[0, np.cumsum(np.hypot(*np.diff(r.xz, axis=0).T))]; a = r.t / r.L
    r.fix = {round(float(np.interp(f, a, t / t[-1])), 6) for f in r.fix}; r.t = t; r.L = float(t[-1])
def estradas(m, roads):
    """Larguras e eixo certos nas ruas dos dois sitios (na fotografia as arvores tapam uma das bermas)."""
    gassamar.estradas(m, roads); vilamaior.estradas(m, roads); centro.estradas(m, roads); j = np.array([-239.2, -718.8]) + DESVIO
    for r in roads:
        if r.name == 'Avenida da Igreja' and r.g.distance(Point(referencias.X((-1700, 66))[0])) < 80: r.w = r.wantes = 5.; r.surf = 2; r.speed = min(r.speed, 30)
        if r.name in ('Rua do Marzido', 'Travessa do Ribeiro') and r.g.distance(Point(j)) < 1:
            d = np.hypot(*(r.xz - j).T); p = np.clip(1 - (d - 45) / 30, 0, 1); q = np.clip(d / 9, 0, 1)[:, None] if r.name != 'Rua do Marzido' else 0
            _mexe(r, p[:, None] * (np.array([1.4, .95]) * (1 - q) + np.array([3., -1.4]) * q))
            if r.name == 'Travessa do Ribeiro': r.w = max(r.w, 4.2)
def pavimento(m):
    serrao.pavimento(m); vilamaior.pavimento(m); referencias.pavimento(m); v = PAV.difference(VERDE); m.RU[1] = shapely.union_all([m.RU[1].difference(PAV), ENTRADA]); m.RU[2] = m.RU[2].difference(ENTRADA); m.RU[3] = m.RU[3].difference(PAV); m.RU[2] = shapely.union_all([m.RU[2].difference(VERDE), v]).difference(m.RU[1]); m.SEPAR = shapely.union_all([m.SEPAR, VERDE, serrao.ILHA]); centro.pavimento(m)
def relevo(m):
    """Lomba: a rua em paralelos fica 13 cm acima do asfalto, com uma rampa de 2 m a entrada."""
    gassamar.relevo(m); serrao.relevo(m); lobao.relevo(m); centro.relevo(m); z = shapely.union_all([PAV, PASS_N, PASS_S, ADRO]).buffer(.6); d = shapely.contains_xy(z, m.X, m.Z); e = m.ndimage.distance_transform_edt(d) * m.G; m.H[d] += .13 * np.clip(e[d] / 2.4, .35, 1)
def edificios(m, bld):
    novos = [(PREDIO, 'predio', (128, 104, 97)), (PREDIO2, 'predio2', (130, 105, 97)), (ALA, None, (126, 102, 95)), (OESTE, None, (172, 124, 100)), (CASA, 'casa', (198, 184, 164)), (VIZINHA, None, (202, 134, 104)), (gassamar.CASA, 'gassamar', (196, 104, 72)), (gassamar.GARAGEM, 'feito', (220, 220, 216)), *[(e, 'serrao', t_) for e, t_ in serrao.EDIFICIOS], (serrao.ANEXO, 'feito', (190, 200, 205))]; t = shapely.union_all([n[0] for n in novos])
    bld[:] = [b for b in bld if b[0].intersection(t).area < .2 * min(b[0].area, 400)]
    vilamaior.edificios(bld); referencias.edificios(m, bld); lobao.edificios(m, bld); centro.edificios(m, bld)
    for g, k, c in novos: bld.append([shapely.geometry.polygon.orient(g, -1), {'medida': True, 'telha': c, **({'local': k} if k else {})}])
def passeios(m): return shapely.union_all([vilamaior.passeios(m), PASS_N, PASS_S, P_M, gassamar.PASSEIO, centro.passeios(m)])
def limpo(tudo=True): return shapely.union_all([*([centro.limpo()] if tudo else []), lobao.limpo(), vilamaior.limpo(), referencias.limpo(), LARGO, LOTE.buffer(4), P_M.buffer(1), gassamar.LOTE.buffer(.4), serrao.ENVOLVENTE])

# ---------------------------------------------------------------- pecas
def _chao(m, p): return float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
def _anel(m, B, c, y0, y1, cor): m.wall_ring(B, 'muro_reboco', c, y0, y1, cor, .1, y0)
def _poli(m, B, pts, y, cor, brilho=0.): v = np.asarray(pts, float); B.add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, 1, 0), v, 0, (*cor, brilho), m.up(v, np.array([[0, i, i + 1] for i in range(1, len(v) - 1)]).ravel()))
def janela(D, r, u, v, w, h, tipo='vidro', aro=BRANCO):
    a = .09; caixa(D, r, u - a, u + w + a, v - a, v + h + a, 0, .03, aro, 0, 'fcbed')
    if tipo == 'persiana':
        n = max(4, int(h / .16))
        for k in range(n): caixa(D, r, u, u + w, v + h * k / n, v + h * (k + .82) / n, .03, .05, (.86, .84, .78), 0, 'fc')
    else:
        caixa(D, r, u, u + w, v, v + h, .03, .035, VIDRO if tipo == 'vidro' else (.74, .72, .67), .9 if tipo == 'vidro' else 0, 'f')
        for k in range(1, max(2, round(w / 1.1))): caixa(D, r, u + w * k / max(2, round(w / 1.1)) - .03, u + w * k / max(2, round(w / 1.1)) + .03, v, v + h, .03, .06, aro, 0, 'fed')
        caixa(D, r, u - a, u + w + a, v - a - .04, v - a, 0, .12, GRANITO, 0, 'fced')
def porta(D, r, u, w, h, cor=BRANCO, vidro=True, v=0.):
    caixa(D, r, u, u + w, v, v + h, 0, .05, cor, .1, 'fced'); caixa(D, r, u + .12, u + w - .12, v + (.9 if vidro else .2), v + h - .14, .05, .056, VIDRO if vidro else tuple(x * .8 for x in cor), .9 if vidro else 0, 'f'); caixa(D, r, u + w - .2, u + w - .14, v + 1., v + 1.16, .05, .12, INOX, .7, 'fcbed')
def arco(D, r, u0, u1, v0, v1, cor, e=.24, sobe=.55):
    """Painel com a parte de baixo em arco: v0 nos pilares, v0 + sobe no meio, v1 em cima."""
    n = 12; u = np.linspace(u0, u1, n + 1); y = v0 + sobe * np.sqrt(np.clip(1 - ((u - (u0 + u1) / 2) / ((u1 - u0) / 2)) ** 2, 0, 1)); c = (*cor, 0)
    for k in range(n):
        for o, s in ((0, 1), (-e, -1)): face(D, [r.p(u[k], y[k], o), r.p(u[k + 1], y[k + 1], o), r.p(u[k + 1], v1, o), r.p(u[k], v1, o)], r.d3(0, 0, s), c)
        face(D, [r.p(u[k], y[k], -e), r.p(u[k + 1], y[k + 1], -e), r.p(u[k + 1], y[k + 1], 0), r.p(u[k], y[k], 0)], (0, -1, 0), c)
def cica(D, x, z, y, s=1.):
    """Palmeira baixa de jardim, com folhas em arco."""
    tubo(D, x, z, y - .1, y + .45 * s, .16 * s, (.30, .22, .15), 0, 7)
    for k in range(18):
        a = k * 2.399; b = .5 + .5 * ((k * 7) % 5) / 4; d = np.array([math.cos(a), math.sin(a)]); l = np.array([-d[1], d[0]]); q = [(0, .42), (.45, .42 + .55 * b), (.95, .42 + .5 * b), (1.3, .42 + .1 * b)]
        for (r0, h0), (r1, h1) in zip(q, q[1:]):
            w0, w1 = .05 + .1 * (r0 > 0), .13 if r1 < 1.2 else .02; P = [(x + (d[0] * r0 + l[0] * w0) * s, y + h0 * s, z + (d[1] * r0 + l[1] * w0) * s), (x + (d[0] * r0 - l[0] * w0) * s, y + h0 * s, z + (d[1] * r0 - l[1] * w0) * s), (x + (d[0] * r1 - l[0] * w1) * s, y + h1 * s, z + (d[1] * r1 - l[1] * w1) * s), (x + (d[0] * r1 + l[0] * w1) * s, y + h1 * s, z + (d[1] * r1 + l[1] * w1) * s)]
            for n in ((0, 1, 0), (0, -1, 0)): face(D, P, n, (.16, .30, .10, 0))
def guarda(D, r, u0, u1, v, o, cor=BRANCO, h=.95):
    caixa(D, r, u0, u1, v + h - .05, v + h, o - .03, o + .03, cor, .1); caixa(D, r, u0, u1, v + .08, v + .12, o - .02, o + .02, cor, .1)
    for u in np.arange(u0, u1 + .01, .14): caixa(D, r, u - .012, u + .012, v + .1, v + h - .04, o - .012, o + .012, cor, .1, 'fted')

# ---------------------------------------------------------------- edificios
def _lados(g, sentido):
    """Vertices do retangulo, a comecar no lado cuja normal exterior aponta mais para 'sentido'."""
    c = np.array(shapely.geometry.polygon.orient(g.minimum_rotated_rectangle, -1).exterior.coords)[:-1]; n = [Ref(c[k], c[(k + 1) % 4], 0).n @ np.asarray(sentido) for k in range(4)]; return np.roll(c, -int(np.argmax(n)), 0)
def casa(m, g, p):
    if p['local'] == 'feito': return       # construido por gassamar.casa
    x, z = g.centroid.x, g.centroid.y; B = m.chunks[m.cid(x, z)]; tel = np.array(p.get('telha', (150, 150, 150))) / 255 * .97
    if p['local'] == 'gassamar': return gassamar.casa(m, g, tel)
    if p['local'] in ('super', 'piedade', 'loja_bomba'): return referencias.casa(m, g, p['local'])
    if p['local'] == 'serrao': return serrao.casa(m, g)
    if p['local'] == 'lobao': return lobao.casa(m, g)
    if p['local'] in ('talho', 'social', 'pre', 'vazio', 'palheira', 'papillon', 'escola', *centro.bairros.bar75.NOMES, *centro.bairros.quinta.NOMES, *centro.bairros.capelas.NOMES, *[n for q in centro.bairros.OUTROS for n in q.NOMES]): return centro.casa(m, g, p['local'])
    return moradia(m, B, g, tel) if p['local'] == 'casa' else predio(m, B, g, tel, p['local'] == 'predio')
def predio(m, B, g, tel, lojas):
    """Dois pisos em creme: em baixo cafe e loja, em cima habitacao com varandas; escada exterior na empena do lado da entrada."""
    D = B['detalhe']; g = g.buffer(-.4, join_style=2); c = _lados(g, (-.4, -.9)); f = Ref(c[0], c[1], 0); base = max(_chao(m, f.a + f.t * u + f.n * .5) for u in (1, f.L / 2, f.L - 1)) + .08; y0 = min(_chao(m, q) for q in c) - .8; eave = base + 6.1; L = f.L
    _anel(m, B, c, y0, eave, CREME); mr = shapely.geometry.polygon.orient(Polygon(c), -1); m.gable(B, mr, mr, eave, .42, .45, tel, .5, CREME, base, 'muro_reboco', .1); f = Ref(c[0], c[1], base); o = Ref(c[1], c[2], base); t = Ref(c[2], c[3], base); e = Ref(c[3], c[0], base)
    caixa(D, f, 0, L, -.4, .45, 0, .04, GRANITO, 0, 'fc'); caixa(D, f, 0, L, 2.86, 3.02, 0, .1, CREME2, 0, 'fcb')
    # piso de cima
    for u0, u1 in ((.5, L * .46), (L * .54, L - .5)):
        caixa(D, f, u0, u1, 2.86, 3.02, 0, 1.25, CREME2, 0); caixa(D, f, u0, u1, 3.0, 3.85, 1.13, 1.25, CREME2, 0); caixa(D, f, u0, u0 + .12, 3., 3.85, 0, 1.13, CREME2, 0); caixa(D, f, u1 - .12, u1, 3., 3.85, 0, 1.13, CREME2, 0); caixa(D, f, u0 - .03, u1 + .03, 3.85, 3.9, 1.1, 1.28, GRANITO, 0)
        w = u1 - u0; janela(D, f, u0 + .5, 3.1, 1.5, 2.1, 'persiana'); janela(D, f, u0 + w / 2 - .5, 3.1, 1.2, 2.1, 'vidro'); janela(D, f, u1 - 2.1, 3.9, 1.5, 1.3, 'persiana')
    for r in (t, o, e):
        for u in np.arange(1.6, r.L - 1.8, 3.4):
            if r is o and u < 10.2: continue
            janela(D, r, u, 3.9, 1.2, 1.25, 'persiana')
            if r is not e: janela(D, r, u, 1., 1.1, 1.05, 'vidro')
    if lojas:
        # visto da rua, da esquerda para a direita: cafe com toldo, loja com a montra tapada, entrada da casa
        janela(D, f, .8, .62, 2.6, 1.75); porta(D, f, 3.75, 1.15, 2.4); janela(D, f, 5.2, .62, 2.7, 1.75); q = [f.p(.5, 2.72, .05), f.p(8.3, 2.72, .05), f.p(8.3, 2.3, 1.7), f.p(.5, 2.3, 1.7)]
        for s in (1, -1): face(D, q, f.d3(0, s, .3 * s), (.93, .91, .86, 0) if s > 0 else (.62, .60, .56, 0))
        caixa(D, f, .5, 8.3, 2.08, 2.3, 1.69, 1.7, (.55, .07, .08), 0, 'ft'); caixa(D, f, 8.75, 8.95, 0, 2.86, 0, .06, CREME2, 0, 'fed')
        janela(D, f, 9.3, .62, 2.5, 1.7, 'tapada'); porta(D, f, 12.05, 1.05, 2.4); caixa(D, f, 13.45, 13.65, 0, 2.86, 0, .06, CREME2, 0, 'fed'); caixa(D, f, L - 1.6, L - 1., .9, 1.5, 0, .1, (.70, .70, .68), .1)
        ang = round(math.atan2(f.n[0], f.n[1]), 3)
        for u, v, k, w, extra in ((4.4, 3.42, 'cafe', 3.2, {}), (11.2, 2.52 + .02, 'moda', 4.2, {'tx': 'MODA CHIQUE LILISTORE', 'cor': [.05, .045, .05]})):
            a = f.p(u, v, 1.36 if k == 'cafe' else .14); m.props.append(dict(t='loja', k=k, x=round(a[0], 2), y=round(a[1], 2), z=round(a[2], 2), r=ang, w=w, **extra))
        for k in range(16):       # escada encostada a empena, a subir da rua para o patamar
            caixa(D, o, 1. + k * .29, 1.29 + k * .29, -.8, (k + 1) * 3.02 / 16, 0, 1.25, LAJE, 0, 'ftce')
        caixa(D, o, 5.64, 9.6, 2.84, 3.02, 0, 1.4, LAJE, 0); guarda(D, o, 5.64, 9.6, 3.02, 1.34)
        for u in (5.8, 9.4): caixa(D, o, u, u + .2, -.8, 2.84, 1.1, 1.3, CREME2, 0, 'fted')
        for k in range(17): u = 1.05 + k * .29; caixa(D, o, u - .015, u + .015, k * 3.02 / 16, k * 3.02 / 16 + .95, 1.18, 1.21, BRANCO, .1, 'fted')
        a, b = o.p(1.05, .95, 1.2), o.p(5.69, 3.97, 1.2); face(D, [a, b, (b[0], b[1] + .05, b[2]), (a[0], a[1] + .05, a[2])], o.d3(0, 0, 1), (*BRANCO, .1)); face(D, [a, b, (b[0], b[1] + .05, b[2]), (a[0], a[1] + .05, a[2])], o.d3(0, 0, -1), (*BRANCO, .1))
        porta(D, o, 6.6, 1.1, 2.2, (.30, .17, .10), True, 3.02); janela(D, o, 8.2, 3.9, 1.1, 1.2, 'persiana')
        DEPOIS.append((f, L))
    else: porta(D, f, 1.2, 1.1, 2.3); janela(D, f, 3.2, .9, 1.6, 1.4); caixa(D, f, 6.2, 9.2, 0, 2.4, 0, .05, (.80, .79, .74), .1); [caixa(D, f, 6.2, 9.2, k * .3, k * .3 + .02, .05, .06, (.6, .59, .55), 0, 'f') for k in range(1, 8)]; janela(D, f, 10.2, .9, 1.6, 1.4)
def moradia(m, B, g, tel):
    """Casa terrea branca e cinzenta com alpendre de arcos virado para a rua e para a travessa."""
    D = B['detalhe']; c = _lados(g.buffer(-.5, join_style=2), (.83, .56)); f = Ref(c[0], c[1], 0); L = f.L; P = math.dist(c[1], c[2]); fora = f.n
    ne = f.t @ np.array([.55, -.83]) > 0       # de que lado da frente fica a travessa
    ch = [_chao(m, q) for q in c]; base = (max(ch) + float(np.mean(ch))) / 2 + .2; y0 = min(_chao(m, q) for q in c) - .8; eave = base + 3.0; A, T = 2.5, 2.1; X = lambda u, o: f.a + f.t * u - fora * o; s0, s1 = (0, L - T) if ne else (T, L)
    full = shapely.geometry.polygon.orient(Polygon(c), -1); _anel(m, B, c, y0, base, (.62, .62, .62)); _poli(m, D, c, base + .005, LAJE)
    corpo = np.array(shapely.geometry.polygon.orient(Polygon([X(s0, A), X(s1, A), X(s1, P), X(s0, P)]), -1).exterior.coords)[:-1]; _anel(m, B, corpo, base, eave, CAL); m.gable(B, full, full, eave, .40, .5, tel, .4, CAL, base, 'muro_reboco', .1)
    _poli(m, D, c, eave - .02, CAL); v = np.array(c); D.add(np.c_[v[:, 0], np.full(4, eave - .03), v[:, 1]], (0, -1, 0), v, 0, (*CAL, 0), m.up(v, np.array([0, 1, 2, 0, 2, 3]))[::-1])       # teto do alpendre
    F = Ref(c[0], c[1], base); lado = Ref(c[1], c[2], base) if ne else Ref(c[3], c[0], base)
    def arcada(r, u0, u1, n):
        b = (u1 - u0) / n
        for k in range(n + 1): u = u0 + k * b; u = min(max(u, u0 + .14), u1 - .14); caixa(D, r, u - .14, u + .14, 0, 2.2, -.28, 0, BRANCO, 0, 'fted')
        for k in range(n): arco(D, r, u0 + k * b, u0 + (k + 1) * b, 2.15, 3., CINZA)
    arcada(F, 0, L, 3); arcada(lado, *((0, P * .72) if ne else (P * .28, P)), 3)
    # empena cinzenta do lado da travessa
    w = lado.L; h = (w + 1.) / 2 * .4 - .28; D.add(np.array([lado.p(0, 3., .03), lado.p(w, 3., .03), lado.p(w / 2, 3. + h, .03)]), (lado.n[0], 0, lado.n[1]), ((0, 0), (1, 0), (.5, 1)), 0, (*CINZA, 0), (lambda q: [0, 1, 2] if np.cross(q[2] - q[0], q[1] - q[0]) @ np.array([lado.n[0], 0, lado.n[1]]) > 0 else [0, 2, 1])(np.array([lado.p(0, 3., 0), lado.p(w, 3., 0), lado.p(w / 2, 3. + h, 0)])))
    pf = Ref(X(s0, A), X(s1, A), base); W = pf.L
    for u in (1.2, W / 2 - .8, W - 2.8): janela(D, pf, u, .15 if u > 1.3 and u < W - 3 else .9, 1.6, 2.1 if u > 1.3 and u < W - 3 else 1.35, 'persiana', GRANITO)
    pl = Ref(X(s1, A), X(s1, P), base) if ne else Ref(X(s0, P), X(s0, A), base); caixa(D, pl, 0, pl.L, 0, 2.98, 0, .02, GRENA, 0, 'f'); a0 = .8 if ne else pl.L - 7.4
    for k, tp in enumerate(('persiana', 'porta', 'persiana')): u = a0 + k * 2.4; porta(D, pl, u, 1.1, 2.2, BRANCO, True) if tp == 'porta' else janela(D, pl, u, .3, 1.2, 1.9, 'persiana', BRANCO)
    tr = Ref(X(s1, P), X(s0, P), base); sw = Ref(c[3], c[0], base) if ne else Ref(c[1], c[2], base)
    for u in np.arange(1.5, tr.L - 2, 3.3): janela(D, tr, u, 1., 1.2, 1.2, 'vidro')
    for u in np.arange(1.8, sw.L - 4, 3.): janela(D, sw, u + (0 if ne else 2.6), 1., .8, 1.2, 'vidro', GRANITO)
    # chamine larga, na agua da frente
    u = L - 4.2 if ne else 4.2; yt = eave + 2.5; q = Ref(X(u - .6, 4.4), X(u + .6, 4.4), eave); caixa(D, q, 0, 1.2, .2, 2.75, -.85, 0, CINZA, 0, 'fted'); caixa(D, q, -.14, 1.34, 2.75, 2.84, -.99, .14, CAL, 0); caixa(D, q, .02, 1.18, 2.84, 3.05, -.83, -.02, (.12, .12, .12), 0); caixa(D, q, -.12, 1.32, 3.05, 3.16, -.97, .12, tuple(tel * .9), 0)

# ---------------------------------------------------------------- tudo o que nao e edificio
def _cor(c): return lambda v: (*c, 0)
def _tira(a, b, w): return LineString([a, b]).buffer(w / 2, cap_style=2)
def exteriores(m):
    gassamar.exteriores(m); serrao.exteriores(m); vilamaior.exteriores(m); referencias.exteriores(m); lobao.exteriores(m); centro.exteriores(m)
    ch = m.chunks; Dt = lambda p: ch[m.cid(p[0], p[1])]['detalhe']; rng = np.random.default_rng(37)
    # fiada de pedra clara da lomba
    a, b = I((225, 716), (233, 846)); L = math.dist(a, b); t = (b - a) / L
    for k in range(int(L)): m.drape(_tira(a + t * (k + .02), a + t * (k + .97), .85), 'detalhe', .05, attr=_cor((.80, .79, .76) if k % 2 else (.75, .74, .71)))
    for g in (PREDIO, PREDIO2): m.drape(g.buffer(.3, join_style=2).difference(g.buffer(-.5, join_style=2)).difference(m.RALL), 'detalhe', .14, attr=_cor((.62, .60, .56)))
    # relva do separador com lancil baixo, adro da igreja, praceta e degraus de relva
    for l in m.lines(VERDE.boundary): m.wall_line(np.array(l.coords), .14, 'muro_reboco', (.70, .69, .66), .14)
    m.drape(ADRO.difference(ruas.alarga(m, .05)).difference(m.BU), 'passeio', .1, attr=lambda v: np.c_[np.full(len(v), .84), np.zeros((len(v), 2)), np.ones(len(v))])
    praca = Polygon(I((297, 445), (330, 395), (400, 368), (470, 385), (580, 423), (580, 440), (470, 440), (400, 460), (362, 500), (322, 506), (299, 478))); trilhos = [LineString(I(*q)).buffer(1.3, cap_style=2) for q in (((530, 440), (545, 490), (560, 552)), ((592, 385), (580, 492)), ((520, 465), (585, 465)))]
    m.drape(shapely.union_all([praca, Polygon(I((545, 315), (600, 385), (660, 392), (705, 372), (690, 345))), *trilhos]).difference(ruas.alarga(m, .1)), 'detalhe', .05, attr=_cor((.60, .54, .45)))
    for q, h in (((345, 550), (353, 520), (372, 492), (405, 467), (445, 453), (480, 450)), .5), (((300, 415), (322, 394), (355, 376), (400, 368)), .5), (((465, 328), (510, 338), (560, 362), (592, 388)), .3): m.wall_line(I(*q), h, 'muro_reboco', CAL, .3)
    for q in (((566, 536), (660, 506), (748, 456)), ((594, 493), (680, 470), (741, 430)), ((596, 466), (675, 446), (732, 410)), ((596, 441), (667, 426), (723, 393)), ((598, 411), (660, 400), (713, 376))): m.wall_line(I(*q), .32, 'muro_reboco', (.78, .77, .73), .25)
    m.drape(_tira(*I((722, 380), (758, 460)), 2.2), 'passeio', .1, attr=lambda v: np.c_[np.full(len(v), .84), np.zeros((len(v), 2)), np.ones(len(v))])
    m.wall_line(I((236, 704), (764, 459)), .45, 'muro_reboco', CAL, .3)       # murete entre o passeio e a relva
    for k in range(24):       # estacionamento marcado junto ao jardim
        q = I((392, 228))[0] + (I((694, 336))[0] - I((392, 228))[0]) * k / 23; s = q + np.array([-.28, .96]) * -4.4; d = _tira(q, s, .1).intersection(m.RALL)
        for g in m.polys(d): m.drape(g, 'marcas', .045)
    for f, L in DEPOIS:       # muro e portao da entrada da casa por cima da loja
        w0, w1 = f.a + f.t * (L + 1.5) + f.n * .1, f.a + f.t * (L + 6.4) + f.n * .1; m.wall_line(np.array([f.a + f.t * L + f.n * .1, w0]), 1.25, 'muro_reboco', CREME, .2); m.wall_line(np.array([w1, w1 + f.t * 1.4]), 1.25, 'muro_reboco', CREME, .2); y = _chao(m, (w0 + w1) / 2); h = Ref(w0, w1, y); guarda(Dt(w0), h, .05, h.L - .05, .02, 0, BRANCO, 1.3)
    # esplanada do cafe no separador
    for (px, pz), cor in (((390, 711), (.62, .08, .09)), ((410, 701), (.93, .92, .88))):
        x, z = I((px, pz))[0]; y = _chao(m, (x, z)); D = Dt((x, z)); tubo(D, x, z, y, y + 2.55, .03, (.8, .8, .8), .6); a = [(x + sx * 1.35, y + 2.12, z + sz * 1.35) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = (x, y + 2.6, z)
        for k in range(4):
            q = [a[k], a[(k + 1) % 4], T, T]; n = np.array([(a[k][0] + a[(k + 1) % 4][0]) / 2 - x, 1.8, (a[k][2] + a[(k + 1) % 4][2]) / 2 - z])
            for s in (1, -1): p = np.array(q[:3]); v = np.cross(p[2] - p[0], p[1] - p[0]) @ (n * s) > 0; D.add(p, n * s / np.linalg.norm(n), ((0, 0), (1, 0), (.5, 1)), 0, (*(cor if s > 0 else tuple(c * .7 for c in cor)), 0), [0, 1, 2] if v else [0, 2, 1])
        r = Ref((x - .4, z + .4), (x + .4, z + .4), y); caixa(D, r, 0, .8, .7, .74, -.8, 0, (.85, .85, .84), .2)
        for dx, dz in ((-.95, 0), (.95, 0)): q = Ref((x + dx - .21, z + .21), (x + dx + .21, z + .21), y); caixa(D, q, 0, .42, .42, .46, -.42, 0, (.30, .20, .13), .1); caixa(D, q, *((0, .04) if dx < 0 else (.38, .42)), .46, .88, -.42, 0, (.30, .20, .13), .1); [caixa(D, q, u, u + .04, 0, .42, w - .04, w, (.2, .2, .2), .3, 'fted') for u in (0, .38) for w in (0, -.38)]
    # casa da Rua do Marzido: muros, portao, patio e palmeiras
    E, S, W, N = R((688, 402), (545, 612), (238, 420), (425, 190)); t = (S - E) / math.dist(S, E); L = math.dist(S, E); g0, g1 = E + t * (L - 4.9), E + t * (L - .5); m.wall_line(np.array([E, g0]), 1.05, 'muro_reboco', CAL, .22)
    y = _chao(m, (g0 + g1) / 2); D = Dt(g0); r = Ref(g0, g1, y); r = r if r.n @ np.array([.83, .56]) > 0 else Ref(g1, g0, y)
    for u in (0, r.L): caixa(D, r, u - .22, u + .22, -.5, 1.75, -.22, .22, GRANITO, 0, 'fted'); caixa(D, r, u - .28, u + .28, 1.75, 1.83, -.28, .28, LAJE, 0)
    for u0, u1 in ((.26, r.L / 2 - .03), (r.L / 2 + .03, r.L - .26)):
        for v in (.12, .75, 1.32): caixa(D, r, u0, u1, v, v + .06, -.03, .0, BRANCO, .1)
        for u in np.arange(u0 + .04, u1 - .02, .115): caixa(D, r, u, u + .07, .06, 1.5, 0, .025, BRANCO, .1, 'fted')
    c = E + t * (L - 4.9) / 2; q = Ref(E, g0, 0); n = q.n if q.n @ np.array([.83, .56]) > 0 else -q.n
    m.wall_line(np.array([E, E + (N - E) * .45]), 1.45, 'muro_reboco', (.46, .45, .43), .22); m.wall_line(np.array([E + (N - E) * .45, N]), 1.1, 'muro_reboco', (.55, .54, .51), .2); m.wall_line(np.array([S, W]), 1.25, 'muro_reboco', (.62, .61, .58), .2); m.wall_line(np.array([W, N]), 1.2, 'muro_reboco', (.62, .61, .58), .2)
    fora = CASA.buffer(-.45, join_style=2); m.drape(Polygon(R((640, 385), (525, 548), (520, 595), (545, 606), (683, 404))).difference(fora), 'detalhe', .05, attr=_cor((.24, .25, .27))); m.drape(Polygon(R((378, 445), (495, 278), (425, 200), (250, 418), (510, 590), (525, 548))).difference(fora), 'detalhe', .04, attr=_cor((.76, .72, .64)))
    for k in (.25, .5, .75): a = R((640, 385))[0] * (1 - k) + R((525, 548))[0] * k; m.drape(_tira(a + n * .2, a + n * 3.1, .12), 'detalhe', .065, attr=_cor(CAL))
    for px, pz, s in ((580, 520, 1.15), (655, 412, 1.05)): x, z = R((px, pz))[0]; cica(Dt((x, z)), x, z, _chao(m, (x, z)), s)
def arvores(m):
    """(x, z, tipo, escala). Tipo 12: arvore de folha roxa. Posicoes vistas na ortofoto; a especie e estimada."""
    sep = [(262, 768), (300, 750), (368, 716), (478, 662), (535, 632), (598, 601), (660, 571), (722, 543)]; norte = [(290, 688), (370, 652), (425, 626), (490, 597), (540, 573), (620, 536), (690, 503)]; sul = [(520, 716), (700, 636), (780, 600)]; av = [(330, 92), (326, 145), (243, 520), (270, 545), (232, 577), (224, 626)]; largo = [(330, 268), (365, 285), (330, 340), (300, 345), (390, 345), (473, 450), (752, 352), (780, 358)]; o = []; oliveiras = largo[:5]; largo = largo[5:]
    for L, tp, s in ((sep, None, .40), (norte, 2, .30), (sul, 2, .34), (av, 2, .36), (largo, 2, .46), (oliveiras, 3, .95)):
        for k, (px, pz) in enumerate(L): x, z = I((px, pz))[0]; o.append((x, z, (12 if k % 2 == 0 else 2) if tp is None else tp, s * (1 + .12 * math.sin(px * 3.1 + pz))))
    return np.concatenate([np.array(o + gassamar.arvores()), centro.arvores(m)])
