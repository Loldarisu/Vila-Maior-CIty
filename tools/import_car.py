#!/usr/bin/env python3
"""Converte um modelo de carro (GLB) para o formato do jogo: exterior, interior, volante, roda e travao, com nomes de material que o jogo reconhece.
Uso: import_car.py modelo.(glb|fbx|obj|blend) mapa.json saida.glb
O mapa.json diz que objetos pertencem a cada grupo (expressoes regulares sobre o nome) e a que material do jogo corresponde cada material original.
Chaves facultativas: 'separar' (objetos a dividir por material, ficam 'objeto|material'), 'reduzir' ([regex, fracao de triangulos]), 'roda_raio' (raio final do pneu),
'soltos' ([objeto, novo nome, caixa [x0, y0, z0, x1, y1, z1] ou null, dentro]: passa para outro objeto as ilhas de malha que cabem na caixa, nos eixos do modelo),
'por_textura' ({material: [imagem, [[nome novo, [r, g, b]], ...]]}: divide um material pela cor que a textura tem em cada face), 'textura' num material (imagem a manter; caminhos a partir da pasta do modelo),
'espelhar' ([regex]: troca a esquerda com a direita, para passar um interior de volante a direita para a esquerda), 'roda_largura' (largura final do pneu), 'apagar_faces' ([regex sobre objeto/material]),
'aprumar' (z somado por metro de x, para modelos com a carrocaria torta; nao mexe nas rodas),
'travao_feito' (raio do disco, para modelos sem travoes), 'pintura_rali' (imagem projetada na carrocaria), 'matriculas' ([altura, 1 frente ou -1 tras, inclinacao]), 'pecas' (funcao de pecas_carro.py) e 'interior_feito' (funcao de interiores.py).
Eixos no fim: frente = +Y no Blender (-Z no jogo), chao em z = 0, roda direita com a face exterior em +X."""
import bpy, sys, json, re, math
from mathutils import Matrix, Vector
ent, cfg, sai = sys.argv[1:4]; C = json.load(open(cfg, encoding='utf-8'))
def sem_variantes(f):      # tira as variantes de cor (KHR_materials_variants), que o exportador voltaria a escrever
    import struct, tempfile
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); j.get('extensions', {}).pop('KHR_materials_variants', None); j['extensionsUsed'] = [x for x in j.get('extensionsUsed', []) if x != 'KHR_materials_variants']
    for m in j['meshes']:
        for q in m['primitives']: q.get('extensions', {}).pop('KHR_materials_variants', None)
    t = json.dumps(j).encode(); t += b' ' * (-len(t) % 4); r = b[20 + n:]; o = tempfile.NamedTemporaryFile(suffix='.glb', delete=False); o.write(b'glTF' + struct.pack('<II', 2, 20 + len(t) + len(r)) + struct.pack('<I', len(t)) + b'JSON' + t + r); o.close(); return o.name
bpy.ops.wm.read_factory_settings(use_empty=True)
if ent.lower().endswith('.obj'): bpy.ops.wm.obj_import(filepath=ent)
elif ent.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=ent)
elif ent.lower().endswith('.blend'):      # sem correr scripts guardados no ficheiro; os modificadores ficam aplicados
    bpy.ops.wm.open_mainfile(filepath=ent, use_scripts=False, load_ui=False); dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o.type == 'MESH']: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
