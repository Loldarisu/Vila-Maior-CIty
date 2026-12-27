"""Casas e muros da frente como sao na realidade, nas ruas de Vila Maior que ainda tinham aspeto sorteado. Pedido pelo dono do projeto a 27/12/2026. Chamado por build_map.py.
Real: sitio e planta (Ortofotos 2021 da DGT). Visto no Street View, so como referencia e sem copiar nada: numero de pisos, cor, material, tipo de muro, grade e portao. Estimado: alturas, tons e o sitio exato onde um muro muda.
Os dados estao em dados/medidas/vistas.json: 'casas' [x, z, {cor, mat, pisos, garagem, porta, varanda, ...}] e 'muros' [[x, z], [x, z], {tipo, h, cor, topo, ferro}]. Uma casa e escolhida pelo ponto la dentro; um muro segue a linha da frente da rua entre os dois pontos ('nada' tira o muro sorteado). 'recua' [x, z, d] afasta a fachada d metros da berma, onde a planta da fonte trazia o jardim. 'passeios' [rua, lado, [x0, z0, x1, z1]]: lado 1 e a direita de quem segue a rua pela ordem dos dados. 'novas' [poligono, cor do telhado]: casas que faltavam. 'sem_mata': poligonos de quintais onde nao ha pinheiros nem eucaliptos."""
import math, random
import numpy as np, shapely
from shapely.geometry import LineString, Point
import fidelidade
from ruas import Ref, caixa, face, sorte, vaos
from referencias import X, dentro
CORES = ('salmao', 'creme', 'laranja', 'cimento', 'azulado', 'branco', 'amarelo', 'rosa', 'torrado', 'verde', 'castanho', 'sujo', 'antracite', 'bordeus', 'mostarda', 'azul')       # pela ordem de PAL2 em casa.gdshader
RGB = dict(salmao=(.88, .66, .54), creme=(.90, .84, .64), laranja=(.84, .47, .22), cimento=(.56, .55, .52), azulado=(.52, .55, .60), branco=(.93, .93, .91), amarelo=(.88, .74, .36), rosa=(.78, .56, .48), torrado=(.82, .72, .54), verde=(.68, .76, .60), castanho=(.42, .31, .24), sujo=(.74, .72, .67), antracite=(.17, .18, .19), bordeus=(.42, .13, .10), mostarda=(.68, .57, .30), azul=(.60, .72, .82), pedra=(.86, .82, .76), xisto=(.55, .47, .38))
FERRO = dict(preto=(.045, .045, .05), branco=(.80, .80, .78), verde=(.06, .20, .12), vermelho=(.36, .06, .06), castanho=(.24, .10, .05), cinza=(.30, .31, .33), antracite=(.10, .105, .11), ferrugem=(.24, .13, .08), azul=(.05, .09, .20), creme=(.70, .64, .50))
MAT = dict(reboco=0, pedra=1, azulejo=2, dois=3, tijolo=4, moderna=5)
AZUL = dict(azul=0, verde=1, ocre=2, grena=3, petroleo=4, cinza=5, mel=6, marinho=7)
def dados(m): return fidelidade.medidas(m, 'vistas') if m.CFG.get('locais_a_mao') else {}
def recua(m, bld):
    d = dados(m)
    if not d: return
    bld += [[shapely.geometry.polygon.orient(shapely.Polygon(q), -1), {'medida': True, 'telha': c}] for q, c in d.get('novas', []) if np.abs(q).max() < m.HALF - 30]       # casas da fotografia que faltavam: no fim, para nao mexer nas outras
    d = d.get('recua', [])
    T = shapely.STRtree([b[0] for b in bld]); n = 0
    for x, z, k in d:
        for i in T.query(Point(x, z), predicate='intersects'):
            if bld[i][1].get('local'): continue
            g = bld[i][0]; v = shapely.union_all([r.g.buffer(r.w / 2 + k) for r in m.roads if r.g.length > .1 and r.g.distance(g) < r.w / 2 + k])
            q = max(m.polys(g.difference(v).simplify(.3)), key=lambda q: q.area, default=None)
            if q is not None and q.area > .5 * g.area: bld[i][0] = shapely.geometry.polygon.orient(shapely.Polygon(q.exterior), -1 if not g.exterior.is_ccw else 1); n += 1
    m.STATS['casas_recuadas'] = n
def passeios(m):
    d = dados(m); o = []
    for rua, lado, b in (d.get('passeios', []) if d else []):
        for r in m.roads:
            if r.name == rua and r.g.length > 1 and r.g.intersects(q := shapely.box(*b)): l = r.g.intersection(q); o += [k.buffer(lado * (r.w / 2 + 1.55), single_sided=True).difference(r.g.buffer(r.w / 2)) for k in m.lines(l)]
    return shapely.union_all(o)
