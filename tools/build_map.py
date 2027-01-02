#!/usr/bin/env python3
"""Construtor automatico de mapas: Overture/OSM + modelo de elevacao -> blocos binarios para o jogo.
Uso: build_map.py mapas/vila_maior.json   (ver docs/ADICIONAR_LOCALIDADE.md)
Coordenadas locais: X=este, Y=altitude, Z=sul, metros, origem no centro do mapa (EPSG:3763)."""
import json, math, os, sys, struct, gzip, collections as C, time, random
import numpy as np, shapely, rasterio
from shapely import STRtree
from shapely.geometry import LineString, MultiPoint, Polygon, Point, box
from shapely.ops import unary_union, substring, polygonize
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from pyproj import Transformer
from PIL import Image, ImageDraw
import mapbox_earcut as earcut
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import faixas, ruas, fidelidade, ordem, passeios, locais, natureza, equipamentos, agua, ilhas, jardins, vistas, autoestradas, cortes, guardas, entradas, assenta, muros, alinha, paragens; M_ = sys.modules[__name__]

T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
CFG = json.load(open(sys.argv[1], encoding='utf-8')); BASE = os.path.dirname(os.path.abspath(sys.argv[1]))
P = lambda p: os.path.join(BASE, p)
SRC, OUT = P(CFG['dados']), P(CFG['saida']); os.makedirs(OUT + '/blocos', exist_ok=True)
SIZE = CFG['tamanho_m']; HALF = SIZE // 2; G = 2; CH = 256; faixas.prepara(M_, CFG)       # X0, Z0, LX, LZ: canto e lados do retangulo que junta o mapa e as faixas; NX, NZ: pontos da grelha do terreno
RNG = np.random.default_rng(CFG.get('semente', 7)); random.seed(7)
FWD = Transformer.from_crs(4326, 3763, always_xy=True); INV = Transformer.from_crs(3763, 4326, always_xy=True)
E0, N0 = FWD.transform(*CFG['centro_lonlat'])
BIG = AREA.buffer(300)
STATS = C.OrderedDict()

def load(t):
    p = f'{SRC}/{t}.geojson'
    if not os.path.exists(p): return []
    fs = [f for f in json.load(open(p, encoding='utf-8'))['features'] if f['geometry']]
    g = shapely.from_geojson([json.dumps(f['geometry']) for f in fs])
    def tr(c):
        e, n = FWD.transform(c[:, 0], c[:, 1]); return np.c_[e - E0, N0 - n]
    g = shapely.make_valid(shapely.transform(shapely.force_2d(g), tr))
    k = shapely.intersects(g, BIG)
    return [(a, f['properties']) for a, f, b in zip(g, fs, k) if b]
