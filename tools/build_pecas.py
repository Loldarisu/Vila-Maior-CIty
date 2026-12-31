"""Pecas da garagem (ailerons, para-choques, saias), desenhadas de raiz e ajustadas a cada carrocaria.
    python tools/build_pecas.py jogo/carros [w176 clio ...]      (precisa de bpy, shapely, scipy e pillow)
Le a malha 'exterior' de cada carro, mede-a com raios e escreve <carro>/pecas.glb, com um no por peca (aileron_1, frente_2...).
Coordenadas do jogo, em metros: x para a direita, y para cima, a frente do carro e -z.
Materiais: 'cor' (o acabamento escolhido na garagem) e 'preto' (grelhas, suportes e fundos). A pasta pecas/ leva a trama do carbono."""
import json
import math
import os
import struct
import sys

import bpy  # noqa: F401  (tem de vir antes de mathutils)
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from PIL import Image
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter, grey_closing
from shapely import contains_xy, distance, points
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

# aileron: z dos apoios; tipo 'teto' (cinco portas) ou 'mala'; alt = quanto a asa sobe; frente/tras: [fundo, topo] do para-choques
CARROS = {
    "w176": dict(tipo="teto", z=1.52, fim=1.74, alt=.13, frente=[.17, .50], tras=[.21, .60]),
    "clio": dict(tipo="teto", z=1.16, fim=1.33, alt=.15, frente=[.18, .55], tras=[.20, .54]),
    "corsaa": dict(tipo="teto", z=1.02, fim=1.20, alt=.13, frente=[.17, .50], tras=[.20, .52]),
    "canidio": dict(tipo="teto", z=1.43, fim=1.66, alt=.13, frente=[.18, .50], tras=[.30, .58]),
    "punto": dict(tipo="teto", z=1.36, fim=1.56, alt=.13, frente=[.18, .54], tras=[.20, .60]),
    "serie1": dict(tipo="teto", z=1.50, fim=1.74, alt=.13, frente=[.17, .54], tras=[.20, .62]),
    "f20": dict(tipo="teto", z=1.50, fim=1.70, alt=.13, frente=[.17, .50], tras=[.24, .60]),
    "golf": dict(tipo="teto", z=1.42, fim=1.66, alt=.14, frente=[.17, .54], tras=[.19, .60]),
    "mini": dict(tipo="teto", z=1.06, fim=1.38, alt=.12, frente=[.19, .50], tras=[.28, .60]),
    "polo": dict(tipo="teto", z=1.32, fim=1.56, alt=.13, frente=[.18, .50], tras=[.21, .58]),
    "s2000": dict(tipo="mala", z=1.70, fim=1.88, alt=.19, frente=[.17, .52], tras=[.24, .56]),
    "leon": dict(tipo="teto", z=1.36, fim=1.60, alt=.14, frente=[.18, .54], tras=[.28, .60], saia=(.064, .064)),
    "m2": dict(tipo="mala", z=2.02, fim=2.20, alt=.20, frente=[.18, .54], tras=[.26, .62]),
    "r34": dict(tipo="mala", z=2.00, fim=2.18, alt=.21, frente=[.17, .54], tras=[.21, .60]),
    "supra": dict(tipo="mala", z=1.84, fim=2.06, alt=.20, frente=[.17, .52], tras=[.22, .62]),
    "golf3": dict(tipo="teto", z=1.38, fim=1.60, alt=.14, frente=[.18, .54], tras=[.26, .58]),
    "lancia": dict(tipo="teto", z=1.08, fim=1.22, alt=.16, frente=[.27, .58], tras=[.29, .58]),
}
FORA = {"matricula", "emblema", "junta"}      # nao contam para a forma da carrocaria (a antena e 'junta')


# ------------------------------------------------------------------ glb: ler a carrocaria e escrever as pecas
def ler(f):
    b = open(f, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, bi = json.loads(b[20:20 + n]), b[28 + n:]
    tipo = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    num = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def ac(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        o = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return np.frombuffer(bi, tipo[a["componentType"]], a["count"] * num[a["type"]], o).reshape(-1, num[a["type"]])
    no = next(x for x in j["nodes"] if x["name"] == "exterior")
    return {j["materials"][p["material"]]["name"]: (ac(p["attributes"]["POSITION"]).astype(float), ac(p["indices"]).reshape(-1, 3).astype(int))
            for p in j["meshes"][no["mesh"]]["primitives"]}


def escrever(f, pecas):
    blob, vistas, acc, nos, malhas = b"", [], [], [], []

    def ac(a, tipo, comp, alvo, lim=False):
        nonlocal blob
        vistas.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=alvo))
        d = dict(bufferView=len(vistas) - 1, componentType=comp, count=len(a) if tipo != "SCALAR" else a.size, type=tipo)
        if lim:
            d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        blob += a.tobytes()
        blob += b"\0" * (-len(blob) % 4)
        acc.append(d)
        return len(acc) - 1
    for nome, p in pecas.items():
        prims = []
        for m, k in enumerate(("cor", "preto")):
            if p.f[k]:
                v, n, uv, i = p.final(k)
                prims.append(dict(attributes=dict(POSITION=ac(v, "VEC3", 5126, 34962, True), NORMAL=ac(n, "VEC3", 5126, 34962), TEXCOORD_0=ac(uv, "VEC2", 5126, 34962)), indices=ac(i, "SCALAR", 5125, 34963), material=m))
        malhas.append(dict(name=nome, primitives=prims))
        nos.append(dict(name=nome, mesh=len(malhas) - 1))
    mats = [dict(name="cor", pbrMetallicRoughness=dict(baseColorFactor=[.1, .1, .1, 1], metallicFactor=0)), dict(name="preto", pbrMetallicRoughness=dict(baseColorFactor=[.012, .012, .013, 1], metallicFactor=0, roughnessFactor=.6))]
    j = json.dumps(dict(asset=dict(version="2.0", generator="build_pecas.py"), scene=0, scenes=[dict(nodes=list(range(len(nos))))], nodes=nos, meshes=malhas, materials=mats, accessors=acc, bufferViews=vistas, buffers=[dict(byteLength=len(blob))])).encode()
    j += b" " * (-len(j) % 4)
    open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


