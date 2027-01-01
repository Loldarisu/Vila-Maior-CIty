"""Quintais e jardins das ruas de Vila Maior, medidos nas ortofotos por tools/fotografia/jardins.py, para build_map.py.
Real: contorno dos patios, relvados e hortas, telhados dos anexos, sitio das entradas e arvores da Rua Doutor Ferreira Pinto. Estimado: sebes, hortensias, material do chao e alturas."""
import json, math, os, random
import ruas
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point, box
from shapely import STRtree
import fidelidade, natureza
from referencias import X
from ruas import face

RUA = 'Rua Doutor Ferreira Pinto'; TROCO = X((-1575, 18), (-1455, 204))       # troco com passeio e arvores dos dois lados
def dados(m):
    d = getattr(m, '_jardins', None)
    if d is None:
        d = (fidelidade.medidas(m, 'jardins') if m.CFG.get('locais_a_mao') else {}) or {}; pol = lambda q: shapely.make_valid(Polygon(q[0], q[1:]))
        dentro = lambda g: m.AREA.buffer(-20).contains(g)
        d = dict(patio=[(q[0], g) for q in d.get('patio', []) if dentro(g := pol(q[1:]))], relva=[g for q in d.get('relva', []) if dentro(g := pol(q))], terra=[g for q in d.get('terra', []) if dentro(g := pol(q))], anexos=[q for q in d.get('anexos', []) if dentro(Polygon(q['r']))]); m._jardins = d
    return d
def anexos(m, bld):
    """Telhados vistos na fotografia que ainda nao tinham edificio."""
    T = STRtree([b[0] for b in bld]); est = fidelidade.Partido(m, shapely.union_all([r.g.buffer(r.w / 2 + .4) for r in [*m.roads, *m.cortes.TIRADAS] if r.g.length > .1])); L = shapely.union_all([m.locais.limpo(False), m.equipamentos.limpo()]); LC = m.locais.centro.limpo(); novos = []; fora = 0; FEITAS = ('talho', 'social', 'pre', 'palheira', 'papillon', 'escola', *m.locais.centro.bairros.bar75.NOMES, *m.locais.centro.bairros.quinta.NOMES, *m.locais.centro.bairros.capelas.NOMES, *[n for q in m.locais.centro.bairros.OUTROS for n in q.NOMES])
    for q in dados(m)['anexos']:
        g = shapely.geometry.polygon.orient(Polygon(q['r']), -1)
        if g.is_valid and not est.perto(g).intersects(g) and not any(bld[i][1].get('local') not in FEITAS for i in T.query(g.buffer(-.3), predicate='intersects')) and not g.intersects(L) and not any(o[0].intersects(g) for o in novos):
            if g.intersects(LC) or len(T.query(g.buffer(-.3), predicate='intersects')): novos.append(m.locais.centro.vazio([g, {'medida': True, 'telha': q['c']}])); fora += 1; continue       # guarda o lugar na lista: o aspeto das casas seguintes depende dele
            novos.append([g, {'medida': True, 'telha': q['c'], **({'anexo': True} if g.area < 58 else {})}])
    m.STATS['anexos_nos_quintais'] = len(novos) - fora; bld += novos; bld.sort(key=lambda b: bool(b[1].get('extra')))       # casas a mais das zonas refeitas a mao: depois de todas, para nenhuma outra mudar de lugar na lista
def _no_troco(r): p = r.g.interpolate(.5, normalized=True); a, b = TROCO; return r.name == RUA and a[0] < p.x < b[0] and a[1] < p.y < b[1]
def estradas(m, roads):
    for r in roads:
        if _no_troco(r): r.w = r.wantes = 6.
def passeios(m):
    B = box(*TROCO.ravel()); o = [l.buffer(4.7, cap_style=2).difference(l.buffer(3., cap_style=2)) for r in m.roads if r.name == RUA and r.w == 6. and not (l := r.g.intersection(B)).is_empty]
    return shapely.union_all(o) if o else Polygon()