else: bpy.ops.import_scene.gltf(filepath=sem_variantes(ent))
COL = bpy.context.scene.collection
import os; RAIZ = os.path.dirname(os.path.abspath(ent)); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def solto(o, nome, cx):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); vis = set(); sai_ = []; M = o.matrix_world
    for f in b.faces:
        if f in vis: continue
        vis.add(f); pilha = [f]; g = []
        while pilha:
            q = pilha.pop(); g.append(q)
            for v in q.verts:
                for h in v.link_faces:
                    if h not in vis: vis.add(h); pilha.append(h)
        P = [M @ v.co for q in g for v in q.verts]
        if all(cx[i] <= min(p[i] for p in P) and max(p[i] for p in P) <= cx[i + 3] for i in range(3)): sai_ += g
    if not sai_: b.free(); print('AVISO: nada solto para', nome); return
    fora = set(sai_); c = o.copy(); c.data = o.data.copy(); c.name = nome; COL.objects.link(c); idx = {f.index for f in sai_}
    for alvo, tirar in ((c, lambda f: f.index not in idx), (o, lambda f: f.index in idx)): k = bmesh.new(); k.from_mesh(alvo.data); bmesh.ops.delete(k, geom=[f for f in k.faces if tirar(f)], context='FACES'); k.to_mesh(alvo.data); k.free()
    b.free()
def por_textura(nome, img, cores):
    m = bpy.data.materials[nome]; im = bpy.data.images.load(os.path.join(RAIZ, img)); im.scale(512, 512); px = im.pixels[:]
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and nome in [q.name for q in o.data.materials if q]]:
        uv = o.data.uv_layers.active.data; k = [q.name if q else '' for q in o.data.materials].index(nome); ix = []
        for n, _ in cores: o.data.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)); ix.append(len(o.data.materials) - 1)
        for p in o.data.polygons:
            if p.material_index != k: continue
            u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total % 1; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total % 1; i = (int(v * 511) * 512 + int(u * 511)) * 4; c = px[i:i + 3]; p.material_index = ix[min(range(len(cores)), key=lambda j: sum((a - b) ** 2 for a, b in zip(c, cores[j][1])))]
def separar(o):
    if len(o.data.materials) < 2: return
    nome = o.name; antes = set(bpy.data.objects); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT')
    for x in [o] + [x for x in bpy.data.objects if x not in antes]:
        if x.data.polygons: x.name = nome + '|' + x.data.materials[x.data.polygons[0].material_index].name
def reduzir(o, k):
    bpy.context.view_layer.objects.active = o; w = o.modifiers.new('w', 'WELD'); w.merge_threshold = max(o.dimensions) * 2e-5 / max(o.matrix_world.to_scale()); bpy.ops.object.modifier_apply(modifier='w')
    if o.data.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
    if k < 1: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = k; bpy.ops.object.modifier_apply(modifier='d')
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(38))
bpy.context.view_layer.update()
for obj, nome, cx in C.get('soltos', []): solto(bpy.data.objects[obj], nome, cx)
for n, (img, cores) in C.get('por_textura', {}).items(): por_textura(n, img, cores)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    o.data = o.data.copy() if o.data.users > 1 else o.data
    if any(re.search(r, o.name) for r in C.get('separar', [])): separar(o)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    k = next((k for r, k in C.get('reduzir', []) if re.search(r, o.name)), None)
    if k == 0: bpy.data.objects.remove(o)
    elif k: reduzir(o, k)
bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o.type == 'MESH']
T = Matrix.Translation((C.get('desviar', 0), C.get('avancar', 0), C.get('subir', 0))) @ Matrix.Diagonal((*C.get('escala', [1, 1, 1]), 1)) @ Matrix.Rotation(math.radians(C.get('rodar', 0)), 4, 'Z')
if C.get('aprumar'):
    for o in L:
        if not any(re.search(r, o.name) for g in ('roda', 'travao') for r in C['grupos'].get(g, [])): S = Matrix(); S[2][0] = C['aprumar']; o.matrix_world = S @ o.matrix_world
    bpy.context.view_layer.update()
if C.get('espelhar'):
    for o in L:
        if any(re.search(r, o.name) for r in C['espelhar']): o.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)) @ o.matrix_world
    bpy.context.view_layer.update()
for r in C.get('apagar_faces', []):
    import bmesh
    for o in L:
        ix = {i for i, m in enumerate(o.data.materials) if m and re.search(r, o.name + '/' + m.name)}
        if ix: k = bmesh.new(); k.from_mesh(o.data); bmesh.ops.delete(k, geom=[f for f in k.faces if f.material_index in ix], context='FACES'); k.to_mesh(o.data); k.free()
