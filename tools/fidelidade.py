"""Aproxima o mapa da realidade onde os dados abertos falham: largura de cada rua, casas em falta e limites dos terrenos.
Chamado por build_map.py. Nenhum destes tres dados existe medido nas fontes abertas usadas: tudo o que aqui se calcula e ESTIMADO a partir de dados reais
(classe e nome da rua, distancia entre fachadas, moradas oficiais do INE) e conta-se em estatisticas.json como tal."""
import collections as C, json, math, os, random, zlib
import numpy as np, shapely
import ruas
from shapely import STRtree
from shapely.geometry import LineString, Point, Polygon, box
from scipy.spatial import cKDTree

def _polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type == 'Polygon' else [q for h in getattr(g, 'geoms', []) for q in _polys(h)]
def medidas(m, nome):
    """Medidas tiradas das ortofotos da DGT por tools/fotografia (vazio se a localidade ainda nao as tiver)."""
    p = os.path.join(m.BASE, m.CFG.get('medidas', '../dados/medidas'), nome + '.json'); return json.load(open(p, encoding='utf-8')) if m.CFG.get('usar_medidas', True) and os.path.exists(p) else {}
class Partido:
    """Poligono enorme (a rede de estradas toda) partido em quadrados, para que cada recorte pequeno nao tenha de o percorrer inteiro."""
    def __init__(s, m, g, lado=128):
        s.p = []
        def parte(q, x, z, n):
            q = shapely.clip_by_rect(q, x, z, x + n, z + n)
            if q.is_empty: return
            if not q.is_valid: q = shapely.make_valid(q)
            if n <= lado: s.p.append(q); return
            for a in (0, n / 2):
                for b in (0, n / 2): parte(q, x + a, z + b, n / 2)
        parte(g, -m.SIZE, -m.SIZE, m.SIZE * 2 if not m.FAIXAS else m.SIZE * 4); s.t = STRtree(s.p)
    def perto(s, g): return shapely.union_all([s.p[i] for i in s.t.query(g)])
    def tira(s, g): return g.difference(s.perto(g)) if len(s.t.query(g)) else g
class Perto:
    """Muitas geometrias com um indice: distancia e cruzamento rapidos em mapas grandes."""
    def __init__(s, geoms): s.t = STRtree(list(geoms))
    def distance(s, g): return float(s.t.query_nearest(g, return_distance=True, all_matches=False)[1][0]) if len(s.t.geometries) else 1e9
    def distancias(s, gs): (i, _), d = s.t.query_nearest(gs, return_distance=True, all_matches=False); o = np.full(len(gs), 1e9); o[i] = d; return o
    def intersects(s, g): return len(s.t.query(g, predicate='intersects')) > 0
def _boa(q):
    """Ha mesmo um telhado na fotografia? 's' e a nitidez das bordas, 'g' a parte verde."""
    return not (q['s'] < 13 or q['s'] < 17 and (q['g'] > .06 or q['c'][1] > q['c'][0]))
def cores(m, bld):
    """Cor real do telhado de cada edificio da fonte."""
    cor = medidas(m, 'cores'); n = 0
    for b in bld:
        c = cor.get('%.0f|%.0f' % b[1]['_c']) if '_c' in b[1] else None
        if c: b[1]['telha'] = c
        n += 'telha' in b[1]
    m.STATS['telhados_com_cor_medida'] = n
def moradas(m):
    """Pontos distintos das moradas dentro do mapa (varias portas no mesmo edificio contam uma vez)."""
    return np.array(sorted({(round(g.x, 1), round(g.y, 1)) for g, _ in m.load('address') if g.geom_type == 'Point' and m.AREA.contains(g)})).reshape(-1, 2)

# ---------------------------------------------------------------- larguras
NUM = {'EN': 7.0, 'ER': 7.0, 'EM': 6.0}
TETO = dict(viela=3.4, beco=3.2, travessa=4.6, caminho=4.2, escadas=2.6, quelha=3.2)      # tipo de rua que o proprio nome indica
CHAO = dict(avenida=6.2, alameda=6.2)
def _frentes(r, T, B, passo=6.):
    """Distancia do eixo a primeira fachada, dos dois lados, de 'passo' em 'passo' metros (99 = nao ha ate 20 m)."""
    s = np.arange(min(4, r.L / 2), r.L - 1, passo); a = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; b = np.c_[np.interp(s + .8, r.t, r.xz[:, 0]), np.interp(s + .8, r.t, r.xz[:, 1])]
    v = b - a; L = np.hypot(*v.T); k = L > .05; a, v = a[k], v[k] / L[k][:, None]; n = np.c_[-v[:, 1], v[:, 0]]; out = np.full((len(a), 2), 99.)
    for j, sg in enumerate((1, -1)):
        raios = shapely.linestrings(np.stack([a, a + n * sg * 20], 1)); ij = T.query(raios, predicate='intersects')
        for i, o in ij.T: out[i, j] = min(out[i, j], shapely.distance(shapely.points(a[i]), shapely.intersection(raios[i], B[o])))
    return out