class Peca:
    """triangulos soltos por material; as normais so se alisam entre faces quase no mesmo plano"""
    def __init__(self):
        self.f = {"cor": [], "preto": []}

    def tri(self, v, f, m="cor"):
        v = np.asarray(v, float)
        f = np.asarray([t for q in f for t in ([q] if len(q) == 3 else [[q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1)])])
        if len(f):
            t = v[f]
            area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
            self.f[m].append(t[area > 1e-9])

    def final(self, m, suave=38):
        t = np.concatenate(self.f[m])
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])      # o comprimento pesa pela area
        u = n / np.linalg.norm(n, axis=1)[:, None]
        q = t.reshape(-1, 3)
        _, ix = np.unique(np.round(q, 5), axis=0, return_inverse=True)
        ix = ix.ravel()
        cantos = [[] for _ in range(ix.max() + 1)]
        for c, i in enumerate(ix):
            cantos[i].append(c)
        nor = np.empty_like(q)
        for g in cantos:
            fs = np.array(g) // 3
            perto = (u[fs] @ u[fs].T) > math.cos(math.radians(suave))
            s = perto @ n[fs]
            nor[g] = s / np.linalg.norm(s, axis=1)[:, None]
        ej = np.repeat(np.argmax(np.abs(u), 1), 3)      # textura em metros, projetada pelo eixo dominante de cada face
        uv = np.where((ej == 0)[:, None], q[:, [2, 1]], np.where((ej == 1)[:, None], q[:, [0, 2]], q[:, [0, 1]]))
        tudo = np.round(np.hstack([q, nor, uv]), 5).astype(np.float32)
        a, inv = np.unique(tudo, axis=0, return_inverse=True)
        return a[:, :3].copy(), a[:, 3:6].copy(), a[:, 6:].copy(), inv.ravel().astype(np.uint32)

    # -------------------------------------------------------------- solidos
    def loft(self, sec, m="cor", tampas=True):
        """seccoes fechadas com o mesmo numero de pontos; o lado de fora acerta-se sozinho pelo volume"""
        s = np.asarray(sec, float)
        k, n = s.shape[:2]
        f = [[i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a] for i in range(k - 1) for a in range(n)]
        v = s.reshape(-1, 3)
        if tampas:
            for i, inv in ((0, True), (k - 1, False)):
                p = s[i]
                nr = np.zeros(3)
                for a in range(n):
                    nr += np.cross(p[a], p[(a + 1) % n])
                e = np.eye(3)[[c for c in range(3) if c != np.argmax(np.abs(nr))]]
                for t in delaunay_2d_cdt([Vector(q) for q in p @ e.T], [], [list(range(n))], 1, 1e-7)[2]:
                    t = [int(q) for q in t]
                    if max(t) < n:
                        g = np.dot(np.cross(p[t[1]] - p[t[0]], p[t[2]] - p[t[0]]), nr)
                        f.append([i * n + q for q in (t if (g > 0) != inv else t[::-1])])
        vol = sum(np.dot(v[t[0]], np.cross(v[t[a]], v[t[a + 1]])) for t in f for a in range(1, len(t) - 1))
        self.tri(v, f if vol > 0 else [t[::-1] for t in f], m)

    def chapa(self, pol, x, e, m="cor"):
        """chapa vertical: contorno [(z, y)] com espessura e, centrada em x, com as arestas quebradas"""
        c = Polygon(pol).buffer(0)
        q = lambda r: np.array(max([c.buffer(-r, join_style=2)] if c.buffer(-r, join_style=2).geom_type == "Polygon" else c.buffer(-r, join_style=2).geoms, key=lambda g: g.area).exterior.coords)[:-1]
        a, b = np.array(c.exterior.coords)[:-1], q(min(.003, e * .3))
        if len(a) != len(b):
            b = a
        b = np.roll(b, -int(np.argmin(np.linalg.norm(b - a[0], axis=1))), 0)
        pl = lambda p, dx: [(x + dx, y, z) for z, y in p]
        self.loft([pl(b, -e / 2), pl(a, -e / 2 + .003), pl(a, e / 2 - .003), pl(b, e / 2)], m)

    def tubo(self, a, b, r, m="preto", n=8):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        s = np.cross(d, [1, 0, 0] if abs(d[0]) < .9 else [0, 1, 0])
        s /= np.linalg.norm(s)
        t = np.cross(d, s)
        self.loft([[p + r * (math.cos(w) * s + math.sin(w) * t) for w in np.arange(n) * math.tau / n] for p in (a, b)], m)


# ------------------------------------------------------------------ superficies medidas na carrocaria
def bvh(m):
    v, f, o = [], [], 0
    for n, (q, t) in m.items():
        if n not in FORA:
            v += q.tolist()
            f += (t + o).tolist()
            o += len(q)
    return BVHTree.FromPolygons(v, f)


