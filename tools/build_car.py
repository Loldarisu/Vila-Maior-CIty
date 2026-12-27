#!/usr/bin/env python3
"""Gera o modelo 3D do 'Vale 180 AMG-look' (hatchback proprio inspirado nas dimensoes publicas do W176; sem marcas).
Uso: build_car.py saida.glb [render.png]"""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon
bpy.ops.wm.read_factory_settings(use_empty=True)
COL = bpy.context.scene.collection
def mat(n, c, m=0, r=.5, coat=0, em=None, a=1):
    M = bpy.data.materials.new(n); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .03
    if em: b.inputs['Emission Color'].default_value = (*em, 1); b.inputs['Emission Strength'].default_value = 1
    return M
M = dict(pintura=mat('pintura', (.012, .012, .014), .55, .28, 1), vidro=mat('vidro', (.012, .014, .016), 0, .03, 1), preto=mat('preto', (.012, .012, .012), 0, .45), brilhante=mat('preto_brilhante', (.008, .008, .009), 0, .08, 1), linha=mat('linha', (.001, .001, .001), 0, .9), cromado=mat('cromado', (.75, .76, .78), 1, .12), jante=mat('jante', (.46, .47, .49), 1, .24, .5), jante_esc=mat('jante_escura', (.03, .03, .032), .8, .35), pneu=mat('pneu', (.014, .014, .015), 0, .82), disco=mat('disco', (.42, .41, .40), 1, .32), pinca=mat('pinca', (.45, .46, .48), .6, .35),
    farol=mat('farol', (.10, .11, .12), .3, .05, 1), led=mat('luz_dia', (.9, .95, 1), 0, .2, 0, (.9, .95, 1)), medio=mat('luz_medios', (.9, .92, 1), .2, .1, 0, (1, .96, .88)), stop=mat('luz_travao', (.35, .005, .005), 0, .08, 1, (1, .02, .01)), presenca=mat('luz_presenca', (.42, .008, .008), 0, .08, 1, (1, .02, .01)), marcha=mat('luz_marcha_atras', (.75, .75, .75), 0, .1, 1, (1, 1, 1)), pisca_e=mat('luz_pisca_esq', (.75, .32, .03), 0, .15, 1, (1, .42, .02)), pisca_d=mat('luz_pisca_dir', (.75, .32, .03), 0, .15, 1, (1, .42, .02)), matricula=mat('matricula', (.86, .87, .86), 0, .35),
    tab=mat('interior_escuro', (.022, .022, .024), 0, .62), tecido=mat('interior_tecido', (.035, .035, .038), 0, .9), teto=mat('interior_teto', (.10, .10, .105), 0, .95), alu=mat('interior_aluminio', (.45, .46, .48), 1, .35), ecra=mat('ecra', (.01, .01, .012), 0, .12), costura=mat('costura', (.35, .02, .02), 0, .8))
def mesh(n, v, f, m, smooth=True, parent=None):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(map(int, q)) for q in f]); me.materials.append(M[m]); o = bpy.data.objects.new(n, me); COL.objects.link(o); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth: me.shade_smooth()
    if parent: o.parent = parent
    return o
def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
I = lambda y, k: float(np.interp(y, [a for a, _ in reversed(k)], [b for _, b in reversed(k)]))
def smooth_interp(k):
    from scipy.interpolate import PchipInterpolator
    k = sorted(k); return PchipInterpolator([a for a, _ in k], [b for _, b in k])