# ---- materiais do jogo
MAT = {}
def material(nome, obj=''):      # as regras com '/' olham para 'objeto/material'
    for r, d in C['materiais']:
        if re.search(r, obj + '/' + nome if '/' in r else nome): break
    else: d = {'nome': 'preto', 'cor': [.02, .02, .02], 'rug': .6}
    n = d['nome']
    if n in MAT: return MAT[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*d['cor'], 1); b.inputs['Metallic'].default_value = d.get('metal', 0); b.inputs['Roughness'].default_value = d.get('rug', .5)
    if n.startswith('luz_'): b.inputs['Emission Color'].default_value = (*d['cor'], 1); b.inputs['Emission Strength'].default_value = 1
    if d.get('normal'):      # aproveita o relevo do material original
        o = bpy.data.materials[nome]; q = next((x for x in o.node_tree.nodes if x.type == 'NORMAL_MAP'), None)
        if q and q.inputs['Color'].links:
            im = q.inputs['Color'].links[0].from_node; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = im.image; t.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); mp = nt.nodes.new('ShaderNodeMapping'); uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; mp.inputs['Scale'].default_value = (*d.get('repete', [1, 1]), 1)
            nt.links.new(uv.outputs[0], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    if d.get('textura'):
        nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(RAIZ, d['textura'])); q = d.get('tam', 1024); t.image.scale(q, q); t.image.pack(); nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if 'alfa' in d: b.inputs['Alpha'].default_value = d['alfa']; m.surface_render_method = 'BLENDED'
    m.use_backface_culling = not d.get('duas_faces', False); MAT[n] = m; return m
G = {}
for o in L:
    g = next((k for k in ('fora', 'roda', 'travao', 'volante', 'interior') if any(re.search(r, o.name) for r in C['grupos'].get(k, []))), 'exterior')
    if g != 'fora': G.setdefault(g, []).append(o)
print({k: len(v) for k, v in G.items()})
def aliviar(o):      # reduz os triangulos so nos materiais indicados em 'simplificar'
    S = {k: v for k, v in C.get('simplificar', {}).items() if k in [m.name for m in o.data.materials]}
    if not S: return
    nome = o.name; antes = set(bpy.data.objects); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='MATERIAL'); bpy.ops.object.mode_set(mode='OBJECT'); P = [o] + [x for x in bpy.data.objects if x not in antes]
    for x in P:
        k = x.data.materials[x.data.polygons[0].material_index].name if x.data.polygons else ''
        if k in S:
            bpy.context.view_layer.objects.active = x; w = x.modifiers.new('w', 'WELD'); w.merge_threshold = .0001; bpy.ops.object.modifier_apply(modifier='w'); d = x.modifiers.new('d', 'DECIMATE'); d.ratio = S[k]; bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in P]; bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.name = nome; o.data.name = nome