def sem_mata(m, tx, tz, ts):
    d = dados(m); q = d.get('sem_mata') if d else None
    return ~((ts < 2) & shapely.contains_xy(shapely.union_all([shapely.Polygon(p) for p in q]), tx, tz)) if q else np.ones(len(tx), bool)
def prepara(m, bld):
    """Marca as casas antes de serem construidas. Nao mexe na ordem da lista: o aspeto das outras depende dela."""
    d = dados(m); m.VISTAS = {}; n = 0
    if not d: return
    T = shapely.STRtree([b[0] for b in bld])
    for x, z, q in d['casas']:
        k = [i for i in T.query(Point(x, z), predicate='intersects') if not bld[i][1].get('local')]
        if not k:
            if max(abs(x), abs(z)) < m.HALF - 30: m.log('vistas: nao ha casa em', x, z)
            continue
        i = int(min(k, key=lambda i: bld[i][0].area)); m.VISTAS[i] = q; n += 1
        if q.get('pisos'): bld[i][1]['height'] = 3.4 if q['pisos'] == 1 else q['pisos'] * 3.1 + .4
    m.STATS['casas_vistas'] = n
    for x, z, q in d.get('naves', []):        # pavilhoes: cor da chapa, faixa de cima e painel dos escritorios
        k = [i for i in T.query(Point(x, z), predicate='intersects') if not bld[i][1].get('local')]
        if k: bld[int(min(k, key=lambda i: bld[i][0].area))][1]['nave'] = q
        elif max(abs(x), abs(z)) < m.HALF - 30: m.log('vistas: nao ha pavilhao em', x, z)
