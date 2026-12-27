#!/usr/bin/env python3
"""Monta as arvores a partir dos cartoes fotografados por build_nature.py e fotografa os impostores para longe.
Uso: build_vegetation.py PASTA_CARTOES PASTA_POLYHAVEN PASTA_JOGO      (precisa de bpy)"""
import sys, os, math, struct, json, gzip, numpy as np
from scipy import ndimage as nd
from PIL import Image
CART, PH, JOGO = sys.argv[1:4]; TX = JOGO + '/texturas'; KIND = ['euc', 'pin', 'oak', 'oli', 'bush']; C = 1024
def dilatar(a, lim=100):
    """espalha a cor para fora do alfa, para nao haver halos nos niveis de mipmap"""
    al = a[..., 3] > lim; ix = nd.distance_transform_edt(~al, return_distances=False, return_indices=True); b = a.copy(); b[..., :3] = a[..., :3][tuple(ix)]; return b
def cor(a, g): b = a.astype(np.float32); b[..., :3] = 255 * (b[..., :3] / 255) ** g[3] * np.array(g[:3]); return np.clip(b, 0, 255).astype(np.uint8)
TOM = dict(euc=(.98, 1.0, .92, .84), pin=(1.05, 1.22, .92, .80), oak=(1.05, 1.0, .78, .86), oli=(1.0, 1.02, .95, .84), bush=(1.0, 1.0, .85, .88))
at = np.zeros((2 * C, 3 * C, 4), np.uint8)
for i, k in enumerate(KIND):
    a = np.asarray(Image.open(f'{CART}/{k}_cor.png').convert('RGBA')); ys, xs = np.nonzero(a[..., 3] > 100); m = 6; q = Image.fromarray(a[max(0, ys.min() - m):ys.max() + m, max(0, xs.min() - m):xs.max() + m]).resize((C - 16, C - 16), Image.LANCZOS)
    cel = np.zeros((C, C, 4), np.uint8); cel[8:-8, 8:-8] = np.asarray(q); at[i // 3 * C:i // 3 * C + C, i % 3 * C:i % 3 * C + C] = cor(dilatar(cel), TOM[k])
Image.fromarray(at).save(TX + '/folhagem.png')
er = np.concatenate([cor(dilatar(np.asarray(Image.open(f'{CART}/{k}_cor.png').convert('RGBA'))), g)[512:] for k, g in (('erva1', (1.05, 1, .8, .85)), ('erva2', (1, .97, .85, .85)), ('erva3', (1.05, 1, .8, .85)), ('feto', (.95, .95, .8, .95)))], 1); Image.fromarray(er).save(TX + '/erva.png')
for i, (n, esc) in enumerate((('bark_bluegum/Diffuse', 1), ('pine_bark/Diffuse', 1), ('jacaranda_tree/textures/jacaranda_tree_branches_diff_1k', 1))): Image.open(f'{PH}/{n}.jpg').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(f'{TX}/casca{i}.png')
def tree(k, sd):
    r = np.random.default_rng(sd); A = [[] for _ in range(6)]; nb = 0; casca = [0, 1, 2, 2, 2][k]
    def add(p, n, uv, c, ix, sw):
        nonlocal nb; p = np.array(p, float); m = len(p); A[0].append(p); A[1].append(np.array(n, float)); A[2].append(np.array(uv, float)); A[3].append(np.c_[np.broadcast_to(sw, m), np.zeros(m)]); A[4].append(np.tile(c, (m, 1))); A[5].append(np.array(ix) + nb); nb += m
    def limb(P, R, seg=6, sw=(0, 0), rug=0.):
        """tubo suave por uma sequencia de pontos, com a grossura irregular da casca"""
        P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; v, n, uv = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; ref = np.array([.3, .1, 1.]); per = max(1, round(2 * math.pi * R[0] / .55))
        for i in range(len(P)):
            s = np.cross(T[i], ref); s /= np.linalg.norm(s); t = np.cross(T[i], s)
            for j in range(seg + 1): an = 2 * math.pi * (j % seg) / seg; o = s * math.cos(an) + t * math.sin(an); v.append(P[i] + o * R[i] * (1 + rug * math.sin(an * 3 + i))); n.append(o); uv.append([-1 - per * j / seg, L[i] / .55 / 2])
        m = seg + 1; ix = [q for i in range(len(P) - 1) for j in range(seg) for q in (i * m + j, i * m + j + 1, i * m + j + m, i * m + j + 1, i * m + j + m + 1, i * m + j + m)]; add(v, n, uv, [1, 1, 1, casca / 4], ix, np.repeat(np.linspace(*sw, len(P)), m))
    def tufo(c, s, cc, cr, col, cima=None, n2=2):
        """dois cartoes cruzados e dobrados: dao volume visto de qualquer lado"""
        c = np.array(c); y = r.normal(size=3) if cima is None else np.array(cima, float) + r.normal(0, .18, 3); y /= np.linalg.norm(y); q = np.cross(y, r.normal(size=3)); q /= np.linalg.norm(q); o = (c - cc) / cr; ao = float(np.clip(np.linalg.norm(o), 0, 1)); g = col * (.50 + .50 * ao ** 1.4) * r.uniform(.84, 1.14); u0, v0 = (k % 3) / 3, (k // 3) / 2; e = .002; fl = r.random() < .5
        for w in range(n2):
            x = q if w == 0 else np.cross(y, q); f = np.cross(x, y); v, nn, uv = [], [], []
            for j in (-1, 1):
                for i in (-1, 0, 1): p = c + x * s * i + y * s * j + f * (.22 * s * (abs(i) - .5)); v.append(p); d = (p - cc) / cr; d = d / (np.linalg.norm(d) + .01) * .85 + [0, .35, 0]; nn.append(d / np.linalg.norm(d)); uv.append((u0 + e + ((-i if fl else i) * .5 + .5) * (1 / 3 - 2 * e), v0 + e + (.5 - .5 * j) * (.5 - 2 * e)))
            add(v, nn, uv, [*g, 1], [0, 1, 4, 0, 4, 3, 1, 2, 5, 1, 5, 4], .35 + .65 * ao)
    W = np.array([1., 1, 1])
    if k == 0:      # eucalipto: fuste alto e copa estreita, folhagem pendente
        H = 21; l = r.normal(0, .5, 2); eixo = lambda t: np.array([l[0] * t * t + .12 * math.sin(5 * t), H * t, l[1] * t * t + .1 * math.cos(4 * t) - .1]); limb([eixo(t) - [0, .3 * (t == 0), 0] for t in np.linspace(0, .95, 9)], np.interp(np.linspace(0, .95, 9), [0, .04, .5, 1], [.27, .19, .13, .03]), 10, (0, .5), .05); cc = eixo(.70); cr = np.array([2.7, H * .31, 2.7])
        for i in range(20):
            t = .40 + .54 * i / 20; a = i * 2.4; b = eixo(t); L = 2.7 * math.sin(math.pi * np.clip((t - .33) / .70, .1, .93)) + .4; m = b + [math.cos(a) * L * .5, L * .55, math.sin(a) * L * .5]; e = b + [math.cos(a) * L, L * .78, math.sin(a) * L]; limb([b, m, e], [.055, .035, .012], 5, (.3, .6))
            for q in range(6): tufo(b + (e - b) * r.uniform(.4, 1.1) + r.normal(0, .36, 3), r.uniform(.75, 1.1), cc, cr, W, (0, 1, 0))
    elif k == 1:    # pinheiro-bravo: tronco avermelhado, copa alta e aberta
        H = 16; eixo = lambda t: np.array([.35 * math.sin(2.2 * t), H * t, .25 * math.sin(3 * t + 1) - .2]); T = np.linspace(0, .96, 8); limb([eixo(t) - [0, .3 * (t == 0), 0] for t in T], np.interp(T, [0, .04, .5, 1], [.33, .25, .17, .04]), 10, (0, .4), .06); cc = eixo(.77); cr = np.array([3.4, H * .27, 3.4])
        for i in range(5): t = .28 + .045 * i; a = i * 2.1; b = eixo(t); limb([b, b + [math.cos(a) * .7, .05, math.sin(a) * .7]], [.04, .01], 4)      # ramos secos
        for i in range(22):
            t = .52 + .43 * i / 22; a = i * 2.4; b = eixo(t); L = 3.2 * (1 - (i / 22) ** 1.7) + .5; m = b + [math.cos(a) * L * .5, L * .06, math.sin(a) * L * .5]; e = b + [math.cos(a) * L, L * .30, math.sin(a) * L]; limb([b, m, e], [.07, .04, .015], 5, (.2, .5))
            for q in range(6): tufo(b + (e - b) * (.38 + .13 * q) + r.normal(0, .22, 3), r.uniform(.6, .9), cc, cr, W)
    elif k in (2, 3):   # folhosa (carvalho) e oliveira/fruteira
        H, Wd, tr = (10.5, 4.3, .24) if k == 2 else (4.0, 1.7, .11); limb([[0, -.3, 0], [.05, H * .10, .02], [-.04, H * .25, .05], [.1, H * .45, 0]], [tr * 1.4, tr, tr * .85, tr * .7], 10, (0, .1), .08); cc = np.array([0, H * .62, 0]); cr = np.array([Wd, H * .38, Wd])
        for i in range(12):
            a = i * 2.4; e = cc + np.array([math.cos(a) * Wd * .78, r.uniform(-.25, .75) * H * .3, math.sin(a) * Wd * .78]); b = np.array([.05, H * r.uniform(.22, .44), 0]); limb([b, b + (e - b) * .5 + [0, H * .05, 0] + r.normal(0, .1, 3), e], [tr * .5, tr * .25, .02], 6, (.1, .5))
        for _ in range(120 if k == 2 else 70): o = r.normal(size=3); o /= np.linalg.norm(o); b = 1 + .22 * math.sin(o[0] * 5 + sd) * math.cos(o[2] * 6); tufo(cc + o * cr * r.uniform(.5, 1) ** .5 * b, r.uniform(.85, 1.25) * (1 if k == 2 else .42), cc, cr, W)
    else:           # mato
        cc = np.array([0, .5, 0]); cr = np.array([1.1, .9, 1.1])
        for _ in range(17): a, q = r.uniform(0, 6.28), r.uniform(0, .75); s = r.uniform(.42, .72); tufo([math.cos(a) * q, s * .85, math.sin(a) * q], s, cc, cr, W, (math.cos(a) * q * .5, 1, math.sin(a) * q * .5))
    return [np.concatenate(q) for q in A]
import bpy
from mathutils import Vector
def impostor(k, G, hw, ht, az, fich):
    bpy.ops.wm.read_factory_settings(use_empty=True); p, n, uv, _, c, ix = G; me = bpy.data.meshes.new('a'); me.from_pydata(np.c_[p[:, 0], -p[:, 2], p[:, 1]].tolist(), [], ix.reshape(-1, 3).tolist()); lv = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', lv); u = uv.copy(); u[:, 1] = 1 - u[:, 1]; me.uv_layers.new(name='uv').data.foreach_set('uv', u[lv].astype('f4').ravel()); ca = me.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.c_[c[lv][:, :3], np.ones(len(lv))].astype('f4').ravel()); t = ix.reshape(-1, 3); tronco = uv[t[:, 0], 0] < -.5
    for im in (f'{TX}/folhagem.png', f'{TX}/casca{[0, 1, 2, 2, 2][k]}.png'):
        m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(im); ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 8; ao.inputs['Distance'].default_value = 1.6 if k < 3 else .6; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'c'; x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; nt.links.new(ti.outputs[0], x.inputs[0]); nt.links.new(vc.outputs[0], x.inputs[1]); g = nt.nodes.new('ShaderNodeMath'); g.operation = 'MULTIPLY_ADD'; g.inputs[1].default_value = .8; g.inputs[2].default_value = .35; nt.links.new(ao.outputs['AO'], g.inputs[0]); z = nt.nodes.new('ShaderNodeVectorMath'); z.operation = 'SCALE'; nt.links.new(x.outputs[0], z.inputs[0]); nt.links.new(g.outputs[0], z.inputs['Scale']); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(z.outputs[0], e.inputs[0]); s = e.outputs[0]
        if 'folh' in im: h = nt.nodes.new('ShaderNodeMath'); h.operation = 'GREATER_THAN'; h.inputs[1].default_value = .4; nt.links.new(ti.outputs['Alpha'], h.inputs[0]); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(h.outputs[0], mx.inputs[0]); nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1]); nt.links.new(s, mx.inputs[2]); s = mx.outputs[0]
        nt.links.new(s, o.inputs['Surface']); me.materials.append(m)
    me.polygons.foreach_set('material_index', tronco.astype(int)); me.update(); ob = bpy.data.objects.new('a', me); s = bpy.context.scene; s.collection.objects.link(ob); ob.rotation_euler[2] = az
    s.render.engine = 'CYCLES'; s.cycles.samples = 16; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.transparent_max_bounces = 32; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = 512, 1024; s.view_settings.view_transform = 'Standard'; s.render.image_settings.color_mode = 'RGBA'; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = ht; s.render.pixel_aspect_x = 1; s.render.pixel_aspect_y = 1
    ob.scale = (ht / 2 / (2 * hw), ht / 2 / (2 * hw), 1) if az == 0 else (ht / 2 / (2 * hw), ht / 2 / (2 * hw), 1); cam.location = (0, -80, ht / 2); cam.rotation_euler = (math.pi / 2, 0, 0); s.render.filepath = fich; bpy.ops.render.render(write_still=True); return np.asarray(Image.open(fich).convert('RGBA'))