WB = 1.3495
ztop = smooth_interp([(2.215, .70), (2.14, .765), (2.0, .815), (1.7, .885), (1.35, .94), (1.0, 1.0), (.8, 1.115), (.5, 1.275), (.22, 1.388), (-.1, 1.43), (-.5, 1.428), (-1.0, 1.395), (-1.45, 1.345), (-1.68, 1.31), (-1.80, 1.19), (-1.93, 1.04), (-1.99, .96), (-2.05, .84), (-2.075, .74)])
hwid = smooth_interp([(2.215, .60), (2.14, .73), (2.0, .815), (1.7, .868), (1.35, .888), (.9, .880), (0, .882), (-.9, .886), (-1.35, .890), (-1.7, .872), (-1.9, .82), (-2.0, .77), (-2.075, .67)])
belt = smooth_interp([(2.215, .62), (2.14, .69), (2.0, .755), (1.7, .84), (1.35, .885), (.9, .925), (0, .95), (-.9, .985), (-1.35, 1.0), (-1.7, .985), (-1.9, .95), (-2.0, .90), (-2.075, .70)])
zbot = smooth_interp([(2.215, .24), (2.1, .19), (1.8, .17), (.9, .165), (-1.0, .165), (-1.8, .20), (-2.0, .26), (-2.075, .33)])
ys = [2.215, 2.17, 2.08, 1.95, 1.78, 1.55, 1.35, 1.15, 1.0, .84, .62, .42, .22, 0, -.3, -.6, -.9, -1.15, -1.38, -1.55, -1.68, -1.76, -1.85, -1.94, -2.0, -2.045, -2.075]
rows = []
for y in ys:
    zt, w, b, z0 = [float(f(y)) for f in (ztop, hwid, belt, zbot)]; h = b - z0; pl = .03 * max(0, min(1, (1.3 - abs(y)) / .4))
    fl = max(0, 1 - abs(abs(y) - 1.3495) / .42); fl = fl * fl * (3 - 2 * fl); w2 = w + .022 * fl     # cavas mais largas, a acompanhar os pneus
    lo = [(0, z0), (w * .80, z0), (w * .955 - pl * .4 + (w2 - w * .955) * fl, z0 + .055), (w * .985 - pl + (w2 - w * .985) * fl, z0 + h * .32), (w * .992 - pl * .5 + (w2 - w * .992) * fl, z0 + h * .58), (w, z0 + h * .80), (w * .975, b)]
    if y >= 1.0: t = (.10, .22, .48); up_ = [(w - .055 - .02 * (2.2 - y), b + (zt - b) * .30), (w - .17, b + (zt - b) * .62), (w - .30, b + (zt - b) * .84), (.33, zt - .010), (0, zt)]
    elif y > -1.69:
        k = min(1, max(0, (1.0 - y) / .78)); k2 = min(1, max(0, (-1.0 - y) / .7)); rx = (.80 - .20 * k) - .055 * k2; rz = zt - .02 - .055 * k
        rz = max(rz, b + .03); up_ = [(w - .055, b + .022), (rx + .012, rz), (rx - .055, rz + (zt - rz) * .55), (.33, zt - .013), (0, zt)]
    else:
        k = min(1, (-1.69 - y) / .3); rx = .545 + .13 * k; rz = max(zt - .07 * (1 - k) - .01, b + .012); up_ = [(w - .06, b + .02 * (1 - k)), (rx + .01, rz), (rx - .06, rz + (zt - rz) * .6), (.33, zt - .008), (0, zt)]
    r = []
    for i, (x, z) in enumerate(lo + up_):
        q = (x / max(w, .01)); yy = y
        if y > 1.6: yy = y - (.26 * q ** 2.6) * (y - 1.6) / .615         # planta arredondada da frente
        if y < -1.6: yy = y + (.17 * q ** 2.8) * (-1.6 - y) / .475
        r.append((x, yy, z))
    rows.append(r)
nr, V, F = len(rows[0]), [], []
for r in rows: V += r
for i in range(len(rows) - 1):
    for j in range(nr - 1): a = i * nr + j; F.append((a, a + 1, a + nr + 1, a + nr))