def name(p): return ((p.get('names') or {}).get('primary') or '')
def polys(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [q for h in getattr(g, 'geoms', []) for q in polys(h)]
def lines(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [g]
    if g.geom_type == 'LinearRing': return [LineString(g)]
    return [q for h in getattr(g, 'geoms', []) for q in lines(h)]
def raster(geoms, res, dtype=np.uint8):
    from rasterio.features import rasterize
    n = LZ // res, LX // res; tr = rasterio.transform.from_origin(X0, Z0, res, -res)
    geoms = [(g, v) for g, v in geoms if not g.is_empty]
    return rasterize(geoms, n, transform=tr, dtype=dtype) if geoms else np.zeros(n, dtype)

def na_grelha(g):
    """Pontos da grelha do terreno (NZ x NX) dentro de g. So testa os que ficam perto, porque em mapas grandes sao milhoes."""
    from rasterio.features import rasterize
    q = rasterize([(g, 1)], (NZ, NX), transform=rasterio.transform.from_origin(X0 - G / 2, Z0 - G / 2, G, -G), dtype=np.uint8, all_touched=True) if not g.is_empty else np.zeros((NZ, NX), np.uint8)
    i = np.nonzero(q); o = np.zeros((NZ, NX), bool); shapely.prepare(g); o[i] = shapely.contains_xy(g, i[1] * G + X0, i[0] * G + Z0); return o

# ---------------------------------------------------------------- relevo base
log('relevo'); step = 16
X, Z = np.meshgrid(*((np.arange(L_ // step + 1 + 40) - 20) * step + o_ for L_, o_ in ((LX, X0), (LZ, Z0)))); lon, lat = INV.transform(X + E0, N0 - Z)
def sample_dem(lon, lat):
    # ficheiros com o mesmo sistema e resolucao sao unidos antes de interpolar: sem isto a juncao entre dois quadrados fica com um vinco
    from rasterio.merge import merge
    h = np.full(lon.shape, np.nan); grupos = {}
    for f in CFG['relevo']:
        with rasterio.open(P(f)) as r: grupos.setdefault((str(r.crs), round(r.res[0], 9), round(r.res[1], 9)), []).append(P(f))
    for (crs, rx, ry), fs in grupos.items():
        a, b = (lon, lat) if crs == 'EPSG:4326' else Transformer.from_crs(4326, crs, always_xy=True).transform(lon, lat)
        # a grelha unida comeca sempre no canto do quadrado e cresce em pontos inteiros: com faixas coladas, uma fraccao de ponto de desvio mudava as alturas do mapa todo
        q = (np.abs(X) <= HALF + 20 * step) & (np.abs(Z) <= HALF + 20 * step) if a.shape == X.shape else np.ones(a.shape, bool); o_, n_ = a[q].min() - 4 * rx, b[q].max() + 4 * ry; o_ -= rx * max(0, math.ceil((o_ + 4 * rx - a.min()) / rx)); n_ += ry * max(0, math.ceil((b.max() + 4 * ry - n_) / ry))
        d, tr = merge(fs, bounds=(o_, b.min() - 4 * ry, a.max() + 4 * rx, n_), nodata=np.nan, dtype='float32'); c, l = ~tr * (a, b)
        v = ndimage.map_coordinates(d[0], [l - .5, c - .5], order=1, mode='constant', cval=np.nan); k = np.isnan(h); h[k] = v[k]
    bad = ~(h > 1) if CFG.get('sem_mar', True) else np.isnan(h)
    if bad.any(): h = h[tuple(ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True))]
    return h
H16 = sample_dem(lon, lat)
land, luse, lcov = load('land'), load('land_use'), load('land_cover')
forest = unary_union([g for g, p in land if p.get('subtype') == 'forest' and g.area > 0] ); LCF = unary_union([g for g, p in lcov if p.get('subtype') == 'forest'])   # coberto grosseiro (10 m+): so indica arvoredo disperso
if forest.area < .02 * SIZE * SIZE: forest = LCF     # localidade sem florestas mapeadas no OSM
if locais.ativo(M_): forest = locais.centro.bairros.porto_carvoeiro.mata(M_, forest, LCF)
if CFG.get('relevo_inclui_copas', True):   # GLO-30 e um modelo de SUPERFICIE: retira parte da altura das copas
    fm = shapely.contains_xy(forest, X, Z).astype(float); H16 -= ndimage.gaussian_filter(fm, 28 / step) * CFG.get('correcao_copas_m', 5)
H16 = ndimage.gaussian_filter(H16, CFG.get('suavizar_m', 24) / step)
H = ndimage.map_coordinates(H16, np.meshgrid(np.arange(NZ) * G / step + 20, np.arange(NX) * G / step + 20, indexing='ij'), order=3).astype(np.float64)
def bil(A, x, z):
    u = np.clip((np.asarray(x) - X0) / G, 0, NX - 1.001); v = np.clip((np.asarray(z) - Z0) / G, 0, NZ - 1.001)
    i, j = v.astype(int), u.astype(int); fu, fv = u - j, v - i
    # mesma diagonal da malha do terreno: (0,1)-(1,0)
    a, b, c, d = A[i, j], A[i, j + 1], A[i + 1, j], A[i + 1, j + 1]
    return np.where(fu + fv <= 1, a + (b - a) * fu + (c - a) * fv, d + (c - d) * (1 - fu) + (b - d) * (1 - fv))

agua.procura(M_)

# ---------------------------------------------------------------- estradas
W = dict(motorway=10.8, trunk=9, primary=7.0, secondary=6.6, tertiary=6.0, residential=5.2, unclassified=4.8, living_street=4.8,
         pedestrian=4.5, service=3.8, unknown=4.0, track=2.8)
SPEED = dict(motorway=120, primary=50, secondary=50, tertiary=50, residential=50)
def in_rules(rules, t, key):
    for r in rules or []:
        b = r.get('between') or [0, 1]
        if b[0] - 1e-9 <= t <= b[1] + 1e-9: yield r[key] if key in r else None
class Road: pass
roads = []
for g, p in load('segment'):
    if p['subtype'] != 'road' or p['class'] not in W: continue
    for line in lines(g):
        L = line.length
        if L < 1: continue
        r = Road(); r.cls = p['class']; r.name = name(p); r.id = p['id']; r.p = p
        r.link = any('is_link' in (f.get('values') or []) for f in p.get('road_flags') or [])
        r.w = 6.2 if (r.link and r.cls == 'motorway') else 5.5 if r.link else W[r.cls]
        for wr in p.get('width_rules') or []: r.w = float(np.clip(wr['value'], 2.5, 14))
        s = C.Counter(x['value'] for x in p.get('road_surface') or []).most_common(1); s = s[0][0] if s else None
        r.surf = 3 if r.cls == 'track' and s not in ('paved',) or s in ('unpaved', 'gravel', 'dirt') else 2 if s in ('paving_stones',) or 'sett' in str(s) or 'cobble' in str(s) else 1
        acc = p.get('access_restrictions') or []
        r.oneway = any(a.get('access_type') == 'denied' and (a.get('when') or {}).get('heading') == 'backward' for a in acc)
        sp = [x for x in p.get('speed_limits') or [] if x.get('max_speed')]
        r.speed = sp[0]['max_speed']['value'] if sp else SPEED.get(r.cls, 30); r.limite = int(r.speed) if sp else 0      # limite: so o que vem do OSM
        cs = np.array(line.coords); d = np.r_[0, np.cumsum(np.hypot(*np.diff(cs, axis=0).T))]
        extra = np.linspace(0, L, max(2, int(L / 5) + 1))
        extra = extra[np.min(np.abs(extra[:, None] - d[None]), axis=1) > 1.5] if len(extra) else extra
        t = np.unique(np.r_[d, extra]); keep = np.r_[True, np.diff(t) > .05]; t = t[keep]
        r.t = t; r.xz = np.c_[np.interp(t, d, cs[:, 0]), np.interp(t, d, cs[:, 1])]
        # suaviza vertices interiores que nao sao ligacoes (curvas menos poligonais)
        r.L = t[-1]; r.fix = {round(c['at'], 6) for c in p['connectors']}
        fixed = np.array([any(abs(a - q / r.L) < 1.2 / r.L for a in r.fix) for q in t]); fixed[[0, -1]] = True
        for _ in range(3):
            q = r.xz.copy(); q[1:-1] = r.xz[1:-1] * .5 + (r.xz[:-2] + r.xz[2:]) * .25; r.xz = np.where(fixed[:, None], r.xz, q)
        tt = t / r.L
        r.br = np.array([any(set(v or []) & {'is_bridge'} for v in in_rules(p.get('road_flags'), q, 'values')) for q in tt])
        r.tn = np.array([any(set(v or []) & {'is_tunnel'} for v in in_rules(p.get('road_flags'), q, 'values')) for q in tt])
        lv = np.array([next((v for v in in_rules(p.get('level_rules'), q, 'value')), 0) or 0 for q in tt])
        r.lv = np.where(lv != 0, lv, r.br.astype(int) - r.tn.astype(int))
        r.g = LineString(r.xz); roads.append(r)
if CFG.get('larguras_estimadas', True): fidelidade.larguras(M_, roads); fidelidade.eixos(M_, roads); _sit = locais.limpo().buffer(5) if locais.ativo(M_) else Polygon(); alinha.larguras(M_, roads, _sit)
if locais.ativo(M_): locais.estradas(M_, roads)
autoestradas.eixos(M_, roads)
log(len(roads), 'trocos'); 
key = {}; off = 0; allp = []
for r in roads:
    r.v = np.empty(len(r.xz), int)
    for i, c in enumerate(r.xz):
        k = (round(c[0], 1), round(c[1], 1))
        if k not in key: key[k] = len(key); allp.append(c)
        r.v[i] = key[k]
allp = np.array(allp); nv = len(allp); g0 = bil(H, allp[:, 0], allp[:, 1])
deg = C.Counter()
for r in roads:
    for i in range(len(r.v)): deg[r.v[i]] += (i > 0) + (i < len(r.v) - 1)
RIGIDEZ = {'motorway': 320, 'primary': 180, 'secondary': 180, 'tertiary': 150, '': 56}      # quanto cada tipo de rua resiste a mudar de inclinacao
rows, cols, vals, rhs = [], [], [], []; ne = 0
def eq(ix, co, b, w):
    global ne
    for i, c in zip(ix, co): rows.append(ne); cols.append(i); vals.append(c * w)
    rhs.append(b * w); ne += 1
wg = np.full(nv, .10)
for r in roads:
    wt = {'motorway': .035, 'primary': .08, 'secondary': .08, 'tertiary': .1}.get(r.cls, .14)
    wg[r.v] = np.minimum(wg[r.v], wt); wg[r.v[r.lv != 0]] = .001
for i in range(nv): eq([i], [1], g0[i], wg[i])
for r in roads:
    ls = RIGIDEZ.get(r.cls, RIGIDEZ['']); d = np.diff(r.t)
    for i in range(1, len(r.v) - 1):
        a, b = max(d[i - 1], .5), max(d[i], .5)
        eq([r.v[i - 1], r.v[i], r.v[i + 1]], [1 / a, -(1 / a + 1 / b), 1 / b], 0, ls)
    for i in range(len(r.v) - 1): eq([r.v[i], r.v[i + 1]], [1, -1], 0, .25 / max(d[i], .5) ** .5)
# continuidade nos cruzamentos: a rua que segue em frente mantem a inclinacao de um troco para o outro (sem isto cada troco acabava num degrau)
_pt = C.defaultdict(list)
for r in roads:
    if len(r.v) < 2: continue
    for i, j in ((0, 1), (len(r.v) - 1, len(r.v) - 2)):
        u_ = r.xz[j] - r.xz[i]; l_ = max(float(np.hypot(*u_)), .5); _pt[r.v[i]].append((r, r.v[j], u_ / l_, l_))
for v_, L_ in _pt.items():
    ps = sorted(((float(a[2] @ b[2]), i, j) for i, a in enumerate(L_) for j, b in enumerate(L_) if i < j and a[1] != b[1]), key=lambda t: t[0] - .5 * (L_[t[1]][0].cls == L_[t[2]][0].cls)); us = set()
    for c_, i, j in ps:
        if c_ > -.8 or i in us or j in us: continue
        us |= {i, j}; A, B = L_[i], L_[j]; ls = min(RIGIDEZ.get(q_[0].cls, RIGIDEZ['']) for q_ in (A, B))
        eq([A[1], v_, B[1]], [1 / A[3], -(1 / A[3] + 1 / B[3]), 1 / B[3]], 0, ls)
# entradas e saidas: enquanto a rampa vai encostada a via principal, as duas ficam a mesma altura (senao o asfalto comum tinha um degrau)
_em = C.defaultdict(list)
for r in roads:
    for i in range(len(r.v)): _em[r.v[i]].append((r, i))
def _segue(r, i, falta):
    """Vertices a menos de 'falta' metros do vertice i, continuando pelas ruas da mesma classe que lhe estao ligadas: [(rua, indice, distancia)]."""
    out = {}; fila = [(r, i, 0.)]
    while fila:
        a, k, d0 = fila.pop()
        for j in range(len(a.v)):
            d = d0 + abs(a.t[j] - a.t[k])
            if d > falta or out.get((id(a), j), (0, 0, 1e9))[2] <= d: continue
            out[id(a), j] = (a, j, d)
            if j in (0, len(a.v) - 1): fila += [(b, m_, d) for b, m_ in _em[a.v[j]] if b is not a and b.cls == a.cls and out.get((id(b), m_), (0, 0, 1e9))[2] > d]
    return list(out.values())
for r in roads:
    if r.cls != 'motorway' or not r.link: continue
    for i in (0, len(r.v) - 1):
        viz = {id(a): a for a, _, _ in _segue(r, i, 160) if a is not r}
        for k in range(len(r.v)):
            if abs(r.t[k] - r.t[i]) > 160 or k == i: continue
            for a in viz.values():
                if r.v[k] in a.v or a.g.distance(Point(r.xz[k])) > (a.w + r.w) / 2 + 1.2: continue
                u_ = a.g.project(Point(r.xz[k])); j = int(np.clip(np.searchsorted(a.t, u_) - 1, 0, len(a.v) - 2)); f_ = float(np.clip((u_ - a.t[j]) / max(a.t[j + 1] - a.t[j], .1), 0, 1))
                if 0 < u_ < a.L and a.lv[j] == r.lv[k]: eq([r.v[k], a.v[j], a.v[j + 1]], [1, f_ - 1, -f_], 0, 2.5)
for r in roads:       # rotundas da variante: o anel e as entradas ficam quase de nivel, em vez de seguirem a encosta
    if getattr(r, 'nivel', False):
        for k in range(len(r.v) - 1): eq([r.v[k], r.v[k + 1]], [1, -1], 0, 9 / max(r.t[k + 1] - r.t[k], .5))
for r in roads:       # rua que sai encostada a outra: fica a altura dela ate se separarem
    if getattr(r, 'cola', None):
        a, u0_, u1_ = r.cola
        for k in np.nonzero((r.t > u0_) & (r.t < u1_))[0]: u_ = a.g.project(Point(r.xz[k])); j = int(np.clip(np.searchsorted(a.t, u_) - 1, 0, len(a.v) - 2)); f_ = float(np.clip((u_ - a.t[j]) / max(a.t[j + 1] - a.t[j], .1), 0, 1)); eq([r.v[k], a.v[j], a.v[j + 1]], [1, f_ - 1, -f_], 0, 2.5)
tree = STRtree([r.g for r in roads]); q = tree.query([r.g for r in roads], predicate='intersects'); nx = 0; _cruz = []
for a, b in q.T:
    if a >= b: continue
    A, B = roads[a], roads[b]; I = A.g.intersection(B.g)
    for pt in ([I] if I.geom_type == 'Point' else [x for x in getattr(I, 'geoms', []) if x.geom_type == 'Point']):
        ia = int(np.argmin(np.hypot(*(A.xz - [pt.x, pt.y]).T))); ib = int(np.argmin(np.hypot(*(B.xz - [pt.x, pt.y]).T)))
        if A.v[ia] == B.v[ib]: continue
        la, lb = A.lv[ia], B.lv[ib]
        if la == lb: eq([A.v[ia], B.v[ib]], [1, -1], 0, 3); continue
        U, iu, D, idn = (A, ia, B, ib) if la > lb else (B, ib, A, ia)
        gap = 6.2 if 'motorway' in (A.cls, B.cls) else 5.2
        if D.cls in ('track', 'service'): gap = 4.4
        nx += 1; _cruz.append((U.v[iu], D.v[idn]))
        if getattr(U, 'alto', False): continue       # viaduto alto: passa muito acima do vale, a altura vem das encostas
        eq([U.v[iu], D.v[idn]], [1, -1], gap, 2.0)
        k_ = lambda r, i: (r.xz[min(i + 1, len(r.v) - 1)] - r.xz[max(i - 1, 0)]); a_, b_ = k_(U, iu), k_(D, idn); c_ = abs(float(a_ @ b_)) / (np.hypot(*a_) * np.hypot(*b_) + 1e-9); s_ = max(math.sqrt(max(1 - c_ * c_, 0)), .4)       # num cruzamento obliquo o vao e mais comprido
        for a_, j, _ in _segue(U, iu, max(9, (D.w / 2 + 9) / s_ + U.w / 2 * c_ / s_)): a_.br[j] = True
A_ = sparse.csr_matrix((vals, (rows, cols)), (ne, nv)); hv = spsolve((A_.T @ A_).tocsc(), A_.T @ np.array(rhs)); autoestradas.perfil(M_, roads, hv, _cruz)
if locais.ativo(M_): locais.centro.bairros.ribeirinha.perfil(M_, roads, hv)
for r in roads:
    r.h = hv[r.v]
    # tabuleiro real so onde ha sinalizacao de ponte
    r.deck = r.br.copy()
log('perfis resolvidos; desnivelados:', nx, 'erro medio face ao DEM %.2f m' % np.abs(hv - g0).mean())
if cortes.ativo(M_):       # so depois das alturas: as ruas que ficam nao sobem nem descem por causa das que saem
    cortes.aplica(M_, roads); deg = C.Counter()
    for r in roads:
        for i in range(len(r.v)): deg[r.v[i]] += (i > 0) + (i < len(r.v) - 1)
STATS['estradas_km'] = round(sum(r.g.intersection(AREA).length for r in roads) / 1000, 1)

# pontos densos p/ modelar o terreno
# nos cruzamentos manda a rua principal: a sua faixa mantem a inclinacao e e a rua secundaria que se ajusta (antes ficava um patamar a meio da ladeira)
_cl = C.Counter()
for r in roads: _cl[(r.cls, r.name or r.id)] += r.L
_or = {'motorway': 6, 'primary': 5, 'secondary': 4, 'tertiary': 3, 'unclassified': 2, 'residential': 2}
def _ordem(r): return (0 if r.surf == 3 else _or.get(r.cls, 1)) - .5 * r.link + min(_cl[(r.cls, r.name or r.id)], 9000) / 1e4
# plano inclinado comum a todas as ruas de cada cruzamento: assim a ladeira atravessa-o sem patamar
_br = C.defaultdict(list); _gn = {}
for r in roads:
    r.nos = [i for i in range(len(r.v)) if deg[r.v[i]] >= 3]
    for i in r.nos:
        for j in (i - 2 if i > 1 else i - 1, i + 2 if i + 2 < len(r.v) else i + 1):
            if 0 <= j < len(r.v): u_ = r.xz[j] - r.xz[i]; l_ = float(np.hypot(*u_)); l_ > .5 and _br[r.v[i]].append((*(u_ / l_), (r.h[j] - r.h[i]) / l_, max(_ordem(r), .3)))
for v_, L_ in _br.items(): q_ = np.array(L_); w_ = np.sqrt(q_[:, 3:]); _gn[v_] = np.linalg.solve((q_[:, :2] * w_).T @ (q_[:, :2] * w_) + np.eye(2) * .03, (q_[:, :2] * w_).T @ (q_[:, 2:3] * w_))[:, 0]
pts, hs, hw, hp, hg = [], [], [], [], []
for r in roads:
    s = np.arange(0, r.L + .5, 1.0); d = np.interp(s, r.t, r.deck.astype(float)) < .5
    s = s[d]; pts.append(np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]); hs.append(np.interp(s, r.t, r.h)); hw.append(np.full(len(s), r.w / 2)); hp.append(np.full(len(s), _ordem(r)))
    T_ = np.c_[np.gradient(r.xz[:, 0], r.t), np.gradient(r.xz[:, 1], r.t)] if len(r.t) > 1 else np.zeros((len(r.t), 2)); T_ /= np.maximum(np.hypot(*T_.T), 1e-6)[:, None]; m_ = np.gradient(r.h, r.t) if len(r.t) > 1 else np.zeros(len(r.t))
    T_ = np.c_[np.interp(s, r.t, T_[:, 0]), np.interp(s, r.t, T_[:, 1])]; g_ = T_ * np.interp(s, r.t, m_)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]; cx = np.zeros(len(s)); cw = np.zeros(len(s))
    for i in r.nos: f_ = np.clip(1 - np.abs(s - r.t[i]) / 16, 0, 1); f_ = f_ * f_ * (3 - 2 * f_); cx += f_ * np.clip(N_ @ _gn[r.v[i]], -.10, .10) if r.v[i] in _gn else 0; cw += f_
    hg.append(g_ + N_ * (cx / np.maximum(cw, 1))[:, None])
pts, hs, hw, hp, hg = map(np.concatenate, (pts, hs, hw, hp, hg)); kd = cKDTree(pts)
X, Z = np.meshgrid(np.arange(NX) * G + X0, np.arange(NZ) * G + Z0)
occ = np.zeros((NZ, NX), bool); ij = np.clip(((pts - (X0, Z0)) / G).round().astype(int), -1, (NX, NZ)); ok = ((ij >= 0) & (ij < (NX, NZ))).all(1); occ[ij[ok, 1], ij[ok, 0]] = True
near = ndimage.distance_transform_edt(~occ) * G < 32; qi = np.nonzero(near)
for _q in np.array_split(np.stack(qi, 1), max(1, len(qi[0]) // 400000)):       # por partes, para caber na memoria
    qi = (_q[:, 0], _q[:, 1])
    d, k = kd.query(np.c_[X[qi], Z[qi]], k=28, distance_upper_bound=34, workers=-1)
    bad = ~np.isfinite(d); k[bad] = 0; e = np.maximum(d - hw[k], 0); e[bad] = 1e3
    w = np.exp(-e / 1.2) / (d * d + 1.0) + 1e-12 / (1 + e)
    pk = hp[k]; pk[bad] = -1; pm = np.where(e <= .4, pk, -1).max(1); w *= np.where(pk < pm[:, None] - 1e-6, .015, 1); w[bad] = 0
    dx = np.c_[X[qi], Z[qi]][:, None, :] - pts[k]; hk = hs[k] + (dx * hg[k]).sum(2) * np.exp(-np.maximum(e - 5, 0) / 3)
    th = (w * hk).sum(1) / np.maximum(w.sum(1), 1e-30); em = e.min(1); g = H[qi]
    reach = np.clip(np.abs(th - g) * 1.7, 3.0, 26); u = np.clip((em - .9) / reach, 0, 1); bl = 1 - u * u * (3 - 2 * u)
    H[qi] = g * (1 - bl) + (th - .06 * np.clip(em, 0, 1)) * bl
log('terreno modelado as estradas')

# ---------------------------------------------------------------- superficies de estrada
def ground_parts(r):
    out, i = [], 0; n = len(r.t)
    while i < n:
        if r.deck[i]: i += 1; continue
        j = i
        while j + 1 < n and not r.deck[j + 1]: j += 1
        a, b = max(i - 1, 0), min(j + 1, n - 1)
        if b > a: out.append(LineString(r.xz[a:b + 1]))
        i = j + 1
    return out
for r in roads: r.gp = ground_parts(r)
if locais.ativo(M_): jardins.estradas(M_, roads)
TRANS = fidelidade.transicoes(M_, roads); CORTA = {id(roads[i]): g for i, g in alinha.cortes(M_, roads).items()}
def corta(r, g): return g.difference(CORTA[id(r)]) if id(r) in CORTA else g
def surf_union(s, grow=0): return unary_union([corta(r, autoestradas.piso(M_, r, l, grow)) for r in roads if r.surf == s for l in r.gp] + TRANS[s])
RU = {}; RU[1] = surf_union(1); autoestradas.oposta(M_, roads)
_cheio = RU[1].buffer(2.2, quad_segs=4).buffer(-2.2, quad_segs=4)          # raios nas esquinas
# o arredondamento tapava os separadores entre as duas faixas de uma avenida e fazia dela uma placa de asfalto de 20 m: fica de fora o que e comprido
_ae = unary_union([l.buffer(r.w / 2 + 4) for r in roads if r.cls == 'motorway' for l in r.gp]); SEPAR = [q for q in polys(_cheio.difference(RU[1])) if q.area > 22 and not q.intersects(_ae)]
SEPAR = unary_union(SEPAR); RU[1] = _cheio.difference(SEPAR).difference(autoestradas.meio(M_, roads).difference(RU[1])); STATS['separadores_m2'] = round(SEPAR.area)
RU[2] = surf_union(2).difference(RU[1]); RU[3] = surf_union(3).difference(unary_union([RU[1], RU[2]]))
if ilhas.ativo(M_): ilhas.pavimento(M_, roads); RU[2] = RU[2].difference(RU[1]); RU[3] = RU[3].difference(unary_union([RU[1], RU[2]]))
_ru0 = unary_union(list(RU.values())); REB = Polygon()
if locais.ativo(M_): locais.pavimento(M_); entradas.abre(M_)
if os.environ.get('SO_ENTRADAS'): import pickle; pickle.dump((_ru0, dict(RU), REB, [(r.name, r.cls, r.w, r.g) for r in roads]), open(os.environ['SO_ENTRADAS'], 'wb')); sys.exit()
RALL = unary_union(list(RU.values())); shapely.prepare(RALL)
def abas(r):
    """Quanto o tabuleiro passa do alcatrao: nas autoestradas o lancil com a guarda e a grade, nas ruas o passeio."""
    return getattr(r, 'passeio', None) or (1.3 if r.cls == 'motorway' else 1.55 if r.surf == 1 and r.w >= 5 else .45)
DECKS = unary_union([LineString(r.xz[max(i - 1, 0):i + 2]).buffer(float(max(q.max() for q in autoestradas.lados(r, r.t[max(i - 1, 0):i + 2]))) + abas(r) + .05) for r in roads for i in np.nonzero(r.deck)[0] if len(r.xz) > 1])

# ---------------------------------------------------------------- pavimento liso
# Nos cruzamentos em ladeira e nas mudancas de inclinacao ficavam degraus de alguns centimetros, que a velocidade faziam o carro saltar.
# Media ponderada so com pontos do proprio pavimento (nao arrasta taludes); junto aos tabuleiros das pontes o relevo nao muda.
_m = na_grelha(RALL.buffer(1.2, quad_segs=3)); _dk = np.full((NZ, NX), 1e3)
if not DECKS.is_empty: _dk = ndimage.distance_transform_edt(~na_grelha(DECKS.buffer(1))) * G
_p = np.clip((_dk - 4) / 14, 0, 1); _p = _p * _p * (3 - 2 * _p); _a = H.copy(); _mf = _m.astype(float); _sg = CFG.get('alisar_pavimento_m', 2) / G
for _ in range(3): _b = ndimage.gaussian_filter(np.where(_m, _a, 0), _sg) / np.maximum(ndimage.gaussian_filter(_mf, _sg), 1e-6); _a = np.where(_m, _a + (_b - _a) * _p, _a)
_e = _a - H; _a = H + _e * ndimage.gaussian_filter(1 / (1 + (_e / .3) ** 4), 1.5)      # onde duas estradas correm lado a lado a alturas diferentes, nao mistura
_d, _ix = ndimage.distance_transform_edt(~_m, return_indices=True); _dh = (_a - H)[tuple(_ix)]; _u = np.clip(1 - _d * G / 12, 0, 1); H += _dh * _u * _u * (3 - 2 * _u)
_cor = []
detalhado = lambda x, z: 'detalhe_zona' not in CFG or math.hypot(x - CFG['detalhe_zona'][0], z - CFG['detalhe_zona'][1]) < CFG['detalhe_zona'][2]      # fora da zona [x, z, raio]: so o essencial
for r in roads:       # viaduto que passava por dentro da encosta: a terra desce para baixo do tabuleiro
    s = np.arange(0, r.L, 2.0); s = s[np.interp(s, r.t, r.deck.astype(float)) > .5]
    if not len(s): continue
    p_ = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; y_ = np.interp(s, r.t, r.h); k_ = y_ - bil(H, *p_.T) < 1.2
    if k_.any(): _cor.append(np.c_[p_[k_], y_[k_], np.full(k_.sum(), r.w / 2)])
if _cor:
    _cor = np.concatenate(_cor); _z = np.nonzero(na_grelha(shapely.union_all(shapely.buffer(shapely.points(_cor[:, :2]), 30))) & ~_m); d_, k_ = cKDTree(_cor[:, :2]).query(np.c_[_z[1] * G + X0, _z[0] * G + Z0])
    H[_z] = np.minimum(H[_z], _cor[k_, 2] - 1.3 + np.maximum(d_ - _cor[k_, 3] - 1, 0) * .8); STATS['viadutos_em_corte_m'] = len(_cor) * 2
_H0 = H.copy(); agua.relevo(M_); equipamentos.relevo(M_)
if locais.ativo(M_): locais.relevo(M_)
if ilhas.ativo(M_): ilhas.relevo(M_)
autoestradas.relevo(M_)
_obra = np.abs(H - _H0) > .02; del _H0       # onde as obras feitas a mao ja mexeram no terreno
PONTAS = []       # (rua, vertice, altura) da primeira ponta fora de cada ponte
def sob_tabuleiros():
    """Nas pontas das pontes sobravam pontos da encosta acima do piso: a terra so descia onde o vertice e de tabuleiro, e o tabuleiro desenhado comeca um vertice antes, com mais 1,5 m."""
    antes = H.copy(); _al = shapely.union_all([l.buffer(q.w / 2) for q in roads if not q.deck.any() for l in q.gp if l.length > 0]); outra = na_grelha(_al)
    for r in roads:
        if r.cls == 'motorway' or not r.deck.any(): continue       # as autoestradas ja tratam das suas em autoestradas.relevo
        n = len(r.t); i = 0
        while i < n:
            if not r.deck[i]: i += 1; continue
            j = i
            while j + 1 < n and r.deck[j + 1]: j += 1
            a, b = max(r.t[max(i - 1, 0)] - 1.5, 0), min(r.t[min(j + 1, n - 1)] + 1.5, r.L); a_ = i; i = j + 1; s = np.arange(a, b + .25, .5); x, z = np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1]); h_ = r.h.copy()
            for v in (max(a_ - 1, 0), min(j + 1, n - 1)):       # na ponta manda a altura que a rua ja tem no terreno, senao ficava uma cova a entrada
                c = float(bil(H, *r.xz[v])); h_[v] = max(c, r.h[v]) if not r.deck[v] and abs(c - r.h[v]) < .6 else r.h[v]
                if not r.deck[v] and abs(c - r.h[v]) < .6: PONTAS.append((r, v, h_[v]))
            y = np.interp(s, r.t, h_)
            q0, q1 = (int(np.clip((v - Z0) / G, 0, NZ - 1)) for v in (z.min() - 9, z.max() + 9)); p0, p1 = (int(np.clip((v - X0) / G, 0, NX - 1)) for v in (x.min() - 9, x.max() + 9))
            I, J = np.mgrid[q0:q1 + 1, p0:p1 + 1]; I, J = I.ravel(), J.ravel(); d, k = cKDTree(np.c_[x, z]).query(np.c_[J * G + X0, I * G + Z0]); tx, tz = np.gradient(x), np.gradient(z); l_ = np.hypot(tx, tz) + 1e-9; ao = ((J * G + X0 - x[k]) * tx[k] + (I * G + Z0 - z[k]) * tz[k]) / l_[k]
            ok = (d < r.w / 2 + 2.9) & (np.abs(ao) < 1) & ~(outra[I, J] & (H[I, J] - y[k] < 1.5) & (np.minimum(s[k] - a, b - s[k]) < 6) & (d > r.w / 2)); I, J, k, d = I[ok], J[ok], k[ok], d[ok]; f = np.minimum(s[k] - a, b - s[k])
            H[I, J] = np.minimum(H[I, J], y[k] + .03 - np.clip((f - 2.6) * .3, 0, .6)); q = (f < 2.6) & (d < r.w / 2 + 1.4) & (H[I, J] < y[k]) & (H[I, J] > y[k] - .6); H[I[q], J[q]] = y[k[q]]
    m_ = antes - H; STATS['terra_sobre_pontes_max_m'] = round(float(m_.max()), 2); log('terra acima das pontes: %d pontos descidos, maximo %.2f m' % ((m_ > .02).sum(), m_.max()))
def encostos():
    """Uma rua que entra a meio de uma ponte ficava abaixo da laje e o carro batia no degrau: o terreno sobe em rampa ate a altura do piso."""
    f = []
    for r in roads:
        if r.cls == 'motorway' or len(r.t) < 2 or r.L < 12: continue
        for e in (0, -1):
            o = next((q for q in roads if q is not r and q.cls != 'motorway' and q.deck.any() and r.v[e] in q.v and q.deck[max(list(q.v).index(r.v[e]) - 2, 0):list(q.v).index(r.v[e]) + 3].any()), None)
            if o is None or r.deck[e] or r.deck[1 if e == 0 else -2]: continue
            s = np.arange(0, min(r.L, 24), .5); u = s if e == 0 else r.L - s; x, z = np.interp(u, r.t, r.xz[:, 0]), np.interp(u, r.t, r.xz[:, 1]); dl = shapely.distance(o.g, shapely.points(x, z)); k0 = int(np.argmax(dl > o.w / 2 + abas(o) + .6)); y0 = float(o.h[list(o.v).index(r.v[e])]) - .04; falta = y0 - float(bil(H, x[k0], z[k0]))
            if k0 == 0 or not .1 < falta < .9: continue
            y = y0 - np.maximum(s - s[k0] - 1, 0) * .08; q0, q1 = (int(np.clip((v - Z0) / G, 0, NZ - 1)) for v in (z.min() - 8, z.max() + 8)); p0, p1 = (int(np.clip((v - X0) / G, 0, NX - 1)) for v in (x.min() - 8, x.max() + 8)); I, J = np.mgrid[q0:q1 + 1, p0:p1 + 1]; I, J = I.ravel(), J.ravel()
            d, k = cKDTree(np.c_[x, z]).query(np.c_[J * G + X0, I * G + Z0]); c = np.clip((r.w / 2 + 4 - d) / 2.6, 0, 1); H[I, J] += c * np.maximum(y[k] - H[I, J], 0); f.append((round(float(x[k0])), round(float(z[k0])), round(falta, 2)))
    STATS['encostos_de_ponte'] = len(f); log('ruas encostadas ao piso de uma ponte:', len(f), f)
if CFG.get('sob_tabuleiros', True): sob_tabuleiros()
encostos()
for r in roads: r.h = np.where(r.deck, r.h, bil(H, r.xz[:, 0], r.xz[:, 1]))
for r, v, y in PONTAS: r.h[v] = max(r.h[v], y)       # a media dos quatro pontos a volta apanhava o buraco debaixo da ponte e a ponta ficava ate 30 cm abaixo da rua
STATS['pavimento_alisado_max_m'] = round(float(np.abs(_dh[_m]).max()), 2); log('pavimento alisado: media %.3f m, p99 %.2f m, maximo %.2f m' % (np.abs(_dh[_m]).mean(), np.percentile(np.abs(_dh[_m]), 99), np.abs(_dh[_m]).max()))
if os.environ.get('SO_RELEVO'):
    H.astype('<f4').tofile(os.environ['SO_RELEVO'])
    import json as _j; _j.dump([{'c': r.cls, 'n': r.name or '', 'w': r.w, 'p': [[float(x_), float(h_), float(z_)] for (x_, z_), h_ in zip(r.xz, r.h)]} for r in roads], open(os.environ['SO_RELEVO'] + '.json', 'w')); sys.exit()      # ensaio rapido do relevo

# ---------------------------------------------------------------- edificios (seleccao)
_dv = fidelidade.medidas(M_, 'desvios')       # a fonte esta desviada ate 7 m em algumas zonas: corrigido pela fotografia
clear = unary_union([RALL.buffer(.9), DECKS.buffer(1), cortes.sombra(.9)]); shapely.prepare(clear); NF = 0
def da_fonte(area):
    """Os edificios da fonte com o centro em 'area', aparados pelas ruas."""
    global NF
    L = []; keep = []
    for g, p in load('building'):
        for q in polys(g):
            _c = (q.centroid.x, q.centroid.y); q = shapely.affinity.translate(q, *_dv.get('%.0f|%.0f' % _c, (0, 0))).simplify(.25)
            if q.area < 9 or not area.contains(q.centroid): continue
            L.append([Polygon(q.exterior), {**p, '_c': _c}])
    for (g, p), h in zip(L, shapely.intersects(clear, [b[0] for b in L])):
        if h:
            a = g.area; ps = [q for q in polys(g.difference(clear).buffer(-.6, join_style=2).buffer(.6, join_style=2)) if q.area > 12]
            if not ps: continue
            g2 = max(ps, key=lambda q: q.area).simplify(.3)
            if g2.area < .45 * a or g2.geom_type != 'Polygon': continue
            g = Polygon(g2.exterior)
        keep.append([g, p])
    NF += len(L) - len(keep); return keep
bld = da_fonte(QUADRADO); log('edificios da fonte sem lugar', NF); AREA_ = AREA; AREA = QUADRADO; novas = fidelidade.casas(M_, bld, roads, cortes.TIRADAS, cortes.sombra); AREA = AREA_; STATS['edificios_da_fonte'] = len(bld); bld += novas; fidelidade.cores(M_, bld)
if locais.ativo(M_): locais.edificios(M_, bld); jardins.anexos(M_, bld); vistas.recua(M_, bld)       # no fim, para nenhuma casa mudar de aspecto
faixas.edificios(M_, da_fonte, bld)
if locais.ativo(M_): locais.vilamaior.nivela(M_)
log('casas em moradas sem edificio', STATS.get('casas_estimadas_em_moradas_reais')); BU = unary_union([b[0] for b in bld])
indus = unary_union([g for g, p in luse if p.get('class') in ('industrial', 'works', 'retail')])
STATS['edificios'] = len(bld); STATS['edificios_altura_real'] = sum(1 for _, p in bld if p.get('height')); STATS['edificios_altura_estimada'] = len(bld) - STATS['edificios_altura_real']

# ---------------------------------------------------------------- passeios (reconstruidos)
urban = unary_union([b[0].buffer(24, quad_segs=3) for b in bld]).buffer(18, quad_segs=3).buffer(-22, quad_segs=3)
main = unary_union([corta(r, l.buffer(r.w / 2 + 1.55, quad_segs=5)) for r in roads if r.cls in ('primary', 'secondary', 'tertiary') and not r.link for l in r.gp])
def at(r, s): return np.array([np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])])
def tang(r, s): d_ = at(r, min(s + 1, r.L)) - at(r, max(s - 1, 0)); return d_ / (np.linalg.norm(d_) + 1e-9)
infra = load('infrastructure'); SW = main.intersection(urban); PARAG = paragens.lugares(M_, infra); _pf = [q for q in PARAG if not (locais.ativo(M_) and locais.limpo().intersects(Point(q[3]).buffer(4)))]; PARAG_P = paragens.passeios(M_, _pf)
SW = (unary_union([main.intersection(urban), PARAG_P, locais.passeios(M_), jardins.passeios(M_), vistas.passeios(M_)]) if locais.ativo(M_) else main.intersection(urban).union(PARAG_P)).difference(RALL.buffer(.02)).difference(BU).difference(DECKS)
if locais.ativo(M_): SW = SW.difference(unary_union([q.sem_passeio() for q in locais.centro.bairros.OUTROS if hasattr(q, 'sem_passeio')])).union(REB.difference(unary_union([BU, DECKS])))
SW = unary_union([q for q in polys(SW.buffer(-.35, join_style=2, mitre_limit=2).buffer(.34, join_style=2, mitre_limit=2)) if q.area > 14])       # cantos vivos: com o arredondado os passeios acabavam em pontas redondas
BERMA = unary_union([corta(r, l.buffer(r.w / 2 + 1.05, quad_segs=5)) for r in roads if r.cls in ('residential', 'unclassified', 'living_street') and r.surf == 1 and not r.link for l in r.gp]).intersection(urban).difference(unary_union([RALL.buffer(.01), SW.buffer(.02), BU, DECKS.buffer(1)] + ([locais.limpo()] if locais.ativo(M_) else [])))       # ruas sem passeio: a faixa ate ao muro fica a altura da rua
passeios.nivela(M_, unary_union([SW, BERMA]), _obra); OBRA = _obra; assenta.liga(M_, SW, roads)
if locais.ativo(M_) and locais.centro.bairros.negocios.dentro(M_, locais.centro.bairros.negocios.taxista.LOTE): locais.centro.bairros.negocios.taxista.relevo(M_)       # o patio da casa do taxista volta a ficar direito: os passeios puxavam-no para a inclinacao da rua
STATS['passeios_m2_reconstruidos'] = round(SW.area)

# ---------------------------------------------------------------- saida por blocos
class Buf:
    def __init__(s): s.p, s.n, s.u, s.u2, s.c, s.i, s.k = [], [], [], [], [], [], 0
    def add(s, p, n, u, u2, c, i):
        m = len(p); f = lambda a, w: np.broadcast_to(np.asarray(a, np.float32), (m, w))
        s.p.append(f(p, 3)); s.n.append(f(n, 3)); s.u.append(f(u, 2)); s.u2.append(f(u2, 2)); s.c.append(f(c, 4)); s.i.append(np.asarray(i, np.int32).ravel() + s.k); s.k += m
    def quad(s, a, b, c, d, n=None, uv=((0, 0), (1, 0), (1, 1), (0, 1)), u2=(0, 0), col=(1, 1, 1, 1)):
        p = np.array([a, b, c, d], float)
        if n is None: n = np.cross(p[2] - p[0], p[1] - p[0]); n = n / (np.linalg.norm(n) + 1e-9)
        s.add(p, n, uv, u2, col, [0, 1, 2, 0, 2, 3])
chunks = C.defaultdict(lambda: C.defaultdict(Buf))
def tri2d(poly):
    if poly.interiors: poly = Polygon(poly.exterior, [h for h in poly.interiors if Polygon(h).area > 1e-3])
    try: poly = shapely.remove_repeated_points(poly, .01)
    except shapely.errors.GEOSException: poly = poly.buffer(0)       # anel quase sem area: fica como esta
    rings = [np.array(r.coords)[:-1] for r in [poly.exterior, *poly.interiors]]; rings = [r for r in rings if len(r) > 2]
    if not rings: return np.zeros((0, 2)), np.zeros(0, int)
    v = np.concatenate(rings); return v, earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype(np.uint32)).astype(int)
