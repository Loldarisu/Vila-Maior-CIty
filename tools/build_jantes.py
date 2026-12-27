"""Jantes da garagem, desenhadas de raiz: python tools/build_jantes.py jogo/carros/jantes/jantes.glb
Cada modelo e um recorte 2D (shapely) com espessura, arestas boleadas e concavidade. Unidades: raio do aro = 1;
o eixo da roda e o X, a borda de fora fica em x = 0 e os raios cabem em x de -0.22 a 0. O jogo (jantes.gd) ajusta a escala a cada carro.
Materiais: aro (lados e barril), aro_face (frente), aro_aba (borda), aro_tampa (centro), aro_porca (parafusos)."""
import math
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from shapely import contains_xy, distance, points
from shapely.affinity import rotate
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

BORDA = .958
MATS = ["aro", "aro_face", "aro_aba", "aro_tampa", "aro_porca"]


def disco(r, x=0.0, y=0.0):
    return Point(x, y).buffer(r, 32)


def raio(l0, l1, r0=0.0, r1=1.02, desvio0=0.0, desvio1=0.0):
    """raio ao longo de +X: largura l0 no centro e l1 na borda, com desvio lateral opcional"""
    return Polygon([(r0, desvio0 - l0 / 2), (r1, desvio1 - l1 / 2), (r1, desvio1 + l1 / 2), (r0, desvio0 + l0 / 2)])


def volta(p, n, fase=0.0):
    return unary_union([rotate(p, fase + 360 * i / n, origin=(0, 0)) for i in range(n)])


def bolear(p, f):
    """arredonda os cantos de dentro e de fora"""
    return p.buffer(f, 12).buffer(-2 * f, 12).buffer(f, 12)


def curva(giro, l0, l1, n=14):
    """pa de turbina: o eixo roda 'giro' graus do centro a borda"""
    eixo = [(r, math.radians(giro) * (r ** 1.6)) for r in np.linspace(.2, 1.03, n)]
    a = [(r * math.cos(t) + math.sin(t) * (l0 + (l1 - l0) * r) / 2, r * math.sin(t) - math.cos(t) * (l0 + (l1 - l0) * r) / 2) for r, t in eixo]
    b = [(r * math.cos(t) - math.sin(t) * (l0 + (l1 - l0) * r) / 2, r * math.sin(t) + math.cos(t) * (l0 + (l1 - l0) * r) / 2) for r, t in eixo]
    return Polygon(a + b[::-1])


def concava(borda, centro, exp=2.0):
    return lambda r: borda - (borda - centro) * (1 - np.clip(r / BORDA, 0, 1) ** exp)


def modelos():
    ramo = [raio(.105, .10, .44, 1.02, 0, s * .20) for s in (1, -1)]
    malha = [raio(.048, .045, .24, 1.02, 0, s * .56) for s in (1, -1)]
    furos = volta(Polygon([(.64, -.075), (.86, -.105), (.86, .105), (.64, .075)]), 10)
    return {
        "cinco": dict(p=volta(raio(.30, .23), 5).union(disco(.27)), f=.045, x=concava(-.02, -.10), e=.085, crista=.22),
        "duplo": dict(p=volta(unary_union([raio(.10, .085, .1, 1.02, s * .075, s * .115) for s in (1, -1)]), 5).union(disco(.27)), f=.028, x=concava(-.018, -.095), e=.08, crista=.22),
        "dez": dict(p=volta(raio(.095, .075), 10).union(disco(.27)), f=.03, x=concava(-.015, -.10, 1.7), e=.075, crista=.28),
        "ipsilon": dict(p=volta(unary_union([raio(.17, .15, 0, .50)] + ramo), 5).union(disco(.26)), f=.032, x=concava(-.018, -.10), e=.08, crista=.22),
        "seis": dict(p=volta(raio(.20, .185), 6).union(disco(.29)), f=.055, x=concava(-.045, -.075), e=.10, crista=.08),
        "malha": dict(p=volta(unary_union(malha), 12).union(disco(.29)).union(disco(1.02).difference(disco(.86))), f=.013, x=concava(-.075, -.115), e=.07, crista=.22, aba=True, rebites=28),
        "fundo": dict(p=volta(raio(.27, .25), 5, 90).union(disco(.29)).union(disco(1.02).difference(disco(.84))), f=.05, x=concava(-.125, -.125), e=.075, crista=.08, aba=True, rebites=20),
        "turbina": dict(p=volta(curva(34, .075, .115), 15).union(disco(.28)), f=.02, x=concava(-.02, -.085), e=.08, crista=.28),
        "rali": dict(p=disco(1.02).difference(furos), f=.03, x=concava(-.03, -.085, 3.0), e=.06, crista=.08),
    }


def anel_pontos(anel, passo=.022):
    n = max(12, int(anel.length / passo))
    q = np.array([anel.interpolate(i / n, normalized=True).coords[0] for i in range(n)])
    return q


class Malha:
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def junta(self, v, f, m):
        o = len(self.v)
        self.v += [tuple(map(float, q)) for q in v]
        self.f += [[o + i for i in g] for g in f]
        self.m += [m] * len(f) if isinstance(m, int) else m

    def torno(self, perfil, n, m, cy=0.0, cz=0.0, fase=0.0):
        """perfil [(x, r)] rodado a volta do eixo X; as faces olham para a esquerda de quem percorre o perfil"""
        v = [(x, cy + r * math.cos(fase + math.tau * k / n), cz + r * math.sin(fase + math.tau * k / n)) for x, r in perfil for k in range(n)]
        f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(perfil) - 1) for k in range(n)]
        self.junta(v, f, m)

    def objeto(self, nome, suave=38):
        me = bpy.data.meshes.new(nome)
        me.from_pydata(self.v, [], self.f)
        for k in MATS:
            me.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
        me.polygons.foreach_set("material_index", self.m)
        me.validate()
        import bmesh
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-6)
        b.to_mesh(me)
        b.free()
        me.set_sharp_from_angle(angle=math.radians(suave))
        o = bpy.data.objects.new(nome, me)
        bpy.context.collection.objects.link(o)
        return o