def _numero(q, s):
    """O numero da casa decide molduras de granito, soco, cunhais e a cor do azulejo: procura o mais perto do que saiu que de o que se viu."""
    def serve(k): return (q.get('moldura') is None or (sorte(k, 0, 0, 2) < .7) == q['moldura']) and (q.get('soco') is None or (sorte(k, 0, 0, 4) < .62) == q['soco']) and (not q.get('mat') in ('reboco', 'azulejo', None) or (sorte(k, 0, 0, 3) < .42) == q.get('cunhal', False)) and (q.get('azulejo') is None or (k // 3) % 8 == AZUL[q['azulejo']]) and sorte(k, 0, 0, 7) >= .35
    v = [k for k in range(3, 252) if serve(k)]; return min(v, key=lambda k: abs(k - s)) if v else s
def plano(m, i, p):
    """Troca no plano sorteado o que se viu; o resto fica."""
    q = getattr(m, 'VISTAS', {}).get(i)
    if not q: return p
    p['mat'] = MAT[q.get('mat', 'reboco')]; p['pal'] = CORES.index(q['cor']) + 128 if q.get('cor') else p['pal']; p['sb'] = _numero(q, p['sb']); fr = p['frente']; nb = vaos(p['L'][fr]) if fr >= 0 else 0
    if 'garagem' in q: p['garagem'] = min(nb, q['garagem'])
    if 'porta' in q: p['porta'] = min(nb, q['porta'])
    if p['porta'] == p['garagem'] and nb > 1 and p['porta']: p['porta'] = p['garagem'] % nb + 1
    if 'varanda' in q: a, k = q['varanda']; p['v0'], p['vn'] = (min(a, nb), max(0, min(k, nb - a))) if p['n'] > 1 else (0, 0)
    if 'ferro' in q: p['ferro'] = FERRO[q['ferro']]
    if 'guarda' in q: p['guarda'] = q['guarda']
    return p
def frente(m, mb):
    """Constroi os muros vistos e tira essa parte da linha da frente, para nao sair la outro sorteado."""
    d = dados(m); feitos = []; km = 0.
    if not d: return mb
    L = [l for q in m.polys(m.fr_) for l in (q.exterior, *q.interiors)]; T = shapely.STRtree(L); casas = m.BU.buffer(.25); via = m.RALL.buffer(.4)
    for a, b, q in d['muros']:
        A, B = Point(a), Point(b)
        if max(abs(v) for v in (*a, *b)) > m.HALF - 12: continue
        k = [i for i in T.query(A.buffer(5), 'intersects') if L[i].distance(B) < 5]
        if not k: m.log('vistas: muro sem frente', a, b); continue
        l = L[min(k, key=lambda i: L[i].distance(A) + L[i].distance(B))]; s, t = sorted((l.project(A), l.project(B)))
        g = m.substring(l, s, t) if t - s <= l.length / 2 else shapely.line_merge(shapely.union_all([m.substring(l, t, l.length), m.substring(l, 0, s)]))
        g = LineString([a, b]) if g.length > 1.35 * math.dist(a, b) + 3 else g.simplify(.12); feitos.append(g.buffer(1.4, cap_style=2))
        if q['tipo'] == 'nada': continue
        rr = random.Random(int(abs(a[0] * 7 + a[1] * 3)))
        for l in m.lines(g.difference(casas).difference(via)):
            if l.length < .7: continue
            km += l.length; c = l.interpolate(.5, normalized=True); m.FRENTE.append((l, q['h'], m.small_i[m.ct_.query((c.x, c.y))[1]])); (_portao if q['tipo'] == 'portao' else _muro)(m, l, q, rr)
    m.STATS['muros_vistos_m'] = round(km); return mb.difference(shapely.union_all(feitos)) if feitos else mb
def _alto(m, c, e): return m.bil(m.H, c[:, 0], c[:, 1]) + e
def _muro(m, l, q, rr):
    c = np.array(l.coords); h = q['h']; m.wall_line(c, h, 'muro_pedra' if q['tipo'] == 'pedra' else 'muro_reboco', RGB[q.get('cor', 'cimento')], .24); m.WV.append(l)
    c = np.array(l.segmentize(2.2).coords); _, nn = m.frame(c); y = _alto(m, c, h); B = m.chunks[m.cid(*c[len(c) // 2])]; cap = q.get('capa', q['tipo'] != 'pedra'); s = 0.
    p = lambda i, o, v: (c[i][0] + nn[i][0] * o, y[i] + v, c[i][1] + nn[i][1] * o); topo = q.get('topo'); ht = q.get('ht', .8); fer = FERRO[q.get('ferro', 'preto')]
    for i in range(len(c) - 1):
        k = math.dist(c[i], c[i + 1]); n3 = np.array([nn[i][0], 0, nn[i][1]]); D = B['detalhe']
        if cap and m.detalhado(*c[0]): [face(D, v, n, (.60, .58, .54, 0)) for v, n in (((p(i, -.15, .05), p(i + 1, -.15, .05), p(i + 1, .15, .05), p(i, .15, .05)), (0, 1, 0)), ((p(i, .15, -.03), p(i + 1, .15, -.03), p(i + 1, .15, .05), p(i, .15, .05)), n3), ((p(i, -.15, -.03), p(i + 1, -.15, -.03), p(i + 1, -.15, .05), p(i, -.15, .05)), -n3))]
        if topo == 'grade': face(B['gradil'], (p(i, 0, .05), p(i + 1, 0, .05), p(i + 1, 0, ht), p(i, 0, ht)), (nn[i][0], 0, nn[i][1]), (*fer, 1), ((s, 0), (s + k, 0), (s + k, 1), (s, 1)))
        elif topo == 'chapa': [face(B['chapa'], (p(i, 0, .05), p(i + 1, 0, .05), p(i + 1, 0, ht), p(i, 0, ht)), n3 * v, (*fer, .1), ((s, 0), (s + k, 0), (s + k, ht), (s, ht))) for v in (1, -1)]
        s += k
def _portao(m, l, q, rr):
    """Portao fechado, em chapa ou em grade, entre dois pilares."""
    a, b = np.array(l.coords[0]), np.array(l.coords[-1]); L = math.dist(a, b); r = Ref(a, b, 0); ya, yb = _alto(m, np.array([a, b]), 0); B = m.chunks[m.cid(*((a + b) / 2))]; h = q['h']; fer = FERRO[q.get('ferro', 'preto')]; pil = RGB[q.get('cor', 'cimento')]; u = min(.34, L / 6); d = (b - a) / L
    for o, y in ((0, ya), (L - u, yb)): caixa(B['detalhe'], Ref(a, b, y), o, o + u, -.5, h + .1, -.16, .16, pil, 0, 'ftced')
    n3 = np.array([-d[1], 0, d[0]]); nf = max(1, round((L - 2 * u) / 2.1)); w = (L - 2 * u) / nf
    for i in range(nf):
        e0, e1 = u + w * i + .02, u + w * (i + 1) - .02; y0, y1 = (float(np.interp(e, (0, L), (ya, yb))) for e in (e0, e1)); v = [(*(a + d * e), y) for e, y in ((e0, y0), (e1, y1))]; g = [(v[0][0], y0 + .06, v[0][1]), (v[1][0], y1 + .06, v[1][1]), (v[1][0], y1 + h, v[1][1]), (v[0][0], y0 + h, v[0][1])]
        if q.get('grade'): face(B['gradil'], g, n3, (*fer, 1), ((0, 0), (w, 0), (w, 1), (0, 1)))
        else: [face(B['chapa'], g, n3 * s, (*fer, .1), ((0, 0), (w, 0), (w, h), (0, h))) for s in (1, -1)]