# copas do passeio da Rua Doutor Ferreira Pinto, lidas a olho na ortofoto (os troncos vao para 80 cm do lancil)
RUA_ARV = X((-1504, 46.7), (-1512, 64.2), (-1525.8, 111.8), (-1525.8, 119.8), (-1527.8, 129.5), (-1532.6, 155), (-1538.2, 170), (-1489.8, 39.2), (-1493.7, 47.8), (-1498.8, 62.3), (-1513.2, 92.8), (-1516.2, 100), (-1517.7, 108.2), (-1519.2, 115.2), (-1521.3, 123.8), (-1522.8, 131.8), (-1526.7, 147.5), (-1528.5, 155.8), (-1531.5, 170.8), (-1529.2, 196.2))
def arvores(m):
    R = [r for r in m.roads if r.name == RUA and r.w == 6.]; o = []
    if not R: return np.zeros((0, 4))
    for x, z in RUA_ARV:
        p = Point(x, z); r = min(R, key=lambda r: r.g.distance(p)); d = max(r.g.distance(p), .01); e = r.g.interpolate(r.g.project(p)); q = np.array([e.x, e.y]) + (np.array([x, z]) - [e.x, e.y]) / d * 3.8
        if d > 7.5 or min(k.g.distance(Point(q)) - k.w / 2 for k in m.roads if k.name != RUA) < 2 or m.BU.distance(Point(q)) < 1: continue
        o.append((*q, 2, .40 + .05 * math.sin(x * 3 + z)))
    m.STATS['arvores_de_rua'] = len(o); return np.array(o).reshape(-1, 4)

def _livre(m):
    """Chao dos quintais: fora das estradas, dos passeios, das casas e dos sitios feitos a mao."""
    d = dados(m); z = [g for _, g in d['patio']] + d['relva'] + d['terra']
    if not z: return None
    c = box(*shapely.total_bounds(np.array(z, object))).buffer(5); return fidelidade.Partido(m, shapely.union_all([ruas.alarga(m, .4).intersection(c), m.SW.buffer(.3).intersection(c), m.BU.buffer(.02).intersection(c), m.LIMPO.intersection(c), m.DECKS.buffer(2).intersection(c)]))
def frente(m, mb):
    """Muros da frente na zona medida: seguidos, com entrada so onde o patio chega a rua. Devolve o que fica para a regra geral."""
    d = dados(m)
    if not d['patio']: return mb
    zona = m.shapely.union_all([g for _, g in d['patio']] + d['relva']).buffer(14); aberto = STRtree(P := [g.buffer(1.3) for _, g in d['patio'] if g.area > 14]); meu = mb.intersection(zona); n = 0; km = 0.
    for l in m.lines(shapely.line_merge(meu) if meu.geom_type == 'MultiLineString' else meu):
        if l.length < 3: continue
        cortes = []
        for i in aberto.query(l, predicate='intersects'):
            c = l.intersection(P[i])
            for q in shapely.get_parts(c):
                if q.geom_type == 'LineString' and q.length > 2.2: s = sorted((l.project(Point(q.coords[0])), l.project(Point(q.coords[-1])))); cortes.append(s)
        cortes.sort(); juntos = []
        for a, b in cortes:
            if juntos and a < juntos[-1][1] + 1.5: juntos[-1][1] = max(b, juntos[-1][1])
            else: juntos.append([a, b])
        # uma entrada comprida e um patio inteiro a vista: fica uma de 4,2 m com portao e o resto com muro; acima de 14 m e um largo aberto
        ent = [(a, b) if b - a <= 5 or b - a > 14 else ((a + b) / 2 - 2.1, (a + b) / 2 + 2.1) for a, b in juntos]; s = 0.; ant = None
        for a, b in ent + [(l.length, None)]:
            u = s; q = None
            while u < a - 1:
                v = a if a - u < 24 else u + 17; seg = shapely.ops.substring(l, u, v); c = np.array(seg.coords); q = l.interpolate((u + v) / 2)
                if len(c) < 2 or seg.length < .8: break
                bi = m.small_i[m.ct_.query((q.x, q.y))[1]]; rr = random.Random(m.NUM[bi] * 7 + 1); rr.uniform(12, 21); rr.random(); st = 'muro_pedra' if rr.random() < .42 else 'muro_reboco'; hg = rr.choice([.75, .9, 1.1, 1.4, 1.7]); W = m.wall_line(c, hg, st, m.WALLC[rr.randrange(6)]); m.WV.append(seg); m.ruas.muro(m, W, hg, st, random.Random(m.NUM[bi] * 13)); km += seg.length
                if ant is not None: m.ruas.portao(m, ant, c[0], hg, random.Random(m.NUM[bi] * 13)); n += 1
                ant = None; m.FRENTE.append((seg, hg, bi)); fim = c[-1]; u = v
            ant = fim if q is not None and b is not None and b - a <= 5.9 else None; s = b if b is not None else s
    m.STATS['muros_da_frente_medidos_m'] = round(km); m.STATS['entradas_medidas'] = n; return mb.difference(zona)