body, hdr, ext = b'', [], []; imp = np.zeros((2048, 2560, 4), np.uint8)
for k in range(5):
    G = tree(k, 50 + k); p, n, uv, u2, c, ix = G; hdr.append([KIND[k], len(p), len(ix)]); body += b''.join(q.astype('<f4').tobytes() for q in (p, n, uv, u2, np.clip(c, 0, 1.3))) + ix.astype('<i4').tobytes()
    hw = float(np.hypot(p[:, 0], p[:, 2]).max()) * 1.01; ht = float(p[:, 1].max()) * 1.01; ext.append([hw, ht])
    for v in range(2): imp[v * 1024:v * 1024 + 1024, k * 512:k * 512 + 512] = dilatar(impostor(k, G, hw, ht, v * 1.7, f'/tmp/imp_{k}_{v}.png'), 90)
    print(KIND[k], len(ix) // 3, 'triangulos', flush=True)
Image.fromarray(imp).save(TX + '/impostores.png'); hj = json.dumps(dict(s=hdr, arv=0, ext=ext)).encode(); hj += b' ' * (-len(hj) % 4); raw = struct.pack('<i', len(hj)) + hj + body; open(TX + '/arvores.bin', 'wb').write(struct.pack('<i', len(raw)) + gzip.compress(raw, mtime=0))