for i, s in ((0, 1), (len(rows) - 1, -1)):
    o = i * nr; k = nr
    for j in range(nr // 2 - 1): F.append((o + j, o + j + 1, o + k - 2 - j, o + k - 1 - j))
body = mesh('carrocaria', V, F, 'pintura'); m = body.modifiers.new('m', 'MIRROR'); m.use_clip = True; m.merge_threshold = .002; s = body.modifiers.new('s', 'SUBSURF'); s.levels = 3
apply(body); bm = bmesh.new(); bm.from_mesh(body.data); BVH = BVHTree.FromBMesh(bm); bm.free()
def ray(o, d): h, n, _, _ = BVH.ray_cast(Vector(o), Vector(d)); return h, n
VIEW = dict(lado=lambda a, b: ((3, a, b), (-1, 0, 0)), frente=lambda a, b: ((a, 4, b), (0, -1, 0)), tras=lambda a, b: ((a, -4, b), (0, 1, 0)), topo=lambda a, b: ((a, b, 3), (0, 0, -1)))
def spline(p, n=8, closed=True):
    p = np.array(p, float); m = len(p); out = []
    for i in range(m if closed else m - 1):
        g = lambda k: p[k % m] if closed else p[min(max(k, 0), m - 1)]
        for t in np.arange(n) / n: a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: out.append(p[-1])
    return np.array(out)
def rounded(p, r=.02, n=4):
    p = np.array(p, float); out = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(r, lu * .45, lv * .45); s, e = b + u / lu * q, b + v / lv * q
        for t in np.linspace(0, 1, n): out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    return np.array(out)
def patch(n, view, poly, m, off=.004, both=False, step=.028, flip_m=None, depth=0):
    """Projecta um contorno 2D sobre a carrocaria (vidros, farois, grelhas...)."""
    import shapely, mapbox_earcut as ec; from shapely.geometry import Polygon; obs = []
    P_ = Polygon(poly).buffer(0); x0, z0, x1, z1 = P_.bounds; v, f = [], []
    for gx in np.arange(x0, x1, step):
        for gz in np.arange(z0, z1, step):
            c = P_.intersection(shapely.box(gx, gz, gx + step, gz + step))
            for q in getattr(c, 'geoms', [c]):
                if q.geom_type != 'Polygon' or q.area < 1e-7: continue
                r = np.array(q.exterior.coords)[:-1]; t = ec.triangulate_float64(r, np.array([len(r)], np.uint32)).reshape(-1, 3); hs = []
                for a in r:
                    h, nn = ray(*VIEW[view](*a)); hs.append(h + nn * off if h else None)
                for k in t:
                    if all(hs[i] is not None for i in k): f.append((len(v), len(v) + 1, len(v) + 2)); v += [hs[i] for i in k]
    for s in ((1, -1) if both else (1,)):
        o = mesh(n + ('_e' if s < 0 else ''), [(p[0] * s, p[1], p[2]) for p in v], f, (flip_m if s < 0 and flip_m else m)); c = body.matrix_world @ Vector((0, 0, .7))
        me = o.data; flip = sum(1 if pl.normal.dot(ray_n(pl.center)) < 0 else -1 for pl in me.polygons); 
        if flip > 0: me.flip_normals()
        obs.append(o)
    return obs
def ray_n(c): return BVH.find_nearest(Vector(c))[1]
def seam(view, pts, w=.0045, both=True, m='linha', off=.0012, closed=False, sm=True):
    p = spline(pts, 10, closed) if sm else np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.linspace(0, L[-1], max(3, int(L[-1] / .02))); p = np.c_[np.interp(s, L, p[:, 0]), np.interp(s, L, p[:, 1])]
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.c_[-t[:, 1], t[:, 0]]; v, f = [], []
    for i, (a, b) in enumerate(zip(p + n * w / 2, p - n * w / 2)):
        for q in (a, b): h, nn = ray(*VIEW[view](*q)); v.append(h + nn * off if h else None)
    for i in range(len(p) - 1):
        k = (2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2)
        if all(v[j] is not None for j in k): f.append(k)
    v = [q if q is not None else (0, 0, .5) for q in v]
    for s_ in ((1, -1) if both else (1,)): o = mesh('junta', [(q[0] * s_, q[1], q[2]) for q in v], f, m, False); [o.data.flip_normals() if sum(1 if pl.normal.dot(ray_n(pl.center)) < 0 else -1 for pl in o.data.polygons) > 0 else None]
# ---- vidros
patch('vidro_lat', 'lado', rounded([(.80, .985), (.60, 1.125), (.28, 1.275), (-.05, 1.335), (-.55, 1.342), (-1.0, 1.312), (-1.30, 1.235), (-1.48, 1.095), (-1.36, 1.055), (-.6, 1.012), (.2, .985)], .05), 'vidro', .003, True)
patch('para_brisas', 'topo', [(x, y) for x, y in np.r_[np.c_[np.linspace(-.72, .72, 21), .985 - .20 * np.linspace(-1, 1, 21) ** 2], np.c_[np.linspace(.575, -.575, 21), .265 - .05 * np.linspace(1, -1, 21) ** 2]]], 'vidro', .003)
patch('oculo', 'tras', rounded([(-.60, 1.045), (.60, 1.045), (.52, 1.25), (.40, 1.285), (-.40, 1.285), (-.52, 1.25)], .05), 'vidro', .003)
for x in ([(-.02, 1.335), (-.075, 1.0)], [(-1.02, 1.31), (-1.06, 1.05)]): seam('lado', x, .055 if x[0][0] > -.5 else .03, m='brilhante', off=.005, sm=False)
seam('lado', [(.83, .972), (.2, .970), (-.6, .996), (-1.36, 1.038), (-1.50, 1.085)], .014, m='cromado', off=.004)
# ---- juntas das portas, capot, mala
seam('lado', [(.90, .93), (.93, .75), (.92, .45), (.88, .27)]); seam('lado', [(-.05, .965), (-.09, .7), (-.09, .27)]); seam('lado', [(.88, .262), (.3, .255), (-.09, .255), (-.80, .262)]); seam('lado', [(-1.10, 1.02), (-1.09, .92), (-.99, .72), (-.86, .5), (-.80, .262)])
seam('lado', [(2.02, .60), (1.76, .58), (1.72, .50)]); seam('lado', [(-1.76, .52), (-1.80, .66), (-1.98, .67)])
seam('topo', [(.735, .93), (.72, 1.3), (.66, 1.75), (.50, 2.04), (.25, 2.12), (0, 2.135)]); seam('tras', [(.0, .60), (.42, .60), (.53, .64), (.58, .80)]); seam('tras', [(.0, 1.31), (.44, 1.30), (.56, 1.22), (.63, 1.02)])
for dz in (0,): seam('lado', [(1.0, .80), (.4, .815), (-.4, .84), (-1.15, .875)], .006, off=.0015, m='preto')       # vinco superior
# ---- frente
gr = rounded([(-.40, .665), (-.455, .59), (-.36, .475), (.36, .475), (.455, .59), (.40, .665)], .05); patch('grelha', 'frente', gr, 'preto', .004)
for x in np.arange(-.39, .4, .052):
    for z in np.arange(.505, .655, .033):
        if abs(x) < .43 - abs(z - .59) * .9: patch('ponto', 'frente', [(x - .009, z - .006), (x + .009, z - .006), (x + .009, z + .006), (x - .009, z + .006)], 'cromado', .010, step=.1)
for z in (.565, .588): patch('barra', 'frente', rounded([(-.43, z), (.43, z), (.43, z + .013), (-.43, z + .013)], .005), 'cromado', .016)
seam('frente', np.r_[gr, gr[:1]], .013, both=False, m='brilhante', off=.008, sm=False)
fr = rounded([(.445, .69), (.60, .742), (.735, .775), (.765, .72), (.735, .625), (.62, .585), (.50, .60)], .035); patch('farol', 'frente', fr, 'farol', .003, True)
patch('dia', 'frente', spline([(.475, .628), (.60, .603), (.725, .640), (.75, .705), (.737, .708), (.712, .653), (.60, .620), (.482, .643)], 5), 'led', .008, True)
for cx in (.565, .665):
    a = np.linspace(0, 2 * math.pi, 25)[:-1]; patch('medio', 'frente', np.c_[cx + .036 * np.cos(a), .672 + (cx - .565) * .15 + .036 * np.sin(a)], 'medio', .007, True); patch('aro', 'frente', np.c_[cx + .045 * np.cos(a), .672 + (cx - .565) * .15 + .045 * np.sin(a)], 'brilhante', .005, True)
patch('pisca', 'frente', spline([(.50, .706), (.60, .738), (.71, .762), (.712, .752), (.60, .724), (.505, .694)], 4), 'pisca_d', .008, True, flip_m='pisca_e')
patch('entrada_c', 'frente', rounded([(-.40, .41), (.40, .41), (.46, .27), (-.46, .27)], .03), 'preto', .003)
patch('entrada_l', 'frente', rounded([(.52, .47), (.76, .50), (.745, .33), (.56, .285)], .04), 'preto', .003, True); patch('lamina', 'frente', rounded([(.50, .375), (.755, .405), (.755, .390), (.50, .358)], .005), 'brilhante', .012, True); patch('split', 'frente', rounded([(-.62, .262), (.62, .262), (.60, .238), (-.60, .238)], .008), 'brilhante', .012)
patch('matr_f', 'frente', [(-.26, .425), (.26, .425), (.26, .535), (-.26, .535)], 'matricula', .026)
# ---- traseira
rl = rounded([(.335, .80), (.345, .925), (.55, .955), (.76, .955), (.79, .86), (.72, .775), (.55, .765)], .035); patch('farolim', 'tras', rl, 'presenca', .004, True); patch('stop', 'tras', rounded([(.44, .855), (.70, .87), (.72, .90), (.44, .905)], .012), 'stop', .008, True); patch('pisca_t', 'tras', rounded([(.50, .812), (.70, .818), (.71, .843), (.50, .838)], .01), 'pisca_d', .008, True, flip_m='pisca_e'); patch('ma', 'tras', rounded([(.36, .815), (.47, .815), (.47, .85), (.36, .85)], .01), 'marcha', .008, True)
patch('difusor', 'tras', rounded([(-.60, .41), (.60, .41), (.52, .285), (-.52, .285)], .03), 'preto', .004)
for x in (-.24, -.08, .08, .24): patch('aleta', 'tras', [(x - .006, .29), (x + .006, .29), (x + .006, .40), (x - .006, .40)], 'brilhante', .02)
patch('escape', 'tras', rounded([(.36, .305), (.55, .315), (.55, .375), (.36, .375)], .025), 'cromado', .012, True); patch('escape_i', 'tras', rounded([(.375, .316), (.535, .325), (.535, .364), (.375, .364)], .02), 'linha', .016, True)
patch('matr_t', 'tras', [(-.26, .665), (.26, .665), (.26, .775), (-.26, .775)], 'matricula', .016); patch('puxador', 'tras', rounded([(-.30, .79), (.30, .79), (.30, .812), (-.30, .812)], .006), 'cromado', .016); patch('stop3', 'tras', rounded([(-.16, 1.300), (.16, 1.300), (.16, 1.313), (-.16, 1.313)], .003), 'stop', .012)
# ---- cavas das rodas
for y in (WB, -WB):
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=.352, depth=2.4, location=(0, y, .325), rotation=(0, math.pi / 2, 0)); c = bpy.context.object
    b = body.modifiers.new('b', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = c; b.solver = 'EXACT'; apply(body); bpy.data.objects.remove(c)
    for s_ in (1, -1):
        v, f = [], []; a = np.linspace(-.18, math.pi + .18, 49); prof = []
        for q in a:
            yy, zz = y + .352 * math.cos(q), .325 + .352 * math.sin(q); h, n = ray((3, yy, zz), (-1, 0, 0)); prof.append(h.x if h else .84)
        for q, x in zip(a, prof):
            for rr, xx in ((.368, x + .001), (.356, x + .009), (.346, x + .004), (.346, x - .30)): v.append((s_ * xx, y + rr * math.cos(q), .325 + rr * math.sin(q)))
        for i in range(48):
            for j in range(3): k = i * 4 + j; f.append((k, k + 1, k + 5, k + 4))
        o = mesh('cava', v, [q for q in f if q[0] % 4 < 2], 'pintura'); o = mesh('forro', v, [q for q in f if q[0] % 4 == 2] + [], 'preto')
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .30)); u = bpy.context.object; u.scale = (1.05, 3.5, .20); u.data.materials.append(M['preto']); u.name = 'fundo'
for y in (WB, -WB): bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, .48)); u = bpy.context.object; u.scale = (1.08, .78, .42); u.data.materials.append(M['preto'])
def box_(n, c, d, m, r=.01, rot=(0, 0, 0), parent=None, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.name = n; o.scale = d; bpy.context.view_layer.update(); o.data.transform(__import__('mathutils').Matrix.Diagonal((*d, 1))); o.scale = (1, 1, 1); o.data.materials.append(M[m]); b = o.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = seg; apply(o); o.data.shade_smooth()
    if parent: o.parent = parent
    return o
# espelhos, puxadores, saia, spoiler
for s_ in (1, -1):
    v, f = [], []; rng = [(.80, .72), (.0, 1), (-.35, .98), (-.42, .9)]
    for t, k in ((-1, .55), (-.6, .88), (0, 1), (.55, .92), (1, .5)):
        for q in np.linspace(0, 2 * math.pi, 17)[:-1]: v.append((s_ * (.955 + t * .095), .665 + .062 * k * math.cos(q) * (1.3 if math.cos(q) > 0 else .6), 1.015 + .066 * k * math.sin(q)))
    for i in range(4):
        for j in range(16): f.append((i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j))
    f += [tuple(range(16)), tuple(range(64, 80))]; o = mesh('espelho', v, f, 'pintura'); k = o.modifiers.new('s', 'SUBSURF'); k.levels = 1; apply(o)
    box_('espelho_vidro', (s_ * .955, .626, 1.015), (.15, .006, .095), 'cromado', .003); box_('espelho_base', (s_ * .865, .685, .965), (.09, .05, .03), 'brilhante', .008); box_('repetidor', (s_ * .975, .728, 1.0), (.10, .03, .010), 'pisca_d' if s_ > 0 else 'pisca_e', .003)
    for y in (.08, -.88): h, n = ray((3, y, .845 + (.03 if y < 0 else 0)), (-1, 0, 0)); box_('manipulo', (s_ * (h.x + .014), y, h.z), (.022, .19, .026), 'pintura', .009)
    h, _ = ray((3, 0, .235), (-1, 0, 0)); box_('saia', (s_ * (h.x + .002), 0, .20), (.05, 1.92, .055), 'pintura', .014)
box_('spoiler', (0, -1.665, 1.308), (1.04, .20, .024), 'pintura', .010, (math.radians(9), 0, 0)); box_('barbatana', (0, -1.35, 1.362), (.03, .13, .045), 'pintura', .012, (.14, 0, 0))
# ---- rodas 225/40 R18
def lathe(n, prof, m, seg=72, parent=None):
    v, f = [], []; k = len(prof)
    for a in np.linspace(0, 2 * math.pi, seg + 1)[:-1]: v += [(x, r * math.cos(a), r * math.sin(a)) for x, r in prof]
    for i in range(seg):
        for j in range(k - 1): f.append((i * k + j, i * k + j + 1, ((i + 1) % seg) * k + j + 1, ((i + 1) % seg) * k + j))
    return mesh(n, v, f, m, True, parent)
wheel = bpy.data.objects.new('roda', None); COL.objects.link(wheel)
lathe('pneu', [(-.100, .232), (-.112, .262), (-.110, .295), (-.098, .312), (-.088, .3185), (-.050, .3186), (-.049, .311), (-.042, .311), (-.041, .3186), (-.004, .3186), (-.003, .311), (.003, .311), (.004, .3186), (.041, .3186), (.042, .311), (.049, .311), (.050, .3186), (.088, .3185), (.098, .312), (.110, .295), (.112, .262), (.100, .232)], 'pneu', 72, wheel)
lathe('aro', [(.103, .230), (.106, .236), (.100, .238), (.094, .230), (.080, .216), (.030, .206), (-.095, .212), (-.100, .232)], 'jante', 72, wheel); lathe('cubo', [(.075, .001), (.075, .030), (.070, .036), (.060, .040), (.052, .075), (.03, .078)], 'jante', 48, wheel); lathe('tampa', [(.079, .001), (.079, .026), (.076, .029)], 'brilhante', 32, wheel)
for k in range(5):
    for d_ in (-.165, .165):
        v, f = [], []; N_ = 9
        for i in range(N_):
            t = i / (N_ - 1); r = .055 + t * .172; a = k * 2 * math.pi / 5 + d_ * (.55 + .62 * t); w = .0135 - .002 * t; x = .066 + .010 * math.sin(t * math.pi) + .022 * t ** 3; c, s = math.cos(a), math.sin(a)
            for dx, dw in ((0, -.55), (0, .55), (-.012, 1), (-.045, .9), (-.045, -.9), (-.012, -1)): v.append((x + dx, r * c - dw * w * s, r * s + dw * w * c))
        for i in range(N_ - 1):
            for j in range(6): f.append((i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j))
        mesh('raio', v, f, 'jante', False, wheel)
    a = (k + .5) * 2 * math.pi / 5; bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.008, depth=.02, location=(.056, .056 * math.cos(a), .056 * math.sin(a)), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(M['jante_esc']); o.parent = wheel
brake = bpy.data.objects.new('travao', None); COL.objects.link(brake); lathe('disco', [(.012, .07), (.014, .148), (-.012, .148), (-.012, .07)], 'disco', 60, brake); lathe('campanula', [(.03, .001), (.03, .068), (.012, .072)], 'jante_esc', 32, brake)
v, f = [], []
for a in np.linspace(-.42, .42, 9):
    for x, r in ((-.042, .098), (.046, .098), (.050, .165), (-.042, .165)): v.append((x, -r * math.cos(a), r * math.sin(a)))
for i in range(8):
    for j in range(4): f.append((i * 4 + j, i * 4 + (j + 1) % 4, (i + 1) * 4 + (j + 1) % 4, (i + 1) * 4 + j))
f += [(0, 1, 2, 3), (32, 33, 34, 35)]; mesh('pinca', v, f, 'pinca', False, brake)
# ---- habitaculo (visivel na camara interior) condutor a esquerda
inn = bpy.data.objects.new('interior', None); COL.objects.link(inn); bx = lambda *a, **k: box_(*a, parent=inn, **k)
def loft(n, secs, m):  # seccoes (y, z) ao longo de x
    v, f = [], []; k = len(secs[0][1])
    for x, p in secs: v += [(x, a, b) for a, b in p]
    for i in range(len(secs) - 1):
        for j in range(k - 1): f.append((i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j))
    o = mesh(n, v, f, m, True, inn); s = o.modifiers.new('s', 'SUBSURF'); s.levels = 2; apply(o)
dash = lambda dy, dz: [(1.02, .93), (.80, .945 + dz), (.62 + dy, .945 + dz), (.55 + dy, .915 + dz), (.545 + dy, .84), (.60, .76), (.66, .62), (.70, .45)]
loft('tablier', [(x, dash(dy, dz)) for x, dy, dz in ((-.76, .03, -.01), (-.66, .01, 0), (-.40, 0, 0), (-.05, .0, 0), (.1, .02, -.005), (.45, .03, -.005), (.70, .05, -.012), (.76, .06, -.015))], 'tab')
box = bx('faixa', (.32, .545, .868), (.74, .02, .055), 'alu', .006)
bx('pala', (-.36, .575, .998), (.37, .17, .016), 'tab', .007, (math.radians(-6), 0, 0)); [bx('pala_l', (x, .585, .955), (.016, .15, .085), 'tab', .007) for x in (-.54, -.18)]
bx('quadrante', (-.36, .545, .925), (.34, .012, .125), 'ecra', .004, (math.radians(-14), 0, 0))
bx('ecra_centro', (.02, .60, 1.012), (.235, .016, .135), 'ecra', .006, (math.radians(-6), 0, 0))
for x in (-.70, -.075, .02, .115, .70):  # difusores de ar
    o = lathe('ar', [(0, .040), (.012, .042), (.016, .036), (.010, .030), (-.01, .026)], 'alu', 28, inn); o.rotation_euler = (0, 0, -math.pi / 2); o.location = (x, .535, .868); o2 = lathe('ar_i', [(.004, .001), (.004, .030)], 'linha', 20, inn); o2.rotation_euler = (0, 0, -math.pi / 2); o2.location = (x, .532, .868); bx('ar_a', (x, .526, .868), (.055, .004, .006), 'alu', .001)
bx('consola', (.02, .30, .60), (.24, .62, .22), 'tab', .03); bx('consola2', (.02, -.12, .64), (.20, .36, .22), 'tab', .03); bx('comandos', (.02, .585, .775), (.24, .03, .07), 'tab', .008)
for i in range(6): bx('botao', (-.07 + i * .036, .566, .775), (.028, .01, .016), 'alu', .003)
bx('alavanca', (.02, .30, .775), (.022, .022, .13), 'alu', .008); bx('punho', (.02, .30, .85), (.052, .058, .065), 'tab', .02); bx('fole', (.02, .30, .715), (.12, .14, .03), 'tecido', .014)
for x, w in ((-.36, 1), (.38, 1)):
    bx('assento', (x, -.22, .50), (.50, .52, .16), 'tecido', .06); bx('encosto', (x, -.52, .82), (.48, .14, .62), 'tecido', .06, (math.radians(16), 0, 0)); bx('cabeca', (x, -.64, 1.18), (.26, .10, .18), 'tecido', .04, (math.radians(12), 0, 0)); [bx('lateral', (x + q * .23, -.22, .55), (.08, .50, .18), 'tab', .035) for q in (-1, 1)]
bx('piso', (0, .1, .33), (1.45, 1.9, .03), 'tecido', .005); bx('teto', (0, -.36, 1.385), (1.16, 1.42, .03), 'teto', .012); bx('testeira', (0, .27, 1.372), (1.12, .10, .025), 'teto', .010); bx('tras', (0, -1.25, .80), (1.3, .15, .55), 'tecido', .05)
for s_ in (1, -1):
    bx('porta', (s_ * .79, .1, .70), (.09, 1.75, .50), 'tab', .03); bx('porta_t', (s_ * .775, .1, .955), (.12, 1.80, .05), 'tab', .02); bx('braco', (s_ * .73, .05, .74), (.10, .62, .05), 'tecido', .02); bx('puxador_i', (s_ * .725, .36, .82), (.02, .14, .03), 'alu', .008)
    p0, p1 = Vector((s_ * .765, .90, .985)), Vector((s_ * .575, .22, 1.355)); d = p1 - p0; o = bx('pilar_a', (0, 0, 0), (.040, .060, d.length), 'teto', .012); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'X'); o.location = (p0 + p1) / 2
    bx('pilar_b', (s_ * .70, -.10, 1.16), (.05, .13, .46), 'teto', .015, (0, -s_ * math.radians(20), 0)); bx('calha', (s_ * .595, -.42, 1.365), (.06, 1.36, .04), 'teto', .02); bx('pilar_c', (s_ * .66, -1.25, 1.15), (.06, .35, .42), 'teto', .02, (0, -s_ * math.radians(20), 0))