def envolvente(R, passo_u, passo_v, fecho_u=.34, fecho_v=.22, folga=.005):
    """tapa entradas de ar e buracos e alisa, sem nunca ficar por dentro da carrocaria"""
    for i in range(R.shape[0]):      # sem carrocaria (por baixo dela): repete o valor mais proximo na mesma vertical
        ok = np.isfinite(R[i])
        if ok.any():
            x = np.arange(len(ok))
            R[i] = np.interp(x, x[ok], R[i][ok])
    bom = np.isfinite(R).all(1)
    for j in range(R.shape[1]):
        R[:, j] = np.interp(np.arange(len(R)), np.where(bom)[0], R[bom, j])
    a, b = max(3, int(fecho_u / passo_u) | 1), max(3, int(fecho_v / passo_v) | 1)
    P = np.pad(R, ((a, a), (b, b)), "edge")
    C = grey_closing(P, (a, b))
    s = (.035 / passo_u, .025 / passo_v)
    S = gaussian_filter(C, s)
    for _ in range(12):
        S += gaussian_filter(np.maximum(C - S, 0), s) * 1.6
    return S[a:-a, b:-b] + folga


class Ponta:
    """para-choques da frente (s = -1) ou de tras (s = 1): u = metros ao longo do contorno, v = altura"""
    def __init__(self, m, T, d, s, y0, y1):
        self.s, self.y0, self.y1 = s, y0, y1
        e = d["eixos"] / 2
        self.fc = e - .30
        lado = max(abs(q[0][0]) for y in (.35, .45) if (q := T.ray_cast((3, y, s * (e + d["raio"] + .12)), (-1, 0, 0)))[0]) if True else 0
        tm = math.atan2(lado, e + d["raio"] + .065 - self.fc)
        th = np.linspace(-tm, tm, 161)
        ys = np.arange(y0 - .02, y1 + .031, .0125)
        R = np.full((len(th), len(ys)), np.nan)
        for i, t in enumerate(th):
            dx, dz = math.sin(t), math.cos(t) * s
            for j, y in enumerate(ys):
                h = T.ray_cast((dx * 4, y, s * self.fc + dz * 4), (-dx, 0, -dz))
                if h[0] and 4 - h[3] > .75:
                    R[i, j] = 4 - h[3]
        r = np.nanmedian(R, 1)
        r = np.interp(np.arange(len(r)), np.where(np.isfinite(r))[0], r[np.isfinite(r)])
        E = envolvente(R, float(np.mean(r)) * (th[1] - th[0]), .0125)
        E = np.maximum(E, E[::-1])      # simetrico, pelo lado mais saliente
        j = len(ys) // 2
        p = np.c_[E[:, j] * np.sin(th), E[:, j] * np.cos(th)]
        c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        self.th, self.us, self.U = th, c - c[-1] / 2, c[-1] / 2
        self.campo = RegularGridInterpolator((th, ys), E, bounds_error=False, fill_value=None)
        self.buracos = self._buracos(m)

    def t(self, u):
        return np.interp(u, self.us, self.th)

    def pos(self, u, v, off=0.0):
        t = self.t(u)
        r = self.campo(np.c_[t, np.clip(v, self.y0 - .02, self.y1 + .03)]) + off
        return np.c_[r * np.sin(t), v, self.s * (self.fc + r * np.cos(t))]

    def uv(self, p):
        return np.c_[np.interp(np.arctan2(p[:, 0], p[:, 2] * self.s - self.fc), self.th, self.us), p[:, 1]]

    def _buracos(self, m):
        """matriculas, luzes e escapes que calham no para-choques: a peca nova deixa-os a vista"""
        fig = []
        for n, (v, t) in m.items():
            if n != "matricula" and not n.startswith(("luz_", "farol", "refletor", "escape")) and n != "cromado":
                continue
            c = v[t].mean(1)
            k = (c[:, 2] * self.s > self.fc + .45) & (c[:, 1] > self.y0 - .03) & (c[:, 1] < self.y1 + .02)
            if n == "cromado":      # so as ponteiras de escape
                k &= (c[:, 1] < .36) & (self.s > 0) & (np.abs(c[:, 0]) > .15)
            for tr in v[t[k]]:
                q = Polygon(self.uv(tr))
                if q.area > 1e-7:
                    fig.append(q.buffer(.001))
        if not fig:
            return Polygon()
        g = unary_union(fig).buffer(.05).buffer(-.034)
        gs = [q for q in getattr(g, "geoms", [g]) if q.area > .0015]
        return unary_union([Polygon(q.convex_hull.exterior).simplify(.002) for q in gs])


class Flanco:
    """lado do carro entre as rodas (o esquerdo faz-se por espelho): u = z, v = altura"""
    def __init__(self, T, d, folga):
        e, r = d["eixos"] / 2, d["raio"]
        self.a, self.b = -e + r + folga[0], e - r - folga[1]
        zs = np.arange(self.a, self.b + .02, .02)
        ys = np.arange(.12, .52, .0125)
        X = np.full((len(zs), len(ys)), np.nan)
        for i, z in enumerate(zs):
            for j, y in enumerate(ys):
                for sg in (1, -1):
                    h = T.ray_cast((3 * sg, y, z), (-sg, 0, 0))
                    if h[0] and h[0][0] * sg > .62:
                        X[i, j] = np.nanmax([X[i, j], h[0][0] * sg])
        com = np.isfinite(X).mean(0) > .6
        self.fundo = float(ys[np.argmax(com)])      # onde a soleira acaba em baixo
        self.y0 = max(.145, self.fundo - .03)
        X[:, ~com] = np.nan
        self.campo = RegularGridInterpolator((zs, ys), envolvente(X, .02, .0125, .7, .08), bounds_error=False, fill_value=None)

    def pos(self, u, v, off=0.0):
        return np.c_[self.campo(np.c_[u, np.maximum(v, .12)]) + off, v, u]