def larguras(m, roads):
    """Uma largura por rua, em vez de uma por classe. Parte da classe e do numero da estrada; nas ruas locais manda o espaco entre fachadas; nunca passa de fachada a fachada."""
    B = [q for g, _ in m.load('building') for q in _polys(g) if q.area > 40]; P = moradas(m); t0 = STRtree(B)
    fora = t0.query_nearest(shapely.points(P), return_distance=True, all_matches=False)[1] > 5 if len(P) else np.zeros(0, bool)
    TF = [Polygon(q['r']) for q in medidas(m, 'telhados') if _boa(q)]; B += TF if TF else list(shapely.buffer(shapely.points(P[fora]), 4.5)); T = STRtree(B); med = medidas(m, 'ruas'); mr = C.defaultdict(list)
    LIM = dict(primary=(5.5, 9.5), secondary=(5.5, 9.5), tertiary=(4.8, 8.5), residential=(3., 8.), unclassified=(3., 7.), living_street=(3., 7.), unknown=(3., 6.), service=(2.6, 6.), pedestrian=(3., 6.)); medido = 0.; esp = {}; rua = C.defaultdict(list); tot = C.Counter()
    for r in roads:
        r.med = med.get(r.id + '|%.0f|%.0f' % tuple(r.xz[0]))
        if r.med and r.med[0] >= 2 and r.med[2] < 3: mr[(r.name, r.cls)] += [r.med[1]] * r.med[0]
    for r in roads:
        r.wreal = bool(r.p.get('width_rules')); r.wantes = r.w
        if r.cls in ('motorway', 'track') or r.link: continue
        f = _frentes(r, T, B); d = f[f.min(1) < 19]; k = d < 90; g = np.where(k.all(1), d.sum(1), 2 * d.min(1)); esp[id(r)] = g; q = (r.name or r.p['id'], r.cls); rua[q] += list(g); tot[q] += len(f)
    for r in roads:
        if id(r) not in esp or r.wreal: continue
        g = np.array(rua[(r.name or r.p['id'], r.cls)]); tipo = (r.name.split() or [''])[0].lower(); sub = r.p.get('subclass')
        ref = [str(q.get('ref') or '')[:2] for q in r.p.get('routes') or []]; num = max([NUM[q] for q in ref if q in NUM], default=0)
        if r.cls in ('primary', 'secondary', 'tertiary'):
            w = max(num, {'primary': 6.6, 'secondary': 6.3, 'tertiary': 5.6}[r.cls])
            if r.cls == 'tertiary' and not num and len(g) > 4: w = float(np.interp(np.percentile(g, 30), [8, 11, 16], [5.0, 5.5, 6.0]))
            if r.oneway: w = r.wantes        # separadores centrais e rotundas: ficam como estavam
        elif r.cls in ('residential', 'unclassified', 'living_street', 'unknown'):
            # aldeia antiga (fachadas a 6-9 m) da ruas estreitas; loteamentos (14 m ou mais) dao ruas com estacionamento
            w = float(np.interp(np.percentile(g, 30), [5, 7, 10, 14, 19], [3.6, 4.2, 4.9, 5.6, 6.4])) if len(g) > 4 else 4.6 if r.cls == 'residential' else 4.2
            c = min(len(g) / max(tot[(r.name or r.p['id'], r.cls)], 1) / .35, 1); w = w * c + min(w, 4.7) * (1 - c)      # poucas casas ao longo da rua: estrada rural
            if r.oneway: w = min(w, 5.0)
        elif r.cls == 'service': w = {'driveway': 3.0, 'alley': 3.2, 'parking_aisle': 5.0}.get(sub, 3.8)
        else: w = r.wantes
        if tipo in TETO: w = min(w, TETO[tipo])
        if tipo in CHAO and not r.oneway: w = max(w, CHAO[tipo])
        if med and r.cls in LIM and not (r.oneway and r.cls in ('primary', 'secondary', 'tertiary')):
            v = mr.get((r.name, r.cls)) if r.name else None
            if r.med and r.med[0] >= 2 and r.med[2] < 3: w = r.med[1]; medido += r.L       # medida na fotografia
            elif v and len(v) > 2: w = float(np.median(v)); medido += r.L                  # medida noutro troco da mesma rua
            elif r.cls in ('residential', 'tertiary', 'primary'): w *= 1.12                 # as estimativas saiam estreitas face as medidas
            w = float(np.clip(w, *LIM[r.cls]))
        l = esp[id(r)]; l = l if len(l) > 3 else g      # troco curto: vale a medida da rua toda
        if med and r.cls in LIM and r.med and r.med[0] >= 2 and r.med[2] < 3: l = l[:0]       # com medida nao ha teto: a casa e que se ajusta
        if len(l) and not r.oneway: w = min(w, max(float(np.percentile(l, 10)) - 1.2, {'primary': 5.6, 'secondary': 5.4, 'tertiary': 4.8}.get(r.cls, 3.0 if tipo in TETO or r.cls == 'service' else 3.5)))
        if r.oneway and r.L > 25:        # duas faixas paralelas de uma avenida: cabem as duas e o separador
            pts = shapely.points(np.c_[np.interp(np.linspace(.2, .8, 9) * r.L, r.t, r.xz[:, 0]), np.interp(np.linspace(.2, .8, 9) * r.L, r.t, r.xz[:, 1])]); ds = [2 * (float(np.median(shapely.distance(o.g, pts))) - o.w / 2 - .9) for o in roads if o is not r and o.surf == r.surf and o.cls != 'track' and o.g.distance(r.g) < 14 and o.L > 25 and np.max(shapely.distance(o.g, pts[2:-2])) < 14]
            if ds: w = min(w, max(min(ds), 3.5))
        r.w = round(float(np.clip(w, 2.5, 10)), 1)
    m.STATS['ruas_km_com_largura_medida'] = round(medido / 1000, 1)