def chapa(M, d):
    anel = disco(1.06).difference(disco(min(.935, 1.055 - 2.2 * d["f"])))      # o anel da borda faz os raios nascerem do aro, sem corte
    p = bolear(d["p"].union(anel), d["f"]).intersection(disco(BORDA))
    p = max(p.geoms, key=lambda g: g.area) if p.geom_type != "Polygon" else p
    b = min(.016, d["f"] * .6)
    aneis = [anel_pontos(p.exterior)] + [anel_pontos(a) for a in p.interiors]
    pts, segs, normais = [], [], []
    for k, q in enumerate(aneis):
        area = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
        if (area > 0) != (k == 0):
            q = q[::-1]      # exterior ao contrario dos ponteiros, buracos ao contrario: o material fica sempre a esquerda
        t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        o = sum(map(len, pts))
        pts.append(q)
        normais.append(np.c_[t[:, 1], -t[:, 0]])
        segs += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]
    borda = np.vstack(pts)
    nor = np.vstack(normais)
    cresce = np.array(segs)
    topo = borda - nor * b
    g = np.arange(-1, 1.001, .04)
    gx, gy = np.meshgrid(g, g)
    gx = gx + np.where(np.arange(len(g))[:, None] % 2, .02, 0)
    dentro = p.buffer(-b - .012)
    ok = contains_xy(dentro, gx.ravel(), gy.ravel())
    meio = np.c_[gx.ravel()[ok], gy.ravel()[ok]]
    todos = np.vstack([topo, meio])
    v, _, f, _, _, _ = delaunay_2d_cdt([Vector(q) for q in todos], [tuple(map(int, s)) for s in segs], [], 0, 1e-7)
    v = np.array([q[:] for q in v])
    miolo = p.buffer(-b * .9)
    f = [list(t) for t in f if contains_xy(miolo, *v[list(t)].mean(0))]
    limite = p.boundary

    def altura(q, crista=True):
        x = d["x"](np.hypot(q[:, 0], q[:, 1]))
        return x + (d["crista"] * np.minimum(distance(points(q), limite), .06) if crista else 0)
    gira = lambda a, b: a[0] * b[1] - a[1] * b[0]
    frente = [t if gira(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) > 0 else t[::-1] for t in f]
    M.junta(np.c_[altura(v), v], frente, 1)
    # lados: aresta boleada e depois a direito ate as costas
    niveis = [(b * (1 - math.sin(a)), b * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 4)]
    ant, base = None, len(M.v)
    anelx = []
    for recuo, desce in niveis + [(0, d["e"])]:
        q = borda - nor * recuo
        x = altura(topo) - desce if desce < d["e"] else altura(topo) - d["e"]
        anelx.append(np.c_[x, q])
    n = len(borda)
    faces = [[i * n + a, i * n + c, (i + 1) * n + c, (i + 1) * n + a][::-1] for i in range(len(anelx) - 1) for a, c in cresce]
    M.junta(np.vstack(anelx), faces, 0)
    # costas, so para nao se ver o vazio pelo lado de dentro
    M.junta(np.c_[altura(v) - d["e"], v], [t[::-1] for t in frente], 0)


def centro(M, d):
    x0 = float(d["x"](np.array([0.0]))[0]) + d["crista"] * .06
    M.torno([(x0 - .01, .100), (x0 + .012, .098), (x0 + .020, .088), (x0 + .022, .06), (x0 + .023, .001)], 40, 3)
    for i in range(5):
        a = math.tau * (i + .5) / 5
        y, z = .185 * math.cos(a), .185 * math.sin(a)
        x = float(d["x"](np.array([.185]))[0]) + d["crista"] * .06
        M.torno([(x - .02, .036), (x + .001, .036), (x + .004, .033), (x + .001, .030), (x + .001, .001)], 20, 3, y, z)
        M.torno([(x - .01, .023), (x + .022, .023), (x + .027, .019), (x + .027, .001)], 6, 4, y, z, a)
    n = d.get("rebites", 0)
    for i in range(n):
        a = math.tau * (i + .5) / n
        x = float(d["x"](np.array([.905]))[0])
        M.torno([(x - .01, .015), (x + .010, .015), (x + .014, .011), (x + .014, .001)], 8, 4, .905 * math.cos(a), .905 * math.sin(a))


def main(destino):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for nome, d in modelos().items():
        M = Malha()
        chapa(M, d)
        centro(M, d)
        o = M.objeto(nome)
        print(nome, len(o.data.polygons), "faces", [round(c, 3) for c in o.bound_box[0]], [round(c, 3) for c in o.bound_box[6]])
    # barril: aqui x vai de -1 (lado de dentro) a 0 (borda de fora), e o jogo estica-o a largura do pneu
    M = Malha()
    M.torno([(-.03, 1.0), (-.008, 1.0), (0, .994), (0, .978), (-.010, .966), (-.055, .958)], 96, 2)
    M.torno([(-.055, .958), (-.30, .935), (-.60, .90), (-.92, .92), (-.985, .96), (-1, .985), (-.98, 1.0)], 96, 0)
    M.objeto("barril")
    bpy.ops.export_scene.gltf(filepath=destino, export_yup=False, export_apply=True)


main(sys.argv[1])