def sem_muro(m):
    """Nenhum muro estimado entre vizinhos atravessa um patio medido."""
    g = [p.buffer(-.6) for _, p in dados(m)['patio']]; return [q for q in g if not q.is_empty]

def _chao(m, patios, relvados):
    """Patios e relvados numa imagem de 1 m por ponto que o shader do terreno le: nao acrescenta malhas nem desenhos.
    r relvado, g patio (fraccao coberta), b material do patio (0 cimento, 1/3 calcada, 2/3 blocos, 1 lajetas), a claridade medida."""
    from rasterio.features import rasterize
    from rasterio.transform import from_origin
    from scipy import ndimage
    if not patios + relvados: return
    b = shapely.total_bounds(np.array([q[0] for q in patios] + relvados, object)); x0, z0 = np.floor(b[:2]) - 4; w, h = (np.ceil(b[2:]) + 4 - [x0, z0]).astype(int)
    def fracao(gs): return (rasterize([(g, 1) for g in gs], (h * 4, w * 4), transform=from_origin(x0, z0, .25, -.25), dtype=np.uint8).reshape(h, 4, w, 4).sum((1, 3)) * 15.9375).astype(np.uint8) if gs else np.zeros((h, w), np.uint8)
    t = from_origin(x0, z0, 1, -1); n = rasterize([(q[0], k + 1) for k, q in enumerate(patios)], (h, w), transform=t, all_touched=True, dtype=np.int32); i = ndimage.distance_transform_edt(n == 0, return_distances=False, return_indices=True); n = n[tuple(i)]; tab = np.array([(0, 128)] + [q[1:] for q in patios], np.uint8)
    _mosaico(m, np.dstack([fracao(relvados), fracao([q[0] for q in patios]), tab[n]]).astype(np.uint8), x0, z0)