def juntar(g, nome, base=Matrix()):
    n = []
    for o in G[g]:
        me = o.data.copy(); me.transform(base @ T @ o.matrix_world)
        if (T @ o.matrix_world).determinant() < 0: me.flip_normals()
        q = bpy.data.objects.new(o.name + '_x', me); COL.objects.link(q)
        for i, m in enumerate(o.data.materials): me.materials[i] = material(m.name if m else '', o.name)
        n.append(q)
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in n]; bpy.context.view_layer.objects.active = n[0]; bpy.ops.object.join(); r = bpy.context.object; r.name = nome; r.data.name = nome; aliviar(r); return r
def pai(nome, local=(0, 0, 0)): e = bpy.data.objects.new(nome, None); COL.objects.link(e); e.location = local; return e
# ---- roda: centrada pelo pneu
P = [T @ o.matrix_world @ v.co for o in G['roda'] for v in o.data.vertices]; mn = Vector([min(p[i] for p in P) for i in range(3)]); mx = Vector([max(p[i] for p in P) for i in range(3)]); c = (mn + mx) / 2; raio = (mx.z - mn.z) / 2; ax = (mx.x + mn.x) / 2
lado = Matrix.Rotation(math.pi, 4, 'Z') if ax < 0 else Matrix(); aj = Matrix()
if 'roda_raio' in C: rr = C['roda_raio']; aj = Matrix.Diagonal((1, rr / ((mx.y - mn.y) / 2), rr / raio, 1)); raio = rr
if 'roda_largura' in C: aj = aj @ Matrix.Diagonal((C['roda_largura'] / (mx.x - mn.x), 1, 1, 1))
base = lado @ aj @ Matrix.Translation(-c)
ext = juntar('exterior', 'exterior')
def piscas(o):      # o material 'luz_pisca' parte-se em esquerdo e direito, para piscarem em separado
    N = [m.name for m in o.data.materials]
    if 'luz_pisca' not in N: return
    i = N.index('luz_pisca'); e = MAT.pop('luz_pisca'); e.name = 'luz_pisca_esq'; d = e.copy(); d.name = 'luz_pisca_dir'; MAT[e.name] = e; MAT[d.name] = d; o.data.materials.append(d); k = len(o.data.materials) - 1
    for p in o.data.polygons:
        if p.material_index == i and p.center.x > 0: p.material_index = k
if C.get('separar_piscas'): piscas(ext)
w = pai('roda'); juntar('roda', 'roda_malha', base).parent = w; t = pai('travao');
if 'travao' in G: juntar('travao', 'travao_malha', base).parent = t
inn = pai('interior') if 'interior' in G else None
if inn: juntar('interior', 'interior_malha').parent = inn
if 'volante' in G: v = pai('volante', C['volante_eixo']); v.rotation_euler.x = math.radians(C.get('volante_inclina', -22)); v.parent = inn; bpy.context.view_layer.update(); juntar('volante', 'volante_malha', v.matrix_world.inverted()).parent = v
for o in L + [o for o in bpy.data.objects if o.type == 'EMPTY' and o.name not in ('roda', 'travao', 'interior', 'volante')]:
    bpy.data.objects.remove(o)
if C.get('interior_de'):      # modelo sem habitaculo: usa o de outro carro do jogo, com as mesmas cotas
    import os; velhos = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(cfg)), C['interior_de'])); novos = [o for o in bpy.data.objects if o not in velhos]; raiz = next(o for o in novos if o.name.split('.')[0] == 'interior'); fica = {raiz} | set(raiz.children_recursive)
    mw = raiz.matrix_world.copy(); raiz.parent = None; raiz.matrix_world = mw
    for o in novos:
        if o not in fica: bpy.data.objects.remove(o)
    for o in fica:
        o.name = o.name.split('.')[0]
        for sl in o.material_slots:
            n = sl.material.name.split('.')[0]
            if n in MAT: sl.material = MAT[n]
            else: MAT[n] = sl.material
import pecas_carro as K; K.preparar(MAT, ext)
if C.get('travao_feito'): K.travao(t, C['travao_feito'])
if C.get('matriculas'): K.matriculas(C['matriculas'], ext)
if C.get('pecas'): getattr(K, C['pecas'])(ext)
K.juntar_ao(ext)
if C.get('pintura_rali'): K.pintura_rali(ext, os.path.join(os.path.dirname(os.path.abspath(cfg)), C['pintura_rali']))
if C.get('interior_feito'): import interiores; interiores.fazer(C['interior_feito'], K, ext, inn)
for m in list(bpy.data.materials):
    if m not in MAT.values() and not m.users: bpy.data.materials.remove(m)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('raio %.4f' % raio, 'centro da roda', [round(k, 3) for k in c], 'exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)])
print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
bpy.ops.export_scene.gltf(filepath=sai, export_format='GLB', export_yup=True)
if len(sys.argv) > 4: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[4])