# ------------------------------------------------------------------ painel: figura 2D sobre uma superficie medida, com relevo
def anel(q, passo):
    n = max(8, int(q.length / passo))
    return np.array([q.interpolate(i / n, normalized=True).coords[0] for i in range(n)])


def lisos(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e-5]


def painel(P, sup, fig, alto, m="cor", borda=-.025, espelho=False, passo=.028, parede=None):
    """alto(uv) = relevo em cada ponto; 'borda' = relevo a que descem as paredes a volta (e dos buracos)"""
    for pol in lisos(fig):
        aneis, segs = [], []
        for k, r in enumerate([pol.exterior] + list(pol.interiors)):
            q = anel(r, passo * .7)
            if (np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) > 0) != (k == 0):
                q = q[::-1]
            o = sum(map(len, aneis))
            aneis.append(q)
            segs += [(o + i, o + (i + 1) % len(q)) for i in range(len(q))]
        B = np.vstack(aneis)
        a, b, c, d = pol.bounds
        gx, gy = np.meshgrid(np.arange(a, c, passo), np.arange(b, d, passo * .85))
        gx = gx + np.where(np.arange(len(gx))[:, None] % 2, passo / 2, 0)
        k = contains_xy(pol.buffer(-passo * .45), gx.ravel(), gy.ravel())
        v, _, f, *_ = delaunay_2d_cdt([Vector(q) for q in np.vstack([B, np.c_[gx.ravel()[k], gy.ravel()[k]]])], segs, [], 0, 1e-7)
        v, f = np.array([q[:] for q in v]), np.array([list(t) for t in f])
        f = f[contains_xy(pol, *v[f].mean(1).T)]
        g = v[f]
        gira = (g[:, 1, 0] - g[:, 0, 0]) * (g[:, 2, 1] - g[:, 0, 1]) - (g[:, 1, 1] - g[:, 0, 1]) * (g[:, 2, 0] - g[:, 0, 0])
        f[gira < 0] = f[gira < 0][:, ::-1]
        topo = sup.pos(v[:, 0], v[:, 1], alto(v))
        h = alto(B)
        cima, baixo = sup.pos(B[:, 0], B[:, 1], h), sup.pos(B[:, 0], B[:, 1], np.minimum(borda, h - .002))
        n = len(B)
        w = [[i, i + n, j + n, j] for i, j in segs]
        # a face de fora e a que olha para longe do carro
        t0 = topo[f]
        nr = np.cross(t0[:, 1] - t0[:, 0], t0[:, 2] - t0[:, 0]).sum(0)
        longe = sup.pos(v[:1, 0], v[:1, 1], .5)[0] - sup.pos(v[:1, 0], v[:1, 1], 0)[0]
        troca = np.dot(nr, longe) < 0
        for lado in ((1, -1) if espelho else (1,)):
            E = np.array([lado, 1, 1])
            vira = troca != (lado < 0)
            P.tri(topo * E, f[:, ::-1] if vira else f, m)
            P.tri(np.vstack([cima, baixo]) * E, [q[::-1] for q in w] if vira else w, parede or m)