bx('retrovisor_base', (0, .30, 1.315), (.03, .05, .06), 'tab', .01); bx('retrovisor', (0, .255, 1.275), (.25, .03, .068), 'tab', .014)
me = mesh('retrovisor_espelho', [(-.112, .238, 1.247), (.112, .238, 1.247), (.112, .238, 1.303), (-.112, .238, 1.303)], [(0, 1, 2, 3)], 'cromado', False, inn); me.data.uv_layers.new(); [setattr(me.data.uv_layers[0].data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
vol = bpy.data.objects.new('volante', None); COL.objects.link(vol); vol.parent = inn; vol.location = (-.36, .40, .90); vol.rotation_euler = (math.radians(-22), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=.182, minor_radius=.0165, major_segments=64, minor_segments=14, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.name = 'aro_volante'; o.data.materials.append(M['tab']); o.data.shade_smooth(); o.parent = vol
for v_ in o.data.vertices:                       # base achatada
    if v_.co.y < -.150: v_.co.y = -.150 + (v_.co.y + .150) * .25
    pass
box_('centro_v', (0, .012, 0), (.135, .05, .105), 'tab', .03, parent=vol); [box_('raio_v', (s_ * .115, .008, .0), (.13, .018, .030), 'tab', .008, parent=vol) for s_ in (1, -1)]; box_('raio_v3', (0, .008, -.10), (.036, .018, .12), 'tab', .008, parent=vol); [box_('patilha', (s_ * .135, .035, .045), (.045, .006, .05), 'tab', .003, parent=vol) for s_ in (1, -1)]
# ---- junta malhas por grupo/material
def join(par, nm):
    g = [o for o in COL.objects if o.type == 'MESH' and o.parent == par]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active = g[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); g = bpy.context.object; g.name = nm; return g
esp = [o for o in COL.objects if o.name.startswith('retrovisor_espelho')][0]; esp.parent = None; gl = join(vol, 'volante_malha'); join(inn, 'interior_malha'); join(wheel, 'roda_malha'); join(brake, 'travao_malha'); esp.parent = vol; ext = join.__call__ if 0 else None
g = [o for o in COL.objects if o.type == 'MESH' and o.parent is None]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active = body; bpy.ops.object.join(); body.name = 'exterior'; esp.parent = inn
print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in COL.objects if o.type == 'MESH'})
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True, export_apply=True)
if len(sys.argv) > 2:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 900, 520; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; sk = nt.nodes.new('ShaderNodeTexGradient'); bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0]); rp.color_ramp.elements[0].color = (.12, .12, .11, 1); rp.color_ramp.elements[1].color = (.9, 1.1, 1.5, 1); e = rp.color_ramp.elements.new(.02); e.color = (.9, .9, .9, 1); nt.links.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.2
    bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(mat('chao', (.18, .18, .18), 0, .8)); inn.hide_render = True
    for c in inn.children_recursive: c.hide_render = True
    for x in (-.785, .785):
        for y in (WB, -WB):
            if x == .785 and y == WB: wheel.location = brake.location = (x, y, .3186); continue
            for p_ in (wheel, brake):
                n = p_.copy(); COL.objects.link(n); n.location = (x, y, .3186); n.rotation_euler = (0, 0, math.pi if x < 0 else 0)
                for c in p_.children: q = c.copy(); COL.objects.link(q); q.parent = n
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); COL.objects.link(cam); sc.camera = cam; cam.data.lens = 50; l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = 3; l.rotation_euler = (.7, .4, .6); COL.objects.link(l)
    for k, (p, t) in enumerate([((4.2, 5.2, 1.7), (0, .2, .6)), ((4.4, -5.0, 1.7), (0, -.2, .6)), ((6.6, 0, 1.1), (0, 0, .65))]):
        cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = sys.argv[2].replace('.png', f'{k}.png'); bpy.ops.render.render(write_still=True)
