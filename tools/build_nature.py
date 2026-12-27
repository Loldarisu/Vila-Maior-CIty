#!/usr/bin/env python3
"""Fotografa com o Cycles plantas 3D reais (Poly Haven, CC0) para cartoes de folhagem: cor x oclusao e alfa.
Uso: build_nature.py PASTA_POLYHAVEN SAIDA [celulas]     (precisa de bpy). O resultado e lido por build_textures.py."""
import bpy, sys, os, math, numpy as np
from mathutils import Matrix, Vector
PH, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True); CEL = sys.argv[3].split(',') if len(sys.argv) > 3 else ['euc', 'pin', 'oak', 'oli', 'bush', 'erva1', 'erva2', 'erva3', 'feto']
RES = 1024
def limpar(): bpy.ops.wm.read_factory_settings(use_empty=True)
def carregar(n):
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{n}/{n}.gltf'); return [o for o in bpy.context.scene.objects if o.type == 'MESH']
def recortar(o, centro, raio, forma=(1, 1, 1)):
    """mantem so as faces cujo centro cai no elipsoide"""
    me = o.data; nf = len(me.polygons); c = np.empty(nf * 3); me.polygons.foreach_get('center', c); c = c.reshape(-1, 3)
    q_ = (c - centro) / (np.array(forma) * raio); rr_ = np.sqrt((q_ ** 2).sum(1)); az_ = np.arctan2(q_[:, 2], q_[:, 0]); k = rr_ < .78 + .14 * np.sin(5 * az_ + 1) + .08 * np.sin(11 * az_) if raio < 5 else rr_ < 9; import bmesh; nv = len(me.vertices)
    ls = np.empty(nf, int); me.polygons.foreach_get('loop_start', ls); lt = np.empty(nf, int); me.polygons.foreach_get('loop_total', lt); assert (lt == 3).all()
    vi = np.empty(nf * 3, int); me.loops.foreach_get('vertex_index', vi); co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); uv = np.empty(nf * 6); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); mi = np.empty(nf, int); me.polygons.foreach_get('material_index', mi)
    t = vi.reshape(-1, 3)[k]; u, inv = np.unique(t, return_inverse=True); m2 = bpy.data.meshes.new('rec'); m2.from_pydata((co[u] - centro).tolist(), [], inv.reshape(-1, 3).tolist()); m2.uv_layers.new().data.foreach_set('uv', uv[k].ravel()); [m2.materials.append(m) for m in me.materials]; m2.polygons.foreach_set('material_index', mi[k]); m2.update()
    q = bpy.data.objects.new('rec', m2); bpy.context.scene.collection.objects.link(q); q.matrix_world = Matrix(); bpy.data.objects.remove(o); return q