def eixos(m, roads):
    """Desloca o eixo de cada rua para o meio da faixa vista na fotografia (o OSM falha ate cerca de 2 m). Os cruzamentos mexem-se em conjunto, para nada se desligar."""
    ch = lambda c: (round(c[0], 1), round(c[1], 1)); nos = C.defaultdict(list); presos = set(); passo = []
    for r in roads:
        t = np.gradient(r.xz, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]; r._n = np.c_[-t[:, 1], t[:, 0]]; q = getattr(r, 'med', None)
        r._d = float(np.clip(q[3], -2.2, 2.2)) if q and len(q) > 3 and q[0] >= 2 and q[2] < 3 and r.cls not in ('motorway', 'track') and not r.oneway else None
        r._k = [ch(c) for c in r.xz]
        if r.cls == 'motorway' or r.link or r.oneway or (r.lv != 0).any(): presos |= set(r._k)
        r._no = [i for i, tt in enumerate(r.t) if i in (0, len(r.t) - 1) or any(abs(tt / r.L - f) < 1.2 / r.L for f in r.fix)]
        if r._d is not None:
            for i in r._no: nos[r._k[i]].append((r._n[i], r._d))
    vec = {}
    for k, L in nos.items():
        if k in presos: continue
        A = np.array([a for a, _ in L]); b = np.array([d for _, d in L]); v = np.linalg.solve(A.T @ A + np.eye(2) * .12, A.T @ b); vec[k] = v * min(1, 2.4 / max(np.hypot(*v), 1e-9))
    for r in roads:
        if all(k in presos for k in r._k): continue
        prop = r._n * (r._d or 0); no = [(r.t[i], vec.get(r._k[i], np.zeros(2)) - prop[i]) for i in r._no]; s = prop.copy()
        for j, tt in enumerate(r.t):       # a correcao do no desvanece em 18 m ao longo da rua
            w = np.array([max(1 - abs(tt - a) / 18, 0) for a, _ in no]); s[j] += (w[:, None] * np.array([v for _, v in no])).sum(0) / max(w.sum(), 1)
        for j in r._no: s[j] = vec.get(r._k[j], np.zeros(2))
        for j in range(len(s)):
            if r._k[j] in presos: s[j] = 0
        passo.append(np.abs(s).max()); r.xz = r.xz + s; r.g = LineString(r.xz)
        t = np.r_[0, np.cumsum(np.hypot(*np.diff(r.xz, axis=0).T))]; at = r.t / r.L; r.fix = {round(float(np.interp(f, at, t / t[-1])), 6) for f in r.fix}; r.t = t; r.L = float(t[-1])
    m.STATS['eixos_deslocados_media_m'] = round(float(np.mean(passo)), 2) if passo else 0
