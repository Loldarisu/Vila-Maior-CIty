"""Roulotte 'O Bar dos Costinhas', na berma larga da N223 (Avenida da Liberdade), em Giao. Chamado por bairros.py.
Visto na captura do dono do projeto e no local: roulotte branca com faixa laranja, berma em alcatrao, muro baixo em blocos e o campo ceifado por tras. O sitio foi tirado de duas vistas da rua; as medidas sao aproximadas."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString
from referencias import X, _placa, dentro
from ruas import Ref, caixa, face, tubo
from gassamar import lado, murete
from bar75 import _y

EIXO = X((-1422.8, 1545), (-1428.2, 1559.5), (-1433.5, 1573.7), (-1439., 1587.9)); T = (EIXO[-1] - EIXO[0]) / math.dist(EIXO[0], EIXO[-1]); N = np.array([T[1], -T[0]]); N = N if N[0] > 0 else -N      # T: para sul; N: para nascente
Q = lambda u, o: EIXO[0] + T * u + N * o                    # u ao longo da berma, o a partir do eixo
BERMA = Polygon([Q(3, 4.), Q(6, 8.4), Q(42, 8.4), Q(46, 4.)]); BR, LJ, CZ, PT = (.90, .90, .88), (.93, .56, .06), (.62, .63, .64), (.06, .06, .07)
NOMES = ()
def feito(m): return dentro(m, BERMA.buffer(5))
def estradas(m, roads): pass
def pavimento(m):
    if feito(m): m.RU[1] = shapely.union_all([m.RU[1], BERMA])
def passeios(m): return Polygon()
def limpo(): return Polygon([Q(0, 5.4), Q(0, 13), Q(48, 13), Q(48, 5.4)])
def edificios(m, bld): pass
def relevo(m):
    if not feito(m): return
    i = shapely.contains_xy(BERMA.buffer(1.5), m.X, m.Z)
    for a, b in zip(*np.nonzero(i)):       # a berma fica a altura da estrada ao lado
        p = np.array([m.X[a, b], m.Z[a, b]]); u = (p - EIXO[0]) @ T; m.H[a, b] = float(m.bil(m.H, *(Q(u, 3.6)))) - .02
def casa(m, g, qual): pass
def exteriores(m, CHAO=None):
    if not feito(m): return
    c = Q(21, 6.9); y = _y(m, c) + .05; B = m.chunks[m.cid(*c)]; D = B['detalhe']; r = lado(c - T * 2.15, c + T * 2.15, y, -N); L = r.L; C = lambda *a, cor=BR, b=.2, f='fctbed': caixa(D, r, *a, cor, b, f)      # a frente vira-se para a estrada
    caixa(B['chapa'], r, 0, L, .55, 2.75, -2.0, 0, BR, .2, 'fctbed'); C(-.06, L + .06, 2.75, 2.83, -2.08, .10, cor=(.80, .80, .78)); C(0, L, 2.32, 2.75, 0, .05, cor=LJ, f='fcbed'); _placa(m, *r.p(L / 2, 2.53, .0), r.n, L - 1.1, .30, 'O BAR dos COSTINHAS', LJ, (.10, .07, .04))
    for a, b in ((.06, L / 2 - .03), (L / 2 + .03, L - .06)): C(a, b, 1.30, 2.26, 0, .03, cor=(.86, .86, .84), f='fcbed'); C(a, b, 1.18, 1.27, 0, .05, cor=CZ, f='fcbed'); [C(u, u + .06, 1.10, 1.2, .03, .06, cor=PT, f='fcb') for u in np.linspace(a + .1, b - .16, 4)]      # janelas fechadas e dobradicas
    C(0, L, .50, .57, -2.0, .02, cor=CZ); C(L - .45, L - .15, .72, .92, 0, .02, cor=(.70, .70, .68), f='f')
    for o in (-.18, -1.98): k = np.arange(13) * math.pi / 6; w = lambda R, i, z: r.p(L * .60 + R * math.cos(k[i]), .32 + R * math.sin(k[i]), z); [[face(D, [w(.32, 0, o + z), w(.32, i, o + z), w(.32, i + 1, o + z), w(.32, i + 2, o + z)], r.d3(0, 0, s), (*PT, .1)) for i in range(1, 11, 2)] for z, s in ((.16, 1), (0, -1))]; [face(D, [w(.32, i, o), w(.32, i + 1, o), w(.32, i + 1, o + .16), w(.32, i, o + .16)], r.d3(math.cos(k[i]), math.sin(k[i]), 0), (*PT, .1)) for i in range(12)]; [face(D, [w(.17, 0, o + z), w(.17, i, o + z), w(.17, i + 1, o + z), w(.17, i + 2, o + z)], r.d3(0, 0, s), (*CZ, .4)) for i in range(1, 11, 2) for z, s in ((.165, 1), (-.005, -1))]
    C(L * .6 - .5, L * .6 + .5, .60, .72, 0, .06, cor=CZ, f='fcbed')
    for z in (-1.45, -.55): p, q = np.array(r.p(0, .52, z)), np.array(r.p(-1.35, .52, -1.)); s = np.array([0, .08, 0]); w = np.cross(q - p, s); [face(D, [p, q, q + s, p + s], w * g, (*CZ, .4)) for g in (1, -1)]
    C(-1.6, -1.25, .50, .62, -1.06, -.94, cor=PT); p = r.p(-1.15, 0, -1.); tubo(D, p[0], p[2], y, y + .75, .03, CZ, .4, 6); [C(u, u + .2, 0, .5, z, z + .2, cor=(.55, .52, .47)) for u in (.15, L - .4) for z in (-1.9, -.3)]
    # porta do lado da lanca
    e = Ref(np.array(r.p(0, 0, -2.))[[0, 2]], np.array(r.p(0, 0, 0))[[0, 2]], y); e = e if e.n @ r.t < 0 else Ref(np.array(r.p(0, 0, 0))[[0, 2]], np.array(r.p(0, 0, -2.))[[0, 2]], y); caixa(D, e, .6, 1.4, .62, 2.55, 0, .03, (.84, .84, .82), .2, 'fcbed'); caixa(D, e, 1.28, 1.33, 1.5, 1.7, .03, .07, PT, .3)
    # muro baixo em blocos de cimento por tras, com falhas
    for a, b, h in ((4, 13, .5), (13, 24, .62), (24.6, 37, .55), (37, 45, .45)):
        c = np.array(LineString([Q(a, 9.2), Q(b, 9.2)]).segmentize(3).coords); Y = m.muros.rua(m, c); [murete(m, p, q, min(_y(m, p), _y(m, q)) - .5, Y(p) + h, Y(q) + h, (.50, .49, .46), .2) for p, q in zip(c[:-1], c[1:])]
    q = Q(32, 6.8); m.props.append(dict(t='carro', x=round(float(q[0]), 2), y=round(_y(m, q) + .05, 2), z=round(float(q[1]), 2), r=round(math.atan2(-T[0], -T[1]), 3), mod=2)); m.OCUPADO.append(BERMA)
def relvados(m): return []
def arvores(m): return []
