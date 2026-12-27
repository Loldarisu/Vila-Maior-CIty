#!/usr/bin/env python3
"""Passa um modelo COLLADA (.dae) para .blend, porque o Blender 5 ja nao le este formato. So malhas estaticas, sem animacao.
Uso: dae_para_blend.py modelo.dae saida.blend [escala], em metros por unidade do ficheiro; sem escala usa a que o ficheiro indica"""
import sys, bpy, numpy as np, xml.etree.ElementTree as E
from mathutils import Matrix
ns = '{http://www.collada.org/2005/11/COLLADASchema}'; r = E.parse(sys.argv[1]).getroot(); bpy.ops.wm.read_factory_settings(use_empty=True)
k = float(sys.argv[3]) if len(sys.argv) > 3 else float(r.find(f'{ns}asset/{ns}unit').get('meter')); base = Matrix.Scale(k, 4)
if r.find(f'{ns}asset/{ns}up_axis').text == 'Y_UP': base = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ base
G = {}
for g in r.iter(ns + 'geometry'):
    m = g.find(ns + 'mesh'); S = {s.get('id'): np.array(s.find(ns + 'float_array').text.split(), np.float32) for s in m.findall(ns + 'source')}; pl = m.find(ns + 'polylist'); I = {i.get('semantic'): (int(i.get('offset')), i.get('source')[1:]) for i in pl.findall(ns + 'input')}
    vt = m.find(ns + 'vertices'); pos = next(i.get('source')[1:] for i in vt.findall(ns + 'input') if i.get('semantic') == 'POSITION'); n = np.array(pl.find(ns + 'vcount').text.split(), int); p = np.array(pl.find(ns + 'p').text.split(), int).reshape(int(n.sum()), -1)
    P = S[pos].reshape(-1, 3); vi = p[:, I['VERTEX'][0]]; u, inv = np.unique(P, axis=0, return_inverse=True); vi = inv.reshape(-1)[vi]      # solda os vertices repetidos
    ini = np.concatenate(([0], np.cumsum(n)[:-1])); me = bpy.data.meshes.new(g.get('id')); me.from_pydata(u.tolist(), [], [vi[a:a + q].tolist() for a, q in zip(ini, n)])
    t = next((s for s in I if s == 'TEXCOORD'), None)
    if t: uv = S[I[t][1]]; uv = uv.reshape(-1, 3 if len(uv) == len(P) * 3 else 2)[:, :2][p[:, I[t][0]]]; me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.ravel())
    me.validate(); G[g.get('id')] = me
def no(x, M):
    q = x.find(ns + 'matrix')
    if q is not None: v = [float(a) for a in q.text.split()]; M = M @ Matrix([v[i:i + 4] for i in (0, 4, 8, 12)])
    for i in x.findall(ns + 'instance_geometry'):
        o = bpy.data.objects.new(x.get('name'), G[i.get('url')[1:]]); bpy.context.scene.collection.objects.link(o); o.matrix_world = M; im = next(i.iter(ns + 'instance_material'), None); nome = im.get('target')[1:] if im is not None else 'sem'
        if not o.data.materials: o.data.materials.append(bpy.data.materials.get(nome) or bpy.data.materials.new(nome))
    for y in x.findall(ns + 'node'): no(y, M)
for c in r.iter(ns + 'visual_scene'):
    for x in c.findall(ns + 'node'): no(x, base)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