def transicoes(m, roads):
    """Afunila as mudancas de largura entre dois trocos que se seguem, para a berma nao ter um degrau."""
    fim = C.defaultdict(list); out = C.defaultdict(list)
    for r in roads:
        for i in (0, len(r.v) - 1): fim[r.v[i]].append((r, i))
        for i in range(1, len(r.v) - 1): fim[r.v[i]].append((None, 0))
    for L in fim.values():
        if len(L) != 2 or L[0][0] is None or L[1][0] is None or L[0][0] is L[1][0]: continue
        (a, i), (b, j) = sorted(L, key=lambda q: q[0].w); dw = b.w - a.w
        if dw < .25 or a.surf != b.surf or a.deck[i] or b.deck[j]: continue
        n = min(14 * dw, a.L * .8, 20); s = np.linspace(0, n, 6); s_ = s if i == 0 else a.L - s
        c = np.c_[np.interp(s_, a.t, a.xz[:, 0]), np.interp(s_, a.t, a.xz[:, 1])]; t = np.gradient(c, axis=0); t /= np.maximum(np.hypot(*t.T), 1e-6)[:, None]; h = (a.w + dw * (1 - s / n)) / 2; k = np.c_[-t[:, 1], t[:, 0]] * h[:, None]
        q = Polygon(np.r_[c + k, (c - k)[::-1]])
        if q.is_valid: out[a.surf].append(q)
    return out

# ---------------------------------------------------------------- casas em falta
def _ref(r_t, r_g, p):
    """Ponto da rua mais proximo de p, normal que aponta da rua para p e distancia."""
    i = int(r_t.nearest(Point(p))); g = r_g[i]; s = g.project(Point(p)); q = np.array(g.interpolate(s).coords[0]); a, b = (np.array(g.interpolate(k).coords[0]) for k in (max(s - 1.5, 0), min(s + 1.5, g.length)))
    t = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array([-t[1], t[0]]); d = float((np.asarray(p) - q) @ n); n = n if d >= 0 else -n; return i, q, n, float(np.hypot(*(np.asarray(p) - q)))