def sobe(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def varrer(P, cam, sec, m="cor", escala=None, sobe_y=None, espelho=False):
    """seccao [(para fora, para cima)] ao longo de um caminho [(x, y, z)]; o lado de fora e o oposto ao centro do carro"""
    cam = np.asarray(cam, float)
    t = np.gradient(cam, axis=0)
    n = np.c_[t[:, 2], np.zeros(len(t)), -t[:, 0]]
    n /= np.linalg.norm(n, axis=1)[:, None]
    if np.sum(n * (cam - [0, 0, 0])) < 0:
        n = -n
    s = []
    for i, c in enumerate(cam):
        k = 1 if escala is None else escala[i]
        s.append([c + n[i] * (o * k if o > 0 else o) + [0, y + (0 if sobe_y is None else sobe_y[i]), 0] for o, y in sec])
    P.loft(s, m)
    if espelho:
        P.loft(np.asarray(s) * [-1, 1, 1], m)


# ------------------------------------------------------------------ frente e tras
def casca(P, sup, entradas, y0, y1, bojo=.042, rebordo=.008, laminas=True):
    """para-choques inteiro por cima do original: bojo, entradas de ar com lamelas e buracos para matricula e luzes"""
    U = sup.U
    tudo = box(-U, y0, U, y1)
    ent = unary_union([e.buffer(-.012).buffer(.012) for e in entradas]) if entradas else Polygon()
    ent = ent.difference(sup.buracos.buffer(.035)).buffer(-.012).buffer(.012)
    ent = MultiPolygon([q for q in lisos(ent) if q.area > .007])
    buracos = sup.buracos.intersection(tudo)

    def alto(q):
        p = points(q)
        a = .003 + bojo * sobe(y1 - q[:, 1], 0, .13) * sobe(U - np.abs(q[:, 0]), 0, .22) * (.55 + .45 * sobe(y1 - q[:, 1], .05, .30))
        if not buracos.is_empty:
            a = np.minimum(a, .006 + (a - .006) * sobe(distance(p, buracos), .0, .09))
        if not ent.is_empty:
            a = a + rebordo * np.exp(-(distance(p, ent) / .022) ** 2) * sobe(U - np.abs(q[:, 0]), .02, .10)
        a = a - .014 * (1 - sobe(np.minimum(y1 - q[:, 1], U - np.abs(q[:, 0])), 0, .022))      # as margens mergulham na chapa, sem degrau
        return a
    painel(P, sup, tudo.difference(ent).difference(buracos), alto)
    if not ent.is_empty:
        painel(P, sup, ent.buffer(.002), lambda q: np.full(len(q), .002), "preto", borda=0, passo=.05)
        if laminas:
            for y in np.arange(y0 + .035, y1, .034):
                painel(P, sup, box(-U, y, U, y + .009).intersection(ent.buffer(-.004)), lambda q: np.minimum(alto(q) * .55 + .004, .024), "preto", borda=.001, passo=.045)
    return alto


def esp(p):
    return [Polygon(p), Polygon([(-x, y) for x, y in p])]


def labio(P, sup, y, fora, grosso=.013, m="cor", bojo=0.0, ate=1.0, canto=.0):
    u = np.linspace(-sup.U * ate, sup.U * ate, 61)
    c = sup.pos(u, np.full(61, y + .03), bojo * sobe(sup.U - np.abs(u), 0, .22))
    k = .45 + .55 * sobe(1 - np.abs(u) / (sup.U * ate), 0, .25)
    c[:, 1] = y
    varrer(P, c, [(-.09, 0), (fora - .006, 0), (fora, .004), (fora - .001, grosso - .003), (fora - .008, grosso), (.0, grosso + .010), (-.09, grosso + .010)], m, k, canto * sobe(np.abs(u) / sup.U, .72, 1))


def frente(sup, estilo):
    P = Peca()
    y0, y1, U = sup.y0, sup.y1, sup.U
    h = y1 - y0
    if estilo == 1:
        labio(P, sup, y0 - .012, .050, .014, canto=.022)
        for s in (-1, 1):      # quilhas pequenas nos cantos
            a, b = s * U * .60, s * U * .66
            for u in (a, b):
                c = sup.pos(np.array([u]), np.array([y0 + .04]))[0]
                z = c[2]
                P.chapa([(z - sup.s * .03, y0 - .005), (z + sup.s * .040, y0 - .005), (z + sup.s * .012, y0 + .055), (z - sup.s * .03, y0 + .065)], c[0], .008)
    elif estilo == 2:
        casca(P, sup, esp([(U * .40, y0 + .06), (U * .74, y0 + .07), (U * .70, y0 + h * .62), (U * .50, y0 + h * .56)]) + [Polygon([(-U * .33, y0 + .055), (U * .33, y0 + .055), (U * .28, y0 + h * .48), (-U * .28, y0 + h * .48)])], y0, y1)
        labio(P, sup, y0 - .012, .030, .014, "preto", .036, canto=.012)
    else:
        casca(P, sup, [Polygon([(-U * .56, y0 + .05), (U * .56, y0 + .05), (U * .47, y0 + h * .60), (-U * .47, y0 + h * .60)])] + esp([(U * .64, y0 + .06), (U * .80, y0 + .09), (U * .76, y0 + h * .66), (U * .61, y0 + h * .58)]), y0, y1, .050, .011)
        labio(P, sup, y0 - .022, .085, .012, "preto", .044, canto=.0)
        for s in (-1, 1):
            for yy, l in ((y0 + h * .42, .060), (y0 + h * .70, .050)):      # asinhas nos cantos
                u = s * np.linspace(U * .78, U * .97, 12)
                c = sup.pos(u, np.full(12, yy), .012 * sobe(U - np.abs(u), 0, .22) - .002)
                varrer(P, c, [(-.012, 0), (l, .002), (l, .007), (-.012, .009)], "cor", sobe(np.arange(12) / 11, -.35, .55) * .9 + .1, np.linspace(-.012, .045, 12))
            a = sup.pos(np.array([s * U * .30]), np.array([y0 + .13]), .045)[0]      # tirantes do avental
            b = sup.pos(np.array([s * U * .32]), np.array([y0 + .0]), .105)[0]
            b[1] = y0 - .014
            P.tubo(a, b, .0045)
    return P


def difusor(P, sup, alt, fora, larg, quilhas, m="cor", bojo=0.0):
    """rampa por baixo do para-choques, com quilhas ao alto; foge das ponteiras de escape"""
    y0 = sup.y0
    esc = sup.buracos.buffer(.012)
    zona = box(-larg, y0 - .005, larg, y0 + alt).difference(esc.buffer(.01)).intersection(box(-sup.U, 0, sup.U, 9))
    painel(P, sup, zona, lambda q: .006 + bojo + .010 * sobe(larg - np.abs(q[:, 0]), 0, .05), "preto", passo=.05)
    for u in np.linspace(-larg * .92, larg * .92, quilhas):
        c = sup.pos(np.array([u]), np.array([y0 + alt * .6]), bojo)[0]
        if box(u - .02, 0, u + .02, y0 + alt).intersects(esc):
            continue
        z, f = c[2], fora
        P.chapa([(z - .16, y0 - .035), (z + f * .72, y0 - .035), (z + f, y0 + .0), (z + f * .55, y0 + alt * .95), (z - .03, y0 + alt), (z - .16, y0 + alt * .5)], c[0], .011, m)


def tras(sup, estilo):
    P = Peca()
    y0, y1, U = sup.y0, sup.y1, sup.U
    h = y1 - y0
    if estilo == 1:
        difusor(P, sup, .10, .055, .52, 5)
        for s in (-1, 1):
            u = s * np.linspace(.60, U * .97, 16)
            c = sup.pos(u, np.full(16, y0 + .03))
            c[:, 1] = y0 - .008
            varrer(P, c, [(-.07, 0), (.036, 0), (.040, .005), (.034, .013), (0, .022), (-.07, .022)], "cor", .35 + .65 * sobe(np.arange(16) / 15, 1.05, .5), .02 * sobe(np.arange(16) / 15, .5, 1))
    elif estilo == 2:
        casca(P, sup, esp([(U * .62, y0 + h * .36), (U * .82, y0 + h * .42), (U * .80, y0 + h * .74), (U * .70, y0 + h * .70)]), y0, y1, .036)
        difusor(P, sup, .115, .060, .50, 5, "preto", .034)
    else:
        casca(P, sup, esp([(U * .60, y0 + h * .30), (U * .84, y0 + h * .30), (U * .84, y0 + h * .78), (U * .74, y0 + h * .78)]), y0, y1, .044, .011)
        difusor(P, sup, .15, .115, .58, 7, "cor", .040)
        labio(P, sup, y0 - .006, .020, .012, "preto", .036)
    return P


# ------------------------------------------------------------------ saias
def saias(sup, estilo):
    P = Peca()
    a, b, y0 = sup.a, sup.b, sup.y0
    z = np.linspace(a + .01, b - .01, 41)
    k = (z - a) / (b - a)
    base = sup.pos(z, np.full(41, y0 + .05))

    def lamina(y, fora, m, esp_=.012, bojo=0.0, atras=0.0):
        c = base + [bojo, 0, 0]
        c[:, 1] = y
        varrer(P, c, [(-.08, 0), (fora - .005, 0), (fora, .004), (fora - .001, esp_ - .002), (fora - .007, esp_), (0, esp_ + .008), (-.08, esp_ + .008)], m, .35 + .65 * sobe(np.minimum(k, 1 - k), 0, .10) + atras * sobe(k, .6, 1), espelho=True)
    if estilo == 1:
        lamina(sup.fundo - .014, .048, "cor")      # encostada por baixo da soleira, sem folga
    else:
        alt = .135 if estilo == 2 else .155
        topo = lambda q: y0 + alt * (.80 + .20 * sobe(q, .55, 1))
        n = 40
        q = np.linspace(0, 1, n)
        fig = Polygon([(a + .004, y0), (b - .004, y0)] + [(a + .004 + (b - a - .008) * t, topo(t)) for t in q[::-1]])
        larg = .038 if estilo == 2 else .046

        def alto(p):
            v = (p[:, 1] - y0) / alt
            fim = sobe(np.minimum(p[:, 0] - a, b - p[:, 0]), -.02, .12)
            return .003 + larg * fim * (1 - sobe(v, .25, 1.0)) + .006 * np.exp(-((v - .45) / .10) ** 2) * fim - .014 * sobe(v, .86, 1.0)
        ent = Polygon()
        if estilo == 3:      # tomada de ar antes da roda de tras
            c0 = a + (b - a) * .80
            ent = Polygon([(c0, y0 + alt * .30), (b - .05, y0 + alt * .22), (b - .05, y0 + alt * .72), (c0 + .06, y0 + alt * .66)]).buffer(-.008).buffer(.008)
            painel(P, sup, ent.buffer(.002), lambda p: np.full(len(p), .002), "preto", 0, True, .05)
        painel(P, sup, fig.difference(ent), alto, espelho=True)
        lamina(y0 - .012, .026 if estilo == 2 else .055, "preto", .012, larg * .85, 0 if estilo == 2 else .25)
        if estilo == 3:      # derivas nas pontas
            for zz, s in ((b - .10, 1), (a + .07, -1)):
                x = float(sup.pos(np.array([zz]), np.array([y0 + .05]))[0, 0]) + larg + .040
                for l in (-1, 1):
                    P.chapa([(zz - .07, y0 - .008), (zz + .07, y0 - .008), (zz + .07, y0 + (.085 if s > 0 else .045)), (zz + .035, y0 + (.095 if s > 0 else .05)), (zz - .07, y0 + .012)], x * l, .007)
    return P


# ------------------------------------------------------------------ ailerons
def perfil(corda, grosso=.13, arco=.05, ang=0.0, n=9):
    """asa invertida, com o bordo de fuga para cima; devolve [(z, y)] com z = 0 no bordo de ataque"""
    t = (1 - np.cos(np.linspace(0, math.pi, n))) / 2
    e = grosso * 5 * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1015 * t ** 4)
    c = -arco * 4 * t * (1 - t)
    q = np.r_[np.c_[t, c + e], np.c_[t, c - e - .002][::-1][1:-1]] * corda
    s, k = math.sin(ang), math.cos(ang)
    return np.c_[q[:, 0] * k - q[:, 1] * s, q[:, 0] * s + q[:, 1] * k]