LADO, MARGEM = 112, 8
def _mosaico(m, img, x0, z0):
    """So se guardam os quadrados de 112 m que tem patios ou relvados (ha sitios espalhados pelo mapa todo): cada um leva 8 pontos de margem para as reducoes da imagem nao misturarem vizinhos. O indice diz onde esta cada quadrado (0 0 0 = vazio)."""
    T, g = LADO, MARGEM; h, w = img.shape[:2]; nx, nz = -(-w // T), -(-h // T); e = np.zeros((nz * T + 2 * g, nx * T + 2 * g, 4), np.uint8); e[g:g + h, g:g + w] = img
    ch = [(i, j) for j in range(nz) for i in range(nx) if e[j * T:(j + 1) * T + 2 * g, i * T:(i + 1) * T + 2 * g, :2].any()]; c = int(np.ceil(np.sqrt(len(ch)))); l = -(-len(ch) // c); t = T + 2 * g; A = np.zeros((l * t, c * t, 4), np.uint8); I = np.zeros((nz, nx, 3), np.uint8)
    for k, (i, j) in enumerate(ch): v, u = divmod(k, c); A[v * t:(v + 1) * t, u * t:(u + 1) * t] = e[j * T:(j + 1) * T + 2 * g, i * T:(i + 1) * T + 2 * g]; I[j, i] = u, v, 255
    A.tofile(os.path.join(m.OUT, 'quintais.u8')); I.tofile(os.path.join(m.OUT, 'quintais_indice.u8')); json.dump([float(x0), float(z0), nx, nz, c, l, T, g], open(os.path.join(m.OUT, 'quintais.json'), 'w'))
def hortas(m): return [(g, 1) for g in dados(m)['terra']]
def superficie(m, sf):
    """O carro sente pavimento nos patios."""
    if m.PATIOS: sf[(sf == 0) & (m.raster([(q, 1) for q in m.PATIOS], 1) > 0)] = 6

def _sebe(m, a, b, alt, larg, rng, base=None):
    """Sebe aparada com o topo irregular, na malha dos pormenores (sem mais um desenho por bloco)."""
    L = math.dist(a, b); n = max(1, round(L / .7)); t = (b - a) / L; f = np.array([-t[1], t[0]]) * larg / 2; B = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; c = [a + (b - a) * k / n for k in range(n + 1)]; y = m.bil(m.H, np.array([q[0] for q in c]), np.array([q[1] for q in c])) if base is None else np.linspace(*base, n + 1); h = alt + rng.uniform(-.05, .05, n + 1); w = 1 + rng.uniform(-.16, .16, n + 1)
    p = lambda k, s, v: (c[k][0] + f[0] * s * w[k], y[k] + v, c[k][1] + f[1] * s * w[k]); cor = (.25, .30, .16, .3)
    for k in range(n):
        cor = (*(np.array([.25, .30, .16]) * rng.uniform(.94, 1.06)), .3)
        u0, u1 = L * k / n, L * (k + 1) / n
        for s in (1, -1): face(B, [p(k, s, -.2), p(k + 1, s, -.2), p(k + 1, s * .8, h[k + 1]), p(k, s * .8, h[k])], (f[0] * s, .12, f[1] * s), cor, ((u0, 0), (u1, 0), (u1, alt), (u0, alt)))
        face(B, [p(k, 1 * .8, h[k]), p(k + 1, .8, h[k + 1]), p(k + 1, -.8, h[k + 1]), p(k, -.8, h[k])], (0, 1, 0), cor, ((u0, 0), (u1, 0), (u1, larg), (u0, larg)))
    for k, s in ((0, -1), (n, 1)): face(B, [p(k, -1, -.2), p(k, 1, -.2), p(k, .8, h[k]), p(k, -.8, h[k])], (t[0] * s, 0, t[1] * s), cor, ((0, 0), (larg, 0), (larg, alt), (0, alt)))
    return LineString([a, b])
FLOR = [(.72, .40, .55), (.42, .48, .74), (.82, .80, .78), (.68, .20, .22)]
def _hortensia(m, x, z, rng, cor):
    """Tufo de folhas com cabecas de flor."""
    D = m.chunks[m.cid(x, z)]['detalhe']; y = float(m.bil(m.H, np.array([x]), np.array([z]))[0])
    for k in range(11):
        flor = k > 6; a = k * 2.4 + rng.uniform(0, .5); r = rng.uniform(.08, .42); u = np.array([math.cos(a), math.sin(a)]); c = np.array([x, z]) + u * r; v = y + (.62 - r * .5 if flor else rng.uniform(.18, .45)); w = .11 if flor else .24; l = np.array([-u[1], u[0]]) * w; tom = rng.uniform(.8, 1.2); q = cor if flor else (.22, .33, .14)
        face(D, [(c[0] - l[0], v - w * .5, c[1] - l[1]), (c[0] + l[0], v - w * .5, c[1] + l[1]), (c[0] + l[0] * .8 - u[0] * w * .8, v + w * .8, c[1] + l[1] * .8 - u[1] * w * .8), (c[0] - l[0] * .8 - u[0] * w * .8, v + w * .8, c[1] - l[1] * .8 - u[1] * w * .8)], (u[0], .9, u[1]), (*[t * tom for t in q], 0))
def exteriores(m):
    d = dados(m); L = _livre(m)
    if L is None: return
    pecas = lambda g, a: [q for q in m.polys(L.tira(g.buffer(-.25).buffer(.25)).simplify(.12)) if q.area > a and q.buffer(-.35).area > .2 * q.area]; feitos = STRtree(m.OCUPADO) if m.OCUPADO else None; usado = lambda q: feitos is not None and any(m.OCUPADO[i].intersection(q).area > .25 * q.area for i in feitos.query(q, predicate='intersects')); ha = {'patio': 0., 'relva': 0.}; postos = []; RE = []; chao = []
    for c, g in d['patio']:
        claro = int(min(sum(c) / 3, 255))
        for q in pecas(g, 5):
            if usado(q): continue
            k = random.Random(int(g.centroid.x * 3) + 7 * int(g.centroid.y)).random(); ha['patio'] += q.area; postos.append(q); chao.append((q, 0 if k < .40 else 85 if k < .60 else 170 if k < .84 else 255, claro))
    gs = [b[0] for b in m.bld]; casas = STRtree(gs); PA = STRtree(postos) if postos else None
    for g in d['relva']:
        for q in pecas(g, 9):
            if q.area > 900 or usado(q) or not len(casas.query(q, predicate='dwithin', distance=14)): continue
            ha['relva'] += q.area; RE.append(q)
    # passeio de cimento a volta das casas, como ha em quase todas: a parede deixa de nascer da erva. Vai na imagem dos quintais, sem mais malhas
    shapely.prepare(m.LIMPO); ja = STRtree(postos + RE) if postos or RE else None       # so onde a imagem ja existe: no mapa todo passava de 200 MB
    for k, g in enumerate(gs):
        if 55 < g.area < 900 and ja is not None and len(ja.query(g, predicate='dwithin', distance=25)) and not m.bld[k][1].get('local') and not m.LIMPO.intersects(g):
            for q in m.polys(L.tira(g.buffer(1.15, join_style=2, mitre_limit=2).difference(g.buffer(-.3)))):
                if q.area > 1.5: postos.append(q); chao.append((q, 0, 138 + k % 5 * 6))
    import centro
    postos += [q[0] for q in centro.CHAO]; chao += centro.CHAO; RE += centro.relvados(m); m.PATIOS = postos; _chao(m, chao, RE)
    # sebes por dentro dos muros da frente, onde a fotografia mostra jardim e nao patio; hortensias encostadas as casas
    RT = STRtree(RE) if RE else None; cheio = STRtree(m.WV); ns = nh = 0
    for seg, hg, bi in m.FRENTE:
        rr = random.Random(m.NUM[bi] * 31 + 3)
        if RT is None or rr.random() < .45 or seg.length < 4: continue
        rng = np.random.default_rng(m.NUM[bi]); c = np.array(seg.simplify(.3).segmentize(6).coords); alt = hg + .15 + rr.random() * .5; lado = lambda p: m.RALL_D.distance(Point(*p))
        for k_, (a, b) in enumerate(zip(c[:-1], c[1:])):
            if math.dist(a, b) < 1.6: continue
            t = (b - a) / math.dist(a, b); n = np.array([-t[1], t[0]]); n = n if lado((a + b) / 2 + n) > lado((a + b) / 2 - n) else -n; a_, b_ = a + n * .62 + t * .25 * (k_ == 0), b + n * .62 - t * .25 * (k_ == len(c) - 2);       # do lado de dentro, longe da rua: a casa mais perto podia ser a do outro lado
            l = LineString([a_, b_]).buffer(.4)
            if not len(RT.query(l, predicate='dwithin', distance=3.5)) or m.PARAG_P.distance(l) < .3 or PA is not None and len(PA.query(l, predicate='intersects')) or m.BU.distance(l) < .6 or m.RALL.distance(l) < .5: continue
            _sebe(m, a_, b_, alt, .7, rng, (m.muros.cota(m, a), m.muros.cota(m, b))); ns += math.dist(a_, b_)
    for k, g in enumerate(gs):
        if RT is None or g.area < 55 or m.bld[k][1].get('local') or not len(RT.query(g, predicate='dwithin', distance=2.5)): continue
        rr = random.Random(m.NUM[k] * 17 + 5)
        if rr.random() < .5: continue
        cor = FLOR[rr.randrange(4)]; an = g.buffer(.65, join_style=2).exterior; rng = np.random.default_rng(m.NUM[k]); s0 = rr.random() * an.length; feitas = 0
        for j in range(26):
            p = an.interpolate((s0 + j * .95) % an.length)
            if len(RT.query(p, predicate='intersects')) and not (PA is not None and len(PA.query(p, predicate='dwithin', distance=.4))) and m.RALL.distance(p) > 1: _hortensia(m, p.x, p.y, rng, cor); nh += 1; feitas += 1
            if feitas == 5: break
    m.STATS['jardins'] = dict(patio_m2=round(ha['patio']), relva_m2=round(ha['relva']), sebes_m=round(ns), hortensias=nh)