def casas(m, bld, roads, tiradas=(), sombra=lambda k: Polygon()):
    """Uma casa em cada morada oficial (INE) sem edificio na fonte. O sitio e real; a forma e copiada de uma casa verdadeira da zona, a mesma distancia da rua."""
    P = moradas(m)
    if not len(P): return []
    B = [b[0] for b in bld]; T = STRtree(B); i, d = T.query_nearest(shapely.points(P), return_distance=True, all_matches=False); dono = np.full(len(P), -1); dono[i[0]] = i[1]; dist = np.full(len(P), 1e3); dist[i[0]] = d
    R = [r for r in [*roads, *tiradas] if r.cls not in ('motorway', 'track') and not r.link and not r.deck.any()]; rg = [r.g for r in R]; rt = STRtree(rg); vezes = C.Counter(dono[dist == 0])
    mod = []       # casas-modelo: exatamente uma morada dentro e tamanho de moradia
    for k in np.nonzero(dist == 0)[0]:
        g = B[dono[k]]
        if vezes[dono[k]] != 1 or not 65 < g.area < 260 or g.area / g.minimum_rotated_rectangle.area < .7: continue
        _, q, n, dr = _ref(rt, rg, P[k]); t = np.array([-n[1], n[0]]); c = np.array(g.exterior.coords) - P[k]; mod.append((dr, P[k], np.c_[c @ t, c @ n]))
    mk = cKDTree(np.array([[a[0] * 25, *a[1]] for a in mod])) if mod else None       # 1 m de diferenca de recuo pesa tanto como 25 m de distancia
    falta = [k for k in np.nonzero(dist > 5)[0]]; vis = []; kv = cKDTree(P)
    for k in falta:       # duas portas a menos de 4 m sao a mesma casa
        if all(math.dist(P[k], P[o]) >= 4 for o in vis): vis.append(k)
    livre = shapely.unary_union([ruas.alarga(m, 1.1), m.DECKS.buffer(2), sombra(1.1)] + [r.g.buffer(r.w / 2 + 1.8) for r in tiradas if r.cls in ('primary', 'secondary', 'tertiary')] + [l.buffer(r.w / 2 + 1.8) for r in roads if r.cls in ('primary', 'secondary', 'tertiary') for l in r.gp]); shapely.prepare(livre)
    novas, tn = [], []; conta = C.Counter(); todos = list(B)
    def cabe(g, folga):
        if livre.intersects(g) or not m.AREA.contains(g): return False
        z = g.buffer(folga, join_style=2); return not len(T.query(z, predicate='intersects')) and not any(z.intersects(o) for o in tn if abs(o.bounds[0] - g.bounds[0]) < 60 and abs(o.bounds[1] - g.bounds[1]) < 60)
    foto = {tuple(q['p']): q for q in medidas(m, 'telhados')}; estreita = shapely.unary_union([ruas.alarga(m, .9), ruas.alarga(m, 6).buffer(-5.1), m.DECKS.buffer(2), sombra(.9)]) if foto else None; est_p = Partido(m, estreita) if foto else None
    for k in vis if not foto else sorted(falta, key=lambda k: -foto.get(tuple(P[k]), {'s': 0})['s']):
        fk = foto.get(tuple(P[k]))
        if fk:
            if not _boa(fk): conta['sem_casa_na_fotografia'] += 1; continue
            g = Polygon(fk['r']); a0 = g.area; perto = [B[o] for o in T.query(g, predicate='intersects')] + [o for o in tn if o.intersects(g)]
            if perto: g = g.difference(shapely.unary_union(perto).buffer(.05, join_style=2))
            g = max(_polys(est_p.tira(g).buffer(-.9, join_style=2).buffer(.9, join_style=2)), key=lambda q: q.area, default=None)
            if g is None or g.area < 24 or g.area < .4 * a0: conta['mesmo_edificio_ou_rua'] += 1; continue
            g = Polygon(g.simplify(.25).exterior); tn.append(g); novas.append([g, {'medida': True, 'telha': fk['c']}]); conta['medida_na_fotografia'] += 1; continue
        p = P[k]; _, q, n, dr = _ref(rt, rg, p); t = np.array([-n[1], n[0]]); rr = random.Random(zlib.crc32(b'%d %d' % tuple((p * 10).astype(int))))
        viz = [(P[o] - p) for o in kv.query_ball_point(p, 32) if o != k and math.dist(P[o], p) >= 4]; lado = [min([abs(v @ t) for v in viz if (v @ t) * s > 1.5 and abs(v @ n) < 9], default=30) / 2 for s in (-1, 1)]
        mundo = lambda c: shapely.make_valid(Polygon(p + np.outer(c[:, 0], t) + np.outer(c[:, 1], n))); g = None
        if min(lado) < 4.6 and lado[0] + lado[1] < 13:       # portas a menos de 9 m: casas encostadas
            for f in (1., .85, .7):
                z = Polygon(p + np.array([a * t + b * n for a, b in ((-lado[0] * f + .02, -4.6 * f), (lado[1] * f - .02, -4.6 * f), (lado[1] * f - .02, 5.6 * f), (-lado[0] * f + .02, 5.6 * f))]))
                if z.area > 30 and cabe(z, 0): g = z; conta['em_banda'] += 1; break
        if g is None and mk:
            _, js = mk.query([dr * 25, *p], k=min(26, len(mod))); js = list(js[:14]); rr.shuffle(js)
            for esc in (1., .82, .66):
                for j in js:
                    for s in (1, -1):
                        c = mod[j][2] * [s, 1] * esc
                        if c[:, 0].min() < -lado[0] + .25 or c[:, 0].max() > lado[1] - .25: continue
                        z = mundo(c)
                        if z.geom_type == 'Polygon' and z.area > 42 and cabe(z, .8): g = z; break
                    if g is not None: break
                if g is not None: conta['copiada'] += 1; break
        if g is None:       # canto apertado: casa pequena, encostada ao que houver, afastando-se da rua o necessario
            for a, b in ((8, 8), (7, 7), (6, 6.5)):
                for rec in (0, 1.5, 3):
                    z = Polygon([p + x * t + (y + rec) * n for x, y in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))])
                    if cabe(z, .1): g = z; break
                if g is not None: conta['pequena'] += 1; break
        if g is None: conta['sem_espaco'] += 1; continue
        tn.append(g); novas.append([Polygon(g.exterior), {'estimada': True}]); anx = rr.random()
        if anx < .42:       # anexo ou garagem no fundo do terreno (metade das casas da fonte tem um)
            c = np.array(g.exterior.coords) - p; f = (c @ n).max() + rr.uniform(3, 8); a, b = rr.uniform(3.2, 6.5), rr.uniform(3.2, 5.2); x = rr.uniform(-.6, .6) * max(min(lado) - a / 2, 0)
            z = Polygon([p + u * t + v * n for u, v in ((x - a / 2, f), (x + a / 2, f), (x + a / 2, f + b), (x - a / 2, f + b))])
            if cabe(z, .6) and not len(kv.query_ball_point(z.centroid.coords[0], 7)): tn.append(z); novas.append([z, {'estimada': True, 'anexo': True}]); conta['anexos'] += 1
            elif tiradas and np.abs(p).max() > m.HALF - 8: novas.append(m.locais.centro.vazio([z, {'estimada': True, 'anexo': True}]))       # na borda, onde as ruas foram encurtadas, a casa copiada mudou e o anexo deixou de caber: guarda-lhe o lugar na lista
    for q in medidas(m, 'anexos') or []:
        g = Polygon(q['r'])
        if g.is_valid and m.AREA.contains(g) and not est_p.perto(g).intersects(g) and not len(T.query(g.buffer(-.3), predicate='intersects')) and not any(o.intersects(g) for o in tn): tn.append(g); novas.append([g, {'medida': True, 'telha': q['c'], **({'anexo': True} if g.area < 58 else {})}]); conta['anexos_medidos'] += 1
    m.STATS['moradas_oficiais'] = len(P); m.STATS['casas_estimadas_em_moradas_reais'] = dict(conta); return novas