def up(v, idx):       # orientacao: frente = horario visto de cima (Godot)
    t = idx.reshape(-1, 3); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); t = t[np.abs(s) > 1e-6]; s = s[np.abs(s) > 1e-6]
    t = t.copy(); f = s < 0; t[f] = t[f][:, ::-1]; return t.ravel()
gyz, gxx = np.gradient(H, G)
def nrm(x, z):
    a, b = -bil(gxx, x, z), -bil(gyz, x, z); n = np.stack([a, np.ones_like(a), b], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def tiles(g, i=0, j=0, n=2 ** math.ceil(math.log2(max(LX, LZ) // 128))):
    """Divide recursivamente (quadtree) em quadrados de 128 m: muito mais rapido do que recortar o poligono inteiro.
    Comeca numa potencia de 2, para o mapa poder ter qualquer tamanho; o que passa do mapa fica de fora."""
    if i >= LX // 128 or j >= LZ // 128 or n == 1 and faixas.bloco(X0 + i * 128 + 64, Z0 + j * 128 + 64) not in BLOCOS: return
    q = shapely.clip_by_rect(g, i * 128 + X0, j * 128 + Z0, (i + n) * 128 + X0, (j + n) * 128 + Z0)
    if q.is_empty: return
    if not q.is_valid: q = shapely.make_valid(q)
    if n == 1: yield i, j, q; return
    h = n // 2
    for a, b in ((0, 0), (h, 0), (0, h), (h, h)): yield from tiles(q, i + a, j + b, h)
def drape(geom, layer, dy, cell=2, attr=None):
    """Assenta um poligono na malha do terreno, recortando-o pelas celulas da grelha."""
    cnt = 0
    for cx, cz, whole in tiles(geom):
        for part in polys(whole):
            if part.area >= 1e-4:
                a0, b0, a1, b1 = part.bounds; shapely.prepare(part)
                xs = np.arange(math.floor(a0 / cell) * cell, a1, cell); zs = np.arange(math.floor(b0 / cell) * cell, b1, cell)
                if not len(xs) or not len(zs): continue
                XX, ZZ = np.meshgrid(xs, zs); XX, ZZ = XX.ravel(), ZZ.ravel(); cb = shapely.box(XX, ZZ, XX + cell, ZZ + cell)
                full = shapely.contains_properly(part, cb) | shapely.covers(part, cb); inter = shapely.intersects(part, cb) & ~full
                B = chunks[cid(cx * 128 + X0 + 64, cz * 128 + Z0 + 64)][layer]
                fx, fz = XX[full], ZZ[full]; n = len(fx)
                if n:
                    v = np.stack([np.c_[fx, fz], np.c_[fx + cell, fz], np.c_[fx, fz + cell], np.c_[fx + cell, fz + cell]], 1).reshape(-1, 2)
                    uq, iv = np.unique(v, axis=0, return_inverse=True); iv = iv.ravel(); o = np.arange(n)[:, None] * 4
                    emit(B, uq, iv[(o + np.array([0, 1, 2, 1, 3, 2])).ravel()], dy, attr); cnt += 2 * n
                if inter.any():
                    # triangulos da grelha, para seguir exactamente a mesma superficie
                    ix, iz = XX[inter], ZZ[inter]; m = len(ix)
                    t1 = np.stack([np.c_[ix, iz], np.c_[ix + cell, iz], np.c_[ix, iz + cell]], 1); t2 = np.stack([np.c_[ix + cell, iz], np.c_[ix + cell, iz + cell], np.c_[ix, iz + cell]], 1)
                    tr = shapely.polygons(np.concatenate([t1, t2])); r_ = shapely.intersection(part, tr); vs, ts, o = [], [], 0
                    for qg in r_:
                        for pq in polys(qg):
                            if pq.area < 2e-4: continue
                            c = np.array(pq.exterior.coords)[:-1]
                            if pq.interiors or not (len(c) == 3 or shapely.convex_hull(pq).area - pq.area < 1e-6): c, t = tri2d(pq)
                            else: t = np.array([[0, i, i + 1] for i in range(1, len(c) - 1)]).ravel()
                            vs.append(c); ts.append(t + o); o += len(c)
                    if vs: emit(B, np.concatenate(vs), np.concatenate(ts), dy, attr); cnt += len(np.concatenate(ts)) // 3
    return cnt
def emit(B, v, t, dy, attr):
    y = bil(H, v[:, 0], v[:, 1]) + (dy(v) if callable(dy) else dy); c = attr(v) if attr else (1, 1, 1, 1)
    B.add(np.c_[v[:, 0], y, v[:, 1]], nrm(v[:, 0], v[:, 1]), v, 0, c, up(v, t))
edge_l = (RALL.union(locais.referencias.asfaltos()) if locais.ativo(M_) else RALL).boundary; ekd = cKDTree(shapely.get_coordinates(shapely.segmentize(edge_l, .5)))
def edge_attr(v):   # r = distancia a berma / 2 m (desgaste e areia na berma)
    return np.c_[np.clip(ekd.query(v)[0] / 2, 0, 1), np.clip(1.6 - swkd.query(v)[0], 0, 1), np.zeros(len(v)), np.ones(len(v))]      # g = junto a um passeio: valeta em vez de areia
swkd = cKDTree(shapely.get_coordinates(shapely.segmentize(unary_union([SW, BERMA]).boundary, .5)))
import zlib
_pr = [r for r in roads if r.cls in ('primary', 'secondary', 'tertiary') and not r.link]; _pt = STRtree([r.g for r in _pr]); _pe = np.array([zlib.crc32((r.name or r.id).encode()) % 3 for r in _pr])
def passeio_attr(v):   # um tipo de pavimento por rua: 0 calcada, 1 blocos de betao, 2 lajetas
    ix = _pt.query_nearest(shapely.points(v), all_matches=False)[1] if len(_pt) else np.zeros(len(v), int)
    return np.c_[(_pe[ix] + .5) / 3 if len(_pt) else np.full(len(v), .5), np.zeros((len(v), 2)), np.ones(len(v))]
ntri = {}
for s, nm in ((1, 'asfalto'), (2, 'paralelo'), (3, 'terra')): ntri[nm] = drape(RU[s], nm, .03, attr=edge_attr if s == 1 else None)
ntri['passeio'] = entradas.assenta(M_, SW, passeio_attr); log('estradas trianguladas', ntri)
for q in polys(SW.intersection(AREA)):          # lancis
    for ring in [q.exterior, *q.interiors]:
        c, y = entradas.pontos_do_lancil(M_, ring); y = y + bil(H, c[:, 0], c[:, 1])
        for i in range(len(c) - 1):
            a, b = (c[i], c[i + 1]); ya, yb = y[i], y[i + 1]; L = math.dist(a, b)
            if L < .02: continue
            n = np.array([b[1] - a[1], 0, -(b[0] - a[0])]) / L; m_ = Point((a + b)[0] / 2 + n[0] * .1, (a + b)[1] / 2 + n[2] * .1)
            if q.contains(m_): a, b, ya, yb, n = b, a, yb, ya, -n
            chunks[cid(*((a + b) / 2))]['lancil'].quad((a[0], ya - .28, a[1]), (b[0], yb - .28, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1]), n, uv=((0, 0), (L, 0), (L, .28), (0, .28)))

# ---------------------------------------------------------------- viadutos e pontes
walls = C.defaultdict(Buf)
def frame(xz):
    t = np.gradient(xz, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; return t, np.c_[-t[:, 1], t[:, 0]]
DK = []; RP = RALL.buffer(.3); shapely.prepare(RP)
_RL = [LineString(q.xz) for q in roads]; _RT = shapely.STRtree(_RL)
def noutra_faixa(r, p, y, folga=.25):
    """A guarda cai em cima do alcatrao de outra rua a mesma altura? Acontece onde um ramal se separa da autoestrada em cima da ponte."""
    P_ = Point(p)
    for k in _RT.query(P_.buffer(12)):
        q = roads[k]
        if q is r or q.cls == 'track': continue
        if _RL[k].distance(P_) < q.w / 2 + folga:
            z_ = _RL[k].project(P_)
            if 0 < z_ < _RL[k].length and abs(float(np.interp(z_, q.t, q.h)) + .035 - y) < 1.5: return True
    return False
sem_guarda = 0; encontros = 0
for r in roads:
    n = len(r.t); i = 0
    while i < n:
        if not r.deck[i]: i += 1; continue
        j = i
        while j + 1 < n and r.deck[j + 1]: j += 1
        a, b = max(i - 1, 0), min(j + 1, n - 1); i = j + 1
        if b <= a: continue
        ta = max(r.t[a] - 1.5, 0); tb = min(r.t[b] + 1.5, r.L); s = np.linspace(ta, tb, max(2, int((tb - ta) / 3)))
        xz = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; y = np.interp(s, r.t, r.h) + .035
        if not AREA.contains(LineString(xz)): continue
        # ponte sem rua do lado de la (o trilho a que se liga nao entra no mapa): o piso acabava no ar, por cima da terra que desceu. Leva uma entrada ate ao terreno, para la dessa cova
        nu = np.zeros(len(s) - 1, bool); en = r.w / 2 + 3.6
        for p_, q_ in ((0, 1), (-1, -2)):
            if not r.deck[p_] or abs(s[p_] - r.t[p_]) > .01 or deg[r.v[p_]] != 1 or y[p_] - bil(H, *xz[p_]) < .3: continue
            u_ = (xz[p_] - xz[q_]) / math.dist(xz[p_], xz[q_]); e_ = np.array([en / 2, en]); x_ = xz[p_] + u_ * e_[:, None]; y_ = y[p_] + (bil(H, *x_[1]) + .035 - y[p_]) * e_ / en; encontros += 1
            if p_ == 0: s = np.r_[s[0] - e_[::-1], s]; xz = np.r_[x_[::-1], xz]; y = np.r_[y_[::-1], y]; nu = np.r_[True, True, nu]
            else: s = np.r_[s, s[-1] + e_]; xz = np.r_[xz, x_]; y = np.r_[y, y_]; nu = np.r_[nu, True, True]
        for p_, q_ in ((0, 1), (-1, -2)):       # onde saiu um ramo, os dois tabuleiros que ficam encontram-se em angulo e deixavam uma fenda: avancam um pouco um por cima do outro
            if not r.deck[p_] or abs(s[p_] - r.t[p_]) > .01 or deg[r.v[p_]] < 2 or not cortes.junta(xz[p_]): continue
            u_ = (xz[p_] - xz[q_]) / math.dist(xz[p_], xz[q_]) * .8; k_ = 0 if p_ == 0 else len(s); s = np.insert(s, k_, s[p_] + (-.8 if p_ == 0 else .8)); y = np.insert(y, k_, y[p_] + (y[p_] - y[q_]) / math.dist(xz[p_], xz[q_]) * .8 - .004); xz = np.insert(xz, k_, xz[p_] + u_, 0); nu = np.insert(nu, 0 if p_ == 0 else len(nu), True)
        # borda de fora: nas autoestradas lancil, guarda cinzenta e grade azul; nas ruas passeio e grade azul. Entre os dois sentidos o tabuleiro vai ate ao meio, onde esta o separador (guardas.py)
        _, nn = frame(xz); ab = abas(r); le, ld = autoestradas.lados(r, s); vao_ = np.interp(s, r.t, r.meio) if hasattr(r, 'meio') else np.full(len(s), 99.); junto = vao_ < guardas.JUNTAS
        Lp, Rp = xz + nn * (ld + ab)[:, None], xz - nn * (le + np.where(junto, vao_ / 2 - .06, ab))[:, None]; DK.append(LineString(xz)); r.vaos = getattr(r, 'vaos', []) + [(float(s[0]), float(s[-1]))]
        for k_ in range(len(s) - 1):
            B = chunks[cid(*xz[k_])]       # cada pedaco no seu bloco: um viaduto comprido ficava sem piso solido longe do meio
            v = lambda P_, m_, dy: (P_[m_][0], y[m_] + dy, P_[m_][1]); q0, q1 = k_, k_ + 1
            uvw = ((Rp[q0][0], Rp[q0][1]), (Rp[q1][0], Rp[q1][1]), (Lp[q1][0], Lp[q1][1]), (Lp[q0][0], Lp[q0][1]))
            B['tabuleiro'].quad(v(Rp, q0, 0), v(Rp, q1, 0), v(Lp, q1, 0), v(Lp, q0, 0), (0, 1, 0), uv=uvw)
            for P_, sg, la_ in ((Lp, 1, ld), (Rp, -1, le)):
                o = nn[k_] * sg; du = ((s[q0], 0), (s[q1], 0), (s[q1], 1.7), (s[q0], 1.7)); dentro_ = sg < 0 and (junto[q0] or junto[q1]); E_ = xz + nn * (sg * (la_ + .3))[:, None]
                tira = not dentro_ and any(noutra_faixa(r, Q_[q0] + (Q_[q1] - Q_[q0]) * z_, y[q0] + (y[q1] - y[q0]) * z_) for Q_ in (P_, E_) for z_ in (0, .5, 1)); sem_guarda += tira; tira = tira or dentro_ or hasattr(r, 'passeio') or nu[k_]
                topo = 0 if tira else guardas.LANCIL[r.cls == 'motorway']; f = [v(P_, q0, -.95), v(P_, q1, -.95), v(P_, q1, topo), v(P_, q0, topo)]; B['betao'].quad(*(f if sg < 0 else [f[1], f[0], f[3], f[2]]), np.array([o[0], 0, o[1]]), uv=du)
                if not tira: guardas.borda(M_, B, r, xz, nn * sg, la_, ab, y, s, q0, q1)
            B['betao'].quad(v(Lp, q0, -.95), v(Lp, q1, -.95), v(Rp, q1, -.95), v(Rp, q0, -.95), (0, -1, 0), uv=uvw)
        for t_ in np.arange(ta + 14, tb - 10, getattr(r, 'vao', 24)):       # pilares
            c = np.array([np.interp(t_, r.t, r.xz[:, 0]), np.interp(t_, r.t, r.xz[:, 1])]); yt = np.interp(t_, r.t, r.h) - .9; yb = bil(H, *c) - 1; rp = getattr(r, 'pilar', .8)
            if yt - yb < 3 or RP.contains(Point(c)) or getattr(r, 'sem_pilares', False): continue
            for a_ in range(8):
                p0, p1 = [(c[0] + rp * math.cos(z_), c[1] + rp * math.sin(z_)) for z_ in (a_ * math.pi / 4, (a_ + 1) * math.pi / 4)]
                z_ = (a_ + .5) * math.pi / 4; chunks[cid(*c)]['betao'].quad((p1[0], yb, p1[1]), (p0[0], yb, p0[1]), (p0[0], yt, p0[1]), (p1[0], yt, p1[1]), (math.cos(z_), 0, math.sin(z_)), uv=((0, 0), (.6, 0), (.6, yt - yb), (0, yt - yb)))
STATS['viadutos'] = len(DK); STATS['guardas_retiradas_m'] = int(sem_guarda * 3); STATS['entradas_de_pontes_soltas'] = encontros; log('viadutos', len(DK), 'entradas de pontes soltas', encontros)
degraus = []       # verificacao: subidas bruscas no piso por onde o carro passa
for r in roads:
    if r.cls == 'track' or r.L < 4: continue
    s = np.arange(0, r.L, 1.5); dk = np.interp(s, r.t, r.deck.astype(float)) > 0; x_, z_ = np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1]); y = np.where(dk, np.interp(s, r.t, r.h), bil(H, x_, z_)); m_ = np.abs(np.diff(y, 2)) / 1.5
    for i in np.nonzero(m_ > .16)[0]:
        if cabe((x_[i], z_[i]), 40) and all(math.dist((x_[i], z_[i]), q[:2]) > 15 for q in degraus): degraus.append((round(float(x_[i])), round(float(z_[i])), round(float(m_[i]), 2), r.cls, r.name[:24], bool(dk[i:i + 3].any())))
degraus.sort(key=lambda q: -q[2]); STATS['degraus_no_piso'] = len(degraus); log('degraus no piso', len(degraus), degraus[:40])
if os.environ.get('SO_ESTRADAS'): sys.exit()

# ---------------------------------------------------------------- marcas rodoviarias
junc = np.array([allp[v] for v, dg in deg.items() if dg >= 3 and dg != 2]); vjw = C.defaultdict(float)
for r in roads:
    for v in r.v: vjw[v] = max(vjw[v], r.w)
jt = cKDTree(junc); jw = np.array([vjw[v] for v, dg in deg.items() if dg >= 3])
SEM_MARCAS = getattr(M_, 'SEM_MARCAS', Polygon())      # cruzamentos com pinturas proprias
def strip(r, s0, s1, off_, wid, layer='marcas', col=(1, 1, 1, 1), dy=.045):
    if s1 - s0 < .15 or SEM_MARCAS.contains(Point(*[np.interp((s0 + s1) / 2, r.t, r.xz[:, k]) for k in (0, 1)])): return
    for c_, viés, meia in getattr(r, 'lombas', ()):       # as marcas param na pedra das lombas
        c_ += (0 if callable(off_) else off_) * viés
        if s0 < c_ + meia - 1e-6 and s1 > c_ - meia + 1e-6: strip(r, s0, min(s1, c_ - meia), off_, wid, layer, col, dy); strip(r, max(s0, c_ + meia), s1, off_, wid, layer, col, dy); return
    s = np.linspace(s0, s1, max(2, int((s1 - s0) / 1.6) + 1)); xz = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]
    if not cabe(xz, 3): return
    _, nn = frame(xz); of_ = np.broadcast_to(off_(s) if callable(off_) else off_, s.shape)[:, None]; a, b = xz + nn * (of_ - wid / 2), xz + nn * (of_ + wid / 2); dk = np.interp(s, r.t, r.deck.astype(float)) > .4
    yy = lambda q: np.where(dk, np.interp(s, r.t, r.h) + .055, bil(H, q[:, 0], q[:, 1]) + dy)
    n = len(s); v = np.empty((2 * n, 3)); v[0::2] = np.c_[a[:, 0], yy(a), a[:, 1]]; v[1::2] = np.c_[b[:, 0], yy(b), b[:, 1]]
    u = np.empty((2 * n, 2)); u[0::2] = np.c_[s, 0 * s]; u[1::2] = np.c_[s, 0 * s + wid]; o = np.arange(n - 1)[:, None] * 2
    ix = (o + np.array([0, 1, 3, 0, 3, 2])).ravel(); chunks[cid(*xz[n // 2])][layer].add(v, (0, 1, 0), u, 0, col, up(v[:, [0, 2]], ix))
GASTA = {False: (1, 1, 1, 1), True: (.8, .8, .8, 1)}       # nas ruas pequenas a tinta esta mais gasta (marcas.gdshader)
def spans(r, margin=2.5):
    s = np.arange(0, r.L, 1.0); xz = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]
    d_, k_ = jt.query(xz); ok_ = (d_ > jw[k_] / 2 + margin) & ~shapely.contains_xy(SEM_MARCAS, xz[:, 0], xz[:, 1]); out, i = [], 0
    while i < len(s):
        if not ok_[i]: i += 1; continue
        j = i
        while j + 1 < len(s) and ok_[j + 1]: j += 1
        out.append((s[i], min(s[j] + 1, r.L))); i = j + 1
    return out
PRACAS = MultiPoint([(-115, 2167), (-2866, -2348), (-724, -647)]) if locais.ativo(M_) else MultiPoint(); VIAS_PRACA = [r for r in roads if r.cls == 'motorway' and PRACAS.distance(r.g) < 130] if locais.ativo(M_) else []      # Giao, Sandim e Canedo, as mesmas de portagens.gd
VIAS_F = unary_union([autoestradas.piso(M_, r, r.g) for r in roads if hasattr(r, 'nf')]); shapely.prepare(VIAS_F)       # os dois sentidos das autoestradas, sem os ramos
for r in roads:
    if r.surf != 1 or r.w < 5.4 and r.cls != 'motorway' and not getattr(r, 'linha_estreita', False): continue
    if r.cls == 'motorway':
        if hasattr(r, 'nf'): autoestradas.marcas(M_, r, strip, VIAS_F); continue
        for o_ in ((r.w / 2 - .5, -(r.w / 2 - 2.2)) if r.oneway else (r.w / 2 - .5, -(r.w / 2 - .5))):      # berma larga do lado direito
            for a in np.arange(0, r.L, 40):
                b = min(a + 40, r.L); praca = PRACAS.distance(Point(at(r, (a + b) / 2))) <= 120
                if not praca and VIAS_F.distance(LineString([at(r, a), at(r, (a + b) / 2), at(r, b)])) > 9: strip(r, a, b, -o_, .2); continue
                for c_ in np.arange(a, b, 2):      # onde o ramo ainda vai em cima da faixa principal nao ha linhas dele. Praca de portagem: so ficam as linhas de fora; as de dentro sao pintadas pelo jogo (portagens.gd)
                    q_ = Point(at(r, min(c_ + 1, b)) - np.array([-tang(r, c_)[1], tang(r, c_)[0]]) * o_)
                    if VIAS_F.distance(q_) > .1 and not (praca and any(k is not r and k.g.distance(q_) < k.w / 2 - .25 for k in VIAS_PRACA)): strip(r, c_, min(c_ + 2, b), -o_, .2)
        continue
    if r.cls not in ('primary', 'secondary', 'tertiary') and not getattr(r, 'marca', False): continue
    tv = np.gradient(np.unwrap(np.arctan2(*np.gradient(r.xz, axis=0).T))); cur = np.abs(tv) / np.maximum(np.gradient(r.t), .5)
    for a, b in spans(r):
        if not r.oneway:
            s_ = a
            while s_ < b:
                tight = np.interp(s_ + 2, r.t, ndimage.uniform_filter1d(cur, 5)) > .012 and getattr(r, 'marca', False) != 'eixo'
                e_ = min(s_ + (6 if tight else 3), b); strip(r, s_, e_, 0, .12, col=GASTA[r.cls == 'residential']); s_ += 6 if tight else 8
        if r.cls != 'tertiary' and getattr(r, 'marca', False) != 'eixo':
            for s_ in np.arange(a, b, 30): [entradas.berma(M_, r, s_, min(s_ + 30, b), o_, col=GASTA[r.cls == 'residential']) for o_ in (r.w / 2 - .3, -(r.w / 2 - .3))]
rt = STRtree([r.g for r in roads]); props = []
def snap(pt, maxd=12, car=True):
    best = None
    for i in rt.query(pt.buffer(maxd)):
        r = roads[i]; d_ = r.g.distance(pt)
        if d_ <= maxd and (not car or r.cls != 'track') and (best is None or d_ < best[0]): best = (d_, r, r.g.project(pt) * r.L / r.g.length)
    return best
def prop(kind, x, z, ang, **k):
    if cabe((x, z), 2): props.append(dict(t=kind, x=round(float(x), 2), y=round(float(bil(H, x, z)), 2), z=round(float(z), 2), r=round(float(ang), 3), **k)); return True
nreal = C.Counter(); PASSAGENS = []
for g, p in infra + [(Point(*q), {'class': 'crossing', 'vista': True}) for q in fidelidade.medidas(M_, 'passadeiras') or []]:       # as da fonte e as vistas na fotografia
    c = p.get('class')
    if c == 'crossing':
        s = snap(g, 5 if p.get('vista') else 3)
        if s and s[1].surf == 1 and s[1].w >= (4.4 if p.get('vista') else 5) and all(math.dist(at(s[1], s[2]), at(*q)) > 9 for q in PASSAGENS):
            r, s0 = s[1], s[2]; nreal['passadeiras'] += 1; PASSAGENS.append((r, s0))
            for o_ in np.arange(-r.w / 2 + .5, r.w / 2 - .3, 1.0): strip(r, max(s0 - 1.7, 0), min(s0 + 1.7, r.L), o_, .5)
    elif c in ('stop', 'give_way'):
        s = snap(g, 4)
        if s:
            r, s0 = s[1], s[2]; ends = [(abs(s0 - q * r.L), q * r.L) for q in r.fix if deg[r.v[int(np.argmin(abs(r.t - q * r.L)))]] >= 3]
            if not ends: continue
            sg = 1 if min(ends)[1] >= s0 else -1; t_ = tang(r, s0) * sg; rgt = np.array([-t_[1], t_[0]]); q = at(r, s0) + rgt * (r.w / 2 + .7); nreal['sinais_reais'] += 1
            prop(c, *q, math.atan2(-t_[0], -t_[1]))
            if c == 'stop': strip(r, max(s0 - .2, 0), min(s0 + .2, r.L), r.w / 4 * sg, r.w / 2 - .3)
for r, s0, sg, q in PARAG: t_ = tang(r, s0); rgt = np.array([-t_[1], t_[0]]); prop('paragem', *q, math.atan2(-rgt[0] * sg, -rgt[1] * sg)); nreal['paragens_reais'] += 1
if locais.ativo(M_): locais.vilamaior.marcas(M_)
RB = RALL.buffer(.15); shapely.prepare(RB); BB = BU.buffer(.4); shapely.prepare(BB)
if ilhas.ativo(M_): ilhas.semaforos(M_, infra, props); ilhas.desenhar(M_, roads); log('ilhas e semaforos', STATS['ilhas'], STATS['semaforos_grupos'])
# placas de localidade (posicao estimada: entrada do aglomerado)
for g, p in load('division'):
    if p.get('subtype') != 'locality' or not name(p): continue
    ring = g.buffer({'town': 620, 'village': 480}.get(p.get('class'), 230)).exterior; done = 0
    for i in rt.query(ring, predicate='intersects'):
        r = roads[i]
        if r.cls not in ('primary', 'secondary', 'tertiary') and not (p.get('class') == 'hamlet' and r.cls == 'residential'): continue
        for q in ([x for x in getattr(r.g.intersection(ring), 'geoms', [r.g.intersection(ring)]) if x.geom_type == 'Point'])[:1]:
            if done >= 4: break
            s0 = r.g.project(q); t_ = tang(r, s0); inn = np.array([g.x, g.y]) - at(r, s0); t_ = t_ if t_ @ inn > 0 else -t_; rgt = np.array([-t_[1], t_[0]]); c = at(r, s0) + rgt * (r.w / 2 + 1.0)
            if not RB.contains(Point(c)): done += prop('localidade', *c, math.atan2(-t_[0], -t_[1]), n=name(p)) or 0

# postes de electricidade reais + candeeiros (posicao procedural)
poles = {}
def pole(x, z, tall):
    k_ = (round(x), round(z))
    if k_ not in poles:
        q = Point(x, z)
        if RB.contains(q):
            c = ekd.data[ekd.query([x, z])[1]]; d_ = c - [x, z]; L = np.linalg.norm(d_) + 1e-6; x, z = c + d_ / L * .5
        poles[k_] = (float(x), float(bil(H, x, z)), float(z), tall)
        prop('torre' if tall else 'poste', x, z, 0)
    return poles[k_]
for g, p in infra:
    if p.get('class') == 'power_pole' and AREA.contains(g): pole(g.x, g.y, False)
    if p.get('class') == 'power_tower' and AREA.contains(g): pole(g.x, g.y, True)
nreal['postes_reais'] = len(poles)
wires = []
for g, p in infra:
    if p.get('class') not in ('minor_line', 'power_line'): continue
    tall = p['class'] == 'power_line'
    for l in lines(g):
        c = np.array(l.coords)
        for a, b in zip(c, c[1:]):
            if not cabe((a, b), 2) or not 3 < math.dist(a, b) < 600: continue
            A, B_ = pole(*a, tall), pole(*b, tall); wires.append((A, B_, tall))
wn = 0; import postes
for A, B_, tall in wires:
    A, B_ = np.array(A[:3]), np.array(B_[:3]); d_ = B_ - A; L = np.hypot(d_[0], d_[2]); s_ = np.array([-d_[2], 0, d_[0]]) / max(L, .1); ht = 24 if tall else 8.6
    for o_ in ((-3.4, 0, 3.4) if tall else (-.45, 0, .45)):
        n = max(5, int(L / 9)); f = np.linspace(0, 1, n); q = A + d_ * f[:, None] + s_ * o_; q[:, 1] += ht - (L * .022) * 4 * f * (1 - f)
        v = np.repeat(q, 2, 0); u = np.tile([[0, -1], [0, 1]], (n, 1)); t_ = np.tile(d_ / np.linalg.norm(d_), (2 * n, 1)); o__ = np.arange(n - 1)[:, None] * 2
        chunks[cid(*(q[n // 2][[0, 2]]))]['cabos'].add(v, t_, u, 0, (1, 1, 1, 1), (o__ + np.array([0, 1, 3, 0, 3, 2])).ravel()); wn += 1
lamps = 0; UP = urban; shapely.prepare(UP); lk = []; _pp = shapely.STRtree([Point(q[3]) for q in PARAG] or [Point(1e6, 1e6)])
for r in roads:
    if r.cls not in ('primary', 'secondary', 'tertiary', 'residential') or r.link or getattr(r, 'postes_a_mao', False): continue
    for s_ in np.arange(9, r.L - 3, 34):
        _pq = [at(PARAG[k][0], PARAG[k][1]) for k in _pp.query(Point(at(r, s_)), predicate='dwithin', distance=10)] if PARAG else []      # o candeeiro nao fica a frente de uma paragem
        if _pq and min(math.dist(at(r, s_), q) for q in _pq) < 5.5: s_ = max((u for u in (s_ + 6.5, s_ - 6.5) if 3 < u < r.L - 3), key=lambda u: min(math.dist(at(r, u), q) for q in _pq), default=s_)
        c = at(r, s_); t_ = tang(r, s_); sd = 1 if hash(r.id) % 2 == 0 else -1; sd = 1 if int(r.id[:4], 16) % 2 else -1; n_ = np.array([-t_[1], t_[0]]) * sd; q = c + n_ * (r.w / 2 + (.55 if r.w < 5.9 else .75)); pt = Point(q)
        if np.interp(s_, r.t, r.deck.astype(float)) > 0 or not UP.contains(pt) or RB.contains(pt) or BB.contains(pt): continue
        if lk and min(math.dist(q, z_) for z_ in lk[-400:]) < 22: continue
        lk.append(q); lamps += prop('candeeiro', *q, math.atan2(n_[0], n_[1]), **postes.betao(M_, r)) or 0
STATS.update(nreal); STATS['candeeiros_procedurais'] = lamps; log('sinais/postes', dict(nreal), 'cabos', wn, 'candeeiros', lamps)

# ---------------------------------------------------------------- edificios (geometria)
WALLC = [(.93, .92, .88), (.95, .94, .92), (.90, .86, .76), (.88, .80, .66), (.92, .88, .80), (.86, .78, .70), (.80, .83, .84), (.90, .74, .62), (.94, .90, .70), (.70, .70, .68)]
def wall_ring(B, layer, c, y0, y1, col, seed, base):
    c = np.asarray(c); per = 0
    for a, b in zip(c, np.roll(c, -1, 0)):
        L = math.dist(a, b)
        if L < .05: continue
        n = np.array([-(b[1] - a[1]), 0, b[0] - a[0]]) / L
        B[layer].quad((b[0], y0, b[1]), (a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), n, uv=((L, y0 - base), (0, y0 - base), (0, y1 - base), (L, y1 - base)), u2=(L, y1 - base), col=(*col, seed))
def hip(B, g, ye, slope, over, col, seed):
    e_ = Polygon(g.buffer(over, join_style=2, mitre_limit=2.5).exterior); cur_ = e_; y = ye - over * slope; lvl = 0
    B_ = B['telhado']; lo, hi = .1, 25.
    for _ in range(14):
        m_ = (lo + hi) / 2; lo, hi = (m_, hi) if not e_.buffer(-m_, join_style=2).is_empty else (lo, m_)
    R_ = min(lo, 5.5); K = 4 if lo < 5.6 else 3; ds_ = [R_ * (k_ + 1) / K * (.985 if k_ == K - 1 else 1) for k_ in range(K)]; prev = e_; pd = 0
    ext = lambda q, y_: [np.array(x.exterior.coords)[:-1] for x in polys(q)]
    for d_ in ds_:
        nx_ = e_.buffer(-d_, join_style=2, mitre_limit=4)
        ring = prev.difference(nx_) if not nx_.is_empty else prev
        for q in polys(ring):
            v, t_ = tri2d(q)
            if not len(t_): continue
            dd = shapely.distance(e_.boundary, shapely.points(v)); y_ = y + np.minimum(dd, d_) * slope; _roof(B_, v, y_, t_, col, seed)
        prev, pd = nx_, d_
        if nx_.is_empty: break
    for q in polys(prev):
        v, t_ = tri2d(q); 
        if len(t_): _roof(B_, v, np.full(len(v), y + pd * slope), t_, col, seed)
    c = np.array(shapely.geometry.polygon.orient(e_, -1).exterior.coords)[:-1]; fascia(B, c, y, seed)
def fascia(B, c, y, seed):
    wall_ring(B, 'beiral', c, y - .16, y + .02, (.85, .83, .8), seed, y); v, t_ = tri2d(Polygon(c)); B['beiral'].add(np.c_[v[:, 0], np.full(len(v), y - .16), v[:, 1]], (0, -1, 0), v, 0, (.8, .78, .75, 0), up(v, t_)[::-1])
def _roof(B_, v, y_, t_, col, seed):
    t_ = up(v, t_).reshape(-1, 3); p = np.c_[v[:, 0], y_, v[:, 1]]; tp = p[t_]; n = np.cross(tp[:, 2] - tp[:, 0], tp[:, 1] - tp[:, 0]); L = np.linalg.norm(n, axis=1); k_ = L > 1e-6; tp, n = tp[k_], n[k_] / L[k_][:, None]
    n[n[:, 1] < 0] *= -1; d_ = np.c_[n[:, 0], n[:, 2]]; dl = np.linalg.norm(d_, axis=1, keepdims=True); d_ = np.where(dl > .05, d_ / np.maximum(dl, 1e-6), [1, 0])
    along = np.einsum('ijk,ik->ij', tp[:, :, [0, 2]], d_); acr = np.einsum('ijk,ik->ij', tp[:, :, [0, 2]], np.c_[-d_[:, 1], d_[:, 0]])
    B_.add(tp.reshape(-1, 3), np.repeat(n, 3, 0), np.c_[acr.ravel(), along.ravel() * 1.09], 0, (*col, seed), np.arange(len(tp) * 3))
def gable(B, g, mrr, ye, slope, over, col, seed, wcol, base, wl, wseed):
    c = np.array(mrr.exterior.coords)[:-1]; L1, L2 = math.dist(c[0], c[1]), math.dist(c[1], c[2])
    if L1 < L2: c = np.roll(c, -1, 0); L1, L2 = L2, L1
    a = (c[1] - c[0]) / L1; b = (c[3] - c[0]) / L2; ov = over; o_ = c[0] - a * ov - b * ov; LL, WW = L1 + 2 * ov, L2 + 2 * ov; ey = ye - ov * slope; rh = WW / 2 * slope
    p = lambda s_, t_, y_: (o_[0] + a[0] * s_ + b[0] * t_, y_, o_[1] + a[1] * s_ + b[1] * t_)
    for t0, t1 in ((0, WW / 2), (WW, WW / 2)):
        v = np.array([p(0, t0, ey), p(LL, t0, ey), p(LL, t1, ey + rh), p(0, t1, ey + rh)]); _roof(B['metal' if wl == 'nave' else 'telhado'], v[:, [0, 2]], v[:, 1], np.array([0, 1, 2, 0, 2, 3]), col, seed)
        w_ = v[:, [0, 2]]; tt = up(w_, np.array([0, 1, 2, 0, 2, 3]))[::-1]; B['beiral'].add(v - [0, .1, 0], (0, -1, 0), w_, 0, (.8, .78, .75, 0), tt)
    if wl != 'nave': ruas.empena(B, p, LL, WW, ey, rh, seed, col)
    for s_, sg in ((ov, -1), (LL - ov, 1)):   # empenas
        q = np.array([p(s_, ov, ye), p(s_, WW - ov, ye), p(s_, WW / 2, ey + rh - .08)]); n = np.array([a[0] * sg, 0, a[1] * sg])
        f = np.cross(q[2] - q[0], q[1] - q[0]) @ n > 0; B[wl].add(q, n, [(0, ye - base), (L2, ye - base), (L2 / 2, ey + rh - base)], (L2, -1), (*wcol, wseed), [0, 1, 2] if f else [0, 2, 1])
OCUPADO = [paragens.livre(M_, _pf)] if _pf else []
places = load('place'); pk = {}; feitos_ = []; serrao = locais.serrao
CATS = [('cafe', ('caf', 'bar', 'taberna', 'snack', 'esplanada', 'cervejaria')), ('restaurante', ('restaurante', 'churrasq', 'pizz', 'tasca', 'kebab')), ('padaria', ('doçaria', 'padaria', 'pastelaria')), ('mercado', ('mercado', 'mercearia', 'intermarch', 'auchan', 'frut', 'garrafeira')), ('farmacia', ('farm',)), ('posto', ('cepsa', 'bp', 'galp', 'repsol', 'combust')), ('oficina', ('auto', 'pneus', 'bosch')), ('cabeleireiro', ('cabelei', 'barbear')), ('banco', ('banco',))]
for g, p in places:
    if locais.ativo(M_) and name(p) in locais.NOMES:       # None: feito a mao em serrao.py, fora do ponto da fonte
        if locais.NOMES[name(p)]: pk[len(pk)] = (g, *locais.NOMES[name(p)])
        elif g.distance(serrao.CAFE) < 80: feitos_.append(('cafe', serrao.PATIO.centroid))
        continue
    nm = name(p).lower(); ct = str((p.get('categories') or {}).get('primary') or (p.get('taxonomy') or {}).get('primary') or p.get('basic_category') or '').lower()
    for k_, ws in CATS:
        if any((nm == w_ or nm.startswith(w_ + ' ') or (len(w_) > 3 and w_ in nm)) for w_ in ws) or (k_ == 'posto' and 'gas' in ct) or k_ == 'cafe' and 'cafe' in ct: pk[len(pk)] = (g, k_, name(p)); break
bt = STRtree([b[0] for b in bld]); letreiro = {}; shop = {}; pois = []; stations = []
for g, k_, nm in pk.values():
    if not AREA.contains(g): continue
    i = bt.query_nearest(g)[0]; d_ = bld[i][0].distance(g)
    pois.append(dict(t=k_, x=round(g.x, 1), z=round(g.y, 1), b=int(i) if d_ < 30 else -1))
    if k_ == 'posto': stations.append(g)
    elif d_ < 25 and int(i) not in shop:
        shop[int(i)] = k_
        if locais.ativo(M_) and nm in [q[1] for q in locais.NOMES.values() if q]: letreiro[int(i)] = dict(tx=nm, cor=locais.CORES[k_])
pois += [dict(t=k_, x=round(g.x, 1), z=round(g.y, 1), b=-1) for k_, g in feitos_ if AREA.contains(g)]
STATS['comercio_real'] = len(pois); churches = 0; bcol = []; edge_f = fidelidade.Perto([r.g for r in roads if r.cls != 'track']); RALL_D = fidelidade.Perto(fidelidade.Partido(M_, RALL).p); addr_out = []
FRENTES = []
telh = C.Counter()
_via = RALL.buffer(.5); shapely.prepare(_via)
def _gasta(g, p):
    """Os sorteios que esta casa gastava antes de ser trocada por uma feita a mao: as outras ficam com o aspeto que tinham."""
    a = g.area; RNG.random(); cls = (p.get('class') or '') + ' ' + (p.get('subtype') or ''); ch = any(w_ in cls for w_ in ('church', 'chapel', 'religious')) or 'igreja' in name(p).lower(); ind = (a > 420 and (indus.contains(g.centroid) or a > 900) or 'industrial' in cls) and not ch
    h = p.get('height') or (p.get('num_floors') or 0) * 3
    if not h: h = 7.5 if ind else (3.0 if a < 45 else 6.2 if RNG.random() < .62 else 3.4)
    h = float(np.clip(h, 2.4, 40)); RNG.integers(len(WALLC)); RNG.uniform(.72, 1.18); RNG.uniform(.9, 1.15); RNG.uniform(.85, 1.2)
    if ind: RNG.integers(4)
    if not ind and a >= 45 and not ch and h > 3 and RNG.random() < .7: RNG.uniform(-1, 1, 2)
ASPETO = ordem.estados(M_, bld); NUM = ordem.indices(M_, bld)
vistas.prepara(M_, bld)
for i, (g, p) in enumerate(bld):
    if i in ASPETO: RNG.bit_generator.state = ASPETO[i]
    elif p.get('era') and not ASPETO: _gasta(*p['era'])
    if p.get('local'): locais.casa(M_, g, p); continue
    g = shapely.geometry.polygon.orient(g, -1); c = np.array(g.exterior.coords)[:-1]; ty = bil(H, c[:, 0], c[:, 1]); base = float(np.median(ty)); y0 = float(ty.min()) - .8; a = g.area; seed = float(RNG.random())
    cls = (p.get('class') or '') + ' ' + (p.get('subtype') or ''); ch = any(w_ in cls for w_ in ('church', 'chapel', 'religious')) or 'igreja' in name(p).lower()
    ind = (a > 420 and (indus.contains(g.centroid) or a > 900) or 'industrial' in cls) and not ch
    h = p.get('height') or (p.get('num_floors') or 0) * 3
    if not h: h = 7.5 if ind else (3.0 if a < 45 else 6.2 if RNG.random() < .62 else 3.4)
    h = float(np.clip(h, 2.4, 40)); rising = max(0, float(ty.max()) - base) * .5; cx_, cz_ = g.centroid.x, g.centroid.y; B = chunks[cid(cx_, cz_)]
    mrr = g.minimum_rotated_rectangle; mrr = shapely.geometry.polygon.orient(mrr, -1) if mrr.geom_type == 'Polygon' else g; rect = a / max(mrr.area, 1); col = WALLC[int(RNG.integers(len(WALLC)))]; tile = np.array([.71, .47, .37]) * RNG.uniform(.72, 1.18) * [1, RNG.uniform(.9, 1.15), RNG.uniform(.85, 1.2)]
    if p.get('telha') is not None: tile = np.clip(np.array(p['telha']) / 255 * .97, .12, .86)      # cor medida na fotografia aerea
    if rect < .999 and _via.intersects(mrr): rect = min(rect, .7)       # casa recortada junto a rua: o retangulo voltaria a ocupar a faixa
    s_side = min(math.dist(np.array(mrr.exterior.coords)[0], np.array(mrr.exterior.coords)[1]), math.dist(np.array(mrr.exterior.coords)[1], np.array(mrr.exterior.coords)[2]))
    ring = np.array(mrr.exterior.coords)[:-1] if rect > .86 else c; layer = 'nave' if ind else 'fachada'; sh = shop.get(i)
    if ind: col = [(.82, .83, .84), (.70, .73, .76), (.88, .87, .84), (.55, .60, .66)][int(RNG.integers(4))]; col = tuple((p.get('nave') or {}).get('cor', col))
    if ch: col = (.95, .94, .92); layer = 'igreja'; h = max(h, 8)
    small = not ind and a < 45; layer = 'anexo' if small and not ch else layer
    eave = base + rising + (h if ind else h * (.86 if h > 5 else .95) if not small else min(h, 3)); 
    if layer == 'fachada': n_ = max(1, round((eave - base) / 2.95)); eave = base + rising + n_ * 2.95 + .25
    sb = int(seed * 255); PL = None
    if layer == 'fachada':
        PL = ruas.plano_casa(M_, i, ring, sb, n_, sh, edge_f); ruas.paredes(M_, B, ring, y0, eave, PL, base + rising); (col), _, _ = ruas.cor_parede(PL, -2); wseed = (sb + .25) / 255
        if PL['frente'] >= 0: k_ = PL['frente']; FRENTES.append([ruas.Ref(ring[k_], ring[(k_ + 1) % len(ring)], base + rising), eave - base - rising, False])
    else: wall_ring(B, layer, ring, y0, eave, col, seed, base + rising); wseed = seed
    if ind and rect > .8: gable(B, g, mrr, eave, .10, .25, tuple(tile) if p.get('nave_cor') else (.62, .64, .66), seed, col, base + rising, layer, wseed)
    elif ind or a > 700 or (n_ if layer == 'fachada' else 0) >= 4 or seed < .07 and not ch:
        wall_ring(B, layer, ring, eave, eave + .5, col, wseed, eave + 100); v, t_ = tri2d(Polygon(ring)); B['cobertura'].add(np.c_[v[:, 0], np.full(len(v), eave + .06), v[:, 1]], (0, 1, 0), v, 0, (.5, .5, .5, seed), up(v, t_))
    elif rect > .86 and (seed < .45 or ch) and s_side > 2: gable(B, g, mrr, eave, .75 if ch else .40, .15 if ch else .38, tile, seed, col, base + rising, layer, wseed)
    else:
        rs_ = [Polygon(ring)] if rect > .86 else ruas.rectangulos(g, mrr)
        if rs_: telh['exactos'] += 1; [ruas.quatro_aguas(M_, B, q, eave - .012 * k_, .40, .42, tile, seed) for k_, q in enumerate(rs_)]
        else: telh['aproximados'] += 1; hip(B, Polygon(ring), eave, .40, .42, tile, seed)
    if PL and a < 420 and not (a > 700 or n_ >= 4 or seed < .07): ruas.no_telhado(B, g, eave, PL, M_)
    if ch and a > 80 and (a > 260 or 'chapel' not in cls):       # torre sineira (reconstrucao)
        churches += 1; mc = np.array(mrr.exterior.coords)[:-1]; ds_ = [edge_f.distance(Point(q)) for q in mc]; k_ = int(np.argmin(ds_)); q = mc[k_]; ct = np.array([cx_, cz_]); u_ = (mc[(k_ + 1) % 4] - q); v_ = (mc[k_ - 1] - q); u_ = u_ / np.linalg.norm(u_); v_ = v_ / np.linalg.norm(v_); S_ = 3.6; o_ = q - u_ * .3 - v_ * .3
        tr_ = np.array([o_, o_ + u_ * S_, o_ + u_ * S_ + v_ * S_, o_ + v_ * S_]); tp_ = shapely.geometry.polygon.orient(Polygon(tr_), -1); tr_ = np.array(tp_.exterior.coords)[:-1]; yt = eave + 9
        wall_ring(B, 'igreja', tr_, y0, yt, col, seed, base + rising); hip(B, tp_, yt, 1.5, .25, (.45, .44, .43), seed); pois.append(dict(t='igreja', x=round(cx_, 1), z=round(cz_, 1), b=i))
    if not small and not ind and not ch and h > 3 and RNG.random() < .7:    # chamine
        q = np.array(g.representative_point().coords[0]) + RNG.uniform(-1, 1, 2)
        if g.contains(Point(q)): s_ = .38; sq = np.array([q + [-s_, -s_], q + [s_, -s_], q + [s_, s_], q + [-s_, s_]]); sq = np.array(shapely.geometry.polygon.orient(Polygon(sq), -1).exterior.coords)[:-1]; wall_ring(B, 'beiral', sq, eave, eave + 2.6, (.9, .88, .85), seed, eave); B['beiral'].add(np.c_[sq[:, 0], [eave + 2.6] * 4, sq[:, 1]], (0, 1, 0), sq, 0, (.35, .33, .32, 0), up(sq, np.array([0, 1, 2, 0, 2, 3]))); R_ = ruas.Ref(q - [.5, 0], q + [.5, 0], eave + 2.6); [ruas.caixa(B['detalhe'], R_, u_, u_ + .1, 0, .22, o_, o_ + .1, (.75, .72, .68), 0, 'fted') for u_ in (.08, .82) for o_ in (-.42, .32)]; ruas.caixa(B['detalhe'], R_, .02, .98, .22, .30, -.48, .48, (.70, .67, .62), 0, 'ftcbed')
    if sh:
        e_ = [(edge_f.distance(Point((x_ + y_) / 2)), x_, y_) for x_, y_ in zip(ring, np.roll(ring, -1, 0)) if math.dist(x_, y_) > 3.5]
        if e_ and min(e_, key=lambda z_: z_[0])[0] < 25:
            _, x_, y_ = min(e_, key=lambda z_: z_[0]); m_ = (x_ + y_) / 2; n_v = np.array([-(y_ - x_)[1], (y_ - x_)[0]]) / math.dist(x_, y_)
            if sh and not ch: props.append(dict(t='loja', k=sh, x=round(m_[0] + n_v[0] * .12, 2), y=round(min(base + rising + 2.95, eave - .42), 2), z=round(m_[1] + n_v[1] * .12, 2), r=round(math.atan2(n_v[0], n_v[1]), 3), w=round(min(math.dist(x_, y_) - .8, 6), 1), **letreiro.get(i, {})))
    dd = edge_f.distance(g)
    if not small and dd < 60: addr_out.append([round(cx_, 1), round(cz_, 1), 1 if ind else 0])
if ASPETO: RNG.bit_generator.state = ASPETO[-1]
STATS['igrejas'] = churches; STATS['telhados_exactos'], STATS['telhados_aproximados'] = telh['exactos'], telh['aproximados']; log('edificios construidos')
for g in stations:
    s = snap(g, 60)
    if not s or locais.ativo(M_) and locais.referencias.sem_posto(g): continue
    b = at(s[1], s[2]); d_ = np.array([g.x, g.y]) - b; L = np.linalg.norm(d_) + 1e-6; q = b + d_ / L * max(L, s[1].w / 2 + 9); t_ = tang(s[1], s[2])
    if not BB.intersects(Point(q).buffer(4)) and all(math.dist(q, (o['x'], o['z'])) > 40 for o in props if o['t'] == 'posto'): prop('posto', *q, math.atan2(t_[0], t_[1]))

# ---------------------------------------------------------------- muros (reais + reconstruidos junto as casas)
fr_ = unary_union([RALL.buffer(.95), SW.buffer(.3), SEPAR.buffer(.5)] + [corta(r, l.buffer(r.w / 2 + 1.5, quad_segs=5)) for r in roads if r.w < 4.6 for l in r.gp]); 
_cr = unary_union(list(shapely.buffer(shapely.points(junc), 13))); _z = fr_.intersection(_cr.buffer(6)); fr_ = unary_union([fr_, _z.buffer(4, quad_segs=5).buffer(-4, quad_segs=5).intersection(_cr)])       # nas esquinas o muro e cortado em curva, para o carro caber ao virar
fr_ = unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > 260]) for q in polys(fr_)]); TERR = fidelidade.terrenos(M_, bld, roads, fr_); hz = unary_union([b[0].buffer(17, quad_segs=2) for b in bld if 45 < b[0].area < 500] + [q.buffer(.6) for q in TERR.values()]); wl_ = []   # nas vias estreitas os muros recuam 1,5 m
mb = fr_.boundary.intersection(hz).difference(BU.buffer(1.2)).difference(unary_union([RALL.buffer(.4), DECKS.buffer(2)]))
track_b = unary_union([l.buffer(3) for r in roads if r.cls in ('track', 'motorway') for l in r.gp]); mb = shapely.line_merge(mb.difference(track_b)) if mb.geom_type != 'LineString' else mb
small_i = [i for i, b in enumerate(bld) if 45 < b[0].area < 500]; ct_ = cKDTree([(bld[i][0].centroid.x, bld[i][0].centroid.y) for i in small_i]); mlen = 0
MUR = []; MUR_T = None; DEPOIS = []; PORTAO_P = []; ADIAR = True; ORDEM = 1       # os muros automaticos ficam em lista ate muros.fecha
def depois(f): DEPOIS.append(f) if ADIAR else f()
def wall_line(cs, hgt, style, col, thick=.24, passo=2.2, acab=1):       # acab: .5 blocos a vista, .6 muro velho manchado (edificio.gdshader)
    global mlen
    l = LineString(cs)
    if l.length < (.6 if hgt >= muros.BAIXO else 1.2): return
    if hgt >= muros.BAIXO:
        w = muros.Muro(cs, hgt, style, (*col, acab), thick, ORDEM); mlen += l.length; MUR.append(w) if ADIAR else muros.constroi(M_, w); return w
    c = np.array(l.simplify(.05).segmentize(passo).coords); _, nn = frame(c); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; mlen += L_[-1]; a, b = c + nn * thick / 2, c - nn * thick / 2; y = bil(H, c[:, 0], c[:, 1]); B = chunks[cid(*c[len(c) // 2])][style]; col = (*col, acab)
    for i in range(len(c) - 1):
        uv = ((L_[i], 0), (L_[i + 1], 0), (L_[i + 1], hgt), (L_[i], hgt)); n3 = np.array([nn[i][0], 0, nn[i][1]])
        B.quad((b[i][0], y[i] - .4, b[i][1]), (b[i + 1][0], y[i + 1] - .4, b[i + 1][1]), (b[i + 1][0], y[i + 1] + hgt, b[i + 1][1]), (b[i][0], y[i] + hgt, b[i][1]), -n3, uv=uv, col=col)
        B.quad((a[i + 1][0], y[i + 1] - .4, a[i + 1][1]), (a[i][0], y[i] - .4, a[i][1]), (a[i][0], y[i] + hgt, a[i][1]), (a[i + 1][0], y[i + 1] + hgt, a[i + 1][1]), n3, uv=(uv[1], uv[0], uv[3], uv[2]), col=col)
        B.quad((b[i][0], y[i] + hgt, b[i][1]), (b[i + 1][0], y[i + 1] + hgt, b[i + 1][1]), (a[i + 1][0], y[i + 1] + hgt, a[i + 1][1]), (a[i][0], y[i] + hgt, a[i][1]), (0, 1, 0), uv=((L_[i], 0), (L_[i + 1], 0), (L_[i + 1], .3), (L_[i], .3)), col=col)
    for i, sg in ((0, 1), (-1, -1)): B.quad((a[i][0], y[i] - .4, a[i][1]), (b[i][0], y[i] - .4, b[i][1]), (b[i][0], y[i] + hgt, b[i][1]), (a[i][0], y[i] + hgt, a[i][1]), uv=((0, 0), (thick, 0), (thick, hgt), (0, hgt)), col=col)
WV = []; LIMPO = unary_union([natureza.limpo(M_)] + ([locais.limpo(), equipamentos.limpo()] if locais.ativo(M_) else []) + ([ilhas.limpo()] if ilhas.ativo(M_) else [])); mb = mb.difference(LIMPO); FRENTE = []; PATIOS = []; ORDEM = 0; mb = vistas.frente(M_, mb); ORDEM = 1; mb = jardins.frente(M_, mb)       # na zona medida as entradas vem da fotografia
for l in lines(mb):
    if l.length < 3: continue
    s = 0.; ant = None
    while s < l.length - 1:
        q = l.interpolate(s + 3); _, k_ = ct_.query((q.x, q.y)); bi = small_i[k_]; rr = random.Random(NUM[bi] * 7 + 1); e_ = s + rr.uniform(12, 21)
        if rr.random() < .90:
            seg = substring(l, s, min(e_, l.length)); cs = np.array(seg.coords)
            if len(cs) > 1 and cabe(cs, 2):
                st = 'muro_pedra' if rr.random() < .42 else 'muro_reboco'; hg = rr.choice([.75, .9, 1.1, 1.4, 1.7]); w_ = wall_line(cs, hg, st, WALLC[rr.randrange(6)]); WV.append(seg); rx = random.Random(NUM[bi] * 13 + int(s)); ruas.muro(M_, w_, hg, st, rx)
                if ant is not None: ruas.portao(M_, ant, cs[0], hg, rx); STATS['portoes'] = STATS.get('portoes', 0) + 1
                ant = cs[-1]
            else: ant = None
        else: ant = None
        s = e_ + rr.uniform(3.2, 4.4)     # portao
# muros entre vizinhos e ao fundo dos terrenos: sem portoes nem pormenores, no estilo da casa a que pertencem; muitos ficam em cimento, por pintar
_nao = unary_union([BU.buffer(.8), fr_.buffer(.25), track_b, DECKS.buffer(2), LIMPO] + jardins.sem_muro(M_)); _nao = fidelidade.Partido(M_, _nao); _ja = C.defaultdict(list); m1 = mlen; ORDEM = 3; _cel = lambda b: [(i, j) for i in range(int(b[0] // 64), int(b[2] // 64) + 1) for j in range(int(b[1] // 64), int(b[3] // 64) + 1)]
for bi, q in TERR.items():
    rr = random.Random(NUM[bi] * 7 + 1); rr.uniform(12, 21)
    if rr.random() >= .90: continue
    st = 'muro_pedra' if rr.random() < .42 else 'muro_reboco'; rr.choice([1]); hg = rr.choice([1., 1.15, 1.3, 1.45, 1.6]); cor_ = WALLC[rr.randrange(6)] if rr.random() < .6 else rr.choice([(.66, .65, .62), (.58, .57, .54), (.74, .71, .65)]); g_ = q.exterior; g_ = _nao.tira(g_)
    qb = q.bounds; perto = [o for o in {id(o): o for k_ in _cel(qb) for o in _ja[k_]}.values() if o[0][0] < qb[2] and o[0][2] > qb[0] and o[0][1] < qb[3] and o[0][3] > qb[1]]
    if perto: g_ = g_.difference(unary_union([o[1] for o in perto]))
    g_ = (shapely.line_merge(g_) if g_.geom_type == 'MultiLineString' else g_).simplify(2.); g_ = _nao.tira(g_); novo = []       # a divisoria vem aos ziguezagues (meia distancia entre as duas casas): na realidade e uma linha direita
    for l in lines(g_):
        if l.length > (5 if perto else 2.5) and cabe(l.coords, 2): wall_line(np.array(l.coords), hg, st, cor_, .2, 3.4); WV.append(l); novo.append(l)
    if novo: u_ = unary_union(novo).buffer(1.8); o_ = (u_.bounds, u_); [_ja[k_].append(o_) for k_ in _cel(u_.bounds)]
STATS['muros_km_entre_vizinhos'] = round((mlen - m1) / 1000, 1); STATS['muros_km_reconstruidos'] = round(mlen / 1000, 1); m0 = mlen; ORDEM = 2; WR = []; _r3 = fidelidade.Partido(M_, RALL.buffer(.5)); _sm = unary_union(([locais.centro.bairros.eleito.SEM_MURO, locais.centro.bairros.estadio_lobao.SEM_MURO] if locais.ativo(M_) else []) + [locais.centro.bairros.guisande.SEM_MURO, locais.centro.bairros.estadio_canedo.SEM_MURO])       # muros da fonte que ja estao feitos a mao
for g, p in infra:
    if p.get('class') in ('wall', 'city_wall', 'retaining_wall'):
        for l in lines(g if 'Line' in g.geom_type else g.boundary):
            for q in lines(_r3.tira(l.intersection(AREA.buffer(-4)).difference(_sm))): wall_line(np.array(q.coords), 1.5, 'muro_pedra', (.9, .9, .9)); WR.append(q)
for g, p in luse:
    if p.get('class') == 'cemetery' and not (locais.ativo(M_) and g.intersects(equipamentos.CEMITERIO)):
        for q in lines(_r3.tira(g.boundary.intersection(AREA.buffer(-4)))): w_ = wall_line(np.array(q.coords), 2.1, 'muro_reboco', (.96, .95, .93)); WR.append(q); ruas.muro(M_, w_, 2.1, 'muro_reboco', random.Random(3))
STATS['muros_km_reais'] = round((mlen - m0) / 1000, 1); log('muros', round(mlen)); muros.fecha(M_); CALCADA = muros.berma(M_); ntri['berma'] = drape(CALCADA, 'passeio', .036, attr=passeio_attr)
if locais.ativo(M_): locais.exteriores(M_)
if cortes.ativo(M_): cortes.remates(M_)

# ---------------------------------------------------------------- sinais, placas, abrigos, rails e contentores (ruas.py)
MUROS = WV + WR; MUROS_T = fidelidade.Perto(MUROS); equipamentos.exteriores(M_); jardins.exteriores(M_); postes.cabos(M_)
paragens.ajusta(M_, PARAG); STATS['sinais'] = dict(ruas.sinalizacao(M_)); nr_ = ruas.nomes_das_ruas(M_, FRENTES); _dn = C.defaultdict(lambda: 1e9)
for q in nr_: _dn[q[0]] = min(_dn[q[0]], float(np.hypot(*(q[1] - np.array(CFG.get('detalhe_zona', [0, 0])[:2])))))
ln_ = sorted({p['n'] for p in props if p['t'] == 'localidade'}); _cabe = (ruas.AH - 512 - math.ceil(len(ln_) / 4) * 96) // 88 * 12
_dn = set(sorted(_dn, key=_dn.get)[:_cabe]); nr_ = [q for q in nr_ if q[0] in _dn]       # a textura das placas tem lugar para algumas centenas de nomes: ficam os mais perto da zona de detalhe
rn_ = sorted({q[0] for q in nr_})
y0_ = ruas.atlas(ln_, rn_, OUT + '/placas.png'); ruas.placas_rua(M_, nr_, rn_, y0_); ruas.localidades(M_, {n: k for k, n in enumerate(ln_)}); STATS['placas_de_rua'] = len(nr_); STATS['ruas_com_placa'] = len(rn_)
natureza.ativo(M_) and natureza.piscinas(M_); STATS['rails_km'] = ruas.rails(M_); STATS.update(guardas.faz(M_)); STATS.update(ruas.mobiliario(M_)); log('sinais e mobiliario', STATS['sinais'], len(nr_), 'placas', STATS['rails_km'], 'km de rails')
paragens.verifica(M_, PARAG)
if os.environ.get('RUAS_ONDE'): json.dump(ruas.ONDE, open(os.environ['RUAS_ONDE'], 'w'))

# ---------------------------------------------------------------- mapas de superficie e coberto
field = [(g, 1) for g, p in luse if p.get('subtype') == 'agriculture'] + [(g, 1) for g, p in lcov if p.get('subtype') == 'crop'] + jardins.hortas(M_)
f_r = raster([(forest, 1)], 2); d_r = raster(field, 2); d_r[f_r > 0] = 0
mix_r = raster([(LCF, 1)], 2); shrub = raster([(g, 1) for g, p in lcov + land if p.get('subtype') in ('shrub',)], 2)
u_r = raster([(b[0].buffer(5), 1) for b in bld] + [(g, 1) for g, p in luse if p.get('class') in ('industrial', 'retail', 'plaza', 'works', 'cemetery')], 2); f_r[u_r > 0] = 0; d_r[u_r > 0] = 0
NAT = natureza.ativo(M_); SOLO = u_r * .5
if NAT: f_r, SOLO = natureza.chao(M_, f_r > 0, SOLO); f_r = f_r.astype(np.uint8); d_r[(f_r > 0) | (SOLO > .72)] = 0       # medido na fotografia
blur = lambda a, s: (np.clip(ndimage.gaussian_filter(a.astype(np.float32), s), 0, 1) * 255).astype(np.uint8)
road_d = raster([(RALL.buffer(.5), 1)], 2)
Image.fromarray(np.dstack([blur(f_r, 1.6), blur(d_r, 1.2), blur(np.maximum(SOLO, raster([(q.buffer(1.1), 1) for q in OCUPADO], 2) * .5), .5 if NAT else .9), 255 - blur(shrub & ~(f_r > 0), 2.0)]), 'RGBA').save(OUT + '/coberto.png')
sf = raster(([] if NAT else [(forest, 4)]) + [(g, 5) for g, _ in field] + [(CALCADA, 6), (RU[3], 3), (RU[2], 2), (RU[1], 1), (SW, 6), (REB, 1)], 1); sf[(sf == 0) & (f_r.repeat(2, 0).repeat(2, 1) > 0)] = 4; jardins.superficie(M_, sf); sf.astype(np.uint8).tofile(OUT + '/superficie.u8')
inside = na_grelha(RALL); near_r = ndimage.distance_transform_edt(~(inside | na_grelha(SW.buffer(.9)) | na_grelha(CALCADA.buffer(.9)))) * G
Hc = (H + np.where(inside, .03, 0)); Hc.astype('<f4').tofile(OUT + '/alturas.f32')
np.dstack([inside * 255, np.clip(1 - near_r / 7, 0, 1) * 255]).astype(np.uint8).tofile(OUT + '/rebaixo.u8'); STATS['altitude_min_m'], STATS['altitude_max_m'] = round(float(H.min()), 1), round(float(H.max()), 1)

# relevo distante (24 km) para o horizonte
m = 193; a = np.linspace(-12000, 12000, m); XX, ZZ = np.meshgrid(a, a); lo_, la_ = INV.transform(XX + E0, N0 - ZZ); far = ndimage.gaussian_filter(sample_dem(lo_, la_), .7); far.astype('<f4').tofile(OUT + '/horizonte.f32')

# ---------------------------------------------------------------- vegetacao
agua.superficie(M_)
log('vegetacao')
def noise(sig, sd): q = ndimage.gaussian_filter(np.random.default_rng(sd).standard_normal((SIZE // 8, SIZE // 8)), sig); return faixas.alarga(M_, (q - q.mean()) / q.std(), 8, lambda n: ndimage.gaussian_filter(np.random.default_rng(sd + 90).standard_normal(n), sig) / q.std())
longe = ndimage.distance_transform_edt(raster([(BU, 1)], 2) == 0) * 2
if NAT: tx, tz, ts, sc_ = natureza.arvores(M_, f_r > 0, noise(9, 1), longe, d_r > 0, u_r > 0)
else:
    s = 5.6; n = int(SIZE / s); ii, jj = np.meshgrid(np.arange(n), np.arange(n)); x = (ii + .5 + RNG.uniform(-.42, .42, ii.shape)) * s - HALF; z = (jj + .5 + RNG.uniform(-.42, .42, ii.shape)) * s - HALF; x, z = x.ravel(), z.ravel()
    cell = lambda A, r_: A[np.clip(((z - Z0) / r_).astype(int), 0, A.shape[0] - 1), np.clip(((x - X0) / r_).astype(int), 0, A.shape[1] - 1)]
    f_, d_, u_, sr = cell(f_r, 2) > 0, cell(d_r, 2) > 0, cell(u_r, 2) > 0, cell(shrub, 2) > 0; mx = cell(mix_r, 2) > 0; dcas = cell(longe, 2); n1, n2 = cell(noise(9, 1), 8), cell(noise(3, 2), 8); rnd = RNG.random(len(x))
    pf = np.where(f_, np.clip(.62 + .16 * n2, .2, .88), np.where(d_, .012, np.where(mx & (dcas > 45), np.clip(-.10 + .30 * n1, .012, .55), np.where(sr & (dcas > 25), np.clip(.05 + .08 * n2, .01, .3), .014)))); pf = np.where(dcas < 12, 0, pf); keep = (rnd < pf) & ~u_
    bad = raster([(unary_union([l.buffer(r.w / 2 + 2.3) for r in roads for l in r.gp] + [DECKS.buffer(3)]), 1), (BU.buffer(2.8), 1)], 1); keep &= cell(bad, 1) == 0
    r2 = RNG.random(len(x)); sp = np.where(f_, np.where(n1 + (r2 - .5) * .7 > .0, 0, np.where(r2 < .72, 1, 2)), np.where(r2 < .35, 2, np.where(r2 < .5, 1, np.where(r2 < .62, 0, 4))))
    tx, tz, ts = [x[keep]], [z[keep]], [sp[keep]]
    gd = []   # jardins e sebes
    for g, p in bld:
        if g.area < 60 or g.area > 600: continue
        for _ in range(int(RNG.integers(1, 5))):
            q = g.exterior.interpolate(RNG.uniform(0, g.exterior.length)); c = np.array([g.centroid.x, g.centroid.y]); d__ = np.array([q.x, q.y]) - c; q = np.array([q.x, q.y]) + d__ / (np.linalg.norm(d__) + .1) * RNG.uniform(3.4, 8)
            i, j = int(q[1] - Z0), int(q[0] - X0)
            if 0 <= i < LZ and 0 <= j < LX and not bad[i, j]: gd.append((*q, 3 if RNG.random() < .7 else 4))
    gd = np.array(gd); tx, tz, ts = np.r_[tx[0], gd[:, 0]], np.r_[tz[0], gd[:, 1]], np.r_[ts[0], gd[:, 2]].astype(int); sc_ = None
sc = np.clip(RNG.normal(1, .2, len(tx)), .55, 1.6) if sc_ is None else sc_; wt_ = cKDTree(np.concatenate([np.array(q.segmentize(1).coords) for q in WV])) if WV else None
if wt_: k_ = wt_.query(np.c_[tx, tz])[0] > (.45 if NAT else .8); tx, tz, ts, sc = tx[k_], tz[k_], ts[k_], sc[k_]
ty = bil(H, tx, tz) - .08; ry = RNG.uniform(0, 2 * math.pi, len(tx)); STATS['arvores_e_arbustos'] = len(tx)
if OCUPADO: k_ = ~shapely.contains_xy(unary_union([q.buffer(1) for q in OCUPADO] + [q.buffer(.3) for q in PATIOS]), tx, tz); tx, ty, tz, sc, ry, ts = (q[k_] for q in (tx, ty, tz, sc, ry, ts))
if locais.ativo(M_):
    k_ = ~shapely.contains_xy(LIMPO, tx, tz) & vistas.sem_mata(M_, tx, tz, ts); tx, ty, tz, sc, ry, ts = (q[k_] for q in (tx, ty, tz, sc, ry, ts)); a_ = np.concatenate([locais.arvores(M_)] + ([ilhas.arvores(M_)] if ilhas.ativo(M_) else []) + [jardins.arvores(M_)])
    tx, tz, ts, sc = (np.r_[q, a_[:, k]] for q, k in ((tx, 0), (tz, 1), (ts, 2), (sc, 3))); ty = np.r_[ty, bil(H, a_[:, 0], a_[:, 1]) - .05]; ry = np.r_[ry, np.arange(len(a_)) * 1.7]
# nenhum tronco em cima do alcatrao: as arvores da berma passam para fora da borda; se nao houver lugar entre a borda e o muro, saem
_pt = shapely.points(tx, tz); _tr = []      # borda do alcatrao em trocos curtos com indice: sobre a borda inteira do mapa isto levava mais de 10 minutos
for q in shapely.get_parts(RALL.boundary): c = shapely.get_coordinates(q); _tr += [LineString(c[k:k + 17]) for k in range(0, len(c) - 1, 16)]
_bt = shapely.STRtree(_tr); shapely.prepare(RALL); _na = np.union1d(np.nonzero(shapely.contains(RALL, _pt))[0], np.unique(_bt.query(_pt, 'dwithin', .6)[0])); _nt = _bt.nearest(_pt[_na]); _fica = np.ones(len(tx), bool); _obst = shapely.STRtree([q for q in (*WV, *WR, *polys(BU)) if not q.is_empty]); STATS['arvores_tiradas_da_estrada'] = STATS['arvores_desviadas_da_estrada'] = 0
for i, _l in zip(_na, _nt):
    e = _tr[_l].interpolate(_tr[_l].project(_pt[i])); q = np.array([e.x - tx[i], e.y - tz[i]]) * (1 if RALL.contains(_pt[i]) else -1); d = np.linalg.norm(q); q = np.array([e.x, e.y]) + q / max(d, 1e-6) * .9; pq = Point(q)
    if .01 < d < 2.5 and not RALL.contains(pq) and not len(_bt.query(pq, 'dwithin', .6)) and not len(_obst.query(pq, 'dwithin', .7)): tx[i], tz[i] = q; ty[i] = float(bil(H, *q)) - .08; STATS['arvores_desviadas_da_estrada'] += 1
    else: _fica[i] = False; STATS['arvores_tiradas_da_estrada'] += 1
tx, ty, tz, sc, ry, ts = (q[_fica] for q in (tx, ty, tz, sc, ry, ts))
ci = ((tx + HALF) // CH).astype(int), ((tz + HALF) // CH).astype(int)

# ---------------------------------------------------------------- tampas de saneamento
for r in roads:
    if r.surf == 1 and r.cls in ('primary', 'secondary', 'tertiary', 'residential') and not r.link:
        for s_ in np.arange(12 + int(r.id[:2], 16) % 20, r.L - 5, 43):
            q = at(r, s_) + np.array([-tang(r, s_)[1], tang(r, s_)[0]]) * r.w * .22
            if np.interp(s_, r.t, r.deck.astype(float)) > 0 or not cabe(q, 4) or not UP.contains(Point(q)): continue
            a_ = np.linspace(0, 2 * math.pi, 15)[:-1]; v = np.r_[[q], q + np.c_[np.cos(a_), np.sin(a_)] * .34]; t_ = np.array([[0, k_ + 1, (k_ + 1) % 14 + 1] for k_ in range(14)]).ravel()
            chunks[cid(*q)]['tampas'].add(np.c_[v[:, 0], bil(H, v[:, 0], v[:, 1]) + .043, v[:, 1]], (0, 1, 0), v - q, 0, (1, 1, 1, 1), up(v, t_))

# ---------------------------------------------------------------- escrita
tot = C.Counter(); size = 0; sel = sp = None
for cx, cz in sorted(BLOCOS):       # os da faixa a poente ou a norte tem numeros negativos
    if True:
        k_ = (ci[0] == cx) & (ci[1] == cz); hdr = dict(s=[], arv=int(k_.sum())); body = b''; ox, oz = cx * CH - HALF + CH / 2, cz * CH - HALF + CH / 2
        for lay, b in sorted(chunks.get((cx, cz), {}).items()):
            if not b.k: continue
            p_ = np.concatenate(b.p).copy(); p_[:, 0] -= ox; p_[:, 2] -= oz; col_ = np.concatenate(b.c); ix_ = np.concatenate(b.i)
            arr = [p_.astype('<f4'), np.concatenate(b.n).astype('<f4'), np.concatenate(b.u).astype('<f4'), np.concatenate(b.u2).astype('<f4'), np.clip(col_, 0, 1).astype('<f4'), ix_.astype('<i4')]
            hdr['s'].append([lay, b.k, len(ix_)]); body += b''.join(q.tobytes() for q in arr); tot[lay] += len(ix_) // 3
        body += np.c_[tx[k_] - ox, ty[k_], tz[k_] - oz, ry[k_], sc[k_], ts[k_]].astype('<f4').tobytes()
        hj = json.dumps(hdr).encode(); hj += b' ' * (-len(hj) % 4); raw = struct.pack('<i', len(hj)) + hj + body; z_ = gzip.compress(raw, 6, mtime=0); size += len(z_)
        open(f'{OUT}/blocos/{cx}_{cz}.bin', 'wb').write(struct.pack('<i', len(raw)) + z_)
STATS['triangulos'] = dict(tot); log('blocos', round(size / 1e6, 1), 'MB', dict(tot))
rj = [dict(c=r.cls, n=r.name, w=r.w, v=r.speed, o=int(r.oneway), s=r.surf, l=int(r.link), a=int(r.v[0]), b=int(r.v[-1]), k=[int(r.v[int(np.argmin(abs(r.t - q * r.L)))]) for q in sorted(r.fix)], p=[[round(float(a), 1), round(float(h), 1), round(float(b), 1)] for (a, b), h in zip(r.xz[::1], r.h)], **(dict(f=round((r.nf - .5) * 3.75 - float(np.median(r.A)), 2), nf=r.nf) if hasattr(r, 'nf') else {})) for r in roads if r.g.intersects(AREA) and not hasattr(r, 'fechada')]
if locais.ativo(M_): locais.centro.contorna_cruzeiro(rj)
json.dump(rj, open(OUT + '/estradas.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
# ponto de partida: na via da direita da estrada indicada
sp_ = FWD.transform(*CFG['partida_lonlat']); sn = snap(Point(sp_[0] - E0, N0 - sp_[1]), 150); r, s0 = sn[1], np.clip(sn[2], 8, sn[1].L - 8); t_ = tang(r, s0); q = at(r, s0) + np.array([-t_[1], t_[0]]) * r.w / 4
loc = [dict(n=name(p), x=round(g.x), z=round(g.y), c=p.get('class')) for g, p in load('division') if p.get('subtype') == 'locality']
json.dump(dict(nome=CFG['nome'], rio=getattr(M_, 'RIO', []), rios=getattr(M_, 'RIOS', []), tamanho=SIZE, origem=[X0, Z0], medida=[LX, LZ], faixas=[list(f) for f in FAIXAS], grelha=G, bloco=CH, origem_epsg3763=[E0, N0], partida=[round(float(q[0]), 2), round(float(bil(H, *q)) + .5, 2), round(float(q[1]), 2), round(math.atan2(-t_[0], -t_[1]), 4)], localidades=loc, adereços=props, pontos=pois, moradas=addr_out, locais_jogo=getattr(M_, 'LOCAIS_JOGO', []), ilhas=ilhas.lista() if ilhas.ativo(M_) else [], atribuicao=CFG['atribuicao']), open(OUT + '/mapa.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(STATS, open(OUT + '/estatisticas.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# minimapa
f = 2048 / SIZE; M = round(LX * f), round(LZ * f); im = Image.new('RGB', M, (52, 58, 52)); dr = ImageDraw.Draw(im); q = lambda c: [((a - X0) * f, (b - Z0) * f) for a, b in np.asarray(c)]
im.paste((40, 62, 44), mask=Image.fromarray(f_r * 255).resize(M)); im.paste((74, 76, 52), mask=Image.fromarray(d_r * 255).resize(M))
agua.pinta(dr, q, (38, 62, 84))
for g, _ in bld: dr.polygon(q(g.exterior.coords), fill=(104, 104, 108))
RC = dict(motorway=(92, 142, 220), primary=(240, 190, 90), secondary=(232, 210, 130), tertiary=(226, 226, 214), track=(120, 104, 80))
for r in sorted((r for r in roads if not hasattr(r, 'fechada')), key=lambda r: r.w): dr.line(q(r.xz), fill=RC.get(r.cls, (176, 178, 180)), width=max(2, int(r.w * f * 1.35)), joint='curve')
im.save(OUT + '/minimapa.png')
# mapa grande (menu): fundo com relevo sombreado, floresta, campos e edificios; as ruas sao desenhadas pelo jogo
f = 4096 / SIZE; M = round(LX * f), round(LZ * f); gy, gx = np.gradient(ndimage.gaussian_filter(H, 1.5), 2.0); luz = np.clip((1 + (gx * .55 + gy * .55) * 2.2) / np.sqrt(1 + gx ** 2 + gy ** 2), .55, 1.45); luz = np.asarray(Image.fromarray(luz.astype(np.float32)).resize(M, Image.BICUBIC))
ar = np.zeros((M[1], M[0], 3), np.float32) + (46, 54, 58); mk = lambda m: ndimage.gaussian_filter(np.asarray(Image.fromarray(m * 255).resize(M, Image.BILINEAR), np.float32) / 255, 2)[..., None]; ar += mk(f_r) * (np.array((31, 58, 52)) - ar); ar += mk(d_r) * (np.array((62, 66, 54)) - ar); ar *= luz[..., None]
im = Image.fromarray(np.clip(ar, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); agua.pinta(dr, q, (34, 60, 86))
for g, _ in bld: c_ = np.array(q(g.exterior.coords)); dr.polygon([tuple(v) for v in c_ + 2], fill=(26, 31, 35))
for g, _ in bld: dr.polygon(q(g.exterior.coords), fill=(106, 114, 122))
faixas.recorta(M_, im, f).save(OUT + '/mapa_grande.png'); import sitios, volta; sitios.escreve(M_, snap, at); volta.faz(CFG, BASE, OUT)
if 'vila_maior' in str(OUT): import portas; portas.fazer(OUT)
log('pronto', json.dumps(STATS, ensure_ascii=False)); sys.stdout.flush()
os.execv(sys.executable, [sys.executable, '-B', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'povoar.py'), str(OUT)])      # no fim: le o mapa pronto e os caminhos das portas. Toma o lugar deste programa, que tem 10 GB ocupados: com os dois ao mesmo tempo faltava memoria