def lamina_asa(P, L, z, y, corda, ang, m="cor", queda=0.0, flecha=0.0, grosso=.13, ponta=1.0, n=17):
    x = np.linspace(-L, L, n)
    k = np.abs(x) / L
    P.loft([[(xi, y - queda * ki ** 2.2 + q[1], z + flecha * ki ** 2 + q[0]) for q in perfil(corda * (1 - (1 - ponta) * ki ** 3), grosso, .05, ang)] for xi, ki in zip(x, k)], m)


def aileron(T, c, estilo):
    P = Peca()
    z0, alt, teto = c["z"], c["alt"], c["tipo"] == "teto"

    def y(x, z):
        h = [T.ray_cast((s * x, 2.2, z), (0, -1, 0)) for s in (1, -1)]
        h = [q[0][1] for q in h if q[0]]
        return max(h) if h else -9.0
    cen = y(.05, z0)
    L = max(x for x in np.arange(.3, .95, .01) if y(x, z0) > cen - (.075 if teto else .10))      # meia largura util do tejadilho ou da mala
    if estilo == 1:      # continuacao do tejadilho ou bico na mala, colado a chapa
        sobra, sob, quebra = (.10, .012, .06) if teto else (.030, .055, .035)
        fundo_ = .20 if teto else .15

        def aresta(x):      # ate onde vai a chapa, a partir do meio da mala ou do tejadilho
            zi = c["fim"] - fundo_ - .04
            z, h = zi, y(x, zi)
            while z < c["fim"] + .12 and (n := y(x, z + .01)) > h - .012:
                z, h = z + .01, n
            return z
        w = L - .03
        meio = aresta(.06)
        while w > .4 and (aresta(w) < meio - .16 or y(w, meio - .17) < y(.06, meio - .17) - quebra):
            w -= .01
        xs = np.linspace(-w, w, 31)
        ar = np.polyval(np.polyfit(xs ** 2, [min(aresta(abs(x)), meio + .02) for x in xs], 2), xs ** 2)      # aresta alisada
        CH = np.array([[y(abs(x), min(q, az - .005)) for q in np.linspace(az - fundo_ + .05 * (abs(x) / w) ** 3, az + sobra * (1 - .5 * (abs(x) / w) ** 3), 9)] for x, az in zip(xs, ar)])
        CH = np.pad(CH, ((9, 9), (0, 0)), "edge")      # farolins e frisos por baixo nao podem ondular a peca
        G = gaussian_filter(grey_closing(CH, (9, 1)), (2.2, .6))
        CH = (G + np.maximum(CH - G, 0).max(0))[9:-9] if not teto else np.maximum(G, CH)[9:-9]
        sec = []
        for x, az, ch in zip(xs, ar, CH):
            k = abs(x) / w
            cai = sobe(k, .72, 1)
            zz = np.linspace(az - fundo_ + .05 * k ** 3, az + sobra * (1 - .5 * k ** 3), 9)
            t = (zz - zz[0]) / (zz[-1] - zz[0])
            if teto:
                incl = np.clip((ch[3] - ch[0]) / (zz[3] - zz[0]), -.40, .05)
                ch = np.maximum(ch, ch[0] + incl * (zz - zz[0]))
            cima = ch + .003 + (sob * t ** 1.8 + .010 * np.sin(math.pi * np.minimum(t * 1.4, 1))) * (1 - .85 * cai)
            baixo = cima - (.006 + .024 * np.sin(math.pi * t) + .012 * t)
            baixo[0] = cima[0] - .012
            sec.append([(x, a, b) for a, b in zip(cima, zz)] + [(x, a, b) for a, b in zip(baixo[::-1], zz[::-1])])
        P.loft(sec)
        return P
    corda = [0, 0, .20, .25, .19][estilo] * (1.0 if teto else 1.05)
    sobe_ = [0, 0, alt * .80, alt * (1.2 if teto else 1.4), alt * (.85 if teto else 1.0)][estilo]
    W = [0, 0, L * .96, min(L * 1.16, .80), L * 1.02][estilo] if teto else [0, 0, L * .98, min(L * 1.06, .88), L * 1.0][estilo]
    recuo = .11 if teto else .03
    ang = [0, 0, .14, .20, .16][estilo]
    zl = z0 + recuo
    yl = max(cen, y(.05, min(z0 + .1, c["fim"]))) + sobe_
    apoio = W * [0, 0, .62, .55, .60][estilo]
    if estilo == 2:
        lamina_asa(P, W, zl, yl, corda, ang, queda=.035, flecha=-.03, ponta=.8)
    elif estilo == 3:
        lamina_asa(P, W, zl, yl, corda, ang, grosso=.11)
    else:
        lamina_asa(P, W, zl - .02, yl - .015, corda, ang * .6)
        lamina_asa(P, W, zl + corda * .62, yl + .085, corda * .62, ang + .22)
    # derivas
    if estilo in (3, 4):
        for s in (-1, 1):
            fr, tr, ci, ba = zl - .03, zl + corda * (1.08 if estilo == 3 else 1.30), yl + (.085 if estilo == 3 else .165), yl - (.075 if estilo == 3 else .055)
            P.chapa([(fr, yl - .02), (fr + .03, ba), (tr - .02, ba + .015), (tr, ba + .04), (tr, ci), (tr - .06, ci + .003), (fr, yl + .035)], s * W, .009)
    # suportes: nascem na chapa e entram na asa
    for s in (-1, 1):
        x = s * apoio
        larg = .10 if estilo != 3 else .085
        pe = [z0 - .035 + larg * 1.35 * t for t in (0, .33, .66, 1)]
        chao = [y(apoio, z) for z in pe]
        if min(chao) < max(chao) - .09:      # a chapa acaba ali: encosta os pes para a frente
            pe = [z - .07 for z in pe]
            chao = [y(apoio, z) for z in pe]
        dz = (.02 if estilo != 4 else -.01)
        y_asa = yl + math.tan(ang) * corda * .4 - .004 - (.035 * .62 ** 2.2 if estilo == 2 else 0) - (.02 if estilo == 4 else 0)
        P.chapa([(z, h - .012) for z, h in zip(pe, chao)] + [(zl + dz + larg, y_asa), (zl + dz + .035, y_asa - .008)], x, .012, "preto")
        P.loft([[(x + a, y(abs(x + a), z) + h, z) for a, h in ((-.024, -.008), (-.022, .006), (.022, .006), (.024, -.008))] for z in np.linspace(pe[0] - .012, pe[-1] + .008, 5)], "preto")      # sapata
        if estilo == 4:
            P.chapa([(zl + .06, yl + .0), (zl + .13, yl + .01), (zl + corda * .62 + .07, yl + .10), (zl + corda * .62 + .02, yl + .095)], x, .010, "preto")
    return P