# ---------------------------------------------------------------- terrenos (muros)
def terrenos(m, bld, roads, reserva):
    """Terreno provavel de cada moradia: metade do caminho ate ao vizinho, da rua ate alguns metros atras da casa."""
    cand = [i for i, b in enumerate(bld) if 58 < b[0].area < 500 and not b[1].get('anexo')]; P = moradas(m); cg = [bld[i][0] for i in cand]; com = np.zeros(len(cand), bool)
    if len(P): j = STRtree(cg).query_nearest(shapely.points(P), max_distance=5, all_matches=False)[1]; com[j] = True
    ct = STRtree([g for g, k in zip(cg, com) if k]) if com.any() else None       # sem morada e perto de uma casa com morada: e anexo, fica no terreno dela
    casa = [i for i, g, k in zip(cand, cg, com) if k or ct is None or g.area > 80 and not len(ct.query(g, predicate='dwithin', distance=14))]; R = [r for r in roads if r.cls != 'motorway' and not r.link]; rg = [r.g for r in R]; rt = STRtree(rg); G = [bld[i][0] for i in casa]
    pts = [np.array(g.segmentize(3).exterior.coords)[:-1] for g in G]; dono = np.repeat(np.arange(len(G)), [len(q) for q in pts]); pts = np.concatenate(pts) + np.random.default_rng(5).uniform(-.01, .01, (len(dono), 2))
    cel = shapely.get_parts(shapely.voronoi_polygons(shapely.multipoints(pts), extend_to=m.BIG)); pt = shapely.points(pts); ij = STRtree(cel).query(pt, predicate='within'); grupo = C.defaultdict(list)
    for a, b in ij.T: grupo[dono[a]].append(cel[b])
    out = {}; reserva = Partido(m, reserva)
    for k, g in enumerate(G):
        c = np.array(g.centroid.coords[0]); i, q, n, d = _ref(rt, rg, c); t = np.array([-n[1], n[0]]); rr = random.Random(casa[k] * 7 + 5)
        if d > 42: continue
        v = np.array(g.exterior.coords) - q; x0, x1 = (v @ t).min(), (v @ t).max(); y1 = (v @ n).max(); e, f, a = rr.uniform(4, 11), rr.uniform(4, 11), rr.uniform(7, 16)
        z = Polygon([q + u * t + w * n for u, w in ((x0 - e, R[i].w / 2 - 1), (x1 + f, R[i].w / 2 - 1), (x1 + f, y1 + a), (x0 - e, y1 + a))])
        z = reserva.tira(z.intersection(shapely.union_all(grupo[k]).buffer(.01))); ps = [w for w in _polys(z) if w.intersects(g)]
        if ps: out[casa[k]] = max(ps, key=lambda w: w.area)
    return out