def materiais(modo, ao):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not b or not out: continue
        cor = b.inputs['Base Color']; alfa = b.inputs['Alpha']; escuro = m.blend_method != 'OPAQUE' if hasattr(m, 'blend_method') else True; escuro = escuro and ('grass' in m.name or 'leaves' in m.name or 'twigs' in m.name); e = nt.nodes.new('ShaderNodeEmission')
        if modo == 'cor':
            a = nt.nodes.new('ShaderNodeAmbientOcclusion'); a.samples = 6; a.inputs['Distance'].default_value = ao; g = nt.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY_ADD'; g.inputs[1].default_value = .72; g.inputs[2].default_value = .28; nt.links.new(a.outputs['AO'], g.inputs[0]); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'
            if cor.links: nt.links.new(cor.links[0].from_socket, v.inputs[0])
            else: v.inputs[0].default_value = cor.default_value[:3]
            nt.links.new(g.outputs[0], v.inputs['Scale']); nt.links.new(v.outputs[0], e.inputs['Color'])
        else:   # normal em espaco da camara, virada para ela
            geo = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeVectorTransform'); tr.vector_type = 'NORMAL'; tr.convert_from = 'WORLD'; tr.convert_to = 'CAMERA'; nt.links.new(geo.outputs['Normal'], tr.inputs[0]); ma = nt.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = (.5, .5, -.5); ma.inputs[2].default_value = (.5, .5, .5); nt.links.new(tr.outputs[0], ma.inputs[0]); nt.links.new(ma.outputs[0], e.inputs['Color'])
        s = e.outputs[0]
        if escuro and cor.links:     # o JPG perdeu o alfa: o fundo preto e transparente
            bw = nt.nodes.new('ShaderNodeRGBToBW'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .012; nt.links.new(cor.links[0].from_socket, bw.inputs[0]); nt.links.new(bw.outputs[0], gt.inputs[0]); mix = nt.nodes.new('ShaderNodeMixShader'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(gt.outputs[0], mix.inputs[0]); nt.links.new(t.outputs[0], mix.inputs[1]); nt.links.new(s, mix.inputs[2]); s = mix.outputs[0]
        elif alfa.links: mix = nt.nodes.new('ShaderNodeMixShader'); t = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(alfa.links[0].from_socket, mix.inputs[0]); nt.links.new(t.outputs[0], mix.inputs[1]); nt.links.new(s, mix.inputs[2]); s = mix.outputs[0]
        nt.links.new(s, out.inputs['Surface'])
def fotografar(nome, larg, alt, cx=0, cy=0, res=(RES, RES), spp=20, ao=.25, az=0):
    """camara ortografica a olhar para +Y (Blender Z para cima)"""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.transparent_max_bounces = 24; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = res; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('FIOS', '4'))
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(larg, alt); cam.data.clip_end = 400; a = math.radians(az); cam.location = (cx * math.cos(a) + 100 * math.sin(a), cx * math.sin(a) - 100 * math.cos(a), cy); cam.rotation_euler = (math.pi / 2, 0, a); s.camera = cam
    for modo in ('cor',):
        materiais(modo, ao); s.view_settings.view_transform = 'Standard' if modo == 'cor' else 'Raw'; s.render.filepath = f'{OUT}/{nome}_{modo}.png'; bpy.ops.render.render(write_still=True)
    print('feito', nome, flush=True)
def folha_material(img):
    m = bpy.data.materials.new('f'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color']); return m
def eucalipto():
    """ramo de eucalipto adulto: folhas lanceoladas pendentes; superficie de folha fotografada (shrub_02)"""
    r = np.random.default_rng(5); V, F, U, M = [], [], [], []; UVS = [(.565, .563, .045, .17, .67), (.262, .238, .055, .18, .69), (.772, .695, .034, .18, .58), (.925, .845, .034, .18, .58)]     # u da base, u da ponta, meia largura, v da base, v da ponta
    def folha(p, d, L, w, rot):
        d = d / np.linalg.norm(d); s = np.cross(d, [math.cos(rot), math.sin(rot), .2]); s /= np.linalg.norm(s); n = np.cross(s, d); u0, u1, uw, v0, v1 = UVS[r.integers(4)]; b = len(V); curva = r.uniform(-.25, .25)
        for i in range(8):
            t = i / 7; ww = w * math.sin(math.pi * min(1, t * .93 + .05) ** .75); c = p + d * L * t + s * curva * L * t * t + n * .06 * L * math.sin(3 * t)
            for j, k in ((-1, .25), (0, 0), (1, .25)): V.append(c + s * ww * j + n * ww * k); U.append((u0 + (u1 - u0) * t + uw * j * .8 * math.sin(math.pi * min(1, t * .93 + .05) ** .75), v0 + (v1 - v0) * t))
        for i in range(7):
            for j in range(2): q = b + i * 3 + j; F.append((q, q + 1, q + 4, q + 3)); M.append(0)
    def ramo(a, b, ra):
        d = b - a; s = np.cross(d, [.2, .9, .3]); s /= np.linalg.norm(s); t = np.cross(d, s); t /= np.linalg.norm(t); k0 = len(V)
        for q, rr in ((a, ra), (b, ra * .5)):
            for j in range(5): an = j * 2 * math.pi / 5; V.append(q + (s * math.cos(an) + t * math.sin(an)) * rr); U.append((.02, .5 + .1 * j))
        for j in range(5): F.append((k0 + j, k0 + (j + 1) % 5, k0 + 5 + (j + 1) % 5, k0 + 5 + j)); M.append(1)
    def cresce(p, d, L, dep):
        q = p + d * L; ramo(p, q, .006 * (dep + 1))
        for _ in range(int(L * (46 if dep < 2 else 14))): t = r.uniform(.1, 1); folha(p + d * L * t, np.array([r.normal(0, .42), r.normal(0, .42), -1]), r.uniform(.13, .24), r.uniform(.011, .018), r.uniform(0, 6.28))
        if dep:
            for _ in range(r.integers(4, 6)): e = d + r.normal(0, .62, 3); e /= np.linalg.norm(e); cresce(p + d * L * r.uniform(.3, 1), e, L * r.uniform(.5, .8), dep - 1)
    for i in range(3): a = i * 2.1 + .3; cresce(np.array([0, 0, .05]), np.array([math.cos(a) * .8, .25 * math.sin(a), .35 * math.sin(a * 1.7)]), .42, 2)
    me = bpy.data.meshes.new('e'); me.from_pydata([list(v) for v in V], [], F); uv = me.uv_layers.new(); UU = np.array(U); li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); uv.data.foreach_set('uv', UU[li].ravel()); me.materials.append(folha_material(f'{PH}/shrub_02/textures/shrub_02_diff_1k.jpg')); m2 = bpy.data.materials.new('r'); m2.use_nodes = True; m2.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.16, .10, .06, 1); me.materials.append(m2); me.polygons.foreach_set('material_index', M); me.update(); o = bpy.data.objects.new('e', me); bpy.context.scene.collection.objects.link(o)
    c = np.array(V); return c