# ------------------------------------------------------------------ asas de origem que saem quando se monta outra: componentes soltas dentro destas caixas
TIRAR = {
    "w176": [["preto", [-.62, 1.235, 1.44, .62, 1.40, 1.83]], ["pintura", [-.62, 1.235, 1.44, -.52, 1.40, 1.80]], ["pintura", [.52, 1.235, 1.44, .62, 1.40, 1.80]]],
    "clio": [["junta", [-.05, 1.30, .9, .05, 1.70, 1.60]]],
    "r34": [["pintura", [-.72, 1.06, 1.88, .72, 1.17, 2.20]], ["pintura", [-.505, .96, 1.89, -.445, 1.11, 2.12], 200], ["pintura", [.445, .96, 1.89, .505, 1.11, 2.12], 200], ["preto", [-.72, 1.02, 2.0, .72, 1.17, 2.20]]],
    "supra": [["pintura", [-.66, .90, 1.68, .66, 1.23, 2.20]]],
    "lancia": [["pintura", [-.62, 1.19, 1.13, .62, 1.46, 1.34]], ["preto", [.2, 1.34, 1.2, .45, 1.43, 1.32]], ["detalhe", [-.62, 1.26, 1.18, .62, 1.38, 1.28]]],
}


def tirar(m, regras):
    """triangulos (por material) das componentes inteiras que cabem em cada caixa: devolve uma copia sem eles e os vertices, em milimetros"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    m = dict(m)
    usadas = {}
    for n, cx, *minimo in regras:
        v, t = m[n]
        _, ix = np.unique(np.round(v, 4), axis=0, return_inverse=True)
        ix = ix.ravel()
        q = ix[t]
        k, l = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(ix.max() + 1,) * 2), False)
        lo, hi = np.full((k, 3), 9.0), np.full((k, 3), -9.0)
        for e in range(3):
            np.minimum.at(lo[:, e], l[ix], v[:, e])
            np.maximum.at(hi[:, e], l[ix], v[:, e])
        dentro = (lo >= np.array(cx[:3]) - 1e-6).all(1) & (hi <= np.array(cx[3:]) + 1e-6).all(1)
        dentro &= np.bincount(l, minlength=k) >= (minimo[0] if minimo else 0)      # so componentes com este numero de vertices ou mais
        fora = dentro[l[q[:, 0]]]
        print("   tira", n, int(fora.sum()), "triangulos em", int(dentro.sum()), "pecas")
        usadas.setdefault(n, set()).update(map(tuple, np.round(v[np.unique(t[fora])] * 1000).astype(int).tolist()))
        m[n] = (v, t[~fora])
    for n, q in usadas.items():      # no jogo saem os triangulos so com estes vertices: nenhum dos que ficam pode cumprir isso
        v, t = m[n]
        mau = sum(all(tuple(k) in q for k in tr) for tr in np.round(v[t] * 1000).astype(int).tolist())
        assert mau == 0, (n, mau)
    usadas = {n: sorted(q) for n, q in usadas.items()}
    return m, usadas


def trama(f):
    """carbono em sarja 2x2: 8 fios por lado, repete-se sem costura"""
    n, c = 8, 16
    im = np.zeros((n * c, n * c))
    x = np.arange(c) / c
    perfil_ = .55 + .45 * np.sin(math.pi * (x + .5 / c))
    for i in range(n):
        for j in range(n):
            por_cima = (i + j) % 4 < 2
            g = np.tile(perfil_, (c, 1))
            im[i * c:(i + 1) * c, j * c:(j + 1) * c] = (g * 1.0 if por_cima else g.T * .42)
    a = (im * 74 + 8).astype(np.uint8)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    Image.fromarray(np.dstack([a, a, np.minimum(a * 1.04, 255).astype(np.uint8)])).save(f)


def main(raiz, quais):
    trama(os.path.join(raiz, "pecas", "carbono.png"))
    fj = os.path.join(raiz, "pecas", "tirar.json")
    info = json.load(open(fj)) if os.path.exists(fj) else {}
    for k in quais or CARROS:
        c = CARROS[k]
        d = json.load(open(os.path.join(raiz, k, "dados.json")))
        print("==", k)
        m, info[k] = tirar(ler(os.path.join(raiz, k, d["modelo"])), TIRAR.get(k, []))
        T = bvh(m)
        fr, tr, fl = Ponta(m, T, d, -1, *c["frente"]), Ponta(m, T, d, 1, *c["tras"]), Flanco(T, d, c.get("saia", (.115, .085)))
        pecas = {}
        for e in (1, 2, 3, 4):
            pecas["aileron_%d" % e] = aileron(T, c, e)
        for e in (1, 2, 3):
            pecas["frente_%d" % e], pecas["saias_%d" % e], pecas["tras_%d" % e] = frente(fr, e), saias(fl, e), tras(tr, e)
        escrever(os.path.join(raiz, k, "pecas.glb"), pecas)
        print("  ", {n: sum(len(t) for q in p.f.values() for t in q) for n, p in pecas.items()})
    json.dump(info, open(fj, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