for c in CEL:
    limpar()
    if c == 'euc': v = eucalipto(); lo, hi = np.percentile(v, 1, 0), np.percentile(v, 99, 0); fotografar(c, *([max(hi[0] - lo[0], hi[2] - lo[2]) * 1.0] * 2), (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2)
    elif c in ('pin', 'oak', 'oli', 'bush'):
        n, ob, ctr, R = dict(pin=('pine_sapling_medium', 'pine_sapling_medium_b_LOD0', None, .75), oak=('tree_small_02', None, None, .62), oli=('island_tree_02', None, None, .55), bush=('searsia_lucida', 'searsia_lucida_c_LOD0', None, 1.0))[c]
        O = carregar(n); o = next(q for q in O if ob is None or q.name.startswith(ob)); [bpy.data.objects.remove(q) for q in O if q is not o]
        co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); lo, hi = co.min(0), co.max(0); print(c, o.name, lo.round(2), hi.round(2), flush=True)
        # os vertices importados ja estao com Z para cima
        if c == 'bush': ctr = (lo + hi) / 2; q = recortar(o, ctr, 9); s = max((hi - lo)[[0, 2]]); fotografar(c, s, s, spp=20)
        else:
            from scipy.spatial import cKDTree; r = np.random.default_rng(2); am = co[r.choice(len(co), 60000)]; tr = cKDTree(am); cand = am[r.choice(len(am), 400)]; cnt = np.array([len(x) for x in tr.query_ball_point(cand, R * .6)]); rad = np.hypot(*(cand[:, :2] - (lo + hi)[:2] / 2).T); z = (cand[:, 2] - lo[2]) / (hi - lo)[2]; sc = cnt / cnt.max() + .35 * rad / rad.max() - (z < .35); ctr = cand[sc.argmax()]; q = recortar(o, ctr, R); fotografar(c, 2 * R, 2 * R)
    else:
        n = dict(erva1='grass_medium_01', erva2='grass_medium_02', erva3='grass_medium_01', feto='fern_02')[c]; O = carregar(n); r = np.random.default_rng(len(c) + ord(c[-1])); W = dict(erva1=.75, erva2=.95, erva3=.75, feto=1.3)[c]; q = {'erva1': 'mid', 'erva3': 'large', 'erva2': 'grass', 'feto': 'fern'}[c]; use = [o for o in O if q in o.name or (c != 'feto' and 'tall' in o.name)]
        for i in range({'feto': 5}.get(c, 46)):
            o = use[r.integers(len(use))]; k = bpy.data.objects.new('k', o.data); e = r.uniform(.85, 1.35); bpy.context.scene.collection.objects.link(k); k.location = (r.uniform(-.36, .36) * W, r.uniform(-.12, .12), 0); k.rotation_euler = (0, 0, r.uniform(0, 6.28)); k.scale = (e, e, e)
        [bpy.data.objects.remove(o) for o in O]; fotografar(c, W, W, 0, W / 2 - .004, ao=.12)
